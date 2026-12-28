# Soru Bankası ve Akış

Amaç: herkesin bir dakikada cevaplayabileceği, az ama karar değiştiren sorular. Her soru bir şeyi gerçekten değiştirmiyorsa sorma.

## Genel kurallar

- **Tıklanabilir soru aracı varsa** (`AskUserQuestion` vb.): bir çağrıda en fazla 4 soru, her soruda 2-4 seçenek. Başlık etiketi 12 karakteri geçmesin. Önerilen seçenek ilk sırada ve sonunda "(Önerilen)". Kullanıcı her zaman "Diğer" ile kendi cevabını yazabilir; bunu seçenek olarak ekleme.
- **Araç yoksa:** soruları numaralı ver ve tek satırda cevap verilebileceğini söyle:
  > Cevapları tek satırda yazabilirsin, örnek: `1-1, 2-1, 3-2, 4-2`. Önerilenlerle gitmek için **hızlı** yaz.
- **Akıllı atlama:** İlk mesajda cevabı olan soruyu sorma. Örn. kullanıcı "kendi fotoğrafımla, 3 kapak" dediyse Kişi ve Adet sorulmaz.
- **Hızlı mod:** Kullanıcı "hızlı", "sen seç", "fark etmez" derse önerilen seçeneklerle ilerle ve seçimleri tek satırda yaz: "Seçtiklerim: 3 başlık önerisi, yazıyı ben öneriyorum, temsili kişi, 3 kapak, Nano Banana promptu."
- Konuşma dili kullanıcının dilidir. Aşağıdaki metinler Türkçe kullanıcı içindir; başka dilde aynı anlamla çevir.

---

## Tur 1 (her zaman, tek çağrıda)

### S1. Başlık (etiket: "Başlık")
Soru: "Videonun başlığı hazır mı?"
- **Bana 3 başlık öner (Önerilen)** : Konuya göre merak açan, kapak yazısını tekrar etmeyen 3 başlık önereyim.
- **Başlığım hazır** : Başlığını "Diğer"e ya da sonraki mesaja yaz.

### S2. Kapak yazısı (etiket: "Kapak yazısı")
Soru: "Kapakta yazı olsun mu?"
- **Sen öner (Önerilen)** : Her kapak için başlığı tekrar etmeyen 1-3 kelimelik kanca önereyim.
- **Kendi yazımı vereceğim** : Kapakta görünecek tam metni yaz.
- **Yazısız olsun** : Etki tamamen görselden gelsin. (Eğitim ve rehber videolarında kısa yazı genelde daha iyi çalışır; yine de denenebilir.)

### S3. Kişi (etiket: "Kişi")
Soru: "Kapakta kim olsun?"
- **Kendi fotoğrafımı kullanacağım** : Yüzün fotoğraftan birebir korunarak yeni sahneye yerleşir.
- **Temsili bir kişi** : Fotoğraf yok; konuya uygun, gerçek olmayan bir kişi kurgulanır.
- **Kişi olmasın** : Kahraman obje, önce/sonra ya da sinematik sahne.
- **Karışık (test için)** : Biri yüzlü, biri yüzsüz; hangisinin kanalında daha iyi çalıştığını Test & Compare ile ölç.

Önerilen işareti: kanalın yüzü olan bir anlatıcı varsa (kişisel kanal, eğitim, inceleme) "Kendi fotoğrafımı", araç/sonuç odaklı konularda "Karışık".

### S4. Adet (etiket: "Adet")
Soru: "Kaç kapak hazırlayayım?"
- **3 kapak, Test & Compare (Önerilen)** : YouTube'un A/B/C testi için üç farklı tetikleyici.
- **1 ana kapak** : En güçlü tek fikir.
- **5 kapak, tam set** : Beş tetikleyicinin hepsi; en çok seçenek.

---

## Tur 2 (koşullu, tek çağrıda)

### S5. İfade (etiket: "İfade") : yalnızca S3 = kendi fotoğrafı, temsili kişi ya da karışık ise
Soru: "Kapaktaki kişinin yüz ifadesi nasıl olsun?"
- **Meraklı, bilmiş, ağız kapalı (Önerilen)** : Hafif kalkık kaş, odaklı bakış. Teknoloji, inceleme, finans, eğitim için en güvenli.
- **Fotoğraftaki ifadem aynen kalsın** : Bakış, ağız, kaş ve baş açısına dokunulmaz; sadece ışık ve sahne değişir. (Yalnızca kendi fotoğrafı seçildiyse göster.)
- **Gerçekçi şaşkınlık** : Doğal açılmış gözler, hafif aralık ağız; karikatür yok. Büyük keşif, deney, kıyaslama.
- **Ciddi, uyarıcı** : Hafif çatık kaş, gergin dudak. Hata uyarısı, kriz, gizem, belgesel.

