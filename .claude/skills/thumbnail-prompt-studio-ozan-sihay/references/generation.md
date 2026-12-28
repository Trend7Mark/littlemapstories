# Üretim Modu: Bağlı Araçla Kapakları Burada Üretmek

Kullanıcı S7'de "Burada üret" seçtiyse uygula. Araç adları ortama göre değişir; aracın kendi açıklamasına göre hareket et.

## 1. Aracı tanı

Görsel üretebilen araçlara örnekler:
- **MCP bağlantıları:** Higgsfield, fal, Ideogram, Canva, Adobe Firefly, vidIQ, Replicate ve benzerleri (araç adında genelde `generate_image`, `image_generate`, `text_to_image`, `run_model` geçer).
- **Yerleşik üretim:** Gemini uygulaması (Nano Banana), ChatGPT görsel üretimi, Antigravity'nin görsel üretim aracı.
- **Komut satırı ajanları (Claude Code, Codex, Gemini CLI):** bağlı bir görsel MCP'si ya da kullanıcının yapılandırdığı bir uzantı (örn. Gemini CLI için Nano Banana uzantısı) varsa onu kullan.

Birden fazla araç ya da model varsa şu sırayla seç: (1) referans görsel destekleyen, (2) yazı doğruluğu yüksek, (3) 16:9 ve en az 1280x720 verebilen. Kullanıcı model adı söylediyse onu kullan. Seçtiğini tek satırda söyle.

## 2. Kimlik kontrolü

- Kullanıcının kendi yüzü kullanılacaksa araç **referans görsel** kabul etmeli. Etmiyorsa üretime başlama; kullanıcıya bunu söyle ve iki yol sun: aynı araçta referans destekleyen başka model, ya da prompt modu.
- Fotoğrafları aracın yükleme yoluyla yükle (bazı araçlar önce yükleme adresi verir, sonra onay ister). Rolleri promptla aynı sırada ver: Image 1 önden portre, Image 2 3/4 açı, varsa poz referansı.
- Yerleşik üretimde (Gemini, ChatGPT) fotoğraflar sohbete eklenmiş olmalı; promptta sırayla adlandır.

## 3. Maliyet ve onay

- Kullanıcının seçtiği adet onay sayılır. Araç bir maliyet tahmini veriyorsa üretimden önce tek satırda söyle ("3 kapak, yaklaşık X kredi").
- Araç beklenmedik yüksek maliyet, ücretli plan ya da sınırsız mod seçimi isterse kullanıcıya sor; kendin seçme.
- Seçilen adetten fazla üretme.

## 4. Üret

- Oran 16:9 (Shorts ise 9:16), çözünürlük en az 1280x720, mümkünse 2K/4K.
- Araç toplu üretim destekliyorsa tüm kapakları tek seferde ve paralel gönder; desteklemiyorsa sırayla.
- Her kapak `prompt-blocks.md` ile yazılmış kendi promptunu kullanır.
- Sonuçları bekle; aracın bekleme/sorgulama yolunu kullan, gereksiz tekrar sorgulama yapma.

## 5. Denetle (her kapak için)

Görseli görüntüleyebiliyorsan aç ve SKILL.md > Adım 7 listesini uygula. Özellikle:
- Yüz o kişi mi, ifade seçilene uygun mu, ağız ve gözler doğal mı?
- Kapak yazısı harfi harfine doğru mu, özel harfler yerinde mi, tek mi?
- Yazı başların arkasındaysa hala okunuyor mu?
- Eller, logolar, ekranlarda anlamsız yazı, sağ alt köşe.

Düzeltme: kapak başına en fazla bir düzeltme. Yazı hatasında hedefli yazı düzeltme şablonu; yüz kaymasında temiz referanslarla yeniden üretim (`model-dialects.md` > Düzeltme şablonları). Düzelmezse teslimde açıkça söyle.

Görseli görüntüleyemiyorsan denetim listesini kullanıcıya ver ve hangi maddelere bakması gerektiğini söyle.

## 6. Teslim

- Görselleri kullanıcıya ortamın dosya/görsel gösterme yoluyla ver.
- Kod çalıştırma varsa:
  ```
  python scripts/thumbnail_sheet.py kapak_A.png kapak_B.png kapak_C.png --labels "A Merak" "B Rakam" "C Mekanizma" --out teslim
  ```
  Bu komut her kapağın 1280x720 JPEG kopyasını ve koyu mod zemininde 168x94 mobil önizlemeli genel bakış sayfasını üretir. Güvenli alan çizgileri için `--safe` ekle.
- Kısa tablo: kapak, tetikleyici, kapak yazısı, eşleşen başlık.
- Test & Compare önerisi: üç farklı tetikleyici, her birinin başlıkla yük paylaşımı.
- Kullanılan promptları istenirse ya da ortam kalıcı değilse kod bloğu olarak ekle; kullanıcı aynı kapağı başka yerde tekrar üretebilsin.
