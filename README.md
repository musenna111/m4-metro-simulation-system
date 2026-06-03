# M4 Metro Operasyon Merkezi Simülasyon Sistemi

## Proje Hakkında

Bu proje, İstanbul Metro M4 Kadıköy–Kartal hattı için geliştirilmiş veri destekli bir metro operasyon ve yolcu yoğunluk simülasyon sistemidir.

Sistem; gerçek yolcu verilerini analiz ederek saatlik yoğunluk değişimlerini, gün bazlı ve mevsimsel farklılıkları incelemekte, ayrıca sefer aralığı, arıza senaryoları ve İstanbulkart Nezaket Puanı gibi operasyonel senaryoları simüle etmektedir.

Proje kapsamında ayrık olay simülasyonu (Discrete Event Simulation - DES) yaklaşımı kullanılmıştır.

---

## Özellikler

* İstasyon bazlı yolcu analizi
* Yaş gruplarına göre yolcu dağılımı
* Saatlik yoğunluk profili analizi
* Gün bazlı yoğunluk karşılaştırmaları
* Mevsimsel yoğunluk analizleri
* Sefer aralığı simülasyonu
* Arıza senaryosu simülasyonu
* İstanbulkart Nezaket Puanı sistemi
* Yoğunluk haritası görselleştirmesi
* Excel formatında rapor oluşturma
* İnteraktif grafikler ve veri görselleştirme

---

## Kullanılan Teknolojiler

* Python
* Pandas
* NumPy
* SimPy
* Plotly
* Streamlit
* OpenPyXL

---

## Veri Kaynağı

* İstanbul Büyükşehir Belediyesi (İBB) Açık Veri Portalı
* M4 Kadıköy – Kartal Metro Hattı Yolcu Verileri

---

## Simülasyon Parametreleri

### Tren Yapısı

* 4 Vagonlu Sistem

### Kapasite

* Toplam Kapasite: ~1100 Yolcu
* Oturan Yolcu Kapasitesi: ~200 Yolcu
* Ayakta Yolcu Kapasitesi: ~900 Yolcu

### Simülasyon Motoru

* SimPy DES (Discrete Event Simulation)

---

## Veri Ön İşleme

Projede analizlerden önce veri temizleme ve ölçekleme işlemleri uygulanmıştır.

* Eksik veriler kontrol edilmiştir.
* Yolcu yoğunluk verileri normalize edilmiştir.
* Min-Max ölçekleme uygulanmıştır.
* Gün ve mevsim bazlı karşılaştırmalar için ölçeklenmiş veriler kullanılmıştır.

---

## Ekran Görüntüleri

### Ana Sayfa

![Ana Sayfa](screenshots/01_home.png)

### İstasyon ve Yolcu Profili Analizi

![İstasyon ve Yolcu Profili Analizi](screenshots/02_station_age_analysis.png)

### Saatlik Yoğunluk Profili

![Saatlik Yoğunluk Profili](screenshots/03_hourly_density.png)

### Gün Bazlı Analiz

![Gün Bazlı Analiz](screenshots/04_daily_analysis.png)

### Mevsimsel Analiz

![Mevsimsel Analiz](screenshots/05_seasonal_analysis.png)

### Sefer Aralığı Simülasyonu

![Sefer Aralığı Simülasyonu](screenshots/06_headway_simulation.png)

### Arıza Senaryosu

![Arıza Senaryosu](screenshots/07_failure_scenario.png)

### İstanbulkart / Nezaket Puanı

![İstanbulkart / Nezaket Puanı](screenshots/08_nezaket_score.png)

### Yoğunluk Haritası

![Yoğunluk Haritası](screenshots/09_density_map.png)

### Sonuçlar ve Rapor

![Sonuçlar ve Rapor](screenshots/10_results_report.png)

---

## Kurulum

### 1. Projeyi Klonlayın

```bash
git clone https://github.com/kullaniciadi/m4-metro-operasyon-merkezi.git
cd m4-metro-operasyon-merkezi
```

### 2. Sanal Ortam Oluşturun

```bash
python -m venv .venv
```

### 3. Sanal Ortamı Aktifleştirin

Windows:

```bash
.venv\Scripts\activate
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### 4. Gerekli Paketleri Kurun

```bash
pip install -r requirements.txt
```

### 5. Uygulamayı Çalıştırın

```bash
streamlit run app.py
```

---

## Proje Yapısı

```text
M4-Metro-Operasyon-Merkezi
│
├── app.py
├── requirements.txt
├── README.md
│
├── data/
│
├── src/
│
└── screenshots/
    ├── 01_home.png
    ├── 02_station_age_analysis.png
    ├── 03_hourly_density.png
    ├── 04_daily_analysis.png
    ├── 05_seasonal_analysis.png
    ├── 06_headway_simulation.png
    ├── 07_failure_scenario.png
    ├── 08_nezaket_score.png
    ├── 09_density_map.png
    └── 10_results_report.png
```

---

## Geliştirici

Muhammet Ali Furkan Karamert

Mersin Üniversitesi
Bilişim Sistemleri ve Teknolojileri Bölümü

---

## Lisans

Bu proje eğitim ve akademik amaçlarla geliştirilmiştir.