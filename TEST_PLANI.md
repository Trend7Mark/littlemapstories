# Little Map Stories: 8 videoluk test (Aralık 2026 - Ocak 2027)

Amaç: daha çok video değil, karşılaştırılabilir sonuç. Ana kategori: **dil, göç, insan toplulukları, sınır değişiklikleri**
(Güney Afrika, Brezilya, Ekvator Ginesi en iyileri). Bu 8 video bitmeden başka seri üretilmez.

## Öncelik sırası (sahibinin kararı, 21.12)
1. **Daha güçlü konu seçimi** — konu puanlanmadan metin yazılmaz (aşağıdaki puan tablosu).
2. **İlk 3 saniye** — metinden önce ilk 3 sn'nin storyboard'u (ilk kare + ilk cümle) yazılır, onaylanır.
3. **Hikâye temposu** — her ~3 sn'de yeni bilgi veya görüntü; boş geçiş, uzun tanıtım yok.
4. **İzleyici tutma analizi** — her videoda 1/3/10 sn ve düşüş noktaları TEST_OLCUM.csv'ye; bir sonraki video buna göre.
5. **Kapak ve teknik ayrıntılar** — en son.

### Konu puanı (her ölçüt 0-2, en az 8/10 olan konu üretilir)
- **Kanıtlı talep:** nişte benzer video patlamış mı (Araştırma sekmesi çarpanı, rakip izlenmesi).
- **Çelişki gücü:** tek cümlede "bu olamaz" hissi veriyor mu ("Central America... English?").
- **Kitle:** ABD, Hindistan, Filipinler, Türkiye, UK izleyicisini ilgilendiriyor mu.
- **Haritada görünürlük:** çelişki ilk karede haritada gösterilebiliyor mu.
- **Kategori:** dil, göç, insan toplulukları veya sınır değişikliği mi.

## Sabit kurallar (8 videonun hepsinde aynı)
- **İlk 3 sn çelişki:** harita/ülke tanıtımı yok. İlk karede şaşırtıcı durum ekranda: "Central America... but they speak English?"
  Ülke ilk karede zaten renkli ve parlıyor; ses ilk kelimeden çelişkiyi söylüyor.
- Başlık kalıbı: "Why Does ___ Speak ___?" / "Why Are Some ___ ___?" / "Why Is ___ Split in Two?" (soru, 1-2 emoji).
- Kapak = videonun ilk hareketli karesi (ayrı kapak kartı 0,2 sn'de kaybolmasın; ilk kare zaten kapak).
- Ses ElevenLabs Alex Wright, aynı ton. Kapanış kartı ~2 sn (kanal adı + takip çağrısı).
- Altyazı EN + ES + PT-BR + FR + DE, çevrilmiş başlıklar. Sabitlenmiş yorum: tek soru + sonraki videonun adı.
- Yayın: TR 19:00, Pazartesi / Çarşamba / Cuma / Pazar. Instagram Reels aynı gün aynı dosya.
- Kitle: "Çocuklar için yapılmadı".

## Tek değişken: süre
- **K (kısa): 45-65 sn** — çelişki, tek sebep, sonuç.
- **U (uzun): 80-100 sn** — aynı yapı + bir ikinci sürpriz ve bir karakter sahnesi (Güney Afrika modeli, 93 sn).
[25 adayın puanları ve kaynakları](KONU_PUANLARI.md) üzerinden dört çift seçildi. A kıyı sınırları, B nüfus dağılımı, C Hint Okyanusu göçleri, D ABD güneyindeki diller. Çiftlerin başlangıç süresi K/U/K/U şeklinde değişir. Her grup iki kez ilk sırada yer alır. Sabit haftalık takvimde gün etkisi süreden ayrılamaz.

| Sıra | Çift | Grup | Konu | Çelişki (ilk 3 sn) |
|---|---|---|---|---|
| 1 | A | K | Why Is This Strip of Coast Part of Alaska? | Canada inland, America on the coast? |
| 2 | A | U | Why Are These Greek Islands So Close to Turkey? | Greek island, Turkish mainland? |
| 3 | B | U | Why Do Most Canadians Live Near the US Border? | Most Canadians live near one border? |
| 4 | B | K | Why Do Most Australians Live Near the Coast? | A continent with crowded edges? |
| 5 | C | K | Why Are So Many Durban Residents of Indian Descent? | An Indian neighborhood in South Africa? |
| 6 | C | U | Why Do India’s Siddis Have African Roots? | African roots on India’s west coast? |
| 7 | D | U | Why Do Some Texans Speak German? | German in the Texas Hill Country? |
| 8 | D | K | Why Do Some Louisianans Speak French? | French in the Deep South? |

Bilgiler metin yazılırken kaynaklardan doğrulanır; kaynaklar farklıysa kesin sayı verilmez.
Yunan adaları konusu tarafsız anlatılır (antlaşmalar ve tarihler, taraf tutmadan).

## Ölçüm
Her video için `TEST_OLCUM.csv` satırı, Studio'dan aynı anlarda:
- **48 saat** ve **7. gün**: görüntüleme, izlemeye devam %, ortalama izlenme süresi (sn), ortalama izlenen %, kazanılan abone, beğeni, paylaşım.
- İzleyici tutma: 1., 3., 10. saniye, orta ve son nokta (%).
- Hesaplanan: 1.000 izlenme başına abone; 7. gün - 48 saat (sonraki katkı).
Karar (8. videonun 7. günü dolunca): K ve U grubunun medyanları karşılaştırılır; ölçüt sırası 1) ortalama izlenen %,
2) 7. gün izlenme, 3) 1.000 izlenme başına abone. Çiftler birbiriyle çelişirse test 4 videoyla tekrarlanır.
