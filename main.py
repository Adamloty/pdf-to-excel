# main.py
# -*- coding: utf-8 -*-
import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
import sys
import threading
import time
import subprocess
import json
from config import OLLAMA_MODEL, TRANSLATIONS
from converter import PDFConverter

# --- UI Settings ---
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# --- Settings file path ---
SETTINGS_FILE = os.path.join(os.path.expanduser("~"), ".pdf_to_excel_settings.json")

# --- Color Palette (logo-inspired teal/green) ---
COLORS = {
    "bg_dark": "#0b1118",
    "bg_card": "#121a28",
    "bg_card_alt": "#1a2438",
    "border": "#1f2e45",
    "border_light": "#2d4262",
    "accent": "#2bb5a0",
    "accent_hover": "#229e8b",
    "accent_glow": "#3ee0c8",
    "success": "#22c55e",
    "success_hover": "#16a34a",
    "warning": "#f59e0b",
    "error": "#ef4444",
    "text": "#f1f5f9",
    "text_dim": "#94a3b8",
    "text_muted": "#64748b",
    "progress_bg": "#1e293b",
    "progress_fill": "#2bb5a0",
    "cyan": "#2bb5a0",
    "purple": "#8b5cf6",
}

APP_VERSION = "v4.0"


def resource_path(relative_path):
    """Get correct path for files when packaged as .exe"""
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)


def format_file_size(size_bytes):
    """Format bytes to human-readable string"""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.1f} MB"


