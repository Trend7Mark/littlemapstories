"""Korea covers. python kapak.py -> out/kapak/*; python kapak.py ilk-kare <K1|K2|K3> -> cover on the video's first frames"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.argv, _args = sys.argv[:1], sys.argv[1:]
import story as T
import lms.core as C, lms.kapak as KP
from PIL import ImageDraw
WT = T.WT; W = C.W / 2
OUT = os.path.join(T.S.out, "kapak"); os.makedirs(OUT, exist_ok=True)
def xy(p): return C.scr(C.camera(0), *p)
SPLIT = WT("surrender.", 3) + 0.4   # split at 38N (Soviet north, US south), no characters on screen
made = []

# K1: the clock + the pencil line: "30 MINUTES. 1 MAP. 2 KOREAS."
C.hold(127.4, 37.6, 7.0); fr = T.scene(SPLIT); cam = C.camera(0)
x0, y0 = xy(T.P38[0]); x1, y1 = xy(T.P38[1]); KP.ring(fr, (x0 + x1) / 2, y0, (x1 - x0) / 2 + 40, 70)
C.sprite_at(fr, C.spr("icon_pencil"), x1 + 30, y1 + 20, 220, shadow=False)
KP.spr(fr, "icon_clock", W, 760, 230, shadow=False)
KP.spr(fr, "officer_a_pencil", 190, 1690, 470); KP.spr(fr, "officer_b_watch", 890, 1690, 470)
KP.big(fr, "30 MINUTES.", W, 320, 116); KP.pill(fr, "2 KOREAS", W, 480, C.RED, 100, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "K1_30_minutes")))

# K2: contrast: "THE LINE THEY DREW" (38N) vs "THE BORDER TODAY" (wiggly)
C.hold(127.3, 38.0, 4.4); fr = T.scene(WT("sides.") + 0.3); cam = C.camera(0)
fr2 = fr
lx, ly = xy((126.0, 38.0)); KP.pill(fr, "THE LINE THEY DREW", W, 330, (60, 80, 110), 64)
KP.arrow(fr, W - 200, 400, lx, ly - 20)
mx, my = xy(T.MDL[len(T.MDL) * 2 // 3]); KP.ring(fr, mx, my, 170, 90)
KP.pill(fr, "THE BORDER TODAY", W, 1580, C.RED, 70); KP.arrow(fr, W + 120, 1500, mx + 40, my + 90)
KP.spr(fr, "korean_man_point", 170, 1450, 360)
made.append(KP.save(fr, os.path.join(OUT, "K2_line_vs_border")))

# K3: a magazine map split in two, officers proud, Soviet says okay
C.hold(127.6, 38.2, 8.0); fr = T.scene(SPLIT); cam = C.camera(0)
KP.spr(fr, "soviet_okay", 820, 900, 380); KP.burst(fr, 820, 470, "OKAY.", 70, rot=6)
KP.spr(fr, "officer_a_map", 230, 1700, 470)
KP.big(fr, "1 MAGAZINE MAP", W, 320, 96, C.YEL); KP.big(fr, "SPLIT A COUNTRY", W, 1080, 92)
made.append(KP.save(fr, os.path.join(OUT, "K3_magazine_map")))
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg")))

if _args[:1] == ["ilk-kare"]:
    pick = next(p for p in made if os.path.basename(p).startswith(_args[1]))
    print(C.cover_first_frame(os.path.join(T.S.out, "kore.mp4"), pick, os.path.join(T.S.out, "kore_kapakli.mp4")))
