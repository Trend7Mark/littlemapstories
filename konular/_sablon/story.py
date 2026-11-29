"""<KONU>: copy of the house-style skeleton. See ../bir_tawil/story.py for a complete example.

python story.py                -> out/<konu>.mp4
python story.py kare 3 20 45   -> stills + out/kareler.jpg (check them before the full render)
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import lms.core as C
from lms.core import W, H, ease, eout, eback, scr, put, bubble, tag, sticker, bigtext, stamp, red_x, flag, fill, stripes, poly_fill, path_line, river

# 1) map window: a little wider than everything the story shows (lon0, lon1, lat_top, lat_bottom)
C.setup_map(-20.0, 20.0, 60.0, 30.0)
S = C.Story(HERE); WT = S.WT; TOTAL = S.total     # until the voice exists, timing is a placeholder (~2.5 words/s)

# 2) real shapes from Natural Earth (names = ADMIN field), places as (lon, lat)
G = C.V.countries(["France", "Spain"])
A, B = G["France"], G["Spain"]
CAP_A, CAP_B = (2.35, 48.86), (-3.70, 40.42)
AC, BC = (232, 140, 60), (96, 170, 90)            # owner colours

# 3) camera: K(time, (lon, lat, span_in_degrees), "lin" | "ease" | "fly"); pin every time to a word
K = C.K
C.KEYS[:] = [K(0.0, (0.0, 45.0, 22.0), "lin"), K(TOTAL + 5, (0.0, 45.0, 20.0), "lin")]

def scene(t):
    fr = C.base(t); cam = C.NOW["cam"]
    fill(fr, cam, A, AC, 0.55); fill(fr, cam, B, BC, 0.55)
    # characters stand on real places, pop in on their word, and speak in bubbles
    # e = put(fr, "official_a", CAP_A, 0, 0, 240, WT("France"), WT("But"))
    # if e: bubble(fr, e[0], e[1] - 40, "NO!", t - WT("France"), burst=True)
    return fr

def frame(t):
    fr = scene(t)
    # sticker(fr, "FREE LAND", "y", t - WT("Free"), 1); bigtext(fr, "1899", t - WT("1899"), 2.4); stamp(fr, "NO OWNER", t - WT("Nobody"))
    return C.finish(fr, t)

def audio():
    s = C.Sfx(TOTAL); s.camera_whooshes()
    # s.add("boing", WT("No")); s.add("thud", WT("Free")); s.add("scratch", WT("draw"), d=2.4); s.add("ding", WT("trap"))
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"))

if __name__ == "__main__":
    C.main(S, frame, audio, os.path.basename(HERE))
