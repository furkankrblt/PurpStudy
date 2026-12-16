# Değişiklik Günlüğü

Bu projedeki önemli değişiklikler bu dosyada listelenir.

## [0.3.0] - 2026-12-15

### Eklendi
- Koyu ve açık mod; sol menüde animasyonlu Koyu / Açık geçiş anahtarı
- Açık lavanta ve beyaz tonlarında yeni `light.qss` teması
- Temalar arasında yumuşak geçiş (cross-fade) animasyonu
- Seçilen temanın SQLite'a kaydedilmesi ve bir sonraki açılışta hatırlanması

### Değişti
- Stil dosyaları `dark.qss` ve `light.qss` olarak ikiye ayrıldı
- Grafik, ilerleme çubukları, kartlar ve ikonlar artık seçili temanın renklerini kullanıyor
- Bağımlılık, kurulumu küçültmek için `PySide6-Essentials` olarak değiştirildi

## [0.2.0] - 2026-12-15

### Eklendi
- Ana Sayfa: günlük hedef ilerleme çubuğu, özet kartları, son kayıtlar
- Derslerim: ders kartları, derse özel soru ekleme, ders ekleme ve silme
- İstatistikler: son 7 günün bar grafiği, günlük ortalama, doğruluk oranı, ders bazlı dağılım
- Ayarlar: LGS / TYT / AYT ders setleri, günlük soru hedefi
- Soru ekleme penceresi (doğru / yanlış / boş girişi ve tarih seçimi)
- Sayfa geçişi, sayaç, ilerleme çubuğu, hover ve bildirim animasyonları
- SQLite veri katmanı ve birim testleri

## [0.1.0] - 2026-12-15

### Eklendi
- Proje iskeleti, `README.md`, `.gitignore` ve `requirements.txt`
