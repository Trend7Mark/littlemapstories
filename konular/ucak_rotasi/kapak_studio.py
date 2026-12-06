"""N1 covers, Thumbnail Prompt Studio method (Ozan Sihay, CC BY 4.0): each cover tests a different trigger,
built with the video's own characters and shapes, each on its own background. The text does not repeat the title
("Why Planes Don't Fly Straight").
  A curiosity   "WRONG WAY?"    the route map: dashed straight line vs the red curve, the curve ringed
  B number      "2,000 KM"      blue sky with clouds, the side-view plane ("almost two thousand kilometres" in the video)
  C mechanism   "STRING TRICK"  night, a spotlit globe with the red string, the kid
  D twist       "YOUR MAP LIES" paper, a flat strip map: the straight line crossed out, the curve ticked
  E no text                     yellow rays, a big plane on a curved red trail, the pilot
python kapak_studio.py  -> out/kapak_studio/<X>_*_1080x1920.png + _grid_3x4.png, kapak_secenekleri.jpg, teslim/"""
import os, sys, math, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
_argv = sys.argv; sys.argv = sys.argv[:1]; sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import story as ST
sys.argv = _argv
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import lms.core as C, lms.kapak as KP
W = C.W / 2
OUT = os.path.join(HERE, "out", "kapak_studio"); os.makedirs(OUT, exist_ok=True)
made = []
def out(fr, name): made.append(KP.save(C.atmos(fr, 0.0), os.path.join(OUT, name)))

def clouds(fr, pts):
    lay = Image.new("RGBA", fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x, y, s in pts:
        for dx, dy, r in ((-0.9, 0.15, 0.55), (-0.35, -0.2, 0.75), (0.35, -0.05, 0.65), (0.9, 0.2, 0.5), (0, 0.25, 0.7)):
            d.ellipse((x + dx * s - r * s, y + dy * s - r * s * 0.8, x + dx * s + r * s, y + dy * s + r * s * 0.8), fill=(255, 255, 255, 235))
    fr.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)))
def plane_on(fr, P, x, y, h, ang):
    im = C.spr("icon_plane_top"); im = im.resize((int(h * im.width / im.height), h), Image.BICUBIC).rotate(ang, expand=True, resample=Image.BICUBIC)
    C.paste(fr, im, x - im.width / 2, y - im.height / 2)
def arc_pts(x0, y0, x1, y1, lift, n=80):
    return [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - lift * math.sin(math.pi * u)) for u in np.linspace(0, 1, n)]
def trail(fr, Q, col=(214, 48, 40), w=16, dash=False):
    d = ImageDraw.Draw(fr)
    if dash:
        for i in range(0, len(Q) - 2, 4): d.line(Q[i:i + 3], fill=col + (255,), width=w)
    else:
        d.line(Q, fill=(255, 250, 236, 255), width=w + 10, joint="curve"); d.line(Q, fill=col + (255,), width=w, joint="curve")

# A: curiosity on the route map
C.hold(-147.0, 58.0, 150.0); fr = C.base(0.0); cam = C.NOW["cam"]; ST.polar(fr, cam)
C.path_line(fr, cam, ST.RH, ST.RH_COL, w=12, dash=True); C.path_line(fr, cam, ST.GC, ST.GC_COL, w=14)
for p in (ST.NY, ST.TK): C.dot(fr, *C.scr(cam, *p), 18)
x, y = C.scr(cam, -146, 69.8); KP.ring(fr, x, y + 10, 190, 110); KP.arrow(fr, x + 330, y - 230, x + 170, y - 70)
xp, yp = C.scr(cam, *ST.along(ST.GC, 0.62)); plane_on(fr, None, xp, yp, 150, 160)
KP.big(fr, "WRONG", W, 330, 210, col=C.YEL); KP.big(fr, "WAY?", W, 540, 230)
KP.spr(fr, "pass_shock", 760, 1560, 560, flip=True); KP.spr(fr, "pilot_shrug", 290, 1560, 540)
out(fr, "A_wrong_way")

