"""Export a story for the Remotion version (remotion/): flat map plates, country shapes, camera keys, words, audio.

python canli_harita/araclar/disa_aktar.py konular/surinam
-> canli_harita/remotion/public/<name>/  plates/*.jpg, sprites/*.png, faces/*.png, audio.wav, data.json

The map ground is drawn by the same engine (lms/vecmap.py) as the Python videos, but flat (camera looking straight
down), at a fixed resolution per plate. Remotion draws each plate through the tilted camera with WebGL (Ground.tsx),
so the ground looks the same while everything on top (fills, faces, sprites, text) is drawn by React.
"""
import os, sys, json, math, shutil, subprocess, importlib.util
import shapely
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # canli_harita/
ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT)                       # the repo (lms/, yuzler/, fonts/)
RM = os.path.join(HERE, "remotion")
from PIL import Image

story_dir = os.path.abspath(sys.argv[1]); name = os.path.basename(story_dir)
OUT = os.path.join(RM, "public", name); os.makedirs(os.path.join(OUT, "plates"), exist_ok=True)

# ---- load the story module (sets up map, words, camera keys)
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location("story", os.path.join(story_dir, "story.py")); T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
import lms.core as C

PLATES = {   # name: (lon0, lon1, lat_top, lat_bot, px per degree)
    "surinam": [("world", -112.0, 42.0, 78.0, -58.0, 24), ("guiana", -78.0, -38.0, 18.0, -24.0, 110),
                ("europe", -12.0, 16.0, 60.0, 42.0, 110), ("nyc", -81.0, -65.0, 47.0, 33.0, 160)],
    "kablo": [("world", -125.0, 45.0, 80.0, -20.0, 24), ("ocean", -66.0, 0.0, 62.0, 36.0, 60),
              ("ireland", -18.0, 2.0, 59.0, 45.0, 110), ("newf", -64.0, -44.0, 55.0, 41.0, 110),
              ("nyc", -81.0, -65.0, 47.0, 33.0, 160)],
    # horizontal long-form; Asia and the western Pacific at lon - 360 (see konular/abd_savas/story.py)
    "abd_savas": [("world", -290.0, 45.0, 80.0, -45.0, 12), ("atl", -110.0, 20.0, 70.0, 10.0, 24),
                  ("pac", -235.0, -110.0, 58.0, 5.0, 18), ("asia", -290.0, -185.0, 52.0, -15.0, 32),
                  ("us", -130.0, -60.0, 52.0, 22.0, 40), ("eu", -15.0, 40.0, 66.0, 30.0, 70),
                  ("dc", -90.0, -68.0, 46.0, 32.0, 90), ("haw", -161.0, -154.0, 23.5, 18.5, 300),
                  ("oahu", -158.4, -157.5, 21.9, 21.15, 1400)],
    # from Spain and France down to a 200 m island: each plate is sharp for one step of the zoom
    "sulun_adasi": [("world", -14.0, 12.0, 52.0, 34.0, 24), ("iberia", -12.0, 10.0, 50.0, 36.0, 80),
                    ("bask", -2.6, -0.9, 43.75, 42.95, 1500), ("bidasoa", -1.95, -1.60, 43.50, 43.20, 5000),
                    ("rio", -1.83, -1.715, 43.40, 43.29, 18000), ("isle", -1.777, -1.754, 43.352, 43.333, 105000)],
}[name]

def plate(pname, lon0, lon1, lat_top, lat_bot, ppd):
    K = C.MAP["K"]; s = ppd / K                       # screen px per uv unit
    u0, u1 = (lon0 - C.MAP["LON0"]) * K, (lon1 - C.MAP["LON0"]) * K
    v0, v1 = (C.MAP["MTOP"] - C.mercs(lat_top)) * K, (C.MAP["MTOP"] - C.mercs(lat_bot)) * K
    Wp, Hp = int(round((u1 - u0) * s)), int(round((v1 - v0) * s))
    keep = (C.W, C.H, C.F, C.TILT)
    C.W, C.H, C.TILT = Wp, Hp, 0.0; C.F = (Hp / 2) / math.tan(C.FOV / 2)
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    lon_c = cu / K + C.MAP["LON0"]; my = C.MAP["MTOP"] - cv / K; lat_c = math.degrees(2 * math.atan(math.exp(math.radians(my))) - math.pi / 2)
    cam = C.Cam(lon_c, lat_c, (u1 - u0) / K)
    cam.tv = cv; cam.C[1] = cv                          # centre exactly on the plate (Cam adds nothing when TILT = 0)
    im = C.V.ground(cam)
    C.W, C.H, C.F, C.TILT = keep
    p = os.path.join(OUT, "plates", pname + ".jpg"); im.convert("RGB").save(p, quality=90)
    print(pname, Wp, Hp, flush=True)
    return dict(name=pname, src=f"{name}/plates/{pname}.jpg", u0=u0, v0=v0, s=s, w=Wp, h=Hp)

