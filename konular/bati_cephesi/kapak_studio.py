"""S18 covers: the video's own frames (no captions) with one short idea each.
python kapak_studio.py bg <t...>   -> out/kapak_studio/bg_<t>.jpg
python kapak_studio.py             -> out/kapak_studio/<X>_*_1080x1920.png + _grid_3x4.png, kapak_secenekleri.jpg, teslim/
python kapak_studio.py ilk-kare A  -> out/bati_cephesi_kapakli.mp4"""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
_argv = sys.argv; sys.argv = sys.argv[:1]; sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import story as ST
sys.argv = _argv
import lms.core as C, lms.kapak as KP
W = C.W / 2
OUT = os.path.join(HERE, "out", "kapak_studio"); os.makedirs(OUT, exist_ok=True)
NAME = "bati_cephesi"


def bg(t):  # like ST.frame without the caption: the fills come from owners() as polygons
    C.NOW.update(t=t, cam=ST.camera(t)); C.REG.clear()
    ground = C.V.ground(C.NOW["cam"])
    fr = C.grade(ground) if C.LIVE["on"] else ground.convert("RGBA")
    for geom, col in ST.owners(t):
        if not geom.is_empty:
            C.fill(fr, C.NOW["cam"], geom, col, 0.73)
    ST.scene(fr, t); return C.atmos(fr, t)


if sys.argv[1:2] == ["bg"]:
    for a in sys.argv[2:]:
        bg(float(a)).convert("RGB").save(os.path.join(OUT, f"bg_{float(a):.2f}.jpg"), quality=90)
    sys.exit()

YEL = (255, 214, 64); RED = (214, 48, 40)
made = []
def out(fr, name): made.append(KP.save(fr, os.path.join(OUT, name)))

COVERS = [  # (letter_name, t, big1, big2-or-None, pill-or-None, label)
    ("A_one_long_ditch", 38.5, "ONE LONG", "DITCH", "SEA TO SWITZERLAND", "A Tek uzun hendek"),
    ("B_football_truce", 48.8, "FOOTBALL", "IN A WAR?!", "TRUE STORY", "B Savasta futbol"),
    ("C_taxi_to_war", 17.4, "TAXI", "TO WAR!", "PARIS 1914", "C Taksiyle savasa"),
    ("D_four_years", 87.6, "4 YEARS", None, "IN ONE DITCH", "D 4 yil tek hendek"),
    ("E_it_barely_moved", 55.5, "IT BARELY", "MOVED", "VERDUN 1916", "E Neredeyse kipirdamadi"),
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
