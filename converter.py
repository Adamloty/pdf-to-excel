# converter.py
# -*- coding: utf-8 -*-
import ollama
import pandas as pd
import base64
import io
import gc
import re
import pypdfium2 as pdfium
from io import StringIO
from openpyxl.utils import get_column_letter
from config import OLLAMA_MODEL, OLLAMA_HOST, OLLAMA_API_KEY, PDF_IMAGE_DPI

class PDFConverter:
    def __init__(self):
        """تهيئة المحول"""
        self.model = OLLAMA_MODEL
        headers = {}
        if OLLAMA_API_KEY:
            headers = {"Authorization": f"Bearer {OLLAMA_API_KEY}"}
        
        self.client = ollama.Client(host=OLLAMA_HOST, headers=headers)

    # ======================== فحص الاتصال ========================

    def check_connection(self):
        try:
            from config import OLLAMA_API_KEY
            # لو بنستخدم سيرفر خارجي (API Key)، هنتجاهل فحص وجود الموديل محلياً
            # لأن سيرفرات الكلاود أحياناً مابترجعش لستة الموديلات في الـ API بتاعها
            if OLLAMA_API_KEY:
                return "connected", self.model
                
            models_response = self.client.list()
            available_models = [m.model for m in models_response.models]
            model_found = any(self.model in m for m in available_models)
            if model_found:
                return "connected", self.model
            else:
                return "no_model", self.model
        except Exception:
            return "disconnected", self.model

    # ======================== تحويل الصور ========================

    def is_image_file(self, file_path):
        """التحقق من ان الملف صورة"""
        return str(file_path).lower().endswith(('.png', '.jpg', '.jpeg', '.webp', '.bmp', '.tiff', '.tif', '.gif'))

    def pdf_to_images(self, pdf_path, pages_to_extract=None, dpi=PDF_IMAGE_DPI):
        images = []
        
        # دعم رفع الصور بشكل مباشر
        if self.is_image_file(pdf_path):
            with open(pdf_path, "rb") as image_file:
                img_base64 = base64.b64encode(image_file.read()).decode("utf-8")
                return [(1, img_base64)]
                
        pdf = pdfium.PdfDocument(pdf_path)
        total_pages = len(pdf)

        if pages_to_extract is None:
            page_indices = range(total_pages)
        else:
            page_indices = [p - 1 for p in pages_to_extract if 0 < p <= total_pages]

        scale = dpi / 72
        
        for idx in page_indices:
            page = pdf[idx]
            bitmap = page.render(scale=scale)
            pil_image = bitmap.to_pil()

            if pil_image.mode == "RGBA":
                bg = pil_image.__class__.new("RGB", pil_image.size, (255, 255, 255))
                bg.paste(pil_image, mask=pil_image.split()[3])
                pil_image = bg

            buffer = io.BytesIO()
            pil_image.save(buffer, format="PNG", optimize=True)
            img_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")

            images.append((idx + 1, img_base64))

            buffer.close()
            del bitmap, pil_image
            gc.collect()

        pdf.close()
        return images

    def get_page_count(self, pdf_path):
        if self.is_image_file(pdf_path):
            return 1
            
        try:
            pdf = pdfium.PdfDocument(pdf_path)
            count = len(pdf)
            pdf.close()
            return count
        except Exception:
            return 0

    # ======================== الصفحات ========================

    def parse_page_range(self, range_str, total_pages):
        pages = []
        try:
            range_str = range_str.strip().replace(" ", "")
            parts = range_str.split(',')
            for part in parts:
                if '-' in part:
                    start, end = part.split('-')
                    pages.extend(range(int(start.strip()), int(end.strip()) + 1))
                else:
                    pages.append(int(part.strip()))
            
            pages = [p for p in pages if 1 <= p <= total_pages]
            return sorted(list(set(pages))) if pages else list(range(1, total_pages + 1))
        except Exception:
            return list(range(1, total_pages + 1))

    # ======================== الاستخراج ========================

    def extract_all_tables(self, pdf_path, pages_to_extract=None, progress_callback=None):
        if progress_callback:
            progress_callback(0, 0, "converting")
        
        images = self.pdf_to_images(pdf_path, pages_to_extract)
        total = len(images)
        
        if total == 0:
            raise Exception("لم يتم العثور على صفحات/صور صالحة")
            
        all_images_base64 = [img_base64 for _, img_base64 in images]
        
        if progress_callback:
            progress_callback(1, 1, "extracting")
            
        # تحديث البرومبت ليكون أكثر عملية ومطابق لاختبار المستخدم اللي نجح
        prompt = """شايف الصور دي كلها؟ استخرج الجداول الموجودة فيها كلها وحطها في جدول Markdown واحد متصل.
تعليمات حاسمة:
1. لازم تخرج كل الأعمدة والبيانات بدون استثناء (خصوصا العمود الإنجليزي للموديلات اللي في اليمين).
2. إياك تختصر اسم الموديل! (لو اسمه MDRT580MTN45 يتكتب زي ما هو، متكتبش MDRT580 بس).
3. ركز واكتب الأرقام والأسعار كاملة بدون ما توقع أي خلية.
4. هتستخرج كل الصفحات مع بعض وتحطهم في نفس الجدول. مش عايز أي كلام بره الجدول، ابدأ بـ | على طول."""

        response = self.client.chat(
            model=self.model,
            messages=[{"role": "user", "content": prompt, "images": all_images_base64}],
            options={"temperature": 0.0, "num_predict": 8192}
        )
        
        raw_response = response["message"]["content"]
        
        del all_images_base64
        gc.collect()
        
        clean_text = self._clean_csv_text(raw_response)
        if not clean_text or len(clean_text.strip()) < 5:
            raise Exception("لم يتم العثور على بيانات جداول صالحة")
            
        return clean_text

    def _headers_similar(self, header1, header2):
        """مقارنة هيدرين لمعرفة إذا كانوا نفس الشيء"""
        h1_cols = [c.strip().lower() for c in header1.split('|') if c.strip()]
        h2_cols = [c.strip().lower() for c in header2.split('|') if c.strip()]
        if not h1_cols or not h2_cols:
            return False
        matches = sum(1 for a, b in zip(h1_cols, h2_cols) if a == b)
        return (matches / max(len(h1_cols), len(h2_cols))) >= 0.5

    # ======================== التنظيف ========================

    def _clean_csv_text(self, ai_text):
        """تنظيف رد الموديل واستخراج سطور الجدول فقط"""
        lines = ai_text.strip().split('\n')
        clean_lines = []
        
        for line in lines:
            line = line.strip()
            if '|' in line:
                # تجاهل سطور التقسيم بتاعة الماركداون زي |---|---|
                if re.match(r'^[\s\|:\-]+$', line):
                    continue
                clean_lines.append(self._strip_outer_pipes(line))
        
        return '\n'.join(clean_lines)
        
    def _strip_outer_pipes(self, text):
        """إزالة علامات | الزائدة من أول وآخر السطر"""
        text = text.strip()
        if text.startswith('|'):
            text = text[1:]
        if text.endswith('|'):
            text = text[:-1]
        return text

    # ======================== الحفظ ========================

    def process_csv_data(self, csv_data):
        """التحقق النهائي من البيانات"""
        if not csv_data or len(csv_data.strip()) < 5:
            raise Exception("لم يتم استخراج بيانات كافية من الجداول")
        return csv_data

    def save_to_excel(self, csv_data, save_path):
        """تحويل البيانات النصية لملف إكسل"""
        lines = csv_data.strip().split('\n')
        
        # معالجة يدوية مضمونة 100%
        raw_data = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            cells = [c.strip() for c in line.split('|')]
            # إزالة الخلايا الفارغة من الأطراف الناتجة عن strip_outer_pipes
            while cells and cells[0] == '':
                cells.pop(0)
            while cells and cells[-1] == '':
                cells.pop()
            if cells:
                raw_data.append(cells)
            
        if not raw_data:
            raise Exception("لم يتم العثور على بيانات صالحة")
            
        # توحيد عدد الأعمدة
        max_cols = max(len(row) for row in raw_data)
        padded_data = []
        for row in raw_data:
            padded_row = row + [''] * (max_cols - len(row))
            padded_data.append(padded_row)
            
        # إنشاء هيدرات فريدة
        headers = padded_data[0]
        unique_headers = []
        for i, h in enumerate(headers):
            h_str = str(h).strip() if str(h).strip() else f"العمود_{i+1}"
            final_h = h_str
            counter = 1
            while final_h in unique_headers:
                final_h = f"{h_str}_{counter}"
                counter += 1
            unique_headers.append(final_h)
            
        if len(padded_data) > 1:
            df = pd.DataFrame(padded_data[1:], columns=unique_headers)
        else:
            df = pd.DataFrame(columns=unique_headers)
        
        # مسح الأعمدة الفاضية تماماً (اللي كل قيمها فاضية)
        empty_cols = [col for col in df.columns if df[col].astype(str).str.strip().eq('').all() and str(col).strip() == '']
        df = df.drop(columns=empty_cols, errors='ignore')
        
        # حفظ الإكسل مع ضبط عرض الأعمدة
        with pd.ExcelWriter(save_path, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Data')
            worksheet = writer.sheets['Data']
            for i, col in enumerate(df.columns):
                col_letter = get_column_letter(i + 1)
                max_len = max(
                    df[col].astype(str).apply(len).max() if len(df) > 0 else 0,
                    len(str(col))
                ) + 3
                worksheet.column_dimensions[col_letter].width = min(max_len, 60)
        
        return df