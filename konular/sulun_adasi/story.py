"""Pheasant Island: "The Island That Changes Country Every 6 Months". Living map (canli_harita).

The scene is drawn only in the Remotion version (canli_harita/remotion/src/sulun/Sulun.tsx). This file sets up the map
(Natural Earth, with OpenStreetMap land around the Bidasoa from veri/), the shapes, the places, the camera keys, the
word times and the sound effects, which that version reads.

veri/: osm.json (Overpass: coastline, the Bidasoa river polygon, the island), bidasoa_land.geojson (land in the box),
       fr_land / es_land (that land split along the river), faisans.geojson (the island, OSM inner ring of the river)

python story.py ses          -> out/sulun_adasi_ses.wav (voice + music + sfx, -14 LUFS) for the exporter
python story.py kare 4 30    -> quick stills (map, colours and camera only) + out/kareler.jpg
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from shapely.geometry import shape, box, LineString
from shapely.ops import polygonize, unary_union
import lms.core as C
from lms.core import fill

VERI = os.path.join(HERE, "veri")
def geo(n): return shape(json.load(open(os.path.join(VERI, n + ".geojson"))))
BOX = (-1.86, -1.68, 43.31, 43.41)                       # lon0, lon1, lat0, lat1 of the OSM land
LAND = geo("bidasoa_land")
C.setup_map(-22.0, 20.0, 64.0, 26.0, K=60.0, patches=[(BOX[0], BOX[1], BOX[2], BOX[3], LAND, "France")])
S = C.Story(HERE); WT = S.WT; TOTAL = S.total

# shapes: the two countries (Natural Earth far away, the OSM land around the river) and the island
_ne = C.V.countries(["Spain", "France"])
_bx = box(BOX[0], BOX[2], BOX[1], BOX[3])
ISLE = geo("faisans").simplify(0.000005)
# around the river the two countries come from OSM: the land in the box (veri/bidasoa_land), Natural Earth's land
# (unsimplified) out to a bigger box, split along OSM's France - España border (veri/border_osm.json, Overpass)
_big = box(-2.1, 43.05, -1.3, 43.55)
_bl = [LineString([(q["lon"], q["lat"]) for q in e["geometry"]]) for e in json.load(open(os.path.join(VERI, "border_osm.json")))["elements"]
       if "mar territorial" not in e["tags"].get("name", "")]
_faces = list(polygonize(unary_union(_bl + [_big.exterior])))
_land = (_ne["Spain"].union(_ne["France"]).intersection(_big).difference(_bx).union(LAND)).difference(ISLE.buffer(0.00002))
_es_face = unary_union([g for g in _faces if g.intersection(_ne["Spain"]).area > g.intersection(_ne["France"]).area])
ESB, FRB = _land.intersection(_es_face).buffer(0), _land.difference(_es_face).buffer(0)
ES = _ne["Spain"].simplify(0.01).difference(_big).union(ESB.simplify(0.00004)).buffer(0)
FR = _ne["France"].simplify(0.01).difference(_big).union(FRB.simplify(0.00004)).buffer(0)
# three.js up close: only the big box (whole countries triangulate badly at that scale)
ESM, FRM = ESB.simplify(0.00003).buffer(0), FRB.simplify(0.00003).buffer(0)
ESL, FRL = ESM, FRM
GEOMS = ("ES", "FR", "ESM", "FRM", "ESL", "FRL", "ISLE")
GEOM_TOL = {"ES": (0.0, 1e-9), "FR": (0.0, 1e-9), "ESM": (0.0, 1e-9), "FRM": (0.0, 1e-9), "ESL": (0.0, 1e-10), "FRL": (0.0, 1e-10), "ISLE": (0.0, 0.0)}   # already simplified above (disa_aktar.rings)
ESC, FRC = (232, 138, 32), (52, 88, 200)

# places (lon, lat)
ISLE_C = (round(ISLE.centroid.x, 5), round(ISLE.centroid.y, 5))
IRUN, HENDAYE, MADRID, PARIS = (-1.789, 43.338), (-1.772, 43.360), (-3.70, 40.42), (2.35, 48.86)

# ------------------------------------------------------------------ camera (lon, lat, span in degrees across the screen)
K = C.K
ISL = (ISLE_C[0], ISLE_C[1] - 0.0004, 0.010)            # the island fills the middle of the screen
RIV = (-1.771, 43.346, 0.045)                            # the river, Irun and Hendaye
EUR = (-1.5, 42.6, 15.0)                                 # Spain and France
def hop(w, n, a, b, d=0.6):
    """hold a (creeping in a little) until the word, then fly to b"""
    t = WT(w, n); return [K(t - 0.1, (a[0], a[1], a[2] * 0.96), "lin"), K(t + d, b, "ease")]
C.KEYS[:] = [K(0.0, (ISL[0], ISL[1], ISL[2] * 1.06), "lin"),
    *hop("It", 1, ISL, RIV, 0.9), *hop("river", 1, RIV, EUR, 1.3), *hop("About", 1, EUR, ISL, 1.3),
    *hop("In", 2, ISL, EUR, 1.0), *hop("The", 4, EUR, RIV, 1.2), *hop("So", 2, RIV, ISL, 0.8),
    *hop("And", 4, ISL, RIV, 0.8), *hop("Even", 2, RIV, ISL, 0.8), *hop("One", 2, ISL, RIV, 1.2),
    K(TOTAL + 5, (RIV[0], RIV[1], RIV[2] * 1.1), "lin")]

def frame(t):
    fr = C.base(t); cam = C.NOW["cam"]
    fill(fr, cam, ES, ESC, 0.5); fill(fr, cam, FR, FRC, 0.5); fill(fr, cam, ISLE, ESC if t < WT("From", 2) else FRC, 0.8)
    return C.finish(fr, t)

def audio():
    s = C.Sfx(TOTAL); s.camera_whooshes()
    for at in (WT("Spanish."), WT("French."), WT("flips."), WT("both."), WT("turns."), WT("turns.", 2)): s.add("pop", at, 1.0)
    for at in (WT("moves."), WT("packs."), WT("houses."), WT("people."), WT("visit."), WT("Spain.", 3), WT("France.", 3)):
        s.add("boing", at, 0.8)
    for at in (WT("1659,"), WT("years."), WT("Pyrenees."), WT("1660,"), WT("residents.")): s.add("thud", at)
    for at in (WT("wedding."), WT("Theresa."), WT("both."), WT("countries.")): s.add("ding", at, 0.7)
    s.add("waves", WT("Bidasoa,"), 0.4, d=3.0); s.add("waves", WT("middle"), 0.4, d=3.0)
    s.add("scratch", WT("made"), 0.5, d=1.6); s.add("scratch", WT("grass."), 0.5, d=1.4)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    C.main(S, frame, audio, "sulun_adasi")
