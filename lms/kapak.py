"""Cover helpers (same map + characters as the video, but louder): spotlight, red ring, arrows, pills, bursts.

Rules that worked (Bir Tawil, chosen cover = C3):
- a close, fixed camera on the subject (C.hold), characters big (400-700 px), max 2 short text blocks;
- strongest idea: contrast ("EVERYONE WANTS THIS" vs "NOBODY WANTS THIS") with red rings + arrow;
- text inside y 240-1680 (Instagram 3:4 grid crop) and never over a face; place labels redrawn after rings.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from . import core as C
W, H, INK, RED, F = C.W, C.H, C.INK, C.RED, C.nunito

def spr(fr, name, x, foot, h, flip=False, shadow=True):
    im = C.spr(name)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    C.sprite_at(fr, im, x, foot, h, shadow=shadow)
def big(fr, text, x, y, size, col=(255, 250, 238), sw=None):
    ImageDraw.Draw(fr).text((x, y), text, font=F(size), fill=col, anchor="mm", stroke_width=sw or max(10, size // 8), stroke_fill=INK)
def pill(fr, text, x, y, bg, size, fg=(255, 255, 255), rot=0):
    tw = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(text, font=F(size))
    im = Image.new("RGBA", (int(tw + 100), int(size * 1.75)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 16, im.width - 4, im.height - 2), 30, fill=INK + (255,))
    d.rounded_rectangle((4, 4, im.width - 12, im.height - 14), 30, fill=bg + (255,), outline=INK + (255,), width=8)
    d.text((im.width / 2 - 4, im.height / 2 - 4), text, font=F(size), fill=fg, anchor="mm")
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    fr.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
def burst(fr, x, y, text, size=70, col=C.YEL, rot=0):
    f = F(size); tw = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(text, font=f)
    r1, r2, n = tw / 2 + 70, tw / 2 + 25, 14
    im = Image.new("RGBA", (int(2 * r1 + 40), int(1.3 * r1 + 40)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy = im.width / 2, im.height / 2
    P = [(cx + (r1 if i % 2 == 0 else r2) * math.cos(math.pi * i / n), cy + (r1 if i % 2 == 0 else r2) * 0.6 * math.sin(math.pi * i / n)) for i in range(2 * n)]
    d.polygon(P, fill=col + (255,), outline=INK + (255,), width=8); d.text((cx, cy + 2), text, font=f, fill=INK, anchor="mm")
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    fr.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
def glow_shape(fr, P, center, cx, cy, s, col=(244, 200, 80)):
    """bright hatched copy of a lon/lat polygon at screen (cx, cy) with a soft glow"""
    Q = (np.array(P) - np.array(center)) * np.array([1, -1]) * s; Q = [(cx + p[0], cy + p[1]) for p in Q]
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).polygon(Q, fill=(255, 240, 150, 200)); fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon(Q, fill=col + (255,))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(Q, fill=255); st = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(st)
    for x in range(-H, W, 34): ds.line((x, H, x + H, 0), fill=(214, 160, 50, 255), width=9)
    lay.alpha_composite(Image.composite(st, Image.new("RGBA", (W, H), (0, 0, 0, 0)), m))
    fr.alpha_composite(lay); ImageDraw.Draw(fr).line(Q + [Q[0]], fill=INK + (255,), width=10, joint="curve")
def spotlight(fr, cx, cy, r, a=130):
    m = Image.new("L", (W, H), a); ImageDraw.Draw(m).ellipse((cx - r, cy - r * 0.8, cx + r, cy + r * 0.8), fill=0)
    m = m.filter(ImageFilter.GaussianBlur(60)); dk = Image.new("RGBA", (W, H), (28, 22, 34, 255)); dk.putalpha(m); fr.alpha_composite(dk)
def ring(fr, cx, cy, rx, ry, w=18):
    d = ImageDraw.Draw(fr)
    for col, ww in ((INK, w + 12), (RED, w)):
        P = [(cx + rx * (1 + 0.04 * math.sin(5 * a)) * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(-0.3, 2 * math.pi + 0.35, 140)]
        d.line(P, fill=col + (255,), width=ww, joint="curve")
def arrow(fr, x0, y0, x1, y1, w=26, col=RED):
    d = ImageDraw.Draw(fr); a = math.atan2(y1 - y0, x1 - x0); L = 70
    hx, hy = x1 - L * math.cos(a), y1 - L * math.sin(a)
    d.line((x0, y0, hx, hy), fill=INK + (255,), width=w + 14); d.polygon([(x1, y1), (hx + 50 * math.sin(a), hy - 50 * math.cos(a)), (hx - 50 * math.sin(a), hy + 50 * math.cos(a))], fill=INK + (255,))
    d.line((x0, y0, hx, hy), fill=col + (255,), width=w)
    d.polygon([(x1 - 9 * math.cos(a), y1 - 9 * math.sin(a)), (hx + 38 * math.sin(a), hy - 38 * math.cos(a)), (hx - 38 * math.sin(a), hy + 38 * math.cos(a))], fill=col + (255,))
def save(fr, path_noext):
    """writes <path>_1080x1920.png (YouTube/Reels) and <path>_grid_3x4.png (Instagram grid)"""
    fr = fr.convert("RGB"); fr.save(path_noext + "_1080x1920.png"); fr.crop((0, 240, 1080, 1680)).save(path_noext + "_grid_3x4.png")
    return path_noext + "_1080x1920.png"
def compare_sheet(paths, out, w=360):
    ims = [Image.open(p).convert("RGB").resize((w, int(w * H / W))) for p in paths]
    sh = Image.new("RGB", ((w + 10) * len(ims) - 10, int(w * H / W) + 50), (30, 30, 36)); d = ImageDraw.Draw(sh)
    for i, (im, p) in enumerate(zip(ims, paths)):
        sh.paste(im, (i * (w + 10), 0)); d.text((i * (w + 10) + w / 2, int(w * H / W) + 25), p.split("/")[-1].split("_")[0], font=F(32), fill=(255, 255, 255), anchor="mm")
    sh.save(out, quality=90); return out

# ---- Thumbnail Prompt Studio techniques (Ozan Sihay, CC BY 4.0), drawn with our own characters
def behind(fr, text, x, y, size, col=C.YEL):
    """T1: giant word drawn BEFORE the characters, so heads overlap its lower edge (call before spr())"""
    big(fr, text, x, y, size, col=col, sw=max(14, size // 7))
def extrude(fr, text, x, y, size, face=(255, 252, 240), edge=(214, 164, 52), depth=22):
    """T2: extruded 3D numerals: hard shadow, gold sides, white face with a thin gold bevel"""
    f = F(size); d = ImageDraw.Draw(fr)
    d.text((x + depth + 14, y + depth + 18), text, font=f, fill=(30, 22, 26, 150), anchor="mm")
    for k in range(depth, 0, -2): d.text((x + k, y + k), text, font=f, fill=edge, anchor="mm", stroke_width=6, stroke_fill=INK)
    d.text((x, y), text, font=f, fill=face, anchor="mm", stroke_width=6, stroke_fill=edge)
def ribbon(fr, text, x, y, size, bg=RED, rot=-4):
    """small red ribbon label tag (goes with a number)"""
    f = F(size); tw = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(text, font=f); w, h = int(tw + 110), int(size * 1.6)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); n = 28
    P = [(0, 0), (w, 0), (w - n, h / 2), (w, h), (0, h), (n, h / 2)]; d.polygon(P, fill=bg + (255,), outline=INK + (255,), width=7)
    d.text((w / 2, h / 2), text, font=f, fill=(255, 255, 255), anchor="mm")
    im = im.rotate(rot, expand=True, resample=Image.BICUBIC); fr.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
