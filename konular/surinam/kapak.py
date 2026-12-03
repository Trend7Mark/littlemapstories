"""Suriname covers, simple style (one idea, max two texts, one face or character, no labels).
python kapak.py -> out/kapak/*; python kapak.py ilk-kare S1 -> cover on the video's first frames"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.argv, _args = sys.argv[:1], sys.argv[1:]
import story as T
import lms.core as C, lms.kapak as KP
W = C.W / 2
OUT = os.path.join(T.S.out, "kapak"); os.makedirs(OUT, exist_ok=True)
def clean(lon, lat, span):
    C.hold(lon, lat, span); fr = C.base(0); return fr, C.NOW["cam"]
def langs(fr, cam, a=0.6):
    C.fill(fr, cam, T.VE, T.ESC, a); C.fill(fr, cam, T.BR, T.PTC, a); C.fill(fr, cam, T.GY, T.ENC, a); C.fill(fr, cam, T.GF, T.FRC, a)
made = []

# S1: the country itself is shocked to speak Dutch
fr, cam = clean(-56.5, 3.0, 15.0); langs(fr, cam); C.fill(fr, cam, T.SR, T.NLC, 0.8)
x, y = C.scr(cam, *T.SR_C); C.face(fr, x, y + 20, 170, "shocked")
KP.big(fr, "DUTCH...", W, 300, 130); KP.pill(fr, "IN SOUTH AMERICA?!", W, 470, C.RED, 84, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "S1_dutch_shock")))

# S2: a local says hallo
fr, cam = clean(-55.0, -1.0, 16.0); langs(fr, cam); C.fill(fr, cam, T.SR, T.NLC, 0.8)
KP.spr(fr, "sr_man_wave", 360, 1480, 640); KP.burst(fr, 560, 820, "HALLO!", 96, rot=-6)
KP.big(fr, "DUTCH...", W, 300, 130); KP.pill(fr, "IN SOUTH AMERICA?!", W, 470, C.RED, 84, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "S2_hallo")))

# S3: New York for this?
fr, cam = clean(-60.0, 8.0, 46.0); langs(fr, cam, 0.5); C.fill(fr, cam, T.SR, T.NLC, 0.85)
x, y = C.scr(cam, *T.SR_C); C.face(fr, x, y, 130, "smug")
C.sprite_at(fr, C.spr("icon_skyscrapers"), 260, 820, 280, shadow=False)
KP.arrow(fr, 360, 860, x - 80, y - 50, w=24)
KP.big(fr, "NEW YORK...", W, 300, 120); KP.pill(fr, "FOR THIS?!", W, 460, C.RED, 96, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "S3_new_york_for_this")))

# S4: New York... or this? (one character between the two prizes)
fr, cam = clean(-56.0, 2.0, 14.0); langs(fr, cam, 0.45); C.fill(fr, cam, T.SR, T.NLC, 0.8)
C.sprite_at(fr, C.spr("icon_skyscrapers"), 250, 1000, 380, shadow=False)
C.sprite_at(fr, C.spr("icon_rainforest"), 830, 1000, 380, shadow=False)
KP.big(fr, "VS", W, 820, 110, C.YEL)
KP.spr(fr, "nl_merchant_shocked", W, 1560, 560)
KP.big(fr, "NEW YORK...", W, 300, 120); KP.pill(fr, "OR THIS?!", W, 460, C.RED, 100, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "S4_ny_or_this")))

# S5: bye New York, hello Suriname (one face)
fr, cam = clean(-60.0, 10.0, 30.0); langs(fr, cam, 0.45); C.fill(fr, cam, T.SR, T.NLC, 0.9)
sx, sy = C.scr(cam, *T.SR_C)
C.sprite_at(fr, C.spr("icon_skyscrapers"), 290, 900, 320, shadow=False); C.red_x(fr, 290, 760, 1.0, 150)
KP.arrow(fr, 420, 940, sx - 90, sy - 90, w=26)
C.face(fr, sx, sy, 170, "laugh")
KP.big(fr, "BYE NEW YORK...", W, 300, 104); KP.pill(fr, "HALLO SURINAME!", W, 460, C.RED, 88, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "S5_bye_new_york")))

# S6: sugar beats New York (one happy Dutchman)
fr, cam = clean(-56.0, 2.0, 14.0); langs(fr, cam, 0.45); C.fill(fr, cam, T.SR, T.NLC, 0.8)
KP.spr(fr, "nl_envoy_thumbs", 380, 1500, 620)
C.sprite_at(fr, C.spr("icon_sugar"), 800, 1180, 360, shadow=False)
KP.burst(fr, 760, 760, "SUGAR!", 84, rot=6)
KP.big(fr, "WHO NEEDS", W, 290, 116); KP.pill(fr, "NEW YORK?!", W, 450, C.RED, 104, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "S6_who_needs_ny")))
made = made[3:]
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg")))

if _args[:1] == ["ilk-kare"]:
    pick = next(p for p in made if os.path.basename(p).startswith(_args[1]))
    print(C.cover_first_frame(os.path.join(T.S.out, "surinam.mp4"), pick, os.path.join(T.S.out, "surinam_kapakli.mp4")))
