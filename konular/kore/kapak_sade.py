"""Simple Korea covers: one idea, one big text, one character or face, no labels.
python kapak_sade.py -> out/kapak/S*.png + kapak_sade_secenekler.jpg; python kapak_sade.py ilk-kare S1"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.argv, _args = sys.argv[:1], sys.argv[1:]
import story as T
import lms.core as C, lms.kapak as KP
from PIL import ImageDraw
W = C.W / 2
OUT = os.path.join(T.S.out, "kapak"); os.makedirs(OUT, exist_ok=True)

def clean_map(lon, lat, span, split=True, today=False):
    C.hold(lon, lat, span); fr = C.base(0); cam = C.NOW["cam"]
    if today: C.fill(fr, cam, T.NK, T.NKC, 0.55); C.fill(fr, cam, T.SK, T.SKC, 0.55)
    elif split: C.fill(fr, cam, T.NORTH38, T.SOV, 0.55); C.fill(fr, cam, T.SOUTH38, T.USC, 0.55)
    return fr, cam
def xy(cam, p): return C.scr(cam, *p)
made = []

# S1: the pencil line + the officer: "30 MINUTES"
fr, cam = clean_map(127.6, 37.0, 7.2)
C.path_line(fr, cam, T.P38, C.INK, w=12)
x1, y1 = xy(cam, T.P38[1]); C.sprite_at(fr, C.spr("icon_pencil"), x1 + 40, y1 + 30, 260, shadow=False)
KP.spr(fr, "officer_a_pencil", 230, 1680, 560)
KP.big(fr, "30 MINUTES", W, 330, 130, C.YEL); KP.big(fr, "TO SPLIT A COUNTRY", W, 480, 74)
made.append(KP.save(fr, os.path.join(OUT, "S1_30_minutes")))

# S2: Korea itself is shocked as the line cuts it
fr, cam = clean_map(127.6, 37.6, 7.0)
C.path_line(fr, cam, T.P38, C.INK, w=12)
x1, y1 = xy(cam, T.P38[1]); C.sprite_at(fr, C.spr("icon_pencil"), x1 + 40, y1 + 30, 240, shadow=False)
kx, ky = xy(cam, (127.3, 39.4)); C.face(fr, kx, ky, 190, "shocked")
KP.big(fr, "SPLIT IN", W, 1450, 110); KP.pill(fr, "30 MINUTES?!", W, 1610, C.RED, 100, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "S2_shocked_korea")))

# S3: one map, two lines: straight (1945) vs wiggly (today)
fr, cam = clean_map(127.3, 37.9, 4.6, today=True)
lay = fr.copy(); C.path_line(fr, cam, T.P38, C.INK, w=9, dash=True)
C.path_line(fr, cam, T.MDL, (200, 40, 40), w=11, glow=0.8)
KP.big(fr, "THEY DREW THIS", W, 330, 92); KP.pill(fr, "TODAY IT'S THIS", W, 1600, C.RED, 90, rot=-2)
lx, ly = xy(cam, (126.1, 38.0)); KP.arrow(fr, W - 180, 400, lx + 20, ly - 25, w=20)
mx, my = xy(cam, T.MDL[len(T.MDL) * 2 // 3]); KP.arrow(fr, W + 60, 1520, mx + 10, my + 40, w=20)
made.append(KP.save(fr, os.path.join(OUT, "S3_drew_vs_got")))
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_sade_secenekler.jpg")))

if _args[:1] == ["ilk-kare"]:
    pick = next(p for p in made if os.path.basename(p).startswith(_args[1]))
    print(C.cover_first_frame(os.path.join(T.S.out, "kore.mp4"), pick, os.path.join(T.S.out, "kore_kapakli.mp4")))
