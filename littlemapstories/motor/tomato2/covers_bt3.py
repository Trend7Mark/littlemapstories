"""Bir Tawil v3 covers: in-video frames (pick in YouTube/Instagram) and designed covers (uploaded), same map style."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_bt3 as R
from PIL import Image, ImageDraw
M, W, H = R.M, R.W, R.H
OUT = os.path.join(R.B.BT, "out", "kapaklar_v3"); os.makedirs(OUT, exist_ok=True)
INK = M.INK

def big(fr, text, y, size, col=(255, 250, 238)):
    ImageDraw.Draw(fr).text((W / 2, y), text, font=M.nunito(size), fill=col, anchor="mm", stroke_width=max(8, size // 9), stroke_fill=INK)
def pill(fr, text, y, bg, size=78, fg=(255, 255, 255), rot=0):
    f = M.nunito(size); tw = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(text, font=f)
    im = Image.new("RGBA", (int(tw + 90), int(size * 1.7)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, im.width - 8, im.height - 8), 26, fill=bg + (255,), outline=INK + (255,), width=8)
    d.text((im.width / 2, im.height / 2 + 2), text, font=f, fill=fg, anchor="mm")
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    fr.alpha_composite(im, (int(W / 2 - im.width / 2), int(y - im.height / 2)))
def save(fr, name):
    fr = fr.convert("RGB"); fr.save(os.path.join(OUT, name + "_1080x1920.png"))
    fr.crop((0, 240, 1080, 1680)).save(os.path.join(OUT, name + "_grid_3x4.png"))

WT = R.WT
# ---- in-video frames (exactly what is in the video)
INV = {"ic1_hook_NO": 4.6, "ic2_thats_yours": WT("yours") + 0.4, "ic3_crown": WT("crowned") + 0.8, "ic4_line_fight": WT("Egyptian", 2) + 0.6, "ic5_any_takers": WT("takers", 2) + 0.9}
for n, t in ([] if os.environ.get("SKIPIC") else INV.items()):
    R.frame(t).save(os.path.join(OUT, f"{n}_{t:05.1f}s.png"))

# ---- designed covers
fr = R.scene(WT("yours") + 0.4)
pill(fr, "FREE LAND", 330, (240, 190, 50), 96, INK, rot=-3); big(fr, "NOBODY WANTS IT", 500, 104)
save(fr, "kapakD_thats_yours")

fr = R.scene(WT("crowned") + 0.8)
big(fr, "2 LINES", 330, 120); pill(fr, "0 OWNERS", 500, (214, 60, 50), 100, rot=3)
save(fr, "kapakE_0_owners")

fr = R.scene(4.6)
big(fr, "WHY DOES NO", 1420, 104); big(fr, "COUNTRY WANT THIS?", 1550, 86, (255, 214, 72))
save(fr, "kapakF_why")

fr = R.scene(WT("Egyptian", 2) + 0.6)
pill(fr, "EGYPT vs SUDAN", 680, (60, 110, 190), 84); big(fr, "2 MAPS. 1 TRAP.", 830, 96, (255, 214, 72))
save(fr, "kapakG_vs")

# overview sheet
ims = sorted(f for f in os.listdir(OUT) if f.endswith("_1080x1920.png") or f.startswith("ic"))
ims = [f for f in ims if not f.endswith("grid_3x4.png")]
th = [Image.open(os.path.join(OUT, f)).convert("RGB").resize((270, 480)) for f in ims]
sh = Image.new("RGB", (270 * len(th) + 10 * (len(th) - 1), 530), (30, 30, 36)); d = ImageDraw.Draw(sh)
for i, (im, f) in enumerate(zip(th, ims)):
    sh.paste(im, (i * 280, 0)); d.text((i * 280 + 135, 505), f.split("_")[0].upper(), font=M.nunito(28), fill=(255, 255, 255), anchor="mm")
sh.save(os.path.join(OUT, "kapak_secenekleri_v3.jpg"), quality=90); print(ims)
