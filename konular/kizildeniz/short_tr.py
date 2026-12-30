"""Private Turkish version of the summary (never published): same picture, Turkish captions, screen texts and cover.
PLAKA=<plates> python short_tr.py kare t ... | kapak | video out.mp4   (sound: ses.py ozet_tr.flac out/ses_tr.wav konu=<this folder>)"""
import os, sys, json
HR = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HR, HR + "/../iran_savasi", HR + "/../.."]
import lms.belgesel as B
B.FONTS.update(play="PlayfairDisplay-Bold-TR", osw="Oswald-Medium-TR", gar="EBGaramond-Italic-TR"); _text = B.text
CEV = {
    "The world": "Dünya Hürmüz'ü", "watches Hormuz": "izliyor", "A second strait,": "İkinci boğaz,", "a second war": "ikinci savaş", "Iran": "İran", "Hormuz": "Hürmüz", "Strait of Hormuz": "Hürmüz Boğazı", "Red Sea": "Kızıldeniz", "Djibouti": "Cibuti", "Saudi Arabia": "Suudi Arabistan",
    "Bab el-Mandeb": "Babülmendep", "SOUTHERN GATE OF THE RED SEA": "KIZILDENİZ'İN GÜNEY KAPISI", "About 18 miles": "Yaklaşık 29 km", "AT ITS NARROWEST (29 KM)": "EN DAR YERİNDE", "18 miles": "29 km",
    "Hormuz is choked": "Hürmüz tıkandı", "SAUDI ARABIA NEEDS ANOTHER WAY OUT": "SUUDİ ARABİSTAN BAŞKA ÇIKIŞ ARIYOR", "Across the desert": "Çölü aşarak", "OIL FLOWS TO THE RED SEA": "PETROL KIZILDENİZ'E AKIYOR", "Through this gate": "Bu kapıdan", "THE WAY TO ASIA": "ASYA'YA GİDEN YOL",
    "The Houthis": "Husiler", "AN ARMED GROUP BACKED BY IRAN": "İRAN'IN DESTEKLEDİĞİ SİLAHLI GRUP", "They hold Sanaa": "Sana ellerinde", "THE CAPITAL OF YEMEN": "YEMEN'İN BAŞKENTİ", "Sanaa": "Sana", "Abdul-Malik": "Abdülmelik", "al-Houthi": "el-Husi", "HOUTHI LEADER": "HUSİ LİDERİ",
    "July 2026": "Temmuz 2026", "SANAA AIRPORT IS BOMBED": "SANA HAVALİMANI BOMBALANIYOR", "The Houthis:": "Husiler:", "Saudi Arabia did it.": "Suudi Arabistan yaptı.", "Yemen's government:": "Yemen hükûmeti:", "we did it, to stop": "biz yaptık, bir İran", "an Iranian plane.": "uçağını durdurmak için.",
    "Mahdi al-Mashat": "Mehdi el-Meşat", "HOUTHI OFFICIAL": "HUSİ YETKİLİSİ", "Rashad al-Alimi": "Reşad el-Alimi", "YEMEN'S GOVERNMENT": "YEMEN HÜKÛMETİ", "A blockade": "Abluka", "ON SAUDI SHIPS, JULY 2026": "SUUDİ GEMİLERİNE, TEMMUZ 2026",
    "September": "Eylül", "THE HOUTHIS PUSH DOWN THE COAST": "HUSİLER KIYIDAN GÜNEYE İLERLİYOR", "Most of this shore": "Bu kıyının çoğu", "IS NOW IN HOUTHI HANDS": "ŞİMDİ HUSİLERİN ELİNDE", "Hodeidah": "Hudeyde", "Mokha": "Moha", "Other ships": "Diğer gemiler", "MAY PASS": "GEÇEBİLİR", "Saudi ships": "Suudi gemileri", "MAY NOT": "GEÇEMEZ",
    "Saudi jets": "Suudi jetleri", "STRIKE YEMEN": "YEMEN'İ VURUYOR", "Drones and missiles": "Dronlar ve füzeler", "STRIKE SAUDI ARABIA": "SUUDİ ARABİSTAN'I VURUYOR", "Riyadh": "Riyad", "Jeddah": "Cidde", "More than 1,000": "1.000'den fazla", "people killed": "insan öldürüldü", "Hundreds of thousands": "Yüz binlercesi", "have fled": "evinden oldu",
    "we offered a truce.": "ateşkes önerdik.", "Saudi-led coalition:": "Suudi koalisyonu:", "first join a UN-backed": "önce BM destekli barış", "peace plan.": "planına katılın.", "Abdul-Malik al-Houthi": "Abdülmelik el-Husi", "Mohammed bin Salman": "Muhammed bin Selman", "SAUDI CROWN PRINCE": "SUUDİ VELİAHT PRENSİ",
    "No deal": "Anlaşma yok", "AS OF 29 DECEMBER 2026": "29 ARALIK 2026 İTİBARIYLA", "Two straits,": "İki boğaz,", "both still at war": "ikisi de savaşta", "FOLLOW FOR MORE MAP STORIES": "DAHA FAZLA HARİTA HİKÂYESİ İÇİN TAKİP EDİN"}
SEEN = set()
def text(s, *a, **k):
    if s not in CEV and s not in ("Yemen", "Yanbu") and any(c.isalpha() for c in s): SEEN.add(s)
    return _text(CEV.get(s, s), *a, **k)
B.text = text
import short as Z, kapak as K
from short import W, H, OUT, TOTAL, cv2, subprocess
_words = K.words; K.words = lambda a, t, *r: _words(a, {"WHO CONTROLS": "KIZILDENİZ", "THE RED SEA?": "KİMİN ELİNDE?"}.get(t, t), *r)
TW = json.load(open(HR + "/ozet_tr.json")) if os.path.exists(HR + "/ozet_tr.json") else Z.WD; EN = Z.WD; Z.WD = TW; Z.PH = Z.phrases(); Z.WD = EN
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
