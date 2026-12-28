# Niş Matrisi, Yüzsüz Arketipler ve Ölçek Geometrisi

Bu dosya araştırma yapılamadığında **yedek karar motorudur**, araştırma yapıldığında ise **kontrol listesidir**. Araştırma başka bir kalıp gösteriyorsa araştırmaya uy.

## 1. Yedi Nişlik Matris

| Niş | Yazı görünüşü (prompt karşılığı) | Yazı işleme | 60-30-10 renk | Kişi ve bakış | Örnek kanca |
|---|---|---|---|---|---|
| **Yapay zeka / Teknoloji / Yazılım** | Kalın geometrik sans (Montserrat ExtraBold, Archivo Black aesthetic) | T1 özne arkası dev kelime ya da sakin negatif alanda beyaz + tek vurgu kelimesi | %60 derin petrol/kobalt, %30 doğal ten ve mat donanım, %10 kehribar ya da elektrik camgöbeği | Araç/sonuç odaklıysa yüzsüz ya da küçük tepki + sade arayüz; kişisel incelemede kişi nesneye/yazıya bakar | "SIFIR KOD", "ÜCRETSİZ RAKİP" |
| **Finans / İş / Ekonomi** | Otoriter, temiz kalın sans (Montserrat ExtraBold, Roboto Black aesthetic) | Tek blok başlık, çizgi roman efekti yok; rakamda tek vurgu rengi | %60 koyu lacivert/kömür, %30 sıcak ışıklı özne, %10 zümrüt yeşili ya da mercan | Kişisel finansta kameraya güven veren bakış; iş stratejisinde grafik ya da obje | "GİZLİ MALİYET", "%80 KAYIP" |
| **Belgesel / Tarih / Gizem / Suç** | Sıkıştırılmış editoryal sans ya da kalın slab serif (Oswald Bold aesthetic) | T6, geniş harf aralığı, özne arkası yazı | %60 düşük doygun arduvaz/sepya, %30 Rembrandt ışıklı özne, %10 koyu kızıl ya da antik altın | Arşiv objesi, harita, silüet ya da ciddi, düşünceli yüz | "KAYIP DOSYA", "KİMSE BİLMİYOR" |
| **Oyun / Meydan okuma / Eğlence** | Maksimum kalın condensed display (Anton, Bebas Neue aesthetic) | T7, kalın koyu dış hat + sert gölge | %60 canlı mor/lacivert, %30 parlak özne, %10 parlak sarı/turuncu | Büyük yüz (%40-50 alan), enerjik ama karikatür olmayan tepki | "İMKANSIZ SON", "100 SAAT" |
| **Eğitim / Rehber / Nasıl yapılır** | Çok okunaklı modern sans (Poppins ExtraBold aesthetic) | Temiz sol-sağ bölünme (yüz bir yanda, 2-3 kelimelik sonuç diğer yanda) ya da T5 | %60 temiz açık nötr ya da koyu mavi, %30 net özne/ekran, %10 elektrik mavi ya da sarı | Anlatıcı markaysa doğrudan bakış; teknik rehberde önce/sonra ya da sade diyagram | "5 DAKİKADA", "DOĞRU YÖNTEM" |
| **Vlog / Yaşam / Seyahat** | Sıcak condensed sans ya da zarif kalın serif (Barlow Condensed aesthetic) | T8 dergi kapağı derinliği, 1-2 kelime ya da yazısız | %60 altın saat/açık krem, %30 doğal kontrastlı özne, %10 terracotta ya da sıcak beyaz | Büyük ön plan yüz + ikonik mekan ya da yazısız güçlü an | "İLK GÜN", "TEK BAŞIMA" |
| **Ürün inceleme / Kıyaslama** | Keskin nötr kalın sans (Bebas Neue, Archivo Black aesthetic) | Bölünmüş ekran (eski/soğuk ve yeni/sıcak) ya da tek ürün + tek karar kelimesi | %60 soğuk ve sıcak ikili blok, %30 kahraman ürün, %10 parlak sarı/yeşil ya da kırmızı çarpı | Yüzsüz ürün ya da ürünü tutan kişi, bakış ürüne | "DEĞER Mİ?", "ESKİ vs YENİ" |

## 2. Özne Arkası Yazı (Text Behind Subject)

Üç katmanlı derinlik:
1. **Arka plan:** Sakin, sığ alan derinlikli atmosfer (%60 renk).
2. **Orta katman, dev yazı:** Üst-orta hizada, 1280x720 tuvalde 150-200 px yüksekliğinde (kapak yüksekliğinin %25-30'u).
3. **Ön plan, özne:** Baş ve omuzlar harflerin yalnızca %10-25'ini örter; yüz asla yazıyla kesilmez; ince kontur ışığı özneyi yazıdan ve zeminden ayırır.

## 3. Yüzsüz Arketipler

- **Tek kahraman obje:** Sinematik ışıklı tek odak nesnesi + en fazla 2-3 kelime.
- **Önce / Sonra:** Sol yarı soluk, soğuk, sorunlu; sağ yarı canlı, sıcak, çözülmüş. Ortadaki keskin kontrast hikayeyi anlatır.
- **Görsel kanıt:** Tek temiz grafik eğrisi, para/maliyet sembolü ya da soyut arayüz kartı. Ekranlarda okunmayan sahte yazı yasak.

## 4. Ölçek, Güvenli Alan ve Koyu Mod

- **Boyut:** 16:9; mümkünse 3840x2160 (4K), en az 1280x720. Dosya: masaüstünde 50 MB'a kadar, mobil uygulamadan yüklemede 2 MB sınırı olabilir; teslimde JPEG 1280x720 kopyası ver.
- **Mobil:** Akış kartında en küçük boyut yaklaşık 168x94 px. Üçten fazla bağımsız öğe okunurluğu belirgin biçimde düşürür.
- **Güvenli alan (1280x720 referans):** Her kenardan yaklaşık 90 px pay, merkezde yaklaşık 1100x620 px.
  - Üst kenar: bazı yüzeylerde kırpılabilir.
  - Sağ alt köşe: süre etiketi (yasak bölge).
  - Alt şerit: üzerine gelince oynatma çubuğu (yasak bölge).
- **Koyu mod:** Dış kenarları saf `#000000` yapma; `#0F0F0F` arayüzden ayrışacak hafif parlaklık ya da renk derinliği bırak.
- **Parlaklık ayrımı:** Siyah-beyaza çevrildiğinde bile özne, yazı ve zemin ayrışmalı.

## 5. Shorts (9:16) uyarlaması

- Oran 9:16, ana yazı ve yüz üst-orta üçte birde.
- Alt %20 ve sağ kenar şeridi arayüz öğeleriyle kapanır; kritik öğe koyma.
- Kapak yazısı 1-2 kelimeye insin.
