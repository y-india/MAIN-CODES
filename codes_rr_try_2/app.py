"""ResumeRefresh: compact always-on-top desktop application.

The application keeps the original ResumeRefresh workflow and file-handling
behavior, uses a compact floating PySide6 window, and expands only on the
resume-comparison screen. The comparison workspace is white with dark headings.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Callable

from PySide6.QtCore import Qt, QTimer, QSize
from PySide6.QtGui import QImage, QPixmap, QFont
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None

try:
    from docx import Document
except ImportError:
    Document = None


APP_TITLE = "ResumeRefresh"

# Resource files are stored in the Res folder beside this app.py file.
# Relative paths are resolved from this file, not from the terminal's
# working directory, so the app also works when launched from VS Code.
APP_DIR = Path(__file__).resolve().parent
CURRENT_RESUME_PDF_PATH = r"D:\Github_Connected\MAIN-CODES\codes_rr_try_2\Res\YUVRAJ_RESUME.pdf"
UPDATED_RESUME_PDF_PATH = r"D:\Github_Connected\MAIN-CODES\codes_rr_try_2\Res\Yuvraj_Rana_Business_Analyst_Resume.pdf"
WHAT_CHANGED_TEXT_PATH = r"D:\Github_Connected\MAIN-CODES\codes_rr_try_2\Res\the_text_file.txt"

# Original application palette.
BG = "#080D16"
SURFACE = "#121E2E"
INK = "#F7FAFF"
MUTED = "#C8D5E7"
ACCENT = "#398BFF"
ACCENT_HOVER = "#62A4FF"
BORDER = "#315F96"
FIELD = "#0C1727"
SUCCESS = "#5BE0B1"
PREVIEW_BG = "#101E30"
SECONDARY = "#23466D"
SECONDARY_HOVER = "#315B89"
PROGRESS_TRACK = "#234E7E"
FONT = "Segoe UI"


APP_STYLE = f"""
QMainWindow, QWidget#appRoot {{
    background: {BG};
    color: {INK};
    font-family: '{FONT}';
    font-size: 10pt;
}}
QFrame#titleBar {{
    background: {SURFACE};
    border-bottom: 1px solid {BORDER};
}}
QLabel#brandMark {{
    color: white;
    background: {ACCENT};
    border-radius: 7px;
    font-size: 17pt;
    font-weight: 700;
    min-width: 34px;
    min-height: 34px;
    max-width: 34px;
    max-height: 34px;
}}
QLabel#appTitle {{ font-size: 12pt; font-weight: 700; color: {INK}; }}
QLabel#appSubtitle {{ font-size: 7pt; font-weight: 700; color: {ACCENT_HOVER}; }}
QPushButton {{
    color: {INK}; background: {SECONDARY}; border: 1px solid {BORDER};
    border-radius: 8px; padding: 9px 13px; font-weight: 600;
}}
QPushButton:hover {{ background: {SECONDARY_HOVER}; }}
QPushButton:pressed {{ background: {ACCENT}; }}
QPushButton#primaryButton {{ background: {ACCENT}; border-color: {ACCENT}; color: white; }}
QPushButton#primaryButton:hover {{ background: {ACCENT_HOVER}; }}
QPushButton#titleButton {{
    background: transparent; border: none; color: {MUTED};
    min-width: 27px; max-width: 27px; min-height: 26px; max-height: 26px;
    padding: 0; font-size: 12pt;
}}
QPushButton#titleButton:hover {{ background: {SECONDARY}; color: white; }}
QPushButton#pinButton {{
    background: {FIELD}; border: 1px solid {BORDER}; color: {ACCENT_HOVER};
    padding: 5px 9px; font-size: 8pt;
}}
QFrame#card {{ background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 12px; }}
QLabel#pageTitle {{ font-size: 19pt; font-weight: 700; color: #101828; }}
QLabel#pageSubtitle {{ font-size: 9pt; color: #344054; }}
QLabel#fieldLabel {{ font-size: 9pt; font-weight: 700; color: {INK}; }}
QLabel#hintLabel {{ font-size: 8pt; color: {MUTED}; }}
QLineEdit, QTextEdit {{
    background: {FIELD}; color: {INK}; border: 1px solid {BORDER};
    border-radius: 7px; padding: 9px; selection-background-color: {ACCENT};
}}
QLineEdit:focus, QTextEdit:focus {{ border: 1px solid {ACCENT_HOVER}; }}
QTextEdit {{ font-size: 9pt; }}
QScrollArea {{ border: none; background: #FFFFFF; }}
QAbstractScrollArea::viewport {{ background: #FFFFFF; }}
QWidget#pageHost {{
    background: #FFFFFF;
    color: #111111;
    border: 1px solid #17202D;
}}
QScrollBar:vertical {{
    background: {BG}; width: 9px; margin: 0; border: none;
}}
QScrollBar::handle:vertical {{ background: {SECONDARY}; min-height: 25px; border-radius: 4px; }}
QScrollBar::handle:vertical:hover {{ background: {ACCENT}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QProgressBar {{
    background: {PROGRESS_TRACK}; border: none; border-radius: 6px;
    min-height: 12px; max-height: 12px;
}}
QProgressBar::chunk {{ background: {ACCENT}; border-radius: 6px; }}
"""


def extract_text_from_file(file_path: str | Path) -> str:
    """Read text from PDF, DOCX, or plain-text resume files."""
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        if fitz is None:
            raise RuntimeError("PDF reading requires PyMuPDF. Install it with: pip install pymupdf")
        with fitz.open(path) as document:
            return "\n".join(page.get_text("text") for page in document).strip()

    if suffix == ".docx":
        if Document is None:
            raise RuntimeError("DOCX reading requires python-docx. Install it with: pip install python-docx")
        doc = Document(path)
        parts = [paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                parts.append(" | ".join(cell.text.strip() for cell in row.cells if cell.text.strip()))
        return "\n".join(parts).strip()

    if suffix in {".txt", ".md", ".rtf"}:
        return path.read_text(encoding="utf-8", errors="replace").strip()

    raise ValueError("Choose a PDF, DOCX, TXT, MD, or RTF file.")


class ResumeRefreshApp(QMainWindow):
    """Compact floating UI that expands for the PDF comparison screen."""

    COMPACT_SIZE = QSize(450, 620)
    COMPARISON_SIZE = QSize(1080, 780)

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setMinimumSize(390, 520)
        self.resize(self.COMPACT_SIZE)
        self.setStyleSheet(APP_STYLE)

        self.profile = {"name": "", "email": "", "social": "", "about": ""}
        self.history_resume_path: Path | None = None
        self.history_resume_text = ""
        self.current_resume_text = ""
        self.job_description = ""
        self.output_old_pdf: Path | None = None
        self.output_new_pdf: Path | None = None
        self.output_changes = ""
        self.preview_old_pdf_path: Path | None = None
        self.preview_new_pdf_path: Path | None = None
        self._transition_timer: QTimer | None = None
        self._pinned = True
        self._drag_offset = None

        self._build_shell()
        self.center_window()
        self.show_welcome()

    # ------------------------------ Window shell ------------------------------
    def _build_shell(self) -> None:
        root = QWidget()
        root.setObjectName("appRoot")
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self.title_bar = QFrame()
        self.title_bar.setObjectName("titleBar")
        self.title_bar.setFixedHeight(62)
        header = QHBoxLayout(self.title_bar)
        header.setContentsMargins(14, 8, 10, 8)
        header.setSpacing(9)

        logo = QLabel("R")
        logo.setObjectName("brandMark")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.addWidget(logo)

        brand_box = QVBoxLayout()
        brand_box.setSpacing(1)
        title = QLabel(APP_TITLE)
        title.setObjectName("appTitle")
        subtitle = QLabel("CAREER WORKSPACE")
        subtitle.setObjectName("appSubtitle")
        brand_box.addWidget(title)
        brand_box.addWidget(subtitle)
        header.addLayout(brand_box)
        header.addStretch(1)

        self.pin_button = QPushButton("PINNED")
        self.pin_button.setObjectName("pinButton")
        self.pin_button.setToolTip("Keep this window above other windows")
        self.pin_button.clicked.connect(self.toggle_pin)
        header.addWidget(self.pin_button)

        minimize_button = QPushButton("−")
        minimize_button.setObjectName("titleButton")
        minimize_button.setToolTip("Minimize")
        minimize_button.clicked.connect(self.showMinimized)
        header.addWidget(minimize_button)

        close_button = QPushButton("×")
        close_button.setObjectName("titleButton")
        close_button.setToolTip("Close")
        close_button.clicked.connect(self.close)
        header.addWidget(close_button)

        self.title_bar.mousePressEvent = self._title_mouse_press  # type: ignore[method-assign]
        self.title_bar.mouseMoveEvent = self._title_mouse_move  # type: ignore[method-assign]
        outer.addWidget(self.title_bar)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        outer.addWidget(self.scroll, 1)
        self._new_page_host()

    def _new_page_host(self) -> None:
        old = self.scroll.takeWidget()
        if old is not None:
            old.deleteLater()
        self.page_host = QWidget()
        self.page_host.setObjectName("pageHost")
        self.page_layout = QVBoxLayout(self.page_host)
        self.page_layout.setContentsMargins(22, 20, 22, 24)
        self.page_layout.setSpacing(14)
        self.scroll.setWidget(self.page_host)

    def _title_mouse_press(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def _title_mouse_move(self, event) -> None:
        if self._drag_offset is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        self._drag_offset = None
        super().mouseReleaseEvent(event)

    def center_window(self) -> None:
        screen = QApplication.primaryScreen()
        if screen is None:
            return
        available = screen.availableGeometry()
        x = available.x() + (available.width() - self.width()) // 2
        y = available.y() + (available.height() - self.height()) // 2
        self.move(x, y)

    def position_compact_window(self) -> None:
        """Place the small panel near the top-right, like a browser popup."""
        screen = QApplication.primaryScreen()
        if screen is None:
            return
        available = screen.availableGeometry()
        margin = 22
        x = available.x() + available.width() - self.width() - margin
        y = available.y() + margin
        self.move(x, y)

    def set_compact_mode(self) -> None:
        self.setMinimumSize(390, 520)
        self.setMaximumSize(600, 820)
        self.resize(self.COMPACT_SIZE)
        self.position_compact_window()

    def set_comparison_mode(self) -> None:
        screen = QApplication.primaryScreen()
        available = screen.availableGeometry() if screen else None
        if available:
            width = min(self.COMPARISON_SIZE.width(), max(860, available.width() - 40))
            height = min(self.COMPARISON_SIZE.height(), max(620, available.height() - 40))
            self.setMinimumSize(min(860, width), min(620, height))
            self.setMaximumSize(16777215, 16777215)
            self.resize(width, height)
        else:
            self.setMinimumSize(860, 620)
            self.setMaximumSize(16777215, 16777215)
            self.resize(self.COMPARISON_SIZE)
        self.center_window()

    def toggle_pin(self) -> None:
        self._pinned = not self._pinned
        flags = self.windowFlags()
        if self._pinned:
            flags |= Qt.WindowType.WindowStaysOnTopHint
            self.pin_button.setText("PINNED")
        else:
            flags &= ~Qt.WindowType.WindowStaysOnTopHint
            self.pin_button.setText("UNPINNED")
        self.setWindowFlags(flags)
        self.show()

    # -------------------------------- UI helpers -------------------------------
    def clear_page(self) -> None:
        if self._transition_timer is not None:
            self._transition_timer.stop()
            self._transition_timer.deleteLater()
            self._transition_timer = None
        self._new_page_host()

    def add_heading(self, title: str, subtitle: str, light_background: bool = True) -> None:
        title_label = QLabel(title)
        title_label.setObjectName("pageTitle")
        title_label.setWordWrap(True)
        subtitle_label = QLabel(subtitle)
        subtitle_label.setObjectName("pageSubtitle")
        subtitle_label.setWordWrap(True)

        # Set foreground colors directly. This avoids Qt stylesheet inheritance
        # leaving pale text on the white comparison workspace.
        if light_background:
            title_label.setStyleSheet(
                "color: #111111; background: transparent; "
                "font-size: 19pt; font-weight: 700;"
            )
            subtitle_label.setStyleSheet(
                "color: #333333; background: transparent; font-size: 9pt;"
            )
        else:
            title_label.setStyleSheet(
                f"color: {INK}; background: transparent; "
                "font-size: 19pt; font-weight: 700;"
            )
            subtitle_label.setStyleSheet(
                f"color: {MUTED}; background: transparent; font-size: 9pt;"
            )

        self.page_layout.addWidget(title_label)
        self.page_layout.addWidget(subtitle_label)

    def make_card(self, padding: int = 22) -> tuple[QFrame, QVBoxLayout]:
        card = QFrame()
        card.setObjectName("card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(padding, padding, padding, padding)
        layout.setSpacing(11)
        return card, layout

    @staticmethod
    def field_label(text: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName("fieldLabel")
        return label

    @staticmethod
    def hint(text: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName("hintLabel")
        label.setWordWrap(True)
        return label

    @staticmethod
    def make_button(text: str, command: Callable[[], None], primary: bool = True) -> QPushButton:
        button = QPushButton(text)
        if primary:
            button.setObjectName("primaryButton")
        button.clicked.connect(command)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        return button

    @staticmethod
    def make_entry(initial: str = "") -> QLineEdit:
        field = QLineEdit()
        field.setText(initial)
        field.setMinimumHeight(38)
        return field

    @staticmethod
    def make_text_area(height: int = 130, initial: str = "") -> QTextEdit:
        field = QTextEdit()
        field.setPlainText(initial)
        field.setMinimumHeight(height)
        return field

    def add_footer_buttons(
        self,
        parent_layout: QVBoxLayout,
        primary_text: str,
        primary_command: Callable[[], None],
        secondary_text: str = "Back",
        secondary_command: Callable[[], None] | None = None,
    ) -> None:
        footer = QHBoxLayout()
        footer.setSpacing(10)
        footer.addWidget(self.make_button(primary_text, primary_command, True))
        if secondary_command is not None:
            footer.addWidget(self.make_button(secondary_text, secondary_command, False))
        footer.addStretch(1)
        parent_layout.addLayout(footer)

    def show_message(self, title: str, message: str, icon=QMessageBox.Icon.Warning) -> None:
        box = QMessageBox(self)
        box.setWindowTitle(title)
        box.setText(message)
        box.setIcon(icon)
        box.setStyleSheet(APP_STYLE)
        box.exec()

    # --------------------------------- Screens ---------------------------------
    def show_welcome(self) -> None:
        self.set_compact_mode()
        self.clear_page()
        self.page_layout.addStretch(1)
        card, layout = self.make_card(26)
        welcome = QLabel("Welcome to ResumeRefresh")
        welcome.setStyleSheet(f"font-size: 21pt; font-weight: 700; color: {INK};")
        welcome.setWordWrap(True)
        description = QLabel("Shape a stronger resume for every opportunity.")
        description.setStyleSheet(f"color: {MUTED};")
        description.setWordWrap(True)
        layout.addWidget(welcome)
        layout.addWidget(description)
        actions = QHBoxLayout()
        actions.addWidget(self.make_button("Sign in", self.show_signin, True))
        # The original Login button was intentionally a no-op. Keep that behavior.
        actions.addWidget(self.make_button("Login", lambda: None, False))
        actions.addStretch(1)
        layout.addLayout(actions)
        self.page_layout.addWidget(card)
        self.page_layout.addStretch(1)

    def show_signin(self) -> None:
        self.set_compact_mode()
        self.clear_page()
        self.add_heading(
            "Sign in to continue",
            "Enter your details to set up your ResumeRefresh profile.",
            light_background=True,
        )
        card, layout = self.make_card(22)
        layout.addWidget(self.field_label("Name"))
        name_entry = self.make_entry()
        layout.addWidget(name_entry)
        layout.addWidget(self.field_label("Gmail address"))
        email_entry = self.make_entry()
        layout.addWidget(email_entry)

        def submit_signin() -> None:
            name = name_entry.text().strip()
            email = email_entry.text().strip()
            if not name:
                self.show_message("Name required", "Enter your name to continue.")
                name_entry.setFocus()
                return
            if not re.fullmatch(r"[^\s@]+@gmail\.com", email, flags=re.IGNORECASE):
                self.show_message("Gmail address required", "Enter a valid Gmail address ending in @gmail.com.")
                email_entry.setFocus()
                return
            self.profile["name"] = name
            self.profile["email"] = email
            self.show_loading(10, "Preparing your workspace", self.show_history_form)

        self.add_footer_buttons(layout, "Sign in", submit_signin, "Back", self.show_welcome)
        self.page_layout.addWidget(card)
        self.page_layout.addStretch(1)
        name_entry.setFocus()

    def show_loading(self, seconds: int, title: str, on_complete: Callable[[], None]) -> None:
        self.clear_page()
        self.page_layout.addStretch(1)
        card, layout = self.make_card(28)
        label = QLabel(title)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setWordWrap(True)
        label.setStyleSheet(f"font-size: 16pt; font-weight: 700; color: {INK};")
        progress = QProgressBar()
        progress.setRange(0, 0)
        progress.setTextVisible(False)
        layout.addWidget(label)
        layout.addWidget(progress)
        self.page_layout.addWidget(card)
        self.page_layout.addStretch(1)

        timer = QTimer(self)
        timer.setSingleShot(True)
        timer.timeout.connect(on_complete)
        self._transition_timer = timer
        timer.start(max(0, seconds) * 1000)

    def show_history_form(self) -> None:
        self.set_compact_mode()
        self.clear_page()
        self.add_heading(
            "Build your History",
            "Add the details that will help us present your experience clearly and consistently.",
            light_background=True,
        )
        card, layout = self.make_card(19)
        layout.addWidget(self.field_label("Upload current resume"))
        layout.addWidget(self.hint("Choose your latest resume. Supported formats: PDF, DOCX, TXT, MD, and RTF."))

        file_row = QHBoxLayout()
        resume_label = QLabel(self.history_resume_path.name if self.history_resume_path else "No file selected")
        resume_label.setWordWrap(True)
        resume_label.setStyleSheet(f"background: {FIELD}; border: 1px solid {BORDER}; border-radius: 6px; padding: 9px; color: {INK if self.history_resume_path else MUTED};")
        file_row.addWidget(resume_label, 1)

        def choose_history_resume() -> None:
            chosen, _ = QFileDialog.getOpenFileName(
                self,
                "Upload current resume",
                "",
                "Resume files (*.pdf *.docx *.txt *.md *.rtf);;All files (*.*)",
            )
            if chosen:
                self.history_resume_path = Path(chosen)
                resume_label.setText(self.history_resume_path.name)
                resume_label.setStyleSheet(f"background: {FIELD}; border: 1px solid {BORDER}; border-radius: 6px; padding: 9px; color: {INK};")

        file_row.addWidget(self.make_button("Choose file", choose_history_resume, False))
        layout.addLayout(file_row)

        layout.addWidget(self.field_label("Professional profile link"))
        layout.addWidget(self.hint("Add LinkedIn or another professional profile (optional)."))
        social_entry = self.make_entry(self.profile.get("social", ""))
        layout.addWidget(social_entry)

        layout.addWidget(self.field_label("Tell us about yourself"))
        layout.addWidget(self.hint("Include your experience, strengths, projects, education, and achievements."))
        about_text = self.make_text_area(115, self.profile.get("about", ""))
        layout.addWidget(about_text)

        def submit_history() -> None:
            if not self.history_resume_path or not self.history_resume_path.exists():
                self.show_message("Resume required", "Upload your current resume before continuing.")
                return
            try:
                loaded_text = extract_text_from_file(self.history_resume_path)
            except Exception as exc:
                self.show_message("Could not read resume", str(exc), QMessageBox.Icon.Critical)
                return
            if not loaded_text.strip():
                self.show_message(
                    "No readable text found",
                    "This file does not contain readable text. Try a text-based PDF, DOCX, or TXT file.",
                )
                return
            self.history_resume_text = loaded_text
            self.profile["social"] = social_entry.text().strip()
            self.profile["about"] = about_text.toPlainText().strip()
            self.show_loading(13, "Creating your history", self.show_history_success)

        self.add_footer_buttons(layout, "Submit", submit_history, "Back", self.show_signin)
        self.page_layout.addWidget(card)

    def show_history_success(self) -> None:
        self.set_compact_mode()
        self.clear_page()
        self.page_layout.addStretch(1)
        card, layout = self.make_card(24)
        check = QLabel("✓")
        check.setStyleSheet(f"font-size: 30pt; font-weight: 700; color: {SUCCESS};")
        title = QLabel("Great, your history has been created.")
        title.setStyleSheet(f"font-size: 16pt; font-weight: 700; color: {INK};")
        title.setWordWrap(True)
        detail = QLabel("Your profile details have been saved for this session.")
        detail.setStyleSheet(f"color: {MUTED};")
        detail.setWordWrap(True)
        layout.addWidget(check)
        layout.addWidget(title)
        layout.addWidget(detail)
        self.page_layout.addWidget(card)
        self.page_layout.addStretch(1)

        timer = QTimer(self)
        timer.setSingleShot(True)
        timer.timeout.connect(self.show_job_form)
        self._transition_timer = timer
        timer.start(3000)

    def show_job_form(self) -> None:
        self.set_compact_mode()
        self.clear_page()
        self.add_heading(
            "Application details",
            "Add the job description and resume information associated with this comparison.",
            light_background=True,
        )
        card, layout = self.make_card(19)
        layout.addWidget(self.field_label("Job description"))
        layout.addWidget(self.hint("Paste the job description for reference during your resume review."))
        job_text = self.make_text_area(105, self.job_description)
        layout.addWidget(job_text)

        layout.addWidget(self.field_label("Upload current resume"))
        layout.addWidget(self.hint("Your saved resume is loaded below. You can edit it or upload another file for reference."))
        resume_text = self.make_text_area(145, self.current_resume_text or self.history_resume_text)
        layout.addWidget(resume_text)

        upload_row = QHBoxLayout()
        upload_status = QLabel("Paste your resume text above or upload a file for reference.")
        upload_status.setObjectName("hintLabel")
        upload_status.setWordWrap(True)

        def choose_current_resume() -> None:
            chosen, _ = QFileDialog.getOpenFileName(
                self,
                "Upload current resume",
                "",
                "Resume files (*.pdf *.docx *.txt *.md *.rtf);;All files (*.*)",
            )
            if not chosen:
                return
            try:
                loaded = extract_text_from_file(chosen)
            except Exception as exc:
                self.show_message("Could not read resume", str(exc), QMessageBox.Icon.Critical)
                return
            resume_text.setPlainText(loaded)
            upload_status.setText(f"Selected: {Path(chosen).name}")

        upload_row.addWidget(upload_status, 1)
        upload_row.addWidget(self.make_button("Upload current resume", choose_current_resume, False))
        layout.addLayout(upload_row)

        def submit_job() -> None:
            jd = job_text.toPlainText().strip()
            resume = resume_text.toPlainText().strip()
            if not jd:
                self.show_message("Job description required", "Paste the job description before submitting.")
                job_text.setFocus()
                return
            if not resume:
                self.show_message("Resume required", "Paste or upload your current resume before submitting.")
                resume_text.setFocus()
                return
            self.job_description = jd
            self.current_resume_text = resume
            self.show_loading(15, "Opening your resume comparison", self.generate_and_show_results)

        self.add_footer_buttons(layout, "Submit", submit_job, "Back", self.show_history_form)
        self.page_layout.addWidget(card)

    def generate_and_show_results(self) -> None:
        """Load the configured PDFs and change summary, as in the original app."""
        self.output_old_pdf = self._configured_pdf_path(CURRENT_RESUME_PDF_PATH)
        self.output_new_pdf = self._configured_pdf_path(UPDATED_RESUME_PDF_PATH)
        self.output_changes = self._read_change_summary()
        self.show_results()

    @staticmethod
    def _resolve_resource_path(raw_path: str) -> Path | None:
        """Resolve absolute paths as-is and relative paths from the app folder."""
        value = str(raw_path or "").strip()
        if not value:
            return None
        path = Path(value).expanduser()
        if not path.is_absolute():
            path = APP_DIR / path
        return path

    @staticmethod
    def _configured_pdf_path(raw_path: str) -> Path | None:
        return ResumeRefreshApp._resolve_resource_path(raw_path)

    @staticmethod
    def _read_change_summary() -> str:
        summary_path = ResumeRefreshApp._resolve_resource_path(WHAT_CHANGED_TEXT_PATH)
        if summary_path is None:
            return "Set WHAT_CHANGED_TEXT_PATH near the top of app.py to display your change summary here."
        try:
            return summary_path.read_text(encoding="utf-8-sig").strip()
        except FileNotFoundError:
            return (
                "The change-summary text file could not be found: "
                f"{summary_path}. Check that it exists in the app's Res folder."
            )
        except OSError as exc:
            return f"The change-summary text file could not be read: {exc}"

    def _open_pdf(self, pdf_path: Path) -> None:
        try:
            if sys.platform.startswith("win"):
                os.startfile(str(pdf_path))  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(pdf_path)])
            else:
                subprocess.Popen(["xdg-open", str(pdf_path)])
        except Exception as exc:
            self.show_message("Could not open PDF", str(exc), QMessageBox.Icon.Critical)

    def _make_preview_panel(self, heading: str, pdf_path: Path | None) -> QFrame:
        panel, panel_layout = self.make_card(13)
        panel_layout.setSpacing(9)

        label = QLabel(heading)
        label.setStyleSheet(f"font-size: 13pt; font-weight: 700; color: {INK};")
        panel_layout.addWidget(label)

        if pdf_path is None:
            self._preview_message(panel_layout, f"{heading} PDF is not configured.\n\nSet its path near the top of this file.")
            return panel
        if not pdf_path.is_file():
            self._preview_message(panel_layout, f"The configured PDF file could not be found:\n{pdf_path}")
            return panel
        if pdf_path.suffix.lower() != ".pdf":
            self._preview_message(panel_layout, "The configured file must be a PDF.")
            return panel
        if fitz is None:
            self._preview_message(panel_layout, "Install PyMuPDF to preview PDF files.\n\npip install pymupdf")
            return panel

        try:
            with fitz.open(pdf_path) as document:
                if len(document) == 0:
                    raise ValueError("The PDF contains no pages.")
                count = QLabel(f"{len(document)} page(s)")
                count.setObjectName("hintLabel")
                panel_layout.addWidget(count)

                pages_host = QWidget()
                pages_layout = QVBoxLayout(pages_host)
                pages_layout.setContentsMargins(7, 7, 7, 7)
                pages_layout.setSpacing(12)

                for page_number, page in enumerate(document, start=1):
                    pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
                    image = QImage(
                        pix.samples,
                        pix.width,
                        pix.height,
                        pix.stride,
                        QImage.Format.Format_RGB888,
                    ).copy()
                    page_pixmap = QPixmap.fromImage(image)
                    page_label = QLabel()
                    page_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    page_label.setStyleSheet("background: white; border: 1px solid #315F96;")
                    page_label.setPixmap(
                        page_pixmap.scaled(
                            440,
                            590,
                            Qt.AspectRatioMode.KeepAspectRatio,
                            Qt.TransformationMode.SmoothTransformation,
                        )
                    )
                    page_title = QLabel(f"PAGE {page_number}")
                    page_title.setStyleSheet(f"font-size: 8pt; font-weight: 700; color: {ACCENT_HOVER};")
                    pages_layout.addWidget(page_title)
                    pages_layout.addWidget(page_label, 0, Qt.AlignmentFlag.AlignHCenter)

                pages_layout.addStretch(1)
                page_scroll = QScrollArea()
                page_scroll.setWidgetResizable(True)
                page_scroll.setWidget(pages_host)
                page_scroll.setMinimumHeight(380)
                page_scroll.setStyleSheet(f"background: {PREVIEW_BG}; border: 1px solid {BORDER}; border-radius: 7px;")
                panel_layout.addWidget(page_scroll, 1)
        except Exception as exc:
            self._preview_message(panel_layout, f"Preview unavailable: {exc}")
            return panel

        panel_layout.addWidget(self.make_button("Open PDF", lambda: self._open_pdf(pdf_path), False))
        return panel

    @staticmethod
    def _preview_message(layout: QVBoxLayout, message: str) -> None:
        preview = QLabel(message)
        preview.setWordWrap(True)
        preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        preview.setMinimumHeight(180)
        preview.setStyleSheet(f"background: {PREVIEW_BG}; color: {MUTED}; border-radius: 7px; padding: 14px;")
        layout.addWidget(preview)

    def show_results(self) -> None:
        self.set_comparison_mode()
        self.clear_page()
        self.preview_old_pdf_path = self.output_old_pdf
        self.preview_new_pdf_path = self.output_new_pdf
        self.add_heading(
            "Resume comparison",
            "Your original and updated PDF files are displayed as provided. Review both versions and the change summary below.",
            light_background=True,
        )

        previews_row = QHBoxLayout()
        previews_row.setSpacing(14)
        old_panel = self._make_preview_panel("Current resume", self.preview_old_pdf_path)
        new_panel = self._make_preview_panel("Updated resume", self.preview_new_pdf_path)
        previews_row.addWidget(old_panel, 1)
        previews_row.addWidget(new_panel, 1)
        self.page_layout.addLayout(previews_row, 1)

        changes_card, changes_layout = self.make_card(17)
        changes_title = QLabel("What changed")
        changes_title.setStyleSheet(f"font-size: 14pt; font-weight: 700; color: {INK};")
        changes_layout.addWidget(changes_title)
        changes_layout.addWidget(self.hint("Change summary loaded from your configured text file."))
        changes_box = self.make_text_area(145, self.output_changes)
        changes_box.setReadOnly(True)
        changes_box.setStyleSheet(changes_box.styleSheet() + f" color: {MUTED}; background: {FIELD};")
        changes_layout.addWidget(changes_box)
        self.page_layout.addWidget(changes_card)

        actions = QHBoxLayout()

        def save_updated_copy() -> None:
            source_path = self.preview_new_pdf_path
            if source_path is None or not source_path.is_file():
                self.show_message(
                    "Updated PDF unavailable",
                    "Set UPDATED_RESUME_PDF_PATH in this file to a valid PDF file first.",
                )
                return
            destination, _ = QFileDialog.getSaveFileName(
                self,
                "Save a copy of the updated resume",
                source_path.name,
                "PDF document (*.pdf)",
            )
            if destination:
                try:
                    target = Path(destination)
                    if target.suffix.lower() != ".pdf":
                        target = target.with_suffix(".pdf")
                    shutil.copy2(source_path, target)
                    self.show_message("Saved", "A copy of your updated resume has been saved.", QMessageBox.Icon.Information)
                except Exception as exc:
                    self.show_message("Save failed", str(exc), QMessageBox.Icon.Critical)

        actions.addWidget(self.make_button("Save updated PDF copy", save_updated_copy, True))
        actions.addWidget(self.make_button("Try again", self.show_job_form, False))
        # Starts the same next-application flow as Try again, retaining the
        # previous job description and resume text for editing.
        actions.addWidget(self.make_button("Great, next application", self.show_job_form, False))
        actions.addStretch(1)
        self.page_layout.addLayout(actions)


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName(APP_TITLE)
    app.setFont(QFont(FONT, 9))
    window = ResumeRefreshApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
