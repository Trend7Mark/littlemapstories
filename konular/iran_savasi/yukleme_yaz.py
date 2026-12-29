"""Writes YUKLEME.txt of the film and of the summary (run in konular/; change the date here on publishing day)"""
BAR="="*69
T=["0:00","0:22","0:45","1:11","1:49","2:07","2:46","3:19","3:57","4:38","5:08","5:24"]
D={
"ENGLISH":("How Did the 2026 Iran War Start? The Map Behind the War","""On February 28, 2026, the United States and Israel attacked Iran. Within days, missiles were falling across the Middle East, and a strip of water about 34 kilometers wide was shaking prices around the world.

How did it start? Why did it spread so far? And why has it been so hard to stop? This short documentary follows the war on the map: the nuclear argument, the American bases around the Gulf, and the Strait of Hormuz.

Which part of the map surprised you? Tell us in the comments, and please keep it respectful.""",
["The last day of February","Before the war","June 2025: twelve days","28 February 2026","Minab","The war spreads","The Strait of Hormuz","The ceasefire","The June deal","The cost","Where it stands now","The question"],
"Information as of 28 December 2026. This story is still changing, and sources disagree on some numbers, so we name who counted them. The arrows, blasts and ships on the maps are illustrative and do not show exact routes or targets. Leaders are shown as drawings; this is not real footage.\nSources include Al Jazeera, NPR, TIME, ABC News, Just Security, UNHCR.\nMap data: Natural Earth, Mapzen/AWS Terrain Tiles."),
"ESPANOL":("¿Cómo empezó la guerra de Irán de 2026? El mapa detrás de la guerra","""El 28 de febrero de 2026, Estados Unidos e Israel atacaron Irán. En pocos días caían misiles por todo Oriente Medio, y una franja de agua de unos 34 kilómetros de ancho sacudía los precios en todo el mundo.

¿Cómo empezó? ¿Por qué se extendió tanto? ¿Y por qué es tan difícil pararla? Este breve documental sigue la guerra en el mapa: la disputa nuclear, las bases estadounidenses del Golfo y el estrecho de Ormuz.

¿Qué parte del mapa te sorprendió? Cuéntalo en los comentarios, con respeto.""",
["El último día de febrero","Antes de la guerra","Junio de 2025: doce días","28 de febrero de 2026","Minab","La guerra se extiende","El estrecho de Ormuz","El alto el fuego","El acuerdo de junio","El coste","La situación actual","La pregunta"],
"Información a 28 de diciembre de 2026. Esta historia sigue cambiando y las fuentes no coinciden en algunas cifras, por eso decimos quién las contó. Las flechas, explosiones y barcos de los mapas son ilustrativos y no muestran rutas ni objetivos exactos. Los líderes aparecen como dibujos; no son imágenes reales.\nFuentes: Al Jazeera, NPR, TIME, ABC News, Just Security, UNHCR.\nDatos del mapa: Natural Earth, Mapzen/AWS Terrain Tiles."),
"PORTUGUES (BRASIL)":("Como começou a guerra do Irã de 2026? O mapa por trás da guerra","""Em 28 de fevereiro de 2026, os Estados Unidos e Israel atacaram o Irã. Em poucos dias, mísseis caíam por todo o Oriente Médio, e uma faixa de água de cerca de 34 quilômetros de largura abalava os preços no mundo inteiro.

Como começou? Por que se espalhou tanto? E por que é tão difícil pará-la? Este curto documentário segue a guerra no mapa: a disputa nuclear, as bases americanas no Golfo e o Estreito de Ormuz.

Que parte do mapa surpreendeu você? Conte nos comentários, com respeito.""",
["O último dia de fevereiro","Antes da guerra","Junho de 2025: doze dias","28 de fevereiro de 2026","Minab","A guerra se espalha","O Estreito de Ormuz","O cessar-fogo","O acordo de junho","O custo","A situação agora","A pergunta"],
"Informações de 28 de dezembro de 2026. Esta história ainda está mudando e as fontes divergem em alguns números, por isso dizemos quem os contou. As setas, explosões e navios nos mapas são ilustrativos e não mostram rotas nem alvos exatos. Os líderes aparecem como desenhos; não são imagens reais.\nFontes: Al Jazeera, NPR, TIME, ABC News, Just Security, UNHCR.\nDados do mapa: Natural Earth, Mapzen/AWS Terrain Tiles."),
"FRANCAIS":("Comment la guerre d'Iran de 2026 a-t-elle commencé ? La carte derrière la guerre","""Le 28 février 2026, les États-Unis et Israël ont attaqué l'Iran. En quelques jours, des missiles tombaient dans tout le Moyen-Orient, et une bande d'eau large d'environ 34 kilomètres secouait les prix dans le monde entier.

Comment a-t-elle commencé ? Pourquoi s'est-elle tant étendue ? Et pourquoi est-elle si difficile à arrêter ? Ce court documentaire suit la guerre sur la carte : le différend nucléaire, les bases américaines du Golfe et le détroit d'Ormuz.

Quelle partie de la carte vous a surpris ? Dites-le en commentaire, avec respect.""",
["Le dernier jour de février","Avant la guerre","Juin 2025 : douze jours","28 février 2026","Minab","La guerre s'étend","Le détroit d'Ormuz","Le cessez-le-feu","L'accord de juin","Le coût","La situation actuelle","La question"],
"Informations au 28 décembre 2026. Cette histoire évolue encore et les sources divergent sur certains chiffres ; nous indiquons donc qui les a comptés. Les flèches, explosions et navires des cartes sont illustratifs et n'indiquent ni trajets ni cibles exacts. Les dirigeants sont représentés en dessin ; ce ne sont pas des images réelles.\nSources : Al Jazeera, NPR, TIME, ABC News, Just Security, UNHCR.\nDonnées cartographiques : Natural Earth, Mapzen/AWS Terrain Tiles."),
"DEUTSCH":("Wie begann der Iran-Krieg 2026? Die Karte hinter dem Krieg","""Am 28. Februar 2026 griffen die USA und Israel den Iran an. Binnen Tagen schlugen im ganzen Nahen Osten Raketen ein, und ein etwa 34 Kilometer breiter Streifen Wasser erschütterte weltweit die Preise.

Wie begann er? Warum breitete er sich so weit aus? Und warum ist er so schwer zu stoppen? Diese kurze Doku folgt dem Krieg auf der Karte: dem Atomstreit, den US-Stützpunkten am Golf und der Straße von Hormus.

Was hat Sie auf der Karte überrascht? Schreiben Sie es in die Kommentare, bitte respektvoll.""",
["Der letzte Februartag","Vor dem Krieg","Juni 2025: zwölf Tage","28. Februar 2026","Minab","Der Krieg breitet sich aus","Die Straße von Hormus","Die Waffenruhe","Das Juni-Abkommen","Der Preis","Der Stand heute","Die Frage"],
"Stand: 28. Dezember 2026. Diese Geschichte ändert sich noch, und bei manchen Zahlen widersprechen sich die Quellen; deshalb nennen wir, wer gezählt hat. Pfeile, Explosionen und Schiffe auf den Karten sind illustrativ und zeigen keine genauen Routen oder Ziele. Politiker sind gezeichnet; es sind keine echten Aufnahmen.\nQuellen: Al Jazeera, NPR, TIME, ABC News, Just Security, UNHCR.\nKartendaten: Natural Earth, Mapzen/AWS Terrain Tiles."),
"TURKCE":("2026 İran Savaşı Nasıl Başladı? Savaşın Ardındaki Harita","""28 Şubat 2026'da Amerika Birleşik Devletleri ve İsrail İran'a saldırdı. Birkaç gün içinde Orta Doğu'nun dört bir yanına füzeler düşüyor, yaklaşık 34 kilometre genişliğinde bir su şeridi bütün dünyada fiyatları sarsıyordu.

Nasıl başladı? Neden bu kadar yayıldı? Durdurmak neden bu kadar zor? Bu kısa belgesel savaşı haritada izliyor: nükleer anlaşmazlık, Körfez'deki Amerikan üsleri ve Hürmüz Boğazı.

Haritada sizi en çok ne şaşırttı? Yorumlara yazın, lütfen saygılı olalım.""",
["Şubatın son günü","Savaştan önce","Haziran 2025: on iki gün","28 Şubat 2026","Minab","Savaş yayılıyor","Hürmüz Boğazı","Ateşkes","Haziran anlaşması","Bedel","Bugünkü durum","Soru"],
"Bilgiler 28 Aralık 2026 tarihlidir. Bu hikâye hâlâ değişiyor ve kaynaklar bazı sayılarda anlaşamıyor; bu yüzden sayıyı kimin verdiğini söylüyoruz. Haritalardaki oklar, patlamalar ve gemiler temsilîdir; kesin güzergâh ya da hedef göstermez. Liderler çizimdir; gerçek görüntü değildir.\nKaynaklar: Al Jazeera, NPR, TIME, ABC News, Just Security, UNHCR.\nHarita verisi: Natural Earth, Mapzen/AWS Terrain Tiles.")}
o=f"""IRAN SAVASI BELGESELI (yatay, 5:53) - YUKLEME METINLERI (EN + 5 dil: ES, PT-BR, FR, DE, TR)
{BAR}
YAYIN: 31 Aralik 2026 Persembe 19:00 (YouTube). Ozet Short ayni gun 21:00 (sen); Reels 29 Aralik yayinlandi.
DIKKAT: Videodaki ve asagidaki bilgi tarihi yayin gunu guncellenir.

Dosyalar
- Video: iran_belgesel.mp4 (1920x1080; kapanis ekrani icinde)
- Kapak: kapak.jpg (WHY WON'T IT STOP?) + kapak_es, _pt-BR, _fr, _de, _tr
- Altyazilar: iran_savasi_en.srt, _es, _pt-BR, _fr, _de, _tr

YUKLEME SIRASI (YouTube Studio)
1. Olustur > Video yukle > iran_belgesel.mp4.
2. ENGLISH baslik ve aciklama; ETIKETLER bolumu; kucuk resim kapak.jpg.
3. Video ogeleri > Bitis ekrani: baslangic 5:42, bitis 5:52. Sol cerceveye video, sagdaki daireye Abone ol.
4. Kitle: cocuklar icin degil. Kategori: Egitim. Video dili: Ingilizce.
5. "Altered or synthetic content": Hayir (acikca cizim; gercekci goruntu yok).
6. Para kazanma aciksa: savas konusu reklami sinirlayabilir; "silahli catisma" sorusuna Evet de.
7. Diller: Altyazilar > videoyu sec > dil ekle > .srt yukle + o dilin baslik/aciklamasi. Kapaklar: Diller > Kucuk resim > Ekle.
8. Zamanla: 31 Aralik 19:00. SABIT YORUM'u yayindan sonra yaz ve sabitle.
Turkce ses: iran_turkce_ses.m4a, ayni videoya ikinci ses parcasi (Studio > Diller > video > Turkce > Dublaj > Ekle). Farsca surum yuklenmez.

"""
for k,(b,a,c,n) in D.items(): o+=f"\n{BAR}\n{k}\nBASLIK\n{b}\n\nACIKLAMA\n{a}\n\n"+"\n".join(f"{t} {x}" for t,x in zip(T,c))+f"\n\n{n}\n\n"
o+=f"""
{BAR}
ETIKETLER
Iran war 2026, how did the Iran war start, Iran, Israel, United States, Strait of Hormuz, Middle East map, Khamenei, Trump, Netanyahu, Pezeshkian, oil prices, blockade, ceasefire, Gulf, Lebanon, Hezbollah, war explained, map documentary, geography, Little Map Stories

SABIT YORUM
This story is still changing. The film shows what was known on 28 December 2026, and names who counted when sources disagree. If you found something newer, please share the source here.
"""
open("iran_savasi/YUKLEME.txt","w",encoding="utf-8").write(o)
S={"ENGLISH":("Why Won't the Iran War Stop? 🗺️ #shorts","Two locks on the same water. That is one reason the 2026 Iran war is so hard to stop.\n\nWatch the full documentary on the channel.\n\nInformation as of 28 December 2026."),
"ESPANOL":("¿Por qué no termina la guerra de Irán? 🗺️ #shorts","Dos candados sobre la misma agua. Es una de las razones por las que la guerra de Irán de 2026 es tan difícil de parar.\n\nEl documental completo está en el canal.\n\nInformación a 28 de diciembre de 2026."),
"PORTUGUES (BRASIL)":("Por que a guerra do Irã não acaba? 🗺️ #shorts","Dois cadeados na mesma água. É uma das razões pelas quais a guerra do Irã de 2026 é tão difícil de parar.\n\nO documentário completo está no canal.\n\nInformações de 28 de dezembro de 2026."),
"FRANCAIS":("Pourquoi la guerre d'Iran dure-t-elle ? 🗺️ #shorts","Deux verrous sur la même eau. C'est l'une des raisons pour lesquelles la guerre d'Iran de 2026 est si difficile à arrêter.\n\nLe documentaire complet est sur la chaîne.\n\nInformations au 28 décembre 2026."),
"DEUTSCH":("Warum endet der Iran-Krieg nicht? 🗺️ #shorts","Zwei Schlösser am selben Gewässer. Das ist ein Grund, warum der Iran-Krieg 2026 so schwer zu stoppen ist.\n\nDie ganze Doku gibt es auf dem Kanal.\n\nStand: 28. Dezember 2026."),
"TURKCE":("İran Savaşı Neden Bitmiyor? 🗺️ #shorts","Aynı suyun üzerinde iki kilit. 2026 İran savaşını durdurmanın bu kadar zor olmasının bir nedeni bu.\n\nBelgeselin tamamı kanalda.\n\nBilgiler 28 Aralık 2026 tarihlidir.")}
p=f"""IRAN SAVASI OZETI (dikey, 68 sn) - YUKLEME METINLERI (EN + 5 dil: ES, PT-BR, FR, DE, TR)
{BAR}
YAYIN: Reels 29 Aralik 2026 yayinlandi (instagram.com/reel/Dhh4nnWBPUc). YouTube Short: 31 Aralik Persembe 21:00, sen.
DIKKAT: Bilgi tarihi yayin gunu guncellenir.
Reels komutu: python3 araclar/instagram.py yukle konular/iran_ozet konular/iran_savasi/out/iran_ozet.mp4

Dosyalar
- Video: iran_ozet.mp4 (Shorts ve Reels; kapak ilk karede), kapak_ozet.jpg
- Altyazilar: iran_ozet_en.srt, _es, _pt-BR, _fr, _de, _tr

YUKLEME (YouTube Studio)
1. iran_ozet.mp4 yukle; ENGLISH baslik ve aciklama. "Ilgili video": Iran belgeseli (yayinda olmali).
2. Altyazilar ve diger diller belgeseldeki gibi. Cocuklar icin degil; Egitim; Altered content: Hayir.

"""
for k,(b,a) in S.items(): p+=f"\n{k}\nBASLIK\n{b}\n\nACIKLAMA\n{a}\n\n"
p+="""
INSTAGRAM REELS
Two locks on the same water. That is one reason this war is so hard to stop.

On February 28, 2026, the United States and Israel attacked Iran. Iran fired back across the region, then declared the Strait of Hormuz closed. In April, America blockaded Iran's ports.

Full documentary on YouTube on December 31: Little Map Stories.

Information as of 28 December 2026. This story is still changing. Drawings and maps, not real footage.

#iran #middleeast #straitofhormuz #geography #maps #worldnews #explained

SABIT YORUM
What do you want to see on the map next? Please keep it respectful.
"""
open("iran_ozet/YUKLEME.txt","w",encoding="utf-8").write(p)
for k,v in D.items(): assert len(v[0])<=100,(k,len(v[0]))
for k,v in S.items(): assert len(v[0])<=100,k