# B: the number, in the sky
fr = KP.bg_gradient((70, 150, 230), (190, 226, 250), glow=(255, 250, 220), glow_xy=(820, 300), glow_r=420)
clouds(fr, [(180, 900, 140), (880, 1180, 170), (300, 1500, 190), (860, 620, 110)])
KP.extrude(fr, "2,000", W, 420, 300); KP.big(fr, "KM", W, 650, 170, col=C.YEL); KP.ribbon(fr, "SHORTER!", W + 180, 230, 66, rot=4)
C.sprite_at(fr, C.spr("icon_plane_side"), 640, 1090, 330, shadow=False)
KP.spr(fr, "pass_shock", 270, 1560, 540); KP.spr(fr, "pilot_thumbs", 800, 1560, 520)
out(fr, "B_2000_km")

# C: mechanism, a spotlit globe at night with the string pulled tight
fr = KP.bg_gradient((16, 22, 50), (42, 36, 76), glow=(90, 96, 150), glow_xy=(W, 1000), glow_r=720)
ST.globe(fr, W + 40, 1010, 360, -150, 52, string=1.0)
KP.big(fr, "STRING", W, 330, 200, col=C.YEL); KP.big(fr, "TRICK", W, 540, 220, col=(255, 70, 90))
KP.spr(fr, "kid_point", 220, 1580, 560)
out(fr, "C_string_trick")

# D: the twist on paper: a flat strip map, the straight line crossed out, the curve ticked
fr = KP.bg_paper()
d = ImageDraw.Draw(fr); d.rounded_rectangle((70, 780, 1010, 1180), 26, fill=(120, 176, 200, 255), outline=C.INK + (255,), width=8)
for xx, yy, rx, ry in ((870, 1030, 120, 120), (180, 1050, 70, 90), (560, 870, 260, 60)): d.ellipse((xx - rx, yy - ry, xx + rx, yy + ry), fill=(226, 212, 178, 255))
x0, y0, x1, y1 = 900, 1060, 180, 1080
trail(fr, [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u) for u in np.linspace(0, 1, 80)], col=(60, 70, 96), w=12, dash=True)
trail(fr, arc_pts(x0, y0, x1, y1, 220), w=16)
for p in ((x0, y0), (x1, y1)): C.dot(fr, *p, 18)
C.red_x(fr, 540, 1070, 1.0, 60)
KP.big(fr, "YOUR MAP", W, 330, 170, col=C.YEL); KP.big(fr, "LIES", W, 540, 260, col=(255, 70, 90))
KP.spr(fr, "kid_smug", 260, 1600, 520); KP.spr(fr, "pass_scratch", 790, 1600, 520)
out(fr, "D_map_lies")

# E: no text, yellow poster: the plane on its curve
fr = KP.bg_gradient((255, 214, 72), (250, 176, 40)); KP.bg_rays(fr, W, 900, (255, 246, 200), a=90)
Q = arc_pts(960, 1020, 120, 1020, 520); trail(fr, [(960 - 840 * u, 1040) for u in np.linspace(0, 1, 80)], col=(60, 70, 96), w=14, dash=True); trail(fr, Q, w=20)
for p in ((960, 1040), (120, 1040)): C.dot(fr, *p, 22)
plane_on(fr, None, 540, 500, 300, 180)
KP.spr(fr, "pilot_thumbs", 540, 1580, 560)
out(fr, "E_no_text")

labels = ["A Merak", "B Rakam", "C Mekanizma", "D Ters kose", "E Yazisiz"]
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg"), w=300))
subprocess.run([sys.executable, os.path.join(ROOT, "araclar", "thumbnail_sheet.py"), *made, "--labels", *labels,
                "--shorts", "--safe", "--out", os.path.join(OUT, "teslim")], check=True)