Numaralı (araçsız) sürümde ek seçenekler de verilebilir: **Kendinden emin, samimi gülümseme** ve **Kendim tarif edeceğim**.

Not: Hangi ifade seçilirse seçilsin, sahne daha güçlü bir tepki istiyorsa o tepkiyi ana kişiye değil arka plandaki karakterlere ver ve bunu yön planında belirt.

### S6. Temsili kişi (etiket: "Temsili kişi") : yalnızca S3 = temsili kişi ise
Soru: "Temsili kişi nasıl biri olsun?"
- **Konuya göre sen seç (Önerilen)**
- **Kadın**
- **Erkek**
- **Yüz görünmesin** : Eller, sırttan çekim ya da silüet.

Yaş, tarz veya görünüş için kullanıcı "Diğer"e yazabilir. Gerçek bir ünlüye benzetme isteğini kabul etme.

### S7. Çıktı (etiket: "Çıktı") : her zaman
Seçenekler araç envanterine göre değişir.

**Bağlı ya da yerleşik görsel üretim aracı VARSA:**
Soru: "Kapakları burada mı üreteyim, yoksa prompt mu vereyim?"
- **Burada üret: [araç/model adı] (Önerilen)** : Üretip kontrol ederim, kusurluysa düzeltirim.
- **Nano Banana (Gemini) için prompt**
- **GPT Image (ChatGPT) için prompt**
- **Başka model / evrensel prompt** : FLUX, Midjourney, Ideogram, Seedream ya da kullandığın başka bir model ("Diğer"e adını yazabilirsin).

**Görsel üretim aracı YOKSA:**
Soru: "Kapakları hangi modelde üreteceksin?"
- **Nano Banana (Gemini) (Önerilen)** : Yüz kimliği ve Türkçe yazıda güçlü, çoklu referans.
- **GPT Image (ChatGPT)** : Yazı doğruluğu ve stüdyo gerçekçiliğinde güçlü.
- **FLUX / Midjourney / diğer** : Yazı riskine karşı yazısız B planı da eklenir.
- **Bilmiyorum, her modelde çalışsın** : Evrensel prompt.

### S8. Format (etiket: "Format") : yalnızca kullanıcı Shorts, dikey ya da Reels kelimesi geçirdiyse
- **16:9 uzun video kapağı (Önerilen)**
- **9:16 Shorts kapağı**

Varsayılan her zaman 16:9; sormadan geç.

---

## Fotoğraf isteme (S3 = kendi fotoğrafı ya da karışık)

Tur 2 ile aynı mesajda:

> Fotoğraflarını ekle: en iyi sonuç için 3-5 fotoğraf (biri tam önden, biri 3/4 açıdan, eşit ışıkta, yüz net, güneş gözlüğü yok). Tek fotoğrafın varsa gölgesiz, yüksek çözünürlüklü bir portre seç.

- **Üretim modunda** fotoğraflar zorunludur; gelmeden üretime başlama.
- **Prompt modunda** fotoğrafları kullanıcı görsel modeline kendisi yükleyecek; yine de görmek pozu ve ifade kilidini doğru kurmaya yardım eder. Fotoğraf gelmezse prompt "Image 1" rolüyle yazılır ve kullanıcıya hangi sırayla yükleyeceği söylenir.
- Fotoğrafa bakınca kişinin fiziksel özelliklerini prompta yazma (kimlik kilidi kuralı). Yalnızca gözlük, şapka gibi korunacak aksesuarları not et.

---

## Öneri turu (S1 veya S2'de "sen öner" seçildiyse)

Araştırma ve yön kurulumundan sonra tek mesajda planı göster, sonra tek soruyla onay al.

**Plan tablosu (adet kadar satır):**

| # | Tetikleyici | Kapak yazısı | Sahne (tek cümle) |
|---|---|---|---|
| A | Merak | DEVAMI? | ... |
| B | Kaynaklı rakam | 11 MİLYAR $ | ... |
| C | Mekanizma | BÖLÜM BAŞI PARA | ... |

**Başlık önerileri (S1 = öner ise, 3 adet):** Her biri farklı açı: merak boşluğu, sonuç/rakam, kişisel deneyim. Kapak yazısındaki kelimeleri tekrar etmesin; 60 karakter civarında kalsın; anahtar kelime başa yakın olsun.

**Onay sorusu (tek çağrıda en fazla 2 soru):**
- "Başlık" : üç başlık önerisi seçenek olarak (ilki Önerilen); kullanıcı "Diğer" ile kendininkini yazabilir.
- "Plan" : **Bu planla devam (Önerilen)** / **Kapak yazılarını değiştir** / **Sahneleri değiştir**.

Tek kapak seçildiyse tablo yerine 3 kapak yazısı önerisi sun ve birini seçtir.

Kullanıcı planı onaylayınca bir daha soru sorma; prompt ya da üretim adımına geç.
