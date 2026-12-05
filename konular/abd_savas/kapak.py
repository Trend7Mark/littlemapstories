"""Horizontal YouTube covers for "Hitler Declared War on America. Not the Other Way Around." (text = the title, word for word).
Background: canli_harita/remotion/public/kanal/bg.png (a clean still of the story's Atlantic, see Kanal.tsx).
python kapak.py   -> out/kapak/K*_1920x1080.png, K*_1280x720.jpg, kapak_secenekleri.jpg"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, ROOT)
from PIL import Image, ImageDraw, ImageEnhance
import lms.core as C, lms.kapak as KP
C.SP = os.path.join(HERE, "sprites"); C.W, C.H = 1920, 1080; KP.W, KP.H = 1920, 1080
W, H = 1920, 1080
OUT = os.path.join(HERE, "out", "kapak"); os.makedirs(OUT, exist_ok=True)
BG = os.path.join(ROOT, "canli_harita", "remotion", "public", "kanal", "bg.png")
YEL = (255, 214, 72)
def bg(zoom=1.0, cx=0.5, cy=0.5):
    im = Image.open(BG).convert("RGB")
    if zoom > 1:
        w, h = W / zoom, H / zoom; x, y = cx * W - w / 2, cy * H - h / 2
        im = im.crop((int(x), int(y), int(x + w), int(y + h))).resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.15); im = ImageEnhance.Brightness(im).enhance(0.9)
    return im.convert("RGBA")
def fit(text, size, maxw):
    while ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(text, font=C.nunito(size)) > maxw: size -= 4
    return size
def save(fr, name):
    fr = fr.convert("RGB"); p = os.path.join(OUT, name + "_1920x1080.png"); fr.save(p)
    fr.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, name + "_1280x720.jpg"), quality=92); return p
made = []

# K0: the leader shouts across the Atlantic, the president points back at him; arrow Europe -> America
# One per upload language; the words are that language's title, word for word.
K0 = {"": ("HITLER DECLARED WAR", "ON AMERICA.", "NOT THE OTHER WAY AROUND.", "WAR!"),
      "_es": ("HITLER DECLARÓ LA GUERRA", "A ESTADOS UNIDOS.", "NO AL REVÉS.", "¡GUERRA!"),
      "_pt": ("HITLER DECLAROU GUERRA", "AOS EUA.", "NÃO O CONTRÁRIO.", "GUERRA!"),
      "_fr": ("HITLER A DÉCLARÉ LA GUERRE", "AUX ÉTATS-UNIS.", "PAS L'INVERSE.", "GUERRE !"),
      "_de": ("HITLER ERKLÄRTE", "DEN USA DEN KRIEG.", "NICHT UMGEKEHRT.", "KRIEG!")}
for lang, (l1, l2, pl, war) in K0.items():
    fr = bg()
    KP.arrow(fr, 1330, 640, 700, 640, w=34)
    KP.burst(fr, 1010, 560, war, 76 if len(war) < 6 else 60, rot=-5)
    KP.spr(fr, "pres_point", 330, 1075, 640)
    KP.spr(fr, "leader_shout", 1600, 1075, 660, flip=True)
    KP.big(fr, l1, W / 2, 125, fit(l1, 150, 1760), col=YEL)
    KP.big(fr, l2, W / 2, 270, fit(l2, 150, 1760), col=YEL)
    KP.pill(fr, pl, W / 2, 420, C.RED, 78, rot=-2)
    p = save(fr, "K0_title" + lang)
    if not lang: made.append(p)

# K1: the same words, the two of them closer and bigger, text on the left side
fr = bg(1.25, 0.55, 0.45)
KP.spr(fr, "leader_podium", 1560, 1075, 760)
KP.spr(fr, "pres_point", 1130, 1075, 560)
KP.big(fr, "HITLER", 470, 150, 170, col=YEL)
KP.big(fr, "DECLARED WAR", 470, 320, fit("DECLARED WAR", 150, 860), col=YEL)
KP.big(fr, "ON AMERICA.", 470, 480, fit("ON AMERICA.", 150, 860), col=YEL)
KP.pill(fr, "NOT THE OTHER", 470, 680, C.RED, 84, rot=-3)
KP.pill(fr, "WAY AROUND.", 470, 830, C.RED, 84, rot=-3)
made.append(save(fr, "K1_left_text"))

sh = [Image.open(p).convert("RGB").resize((960, 540)) for p in made]
S = Image.new("RGB", (960 * len(sh) + 20 * (len(sh) - 1), 540), (30, 30, 36))
for i, im in enumerate(sh): S.paste(im, (i * 980, 0))
S.save(os.path.join(OUT, "kapak_secenekleri.jpg"), quality=90); print(made)
