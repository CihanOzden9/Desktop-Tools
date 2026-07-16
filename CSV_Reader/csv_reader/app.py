"""Ana uygulama penceresi."""
from __future__ import annotations

import os
import tkinter as tk
import tkinter.font as tkfont
from tkinter import filedialog, messagebox, ttk

from . import __version__
from .config import add_recent_file, load_config, save_config
from .csv_loader import CSVData, load_csv, save_csv
from .themes import THEMES, apply_theme

MAX_COL_WIDTH = 400
MIN_COL_WIDTH = 60


class CSVReaderApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("CSV Reader")
        self.geometry("1100x680")
        self.minsize(700, 400)

        self.config_data = load_config()
        self.theme = THEMES.get(self.config_data["theme"], THEMES["light"])

        self.data: CSVData | None = None
        self.filtered_rows: list[list[str]] = []
        self.sort_column: int | None = None
        self.sort_reverse = False
        self._search_job: str | None = None

        self._build_menu()
        self._build_toolbar()
        self._build_statusbar()  # tablodan once pack edilir ki daralinca kaybolmasin
        self._build_table()
        self._apply_theme()
        self._bind_shortcuts()

    # ------------------------------------------------------------- arayuz

    def _build_menu(self) -> None:
        self.menubar = tk.Menu(self)

        self.file_menu = tk.Menu(self.menubar, tearoff=0)
        self.file_menu.add_command(label="Aç...", accelerator="Ctrl+O",
                                   command=self.open_dialog)
        self.recent_menu = tk.Menu(self.file_menu, tearoff=0)
        self.file_menu.add_cascade(label="Son Dosyalar", menu=self.recent_menu)
        self._refresh_recent_menu()
        self.file_menu.add_separator()
        self.file_menu.add_command(label="Görünümü Dışa Aktar...",
                                   accelerator="Ctrl+S", command=self.export_view)
        self.file_menu.add_separator()
        self.file_menu.add_command(label="Çıkış", accelerator="Ctrl+Q",
                                   command=self.destroy)
        self.menubar.add_cascade(label="Dosya", menu=self.file_menu)

        self.view_menu = tk.Menu(self.menubar, tearoff=0)
        self.view_menu.add_command(label="Temayı Değiştir (Aydınlık/Karanlık)",
                                   accelerator="Ctrl+T", command=self.toggle_theme)
        self.menubar.add_cascade(label="Görünüm", menu=self.view_menu)

        help_menu = tk.Menu(self.menubar, tearoff=0)
        help_menu.add_command(label="Hakkında", command=self._show_about)
        self.menubar.add_cascade(label="Yardım", menu=help_menu)

        self.configure(menu=self.menubar)

    def _build_toolbar(self) -> None:
        bar = ttk.Frame(self, padding=(8, 6))
        bar.pack(fill="x")

        ttk.Button(bar, text="📂 Aç", command=self.open_dialog,
                   style="Accent.TButton").pack(side="left")
        ttk.Button(bar, text="💾 Dışa Aktar",
                   command=self.export_view).pack(side="left", padx=(6, 0))

        self.theme_btn = ttk.Button(bar, text="🌙 Karanlık",
                                    command=self.toggle_theme)
        self.theme_btn.pack(side="right")

        # Arama alani: sutun secici + metin kutusu
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self._on_search_changed)
        search_entry = ttk.Entry(bar, textvariable=self.search_var, width=28)
        search_entry.pack(side="right", padx=(6, 10))
        self.search_entry = search_entry

        self.column_var = tk.StringVar(value="Tüm Sütunlar")
        self.column_combo = ttk.Combobox(bar, textvariable=self.column_var,
                                         state="readonly", width=18,
                                         values=["Tüm Sütunlar"])
        self.column_combo.pack(side="right")
        self.column_combo.bind("<<ComboboxSelected>>",
                               lambda e: self._apply_filter())

        ttk.Label(bar, text="🔍 Ara:").pack(side="right", padx=(0, 6))

    def _build_table(self) -> None:
        container = ttk.Frame(self)
        container.pack(fill="both", expand=True, padx=8, pady=(0, 4))

        self.tree = ttk.Treeview(container, show="headings", selectmode="extended")
        vsb = ttk.Scrollbar(container, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(container, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        container.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)

        self.tree.bind("<Double-1>", self._show_row_detail)

        self.placeholder = ttk.Label(
            self.tree, text="CSV dosyası açmak için  📂 Aç  düğmesine tıklayın\n"
                            "veya bir dosyayı Ctrl+O ile seçin.",
            justify="center", font=("Segoe UI", 12))
        self.placeholder.place(relx=0.5, rely=0.45, anchor="center")

    def _build_statusbar(self) -> None:
        self.status_var = tk.StringVar(value="Hazır — bir CSV dosyası açın.")
        self.status = ttk.Label(self, textvariable=self.status_var,
                                style="Status.TLabel", anchor="w")
        self.status.pack(fill="x", side="bottom")

    def _bind_shortcuts(self) -> None:
        self.bind("<Control-o>", lambda e: self.open_dialog())
        self.bind("<Control-s>", lambda e: self.export_view())
        self.bind("<Control-t>", lambda e: self.toggle_theme())
        self.bind("<Control-q>", lambda e: self.destroy())
        self.bind("<Control-f>", lambda e: self.search_entry.focus_set())
        self.bind("<Escape>", lambda e: self.search_var.set(""))

    # --------------------------------------------------------------- tema

    def _apply_theme(self) -> None:
        apply_theme(self, self.theme)
        self.tree.tag_configure("odd", background=self.theme["tree_stripe"])
        self.tree.tag_configure("even", background=self.theme["tree_bg"])
        if self.theme["name"] == "dark":
            self.theme_btn.configure(text="☀️ Aydınlık")
        else:
            self.theme_btn.configure(text="🌙 Karanlık")
        # tk.Menu ttk stiline uymaz, elle boyanir
        menu_opts = dict(bg=self.theme["panel"], fg=self.theme["fg"],
                         activebackground=self.theme["accent"],
                         activeforeground=self.theme["accent_fg"])
        for menu in (self.menubar, self.file_menu, self.view_menu,
                     self.recent_menu):
            menu.configure(**menu_opts)
        self.placeholder.configure(background=self.theme["tree_bg"],
                                   foreground=self.theme["status_fg"])

    def toggle_theme(self) -> None:
        new_name = "dark" if self.theme["name"] == "light" else "light"
        self.theme = THEMES[new_name]
        self.config_data["theme"] = new_name
        save_config(self.config_data)
        self._apply_theme()

    # -------------------------------------------------------- dosya islem

    def open_dialog(self) -> None:
        path = filedialog.askopenfilename(
            title="CSV Dosyası Seç",
            initialdir=self.config_data.get("last_dir"),
            filetypes=[("CSV dosyaları", "*.csv"), ("Metin dosyaları", "*.txt"),
                       ("Tüm dosyalar", "*.*")])
        if path:
            self.open_file(path)

    def open_file(self, path: str) -> None:
        if not os.path.isfile(path):
            messagebox.showerror("Hata", f"Dosya bulunamadı:\n{path}")
            return
        self.status_var.set(f"Yükleniyor: {os.path.basename(path)} ...")
        self.update_idletasks()
        try:
            self.data = load_csv(path)
        except Exception as exc:  # okuma hatalari kullaniciya gosterilir
            messagebox.showerror("Hata", f"Dosya okunamadı:\n{exc}")
            self.status_var.set("Hazır — bir CSV dosyası açın.")
            return

        self.config_data["last_dir"] = os.path.dirname(path)
        add_recent_file(self.config_data, path)
        save_config(self.config_data)
        self._refresh_recent_menu()

        self.title(f"CSV Reader — {os.path.basename(path)}")
        self.placeholder.place_forget()
        self.sort_column = None
        self.sort_reverse = False
        self.search_var.set("")
        self.column_combo.configure(
            values=["Tüm Sütunlar"] + self.data.headers)
        self.column_var.set("Tüm Sütunlar")
        self._setup_columns()
        self._apply_filter()

    def _refresh_recent_menu(self) -> None:
        self.recent_menu.delete(0, "end")
        recent = self.config_data.get("recent_files", [])
        if not recent:
            self.recent_menu.add_command(label="(boş)", state="disabled")
            return
        for path in recent:
            self.recent_menu.add_command(
                label=path, command=lambda p=path: self.open_file(p))

    def export_view(self) -> None:
        if not self.data:
            messagebox.showinfo("Bilgi", "Önce bir CSV dosyası açın.")
            return
        path = filedialog.asksaveasfilename(
            title="Görünümü Dışa Aktar", defaultextension=".csv",
            initialdir=self.config_data.get("last_dir"),
            filetypes=[("CSV dosyaları", "*.csv")])
        if not path:
            return
        try:
            save_csv(path, self.data.headers, self.filtered_rows)
        except OSError as exc:
            messagebox.showerror("Hata", f"Dosya kaydedilemedi:\n{exc}")
            return
        self.status_var.set(
            f"Dışa aktarıldı: {path} ({len(self.filtered_rows)} satır)")

    # ------------------------------------------------------------- tablo

    def _setup_columns(self) -> None:
        assert self.data is not None
        cols = [f"c{i}" for i in range(self.data.col_count)]
        self.tree.configure(columns=cols)
        font = tkfont.nametofont("TkDefaultFont")
        sample = self.data.rows[:200]
        for i, header in enumerate(self.data.headers):
            width = font.measure(header) + 30
            for row in sample:
                width = max(width, font.measure(row[i]) + 20)
            width = max(MIN_COL_WIDTH, min(width, MAX_COL_WIDTH))
            self.tree.heading(cols[i], text=header,
                              command=lambda c=i: self._sort_by(c))
            self.tree.column(cols[i], width=width, minwidth=MIN_COL_WIDTH,
                             stretch=False)

    def _populate(self) -> None:
        self.tree.delete(*self.tree.get_children())
        for i, row in enumerate(self.filtered_rows):
            tag = "odd" if i % 2 else "even"
            self.tree.insert("", "end", values=row, tags=(tag,))
        self._update_status()

    def _update_status(self) -> None:
        if not self.data:
            return
        total = self.data.row_count
        shown = len(self.filtered_rows)
        delim = {",": "virgül", ";": "noktalı virgül",
                 "\t": "sekme", "|": "dikey çizgi"}.get(
            self.data.delimiter, repr(self.data.delimiter))
        parts = [f"{shown:,} satır".replace(",", ".")]
        if shown != total:
            parts[0] += f" (toplam {total:,})".replace(",", ".")
        parts.append(f"{self.data.col_count} sütun")
        parts.append(f"kodlama: {self.data.encoding}")
        parts.append(f"ayraç: {delim}")
        if self.sort_column is not None:
            order = "azalan" if self.sort_reverse else "artan"
            parts.append(
                f"sıralama: {self.data.headers[self.sort_column]} ({order})")
        self.status_var.set("  |  ".join(parts))

    # ---------------------------------------------------------- siralama

    def _sort_by(self, col: int) -> None:
        if not self.data:
            return
        if self.sort_column == col:
            self.sort_reverse = not self.sort_reverse
        else:
            self.sort_column = col
            self.sort_reverse = False

        self.filtered_rows.sort(key=self._sort_key(col),
                                reverse=self.sort_reverse)
        self._update_heading_arrows()
        self._populate()

    @staticmethod
    def _sort_key(col: int):
        """Sayisal degerleri sayi olarak, digerlerini metin olarak siralar."""
        def key(row: list[str]):
            val = row[col].strip()
            try:
                return (0, float(val.replace(",", ".")), "")
            except ValueError:
                return (1, 0.0, val.casefold())
        return key

    def _update_heading_arrows(self) -> None:
        assert self.data is not None
        for i, header in enumerate(self.data.headers):
            text = header
            if i == self.sort_column:
                text += "  ▼" if self.sort_reverse else "  ▲"
            self.tree.heading(f"c{i}", text=text)

    # --------------------------------------------------------- filtreleme

    def _on_search_changed(self, *_args) -> None:
        # Her tus vurusunda degil, kisa bir duraklamadan sonra filtrele
        if self._search_job:
            self.after_cancel(self._search_job)
        self._search_job = self.after(250, self._apply_filter)

    def _apply_filter(self) -> None:
        self._search_job = None
        if not self.data:
            return
        query = self.search_var.get().strip().casefold()
        col_name = self.column_var.get()

        if not query:
            self.filtered_rows = list(self.data.rows)
        elif col_name == "Tüm Sütunlar":
            self.filtered_rows = [
                r for r in self.data.rows
                if any(query in cell.casefold() for cell in r)]
        else:
            try:
                ci = self.data.headers.index(col_name)
            except ValueError:
                ci = 0
            self.filtered_rows = [
                r for r in self.data.rows if query in r[ci].casefold()]

        if self.sort_column is not None:
            self.filtered_rows.sort(key=self._sort_key(self.sort_column),
                                    reverse=self.sort_reverse)
        self._populate()

    # ------------------------------------------------------ satir detayi

    def _show_row_detail(self, _event) -> None:
        if not self.data:
            return
        selection = self.tree.selection()
        if not selection:
            return
        values = self.tree.item(selection[0], "values")

        win = tk.Toplevel(self)
        win.title("Satır Detayı")
        win.geometry("520x420")
        win.configure(bg=self.theme["bg"])
        win.transient(self)

        tree = ttk.Treeview(win, columns=("field", "value"), show="headings")
        tree.heading("field", text="Alan")
        tree.heading("value", text="Değer")
        tree.column("field", width=160, stretch=False)
        tree.column("value", width=320)
        vsb = ttk.Scrollbar(win, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        tree.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        vsb.pack(side="right", fill="y", pady=8, padx=(0, 8))

        tree.tag_configure("odd", background=self.theme["tree_stripe"])
        for i, (header, value) in enumerate(zip(self.data.headers, values)):
            tag = ("odd",) if i % 2 else ()
            tree.insert("", "end", values=(header, value), tags=tag)

        win.bind("<Escape>", lambda e: win.destroy())

    # ------------------------------------------------------------ yardim

    def _show_about(self) -> None:
        messagebox.showinfo(
            "Hakkında",
            f"CSV Reader v{__version__}\n\n"
            "CSV dosyalarını tablo halinde görüntüleyen hafif bir uygulama.\n\n"
            "Özellikler: otomatik kodlama/ayraç algılama, sütuna göre\n"
            "sıralama, arama ve filtreleme, aydınlık/karanlık tema,\n"
            "görünümü dışa aktarma.\n\n"
            "Kısayollar: Ctrl+O Aç · Ctrl+F Ara · Ctrl+T Tema ·\n"
            "Ctrl+S Dışa Aktar · Ctrl+Q Çıkış")