plates = [plate(*p) for p in PLATES]

# ---- country shapes for the colour overlays (lon/lat, simplified)
def rings(g, tol=0.01, min_area=0.002):
    g = g.simplify(tol, preserve_topology=True); out = []
    for p in getattr(g, "geoms", [g]):
        if p.geom_type == "Polygon" and p.area > min_area: out.append([[round(x, 3), round(y, 3)] for x, y in p.exterior.coords])
    return out
TOL = getattr(T, "GEOM_TOL", {})      # per shape (tolerance, min area) when the default would erase a small shape
def rings6(g, tol, min_area):
    """exteriors counter-clockwise and holes clockwise, so the SVG fill (nonzero) leaves the holes open (a river)"""
    from shapely.geometry.polygon import orient
    if tol: g = g.simplify(tol, preserve_topology=True)
    out = []
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.area <= min_area: continue
        p = orient(p, 1.0)
        out += [[[round(x, 6), round(y, 6)] for x, y in r.coords] for r in [p.exterior, *[h for h in p.interiors if abs(shapely.Polygon(h).area) > min_area]]]
    return out
geoms = {k: rings6(getattr(T, k), *TOL[k]) if k in TOL else rings(getattr(T, k))
         for k in getattr(T, "GEOMS", ("SR", "GY", "GF", "VE", "BR", "NL", "UK"))}

data = dict(
    W=C.W, H=C.H, fps=C.FPS, total=T.TOTAL, tilt=C.TILT, fov=C.FOV,
    map=dict(K=C.MAP["K"], LON0=C.MAP["LON0"], MTOP=C.MAP["MTOP"]),
    keys=[list(k) for k in C.KEYS], words=[list(w) for w in T.S.words], plates=plates, geoms=geoms)

# ---- sprites, faces, fonts, audio (the finished mix of the Python version: voice + music + sfx, -14 LUFS)
for sub, src in (("sprites", os.path.join(story_dir, "sprites")), ("faces", os.path.join(ROOT, "yuzler"))):
    os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    for f in os.listdir(src):
        if f.endswith(".png"): shutil.copy(os.path.join(src, f), os.path.join(OUT, sub, f))
# windmills: a static base and a blade layer that turns around the hub (sprite, hub x, hub y, blade radius)
MILLS = {"surinam": [("icon_new_amsterdam", 268, 103, 170)]}.get(name, [])
for sp, hx, hy, R in MILLS:
    subprocess.run([sys.executable, os.path.join(HERE, "araclar", "yeldegirmeni.py"), os.path.join(OUT, "sprites", sp + ".png"),
                    str(hx), str(hy), str(R), os.path.join(OUT, "sprites")], check=True)
data["mills"] = {sp: [hx, hy] for sp, hx, hy, R in MILLS}
fd = os.path.join(RM, "public", "fonts"); os.makedirs(fd, exist_ok=True)
for f in ("Nunito.ttf", "Caveat.ttf"): shutil.copy(os.path.join(ROOT, "fonts", f), fd)
data["sizes"] = {f[:-4]: list(Image.open(os.path.join(OUT, sub, f)).size) for sub in ("sprites", "faces") for f in os.listdir(os.path.join(OUT, sub))}
json.dump(data, open(os.path.join(OUT, "data.json"), "w"))
mp4 = os.path.join(story_dir, "out", name + ".mp4")        # the Python video, or just its audio mix (python story.py ses)
if not os.path.exists(mp4): mp4 = os.path.join(story_dir, "out", name + "_ses.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-vn", "-c:a", "pcm_s16le", os.path.join(OUT, "audio.wav")], check=True)
print("->", OUT)
