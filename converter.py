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
        self.cancelled = False
        headers = {}
        if OLLAMA_API_KEY:
            headers = {"Authorization": f"Bearer {OLLAMA_API_KEY}"}
        self.client = ollama.Client(host=OLLAMA_HOST, headers=headers)

    # ======================== فحص الاتصال ========================

    def check_connection(self):
        try:
            from config import OLLAMA_API_KEY
            if OLLAMA_API_KEY:
                try:
                    self.client.show(self.model)
                    return "connected", self.model
                except Exception as e:
                    error_msg = str(e).lower()
                    if "not found" in error_msg or "404" in error_msg:
                        return "no_model", self.model
                    return "disconnected", self.model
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
        return str(file_path).lower().endswith(('.png', '.jpg', '.jpeg', '.webp', '.bmp', '.tiff', '.tif', '.gif'))

    def pdf_to_images(self, pdf_path, pages_to_extract=None, dpi=PDF_IMAGE_DPI):
        images = []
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
            # ضغط JPEG بدل PNG عشان السرعة (حجم أصغر بكتير)
            buffer = io.BytesIO()
            pil_image.save(buffer, format="JPEG", quality=85)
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

    # ======================== الاستخراج (صفحة بصفحة) ========================

    def _extract_single_page(self, img_base64, retry=0):
        """استخراج جدول من صورة واحدة — سريع ودقيق"""
        prompt = """استخرج الجدول من الصورة بالكامل بصيغة Markdown Table.
قواعد صارمة جداً:
1- **ممنوع منعاً باتاً** اختصار أو دمج أي صفوف أو بيانات (No skipping rows or columns).
2- استخرج **كل البيانات كاملة** من أول صف لآخر صف في الصفحة.
3- لا تختصر أي موديل أو اسم (مثلاً MDRT580MTN45 يتكتب كامل).
4- لا تترك خلية فارغة لو فيها بيانات بالصورة.
5- ابدأ فوراً بـ | بدون أي كلام أو تقديم."""

        try:
            response = self.client.chat(
                model=self.model,
                messages=[{"role": "user", "content": prompt, "images": [img_base64]}],
                options={"temperature": 0.0} # Removed num_predict to use max context
            )
            return response["message"]["content"]
        except Exception as e:
            if retry < 2:
                import time
                time.sleep(3)
                return self._extract_single_page(img_base64, retry=retry+1)
            else:
                raise e

    def extract_all_tables(self, pdf_path, pages_to_extract=None, progress_callback=None):
        import concurrent.futures
        self.cancelled = False
        
        if progress_callback:
            progress_callback(0, 0, "converting")
        
        images = self.pdf_to_images(pdf_path, pages_to_extract)
        total = len(images)
        
        if total == 0:
            raise Exception("لم يتم العثور على صفحات/صور صالحة")

        all_parts = [None] * total
        completed = 0

        # الاستخراج المتوازي (قللنا الـ workers لـ 3 لتجنب الـ Rate Limits في السحابة)
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            future_to_idx = {}
            for i, (page_num, img_base64) in enumerate(images):
                if self.cancelled:
                    raise Exception("تم إلغاء العملية")
                future = executor.submit(self._extract_single_page, img_base64, 0)
                future_to_idx[future] = i

            for future in concurrent.futures.as_completed(future_to_idx):
                if self.cancelled:
                    executor.shutdown(wait=False, cancel_futures=True)
                    raise Exception("تم إلغاء العملية")
                
                idx = future_to_idx[future]
                try:
                    raw = future.result()
                    clean = self._clean_csv_text(raw)
                    if clean and len(clean.strip()) >= 2:
                        lines = [l for l in clean.strip().split('\n') if l.strip()]
                        if lines:
                            all_parts[idx] = lines
                    
                    if all_parts[idx] is None:
                        # الصفحة رجعت فارغة أو بتنسيق خاطئ
                        raise Exception(f"النموذج لم يستخرج بيانات صالحة من الصفحة {idx+1}")

                except Exception as e:
                    executor.shutdown(wait=False, cancel_futures=True)
                    raise Exception(f"خطأ في الصفحة {idx+1}: {str(e)}")
                
                completed += 1
                if progress_callback:
                    progress_callback(completed, total, "extracting")
                
                # تحرير الذاكرة للصورة المعالجة
                images[idx] = None
                gc.collect()

        final_parts = []
        first_header = None

        # دمج الأجزاء بالترتيب الصحيح
        for i, lines in enumerate(all_parts):
            if lines is None:
                raise Exception(f"بيانات الصفحة {i+1} مفقودة.")

            if first_header is None:
                first_header = lines[0]
                final_parts.append('\n'.join(lines))
            else:
                if len(lines) > 1 and self._headers_similar(first_header, lines[0]):
                    final_parts.append('\n'.join(lines[1:]))
                else:
                    final_parts.append('\n'.join(lines))

        if not final_parts:
            raise Exception("لم يتم العثور على بيانات جداول صالحة")

        return '\n'.join(final_parts)

    def _headers_similar(self, header1, header2):
        h1 = [c.strip().lower() for c in header1.split('|') if c.strip()]
        h2 = [c.strip().lower() for c in header2.split('|') if c.strip()]
        if not h1 or not h2:
            return False
        matches = sum(1 for a, b in zip(h1, h2) if a == b)
        return (matches / max(len(h1), len(h2))) >= 0.5

    # ======================== التنظيف ========================

    def _clean_csv_text(self, ai_text):
        lines = ai_text.strip().split('\n')
        clean_lines = []
        for line in lines:
            line = line.strip()
            if '|' in line:
                if re.match(r'^[\s\|:\-]+$', line):
                    continue
                clean_lines.append(self._strip_outer_pipes(line))
        return '\n'.join(clean_lines)

    def _strip_outer_pipes(self, text):
        text = text.strip()
        if text.startswith('|'):
            text = text[1:]
        if text.endswith('|'):
            text = text[:-1]
        return text

    # ======================== Save ========================

    def process_csv_data(self, csv_data):
        if not csv_data or len(csv_data.strip()) < 5:
            raise Exception("No sufficient data extracted")
        return csv_data

    def _build_dataframe(self, csv_data):
        """Parse pipe-delimited text into a DataFrame"""
        lines = csv_data.strip().split('\n')
        raw_data = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            cells = [c.strip() for c in line.split('|')]
            while cells and cells[0] == '':
                cells.pop(0)
            while cells and cells[-1] == '':
                cells.pop()
            if cells:
                raw_data.append(cells)
        if not raw_data:
            raise Exception("No valid data found")
        max_cols = max(len(row) for row in raw_data)
        padded_data = [row + [''] * (max_cols - len(row)) for row in raw_data]
        headers = padded_data[0]
        unique_headers = []
        for i, h in enumerate(headers):
            h_str = str(h).strip() if str(h).strip() else f"Col_{i+1}"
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
        empty_cols = [col for col in df.columns if df[col].astype(str).str.strip().eq('').all() and str(col).strip() == '']
        df = df.drop(columns=empty_cols, errors='ignore')
        return df

    def save_to_excel(self, csv_data, save_path):
        df = self._build_dataframe(csv_data)
        with pd.ExcelWriter(save_path, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Data')
            worksheet = writer.sheets['Data']
            for i, col in enumerate(df.columns):
                col_letter = get_column_letter(i + 1)
                max_len = max(df[col].astype(str).apply(len).max() if len(df) > 0 else 0, len(str(col))) + 3
                worksheet.column_dimensions[col_letter].width = min(max_len, 60)
        return df

    def save_to_csv(self, csv_data, save_path):
        df = self._build_dataframe(csv_data)
        df.to_csv(save_path, index=False, encoding='utf-8-sig')
        return df