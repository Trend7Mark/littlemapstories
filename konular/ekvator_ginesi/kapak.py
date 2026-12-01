"""Equatorial Guinea covers, simple style (one idea, max two texts, one face or character, no labels).
python kapak.py -> out/kapak/*; python kapak.py ilk-kare E1 -> cover on the video's first frames"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.argv, _args = sys.argv[:1], sys.argv[1:]
import story as T
import lms.core as C, lms.kapak as KP
W = C.W / 2
OUT = os.path.join(T.S.out, "kapak"); os.makedirs(OUT, exist_ok=True)
def clean(lon, lat, span):
    C.hold(lon, lat, span); fr = C.base(0); return fr, C.NOW["cam"]
made = []

# E1: the country is shocked to be Spanish-speaking
fr, cam = clean(9.6, 1.6, 5.2); C.fill(fr, cam, T.GQ, T.ESC, 0.75)
x, y = C.scr(cam, 10.4, 1.7); C.face(fr, x, y, 190, "shocked")
KP.big(fr, "SPANISH...", W, 330, 120); KP.pill(fr, "IN AFRICA?!", W, 500, C.RED, 104, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "E1_spanish_in_africa")))

# E2: the trade: Brazil for islands
fr, cam = clean(-20.0, 8.0, 82.0); C.fill(fr, cam, T.BR, T.PTC, 0.75); C.fill(fr, cam, T.GQ.buffer(0.6), T.ESC, 0.9)
bx, by = C.scr(cam, -45.0, -4.0); C.face(fr, bx, by, 130, "happy")
gx, gy = C.scr(cam, 9.5, 1.8); C.face(fr, gx, gy, 110, "shocked")
KP.arrow(fr, bx + 140, by - 40, gx - 90, gy - 20, w=22)
KP.big(fr, "BRAZIL", W, 330, 120, (90, 200, 110)); KP.big(fr, "FOR 2 ISLANDS?!", W, 470, 92, C.YEL)
made.append(KP.save(fr, os.path.join(OUT, "E2_brazil_for_islands")))

# E3: one character, one card
fr, cam = clean(9.6, 1.6, 6.0); C.fill(fr, cam, T.GQ, T.ESC, 0.75)
KP.spr(fr, "es_envoy_deal", 300, 1400, 560); C.sprite_at(fr, C.spr("icon_trade_cards"), 780, 1180, 300, shadow=False)
KP.burst(fr, 330, 760, "DEAL!", 80, rot=-6)
KP.big(fr, "ONE DEAL...", W, 300, 110); KP.pill(fr, "SPANISH IN AFRICA", W, 460, C.RED, 84, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "E3_deal")))
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg")))

if _args[:1] == ["ilk-kare"]:
    pick = next(p for p in made if os.path.basename(p).startswith(_args[1]))
    print(C.cover_first_frame(os.path.join(T.S.out, "ekvator_ginesi.mp4"), pick, os.path.join(T.S.out, "ekvator_ginesi_kapakli.mp4")))
