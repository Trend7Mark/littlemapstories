"""Private Turkish version of the summary (never published): same picture, Turkish captions, screen texts and cover.
PLAKA=<plates> python short_tr.py kare t ... | kapak | video out.mp4   (sound: ses.py ozet_tr.flac out/ses_tr.wav konu=<this folder>)"""
import os, sys, json
HR = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HR, HR + "/../iran_savasi", HR + "/../.."]
import lms.belgesel as B
B.FONTS.update(play="PlayfairDisplay-Bold-TR", osw="Oswald-Medium-TR", gar="EBGaramond-Italic-TR"); _text = B.text
CEV = {
    "American jets": "Amerikan jetleri", "bomb Havana": "Havana'yı vurdu", "bombed Havana": "Havana'yı vurdu", "Cuba": "Küba", "Mexico": "Meksika", "United States": "ABD", "The target": "Hedef", "A NAVAL SHIPYARD IN HAVANA HARBOR": "HAVANA LİMANINDA ASKERÎ TERSANE",
    "About 90 miles": "Yaklaşık 145 km", "FROM FLORIDA TO CUBA (145 KM)": "FLORİDA'DAN KÜBA'YA", "90 miles": "145 km", "Trump:": "Trump:", "Cuba built drones and missiles.": "Küba dron ve füze üretti.", "Reporters:": "Gazeteciler:", "could not verify his images.": "Görüntüleri doğrulayamadık.", "Cuba:": "Küba:", "no weapons to attack America.": "Amerika'ya saldıracak silah yok.",
    "How did it": "Buraya", "come to this?": "nasıl gelindi?", "January 2026": "Ocak 2026", "US FORCES CAPTURE VENEZUELA'S PRESIDENT": "ABD GÜÇLERİ VENEZUELA LİDERİNİ YAKALADI", "Cuba's oil": "Küba'nın petrolü", "VENEZUELA WAS A MAIN SOURCE": "VENEZUELA ANA KAYNAKLARDANDI",
    "A tariff threat": "Vergi tehdidi", "FOR ANY COUNTRY SENDING OIL": "PETROL GÖNDEREN HER ÜLKEYE", "Almost no oil": "Petrol kesildi", "TANKERS STOP COMING": "TANKERLER GELMEZ OLDU", "May: no fuel": "Mayıs: yakıt bitti", "CUBA RUNS OUT OF DIESEL AND FUEL OIL": "KÜBA'DA MAZOT VE AKARYAKIT KALMADI",
    "Talks": "Görüşmeler", "BUT NO DEAL": "AMA ANLAŞMA YOK", "The strike": "Saldırı", "28 DECEMBER 2026, BEFORE DAWN": "28 ARALIK 2026, ŞAFAKTAN ÖNCE", "One person injured": "Bir kişi yaralandı", "SAYS CUBA'S PRESIDENT": "KÜBA DEVLET BAŞKANINA GÖRE", "Ties cut": "İlişkiler kesildi", "CUBA ENDS DIPLOMATIC RELATIONS WITH THE US": "KÜBA, ABD İLE DİPLOMATİK İLİŞKİSİNİ BİTİRDİ", "CUBA'S FOREIGN MINISTER": "KÜBA DIŞİŞLERİ BAKANI",
    "“We're not finished.”": "“İşimiz bitmedi.”", "we will defend ourselves.": "Kendimizi savunacağız.", "What we know": "Bildiklerimiz", "AS OF 28 DECEMBER 2026": "28 ARALIK 2026 İTİBARIYLA", "Still changing": "Gelişmeler sürüyor", "FOLLOW FOR MORE MAP STORIES": "DAHA FAZLA HARİTA HİKÂYESİ İÇİN TAKİP EDİN", "Why Did America": "ABD Küba'ya", "Attack Cuba?": "neden saldırdı?"}
SEEN = set()
def text(s, *a, **k):
    if s not in CEV and s not in ("Florida", "Havana", "Venezuela", "Donald Trump", "Miguel Díaz-Canel", "Nicolás Maduro", "Nicolás", "Maduro", "Bruno Rodríguez") and any(c.isalpha() for c in s): SEEN.add(s)
    return _text(CEV.get(s, s), *a, **k)
B.text = text
import short as Z
from short import W, H, OUT, TOTAL, cv2, subprocess
TW = json.load(open(HR + "/ozet_tr.json")) if os.path.exists(HR + "/ozet_tr.json") else Z.WD; EN = Z.WD; Z.WD = TW
def split(p):                       # long Turkish words: never wider than the screen
    n = lambda q: sum(len(w[2]) + 1 for w in q)
    if n(p) <= 27 or len(p) < 2: return [p]
    k = min(range(1, len(p)), key=lambda i: max(n(p[:i]), n(p[i:]))); return split(p[:k]) + split(p[k:])
Z.PH = [q for p in Z.phrases() for q in split(p)]; Z.WD = EN
if __name__ == "__main__":
    m = sys.argv[1]
    if m != "video": Z.load()
    if m == "kare":
        for s in sys.argv[2:]: cv2.imwrite(f"{OUT}/tr_{float(s):05.2f}.jpg", Z.frame(float(s))[..., ::-1])
        print("cevrilmeyen:", sorted(SEEN))
    if m == "parca":
        a, b, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x1920", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M", "-threads", "1", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(Z.frame(i / 30).tobytes())
        p.stdin.close(); sys.exit(p.wait())
    if m == "video":
        from concurrent.futures import ThreadPoolExecutor
        o = sys.argv[2]; d = o + "_p"; os.makedirs(d, exist_ok=True); n = round(TOTAL * 30); e = [n * i // 8 for i in range(9)]
        with ThreadPoolExecutor(4) as ex: list(ex.map(lambda i: subprocess.run([sys.executable, os.path.abspath(__file__), "parca", str(e[i]), str(e[i + 1]), f"{d}/{i}.mp4"], check=True), range(8)))
        open(d + "/l.txt", "w").write("".join(f"file '{os.path.abspath(d)}/{i}.mp4'\n" for i in range(8)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", d + "/l.txt", "-i", OUT + "/ses_tr.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", o], check=True)
