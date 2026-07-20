# Markdown Reader Pro v2.0 📄

Modern, minimalist ve kullanıcı dostu bir Masaüstü Markdown Görüntüleyici. **PyQt6** ve **Python** ile geliştirilmiştir.

## ✨ Özellikler
* 🌓 **Dinamik Tema:** Tek tıkla (veya `Ctrl+D`) Aydınlık ve Karanlık mod arasında geçiş.
* 🚀 **Modern Arayüz:** GitHub tarzı temiz ve okunaklı tipografi.
* 🎨 **Sözdizimi Renklendirme:** Kod blokları için Pygments tabanlı gerçek renklendirme (her iki temada).
* 📑 **Tam Destek:** Tablolar, kod blokları, listeler ve alıntılar için optimize edilmiş CSS.
* 🖱️ **Sürükle & Bırak:** Bir `.md` dosyasını pencereye bırakarak anında açın.
* 🔍 **Yakınlaştırma:** `Ctrl++` / `Ctrl+-` ile yazı boyutunu ayarlayın.
* 💾 **HTML Dışa Aktarma:** Görüntülenen belgeyi stilleriyle birlikte `.html` olarak kaydedin.
* 📊 **Durum Çubuğu:** Kelime, karakter ve satır sayısı.
* ⌨️ **Klavye Kısayolları:** Hızlı ve akıcı kullanım.

## ⌨️ Kısayollar

| Tuş | İşlev |
| --- | --- |
| `Ctrl+O` | Dosya aç |
| `Ctrl+D` | Tema değiştir |
| `Ctrl++` / `Ctrl+-` | Yakınlaştır / Uzaklaştır |
| `Ctrl+0` | Yakınlaştırmayı sıfırla |
| `F5` | Geçerli dosyayı yeniden yükle |
| `Ctrl+E` | HTML olarak dışa aktar |
| `Ctrl+Q` | Çıkış |

## 🛠 Kurulum

1. Bu depoyu klonlayın:
   ```bash
   git clone https://github.com/CihanOzden9/markdown-reader-pro.git
   cd markdown-reader-pro
   ```

2. Bağımlılıkları yükleyin:
   ```bash
   pip install -r requirements.txt
   ```

## ▶️ Kullanım

```bash
python md_viewer.py
```

Belirli bir dosyayı doğrudan açmak için:

```bash
python md_viewer.py notlar.md
```

Desteklenen biçimler: `.md`, `.markdown`, `.mdown`, `.txt`

## 📦 Gereksinimler

* Python 3.9+
* PyQt6
* Markdown
* Pygments
