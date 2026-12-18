"""S1 covers: the video's own frames (no captions) with one short idea each.
python kapak_studio.py bg <t...>   -> out/kapak_studio/bg_<t>.jpg
python kapak_studio.py             -> out/kapak_studio/<X>_*_1080x1920.png + _grid_3x4.png, kapak_secenekleri.jpg, teslim/
python kapak_studio.py ilk-kare A  -> out/osmanli_kapakli.mp4"""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
_argv = sys.argv; sys.argv = sys.argv[:1]; sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import story as ST
sys.argv = _argv
import lms.core as C, lms.kapak as KP
W = C.W / 2
OUT = os.path.join(HERE, "out", "kapak_studio"); os.makedirs(OUT, exist_ok=True)
NAME = "osmanli"


def bg(t):
    C.V.STORY.update(ST.owners(t)); fr = C.base(t); ST.scene(fr, t); return C.atmos(fr, t)


if sys.argv[1:2] == ["bg"]:
    for a in sys.argv[2:]:
        bg(float(a)).convert("RGB").save(os.path.join(OUT, f"bg_{float(a):.2f}.jpg"), quality=90)
    sys.exit()

YEL = (255, 214, 64); RED = (214, 48, 40)
made = []
def out(fr, name): made.append(KP.save(fr, os.path.join(OUT, name)))

COVERS = [  # (letter_name, t, big1, big2-or-None, pill-or-None, label)
    ("A_tiny_to_huge", 52.0, "TINY STATE", "TO EMPIRE", "600 YEARS", "A Kucuk devletten imparatorluga"),
    ("B_very_small", 15.0, "VERY", "SMALL...", "FOR NOW", "B Cok kucuk... simdilik"),
    ("C_giant_cannons", 29.8, "GIANT", "CANNONS!", "THE CITY FELL", "C Dev toplar 1453"),
    ("D_three_continents", 92.6, "3 CONTINENTS", None, "600 YEARS", "D 3 kita 600 yil"),
    ("E_gates_of_vienna", 58.4, "TWICE", "AT VIENNA", "AND TURNED BACK", "E Iki kez Viyana"),
]
for name, t, a, b, pill, _ in COVERS:
    fr = bg(t)
    if b:
        KP.big(fr, a, W, 1360, 140, col=YEL); KP.big(fr, b, W, 1505, 140)
        KP.pill(fr, pill, W, 1645, RED, 74, rot=-3)
    else:
        KP.big(fr, a, W, 1460, 130, col=YEL); KP.pill(fr, pill, W, 1620, RED, 90, rot=-3)
    out(fr, name)

labels = [c[-1] for c in COVERS]
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg"), w=300))
subprocess.run([sys.executable, os.path.join(ROOT, "araclar", "thumbnail_sheet.py"), *made, "--labels", *labels,
                "--shorts", "--safe", "--out", os.path.join(OUT, "teslim")], check=True)

if sys.argv[1:2] == ["ilk-kare"]:
    pick = next(p for p in made if os.path.basename(p).startswith(sys.argv[2]))
    print(C.cover_first_frame(os.path.join(HERE, "out", f"{NAME}.mp4"), pick, os.path.join(HERE, "out", f"{NAME}_kapakli.mp4")))
