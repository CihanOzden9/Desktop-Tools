import os
import sys

import markdown
from pygments.formatters import HtmlFormatter
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import (QApplication, QFileDialog, QHBoxLayout, QLabel,
                             QMainWindow, QMessageBox, QPushButton, QStatusBar,
                             QTextBrowser, QVBoxLayout, QWidget)

APP_VERSION = "2.0"
SUPPORTED_FILTER = "Markdown (*.md *.markdown *.mdown *.txt);;Tüm Dosyalar (*)"

WELCOME_MD = """# Markdown Reader Pro 📄

**Bir dosya açmak için** `Ctrl+O` tuşuna basın veya bir `.md` dosyasını bu
pencereye **sürükleyip bırakın**.

## Kısayollar
| Tuş | İşlev |
| --- | --- |
| `Ctrl+O` | Dosya aç |
| `Ctrl+D` | Tema değiştir |
| `Ctrl++` / `Ctrl+-` | Yakınlaştır / Uzaklaştır |
| `Ctrl+0` | Yakınlaştırmayı sıfırla |
| `F5` | Yeniden yükle |
| `Ctrl+E` | HTML olarak dışa aktar |

> İyi okumalar! ✨
"""


class PremiumMarkdownViewer(QMainWindow):
    MIN_FONT = 10
    MAX_FONT = 30
    DEFAULT_FONT = 16

    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"Markdown Reader Pro v{APP_VERSION}")
        self.setMinimumSize(1100, 850)
        self.setAcceptDrops(True)

        self.is_dark = False
        self.current_content = ""
        self.current_path = None
        self.font_size = self.DEFAULT_FONT

        self.init_ui()
        self.init_shortcuts()
        self.update_theme()
        self.render_markdown(WELCOME_MD)

    # ---------------------------------------------------------------- UI ---
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        self.main_layout = QVBoxLayout(central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # --- Toolbar ---
        self.toolbar = QWidget()
        self.toolbar.setFixedHeight(60)
        toolbar_layout = QHBoxLayout(self.toolbar)
        toolbar_layout.setContentsMargins(25, 0, 25, 0)
        toolbar_layout.setSpacing(10)

        self.title_label = QLabel("Markdown Viewer")
        toolbar_layout.addWidget(self.title_label)
        toolbar_layout.addStretch()

        self.btn_zoom_out = QPushButton("A-")
        self.btn_zoom_out.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_zoom_out.setFixedWidth(40)
        self.btn_zoom_out.setToolTip("Uzaklaştır (Ctrl+-)")
        self.btn_zoom_out.clicked.connect(lambda: self.change_font(-2))
        toolbar_layout.addWidget(self.btn_zoom_out)

        self.btn_zoom_in = QPushButton("A+")
        self.btn_zoom_in.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_zoom_in.setFixedWidth(40)
        self.btn_zoom_in.setToolTip("Yakınlaştır (Ctrl++)")
        self.btn_zoom_in.clicked.connect(lambda: self.change_font(2))
        toolbar_layout.addWidget(self.btn_zoom_in)

        self.btn_theme = QPushButton("🌙 Karanlık Mod")
        self.btn_theme.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_theme.setFixedWidth(130)
        self.btn_theme.setToolTip("Tema değiştir (Ctrl+D)")
        self.btn_theme.clicked.connect(self.toggle_theme)
        toolbar_layout.addWidget(self.btn_theme)

        self.btn_export = QPushButton("💾 Dışa Aktar")
        self.btn_export.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_export.setToolTip("HTML olarak dışa aktar (Ctrl+E)")
        self.btn_export.clicked.connect(self.export_html)
        toolbar_layout.addWidget(self.btn_export)

        self.btn_sec = QPushButton("📂 Dosya Aç")
        self.btn_sec.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_sec.setToolTip("Dosya aç (Ctrl+O)")
        self.btn_sec.clicked.connect(self.dosya_ac)
        toolbar_layout.addWidget(self.btn_sec)

        self.main_layout.addWidget(self.toolbar)

        # --- Browser ---
        self.browser = QTextBrowser()
        self.browser.setFrameStyle(0)
        self.browser.setOpenExternalLinks(True)
        self.main_layout.addWidget(self.browser)

        # --- Status bar ---
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage("Hazır")

    def init_shortcuts(self):
        shortcuts = {
            "Ctrl+O": self.dosya_ac,
            "Ctrl+D": self.toggle_theme,
            "Ctrl+E": self.export_html,
            "Ctrl+=": lambda: self.change_font(2),
            "Ctrl++": lambda: self.change_font(2),
            "Ctrl+-": lambda: self.change_font(-2),
            "Ctrl+0": self.reset_font,
            "F5": self.reload_file,
            "Ctrl+Q": self.close,
        }
        for key, handler in shortcuts.items():
            QShortcut(QKeySequence(key), self, activated=handler)

    # ------------------------------------------------------------ Theme ---
    def toggle_theme(self):
        self.is_dark = not self.is_dark
        self.update_theme()
        self.render_markdown(self.current_content)

    def update_theme(self):
        if self.is_dark:
            bg, toolbar_bg, text, border = "#0d1117", "#161b22", "#c9d1d9", "#30363d"
            btn_theme_text = "☀️ Aydınlık Mod"
            btn_style = "background-color: #21262d; color: #c9d1d9; border: 1px solid #30363d;"
        else:
            bg, toolbar_bg, text, border = "#ffffff", "#f6f8fa", "#1f2328", "#d0d7de"
            btn_theme_text = "🌙 Karanlık Mod"
            btn_style = "background-color: #ffffff; color: #24292f; border: 1px solid #d0d7de;"

        self.btn_theme.setText(btn_theme_text)
        self.setStyleSheet(f"background-color: {bg};")
        self.toolbar.setStyleSheet(
            f"background-color: {toolbar_bg}; border-bottom: 1px solid {border};")
        self.title_label.setStyleSheet(
            f"color: {text}; font-size: 14px; font-weight: 600; border: none;")
        self.browser.setStyleSheet(f"background-color: {bg}; border: none;")
        self.status.setStyleSheet(
            f"background-color: {toolbar_bg}; color: {text}; border-top: 1px solid {border};")

        neutral = btn_style + "border-radius: 6px; padding: 6px; font-size: 12px;"
        self.btn_theme.setStyleSheet(neutral)
        self.btn_zoom_in.setStyleSheet(neutral)
        self.btn_zoom_out.setStyleSheet(neutral)
        self.btn_export.setStyleSheet(neutral)
        self.btn_sec.setStyleSheet(
            "background-color: #2ea44f; color: white; border-radius: 6px; "
            "padding: 6px 15px; font-weight: bold; border: none;")

    # ------------------------------------------------------------- Font ---
    def change_font(self, delta):
        new_size = max(self.MIN_FONT, min(self.MAX_FONT, self.font_size + delta))
        if new_size != self.font_size:
            self.font_size = new_size
            self.render_markdown(self.current_content)
            self.status.showMessage(f"Yazı boyutu: {self.font_size}px", 2000)

    def reset_font(self):
        if self.font_size != self.DEFAULT_FONT:
            self.font_size = self.DEFAULT_FONT
            self.render_markdown(self.current_content)
            self.status.showMessage("Yazı boyutu sıfırlandı", 2000)

    # ------------------------------------------------------------- File ---
    def dosya_ac(self):
        yol, _ = QFileDialog.getOpenFileName(
            self, "Markdown Dosyası Seç", "", SUPPORTED_FILTER)
        if yol:
            self.load_file(yol)

    def load_file(self, path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                self.current_content = f.read()
        except (OSError, UnicodeDecodeError) as exc:
            QMessageBox.critical(
                self, "Dosya Açılamadı",
                f"'{os.path.basename(path)}' okunamadı:\n{exc}")
            self.status.showMessage("Dosya açılamadı", 4000)
            return

        self.current_path = path
        name = os.path.basename(path)
        self.render_markdown(self.current_content)
        self.title_label.setText(f"📄 {name}")
        self.setWindowTitle(f"{name} — Markdown Reader Pro v{APP_VERSION}")

    def reload_file(self):
        if self.current_path and os.path.exists(self.current_path):
            self.load_file(self.current_path)
            self.status.showMessage("Yeniden yüklendi", 2000)

    def export_html(self):
        if not self.current_content:
            self.status.showMessage("Dışa aktarılacak içerik yok", 3000)
            return
        default_name = "export.html"
        if self.current_path:
            default_name = os.path.splitext(
                os.path.basename(self.current_path))[0] + ".html"
        path, _ = QFileDialog.getSaveFileName(
            self, "HTML Olarak Kaydet", default_name, "HTML (*.html)")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.build_html(self.current_content))
        except OSError as exc:
            QMessageBox.critical(self, "Kaydedilemedi", str(exc))
            return
        self.status.showMessage(f"Dışa aktarıldı: {os.path.basename(path)}", 4000)

    # ----------------------------------------------------------- Render ---
    def build_html(self, content):
        html = markdown.markdown(
            content, extensions=["extra", "codehilite", "sane_lists", "toc"])
        return (f"<html><head><meta charset='utf-8'>{self.get_styles()}</head>"
                f"<body><div class='wrapper'>{html}</div></body></html>")

    def render_markdown(self, content):
        self.browser.setHtml(self.build_html(content))
        self.update_status(content)

    def update_status(self, content):
        words = len(content.split())
        chars = len(content)
        lines = content.count("\n") + 1 if content else 0
        self.status.showMessage(
            f"{words} kelime   |   {chars} karakter   |   {lines} satır")

    def get_styles(self):
        if self.is_dark:
            bg, text, border = "#0d1117", "#c9d1d9", "#30363d"
            code_bg = pre_bg = table_row = "#161b22"
            h_color, link_color = "#f0f6fc", "#58a6ff"
            inline_code = "#ff7b72"
            pygments_style = "monokai"
        else:
            bg, text, border = "#ffffff", "#1f2328", "#d0d7de"
            code_bg = pre_bg = table_row = "#f6f8fa"
            h_color, link_color = "#1f2328", "#0969da"
            inline_code = "#cf222e"
            pygments_style = "default"

        # Pygments (codehilite) syntax-highlighting rules, scoped to .codehilite
        highlight_css = HtmlFormatter(style=pygments_style).get_style_defs(".codehilite")

        return f"""
        <style>
            body {{ background-color: {bg}; margin: 0; padding: 0; }}
            .wrapper {{
                background-color: {bg}; color: {text};
                padding: 40px 10%; font-family: -apple-system, Segoe UI, Helvetica, Arial, sans-serif;
                line-height: 1.6; font-size: {self.font_size}px;
            }}
            h1, h2 {{ border-bottom: 1px solid {border}; padding-bottom: 8px; color: {h_color}; font-weight: 600; }}
            h3, h4 {{ color: {h_color}; font-weight: 600; }}
            a {{ color: {link_color}; text-decoration: none; }}
            table {{ border-collapse: collapse; width: 100%; margin: 20px 0; border: 1px solid {border}; }}
            th, td {{ border: 1px solid {border}; padding: 12px; text-align: left; }}
            th {{ background-color: {table_row}; font-weight: 600; }}
            tr:nth-child(even) {{ background-color: {table_row}; }}
            code {{ background-color: {code_bg}; padding: 3px 6px; border-radius: 4px; font-family: 'Consolas', monospace; color: {inline_code}; }}
            pre {{ background-color: {pre_bg}; padding: 16px; border-radius: 8px; border: 1px solid {border}; overflow: auto; }}
            pre code {{ background-color: transparent; padding: 0; color: {text}; }}
            .codehilite {{ background-color: {pre_bg}; border-radius: 8px; border: 1px solid {border}; padding: 4px 12px; overflow: auto; }}
            blockquote {{ border-left: 4px solid {border}; padding-left: 16px; color: #8b949e; font-style: italic; }}
            img {{ max-width: 100%; border-radius: 6px; }}
            {highlight_css}
        </style>
        """

    # ---------------------------------------------------- Drag & Drop ---
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if path.lower().endswith((".md", ".markdown", ".mdown", ".txt")):
                self.load_file(path)
                break


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = PremiumMarkdownViewer()

    # Open a file passed on the command line (e.g. `python md_viewer.py notes.md`)
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        window.load_file(sys.argv[1])

    window.show()
    sys.exit(app.exec())
