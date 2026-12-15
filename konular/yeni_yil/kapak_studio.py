"""Ç8 covers (kids' style): the video's own frames (no captions) with one short text each; the text does not repeat
the title ("Who Says Happy New Year First?").
  A curiosity  "FIRST ONE!"        Kiritimati: the girl on her island under the first fireworks
  B twist      "1 DAY APART!"      Samoa (JAN 1) next to American Samoa across the zigzag date line
  C question   "LAST ONE?"         Baker and Howland with only seabirds cheering
  D big fact   "MORE THAN A DAY!"  the whole world map, the bear pointing, balloons and confetti
  E no text                        the whole world map with the bear
python kapak_studio.py  -> out/kapak_studio/<X>_*_1080x1920.png + _grid_3x4.png, kapak_secenekleri.jpg, teslim/"""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
_argv = sys.argv; sys.argv = sys.argv[:1]; sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import story as ST
sys.argv = _argv
import lms.core as C, lms.kapak as KP, lms.cocuk as KID
W = C.W / 2; YEL = KID.CANDY["yellow"]
OUT = os.path.join(HERE, "out", "kapak_studio"); os.makedirs(OUT, exist_ok=True)
made = []
def bg(t):
    fr = ST.scene(t); ST.characters(fr, t); ST.labels(fr, t); return fr
def out(fr, name): made.append(KP.save(C.atmos(fr, 0.0), os.path.join(OUT, name)))

fr = bg(ST.WT("Kiritimati,") + 1.6)
KP.big(fr, "FIRST", W, 1260, 200, col=YEL); KP.big(fr, "ONE!", W, 1470, 200)
out(fr, "A_first_one")

fr = bg(ST.WT("American", 2) + 1.0)
KP.big(fr, "1 DAY", W, 1430, 180, col=YEL); KP.big(fr, "APART!", W, 1600, 170)
out(fr, "B_one_day_apart")

fr = bg(ST.WT("seabirds") + 0.8)
KP.big(fr, "LAST", W, 1420, 200, col=YEL); KP.big(fr, "ONE?", W, 1600, 200)
out(fr, "C_last_one")

fr = bg(ST.TOTAL - 0.5)
KP.big(fr, "MORE THAN", W, 330, 150, col=YEL); KP.big(fr, "A DAY!", W, 500, 170)
out(fr, "D_more_than_a_day")

out(bg(ST.TOTAL - 0.5), "E_no_text")

labels = ["A Ilk", "B 1 gun fark", "C Son", "D Bir gunden fazla", "E Yazisiz"]
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg"), w=300))
subprocess.run([sys.executable, os.path.join(ROOT, "araclar", "thumbnail_sheet.py"), *made, "--labels", *labels,
                "--shorts", "--safe", "--out", os.path.join(OUT, "teslim")], check=True)

if sys.argv[1:2] == ["ilk-kare"]:                   # python kapak_studio.py ilk-kare B -> out/yeni_yil_kapakli.mp4
    pick = next(p for p in made if os.path.basename(p).startswith(sys.argv[2]))
    print(C.cover_first_frame(os.path.join(HERE, "out", "yeni_yil.mp4"), pick, os.path.join(HERE, "out", "yeni_yil_kapakli.mp4")))
