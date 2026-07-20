# Masaüstü Araçları (Desktop Tools)

Bu depo, günlük işlerinizi kolaylaştırmak için geliştirilmiş iki adet masaüstü yardımcı aracını içerir: **MD Reader** ve **CSV Reader**.

---

## Projeler

### 1. MD Reader
Markdown (`.md`) uzantılı dosyaları görsel olarak okumanızı ve analiz etmenizi sağlayan masaüstü aracı.

* **Özellikler:** HTML dönüşümü, canlı önizleme, hızlı arama.
* **Dizin:** `/md_reader`

### 2. CSV Reader
CSV dosyalarını hızlıca yükleyip filtreleyebileceğiniz, sıralayıp dışa aktarabileceğiniz hafif masaüstü aracı. Yalnızca Python standart kütüphanesini kullanır, ek bağımlılık gerektirmez.

* **Özellikler:** Otomatik kodlama/ayraç algılama, hızlı arama ve filtreleme, sütuna göre sıralama, tablo görünümü, aydınlık/karanlık tema, CSV dışa aktarma.
* **Dizin:** `/CSV_Reader`

---

## Kurulum ve Çalıştırma

Projeleri çalıştırmak için aşağıdaki adımları sırasıyla takip edin:

### 1. Sanal Ortam Oluşturun (Önerilen)
```bash
# Sanal ortam oluşturma
python -m venv .venv

# Sanal ortamı aktif etme (Windows)
.venv\Scripts\activate

# Sanal ortamı aktif etme (macOS/Linux)
source .venv/bin/activate
```

### 2. Uygulamaları Çalıştırın
Çalıştırmak istediğiniz projenin dizinine gidip gereklilikleri yükleyin ve ana dosyayı başlatın:

* **MD Reader için:**
  ```bash
  cd md_reader
  pip install -r requirements.txt
  python md_viewer.py
  ```
* **CSV Reader için:** (ek bağımlılık gerekmez, Python 3.10+ yeterlidir)
  ```bash
  cd CSV_Reader
  python main.py
  ```