class PDFtoExcelConverter(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("PDF to Excel Converter Pro -- Solver Bro")
        self.configure(fg_color=COLORS["bg_dark"])

        try:
            icon_path = resource_path(os.path.join("assets", "logo.ico"))
            if os.path.exists(icon_path):
                self.iconbitmap(icon_path)
        except Exception:
            pass

        # Load logo for UI
        self.logo_image = None
        try:
            from PIL import Image
            logo_path = resource_path(os.path.join("assets", "logo.ico"))
            if os.path.exists(logo_path):
                pil_img = Image.open(logo_path).resize((44, 44), Image.LANCZOS)
                self.logo_image = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(44, 44))
        except Exception:
            pass

        # State
        self.pdf_path = ""
        self.save_path = ""
        self.total_pages = 0
        self.converter = PDFConverter()
        self.translations = TRANSLATIONS
        self.is_converting = False
        self.page_option = ctk.StringVar(value="all")
        self.session_count = 0         # Conversion counter this session
        self.last_result_df = None     # Last result for clipboard
        self.last_csv_data = None      # Raw CSV for clipboard

        # Load saved settings
        self.settings = self._load_settings()
        self.language = self.settings.get("language", "ar")
        self.auto_open = ctk.BooleanVar(value=self.settings.get("auto_open", True))
        self.export_format = ctk.StringVar(value=self.settings.get("export_format", "xlsx"))

        # Window geometry
        saved_geo = self.settings.get("geometry", "1050x860")
        self.geometry(saved_geo)
        self.minsize(850, 750)

        self.build_ui()
        self.after(500, self.check_ollama_status)

        # Save settings on close
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ======================== Settings ========================

    def _load_settings(self):
        try:
            if os.path.exists(SETTINGS_FILE):
                with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return {}

    def _save_settings(self):
        try:
            self.settings["language"] = self.language
            self.settings["auto_open"] = self.auto_open.get()
            self.settings["export_format"] = self.export_format.get()
            self.settings["geometry"] = self.geometry()
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(self.settings, f)
        except Exception:
            pass

    def _on_close(self):
        self._save_settings()
        self.destroy()

    # ======================== Language ========================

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
        self.auto_open_check.configure(
            text="Open file after conversion" if self.language == "en" else "فتح الملف بعد التحويل"
        )
        self.guide_title.configure(text=self.get_text("guide_title"))
        self.guide_text.configure(state="normal")
        self.guide_text.delete("0.0", "end")
        self.guide_text.insert("0.0", self.get_text("guide_content"))
        self.guide_text.configure(state="disabled")
        self._update_status_bar()
        self.check_ollama_status()

    # ======================== Ollama ========================

    def check_ollama_status(self):
        def _check():
            status, model = self.converter.check_connection()
            self.after(0, lambda: self._update_ollama_status(status, model))
        threading.Thread(target=_check, daemon=True).start()

    def _update_ollama_status(self, status, _model):
        if status == "connected":
            text = self.get_text("ollama_connected")
            color = COLORS["success"]
        elif status == "no_model":
            text = self.get_text("ollama_no_model")
            color = COLORS["warning"]
        else:
            text = self.get_text("ollama_disconnected")
            color = COLORS["error"]
        self.ollama_dot.configure(fg_color=color)
        self.ollama_label.configure(text=text, text_color=color)

    # ======================== Build UI ========================

    def build_ui(self):
        # Top bar
        top_bar = ctk.CTkFrame(self, fg_color="transparent", height=50)
        top_bar.pack(fill="x", padx=30, pady=(10, 4))
        top_bar.pack_propagate(False)

        # Connection status
        ollama_frame = ctk.CTkFrame(
            top_bar, fg_color=COLORS["bg_card"], corner_radius=25,
            height=40, border_width=1, border_color=COLORS["border"]
        )
        ollama_frame.pack(side="left", pady=4)
        ollama_frame.pack_propagate(False)

        self.ollama_dot = ctk.CTkFrame(
            ollama_frame, width=10, height=10, corner_radius=5,
            fg_color=COLORS["text_muted"]
        )
        self.ollama_dot.pack(side="left", padx=(16, 8), pady=14)

        self.ollama_label = ctk.CTkLabel(
            ollama_frame, text="Checking...",
            font=("Segoe UI", 11, "bold"), text_color=COLORS["text_muted"]
        )
        self.ollama_label.pack(side="left", padx=(0, 6))

        btn_refresh = ctk.CTkButton(
            ollama_frame, text="R", command=self.check_ollama_status,
            width=26, height=26, font=("Segoe UI", 11, "bold"),
            fg_color="transparent", hover_color=COLORS["border_light"],
            text_color=COLORS["text_dim"], corner_radius=13
        )
        btn_refresh.pack(side="left", padx=(0, 8))

        # Language toggle
        self.btn_language = ctk.CTkButton(
            top_bar, text=self.get_text("language"), command=self.toggle_language,
            width=70, height=34, font=("Segoe UI", 12, "bold"),
            fg_color=COLORS["bg_card"], hover_color=COLORS["border_light"],
            text_color=COLORS["text"], corner_radius=17,
            border_width=1, border_color=COLORS["border"]
        )
        self.btn_language.pack(side="right", pady=4)

        # Tab view
        self.tabview = ctk.CTkTabview(
            self, width=950, corner_radius=14,
            fg_color=COLORS["bg_card"],
            segmented_button_fg_color=COLORS["bg_dark"],
            segmented_button_selected_color=COLORS["accent"],
            segmented_button_unselected_color=COLORS["bg_card_alt"],
            segmented_button_selected_hover_color=COLORS["accent_hover"],
            segmented_button_unselected_hover_color=COLORS["border_light"]
        )
        self.tabview.pack(pady=6, padx=30, fill="both", expand=True)

        self.tab_converter = self.tabview.add(self.get_text("converter_tab"))
        self.tab_guide = self.tabview.add(self.get_text("guide_tab"))
        self.tab_converter.configure(fg_color=COLORS["bg_card"])
        self.tab_guide.configure(fg_color=COLORS["bg_card"])

        self.build_converter_tab()
        self.build_guide_tab()

        # ======= Bottom status bar =======
        self.status_bar = ctk.CTkFrame(self, fg_color=COLORS["bg_card_alt"], height=28, corner_radius=0)
        self.status_bar.pack(fill="x", side="bottom")
        self.status_bar.pack_propagate(False)

        self.status_bar_left = ctk.CTkLabel(
            self.status_bar, text=f"Solver Bro  |  {APP_VERSION}",
            font=("Consolas", 10), text_color=COLORS["text_muted"]
        )
        self.status_bar_left.pack(side="left", padx=16)

        self.status_bar_right = ctk.CTkLabel(
            self.status_bar, text="",
            font=("Consolas", 10), text_color=COLORS["text_muted"]
        )
        self.status_bar_right.pack(side="right", padx=16)
        self._update_status_bar()

    def _update_status_bar(self):
        if self.language == "en":
            txt = f"Converted: {self.session_count} files this session"
        else:
            txt = f"تم تحويل: {self.session_count} ملف في هذه الجلسة"
        self.status_bar_right.configure(text=txt)

    def build_converter_tab(self):
        scroll_frame = ctk.CTkScrollableFrame(
            self.tab_converter, fg_color="transparent",
            scrollbar_button_color=COLORS["border_light"],
            scrollbar_button_hover_color=COLORS["accent"]
        )
        scroll_frame.pack(fill="both", expand=True)

        # ======= Header with logo =======
        header_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        header_frame.pack(pady=(12, 4))

        if self.logo_image:
            logo_lbl = ctk.CTkLabel(header_frame, image=self.logo_image, text="")
            logo_lbl.pack(side="left", padx=(0, 10))

        text_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        text_frame.pack(side="left")

        self.label = ctk.CTkLabel(
            text_frame, text=self.get_text("title"),
            font=("Segoe UI", 26, "bold"), text_color=COLORS["text"]
        )
        self.label.pack(anchor="w")

        self.info_label = ctk.CTkLabel(
            text_frame, text=self.get_text("info"),
            font=("Segoe UI", 12), text_color=COLORS["cyan"]
        )
        self.info_label.pack(anchor="w")

        ctk.CTkFrame(scroll_frame, height=1, fg_color=COLORS["border"]).pack(padx=80, fill="x", pady=(4, 0))

        # ======= Controls =======
        content_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        content_frame.pack(fill="x", padx=55, pady=10)

        # Step 1
        self.btn_select_pdf = ctk.CTkButton(
            content_frame, text=self.get_text("step1"), command=self.select_pdf,
            height=48, font=("Segoe UI", 14, "bold"),
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            corner_radius=10
        )
        self.btn_select_pdf.pack(fill="x", pady=(0, 5))

        # File info label
        self.file_info_label = ctk.CTkLabel(
            content_frame, text="",
            font=("Segoe UI", 11), text_color=COLORS["text_muted"]
        )

        # Step 2
        self.btn_save_path = ctk.CTkButton(
            content_frame, text=self.get_text("step2"), command=self.select_save_path,
            state="disabled", height=48, font=("Segoe UI", 14, "bold"),
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            corner_radius=10
        )
        self.btn_save_path.pack(fill="x", pady=(0, 5))

        # Page options
        self.page_options_frame = ctk.CTkFrame(
            content_frame, fg_color=COLORS["bg_card_alt"],
            corner_radius=10, border_width=1, border_color=COLORS["border"]
        )
        self.page_options_frame.pack(fill="x", pady=(4, 0))

        self.page_label = ctk.CTkLabel(
            self.page_options_frame, text=self.get_text("page_range"),
            font=("Segoe UI", 12, "bold"), text_color=COLORS["cyan"]
        )
        self.page_label.pack(pady=(8, 3))

        radio_frame = ctk.CTkFrame(self.page_options_frame, fg_color="transparent")
        radio_frame.pack(fill="x", padx=18)

        self.radio_all = ctk.CTkRadioButton(
            radio_frame, text=self.get_text("all_pages"),
            variable=self.page_option, value="all",
            command=self._on_page_option_change,
            font=("Segoe UI", 12, "bold"), fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"]
        )
        self.radio_all.pack(pady=2, anchor="w")

        self.radio_custom = ctk.CTkRadioButton(
            radio_frame, text=self.get_text("custom_range"),
            variable=self.page_option, value="custom",
            command=self._on_page_option_change,
            font=("Segoe UI", 12, "bold"), fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"]
        )
        self.radio_custom.pack(pady=2, anchor="w")

        self.custom_entry = ctk.CTkEntry(
            self.page_options_frame, placeholder_text=self.get_text("enter_range"),
            font=("Segoe UI", 12), height=36, corner_radius=8,
            fg_color=COLORS["bg_dark"], border_color=COLORS["border"],
            text_color=COLORS["text"]
        )

        # ======= Options row =======
        options_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        options_frame.pack(fill="x", pady=(6, 0))

        # Export format
        format_frame = ctk.CTkFrame(options_frame, fg_color="transparent")
        format_frame.pack(side="left")

        fmt_label = ctk.CTkLabel(
            format_frame,
            text="Format:" if self.language == "en" else "الصيغة:",
            font=("Segoe UI", 11, "bold"), text_color=COLORS["text_dim"]
        )
        fmt_label.pack(side="left", padx=(0, 6))

        self.format_menu = ctk.CTkOptionMenu(
            format_frame, values=["xlsx", "csv"],
            variable=self.export_format,
            width=80, height=30, font=("Segoe UI", 11),
            fg_color=COLORS["bg_card_alt"], button_color=COLORS["accent"],
            button_hover_color=COLORS["accent_hover"],
            dropdown_fg_color=COLORS["bg_card"],
            dropdown_hover_color=COLORS["accent"],
            corner_radius=8
        )
        self.format_menu.pack(side="left")

        # Auto-open checkbox
        self.auto_open_check = ctk.CTkCheckBox(
            options_frame,
            text="Open file after conversion" if self.language == "en" else "فتح الملف بعد التحويل",
            variable=self.auto_open,
            font=("Segoe UI", 11, "bold"),
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            text_color=COLORS["text_dim"], corner_radius=4
        )
        self.auto_open_check.pack(side="right")

        # ======= Start + Cancel =======
        btn_row = ctk.CTkFrame(content_frame, fg_color="transparent")
        btn_row.pack(fill="x", pady=(8, 0))

        self.btn_start = ctk.CTkButton(
            btn_row, text=self.get_text("step3"), command=self.start_conversion_thread,
            state="disabled", height=52, font=("Segoe UI", 16, "bold"),
            fg_color=COLORS["success"], hover_color=COLORS["success_hover"],
            corner_radius=10
        )
        self.btn_start.pack(side="left", fill="x", expand=True, padx=(0, 4))

        self.btn_cancel = ctk.CTkButton(
            btn_row, text="X", command=self.cancel_conversion,
            width=52, height=52, font=("Segoe UI", 17, "bold"),
            fg_color=COLORS["error"], hover_color="#dc2626",
            corner_radius=10, state="disabled"
        )
        self.btn_cancel.pack(side="right", padx=(4, 0))

        ctk.CTkFrame(scroll_frame, height=1, fg_color=COLORS["border"]).pack(padx=80, fill="x", pady=(6, 4))

        # ======= Progress =======
        progress_card = ctk.CTkFrame(
            scroll_frame, fg_color=COLORS["bg_card_alt"],
            corner_radius=12, border_width=1, border_color=COLORS["border"]
        )
        progress_card.pack(fill="x", padx=55, pady=6)

        self.status = ctk.CTkLabel(
            progress_card, text=self.get_text("waiting"),
            font=("Segoe UI", 13, "bold"), text_color=COLORS["text_dim"]
        )
        self.status.pack(pady=(8, 4))

        progress_inner = ctk.CTkFrame(progress_card, fg_color="transparent")
        progress_inner.pack(fill="x", padx=18, pady=(0, 4))

        self.progress_bar = ctk.CTkProgressBar(
            progress_inner, mode="determinate", height=12, corner_radius=6,
            progress_color=COLORS["progress_fill"], fg_color=COLORS["progress_bg"]
        )
        self.progress_bar.pack(fill="x", side="left", expand=True, padx=(0, 10))
        self.progress_bar.set(0)

        self.progress_label = ctk.CTkLabel(
            progress_inner, text="0%", font=("Consolas", 11, "bold"),
            text_color=COLORS["text"], width=40
        )
        self.progress_label.pack(side="right")

        stats_frame = ctk.CTkFrame(progress_card, fg_color="transparent")
        stats_frame.pack(fill="x", padx=18, pady=(0, 8))

        self.timer_label = ctk.CTkLabel(
            stats_frame, text="00:00", font=("Consolas", 10),
            text_color=COLORS["cyan"]
        )
        self.timer_label.pack(side="left")

        self.eta_label = ctk.CTkLabel(
            stats_frame, text="", font=("Consolas", 10),
            text_color=COLORS["purple"]
        )
        self.eta_label.pack(side="left", padx=(12, 0))

        self.pages_done_label = ctk.CTkLabel(
            stats_frame, text="", font=("Segoe UI", 10, "bold"),
            text_color=COLORS["text_dim"]
        )
        self.pages_done_label.pack(side="right")

        # ======= Action buttons (after conversion) =======
        self.action_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")

        btn_actions_inner = ctk.CTkFrame(self.action_frame, fg_color="transparent")
        btn_actions_inner.pack(fill="x", padx=55)

        self.btn_open_file = ctk.CTkButton(
            btn_actions_inner, text="Open File" if self.language == "en" else "فتح الملف",
            command=self._open_output_file,
            height=34, font=("Segoe UI", 12, "bold"),
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            corner_radius=8
        )
        self.btn_open_file.pack(side="left", fill="x", expand=True, padx=(0, 3))

        self.btn_open_folder = ctk.CTkButton(
            btn_actions_inner, text="Open Folder" if self.language == "en" else "فتح المجلد",
            command=self._open_output_folder,
            height=34, font=("Segoe UI", 12, "bold"),
            fg_color=COLORS["border_light"], hover_color=COLORS["border"],
            corner_radius=8
        )
        self.btn_open_folder.pack(side="left", fill="x", expand=True, padx=(3, 3))

        self.btn_copy_data = ctk.CTkButton(
            btn_actions_inner, text="Copy Data" if self.language == "en" else "نسخ البيانات",
            command=self._copy_to_clipboard,
            height=34, font=("Segoe UI", 12, "bold"),
            fg_color=COLORS["purple"], hover_color="#7c3aed",
            corner_radius=8
        )
        self.btn_copy_data.pack(side="left", fill="x", expand=True, padx=(3, 0))

        # ======= Log =======
        self.textbox = ctk.CTkTextbox(
            scroll_frame, height=90, font=("Consolas", 10),
            fg_color=COLORS["bg_dark"], text_color=COLORS["text_dim"],
            border_width=1, border_color=COLORS["border"], corner_radius=8
        )
        self.textbox.pack(pady=(4, 10), padx=55, fill="x")

    def build_guide_tab(self):
        self.guide_title = ctk.CTkLabel(
            self.tab_guide, text=self.get_text("guide_title"),
            font=("Segoe UI", 22, "bold"), text_color=COLORS["accent_glow"]
        )
        self.guide_title.pack(pady=(14, 6))

        self.guide_text = ctk.CTkTextbox(
            self.tab_guide, font=("Segoe UI", 12), wrap="word",
            fg_color=COLORS["bg_dark"], text_color=COLORS["text"],
            border_width=1, border_color=COLORS["border"], corner_radius=10
        )
        self.guide_text.pack(pady=(0, 6), padx=36, fill="both", expand=True)
        self.guide_text.insert("0.0", self.get_text("guide_content"))
        self.guide_text.configure(state="disabled")

        examples_frame = ctk.CTkFrame(
            self.tab_guide, corner_radius=10, fg_color=COLORS["bg_card_alt"]
        )
        examples_frame.pack(pady=(0, 14), padx=36, fill="x")

        ctk.CTkLabel(
            examples_frame, text=self.get_text("guide_examples"),
            font=("Segoe UI", 14, "bold"), text_color=COLORS["warning"]
        ).pack(pady=(8, 4))

        for key in ["example1", "example2", "example3"]:
            ctk.CTkLabel(
                examples_frame, text=self.get_text(key),
                font=("Segoe UI", 12), text_color=COLORS["text_dim"]
            ).pack(pady=2, padx=20, anchor="w")

        ctk.CTkLabel(examples_frame, text="").pack(pady=3)

    # ======================== Events ========================

    def log(self, message):
        self.textbox.insert("end", f"  {message}\n")
        self.textbox.see("end")

    def update_status(self, message, color=None):
        if color is None:
            color = COLORS["text"]
        self.status.configure(text=message, text_color=color)

    def _on_page_option_change(self):
        if self.page_option.get() == "custom":
            self.custom_entry.pack(pady=(3, 8), padx=18, fill="x")
        else:
            self.custom_entry.pack_forget()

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

            # File size
            try:
                fsize = os.path.getsize(file_path)
                size_str = format_file_size(fsize)
            except Exception:
                size_str = ""

            self.page_option.set("all")
            self.custom_entry.delete(0, "end")
            self.custom_entry.pack_forget()

            # Hide action buttons from previous conversion
            self.action_frame.pack_forget()

            if is_image:
                tag = 'Image' if self.language == 'en' else '\u0635\u0648\u0631\u0629'
                self.btn_select_pdf.configure(
                    text=f"[V] {filename}  -  {tag}",
                    fg_color=COLORS["success"], hover_color=COLORS["success_hover"]
                )
                self.page_options_frame.pack_forget()
            else:
                tag = 'pages' if self.language == 'en' else '\u0635\u0641\u062d\u0629'
                self.btn_select_pdf.configure(
                    text=f"[V] {filename}  -  {self.total_pages} {tag}",
                    fg_color=COLORS["success"], hover_color=COLORS["success_hover"]
                )
                self.page_options_frame.pack(fill="x", pady=(4, 0))

            # Show file info
            if size_str:
                ext = os.path.splitext(filename)[1].upper()
                info = f"{ext} | {size_str} | {self.total_pages} {'pages' if self.language == 'en' else '\u0635\u0641\u062d\u0629'}"
                self.file_info_label.configure(text=info)
                self.file_info_label.pack(pady=(0, 4))
            else:
                self.file_info_label.pack_forget()

            self.btn_save_path.configure(state="normal")
            self.log(f"{self.get_text('file_selected')}: {filename} ({self.total_pages})")

    def select_save_path(self):
        fmt = self.export_format.get()
        if fmt == "csv":
            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv", filetypes=[("CSV Files", "*.csv")]
            )
        else:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".xlsx", filetypes=[("Excel Files", "*.xlsx")]
            )
        if file_path:
            self.save_path = file_path
            self.btn_start.configure(state="normal")
            self.btn_save_path.configure(
                text=f"[V] {os.path.basename(file_path)}",
                fg_color=COLORS["success"], hover_color=COLORS["success_hover"]
            )
            self.log(f"{self.get_text('save_selected')}: {os.path.basename(file_path)}")

    # ======================== Post-conversion actions ========================

    def _open_output_file(self):
        if self.save_path and os.path.exists(self.save_path):
            os.startfile(self.save_path)

    def _open_output_folder(self):
        if self.save_path and os.path.exists(self.save_path):
            folder = os.path.dirname(self.save_path)
            subprocess.Popen(f'explorer /select,"{self.save_path}"')

    def _copy_to_clipboard(self):
        if self.last_csv_data:
            self.clipboard_clear()
            self.clipboard_append(self.last_csv_data.replace("|", "\t"))
            copied_txt = "Copied!" if self.language == "en" else "تم النسخ!"
            self.btn_copy_data.configure(text=copied_txt)
            self.after(2000, lambda: self.btn_copy_data.configure(
                text="Copy Data" if self.language == "en" else "نسخ البيانات"
            ))

    # ======================== Conversion ========================

    def cancel_conversion(self):
        self.converter.cancelled = True
        self.btn_cancel.configure(state="disabled")
        self.log("-- Cancelled --")

    def start_conversion_thread(self):
        if self.is_converting:
            return
        self.textbox.delete("0.0", "end")
        self.converter.cancelled = False
        self.action_frame.pack_forget()
        self.eta_label.configure(text="")
        threading.Thread(target=self.process_pdf, daemon=True).start()

    def _update_progress(self, current, total, stage):
        def _do():
            if stage == "converting":
                self.update_status(self.get_text('converting_pages'), COLORS["cyan"])
                self.progress_bar.set(0)
                self.progress_label.configure(text="0%")
                self.pages_done_label.configure(text="")
            elif stage == "extracting":
                progress = current / total if total > 0 else 0
                self.progress_bar.set(progress)
                pct = int(progress * 100)
                self.progress_label.configure(text=f"{pct}%")
                self.pages_done_label.configure(text=f"{current}/{total}")
                self.update_status(
                    self.get_text('sending_to_ai').format(current=current, total=total),
                    COLORS["accent_glow"]
                )
                self.log(self.get_text('page_progress').format(current=current, total=total))
        self.after(0, _do)

    def _set_converting_ui(self, active):
        if active:
            self.btn_start.configure(state="disabled")
            self.btn_cancel.configure(state="normal")
            self.btn_select_pdf.configure(state="disabled")
            self.btn_save_path.configure(state="disabled")
            self.format_menu.configure(state="disabled")
        else:
            self.btn_start.configure(state="normal")
            self.btn_cancel.configure(state="disabled")
            self.btn_select_pdf.configure(state="normal")
            self.btn_save_path.configure(state="normal")
            self.format_menu.configure(state="normal")

    def process_pdf(self):
        start_time = time.time()
        timer_running = True
        page_times = []  # Track time per page for ETA

        def update_timer():
            if timer_running:
                elapsed = int(time.time() - start_time)
                mins, secs = divmod(elapsed, 60)
                self.timer_label.configure(text=f"{mins:02d}:{secs:02d}")

                # Calculate ETA
                if page_times:
                    avg_time = sum(page_times) / len(page_times)
                    remaining_pages = self.total_pages - len(page_times)
                    if remaining_pages > 0:
                        eta_secs = int(avg_time * remaining_pages)
                        eta_m, eta_s = divmod(eta_secs, 60)
                        eta_txt = f"ETA ~{eta_m:02d}:{eta_s:02d}" if self.language == "en" else f"متبقي ~{eta_m:02d}:{eta_s:02d}"
                        self.eta_label.configure(text=eta_txt)

                self.after(1000, update_timer)

        original_callback = self._update_progress

        def track_progress(current, total, stage):
            if stage == "extracting" and current > 0:
                elapsed = time.time() - start_time
                page_times.append(elapsed / current)
            original_callback(current, total, stage)

        try:
            self.is_converting = True
            self.after(0, lambda: self._set_converting_ui(True))
            self.after(0, update_timer)

            status, _model = self.converter.check_connection()
            if status == "disconnected":
                raise Exception(self.get_text("ollama_disconnected"))
            elif status == "no_model":
                raise Exception(self.get_text("ollama_no_model"))

            conn_txt = "Connected" if self.language == "en" else "تم الاتصال"
            self.after(0, lambda: self.log(conn_txt))

            pages_to_extract = None
            if self.page_option.get() == "custom":
                if self.custom_entry.get().strip():
                    pages_to_extract = self.converter.parse_page_range(
                        self.custom_entry.get(), self.total_pages
                    )
                else:
                    self.after(0, lambda: self.log(self.get_text('no_pages_specified')))

            combined_csv = self.converter.extract_all_tables(
                self.pdf_path, pages_to_extract, progress_callback=track_progress
            )

            self.after(0, lambda: self.update_status(
                self.get_text('extracting_data'), COLORS["cyan"]
            ))
            csv_data = self.converter.process_csv_data(combined_csv)
            self.last_csv_data = csv_data

            self.after(0, lambda: self.update_status(
                self.get_text('saving_file'), COLORS["cyan"]
            ))

            # Save based on format
            fmt = self.export_format.get()
            if fmt == "csv":
                df = self.converter.save_to_csv(csv_data, self.save_path)
            else:
                df = self.converter.save_to_excel(csv_data, self.save_path)

            self.last_result_df = df

            timer_running = False
            mins, secs = divmod(int(time.time() - start_time), 60)

            self.after(0, lambda: self.progress_bar.set(1))
            self.after(0, lambda: self.progress_label.configure(text="100%"))
            self.after(0, lambda: self.eta_label.configure(text=""))

            cols = len(df.columns)
            rows = len(df)
            done_txt = 'Done!' if self.language == 'en' else '\u062a\u0645!'
            col_txt = 'cols' if self.language == 'en' else '\u0639\u0645\u0648\u062f'
            row_txt = 'rows' if self.language == 'en' else '\u0635\u0641'
            result = f"{done_txt} -- {cols} {col_txt} x {rows} {row_txt} -- {mins:02d}:{secs:02d}"
            self.after(0, lambda: self.update_status(result, COLORS["success"]))

            # Update session counter
            self.session_count += 1
            self.after(0, self._update_status_bar)

            # Show action buttons
            self.after(0, lambda: self.action_frame.pack(fill="x", pady=(4, 0)))

            # Auto-open
            if self.auto_open.get():
                try:
                    os.startfile(self.save_path)
                except Exception:
                    pass

            # Sound notification
            try:
                import winsound
                winsound.MessageBeep(winsound.MB_ICONASTERISK)
            except Exception:
                pass

            self.after(0, lambda: messagebox.showinfo(
                self.get_text("success"), self.get_text("success_msg")
            ))

        except Exception as e:
            timer_running = False
            error_msg = str(e)
            self.after(0, lambda err=error_msg: self.update_status(err, COLORS["error"]))
            self.after(0, lambda err=error_msg: self.log(f"Error: {err}"))
            self.after(0, lambda: self.eta_label.configure(text=""))
            if 'cancel' not in error_msg.lower() and '\u0625\u0644\u063a\u0627\u0621' not in error_msg:
                self.after(0, lambda err=error_msg: messagebox.showerror(
                    self.get_text("error"), f"{err}\n\n{self.get_text('retry_msg')}"
                ))
        finally:
            self.is_converting = False
            self.after(0, lambda: self._set_converting_ui(False))


if __name__ == "__main__":
    app = PDFtoExcelConverter()
    app.mainloop()