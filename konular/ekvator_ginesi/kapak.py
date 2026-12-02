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

# E4: a local says hola; the question
fr, cam = clean(9.8, 1.8, 6.5); C.fill(fr, cam, T.GQ, T.ESC, 0.75)
KP.spr(fr, "gq_woman_wave", 360, 1480, 640); KP.burst(fr, 560, 820, "¡HOLA!", 96, rot=-6)
KP.big(fr, "SPANISH...", W, 300, 120); KP.pill(fr, "IN AFRICA?!", W, 460, C.RED, 96, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "E4_hola")))

# E5: the whole continent, one tiny country circled
fr, cam = clean(16.0, 4.0, 72.0); C.fill(fr, cam, T.GQ.buffer(0.5), T.ESC, 0.95)
gx, gy = C.scr(cam, 9.6, 1.8); KP.ring(fr, gx, gy, 95, 80, w=16); KP.arrow(fr, gx + 300, gy - 330, gx + 85, gy - 85, w=24)
KP.big(fr, "ONLY ONE", W, 300, 130); KP.pill(fr, "SPEAKS SPANISH", W, 470, C.RED, 88, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "E5_only_one")))

# E6: smug Spain points at Africa
fr, cam = clean(0.0, 22.5, 46.0); C.fill(fr, cam, T.ES, T.ESC, 0.8); C.fill(fr, cam, T.GQ.buffer(0.4), T.ESC, 0.95)
sx, sy = C.scr(cam, -3.4, 40.0); C.face(fr, sx, sy, 130, "smug")
gx, gy = C.scr(cam, 9.6, 1.8); KP.arrow(fr, sx + 60, sy + 140, gx - 30, gy - 60, w=24)
KP.big(fr, "SPAIN'S SECRET", W, 260, 108); KP.pill(fr, "IN AFRICA", W, 410, C.RED, 92, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "E6_spain_secret")))
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg")))

if _args[:1] == ["ilk-kare"]:
    pick = next(p for p in made if os.path.basename(p).startswith(_args[1]))
    print(C.cover_first_frame(os.path.join(T.S.out, "ekvator_ginesi.mp4"), pick, os.path.join(T.S.out, "ekvator_ginesi_kapakli.mp4")))
