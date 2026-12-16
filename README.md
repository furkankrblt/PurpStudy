<div align="center">

<img src="assets/icons/logo.svg" width="88" alt="PurpStudy logosu">

# PurpStudy

**LGS ve YKS'ye hazırlanan öğrenciler için mor temalı, modern bir soru takip uygulaması**

Hangi dersten kaç soru çözdüğünü kaydet, günlük hedefini takip et, serini bozma. 💜

[![Tests](https://github.com/furkankrblt/PurpStudy/actions/workflows/tests.yml/badge.svg)](https://github.com/furkankrblt/PurpStudy/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-Qt%206-41CD52?logo=qt&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-yerel-003B57?logo=sqlite&logoColor=white)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-7C3AED)
[![License: MIT](https://img.shields.io/badge/lisans-MIT-A855F7)](LICENSE)

<img src="docs/screenshots/banner.png" alt="PurpStudy koyu ve açık mod" width="100%">

</div>

## 📖 Uygulama Hakkında

Sınava hazırlanırken en çok sorulan soru şudur: *"Bugün yeterince çalıştım mı?"* PurpStudy bu soruya net bir cevap verir. Öğrenci gün içinde çözdüğü soruları ders ders girer; uygulama da günlük hedefe ne kadar yaklaşıldığını, haftalık toplamı, kaç gündür aralıksız çalışıldığını ve hangi derse ne kadar ağırlık verildiğini gösterir.

Uygulama tamamen çevrimdışı çalışır, hesap açmayı gerektirmez ve tüm veriler yalnızca öğrencinin bilgisayarında saklanır.

## ✨ Özellikler

| | Özellik | Açıklama |
|---|---|---|
| 🏠 | **Ana Sayfa** | Animasyonlu günlük hedef çubuğu, bugün / bu hafta / toplam soru ve günlük seri kartları, son kayıtlar |
| ➕ | **Hızlı Soru Ekleme** | Ders, soru sayısı ve tarih seçimi; isteğe bağlı doğru / yanlış / boş girişi; tek tıkla 10-20-30-40-50 |
| 📚 | **Derslerim** | Her ders için kart, toplam çözülen soru ve paylaşım oranı, derse özel ekleme, ders ekleme ve silme |
| 📊 | **İstatistikler** | Son 7 günün bar grafiği, günlük ortalama, doğruluk oranı, ders bazlı dağılım |
| 🎯 | **Sınav Modları** | LGS, YKS TYT ve YKS AYT ders setlerini tek tıkla yükleme |
| 🌗 | **Koyu / Açık Mod** | Animasyonlu geçiş anahtarı; seçilen tema bir sonraki açılışta hatırlanır |
| ✨ | **Akıcı Arayüz** | Sayfa geçişleri, sayan sayaçlar, dolan ilerleme çubukları, hover efektleri ve bildirimler |
| 💾 | **Yerel Veri** | Kurulum gerektirmeyen SQLite veritabanı; internet bağlantısı gerekmez |

## 🖼️ Ekran Görüntüleri

| | 🌙 Koyu Mod | ☀️ Açık Mod |
|---|---|---|
| **Ana Sayfa** | <img src="docs/screenshots/dashboard-dark.png" width="420"> | <img src="docs/screenshots/dashboard-light.png" width="420"> |
| **Soru Ekle** | <img src="docs/screenshots/add-entry-dark.png" width="420"> | <img src="docs/screenshots/add-entry-light.png" width="420"> |
| **Derslerim** | <img src="docs/screenshots/subjects-dark.png" width="420"> | <img src="docs/screenshots/subjects-light.png" width="420"> |
| **İstatistikler** | <img src="docs/screenshots/statistics-dark.png" width="420"> | <img src="docs/screenshots/statistics-light.png" width="420"> |
| **Ayarlar** | <img src="docs/screenshots/settings-dark.png" width="420"> | <img src="docs/screenshots/settings-light.png" width="420"> |

## 🚀 Kurulum

> Gereksinim: **Python 3.10** veya daha yeni bir sürüm

```bash
git clone https://github.com/furkankrblt/PurpStudy.git
cd PurpStudy

python -m venv venv

# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

<details>
<summary><b>Windows PowerShell'de <code>activate</code> hata veriyorsa</b></summary>

Bazı bilgisayarlarda PowerShell betikleri engellidir. Ortamı aktif etmeden sanal ortamdaki Python'u doğrudan kullanabilirsin:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe main.py
```

</details>

## ▶️ Kullanım

```bash
python main.py
# veya
python -m purpstudy
```

1. **Ayarlar** sayfasından sınav modunu (LGS, TYT veya AYT) seç ve ders setini yükle.
2. İstersen günlük soru hedefini değiştir (varsayılan: 150).
3. Her çalışmadan sonra **Soru Ekle** ile çözdüğün soruları kaydet.
4. **Ana Sayfa** ve **İstatistikler** üzerinden ilerlemeni takip et.
5. Sol menüdeki 🌙 / ☀️ anahtarıyla temayı değiştir.

Veriler proje klasöründeki `purpstudy.db` dosyasında saklanır. Farklı bir veritabanı dosyası kullanmak için `PURPSTUDY_DB` ortam değişkenine dosya yolunu verebilirsin.

## 🏗️ Mimari

Uygulama üç katmandan oluşur. Arayüz yalnızca servis katmanıyla konuşur, veritabanına doğrudan erişmez:

```mermaid
flowchart LR
    UI["🖥️ Arayüz<br/>purpstudy/ui"] -->|çağırır| S["⚙️ StudyService<br/>purpstudy/core"]
    S -->|data_changed sinyali| UI
    S --> DB["💾 Database<br/>purpstudy/data"]
    DB --> F[("purpstudy.db")]
    T["🎨 ThemeManager"] -->|changed sinyali| UI
    A["📁 assets<br/>QSS · JSON · SVG"] --> UI
```

- **Servis katmanı** (`StudyService`) tüm iş kurallarını içerir: özet hesaplama, seri (streak), doğruluk oranı, ders seti yükleme. Veri değiştiğinde `data_changed` sinyalini yayar ve açık olan sayfa kendini yeniler.
- **Tema sistemi** iki paletten ve iki QSS dosyasından oluşur. Elle çizilen bileşenler (kartlar, grafik, ilerleme çubukları, menü butonları) renklerini anlık olarak aktif paletten okur. İkonlar SVG'den çizilir ve tema değişince yeniden boyanır.
- **Metinler** kodda değil `assets/i18n/tr.json` dosyasında, **ders setleri** de `assets/presets/exams.json` dosyasında tutulur. Yeni bir dil ya da sınav eklemek için kod değiştirmek gerekmez.
- **Animasyonlar** `QPropertyAnimation`, `QVariantAnimation` ve `QGraphicsOpacityEffect` ile yapılır.

## 🎨 Renk Paleti

| Rol | 🌙 Koyu | ☀️ Açık |
|---|---|---|
| Arka plan | `#13111C` | `#F6F4FF` |
| Kart | `#241E38` | `#FFFFFF` |
| Kenar menü | `#16131F` | `#EFEAFF` |
| Kenarlık | `#2E2747` | `#E4DCFA` |
| Vurgu gradienti | `#7C3AED` → `#A855F7` | `#7C3AED` → `#9333EA` |
| Ana metin | `#F3F0FF` | `#1E1633` |
| İkincil metin | `#A799C9` | `#6B5B8E` |

## 📁 Proje Yapısı

```
PurpStudy/
├── main.py                     # Başlatıcı
├── requirements.txt
├── purpstudy/
│   ├── app.py                  # QApplication kurulumu
│   ├── paths.py                # Dosya yolları
│   ├── i18n.py                 # Metin yükleyici
│   ├── core/
│   │   ├── models.py           # Veri sınıfları
│   │   ├── presets.py          # Ders setleri
│   │   └── service.py          # İş mantığı
│   ├── data/
│   │   └── database.py         # SQLite katmanı
│   └── ui/
│       ├── main_window.py      # Ana pencere, sayfa ve tema geçişleri
│       ├── theme.py            # Paletler ve ThemeManager
│       ├── animations.py       # Ortak animasyon yardımcıları
│       ├── pages/              # Ana Sayfa, Derslerim, İstatistikler, Ayarlar
│       ├── dialogs/            # Soru ekleme, onay, metin giriş pencereleri
│       └── widgets/            # Menü, kartlar, grafik, ilerleme çubuğu, bildirim, tema anahtarı
├── assets/
│   ├── i18n/tr.json            # Arayüz metinleri
│   ├── presets/exams.json      # LGS / TYT / AYT dersleri
│   ├── icons/                  # SVG ikonlar
│   └── styles/                 # dark.qss, light.qss
├── tests/                      # Birim testleri
└── docs/screenshots/           # README görselleri
```

## 🧪 Testler

```bash
python -m unittest -v
```

Testler; günlük, haftalık ve toplam soru hesaplarını, seri (streak) mantığını, ders setlerinin yüklenmesini, ders silinince kayıtların da silinmesini, doğruluk oranını ve tema tercihinin kaydını kontrol eder. Her `push` işleminde GitHub Actions üzerinde Windows ve Linux'ta otomatik çalışır.

## 🗺️ Yol Haritası

- [x] Proje kurulumu
- [x] Ekranlar, mor tema ve çekirdek özellikler
- [x] Koyu / açık mod
- [ ] Deneme sınavı net takibi
- [ ] Haftalık ve aylık hedefler
- [ ] Verileri CSV olarak dışa aktarma
- [ ] Tek tıkla kurulabilen Windows sürümü (`.exe`)

## 🤝 Katkıda Bulunma

Öneri ve hata bildirimleri için [Issues](https://github.com/furkankrblt/PurpStudy/issues) sekmesini kullanabilirsin. Kod katkısı için projeyi fork'layıp yeni bir branch'te çalışman ve testlerin geçtiğinden emin olduktan sonra pull request açman yeterli.

## 📄 Lisans

Bu proje [MIT Lisansı](LICENSE) ile lisanslanmıştır.

## 👤 Geliştirici

**furkankrblt** · [GitHub](https://github.com/furkankrblt)

<div align="center">

Projeyi beğendiysen bir ⭐ bırakmayı unutma!

</div>
