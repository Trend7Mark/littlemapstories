# Model Lehçeleri, Işık Reçeteleri ve Düzeltme Şablonları

Model adları ve sürümleri hızla değişir. Kullanıcının kullandığı modelin güncel sürümünü esas al; aşağıdaki kurallar model aileleri için geçerlidir (2026 sonu).

## 1. Model aileleri

### Nano Banana (Gemini görsel modelleri: 2.x, Pro)
- **Güçlü:** Çoklu referans (kimlik tutarlılığı için 3-6 açı ideal), yüksek çözünürlük, Türkçe yazıda iyi doğruluk, katmanlı sahne.
- **Lehçe:** Referans rollerini promptun en başında adlandır (`Image 1 = ...`). Oranı doğal dille yaz (`16:9 widescreen`). Gemini uygulamasında fotoğrafları mesaja ekle, promptu aynı mesaja yapıştır.
- **Seçim:** Karmaşık çok nesneli sahnede Pro, hızlı ve çoklu test setinde standart sürüm.

### GPT Image (ChatGPT ve API, 2.x)
- **Güçlü:** Yazı doğruluğu (Türkçe dahil), stüdyo gerçekçiliği, tek öğeli hassas düzenleme.
- **Uyarı:** Prompta "16:9" yazmak tek başına yatay tuval vermeyebilir. Kullanıcıya yatay boyutu (örn. `1536x1024` ya da 16:9 landscape) platformun boyut/oran ayarından seçmesini mutlaka hatırlat; API'de `size` parametresi.
- **Lehçe:** Görünür metni doğrudan baskı komutuyla ver: `Render the exact text "..."`.

### FLUX (FLUX 2/3, Kontext)
- **Güçlü:** Fotogerçekçi cilt ve optik, referans desteği; Kontext'te "Keep X unchanged, replace Y" mantığı.
- **B planı zorunlu:** Özel harflerde sapma riskine karşı promptun yanına **yazısız temiz görsel + geniş boş yazı alanı** sürümünü ekle (yazı sonradan tasarım aracında eklenir). Kullanıcıya bunun tek seferlik üretim ilkesinin bilinçli istisnası olduğunu söyle.

### Midjourney
- Gerçek yüz tutarlılığı ve Türkçe noktalı harflerde hata oranı yüksek olabilir. Yüzlü ve Türkçe yazılı kapakta birincil hat olarak önerme; yazısız sinematik varyant için uygun.
- Kullanıcı yine de Midjourney isterse: yazısız sürüm + boş yazı alanı ver; parametreleri yalnızca kullanıcının sürümünün desteklediği biçimde ve ayrı satırda öner.

### Ideogram
- Yazı ve tipografide güçlü. Yazılı yüzsüz kapaklar ve grafik ağırlıklı yönler için iyi bir seçenek; yüz kimliği için referans desteğini kontrol et.

### Seedream ve diğerleri
- Referans görsel desteği varsa kimlik bloğunu kullan; yoksa kullanıcıya yüzün korunamayacağını söyle ve temsili kişi ya da yüzsüz yönü öner.

### Evrensel prompt
- Model belirtilmemişse: blokları eksiksiz yaz, model-özel söz dizimi kullanma, sonunda iki satırlık not ver: "Oranı modelin ayarından 16:9 seç. Fotoğraflarını Image 1, Image 2 sırasıyla yükle."

## 2. Işık reçeteleri

1. **Teknoloji / AI stüdyo (soğuk petrol + sıcak kehribar):**
   - Key: `soft 5200K directional softbox key light from camera-left`
   - Rim: `thin crisp warm amber-gold (3200K) rim light tracing hair edges, temple and shoulder with subtle light wrap`
   - Spill: `deep cobalt-teal ambient bounce on the shadow side of the jaw, neck and dark clothing folds`
2. **Belgesel / gizem / finans (dramatik Rembrandt):**
   - Key: `controlled 4000K warm Rembrandt key from 45 degrees above camera-left, light triangle on the far cheek`
   - Rim: `subtle cool slate-blue (6000K) edge light separating hair and shoulder from the dark background`
   - Spill: `muted warm-charcoal fill in the deep shadows without crushing skin texture`
3. **Vlog / dış mekan / yaşam (altın saat):**
   - Key: `warm 3500K golden-hour sunlight grazing from camera-right, organic highlights and natural catchlights`
   - Rim: `delicate backlit golden sun-wrap along hair strands and shoulders, never an artificial glow`
   - Spill: `soft sky-blue open-shade bounce on the shadow side of the face`
4. **Oyun / kıyaslama (ikili renk bloğu):**
   - Key: `neutral 5400K front key keeping true skin tone so the face never turns muddy`
   - Rim: `dual rims matching each background half, cool cyan on camera-left, warm amber on camera-right, crisp light wrap`
5. **Gece şehir / neon:**
   - Key: `practical light from a phone or shop sign, soft and close, 4500K`
   - Rim: `saturated neon rim (magenta or cyan) from signage behind, thin and clean`
   - Spill: `wet-street reflections and colored bounce on cheek and collar`

## 3. Düzeltme şablonları

**Yüz kaydıysa (anti-drift):** Bozuk çıktıyı yeni referans yapıp üst üste düzenleme isteme; sapma katlanır. Temiz orijinal fotoğraflara dönüp tek değişkenli yeni üretim yap.

**Yalnızca yazıda tek harf bozuksa (hedefli düzeltme):**
```
Keep the entire image, the person's face, expression, lighting, colors, composition and background 100% identical and untouched. Fix ONLY the headline text so it reads exactly "[DOĞRU METİN]" with accurate diacritics ([hangi harf: e.g. dotted capital İ in the second word]). Do not alter any other pixel.
```

**Küçük sahne kusuru (fazla parmak, logo, sağ alt köşede öğe):** Tek değişiklikli düzenleme isteği yaz; aynı kapakta en fazla bir kez. Düzelmezse teslimde söyle.
