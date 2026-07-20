"""Ana uygulama penceresi."""
from __future__ import annotations

import os
import re
import tkinter as tk
import tkinter.font as tkfont
from tkinter import filedialog, messagebox, ttk

from . import __version__
from .config import add_recent_file, load_config, save_config
from .csv_loader import CSVData, load_csv, save_csv
from .themes import THEMES, apply_theme

MAX_COL_WIDTH = 400
MIN_COL_WIDTH = 60

# Arama modlari (combobox etiketi -> ic anahtar)
SEARCH_MODES = ("İçerir", "İle Başlar", "İle Biter", "Tam Eşleşme", "Regex")

# Kullanim kilavuzu icerigi. Her oge (stil, metin) ciftidir:
#   "title" baslik · "h2" bolum · "body" paragraf · "bullet" madde · "kbd" kisayol
GUIDE_CONTENT = [
    ("title", "CSV Reader — Kullanım Kılavuzu"),
    ("body", "CSV Reader; CSV dosyalarını hızlıca açıp görüntülemenizi, "
             "aramanızı, sıralamanızı ve düzenlemenizi sağlayan hafif bir "
             "masaüstü uygulamasıdır. Bu kılavuz tüm özellikleri adım adım "
             "anlatır."),

    ("h2", "1. Dosya Açma"),
    ("bullet", "Araç çubuğundaki  📂 Aç  düğmesine tıklayın veya Ctrl+O "
               "kısayolunu kullanın."),
    ("bullet", "Dosya · Son Dosyalar menüsünden en son açtığınız 8 dosyaya "
               "tek tıkla erişebilirsiniz."),
    ("bullet", "Dosyanın kodlaması (UTF-8, Türkçe Windows-1254, Latin-1) ve "
               "ayracı (virgül, noktalı virgül, sekme, dikey çizgi) otomatik "
               "algılanır; durum çubuğunda gösterilir."),
    ("bullet", "Programı komut satırından bir dosyayla da açabilirsiniz: "
               "python main.py veriler.csv"),

    ("h2", "2. Tabloda Gezinme ve Sıralama"),
    ("bullet", "Bir sütun başlığına tıklayarak o sütuna göre sıralarsınız; "
               "tekrar tıklayınca sıra ters çevrilir (▲ artan, ▼ azalan)."),
    ("bullet", "Sayısal sütunlar sayı olarak, diğerleri metin olarak "
               "sıralanır."),
    ("bullet", "Düzenleme modu KAPALIYKEN bir satıra çift tıklayınca o satırın "
               "tüm alanlarını gösteren “Satır Detayı” penceresi açılır."),

    ("h2", "3. Arama ve Filtreleme"),
    ("body", "Arama çubuğundan tabloyu anlık olarak filtreleyebilirsiniz. "
             "Soldaki açılır listeden aramanın tüm sütunlarda mı yoksa tek bir "
             "sütunda mı yapılacağını seçin."),
    ("body", "Arama kutusunun sağındaki mod listesi beş seçenek sunar:"),
    ("bullet", "İçerir — hücre metnin herhangi bir yerinde geçiyorsa eşleşir."),
    ("bullet", "İle Başlar / İle Biter — hücre metinle başlıyorsa/bitiyorsa."),
    ("bullet", "Tam Eşleşme — hücrenin tamamı metinle birebir aynıysa."),
    ("bullet", "Regex — düzenli ifade. Örnekler:  ^A (A ile başlayan),  "
               "\\d{4} (dört haneli sayı içeren),  (Ankara|İzmir) (ikisinden "
               "biri)."),
    ("bullet", "Aa kutusu işaretliyken arama büyük/küçük harfe duyarlı olur."),
    ("bullet", "Sağ üstteki eşleşme sayacı kaç satırın bulunduğunu gösterir."),
    ("bullet", "✕ Sıfırla düğmesi (veya Esc) arama metnini, sütunu, modu ve "
               "harf duyarlılığını tek seferde temizler."),

    ("h2", "4. Düzenleme Modu"),
    ("body", "Verileri değiştirmek isteğe bağlıdır ve yalnızca düzenleme modu "
             "açıkken mümkündür; böylece yanlışlıkla değişiklik yapmazsınız."),
    ("bullet", "✏️ Düzenleme Modu kutusunu işaretleyin veya Ctrl+E’ye basın."),
    ("bullet", "Bir hücreye çift tıklayın; açılan kutuda yeni değeri yazıp "
               "Enter ile onaylayın, Esc ile iptal edin."),
    ("bullet", "Değiştirilmiş bir dosyada pencere başlığında “*” işareti "
               "belirir; bu, kaydedilmemiş değişiklik olduğunu gösterir."),

    ("h2", "5. Satır Ekleme ve Silme"),
    ("bullet", "➕ Satır Ekle (Ctrl+N) tablonun sonuna boş bir satır ekler ve "
               "seçer; hücrelerine çift tıklayıp doldurabilirsiniz."),
    ("bullet", "Silmek istediğiniz satır(lar)ı seçin (Ctrl veya Shift ile "
               "çoklu seçim yapılabilir) ve 🗑️ Sil düğmesine ya da Del "
               "tuşuna basın; onay istenir."),
    ("bullet", "Ekleme ve silme yalnızca düzenleme modu açıkken etkindir."),

    ("h2", "6. Kaydetme ve Dışa Aktarma"),
    ("bullet", "💾 Kaydet (Ctrl+Shift+S) yaptığınız tüm değişiklikleri açık "
               "olan dosyanın üzerine yazar. İşlemden önce onay istenir."),
    ("bullet", "💾 Dışa Aktar (Ctrl+S) yalnızca o an ekranda görünen "
               "(filtrelenmiş/sıralanmış) satırları yeni bir CSV dosyasına "
               "kaydeder; özgün dosya değişmez."),
    ("bullet", "Çıkışlar Excel uyumlu UTF-8 (BOM’lu) biçimindedir."),
    ("bullet", "Kaydedilmemiş değişiklikler varken çıkmaya veya yeni dosya "
               "açmaya çalışırsanız uygulama sizi uyarır."),

    ("h2", "7. Görünüm ve Tema"),
    ("bullet", "🌙 Karanlık / ☀️ Aydınlık düğmesiyle (Ctrl+T) tema arasında "
               "geçiş yapın. Tercihiniz kalıcı olarak saklanır."),
    ("bullet", "Sütun genişlikleri otomatik ayarlanır; kenarlarından "
               "sürükleyerek elle de değiştirebilirsiniz."),

    ("h2", "8. Klavye Kısayolları"),
    ("kbd", "Ctrl+O    Dosya aç"),
    ("kbd", "Ctrl+F    Arama kutusuna odaklan"),
    ("kbd", "Ctrl+E    Düzenleme modunu aç/kapat"),
    ("kbd", "Ctrl+N    Satır ekle"),
    ("kbd", "Del       Seçili satır(lar)ı sil"),
    ("kbd", "Ctrl+T    Temayı değiştir"),
    ("kbd", "Ctrl+S    Görünümü dışa aktar"),
    ("kbd", "Ctrl+Shift+S    Değişiklikleri dosyaya kaydet"),
    ("kbd", "Esc       Aramayı sıfırla"),
    ("kbd", "F1        Bu kılavuzu aç"),
    ("kbd", "Ctrl+Q    Çıkış"),

    ("h2", "9. İpuçları"),
    ("bullet", "Büyük dosyalarda önce filtreleyip sonra “Dışa Aktar” ile "
               "yalnızca ilgilendiğiniz satırları ayrı bir dosyaya "
               "çıkarabilirsiniz."),
    ("bullet", "Regex modu, karmaşık kalıpları (tarih, e-posta, kod) yakalamak "
               "için güçlü bir araçtır."),
    ("bullet", "Bir satırın tüm alanlarını görmek için (düzenleme kapalıyken) "
               "satıra çift tıklamanız yeterlidir."),
]


class CSVReaderApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("CSV Reader")
        self.geometry("1100x680")
        self.minsize(760, 420)

        self.config_data = load_config()
        self.theme = THEMES.get(self.config_data["theme"], THEMES["light"])

        self.data: CSVData | None = None
        self.filtered_rows: list[list[str]] = []
        self.sort_column: int | None = None
        self.sort_reverse = False
        self._search_job: str | None = None
        self.dirty = False
        # Tablodaki her satirin (iid) hangi veri satirina bagli oldugu
        self._item_to_row: dict[str, list[str]] = {}
        self._edit_entry: tk.Entry | None = None
        self._edit_ctx: tuple[str, int] | None = None
        self._guide_win: tk.Toplevel | None = None

        self._build_menu()
        self._build_toolbar()
        self._build_searchbar()
        self._build_statusbar()  # tablodan once pack edilir ki daralinca kaybolmasin
        self._build_table()
        self._apply_theme()
        self._bind_shortcuts()
        self._update_edit_controls()

        self.protocol("WM_DELETE_WINDOW", self._on_close)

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
        self.file_menu.add_command(label="Kaydet", accelerator="Ctrl+Shift+S",
                                   command=self.save_file)
        self.file_menu.add_command(label="Görünümü Dışa Aktar...",
                                   accelerator="Ctrl+S", command=self.export_view)
        self.file_menu.add_separator()
        self.file_menu.add_command(label="Çıkış", accelerator="Ctrl+Q",
                                   command=self._on_close)
        self.menubar.add_cascade(label="Dosya", menu=self.file_menu)

        self.edit_var = tk.BooleanVar(value=False)
        self.edit_menu = tk.Menu(self.menubar, tearoff=0)
        self.edit_menu.add_checkbutton(
            label="Düzenleme Modu", accelerator="Ctrl+E",
            variable=self.edit_var, command=self._toggle_edit_mode)
        self.edit_menu.add_separator()
        self.edit_menu.add_command(label="Satır Ekle", accelerator="Ctrl+N",
                                   command=self.add_row)
        self.edit_menu.add_command(label="Seçili Satırları Sil",
                                   accelerator="Del", command=self.delete_rows)
        self.menubar.add_cascade(label="Düzenle", menu=self.edit_menu)

        self.view_menu = tk.Menu(self.menubar, tearoff=0)
        self.view_menu.add_command(label="Temayı Değiştir (Aydınlık/Karanlık)",
                                   accelerator="Ctrl+T", command=self.toggle_theme)
        self.menubar.add_cascade(label="Görünüm", menu=self.view_menu)

        self.help_menu = tk.Menu(self.menubar, tearoff=0)
        self.help_menu.add_command(label="Kullanım Kılavuzu", accelerator="F1",
                                   command=self._show_guide)
        self.help_menu.add_separator()
        self.help_menu.add_command(label="Hakkında", command=self._show_about)
        self.menubar.add_cascade(label="Yardım", menu=self.help_menu)

        self.configure(menu=self.menubar)

    def _build_toolbar(self) -> None:
        bar = ttk.Frame(self, padding=(8, 6))
        bar.pack(fill="x")

        ttk.Button(bar, text="📂 Aç", command=self.open_dialog,
                   style="Accent.TButton").pack(side="left")
        ttk.Button(bar, text="💾 Dışa Aktar",
                   command=self.export_view).pack(side="left", padx=(6, 0))
        self.save_btn = ttk.Button(bar, text="💾 Kaydet", command=self.save_file)
        self.save_btn.pack(side="left", padx=(6, 0))

        ttk.Separator(bar, orient="vertical").pack(
            side="left", fill="y", padx=10, pady=2)

        self.edit_check = ttk.Checkbutton(
            bar, text="✏️ Düzenleme Modu", variable=self.edit_var,
            command=self._toggle_edit_mode)
        self.edit_check.pack(side="left")
        self.add_btn = ttk.Button(bar, text="➕ Satır Ekle", command=self.add_row)
        self.add_btn.pack(side="left", padx=(6, 0))
        self.del_btn = ttk.Button(bar, text="🗑️ Sil", command=self.delete_rows)
        self.del_btn.pack(side="left", padx=(6, 0))

        self.theme_btn = ttk.Button(bar, text="🌙 Karanlık",
                                    command=self.toggle_theme)
        self.theme_btn.pack(side="right")
        ttk.Button(bar, text="❓ Kılavuz",
                   command=self._show_guide).pack(side="right", padx=(0, 6))

    def _build_searchbar(self) -> None:
        bar = ttk.Frame(self, padding=(8, 0))
        bar.pack(fill="x")

        ttk.Label(bar, text="🔍 Ara:").pack(side="left", padx=(0, 6))

        self.column_var = tk.StringVar(value="Tüm Sütunlar")
        self.column_combo = ttk.Combobox(bar, textvariable=self.column_var,
                                         state="readonly", width=18,
                                         values=["Tüm Sütunlar"])
        self.column_combo.pack(side="left")
        self.column_combo.bind("<<ComboboxSelected>>",
                               lambda e: self._apply_filter())

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self._on_search_changed)
        self.search_entry = ttk.Entry(bar, textvariable=self.search_var, width=30)
        self.search_entry.pack(side="left", padx=(6, 0))

        self.mode_var = tk.StringVar(value=SEARCH_MODES[0])
        self.mode_combo = ttk.Combobox(bar, textvariable=self.mode_var,
                                       state="readonly", width=12,
                                       values=list(SEARCH_MODES))
        self.mode_combo.pack(side="left", padx=(6, 0))
        self.mode_combo.bind("<<ComboboxSelected>>",
                             lambda e: self._apply_filter())

        self.case_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(bar, text="Aa", variable=self.case_var,
                        command=self._apply_filter).pack(side="left", padx=(6, 0))

        ttk.Button(bar, text="✕ Sıfırla",
                   command=self.reset_search).pack(side="left", padx=(6, 0))

        self.match_var = tk.StringVar(value="")
        ttk.Label(bar, textvariable=self.match_var).pack(side="right")

    def _build_table(self) -> None:
        container = ttk.Frame(self)
        container.pack(fill="both", expand=True, padx=8, pady=(4, 4))

        self.tree = ttk.Treeview(container, show="headings", selectmode="extended")
        vsb = ttk.Scrollbar(container, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(container, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        container.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)

        self.tree.bind("<Double-1>", self._on_double_click)
        # Duzenleme modunda tablo kayarken/secim degisirken acik hucreyi kapat
        self.tree.bind("<ButtonPress-1>", lambda e: self._commit_cell_edit(),
                       add="+")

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
        self.bind("<Control-S>", lambda e: self.save_file())  # Ctrl+Shift+S
        self.bind("<Control-t>", lambda e: self.toggle_theme())
        self.bind("<Control-q>", lambda e: self._on_close())
        self.bind("<Control-f>", lambda e: self.search_entry.focus_set())
        self.bind("<Control-e>", lambda e: self._toggle_edit_mode(toggle=True))
        self.bind("<Control-n>", lambda e: self.add_row())
        self.bind("<Delete>", self._on_delete_key)
        self.bind("<Escape>", lambda e: self.reset_search())
        self.bind("<F1>", lambda e: self._show_guide())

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
        for menu in (self.menubar, self.file_menu, self.edit_menu,
                     self.view_menu, self.recent_menu, self.help_menu):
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
        if not self._confirm_discard():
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

        self.placeholder.place_forget()
        self.sort_column = None
        self.sort_reverse = False
        self.dirty = False
        self.search_var.set("")
        self.column_combo.configure(
            values=["Tüm Sütunlar"] + self.data.headers)
        self.column_var.set("Tüm Sütunlar")
        self._setup_columns()
        self._apply_filter()
        self._update_title()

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

    def save_file(self) -> None:
        """Tum degisiklikleri acik olan dosyaya geri yazar."""
        if not self.data:
            messagebox.showinfo("Bilgi", "Önce bir CSV dosyası açın.")
            return
        self._commit_cell_edit()
        if not self.dirty:
            self.status_var.set("Kaydedilecek değişiklik yok.")
            return
        if not messagebox.askyesno(
                "Kaydet",
                f"Değişiklikler dosyaya kaydedilsin mi?\n\n{self.data.path}"):
            return
        try:
            save_csv(self.data.path, self.data.headers, self.data.rows,
                     self.data.delimiter or ",")
        except OSError as exc:
            messagebox.showerror("Hata", f"Dosya kaydedilemedi:\n{exc}")
            return
        self.dirty = False
        self._update_title()
        self.status_var.set(
            f"Kaydedildi: {self.data.path} ({self.data.row_count} satır)")

    def _confirm_discard(self) -> bool:
        """Kaydedilmemis degisiklik varsa kullaniciya sorar. Devam=True."""
        if not self.dirty:
            return True
        ans = messagebox.askyesnocancel(
            "Kaydedilmemiş değişiklikler",
            "Kaydedilmemiş değişiklikler var. Kaydedilsin mi?")
        if ans is None:
            return False
        if ans:
            self.save_file()
        return True

    def _on_close(self) -> None:
        if self._confirm_discard():
            self.destroy()

    def _update_title(self) -> None:
        if not self.data:
            self.title("CSV Reader")
            return
        star = "*" if self.dirty else ""
        self.title(f"CSV Reader — {star}{os.path.basename(self.data.path)}")

    def _mark_dirty(self) -> None:
        if not self.dirty:
            self.dirty = True
            self._update_title()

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
        self._commit_cell_edit()
        self.tree.delete(*self.tree.get_children())
        self._item_to_row = {}
        for i, row in enumerate(self.filtered_rows):
            tag = "odd" if i % 2 else "even"
            iid = self.tree.insert("", "end", values=row, tags=(tag,))
            self._item_to_row[iid] = row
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

        if self.search_var.get().strip():
            self.match_var.set(f"{shown:,} eşleşme".replace(",", "."))
        else:
            self.match_var.set("")

    # ---------------------------------------------------------- siralama

    def _sort_by(self, col: int) -> None:
        if not self.data:
            return
        self._commit_cell_edit()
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

    def _build_matcher(self, query: str, mode: str, case_sensitive: bool):
        """Arama moduna gore bir hucre-eslestirme fonksiyonu uretir.

        Gecersiz regex durumunda None doner ve durum cubuguna hata yazar.
        """
        if mode == "Regex":
            flags = 0 if case_sensitive else re.IGNORECASE
            try:
                pattern = re.compile(query, flags)
            except re.error as exc:
                self.status_var.set(f"⚠ Geçersiz regex: {exc}")
                return None
            return lambda cell: pattern.search(cell) is not None

        needle = query if case_sensitive else query.casefold()

        def norm(cell: str) -> str:
            return cell if case_sensitive else cell.casefold()

        if mode == "Tam Eşleşme":
            return lambda cell: norm(cell) == needle
        if mode == "İle Başlar":
            return lambda cell: norm(cell).startswith(needle)
        if mode == "İle Biter":
            return lambda cell: norm(cell).endswith(needle)
        return lambda cell: needle in norm(cell)  # İçerir

    def _apply_filter(self) -> None:
        self._search_job = None
        if not self.data:
            return
        query = self.search_var.get().strip()
        col_name = self.column_var.get()

        if not query:
            self.filtered_rows = list(self.data.rows)
        else:
            matcher = self._build_matcher(
                query, self.mode_var.get(), self.case_var.get())
            if matcher is None:  # gecersiz regex — mevcut gorunum korunur
                return
            if col_name == "Tüm Sütunlar":
                self.filtered_rows = [
                    r for r in self.data.rows if any(matcher(c) for c in r)]
            else:
                try:
                    ci = self.data.headers.index(col_name)
                except ValueError:
                    ci = 0
                self.filtered_rows = [
                    r for r in self.data.rows if matcher(r[ci])]

        if self.sort_column is not None:
            self.filtered_rows.sort(key=self._sort_key(self.sort_column),
                                    reverse=self.sort_reverse)
        self._populate()

    def reset_search(self) -> None:
        """Arama metnini, sutunu, modu ve harf duyarliligini sifirlar."""
        self.mode_var.set(SEARCH_MODES[0])
        self.case_var.set(False)
        self.column_var.set("Tüm Sütunlar")
        if self.search_var.get():
            self.search_var.set("")  # trace zaten filtreyi tetikler
        else:
            self._apply_filter()

    # --------------------------------------------------------- duzenleme

    def _toggle_edit_mode(self, toggle: bool = False) -> None:
        if toggle:
            self.edit_var.set(not self.edit_var.get())
        if not self.edit_var.get():
            self._commit_cell_edit()
        self._update_edit_controls()
        if self.edit_var.get():
            self.status_var.set("Düzenleme modu açık — hücreye çift tıklayarak "
                                "değeri değiştirin.")
        else:
            self._update_status()

    def _update_edit_controls(self) -> None:
        state = "normal" if self.edit_var.get() else "disabled"
        self.add_btn.configure(state=state)
        self.del_btn.configure(state=state)
        self.edit_menu.entryconfigure("Satır Ekle", state=state)
        self.edit_menu.entryconfigure("Seçili Satırları Sil", state=state)

    def _on_double_click(self, event) -> None:
        if self.edit_var.get():
            self._begin_cell_edit(event)
        else:
            self._show_row_detail(event)

    def _begin_cell_edit(self, event) -> None:
        if not self.data:
            return
        self._commit_cell_edit()
        row_id = self.tree.identify_row(event.y)
        col_id = self.tree.identify_column(event.x)  # "#1", "#2", ...
        if not row_id or not col_id:
            return
        col_index = int(col_id[1:]) - 1
        if col_index < 0 or col_index >= self.data.col_count:
            return
        bbox = self.tree.bbox(row_id, col_id)
        if not bbox:  # hucre gorunur degilse
            return
        x, y, w, h = bbox
        entry = tk.Entry(self.tree, relief="solid", borderwidth=1)
        entry.insert(0, self.tree.set(row_id, f"c{col_index}"))
        entry.select_range(0, "end")
        entry.place(x=x, y=y, width=w, height=h)
        entry.focus_set()
        entry.bind("<Return>", lambda e: self._commit_cell_edit())
        entry.bind("<Escape>", lambda e: self._cancel_cell_edit())
        entry.bind("<FocusOut>", lambda e: self._commit_cell_edit())
        self._edit_entry = entry
        self._edit_ctx = (row_id, col_index)

    def _commit_cell_edit(self) -> None:
        entry = self._edit_entry
        if entry is None or self._edit_ctx is None:
            return
        self._edit_entry = None
        row_id, col_index = self._edit_ctx
        self._edit_ctx = None
        new_val = entry.get()
        entry.destroy()

        row = self._item_to_row.get(row_id)
        if row is None:
            return
        if row[col_index] != new_val:
            row[col_index] = new_val  # ayni referans oldugu icin veri de degisir
            self.tree.set(row_id, f"c{col_index}", new_val)
            self._mark_dirty()

    def _cancel_cell_edit(self) -> None:
        entry = self._edit_entry
        if entry is None:
            return
        self._edit_entry = None
        self._edit_ctx = None
        entry.destroy()

    def add_row(self) -> None:
        if not self.data:
            messagebox.showinfo("Bilgi", "Önce bir CSV dosyası açın.")
            return
        if not self.edit_var.get():
            self.edit_var.set(True)
            self._toggle_edit_mode()
        new_row = [""] * self.data.col_count
        self.data.rows.append(new_row)
        self._mark_dirty()
        self._apply_filter()
        # Yeni satiri bul, sec ve gorunur yap
        for iid, row in self._item_to_row.items():
            if row is new_row:
                self.tree.selection_set(iid)
                self.tree.see(iid)
                break
        self.status_var.set("Yeni boş satır eklendi — hücreye çift tıklayıp "
                            "doldurabilirsiniz.")

    def delete_rows(self) -> None:
        if not self.data:
            return
        if not self.edit_var.get():
            self.status_var.set("Silmek için önce düzenleme modunu açın.")
            return
        self._commit_cell_edit()
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Bilgi", "Silmek için tablodan satır seçin.")
            return
        if not messagebox.askyesno(
                "Onay", f"Seçili {len(selection)} satır silinsin mi?"):
            return
        targets = {id(self._item_to_row[iid]) for iid in selection
                   if iid in self._item_to_row}
        self.data.rows = [r for r in self.data.rows if id(r) not in targets]
        self._mark_dirty()
        self._apply_filter()
        self.status_var.set(f"{len(targets)} satır silindi.")

    def _on_delete_key(self, _event) -> None:
        # Metin girisi odaktayken Delete tusu satir silmesin
        if self.focus_get() in (self.search_entry, self._edit_entry):
            return
        if self.edit_var.get():
            self.delete_rows()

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

    def _show_guide(self) -> None:
        """Bicimlendirilmis, kaydirilabilir kullanim kilavuzunu acar."""
        # Zaten aciksa yeni pencere acma, mevcut olani one getir
        if getattr(self, "_guide_win", None) and self._guide_win.winfo_exists():
            self._guide_win.deiconify()
            self._guide_win.lift()
            self._guide_win.focus_set()
            return

        th = self.theme
        win = tk.Toplevel(self)
        self._guide_win = win
        win.title("Kullanım Kılavuzu — CSV Reader")
        win.geometry("780x640")
        win.minsize(560, 420)
        win.configure(bg=th["bg"])
        win.transient(self)

        wrap = ttk.Frame(win, padding=1)
        wrap.pack(fill="both", expand=True)

        text = tk.Text(wrap, wrap="word", relief="flat", padx=28, pady=22,
                       bg=th["panel"], fg=th["fg"], cursor="arrow",
                       borderwidth=0, highlightthickness=0,
                       selectbackground=th["accent"],
                       selectforeground=th["accent_fg"])
        vsb = ttk.Scrollbar(wrap, orient="vertical", command=text.yview)
        text.configure(yscrollcommand=vsb.set)
        text.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        # Bicem etiketleri
        text.tag_configure("title", font=("Segoe UI", 17, "bold"),
                           foreground=th["accent"], spacing3=14)
        text.tag_configure("h2", font=("Segoe UI", 12, "bold"),
                           foreground=th["accent"], spacing1=16, spacing3=6)
        text.tag_configure("body", font=("Segoe UI", 10),
                           spacing1=2, spacing3=6, lmargin1=2, lmargin2=2)
        text.tag_configure("bullet", font=("Segoe UI", 10), spacing3=4,
                           lmargin1=18, lmargin2=32)
        text.tag_configure("kbd", font=("Consolas", 10), spacing3=2,
                           lmargin1=18, lmargin2=18)

        for style, line in GUIDE_CONTENT:
            if style == "bullet":
                text.insert("end", f"•  {line}\n", "bullet")
            elif style == "kbd":
                text.insert("end", f"{line}\n", "kbd")
            else:
                text.insert("end", f"{line}\n", style)

        text.configure(state="disabled")  # salt okunur (kopyalanabilir kalir)
        win.bind("<Escape>", lambda e: win.destroy())
        text.focus_set()

    def _show_about(self) -> None:
        messagebox.showinfo(
            "Hakkında",
            f"CSV Reader v{__version__}\n\n"
            "CSV dosyalarını tablo halinde görüntüleyen, düzenleyen hafif\n"
            "bir uygulama.\n\n"
            "Özellikler: otomatik kodlama/ayraç algılama, sütuna göre\n"
            "sıralama, gelişmiş arama (içerir/başlar/biter/tam/regex),\n"
            "hücre düzenleme, satır ekleme/silme, aydınlık/karanlık tema,\n"
            "görünümü dışa aktarma.\n\n"
            "Ayrıntılı kullanım için F1 ile Kullanım Kılavuzu’nu açın.\n\n"
            "Kısayollar: Ctrl+O Aç · Ctrl+F Ara · Ctrl+E Düzenleme ·\n"
            "Ctrl+N Satır Ekle · Del Sil · Ctrl+T Tema · Ctrl+S Dışa Aktar ·\n"
            "Ctrl+Shift+S Kaydet · Esc Aramayı Sıfırla · F1 Kılavuz · "
            "Ctrl+Q Çıkış")
