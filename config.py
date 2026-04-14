# config.py
# -*- coding: utf-8 -*-

# ======================== Ollama Settings ========================
OLLAMA_MODEL = "gemma4:31b-cloud"
OLLAMA_HOST = "https://ollama.com"
OLLAMA_API_KEY = "ba72e0dad8e34650baa399dd90079dcd.wIxPUmkeyM3W6MnqJ4X8M41n"

# Image DPI — 150 is the sweet spot: much faster upload/processing, while keeping table clarity
PDF_IMAGE_DPI = 150

# ======================== Translations ========================
TRANSLATIONS = {
    "ar": {
        "title": "محول PDF والصور الى Excel",
        "converter_tab": "المحول",
        "guide_tab": "دليل الاستخدام",
        "info": "استخراج الجداول بدقة عالية من الـ PDF والصور باستخدام الذكاء الاصطناعي",
        "ollama_connected": "تم التاكد من الاتصال بالانترنت",
        "ollama_disconnected": "تم انقطاع الانترنت -- تاكد من اتصالك",
        "ollama_no_model": "خطا في الخدمة -- حاول لاحقا",
        "step1": "[1]  اختر ملف PDF او صورة",
        "step2": "[2]  اختر مكان الحفظ",
        "step3": "ابدا التحويل",
        "waiting": "في انتظار الملف...",
        "log_title": "سجل العمليات:\n",
        "selected": "تم اختيار: ",
        "pages": "عدد الصفحات: ",
        "page_range": "اختر الصفحات:",
        "all_pages": "كل الصفحات",
        "custom_range": "نطاق مخصص (مثال: 1-5 او 1,3,7)",
        "enter_range": "ادخل ارقام الصفحات...",
        "success": "تم بنجاح!",
        "success_msg": "تم تحويل الملف الى Excel بنجاح!\nالملف جاهز للاستخدام.",
        "error": "خطا",
        "language": "EN",
        "version": "v4.0",
        "converting_pages": "تحويل الصفحات الى صور...",
        "page_progress": "صفحة {current}/{total} -- استخراج...",
        "page_verify": "صفحة {current}/{total} -- تحقق وتصحيح...",
        "sending_to_ai": "صفحة {current}/{total} -- استخراج...",
        "verifying": "صفحة {current}/{total} -- مراجعة النتائج...",
        "connecting_ollama": "جاري الاتصال...",
        "extracting_tables": "استخراج الجداول...",
        "extracting_data": "معالجة البيانات...",
        "saving_file": "حفظ الملف...",
        "cleaning_up": "تم الانتهاء",
        "file_selected": "تم اختيار الملف",
        "save_selected": "تم تحديد مكان الحفظ",
        "no_pages_specified": "لم يتم تحديد صفحات -- تحويل الكل",
        "extracting_pages": "الصفحات المختارة",
        "retry_msg": "حاول مرة اخرى",
        "guide_title": "دليل الاستخدام",
        "guide_content": """كيفية استخدام البرنامج:

الخطوة الاولى -- اختيار الملف:
   - اضغط على "اختر ملف PDF او صورة"
   - اختر الملف المطلوب تحويله (PDF, PNG, JPG, WEBP)
   - سيظهر عدد الصفحات تلقائيا

الخطوة الثانية -- تحديد الصفحات (لـ PDF فقط):
   - كل الصفحات: لتحويل الملف كاملا
   - نطاق مخصص: مثال "1-5" او "1,3,5" او "1-3,7,10-12"

الخطوة الثالثة -- الحفظ والتحويل:
   - اختر مكان الحفظ ثم اضغط "ابدا التحويل"
   - يتم الاستخراج صفحة بصفحة مع شريط تقدم حقيقي
   - يمكنك الضغط على زرار الالغاء (X) لايقاف العملية

يعمل عن طريق الذكاء الاصطناعي السحابي:
   - استخراج ذكي ودقيق للجداول
   - سرعة عالية باتصال انترنت

ملاحظات:
   - تاكد من اتصال الانترنت
   - الجداول تستخرج كما هي بدون تعديل
   - يدعم العربية والانجليزية""",
        "guide_examples": "امثلة:",
        "example1": "مثال 1: تحويل صفحات 1 الى 10 -- اكتب: 1-10",
        "example2": "مثال 2: صفحات متفرقة -- اكتب: 2,5,8",
        "example3": "مثال 3: مجموعات مختلطة -- اكتب: 1-3,7,10-15",
    },
    "en": {
        "title": "PDF & Image to Excel Converter",
        "converter_tab": "Converter",
        "guide_tab": "Guide",
        "info": "Extract tables from PDFs and Images with high precision using AI",
        "ollama_connected": "Internet connection verified",
        "ollama_disconnected": "Internet disconnected -- Check your connection",
        "ollama_no_model": "Service error -- Try again later",
        "step1": "[1]  Select PDF or Image",
        "step2": "[2]  Choose Save Location",
        "step3": "Start Conversion",
        "waiting": "Waiting for file...",
        "log_title": "Operation Log:\n",
        "selected": "Selected: ",
        "pages": "Pages: ",
        "page_range": "Select pages:",
        "all_pages": "All Pages",
        "custom_range": "Custom Range (e.g., 1-5 or 1,3,7)",
        "enter_range": "Enter page numbers...",
        "success": "Success!",
        "success_msg": "File converted to Excel successfully!\nFile is ready.",
        "error": "Error",
        "language": "AR",
        "version": "v4.0",
        "converting_pages": "Converting pages to images...",
        "page_progress": "Page {current}/{total} -- Extracting...",
        "page_verify": "Page {current}/{total} -- Verifying...",
        "sending_to_ai": "Page {current}/{total} -- Extracting...",
        "verifying": "Page {current}/{total} -- Reviewing results...",
        "connecting_ollama": "Connecting...",
        "extracting_tables": "Extracting tables...",
        "extracting_data": "Processing data...",
        "saving_file": "Saving file...",
        "cleaning_up": "Done",
        "file_selected": "File selected",
        "save_selected": "Save location selected",
        "no_pages_specified": "No pages specified -- converting all",
        "extracting_pages": "Selected pages",
        "retry_msg": "Try again",
        "guide_title": "User Guide",
        "guide_content": """How to Use:

Step 1 -- Select File:
   - Click "Select PDF or Image"
   - Choose the file to convert (PDF, PNG, JPG, WEBP)
   - Page count will be shown

Step 2 -- Select Pages (PDFs only):
   - All Pages: Convert entire file
   - Custom Range: e.g., "1-5" or "1,3,5"

Step 3 -- Save & Convert:
   - Choose save location then click "Start Conversion"
   - Extraction runs page by page with real progress
   - Press the Cancel button (X) to stop at any time

Powered by Cloud AI:
   - Smart and accurate table extraction
   - Fast extraction with internet connection

Notes:
   - Make sure you have internet access
   - Tables are extracted exactly as they appear
   - Supports Arabic and English""",
        "guide_examples": "Examples:",
        "example1": "Example 1: Pages 1 to 10 -- Type: 1-10",
        "example2": "Example 2: Separate pages -- Type: 2,5,8",
        "example3": "Example 3: Mixed groups -- Type: 1-3,7,10-15",
    }
}