# 📊 CSV Reader

CSV dosyalarını tablo halinde, anlaşılır ve düzenli biçimde görüntüleyen hafif bir masaüstü uygulaması. Yalnızca Python standart kütüphanesini kullanır — hiçbir ek bağımlılık gerektirmez.

## ✨ Özellikler

- **Otomatik algılama** — Dosya kodlaması (UTF-8, Windows-1254/Türkçe, Latin-1) ve ayraç (`,` `;` sekme `|`) otomatik tespit edilir
- **🌙 Aydınlık / Karanlık tema** — Tek tıkla geçiş, tercih kalıcı olarak saklanır
- **Sıralama** — Sütun başlığına tıklayarak artan/azalan sıralama (sayılar sayısal olarak sıralanır)
- **🔍 Gelişmiş arama ve filtreleme** — Beş arama modu (İçerir, İle Başlar, İle Biter, Tam Eşleşme, **Regex**), büyük/küçük harf duyarlılığı (`Aa`) ve tüm sütunlarda veya seçili tek sütunda anlık arama
- **✕ Aramayı sıfırla** — Arama metnini, sütunu, modu ve harf duyarlılığını tek tuşla temizler (`Esc`)
- **✏️ Düzenleme (isteğe bağlı)** — Düzenleme modu açıkken hücreye çift tıklayıp değeri değiştirme
- **➕ Satır ekleme / 🗑️ silme** — Yeni satır ekleme, seçili satır(lar)ı silme
- **💾 Kaydet** — Değişiklikleri açık olan dosyaya geri yazma (`Ctrl+Shift+S`); kaydedilmemiş değişiklik varsa çıkışta uyarır
- **Satır detayı** — Düzenleme modu kapalıyken bir satıra çift tıklayınca alan–değer görünümü açılır
- **💾 Dışa aktarma** — Filtrelenmiş/sıralanmış görünümü Excel uyumlu CSV olarak kaydetme
- **Son dosyalar** — En son açılan 8 dosyaya hızlı erişim
- **Şerit görünüm** — Tek/çift satırlar farklı renkte, otomatik sütun genişliği
- **❓ Kullanım Kılavuzu** — Uygulama içi, biçimlendirilmiş ve ayrıntılı kılavuz (`F1`)

## 🚀 Kurulum ve Çalıştırma

Python 3.10+ yeterlidir, ek paket gerekmez:

```bash
git clone https://github.com/CihanOzden9/Python-Projects.git
cd Python-Projects/CSV_Reader
python main.py
```

Bir dosyayı doğrudan açmak için:

```bash
python main.py ornek_veri.csv
```

## 📦 Exe'ye Dönüştürme (Windows)

Tek dosyalık `CSVReader.exe` üretmek için hazır scriptlerden birini çalıştırın:

```bat
:: CMD ile
build_exe.bat
```

```powershell
# PowerShell ile
.\build_exe.ps1
```

Scriptler PyInstaller yüklü değilse otomatik yükler. Çıktı: `dist\CSVReader.exe`

Alternatif olarak spec dosyasıyla:

```bash
pip install pyinstaller
pyinstaller CSVReader.spec
```

## ⌨️ Klavye Kısayolları

| Kısayol | İşlev |
|---|---|
| `Ctrl+O` | Dosya aç |
| `Ctrl+F` | Arama kutusuna odaklan |
| `Ctrl+E` | Düzenleme modunu aç/kapat |
| `Ctrl+N` | Satır ekle |
| `Del` | Seçili satır(lar)ı sil |
| `Ctrl+T` | Temayı değiştir |
| `Ctrl+S` | Görünümü dışa aktar |
| `Ctrl+Shift+S` | Değişiklikleri dosyaya kaydet |
| `Esc` | Aramayı sıfırla |
| `F1` | Kullanım kılavuzunu aç |
| `Ctrl+Q` | Çıkış |

## 📁 Proje Yapısı

```
CSV_Reader/
├── main.py               # Giriş noktası
├── csv_reader/
│   ├── app.py            # Ana pencere ve arayüz
│   ├── csv_loader.py     # CSV okuma, kodlama/ayraç algılama
│   ├── themes.py         # Aydınlık/karanlık tema tanımları
│   └── config.py         # Kullanıcı ayarları (tema, son dosyalar)
├── build_exe.bat         # Exe derleme (CMD)
├── build_exe.ps1         # Exe derleme (PowerShell)
├── CSVReader.spec        # PyInstaller spec dosyası
└── ornek_veri.csv        # Deneme için örnek veri
```

## 📄 Lisans

[MIT](LICENSE)
