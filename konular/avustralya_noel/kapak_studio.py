"""Ç3 covers (kids' style): the video's own frames (no captions) with one short text each; the text does not repeat
the title ("Why Is It Summer in Australia at Christmas?").
  A twist      "SUMMER CHRISTMAS?!"  Santa in shorts with his surfboard on a hot Australia
  B contrast   "SNOWY OR SUNNY?"     the ending: winter Santa and snowman vs summer Santa and sandcastle
  C answer     "IT'S THE TILT!"      the leaning toy Earth in space
  D funny      "HOT SANTA!"          Santa sweating in his red coat, the bear hot
  E no text                          the ending
python kapak_studio.py  -> out/kapak_studio/<X>_*_1080x1920.png + _grid_3x4.png, kapak_secenekleri.jpg, teslim/
python kapak_studio.py ilk-kare A -> out/avustralya_noel_kapakli.mp4"""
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

fr = bg(ST.WT("shorts") + 0.8)
KP.big(fr, "SUMMER", W, 1430, 190, col=YEL); KP.big(fr, "CHRISTMAS?!", W, 1610, 150)
out(fr, "A_summer_christmas")

fr = bg(ST.TOTAL - 0.5)
KP.big(fr, "SNOWY", W, 270, 170, col=KID.CANDY["sky"]); KP.big(fr, "OR SUNNY?", W, 430, 150, col=YEL)
out(fr, "B_snowy_or_sunny")

fr = bg(ST.WT("like") + 0.9)
KP.big(fr, "IT'S THE", W, 1330, 170, col=YEL); KP.big(fr, "TILT!", W, 1530, 230)
out(fr, "C_its_the_tilt")

fr = bg(ST.WT("Santa") + 0.7)
KP.big(fr, "HOT", W, 1420, 220, col=YEL); KP.big(fr, "SANTA!", W, 1620, 200)
out(fr, "D_hot_santa")

out(bg(ST.TOTAL - 0.5), "E_no_text")

labels = ["A Yaz Noeli", "B Karli mi gunesli mi", "C Egiklik", "D Sicak Noel Baba", "E Yazisiz"]
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg"), w=300))
subprocess.run([sys.executable, os.path.join(ROOT, "araclar", "thumbnail_sheet.py"), *made, "--labels", *labels,
                "--shorts", "--safe", "--out", os.path.join(OUT, "teslim")], check=True)

if sys.argv[1:2] == ["ilk-kare"]:
    pick = next(p for p in made if os.path.basename(p).startswith(sys.argv[2]))
    print(C.cover_first_frame(os.path.join(HERE, "out", "avustralya_noel.mp4"), pick, os.path.join(HERE, "out", "avustralya_noel_kapakli.mp4")))
