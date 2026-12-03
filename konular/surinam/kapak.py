"""Suriname covers, simple style (one idea, max two texts, one face or character, no labels).
python kapak.py -> out/kapak/*; python kapak.py ilk-kare S1 -> cover on the video's first frames"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.argv, _args = sys.argv[:1], sys.argv[1:]
import story as T
import lms.core as C, lms.kapak as KP
W = C.W / 2
KEYS0 = list(C.KEYS)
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

# --- T: no map, loud flat backgrounds, the young man from Suriname ---
import math
from PIL import Image, ImageDraw, ImageFilter
def rays(c1, c2, cx=540, cy=1150, n=22):
    fr = Image.new("RGBA", (C.W, C.H), c1 + (255,)); d = ImageDraw.Draw(fr); R = 2600
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 0.5) / n
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=c2 + (255,))
    v = Image.new("L", (C.W, C.H), 0); ImageDraw.Draw(v).ellipse((cx - 700, cy - 900, cx + 700, cy + 900), fill=255)
    dk = Image.new("RGBA", (C.W, C.H), (40, 20, 10, 110)); dk.putalpha(Image.eval(v.filter(ImageFilter.GaussianBlur(160)), lambda x: int((255 - x) * 0.45)))
    fr.alpha_composite(dk); return fr
T0 = len(made)

# T1: the local shrugs: worst trade in history?
fr = rays((236, 128, 40), (248, 150, 58))
KP.spr(fr, "sr_man_shrug", W, 1640, 980)
KP.big(fr, "WORST TRADE", W, 300, 128); KP.pill(fr, "IN HISTORY?", W, 470, C.RED, 100, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "T1_worst_trade")))

# T2: skyscrapers vs rainforest, split; the local laughs in the middle
fr = Image.new("RGBA", (C.W, C.H), (70, 110, 190, 255)); d = ImageDraw.Draw(fr)
d.polygon([(0, 1250), (C.W, 850), (C.W, C.H), (0, C.H)], fill=(84, 160, 84, 255))
d.line([(0, 1250), (C.W, 850)], fill=C.INK + (255,), width=16)
C.sprite_at(fr, C.spr("icon_skyscrapers"), 250, 1000, 420, shadow=False)
C.sprite_at(fr, C.spr("icon_rainforest"), 870, 1560, 470, shadow=False)
KP.spr(fr, "sr_man_laugh", 470, 1660, 760)
KP.big(fr, "THEY GAVE UP", W, 290, 116); KP.pill(fr, "NEW YORK FOR THIS?!", W, 450, C.RED, 74, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "T2_gave_up_ny")))

# T3: a local in South America says hallo
fr = rays((40, 120, 70), (52, 140, 82))
KP.spr(fr, "sr_man_wave", 430, 1650, 960)
KP.burst(fr, 790, 760, "HALLO!", 104, rot=8)
KP.big(fr, "WHY DUTCH?!", W, 330, 128)
made.append(KP.save(fr, os.path.join(OUT, "T3_why_dutch")))
made = made[T0:]

# --- U: real frames from the video as the background, loud text on top ---
U0 = len(made)
def vid(t):
    C.KEYS[:] = KEYS0; return T.scene(t)

# U1: the neighbours all say hola/bonjour, Suriname is the odd one out
fr = vid(11.5)
KP.big(fr, "EVERYONE: HOLA", W, 300, 112); KP.pill(fr, "SURINAME: HALLO?!", W, 460, C.RED, 84, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "U1_neighbours")))

# U2: the Dutch fleet arrives, Suriname is shocked
fr = vid(38.0)
KP.big(fr, "THEY TRADED", W, 300, 124); KP.pill(fr, "NEW YORK FOR THIS?!", W, 460, C.RED, 80, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "U2_traded_ny")))

# U3: New York vs sugar on the Atlantic
fr = vid(52.0)
KP.big(fr, "NEW YORK...", W, 300, 124); KP.pill(fr, "OR SUGAR?!", W, 460, C.RED, 100, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "U3_ny_or_sugar")))

# U4: the ending, skyscrapers vs smug Suriname
fr = vid(80.0)
KP.big(fr, "BAD TRADE?", W, 300, 140); KP.pill(fr, "NOT SO FAST...", W, 470, C.RED, 90, rot=-3)
made.append(KP.save(fr, os.path.join(OUT, "U4_bad_trade")))
made = made[U0:]

print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg")))

if _args[:1] == ["ilk-kare"]:
    pick = next(p for p in made if os.path.basename(p).startswith(_args[1]))
    print(C.cover_first_frame(os.path.join(T.S.out, "surinam.mp4"), pick, os.path.join(T.S.out, "surinam_kapakli.mp4")))
