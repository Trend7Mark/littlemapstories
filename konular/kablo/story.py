"""The Cable Across the Ocean: "New York Burned City Hall to Celebrate a Cable". Living map (canli_harita).

The scene itself is drawn only in the Remotion version (canli_harita/remotion/src/kablo/Kablo.tsx). This file sets up
the map, the shapes, the places, the camera keys, the word times and the sound effects, which that version reads.

python story.py ses          -> out/kablo_ses.wav (voice + music + sfx, -14 LUFS) for the exporter
python story.py kare 4 30    -> quick stills (map, colours and camera only) + out/kareler.jpg
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from shapely.geometry import Point
import lms.core as C
from lms.core import fill

C.setup_map(-125.0, 45.0, 80.0, -20.0, K=60.0)
S = C.Story(HERE); WT = S.WT; TOTAL = S.total

G = C.V.countries(["United Kingdom", "Ireland", "United States of America", "Canada"])
UK, IE, US = G["United Kingdom"], G["Ireland"], G["United States of America"]
NF = next(p for p in G["Canada"].geoms if p.contains(Point(-56.0, 48.6)))              # Newfoundland island
GEOMS = ("UK", "IE", "US", "NF")
UKC, USC = (60, 80, 160), (200, 55, 45)

# places (lon, lat)
NYC_P, VALENTIA, TRINITY, HEARTS, MID = (-74.0, 40.71), (-10.3, 51.93), (-53.9, 47.7), (-53.37, 47.87), (-32.5, 52.4)
CABLE58 = [VALENTIA, (-20.0, 52.7), MID, (-45.0, 50.6), TRINITY]            # 1858: Ireland -> Trinity Bay
CABLE66 = [VALENTIA, (-22.0, 51.6), (-35.0, 50.8), (-46.0, 49.2), HEARTS]   # 1866: Great Eastern -> Heart's Content

# ------------------------------------------------------------------ camera (lon, lat, span in degrees)
K = C.K
NYV = (-74.0, 40.9, 6.0); CAB = (-32.0, 50.0, 64.0); ATL = (-38.0, 46.0, 86.0); MIDV = (-32.5, 52.0, 24.0)
IRL = (-19.0, 51.5, 26.0); NOW = (-38.0, 45.0, 80.0)
def hop(w, n, a, b, d=0.6):
    """hold a (creeping a little) until the word, then fly to b"""
    t = WT(w, n); return [K(t - 0.1, (a[0], a[1], a[2] * 0.96), "lin"), K(t + d, b, "ease")]
C.KEYS[:] = [K(0.0, (-74.0, 40.9, 6.6), "lin"), *hop("A", 3, NYV, CAB), *hop("Back", 1, CAB, ATL), *hop("So", 1, ATL, CAB),
    *hop("So", 2, CAB, MIDV), *hop("Then,", 2, MIDV, CAB), *hop("America", 1, CAB, NYV), *hop("Then", 3, NYV, CAB),
    *hop("Eight", 1, CAB, IRL), *hop("except", 1, IRL, CAB), *hop("News", 2, CAB, ATL), *hop("Today", 1, ATL, NOW, 0.8),
    K(TOTAL + 5, (-38.0, 45.0, 76.0), "lin")]

def frame(t):
    fr = C.base(t); cam = C.NOW["cam"]
    fill(fr, cam, UK, UKC, 0.72); fill(fr, cam, IE, UKC, 0.72); fill(fr, cam, NF, UKC, 0.6); fill(fr, cam, US, USC, 0.5)
    return C.finish(fr, t)

def audio():
    s = C.Sfx(TOTAL); s.camera_whooshes()
    for at in (WT("Parades."), WT("Fireworks."), WT("Fireworks.", 2), WT("Bells."), WT("Cannons.")): s.add("pop", at, 1.0)
    for at in (WT("fire."), WT("fire.", 2), WT("snapped."), WT("snapped", 2), WT("fried"), WT("hoax.")): s.add("boing", at, 0.9)
    for at in (WT("1858,"), WT("dead."), WT("week."), WT("wire."), WT("Newfoundland."), WT("cable.", 3), WT("half."), WT("Simple."),
               WT("Neat."), WT("Done."), WT("worked!"), WT("Short."), WT("Polite."), WT("slow."), WT("wild."), WT("power!"),
               WT("silence."), WT("Eastern."), WT("flop"), WT("1866,"), WT("worked.", 2), WT("cables!"), WT("minutes."),
               WT("internet."), WT("sea.")): s.add("thud", at)
    s.add("waves", WT("ship."), 0.5, d=3.0); s.add("waves", WT("warships"), 0.5, d=3.0); s.add("waves", WT("except"), 0.5, d=3.0)
    s.add("whoosh", WT("cranked")); s.add("scratch", WT("letters"), 0.6); s.add("ding", WT("message:"), 0.8)
    s.add("ding", WT("Hmm."), 0.8)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    C.main(S, frame, audio, "kablo")
