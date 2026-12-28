# Prompt Blokları

Her kapak için tek parça, İngilizce, kopyalanabilir bir prompt yaz. Blokları aşağıdaki sırayla birleştir; kişi moduna göre ilgili bloğu seç. Köşeli parantezleri somut, sahneye özel değerlerle doldur; parantez bırakma.

Eski teknik ekleri (`--ar`, `--v`, `--style raw`) asla yazma. Oranı doğal dille ve modelin ayarından ver (bkz. `model-dialects.md`).

---

## 0. Açılış

```
High-CTR cinematic YouTube thumbnail, 16:9 widescreen, photorealistic, one single finished image designed to read instantly at 168x94 px on a phone and stay crisp on a 4K TV.
```

## 1. Referans rolleri (yalnızca kullanıcının fotoğrafı varsa)

```
REFERENCE ROLES: Image 1 = primary and sole identity anchor for the real person. [Image 2 = 3/4 angle of the same person.] [Image 3 = pose reference.] [Image 4 = product/object reference.]
```

## 2. Kimlik bloğu (kişi moduna göre birini seç)

**2a. Kullanıcının kendi fotoğrafı:**
```
IDENTITY (most important): render the exact same real person shown in Image 1, regenerated faithfully, never pasted. Strictly preserve facial bone structure, eye shape and spacing, nose bridge, jawline, hairline, skin tone, natural pores, subtle age lines, facial hair and glasses (only if worn in Image 1). Do not beautify, airbrush, smooth into plastic, change age or ethnicity, or turn the face into a generic AI portrait.
```
Fiziksel özellikleri (saç rengi, göz rengi vb.) metne ekleme. Kıyafeti kullanıcı istemedikçe referanstaki gibi bırak ya da sade tek renk yaz.

**2b. Temsili kişi:**
```
PERSON: a believable, non-famous [age range] [woman/man] who fits the topic ([short role, e.g. a mobile app developer]), natural skin texture, real imperfections, [simple wardrobe]. Not resembling any celebrity or real public figure.
```

**2c. Kişi yok (yüzsüz):**
```
NO PEOPLE (or only hands / distant silhouettes if needed for scale).
```

## 3. İfade ve bakış (kişi varsa)

**İfade kilidi (kullanıcı "fotoğraftaki ifadem kalsın" dediyse):**
```
EXPRESSION LOCK: keep the exact original facial expression, mouth curvature, eye openness, eyebrow height, gaze direction and head angle from Image 1. Change only lighting, color temperature, wardrobe if specified, and the scene.
```

**Meraklı, bilmiş, ağız kapalı:**
```
EXPRESSION: calm knowing look, slight outer brow lift, faint analytical furrow between the inner brows, mouth closed, sharp focused eyes [toward the camera / toward the hero object / toward the headline].
```

**Kendinden emin, samimi:**
```
EXPRESSION: genuine eye smile with subtle lower-eyelid crinkle, restrained confident closed-mouth smile, relaxed jaw, direct eye contact with the lens.
```

**Gerçekçi şaşkınlık:**
```
EXPRESSION: naturally widened eyes with crisp iris detail, authentically raised eyebrows with natural forehead creases, slightly parted lips in genuine disbelief, never cartoonish or jaw-distorted.
```

**Ciddi, uyarıcı:**
```
EXPRESSION: inner eyebrows slightly lowered and drawn together, firm lips, steady intense gaze into the camera.
```

**Tepki dağıtımı (sahne daha fazla duygu istiyorsa ekle):**
```
Background characters carry the big reaction: [two or three strangers lean in over his/her shoulder with genuine surprise], while the main person stays calm and natural.
```

Eller kuralı: Poz özel bir el hareketi istemiyorsa `tight head-and-shoulders framing, hands out of frame`. İstiyorsa eli tek ve net tarif et (`one hand resting on the chin`).

## 4. Sahne ve kompozisyon

```
SCENE: [konunun kendi dünyasından mekan, zaman ve atmosfer]. [Kişinin konumu: e.g. left-center third, head-and-shoulders, about 40% of the frame]. [Kahraman obje / yan karakterler / arayüz öğesi ve konumu]. Maximum 2-3 focal elements, 25-35% calm negative space. Keep the face, hero object and all text inside the central 85% safe zone; keep the bottom-right corner (duration badge) and the bottom strip completely clean. Outer edges carry soft depth or glow, never flat pure black.
```

Cihaz varsa: `generic, unbranded minimalist dark-bezel smartphone/laptop with no logos`. Ekranda yalnızca tek, büyük, okunur arayüz öğesi olsun.

## 5. Tipografi ve harf koruması (yazı varsa)

