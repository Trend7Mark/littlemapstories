"""N7 covers, Thumbnail Prompt Studio method: each cover tests a different trigger, built with the video's own
characters and map, each on its own background. The text does not repeat the title ("The Sea That Is Actually a Lake").
  A curiosity   "WHERE'S THE EXIT?"  the map: the Caspian ringed by land, the geographer confused
  B number      "0 WAYS OUT"         night-blue gradient, the Caspian shape, red X on both arrows, the captain shocked
  C mechanism   "THE ONLY EXIT: UP"  sunburst, the sun and steam rising off the Caspian
  D twist       "FAKE SEA!"          the map: the Caspian with the red LAKE stamp, the geographer smug
  E no text                          the five shore countries in colour, the judge with his gavel
python kapak_studio.py  -> out/kapak_studio/<X>_*_1080x1920.png + _grid_3x4.png, kapak_secenekleri.jpg, teslim/"""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
_argv = sys.argv; sys.argv = sys.argv[:1]; sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import story as ST
sys.argv = _argv
import lms.core as C, lms.kapak as KP
W = C.W / 2
OUT = os.path.join(HERE, "out", "kapak_studio"); os.makedirs(OUT, exist_ok=True)
made = []
def out(fr, name): made.append(KP.save(C.atmos(fr, 0.0), os.path.join(OUT, name)))
def mapview(lon, lat, span):
    C.hold(lon, lat, span); return C.base(0.0), C.NOW["cam"]

# A: curiosity, water with land all around
fr, cam = mapview(50.5, 40.6, 17.0)
ST.caspian(fr, cam, 0.92, 1.0)
KP.big(fr, "WHERE'S", W, 300, 170, col=C.YEL); KP.big(fr, "THE EXIT?", W, 480, 160)
KP.spr(fr, "geo_confused", 240, 1600, 500); KP.spr(fr, "capt_scope", 830, 1600, 500, flip=True)
out(fr, "A_wheres_the_exit")

# B: the number, no way out
mapview(50.5, 40.6, 17.0)
fr = KP.bg_gradient((40, 60, 120), (14, 24, 64), glow=(80, 140, 220), glow_xy=(W, 1000), glow_r=700)
C.hold(50.5, 39.0, 22.0); cam = C.NOW["cam"]
ST.caspian(fr, cam, 1.0, 0.8)
for a, b in (((47.4, 43.0), (43.0, 42.6)), ((51.0, 37.4), (51.6, 34.6))):
    p, q = C.scr(cam, *a), C.scr(cam, *b); ST.arrow(fr, p, q, (120, 200, 255), 1.0, w=22, head=54)
    C.red_x(fr, p[0] * 0.5 + q[0] * 0.5, p[1] * 0.5 + q[1] * 0.5, 1.0, 70)
KP.extrude(fr, "0", W, 330, 280, face=(255, 226, 120), edge=(200, 120, 40)); KP.big(fr, "WAYS OUT", W, 540, 130)
KP.spr(fr, "capt_shock", 840, 1640, 460, flip=True)
out(fr, "B_zero_ways_out")

# C: mechanism, the only exit is up
fr = KP.bg_gradient((250, 214, 120), (232, 150, 80)); KP.bg_rays(fr, W, 700, (255, 250, 230), a=60)
C.hold(50.5, 40.0, 26.0); cam = C.NOW["cam"]
ST.caspian(fr, cam, 1.0, 0.6)
KP.spr(fr, "icon_sun", 830, 760, 260, shadow=False)
for x, y in ((470, 1000), (600, 860), (520, 720)): KP.spr(fr, "icon_steam", x, y, 190, shadow=False)
KP.big(fr, "THE ONLY", W, 260, 140, col=C.YEL); KP.big(fr, "EXIT: UP", W, 420, 160)
KP.spr(fr, "geo_thumbs", 230, 1600, 480)
out(fr, "C_only_exit_up")

# D: the twist, a fake sea
fr, cam = mapview(50.5, 40.6, 17.0)
ST.caspian(fr, cam, 0.92, 0.0)
x, y = C.scr(cam, 50.6, 42.0); C.stamp(fr, "LAKE", 2.0, x=x - 50, y=y + 130, size=130)
KP.big(fr, "FAKE", W, 300, 200, col=C.YEL); KP.big(fr, "SEA!", W, 510, 210)
KP.spr(fr, "geo_smug", 240, 1600, 500); KP.spr(fr, "capt_shock", 830, 1600, 500, flip=True)
out(fr, "D_fake_sea")

# E: no text, five countries around one water
fr, cam = mapview(51.0, 40.0, 19.0)
for n, p, col in ST.NAMES: C.fill(fr, cam, ST.CO[n], col, 0.6)
ST.caspian(fr, cam, 0.95, 0.0)
KP.spr(fr, "judge_gavel", 820, 1600, 520, flip=True); KP.spr(fr, "geo_confused", 240, 1600, 480)
out(fr, "E_no_text")

labels = ["A Merak", "B Rakam", "C Mekanizma", "D Ters kose", "E Yazisiz"]
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg"), w=300))
subprocess.run([sys.executable, os.path.join(ROOT, "araclar", "thumbnail_sheet.py"), *made, "--labels", *labels,
                "--shorts", "--safe", "--out", os.path.join(OUT, "teslim")], check=True)
