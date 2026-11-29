"""Istanbul covers. python kapak.py -> out/kapak/*; python kapak.py ilk-kare <K1|K2|K3> -> cover on the video's first frames"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.argv, _args = sys.argv[:1], sys.argv[1:]
import story as T
import lms.core as C, lms.kapak as KP
from PIL import Image, ImageDraw
WT = T.WT; W = C.W / 2
OUT = os.path.join(T.S.out, "kapak"); os.makedirs(OUT, exist_ok=True)
def xy(p): return C.scr(C.camera(0), *p)
PLAIN = WT("Golden") + 0.2        # map: city purple, Ottoman land, chain; no characters
made = []

# K1: the sea is blocked (red ring on the chain) -> the hill is open (ship flying over it)
C.hold(28.978, 41.032, 0.060); fr = T.scene(PLAIN); cam = C.camera(0)
T.plank_road(fr, cam, 1.0, grease=0.6)
cx, cy = xy(((T.CHAIN[0][0] + T.CHAIN[1][0]) / 2, (T.CHAIN[0][1] + T.CHAIN[1][1]) / 2)); KP.ring(fr, cx, cy, 120, 210)
C.red_x(fr, cx, cy, 5, 70)
(lo, la), _ = T.along(T.ROUTE, 0.5); hx, hy = xy((lo, la)); T.ship(fr, hx, hy - 120, 330, left=True, rot=-12)
sx, sy = xy(T.ROUTE[0]); KP.arrow(fr, sx + 60, sy + 40, hx + 180, hy - 140)
KP.spr(fr, "sultan_idea", 160, 1700, 470); KP.spr(fr, "guard_shocked", 900, 1660, 500)
KP.pill(fr, "CHAIN BLOCKS THE SEA?", W, 320, C.RED, 70); KP.big(fr, "GO OVER THE HILL!", W, 480, 92, C.YEL)
made.append(KP.save(fr, os.path.join(OUT, "K1_chain_vs_hill")))

# K2: night, a warship on top of the hill pulled by oxen and men
C.hold(28.979, 41.034, 0.050); fr = T.scene(WT("leave") + 0.1); cam = C.camera(0)
fr2 = fr.copy(); T.night(fr2, 0.0)
(lo, la), _ = T.along(T.ROUTE, 0.45); x, y = xy((lo, la))
T.ship(fr, x + 40, y + 40, 460, left=True, rot=-10)
C.sprite_at(fr, C.spr("icon_ox").transpose(Image.FLIP_LEFT_RIGHT), x - 330, y + 150, 210)
C.sprite_at(fr, C.spr("worker_pull").transpose(Image.FLIP_LEFT_RIGHT), x - 150, y + 190, 300)
KP.spr(fr, "icon_moon", W + 400, 860, 140, shadow=False)
KP.big(fr, "SHIPS...", W, 320, 120); KP.pill(fr, "OVER A HILL?!", W, 480, C.YEL, 104, C.INK, rot=-3)
KP.spr(fr, "guard_shocked", 860, 1680, 460)
made.append(KP.save(fr, os.path.join(OUT, "K2_ship_on_hill")))

# K3: big contrast like Bir Tawil C3: "THE DOOR: LOCKED" (chain) vs "THE BACK DOOR" (the road)
C.hold(28.976, 41.029, 0.072); fr = T.scene(PLAIN); cam = C.camera(0)
T.plank_road(fr, cam, 1.0, grease=0.6)
cx, cy = xy(((T.CHAIN[0][0] + T.CHAIN[1][0]) / 2, (T.CHAIN[0][1] + T.CHAIN[1][1]) / 2)); KP.ring(fr, cx, cy, 110, 170)
(lo, la), _ = T.along(T.ROUTE, 0.55); hx, hy = xy((lo, la)); KP.ring(fr, hx, hy - 30, 260, 150)
T.ship(fr, hx + 20, hy - 30, 240, left=True, rot=-8)
for j, (lo2, la2) in enumerate(T.GH_PARK[:3]): px, py = xy((lo2, la2)); T.ship(fr, px, py, 150, left=True)
KP.spr(fr, "guard_relax", cx + 200, cy + 430, 330)
KP.burst(fr, cx - 190, cy - 40, "LOCKED!", 50, rot=-6)
KP.pill(fr, "THE BACK DOOR", W, 330, C.GRN, 84); KP.pill(fr, "THE FRONT DOOR", W, 1600, C.RED, 76)
KP.arrow(fr, W - 120, 1530, cx - 20, cy + 190)
made.append(KP.save(fr, os.path.join(OUT, "K3_front_back_door")))
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg")))

if _args[:1] == ["ilk-kare"]:
    pick = next(p for p in made if os.path.basename(p).startswith(_args[1]))
    print(C.cover_first_frame(os.path.join(T.S.out, "istanbul.mp4"), pick, os.path.join(T.S.out, "istanbul_kapakli.mp4")))
