"""Five cover options for the tomato short (1080x1920 + 3:4 grid preview)."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_map as M
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
W, H = 1080, 1920; INK = M.INK
OUTD = os.path.join(HERE, "out", "kapaklar"); os.makedirs(OUTD, exist_ok=True)
YEL, RED, GRN, CRM = (255, 214, 72), (226, 72, 56), (120, 190, 90), (255, 250, 240)

def bg(name, dark=0.0, blur=0):
    im = Image.open(os.path.join(M.BG, name + ".png")).convert("RGB").resize((W, H), Image.LANCZOS)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    if dark: im = ImageEnhance.Brightness(im).enhance(1 - dark)
    return im.convert("RGBA")

def sprite(fr, name, cx, foot, h, rot=0, shadow=True, flip=False):
    img = M.spr(name); w = h * img.width / img.height
    im = img.resize((int(w), int(h)), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if shadow:
        sh = M._shadow(int(w * 0.8) // 2 * 2, 0.15, 110); M.paste(fr, sh, cx - sh.width / 2, foot - sh.height / 2)
    M.paste(fr, im, cx - im.width / 2, foot - im.height)

def glow(fr, cx, cy, r, col=(255, 240, 200), a=200):
    pd = int(r * 0.6); g = Image.new("RGBA", (2 * r + 2 * pd, 2 * r + 2 * pd), col + (0,))
    ImageDraw.Draw(g).ellipse((pd, pd, pd + 2 * r, pd + 2 * r), fill=col + (a,))
    M.paste(fr, g.filter(ImageFilter.GaussianBlur(r * 0.35)), cx - g.width / 2, cy - g.height / 2)

def text_line(fr, y, parts, size, rot=0):
    """parts: list of (text, style) where style in plain/yellow/red/green box or 'note'."""
    f = M.nunito(size); d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    pad = int(size * 0.28); gap = int(size * 0.22)
    ws = [d0.textlength(t, font=(M.caveat(int(size * 1.15)) if s == "note" else f)) + (2 * pad if s in ("y", "r", "g", "b") else 0) for t, s in parts]
    tot = sum(ws) + gap * (len(parts) - 1)
    while tot > W * 0.92 and size > 30:
        return text_line(fr, y, parts, size - 6, rot)
    hh = int(size * 1.45)
    im = Image.new("RGBA", (int(tot + 60), hh + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 30
    for (t, s), w in zip(parts, ws):
        if s in ("y", "r", "g", "b"):
            col = {"y": YEL, "r": RED, "g": GRN, "b": (70, 120, 205)}[s]
            d.rounded_rectangle((x, 30, x + w, 30 + hh), int(size * 0.3), fill=col + (255,), outline=INK + (255,), width=max(5, size // 14))
            d.text((x + w / 2, 30 + hh / 2 + 2), t, font=f, fill=(40, 28, 24, 255) if s == "y" else CRM + (255,), anchor="mm")
        elif s == "note":
            d.text((x + w / 2, 30 + hh / 2), t, font=M.caveat(int(size * 1.15)), fill=RED + (255,), anchor="mm", stroke_width=max(6, size // 10), stroke_fill=CRM + (255,))
        else:
            d.text((x + w / 2, 30 + hh / 2), t, font=f, fill=CRM + (255,), anchor="mm", stroke_width=max(8, size // 9), stroke_fill=INK + (255,))
        x += w + gap
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    M.paste(fr, im, W / 2 - im.width / 2, y - im.height / 2)

def topshade(fr, h=760, a=150):
    g = Image.new("L", (1, h)); [g.putpixel((0, i), int(a * (1 - i / h) ** 1.4)) for i in range(h)]
    sh = Image.new("RGBA", (W, h), (30, 22, 30, 0)); sh.putalpha(g.resize((W, h))); fr.alpha_composite(sh, (0, 0))

def save(fr, name):
    fr = fr.convert("RGB"); fr.save(os.path.join(OUTD, name + "_1080x1920.png"))
    fr.crop((0, 240, W, 1680)).save(os.path.join(OUTD, name + "_grid_3x4.png")); return fr

def c1():  # scared noble + giant tomato
    fr = bg("bg_english_garden"); topshade(fr)
    glow(fr, 760, 1360, 330, (255, 90, 60), 120)
    sprite(fr, "collector_surprised", 360, 1690, 940)
    sprite(fr, "item_tomato", 790, 1700, 520, rot=-8)
    text_line(fr, 330, [("TOMATOES", "plain")], 150, rot=-2)
    text_line(fr, 500, [("were", "plain"), ("POISON", "r"), ("?!", "plain")], 130, rot=-2)
    text_line(fr, 680, [("“rank & stinking”", "note")], 80, rot=4)
    return save(fr, "kapak1_korkmus_soylu")

def c2():  # flat map card + three characters
    import mapbuild as MB
    fr = bg("bg_mexican_garden", dark=0.25, blur=8)
    lon0, lon1, latT = -110.0, 24.0, 61.0
    x0 = (lon0 - MB.GLON0) * MB.GK; x1 = (lon1 - MB.GLON0) * MB.GK; y0 = (MB.GMTOP - M.R.merc(latT)) * MB.GK
    cw, ch = 1000, 560; y1 = y0 + (x1 - x0) * ch / cw
    mp = M.GMAP.crop((int(x0), int(y0), int(x1), int(y1))).resize((cw, ch), Image.LANCZOS).convert("RGBA")
    d = ImageDraw.Draw(mp)
    def P(lon, lat): return ((lon - lon0) / (lon1 - lon0) * cw, ((MB.GMTOP - M.R.merc(lat)) * MB.GK - y0) / (y1 - y0) * ch)
    pts = [P(*q) for q in [(-96, 19.2), (-80, 26), (-55, 31), (-30, 35), (-8, 37), (-3, 45), (-1.5, 51.5), (6, 46), (14, 41)]]
    path = M.bez([(-96, 19.2), (-75, 27), (-50, 32), (-25, 36), (-8, 37), (-4, 45), (-1.5, 51.5), (6, 46), (14, 41)], 240)
    import mapbuild as _mb
    pp = [((u / _mb.K + _mb.LON0 - lon0) / (lon1 - lon0) * cw, ((v / _mb.K - _mb.MTOP + MB.GMTOP) * MB.GK - y0) / (y1 - y0) * ch) for u, v in path]
    for i in range(0, len(pp) - 1, 2): d.line((*pp[i], *pp[i + 1]), fill=(255, 252, 240, 255), width=7)
    for lon, lat in [(-96, 19.2), (-1.5, 51.5), (14.2, 40.9)]:
        x, y = P(lon, lat); d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=RED + (255,), outline=INK + (255,), width=4)
    sh = M.spr("item_ship"); s_ = sh.resize((150, int(150 * sh.height / sh.width)), Image.LANCZOS); x, y = P(-48, 33); mp.alpha_composite(s_, (int(x - 75), int(y - s_.height + 10)))
    m = Image.new("L", (cw, ch), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, cw - 1, ch - 1), 34, fill=255)
    card = Image.new("RGBA", (cw + 24, ch + 24), (0, 0, 0, 0)); ImageDraw.Draw(card).rounded_rectangle((0, 0, cw + 23, ch + 23), 44, fill=(252, 246, 232, 255), outline=INK + (255,), width=6)
    card.paste(mp, (12, 12), m); card = card.rotate(-2, expand=True, resample=Image.BICUBIC)
    M.paste(fr, card, W / 2 - card.width / 2, 640)
    sprite(fr, "grower_holding_tomato", 200, 1720, 560)
    sprite(fr, "collector_surprised", 540, 1740, 600)
    sprite(fr, "cook_happy", 880, 1720, 560)
    topshade(fr, 640, 120)
    text_line(fr, 230, [("How a", "plain"), ("POISON", "r")], 120, rot=-2)
    text_line(fr, 390, [("fruit took over", "plain")], 112, rot=-2)
    text_line(fr, 545, [("THE WORLD", "y")], 120, rot=-2)
    return save(fr, "kapak2_harita_yolculuk")

def c3():  # belladonna vs tomato
    fr = bg("bg_english_garden", dark=0.35, blur=6)
    glow(fr, 300, 1150, 300, (200, 40, 60), 150); glow(fr, 790, 1150, 300, (255, 220, 120), 170)
    sprite(fr, "item_belladonna", 290, 1450, 560, shadow=False)
    sprite(fr, "item_tomato", 790, 1400, 440, shadow=False)
    text_line(fr, 1150, [("VS", "y")], 120)
    text_line(fr, 1560, [("DEADLY", "r"), ("", "plain"), ("DINNER", "g")], 96)
    text_line(fr, 330, [("Europe was", "plain")], 110, rot=-2)
    text_line(fr, 490, [("AFRAID", "r"), ("of this", "plain")], 125, rot=-2)
    text_line(fr, 640, [("for 200 years", "plain")], 92, rot=-2)
    return save(fr, "kapak3_belladonna_vs_domates")

def c4():  # 1597 book
    fr = bg("bg_english_garden"); topshade(fr, 800, 170)
    sprite(fr, "collector_reading", 540, 1720, 920)
    text_line(fr, 300, [("1597:", "y"), ("England said", "plain")], 104, rot=-2)
    text_line(fr, 470, [("TOMATOES", "plain")], 140, rot=-2)
    text_line(fr, 630, [("are", "plain"), ("POISON", "r")], 120, rot=-2)
    text_line(fr, 1590, [("“rank & stinking!”", "note")], 90, rot=-5)
    return save(fr, "kapak4_1597_kitap")

def c5():  # poison to pizza
    fr = bg("bg_naples_bakehouse"); topshade(fr, 760, 160)
    sprite(fr, "cook_happy", 330, 1700, 960)
    glow(fr, 800, 1400, 240, (255, 230, 170), 150)
    sprite(fr, "item_pizza", 790, 1720, 300)
    sprite(fr, "item_tomato", 860, 1420, 260, rot=8)
    text_line(fr, 320, [("From", "plain"), ("POISON", "r")], 136, rot=-2)
    text_line(fr, 490, [("to", "plain"), ("PIZZA", "y")], 150, rot=-2)
    text_line(fr, 660, [("the tomato's crazy trip", "note")], 78, rot=-3)
    return save(fr, "kapak5_zehirden_pizzaya")

if __name__ == "__main__":
    ims = [c1(), c2(), c3(), c4(), c5()]
    S = Image.new("RGB", (5 * 360 + 6 * 20, 640 + 40 + 60), (40, 34, 40)); d = ImageDraw.Draw(S)
    for i, im in enumerate(ims):
        S.paste(im.resize((360, 640), Image.LANCZOS), (20 + i * 380, 20))
        d.text((20 + i * 380 + 180, 700), f"{i + 1}", font=M.nunito(44), fill=(255, 214, 72), anchor="mm")
    S.save(os.path.join(OUTD, "kapak_secenekleri.jpg"), quality=90)
    print("ok")
