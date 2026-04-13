# main.py
# -*- coding: utf-8 -*-
import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
import sys
import threading
import time
from config import OLLAMA_MODEL, TRANSLATIONS
from converter import PDFConverter

# --- إعدادات الواجهة ---
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# --- الألوان ---
COLORS = {
    "bg_dark": "#0a0e17",
    "bg_card": "#111827",
    "bg_card_alt": "#1a1f35",
    "border": "#1e293b",
    "border_light": "#334155",
    "accent": "#3b82f6",
    "accent_hover": "#2563eb",
    "accent_glow": "#60a5fa",
    "success": "#10b981", # الأخضر الزاهي
    "success_hover": "#059669",
    "warning": "#f59e0b",
    "error": "#ef4444",
    "text": "#f8fafc",
    "text_dim": "#cbd5e1",
    "text_muted": "#64748b",
    "progress_bg": "#1e293b",
    "progress_extract": "#3b82f6", # أزرق للاستخراج
    "progress_verify": "#8b5cf6", # بنفسجي للتحقق
    "cyan": "#06b6d4",
}


def resource_path(relative_path):
    """حصول على المسار الصحيح للملفات عند التحويل لتطبيق .exe"""
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

class PDFtoExcelConverter(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("PDF to Excel Converter Pro — Solver Bro")
        self.geometry("1024x840")
        self.minsize(850, 750)
        self.configure(fg_color=COLORS["bg_dark"])
        
        try:
            icon_path = resource_path(os.path.join("assets", "logo.ico"))
            if os.path.exists(icon_path):
                self.iconbitmap(icon_path)
        except Exception:
            pass

        self.pdf_path = ""
        self.save_path = ""
        self.total_pages = 0
        self.language = "ar"
        self.converter = PDFConverter()
        self.translations = TRANSLATIONS
        self.is_converting = False
        self.page_option = ctk.StringVar(value="all")
        
        self.build_ui()
        self.after(500, self.check_ollama_status)

    # ======================== اللغة ========================

    def get_text(self, key):
        return self.translations[self.language].get(key, key)

    def toggle_language(self):
        self.language = "en" if self.language == "ar" else "ar"
        self.update_ui_language()

    def update_ui_language(self):
        self.title(self.get_text("title"))
        self.btn_language.configure(text=self.get_text("language"))
        self.label.configure(text=self.get_text("title"))
        self.info_label.configure(text=self.get_text("info"))
        self.btn_select_pdf.configure(text=self.get_text("step1"))
        self.btn_save_path.configure(text=self.get_text("step2"))
        self.btn_start.configure(text=self.get_text("step3"))
        self.status.configure(text=self.get_text("waiting"))
        
        self.page_label.configure(text=self.get_text("page_range"))
        self.radio_all.configure(text=self.get_text("all_pages"))
        self.radio_custom.configure(text=self.get_text("custom_range"))
        self.custom_entry.configure(placeholder_text=self.get_text("enter_range"))
        
        self.guide_title.configure(text=self.get_text("guide_title"))
        self.guide_text.configure(state="normal")
        self.guide_text.delete("0.0", "end")
        self.guide_text.insert("0.0", self.get_text("guide_content"))
        self.guide_text.configure(state="disabled")
        
        self.check_ollama_status()

    # ======================== Ollama ========================

    def check_ollama_status(self):
        def _check():
            status, model = self.converter.check_connection()
            self.after(0, lambda: self._update_ollama_status(status, model))
        threading.Thread(target=_check, daemon=True).start()

    def _update_ollama_status(self, status, model):
        if status == "connected":
            text = self.get_text("ollama_connected").format(model=model)
            color = COLORS["success"]
        elif status == "no_model":
            text = self.get_text("ollama_no_model").format(model=model)
            color = COLORS["warning"]
        else:
            text = self.get_text("ollama_disconnected")
            color = COLORS["error"]
        
        self.ollama_dot.configure(fg_color=color)
        self.ollama_label.configure(text=text, text_color=color)

    # ======================== بناء الواجهة ========================

    def build_ui(self):
        top_bar = ctk.CTkFrame(self, fg_color="transparent", height=45)
        top_bar.pack(fill="x", padx=30, pady=(15, 5))
        top_bar.pack_propagate(False)
        
        ollama_frame = ctk.CTkFrame(top_bar, fg_color=COLORS["bg_card"], corner_radius=20, height=36, border_width=1, border_color=COLORS["border"])
        ollama_frame.pack(side="left", pady=4)
        ollama_frame.pack_propagate(False)
        
        self.ollama_dot = ctk.CTkFrame(ollama_frame, width=12, height=12, corner_radius=6, fg_color=COLORS["text_muted"])
        self.ollama_dot.pack(side="left", padx=(14, 10), pady=12)
        
        self.ollama_label = ctk.CTkLabel(
            ollama_frame, text="⏳ Checking...", font=("Segoe UI", 12, "bold"), text_color=COLORS["text_muted"]
        )
        self.ollama_label.pack(side="left", padx=(0, 10))
        
        btn_refresh = ctk.CTkButton(
            ollama_frame, text="↻", command=self.check_ollama_status,
            width=28, height=28, font=("Arial", 16, "bold"),
            fg_color="transparent", hover_color=COLORS["border_light"],
            text_color=COLORS["text"], corner_radius=14
        )
        btn_refresh.pack(side="left", padx=(0, 6))

        self.btn_language = ctk.CTkButton(
            top_bar, text=self.get_text("language"), command=self.toggle_language,
            width=90, height=36, font=("Segoe UI", 13, "bold"),
            fg_color=COLORS["bg_card"], hover_color=COLORS["border_light"],
            text_color=COLORS["text"], corner_radius=18,
            border_width=1, border_color=COLORS["border"]
        )
        self.btn_language.pack(side="right", pady=4)

        self.tabview = ctk.CTkTabview(
            self, width=950, corner_radius=16,
            fg_color=COLORS["bg_card"], segmented_button_fg_color=COLORS["bg_dark"],
            segmented_button_selected_color=COLORS["accent"],
            segmented_button_unselected_color=COLORS["bg_card_alt"],
            segmented_button_selected_hover_color=COLORS["accent_hover"],
            segmented_button_unselected_hover_color=COLORS["border_light"]
        )
        self.tabview.pack(pady=10, padx=30, fill="both", expand=True)

        self.tab_converter = self.tabview.add(self.get_text("converter_tab"))
        self.tab_guide = self.tabview.add(self.get_text("guide_tab"))
        
        self.tab_converter.configure(fg_color=COLORS["bg_card"])
        self.tab_guide.configure(fg_color=COLORS["bg_card"])

        self.build_converter_tab()
        self.build_guide_tab()

    def build_converter_tab(self):
        self.label = ctk.CTkLabel(
            self.tab_converter, text=self.get_text("title"),
            font=("Segoe UI", 32, "bold"), text_color=COLORS["text"]
        )
        self.label.pack(pady=(15, 2))

        self.info_label = ctk.CTkLabel(
            self.tab_converter, text=self.get_text("info"),
            font=("Segoe UI", 14), text_color=COLORS["cyan"]
        )
        self.info_label.pack(pady=(2, 10))

        ctk.CTkFrame(self.tab_converter, height=1, fg_color=COLORS["border"]).pack(padx=80, fill="x")

        # ======= الأزرار والخيارات =======
        content_frame = ctk.CTkFrame(self.tab_converter, fg_color="transparent")
        content_frame.pack(fill="x", padx=60, pady=15)

        self.btn_select_pdf = ctk.CTkButton(
            content_frame, text=self.get_text("step1"), command=self.select_pdf,
            height=50, font=("Segoe UI", 16, "bold"),
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            corner_radius=12
        )
        self.btn_select_pdf.pack(fill="x", pady=(0, 8))

        self.btn_save_path = ctk.CTkButton(
            content_frame, text=self.get_text("step2"), command=self.select_save_path,
            state="disabled", height=50, font=("Segoe UI", 16, "bold"),
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            corner_radius=12
        )
        self.btn_save_path.pack(fill="x", pady=(0, 8))

        self.page_options_frame = ctk.CTkFrame(
            content_frame, fg_color=COLORS["bg_card_alt"],
            corner_radius=12, border_width=1, border_color=COLORS["border"]
        )

        self.page_label = ctk.CTkLabel(
            self.page_options_frame, text=self.get_text("page_range"),
            font=("Segoe UI", 14, "bold"), text_color=COLORS["cyan"]
        )
        self.page_label.pack(pady=(12, 4))

        radio_frame = ctk.CTkFrame(self.page_options_frame, fg_color="transparent")
        radio_frame.pack(fill="x", padx=20)

        self.radio_all = ctk.CTkRadioButton(
            radio_frame, text=self.get_text("all_pages"),
            variable=self.page_option, value="all",
            font=("Segoe UI", 13, "bold"), fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"]
        )
        self.radio_all.pack(pady=4, anchor="w")

        self.radio_custom = ctk.CTkRadioButton(
            radio_frame, text=self.get_text("custom_range"),
            variable=self.page_option, value="custom",
            font=("Segoe UI", 13, "bold"), fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"]
        )
        self.radio_custom.pack(pady=4, anchor="w")

        self.custom_entry = ctk.CTkEntry(
            self.page_options_frame, placeholder_text=self.get_text("enter_range"),
            font=("Segoe UI", 13), height=40, corner_radius=8,
            fg_color=COLORS["bg_dark"], border_color=COLORS["border"],
            text_color=COLORS["text"]
        )
        self.custom_entry.pack(pady=(6, 12), padx=20, fill="x")

        self.btn_start = ctk.CTkButton(
            content_frame, text=self.get_text("step3"), command=self.start_conversion_thread,
            state="disabled", height=60, font=("Segoe UI", 18, "bold"),
            fg_color=COLORS["success"], hover_color=COLORS["success_hover"],
            corner_radius=12
        )
        self.btn_start.pack(fill="x", pady=(8, 0))

        ctk.CTkFrame(self.tab_converter, height=1, fg_color=COLORS["border"]).pack(padx=80, fill="x", pady=(5, 5))

        # ======= منطقة التقدم =======
        progress_card = ctk.CTkFrame(
            self.tab_converter, fg_color=COLORS["bg_card_alt"],
            corner_radius=16, border_width=1, border_color=COLORS["border"]
        )
        progress_card.pack(fill="x", padx=60, pady=10)

        self.status = ctk.CTkLabel(
            progress_card, text=self.get_text("waiting"),
            font=("Segoe UI", 15, "bold"), text_color=COLORS["text_dim"]
        )
        self.status.pack(pady=(12, 6))

        progress_inner = ctk.CTkFrame(progress_card, fg_color="transparent")
        progress_inner.pack(fill="x", padx=24, pady=(0, 6))

        self.progress_bar = ctk.CTkProgressBar(
            progress_inner, mode="determinate", height=14, corner_radius=7,
            progress_color=COLORS["progress_extract"], fg_color=COLORS["progress_bg"]
        )
        self.progress_bar.pack(fill="x", side="left", expand=True, padx=(0, 15))
        self.progress_bar.set(0)

        self.progress_label = ctk.CTkLabel(
            progress_inner, text="0%", font=("Consolas", 13, "bold"),
            text_color=COLORS["text"], width=50
        )
        self.progress_label.pack(side="right")

        stats_frame = ctk.CTkFrame(progress_card, fg_color="transparent")
        stats_frame.pack(fill="x", padx=24, pady=(0, 12))
        
        self.timer_label = ctk.CTkLabel(
            stats_frame, text="⏱ 00:00", font=("Consolas", 12), text_color=COLORS["cyan"]
        )
        self.timer_label.pack(side="left")
        
        self.pages_done_label = ctk.CTkLabel(
            stats_frame, text="", font=("Segoe UI", 12, "bold"), text_color=COLORS["text_dim"]
        )
        self.pages_done_label.pack(side="right")

        # ======= سجل العمليات =======
        self.textbox = ctk.CTkTextbox(
            self.tab_converter, height=110, font=("Consolas", 12),
            fg_color=COLORS["bg_dark"], text_color=COLORS["text_dim"],
            border_width=1, border_color=COLORS["border"], corner_radius=10
        )
        self.textbox.pack(pady=(5, 15), padx=60, fill="both", expand=True)

    def build_guide_tab(self):
        self.guide_title = ctk.CTkLabel(
            self.tab_guide, text=self.get_text("guide_title"),
            font=("Segoe UI", 26, "bold"), text_color=COLORS["accent_glow"]
        )
        self.guide_title.pack(pady=(20, 10))

        self.guide_text = ctk.CTkTextbox(
            self.tab_guide, font=("Segoe UI", 14), wrap="word",
            fg_color=COLORS["bg_dark"], text_color=COLORS["text"],
            border_width=1, border_color=COLORS["border"], corner_radius=12
        )
        self.guide_text.pack(pady=(0, 10), padx=40, fill="both", expand=True)
        self.guide_text.insert("0.0", self.get_text("guide_content"))
        self.guide_text.configure(state="disabled")

        examples_frame = ctk.CTkFrame(self.tab_guide, corner_radius=12, fg_color=COLORS["bg_card_alt"])
        examples_frame.pack(pady=(0, 20), padx=40, fill="x")

        ctk.CTkLabel(
            examples_frame, text=self.get_text("guide_examples"),
            font=("Segoe UI", 16, "bold"), text_color=COLORS["warning"]
        ).pack(pady=(12, 6))

        for key in ["example1", "example2", "example3"]:
            ctk.CTkLabel(
                examples_frame, text=self.get_text(key),
                font=("Segoe UI", 14), text_color=COLORS["text_dim"]
            ).pack(pady=4, padx=24, anchor="w")

        ctk.CTkLabel(examples_frame, text="").pack(pady=4)

    # ======================== الأحداث ========================

    def log(self, message):
        self.textbox.insert("end", f"  {message}\n")
        self.textbox.see("end")

    def update_status(self, message, color=COLORS["text"]):
        self.status.configure(text=message, text_color=color)

    def select_pdf(self):
        file_path = filedialog.askopenfilename(
            filetypes=[
                ("All Supported", "*.pdf *.png *.jpg *.jpeg *.webp *.bmp *.tiff *.tif *.gif"),
                ("PDF Files", "*.pdf"),
                ("Image Files", "*.png *.jpg *.jpeg *.webp *.bmp *.tiff *.tif *.gif")
            ]
        )
        if file_path:
            self.pdf_path = file_path
            filename = os.path.basename(file_path)
            is_image = self.converter.is_image_file(file_path)
            self.total_pages = self.converter.get_page_count(file_path)
            
            if is_image:
                self.btn_select_pdf.configure(
                    text=f"✓ {filename}  ·  صورة" if self.language == 'ar' else f"✓ {filename}  ·  Image",
                    fg_color=COLORS["success"], hover_color=COLORS["success_hover"]
                )
                # الصور مالهاش صفحات، نخفي اختيار الصفحات
                self.page_options_frame.pack_forget()
            else:
                self.btn_select_pdf.configure(
                    text=f"✓ {filename}  ·  {self.total_pages} {'صفحة' if self.language == 'ar' else 'pages'}",
                    fg_color=COLORS["success"], hover_color=COLORS["success_hover"]
                )
                self.page_options_frame.pack(fill="x", pady=(8, 0))
            
            self.btn_save_path.configure(state="normal")
            self.log(f"📁 {self.get_text('file_selected')}: {filename} ({self.total_pages})")

    def select_save_path(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel Files", "*.xlsx")])
        if file_path:
            self.save_path = file_path
            self.btn_start.configure(state="normal")
            self.btn_save_path.configure(
                text=f"✓ {os.path.basename(file_path)}",
                fg_color=COLORS["success"], hover_color=COLORS["success_hover"]
            )
            self.log(f"📂 {self.get_text('save_selected')}: {os.path.basename(file_path)}")

    # ======================== التحويل ========================

    def start_conversion_thread(self):
        if self.is_converting: return
        self.textbox.delete("0.0", "end")
        threading.Thread(target=self.process_pdf, daemon=True).start()

    def _update_progress(self, current, total, stage):
        def _do():
            if stage == "converting":
                self.update_status(f"🔄 {self.get_text('converting_pages')}", COLORS["cyan"])
                self.progress_bar.set(0)
                self.progress_label.configure(text="0%")
                self.pages_done_label.configure(text=f"0/{total}")
            
            elif stage == "extracting":
                # الاستخراج يمثل نص التقدم للصفحة
                progress = ((current - 1) + 0.5) / total if total > 0 else 0
                self.progress_bar.configure(progress_color=COLORS["progress_extract"])
                self.progress_bar.set(progress)
                self.progress_label.configure(text=f"{int(progress * 100)}%")
                self.pages_done_label.configure(text=f"{current}/{total}")
                
                self.update_status(f"🤖 {self.get_text('sending_to_ai').format(current=current, total=total)}", COLORS["accent_glow"])
                self.log(f"📄 {self.get_text('page_progress').format(current=current, total=total)}")
                
        self.after(0, _do)

    def process_pdf(self):
        start_time = time.time()
        timer_running = True
        
        def update_timer():
            if timer_running:
                mins, secs = divmod(int(time.time() - start_time), 60)
                self.timer_label.configure(text=f"⏱ {mins:02d}:{secs:02d}")
                self.after(1000, update_timer)
        
        try:
            self.is_converting = True
            self.after(0, lambda: self.btn_start.configure(state="disabled"))
            self.after(0, update_timer)
            
            status, model = self.converter.check_connection()
            if status == "disconnected": raise Exception(self.get_text("ollama_disconnected"))
            elif status == "no_model": raise Exception(self.get_text("ollama_no_model").format(model=model))
            
            self.after(0, lambda: self.log(f"✅ Ollama OK — {model}"))
            
            pages_to_extract = None
            if self.page_option.get() == "custom":
                if self.custom_entry.get().strip():
                    pages_to_extract = self.converter.parse_page_range(self.custom_entry.get(), self.total_pages)
                else:
                    self.after(0, lambda: self.log(f"⚠️ {self.get_text('no_pages_specified')}"))

            combined_csv = self.converter.extract_all_tables(self.pdf_path, pages_to_extract, progress_callback=self._update_progress)
            
            self.after(0, lambda: self.update_status(f"📊 {self.get_text('extracting_data')}", COLORS["cyan"]))
            csv_data = self.converter.process_csv_data(combined_csv)
            
            self.after(0, lambda: self.update_status(f"💾 {self.get_text('saving_file')}", COLORS["cyan"]))
            df = self.converter.save_to_excel(csv_data, self.save_path)
            
            timer_running = False
            mins, secs = divmod(int(time.time() - start_time), 60)
            
            self.after(0, lambda: self.progress_bar.set(1))
            self.after(0, lambda: self.progress_label.configure(text="100%"))
            
            result = f"✅ {'تم!' if self.language == 'ar' else 'Done!'} — {len(df.columns)} {'عمود' if self.language == 'ar' else 'cols'} × {len(df)} {'صف' if self.language == 'ar' else 'rows'} — {mins:02d}:{secs:02d}"
            self.after(0, lambda: self.update_status(result, COLORS["success"]))
            
            self.after(0, lambda: messagebox.showinfo(self.get_text("success"), self.get_text("success_msg")))

        except Exception as e:
            timer_running = False
            error_msg = str(e)
            self.after(0, lambda err=error_msg: self.update_status(f"❌ {err}", COLORS["error"]))
            self.after(0, lambda err=error_msg: self.log(f"❌ Error: {err}"))
            self.after(0, lambda err=error_msg: messagebox.showerror(self.get_text("error"), f"{err}\n\n{self.get_text('retry_msg')}"))
        finally:
            self.is_converting = False
            self.after(0, lambda: self.btn_start.configure(state="normal"))

if __name__ == "__main__":
    app = PDFtoExcelConverter()
    app.mainloop()