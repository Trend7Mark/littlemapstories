"""Bir Tawil covers. python kapak.py -> out/kapak/*.png + kapak_secenekleri.jpg; the chosen one (C3) also goes on the video's first frame:
python kapak.py ilk-kare   (needs out/bir_tawil.mp4)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.argv, _args = sys.argv[:1], sys.argv[1:]
import story as T
import lms.core as C, lms.kapak as KP
WT, BT_C, HAL_C = T.WT, T.BT_C, T.HAL_C
OUT = os.path.join(T.S.out, "kapak"); os.makedirs(OUT, exist_ok=True)
PLAIN = WT("Nothing") + 0.3          # map coloured Egypt/Sudan, triangle unclaimed, no characters on it
def cam_xy(p): return C.scr(C.camera(0), *p)
made = []

# C1: spotlight + red ring, FREE LAND / BUT NOBODY WANTS IT
C.hold(33.65, 21.55, 2.6); fr = T.scene(PLAIN); x, y = cam_xy(BT_C)
KP.spotlight(fr, x, y, 330, 120); KP.glow_shape(fr, T.BIRT, BT_C, x, y, 1080 / 2.6); KP.ring(fr, x, y, 330, 190)
KP.spr(fr, "egypt_no", 200, 1700, 560); KP.spr(fr, "sudan_no", 880, 1700, 560)
KP.burst(fr, 200, 1110, "NOPE!", 64, rot=-8); KP.burst(fr, 880, 1110, "NOPE!", 64, rot=8)
KP.pill(fr, "FREE LAND", W := C.W / 2, 300, C.YEL, 120, C.INK, rot=-3); KP.big(fr, "BUT NOBODY", W, 470, 104); KP.big(fr, "WANTS IT", W, 590, 104, C.YEL)
made.append(KP.save(fr, os.path.join(OUT, "C1_spotlight_free")))
# C2: giant red zero
C.hold(33.65, 21.75, 3.2); fr = T.scene(PLAIN); x, y = cam_xy(BT_C)
KP.spotlight(fr, x, y, 300, 150); KP.glow_shape(fr, T.BIRT, BT_C, x, y, 1080 / 3.2); KP.ring(fr, x, y, 270, 160)
KP.big(fr, "0", W, 430, 420, C.RED, sw=26); KP.big(fr, "COUNTRIES WANT", W, 700, 92); KP.big(fr, "THIS LAND", W, 810, 92, C.YEL)
KP.spr(fr, "egypt_no", 210, 1680, 540); KP.spr(fr, "sudan_no", 870, 1680, 540)
made.append(KP.save(fr, os.path.join(OUT, "C2_zero")))
# C3 (chosen): both grab Halaib, nobody wants Bir Tawil
C.hold(34.95, 22.6, 4.2); fr = T.scene(WT("point") + 0.1); hx, hy = cam_xy(HAL_C); bx, by = cam_xy(BT_C)
KP.ring(fr, hx - 20, hy - 10, 200, 135); KP.ring(fr, bx, by - 15, 150, 85)
C.tag(fr, bx - 60, by + 95, "BIR TAWIL", (150, 110, 40), 5, 42); C.tag(fr, hx + 110, hy + 60, "HALAIB", (110, 90, 80), 5, 40)
KP.spr(fr, "egypt_angry", hx - 190, hy - 110, 400); KP.spr(fr, "sudan_angry", min(hx + 130, C.W - 130), hy - 110, 400)
KP.burst(fr, hx - 30, hy - 560, "MINE!", 60, rot=-5)
KP.pill(fr, "EVERYONE WANTS THIS", W, 330, C.GRN, 70); KP.pill(fr, "NOBODY WANTS THIS", W, 1580, C.RED, 70)
KP.arrow(fr, bx, 1490, bx + 10, by + 140)
made.append(KP.save(fr, os.path.join(OUT, "C3_mine_vs_nobody")))
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg")))

if _args[:1] == ["ilk-kare"]:
    mp4 = os.path.join(T.S.out, "bir_tawil.mp4")
    print(C.cover_first_frame(mp4, made[2], os.path.join(T.S.out, "bir_tawil_kapakli.mp4")))
