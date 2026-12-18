"""Y1 covers: the video's own frames (no captions) with one short idea each.
python kapak_studio.py bg <t...>   -> out/kapak_studio/bg_<t>.jpg (clean frames to choose from)
python kapak_studio.py             -> out/kapak_studio/<X>_*_1080x1920.png + _grid_3x4.png, kapak_secenekleri.jpg, teslim/
python kapak_studio.py ilk-kare A  -> out/danimarka_adalar_kapakli.mp4"""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
_argv = sys.argv; sys.argv = sys.argv[:1]; sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import story as ST
sys.argv = _argv
import lms.core as C, lms.kapak as KP
W = C.W / 2
OUT = os.path.join(HERE, "out", "kapak_studio"); os.makedirs(OUT, exist_ok=True)


def bg(t):
    C.V.STORY.update(ST.owners(t)); fr = C.base(t); ST.scene(fr, t); return C.atmos(fr, t)


if sys.argv[1:2] == ["bg"]:
    for a in sys.argv[2:]:
        bg(float(a)).convert("RGB").save(os.path.join(OUT, f"bg_{float(a):.2f}.jpg"), quality=90)
    sys.exit()

YEL = (255, 214, 64); RED = (214, 48, 40)
made = []
def out(fr, name): made.append(KP.save(fr, os.path.join(OUT, name)))

fr = bg(4.6)
KP.big(fr, "WHO SELLS", W, 1420, 150, col=YEL); KP.big(fr, "ISLANDS?!", W, 1590, 170)
out(fr, "A_who_sells_islands")

fr = bg(40.5)
KP.big(fr, "32 = 32", W, 1420, 190, col=YEL); KP.pill(fr, "SO... NO SALE!", W, 1600, RED, 90, rot=-3)
out(fr, "B_tie_no_sale")

fr = bg(58.6)
KP.big(fr, "IN GOLD!", W, 1440, 200, col=YEL); KP.pill(fr, "FOR 3 ISLANDS", W, 1610, RED, 90, rot=-3)
out(fr, "C_in_gold")

fr = bg(70.6)
KP.big(fr, "AND", W, 1460, 130, col=YEL); KP.big(fr, "GREENLAND?!", W, 1590, 128)
out(fr, "D_and_greenland")

fr = bg(78.3)
KP.big(fr, "BYE BYE,", W, 1420, 160, col=YEL); KP.big(fr, "DENMARK!", W, 1590, 180)
out(fr, "E_bye_denmark")

labels = ["A Ada satilir mi", "B 32-32 satis yok", "C Altinla", "D Ya Gronland", "E Hosca kal Danimarka"]
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg"), w=300))
subprocess.run([sys.executable, os.path.join(ROOT, "araclar", "thumbnail_sheet.py"), *made, "--labels", *labels,
                "--shorts", "--safe", "--out", os.path.join(OUT, "teslim")], check=True)

if sys.argv[1:2] == ["ilk-kare"]:
    pick = next(p for p in made if os.path.basename(p).startswith(sys.argv[2]))
    print(C.cover_first_frame(os.path.join(HERE, "out", "danimarka_adalar.mp4"), pick, os.path.join(HERE, "out", "danimarka_adalar_kapakli.mp4")))
