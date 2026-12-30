"""Private Turkish version of the summary (never published): same picture, Turkish captions, screen texts and cover.
PLAKA=<plates> python short_tr.py kare t ... | kapak | video out.mp4   (sound: ses.py ozet_tr.flac out/ses_tr.wav konu=<this folder>)"""
import os, sys, json
HR = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HR, HR + "/../iran_savasi", HR + "/../.."]
import lms.belgesel as B
B.FONTS.update(play="PlayfairDisplay-Bold-TR", osw="Oswald-Medium-TR", gar="EBGaramond-Italic-TR"); _text = B.text
CEV = {
    "Why won't this": "Bu savaş neden", "war end?": "bitmiyor?", "Look at": "Tek bir", "one region": "bölgeye bakın", "Ukraine": "Ukrayna", "Russia": "Rusya", "Kyiv": "Kiev", "Kharkiv": "Harkiv", "Druzhkivka": "Drujkivka",
    "The Donbas": "Donbas", "DONETSK AND LUHANSK REGIONS": "DONETSK VE LUHANSK BÖLGELERİ", "Coal and steel": "Kömür ve çelik", "THE INDUSTRIAL EAST OF UKRAINE": "UKRAYNA'NIN SANAYİ DOĞUSU", "FIGHTING BEGINS IN THE DONBAS": "DONBAS'TA ÇATIŞMALAR BAŞLIYOR", "RUSSIA'S FULL-SCALE INVASION": "RUSYA'NIN GENİŞ ÇAPLI İŞGALİ",
    "Almost all": "Luhansk", "OF LUHANSK IS HELD BY RUSSIA": "NEREDEYSE TAMAMI RUSYA'NIN ELİNDE", "About 80%": "Donetsk", "OF DONETSK IS HELD BY RUSSIA": "YAKLAŞIK %80'İ RUSYA'NIN ELİNDE", "Moscow claims": "Moskova'ya göre", "even more": "daha fazlası", "APPROXIMATE FRONT LINE": "YAKLAŞIK CEPHE HATTI",
    "What is left": "Geriye kalan", "looks small": "küçük görünüyor", "The fortress belt": "Kale kuşağı", "UKRAINE'S LAST STRONG LINE HERE": "UKRAYNA'NIN BURADAKİ SON GÜÇLÜ HATTI",
    "Russia:": "Rusya:", "no peace without all": "Donbas'ın tamamı", "of the Donbas.": "olmadan barış yok.", "Ukraine:": "Ukrayna:", "we refuse.": "reddediyoruz.", "PRESIDENT OF RUSSIA": "RUSYA DEVLET BAŞKANI", "Volodymyr Zelensky": "Volodimir Zelenski", "PRESIDENT OF UKRAINE": "UKRAYNA DEVLET BAŞKANI",
    "Ukraine's reason": "Ukrayna'nın gerekçesi", "THESE CITIES GUARD THE WAY WEST": "BU ŞEHİRLER BATI YOLUNU KORUYOR", "A middle way?": "Orta yol mu?", "US IDEA: A DEMILITARIZED ZONE": "ABD'NİN ÖNERİSİ: ASKERSİZ BÖLGE", "US ENVOYS": "ABD TEMSİLCİLERİ", "Ukraine fears": "Ukrayna'nın korkusu", "a forced exit": "zorla çekilmek",
    "More than 18,000": "18.000'den fazla", "civilians killed": "sivil öldürüldü", "CONFIRMED BY THE UN": "BM DOĞRULADI", "Sloviansk + Kramatorsk": "Sloviansk + Kramatorsk", "320,000": "320.000", "37,000": "37.000", "PEOPLE LEFT, NOVEMBER 2026": "KİŞİ KALDI, KASIM 2026",
    "A holiday pause": "Bayram arası", "BOTH SIDES AGREED": "İKİ TARAF DA KABUL ETTİ", "Then the attacks": "Sonra saldırılar", "began again": "yeniden başladı", "No peace deal": "Barış anlaşması yok", "AS 2026 ENDS": "2026 BİTERKEN", "The front": "Cephe", "BARELY MOVED ALL YEAR": "YIL BOYU NEREDEYSE KIPIRDAMADI", "One corner": "Tek bölgenin", "of one region": "bir köşesi", "FOLLOW FOR MORE MAP STORIES": "DAHA FAZLA HARİTA HİKÂYESİ İÇİN TAKİP EDİN"}
SEEN = set()
def text(s, *a, **k):
    if s not in CEV and s not in ("Donbas", "Donetsk", "Luhansk", "Sloviansk", "Kramatorsk", "Dnipro", "Vladimir Putin", "Steve Witkoff,", "Jared Kushner") and any(c.isalpha() for c in s): SEEN.add(s)
    s = CEV.get(s, s); r = _text(s, *a, **k)
    return r if r[1] <= 980 or not a else _text(s, int(a[0] * 980 / r[1]), *a[1:], **k)      # long Turkish titles shrink to the screen
B.text = text
import short as Z, kapak as K
_words = K.words; K.words = lambda a, t, *r: _words(a, {"WHY WON'T THE": "UKRAYNA SAVAŞI", "UKRAINE WAR END?": "NEDEN BİTMİYOR?"}.get(t, t), *r)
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
    if m == "kapak": cv2.imwrite(OUT + "/kapak_tr.jpg", Z.cover()[..., ::-1], [1, 94])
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
