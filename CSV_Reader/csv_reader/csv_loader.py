"""CSV dosyasi yukleme: kodlama ve ayrac otomatik algilama."""
from __future__ import annotations

import csv
from dataclasses import dataclass, field

# Denenecek kodlamalar (sirali): BOM'lu UTF-8, UTF-8, Turkce Windows, Latin-1
ENCODINGS = ("utf-8-sig", "utf-8", "cp1254", "latin-1")
DELIMITERS = ",;\t|"


@dataclass
class CSVData:
    path: str
    encoding: str
    delimiter: str
    headers: list[str] = field(default_factory=list)
    rows: list[list[str]] = field(default_factory=list)

    @property
    def row_count(self) -> int:
        return len(self.rows)

    @property
    def col_count(self) -> int:
        return len(self.headers)


def detect_encoding(path: str) -> str:
    """Dosyayi sirayla kodlamalarla acmayi dener, ilk basariliyi dondurur."""
    for enc in ENCODINGS:
        try:
            with open(path, "r", encoding=enc) as f:
                f.read(65536)
            return enc
        except (UnicodeDecodeError, UnicodeError):
            continue
    return "latin-1"  # latin-1 hicbir zaman hata vermez, guvenli varsayilan


def detect_delimiter(sample: str) -> str:
    try:
        return csv.Sniffer().sniff(sample, delimiters=DELIMITERS).delimiter
    except csv.Error:
        # Sniffer basarisiz olursa en sik gecen ayraci sec
        counts = {d: sample.count(d) for d in DELIMITERS}
        best = max(counts, key=counts.get)
        return best if counts[best] > 0 else ","


def load_csv(path: str, encoding: str | None = None,
             delimiter: str | None = None) -> CSVData:
    """CSV dosyasini okur; kodlama/ayrac verilmezse otomatik algilar."""
    enc = encoding or detect_encoding(path)

    with open(path, "r", encoding=enc, newline="") as f:
        sample = f.read(65536)
        f.seek(0)
        delim = delimiter or detect_delimiter(sample)
        reader = csv.reader(f, delimiter=delim)
        try:
            headers = next(reader)
        except StopIteration:
            return CSVData(path=path, encoding=enc, delimiter=delim)

        headers = [h.strip() or f"Sutun {i + 1}" for i, h in enumerate(headers)]
        n_cols = len(headers)
        rows = []
        for row in reader:
            # Eksik hucreleri doldur, fazlaliklari kirpmadan basliklara ekle
            if len(row) < n_cols:
                row = row + [""] * (n_cols - len(row))
            elif len(row) > n_cols:
                for j in range(n_cols, len(row)):
                    headers.append(f"Sutun {j + 1}")
                n_cols = len(headers)
                rows = [r + [""] * (n_cols - len(r)) for r in rows]
            rows.append(row)

    return CSVData(path=path, encoding=enc, delimiter=delim,
                   headers=headers, rows=rows)


def save_csv(path: str, headers: list[str], rows: list[list[str]],
             delimiter: str = ",") -> None:
    """Verilen tabloyu UTF-8 (BOM'lu, Excel uyumlu) olarak kaydeder."""
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, delimiter=delimiter)
        writer.writerow(headers)
        writer.writerows(rows)
