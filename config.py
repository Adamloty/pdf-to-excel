# config.py
# -*- coding: utf-8 -*-

# ======================== إعدادات Ollama ========================
OLLAMA_MODEL = "gemma4:31b-cloud"
OLLAMA_HOST = "https://ollama.com" # السيرفر السحابي لـ Ollama Cloud
OLLAMA_API_KEY = "ba72e0dad8e34650baa399dd90079dcd.wIxPUmkeyM3W6MnqJ4X8M41n"

# دقة الصورة — 200 توازن ممتاز بين الجودة والسرعة
PDF_IMAGE_DPI = 200

# ======================== الترجمات ========================
TRANSLATIONS = {
    "ar": {
        "title": "محول PDF والصور إلى Excel",
        "converter_tab": "المحول",
        "guide_tab": "دليل الاستخدام",
        "info": "استخراج الجداول بدقة عالية من الـ PDF والصور باستخدام الذكاء الاصطناعي",
        "ollama_connected": "✓ متصل — {model}",
        "ollama_disconnected": "✗ Ollama غير متصل — شغّله الأول",
        "ollama_no_model": "✗ النموذج {model} مش موجود — حمّله",
        "step1": "1️⃣  اختر ملف PDF أو صورة",
        "step2": "2️⃣  اختر مكان الحفظ",
        "step3": "🚀  ابدأ التحويل",
        "waiting": "في انتظار الملف...",
        "log_title": "📋 سجل العمليات:\n",
        "selected": "✓ تم اختيار: ",
        "pages": "عدد الصفحات: ",
        "page_range": "اختر الصفحات:",
        "all_pages": "كل الصفحات",
        "custom_range": "نطاق مخصص (مثال: 1-5 أو 1,3,7)",
        "enter_range": "أدخل أرقام الصفحات...",
        "success": "✅ تم بنجاح!",
        "success_msg": "تم تحويل PDF إلى Excel بنجاح!\nالملف جاهز للاستخدام.",
        "error": "❌ خطأ",
        "language": "EN",
        "version": "v3.1 — Ollama + Gemma4",
        "converting_pages": "تحويل الصفحات إلى صور...",
        "page_progress": "صفحة {current}/{total} — استخراج...",
        "page_verify": "صفحة {current}/{total} — تحقق وتصحيح...",
        "sending_to_ai": "صفحة {current}/{total} — استخراج...",
        "verifying": "صفحة {current}/{total} — مراجعة النتائج...",
        "connecting_ollama": "جاري الاتصال بـ Ollama...",
        "extracting_tables": "استخراج الجداول...",
        "extracting_data": "معالجة البيانات...",
        "saving_file": "حفظ الملف...",
        "cleaning_up": "تم الانتهاء",
        "file_selected": "تم اختيار الملف",
        "save_selected": "تم تحديد مكان الحفظ",
        "no_pages_specified": "لم يتم تحديد صفحات — تحويل الكل",
        "extracting_pages": "الصفحات المختارة",
        "retry_msg": "حاول مرة أخرى",
        "guide_title": "📘 دليل الاستخدام",
        "guide_content": """🎯 كيفية استخدام البرنامج:

1️⃣ الخطوة الأولى — اختيار الملف:
   • اضغط على "اختر ملف PDF أو صورة"
   • اختر الملف المطلوب تحويله (PDF, PNG, JPG, WEBP)
   • سيظهر عدد الصفحات تلقائياً

2️⃣ الخطوة الثانية — تحديد الصفحات (لـ PDF فقط):
   • كل الصفحات: لتحويل الملف كاملاً
   • نطاق مخصص: مثال "1-5" أو "1,3,5" أو "1-3,7,10-12"

3️⃣ الخطوة الثالثة — الحفظ والتحويل:
   • اختر مكان الحفظ ثم اضغط "ابدأ التحويل"
   • يتم الاستخراج مباشرة بصيغة صحيحة 100% وبدون مشاكل في الأسطر

💡 يعمل محلياً بدون إنترنت!
   • يستخدم Ollama + Gemma4 على جهازك
   • بياناتك لا تخرج من جهازك أبداً

⚠️ ملاحظات:
   • تأكد من تشغيل Ollama قبل الاستخدام
   • الجداول تُستخرج كما هي بدون تعديل
   • يدعم العربية والإنجليزية بامتياز""",
        "guide_examples": "💡 أمثلة:",
        "example1": "مثال 1: تحويل صفحات 1 إلى 10 → اكتب: 1-10",
        "example2": "مثال 2: صفحات متفرقة → اكتب: 2,5,8",
        "example3": "مثال 3: مجموعات مختلطة → اكتب: 1-3,7,10-15",
    },
    "en": {
        "title": "PDF & Image to Excel Converter",
        "converter_tab": "Converter",
        "guide_tab": "Guide",
        "info": "Extract tables from PDFs and Images with high precision using local AI",
        "ollama_connected": "✓ Connected — {model}",
        "ollama_disconnected": "✗ Ollama not running — Start it first",
        "ollama_no_model": "✗ Model {model} not found — Pull it first",
        "step1": "1️⃣  Select PDF or Image",
        "step2": "2️⃣  Choose Save Location",
        "step3": "🚀  Start Conversion",
        "waiting": "Waiting for file...",
        "log_title": "📋 Operation Log:\n",
        "selected": "✓ Selected: ",
        "pages": "Pages: ",
        "page_range": "Select pages:",
        "all_pages": "All Pages",
        "custom_range": "Custom Range (e.g., 1-5 or 1,3,7)",
        "enter_range": "Enter page numbers...",
        "success": "✅ Success!",
        "success_msg": "PDF converted to Excel successfully!\nFile is ready.",
        "error": "❌ Error",
        "language": "عربي",
        "version": "v3.1 — Ollama + Gemma4",
        "converting_pages": "Converting pages to images...",
        "page_progress": "Page {current}/{total} — Extracting...",
        "page_verify": "Page {current}/{total} — Verifying...",
        "sending_to_ai": "Page {current}/{total} — Extracting...",
        "verifying": "Page {current}/{total} — Reviewing results...",
        "connecting_ollama": "Connecting to Ollama...",
        "extracting_tables": "Extracting tables...",
        "extracting_data": "Processing data...",
        "saving_file": "Saving file...",
        "cleaning_up": "Done",
        "file_selected": "File selected",
        "save_selected": "Save location selected",
        "no_pages_specified": "No pages specified — converting all",
        "extracting_pages": "Selected pages",
        "retry_msg": "Try again",
        "guide_title": "📘 User Guide",
        "guide_content": """🎯 How to Use:

1️⃣ Step 1 — Select File:
   • Click "Select PDF or Image"
   • Choose the file to convert (PDF, PNG, JPG, WEBP)
   • Page count will be shown

2️⃣ Step 2 — Select Pages (PDFs only):
   • All Pages: Convert entire file
   • Custom Range: e.g., "1-5" or "1,3,5"

3️⃣ Step 3 — Save & Convert:
   • Choose save location then click "Start Conversion"
   • Extracts tables exactly as they appear without drops

💡 Works locally without internet!
   • Uses Ollama + Gemma4 on your machine
   • Your data never leaves your computer

⚠️ Notes:
   • Make sure Ollama is running
   • Supports Arabic and English excellently""",
        "guide_examples": "💡 Examples:",
        "example1": "Example 1: Pages 1 to 10 → Type: 1-10",
        "example2": "Example 2: Separate pages → Type: 2,5,8",
        "example3": "Example 3: Mixed groups → Type: 1-3,7,10-15",
    }
}