```
TYPOGRAPHY: [trigger-directions.md içindeki T1-T8 tariflerinden biri, somut renk koduyla], exact text "[KAPAK YAZISI]". [Yerleşim: e.g. upper-middle, behind the heads, letters 25-30% of frame height]. Render every character with exact precision: [harf notu, e.g. dotted capital İ in "DİZİ", dotless capital I in "DEVAMI", cedilla on Ş]. This text appears exactly once.
```

Türkçe harf notu yazarken kelimeyi harf harf ver: `exact spelling D-E-V-A-M-I with a dotless capital I`. Genel kilit cümlesi:
```
Render every Turkish character and diacritic with 100% precision (dot on uppercase İ, dotless uppercase I, cedilla on Ş and Ç, breve on Ğ, umlaut on Ö and Ü, and ₺ if used).
```

Yazısız kapakta bu blok yerine: `NO TEXT anywhere in the image.`

## 6. Fiziksel ışık eşleştirme (kişi varsa zorunlu)

Kişinin yapıştırılmış gibi durmaması için dört katman, sahneye özel değerlerle:
```
LIGHT MATCHING: key light [e.g. soft 5200K directional softbox from camera-left] matching the scene's main light source; thin crisp rim light [renk/sıcaklık] tracing hair edges, temple and shoulder with natural light wrap, no artificial cutout halo; subtle ambient color spill from the environment onto the shadow side of the cheek, jaw, neck and clothing folds; scene-matching catchlights in the eyes.
```
Hazır reçeteler için `model-dialects.md` > Işık reçeteleri.

## 7. Kamera ve renk

```
CAMERA & GRADE: shot on [35/50/85]mm at f/[1.8-2.8], tack-sharp focus on the eyes [or the hero object], natural shallow depth of field, one unified cinematic color grade across subject and environment, subtle cohesive film grain. PALETTE: three colors max in a 60-30-10 balance: [zemin rengi], [özne/ten], [neon vurgu + hex]. High luminance separation between subject, text and background.
```

## 8. Metin çiti ve negatifler

```
TEXT FENCE: no other words, numbers, subtitles, watermarks, YouTube UI badges or gibberish lettering anywhere on clothing, screens, props or background.
NEGATIVE: no distorted or melted face, no exaggerated or cartoon expression on the main person, no extra or fused fingers, no real brand logos or app names, no misspelled text, no duplicate text, no watermark.
```

---

## Birleşik örnek (Merak tetikleyicisi, kullanıcının kendi fotoğrafı)

```
High-CTR cinematic YouTube thumbnail, 16:9 widescreen, photorealistic, one single finished image designed to read instantly at 168x94 px on a phone and stay crisp on a 4K TV.

REFERENCE ROLES: Image 1 = primary and sole identity anchor for the real person. Image 2 = 3/4 angle of the same person.

IDENTITY (most important): render the exact same real person shown in Image 1, regenerated faithfully, never pasted. Strictly preserve facial bone structure, eye shape and spacing, nose bridge, jawline, hairline, skin tone, natural pores, subtle age lines and facial hair. Do not beautify, airbrush, change age, or turn the face into a generic AI portrait. Plain black t-shirt.

EXPRESSION: calm knowing look, slight outer brow lift, mouth closed, eyes locked on the phone screen in his hands. Background characters carry the big reaction: two strangers lean in over his shoulder with genuine surprise, looking at the screen.

SCENE: a night metro carriage, cool fluorescent light, motion-blurred tunnel lights in the windows. He sits on the left-center third, head-and-shoulders, about 40% of the frame. Keep the face, phone and text inside the central 85% safe zone; bottom-right corner and bottom strip clean. Outer edges carry soft blue depth, never flat pure black.

TYPOGRAPHY: giant ultra-condensed heavy sans-serif capitals in neon yellow (#FFE600) spanning the upper background BEHIND the people; heads overlap only the lower 15% of the letters, faces fully unobstructed, exact text "DEVAMI?". Exact spelling D-E-V-A-M-I with a dotless capital I, followed by a question mark. This text appears exactly once.

LIGHT MATCHING: cool 5600K overhead fluorescent key from above-left matching the carriage lights; thin warm rim light from the phone screen tracing his jaw and fingers; subtle blue ambient spill on the shadow side of the face and collar; scene-matching catchlights.

CAMERA & GRADE: shot on 35mm at f/2, sharp focus on his eyes, shallow depth of field, unified cinematic grade, subtle film grain. PALETTE: deep blue-black, natural skin, neon yellow #FFE600.

TEXT FENCE: no other words, numbers, subtitles, watermarks or UI badges anywhere; the phone screen shows only a soft glow, no readable text.
NEGATIVE: no distorted face, no open-mouth shock on the main man, no extra fingers, no real logos, no misspelled or duplicate text, no watermark.
```
