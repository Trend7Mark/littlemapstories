"""Hitler Declared War on America. Not the Other Way Around. Long-form, HORIZONTAL living map (1920x1080).

The scene itself is drawn only in the Remotion version (canli_harita/remotion/src/savas/Savas.tsx, lms_h = horizontal
library). This file sets up the map, the shapes, the places, the camera keys, the word times and the sound effects.

The map runs from East Asia to Europe across the Pacific in ONE continuous longitude: Asia and the western Pacific are
written as lon - 360 (Tokyo = 139.7 - 360 = -220.3), so the Pacific is not cut at the date line.

python story.py ses          -> out/abd_savas_ses.wav (voice + music + sfx, -14 LUFS) for the exporter
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from shapely import affinity
import lms.core as C

C.setup_map(-290.0, 45.0, 80.0, -45.0, K=60.0)
S = C.Story(HERE); WT = S.WT; TOTAL = S.total

ASIA = ["Japan", "China", "Vietnam", "Laos", "Cambodia", "Indonesia", "Philippines", "Malaysia"]
EUR = ["Germany", "Poland", "France", "United Kingdom", "Italy", "Netherlands", "Belgium", "Denmark", "Norway"]
G = C.V.countries(["United States of America"] + ASIA + EUR)
west = lambda g: affinity.translate(g, xoff=-360.0)
US = G["United States of America"]
JP, CN, VN, LA, KH, ID, PH, MY = (west(G[n]) for n in ASIA)
DE, PL, FR, UK, IT, NL, BE, DK, NO = (G[n] for n in EUR)
GEOMS = ("US", "JP", "CN", "VN", "LA", "KH", "ID", "PH", "MY", "DE", "PL", "FR", "UK", "IT", "NL", "BE", "DK", "NO")

# ------------------------------------------------------------------ camera (lon, lat, span in degrees across 1920 px)
K = C.K
ATL = (-42.0, 44.0, 125.0)            # America and Europe, the Atlantic between
EU = (10.0, 50.0, 38.0)               # Europe 1939-40
WORLD = (-97.0, 28.0, 270.0)          # Asia - Pacific - America - Atlantic - Europe
USV = (-96.0, 39.0, 58.0)             # the United States
CONV = (-38.0, 50.0, 80.0)            # North Atlantic convoys
PAC = (-172.0, 30.0, 150.0)           # Japan to California
ASIAV = (-237.0, 24.0, 72.0)          # Japan, China, Indochina
SEA = (-248.0, 6.0, 62.0)             # Indochina, Malaya, Dutch East Indies, Philippines
PACS = (-196.0, 18.0, 128.0)          # from the Indies to Hawaii
HAWV = (-157.0, 21.0, 9.0)            # the Hawaiian islands
OAHU = (-157.98, 21.48, 1.6)          # Oahu: Opana radar and Pearl Harbor
NPAC = (-186.0, 34.0, 100.0)          # the carriers' route across the North Pacific
USE = (-80.0, 39.0, 30.0)             # Washington
BER = (12.0, 50.5, 26.0)              # Berlin

def hop(w, n, a, b, d=0.7, mode="ease"):
    """hold a (creeping a little) until the word, then fly to b"""
    t = WT(w, n); return [K(t - 0.1, (a[0], a[1], a[2] * 0.96), "lin"), K(t + d, b, mode)]
C.KEYS[:] = [K(0.0, (ATL[0], ATL[1], ATL[2] * 1.05), "lin"),
    *hop("Hitler.", 1, ATL, BER), *hop("United", 1, BER, USV, 1.0, "fly"), *hop("Wait.", 1, USV, ATL),
    *hop("1939.", 1, ATL, EU, 0.9), *hop("America?", 2, EU, ATL, 0.9), *hop("Two", 1, ATL, WORLD, 1.0),
    *hop("Most", 2, WORLD, USV, 1.0), *hop("But", 1, USV, ATL, 0.9), *hop("Out", 2, ATL, CONV, 0.9),
    *hop("turn", 1, CONV, WORLD, 1.2), *hop("Japan", 1, WORLD, ASIAV, 1.0), *hop("from...", 2, ASIAV, PAC, 1.0),
    *hop("July", 1, PAC, SEA, 1.0), *hop("answered.", 1, SEA, PAC, 1.0), *hop("admirals", 1, PAC, ASIAV, 1.0),
    *hop("south,", 1, ASIAV, SEA, 0.9), *hop("behind", 1, SEA, PACS, 1.0), *hop("Pearl", 1, PACS, HAWV, 0.9),
    *hop("Six", 2, HAWV, NPAC, 1.0), *hop("Sunday,", 1, NPAC, OAHU, 1.4, "fly"),
    *hop("wasn't", 1, OAHU, PACS, 1.4, "fly"), *hop("next", 1, PACS, USE, 1.4, "fly"),
    *hop("Germany?", 3, USE, ATL, 1.0), *hop("pact.", 1, ATL, WORLD, 1.0), *hop("Instead,", 1, WORLD, BER, 1.0),
    *hop("Italy", 1, BER, EU, 0.8), *hop("answered", 2, EU, ATL, 0.9), *hop("one", 4, ATL, WORLD, 1.0),
    *hop("What", 3, WORLD, USV, 1.0), *hop("So:", 5, USV, WORLD, 1.0),
    K(TOTAL + 5, (WORLD[0], WORLD[1], WORLD[2] * 0.94), "lin")]

def frame(t):
    fr = C.base(t); return C.finish(fr, t)

def audio():
    s = C.Sfx(TOTAL); s.camera_whooshes()
    for w, n in (("war", 1), ("takes", 1), ("France.", 1), ("sank", 1), ("frozen.", 1), ("shut.", 1), ("explodes.", 1),
                 ("killed.", 1), ("attacked.", 2), ("States.", 2), ("war.", 3), ("built.", 1)):
        s.add("thud", WT(w, n))
    for w, n in (("Planes.", 1), ("Tanks.", 1), ("Ships.", 1), ("Food.", 1), ("Vietnam,", 1), ("Cambodia,", 1), ("Laos.", 1),
                 ("Philippines,", 2), ("Guam,", 1), ("Wake", 1), ("Hong", 1), ("Malaya.", 1)):
        s.add("pop", WT(w, n), 0.9)
    for w, n in (("No.", 1), ("No", 3), ("Empty.", 1), ("zero.", 1), ("weak.", 1)):
        s.add("boing", WT(w, n), 0.8)
    s.add("ding", WT("screen:"), 0.8); s.add("waves", WT("Atlantic,"), 0.5, d=3.0); s.add("waves", WT("Quietly."), 0.5, d=4.0)
    s.add("wind", WT("cold,"), 0.5, d=3.0); s.add("scratch", WT("argue."), 0.6)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    C.main(S, frame, audio, "abd_savas")
