"""Pheasant Island, first 20 s, drawn with the Python engine in the living look (comparison with the Remotion version).
python py_canli.py kare 5.53 16.71     -> stills       python py_canli.py klip -> out/py_canli_0-20.mp4 (with audio)"""
import os, sys, time, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import story as S
from story import C, WT, ES, FR, ISLE, ESC, FRC, IRUN, HENDAYE
C.LIVE["on"] = True
C.LIVE["punches"] = [WT("Spanish."), WT("French."), WT("flips.")]
ES_C, FR_C, RIVC = (-3.6, 40.6), (2.4, 46.6), (70, 150, 200)
ISL_LL = (ISLE.centroid.x, ISLE.centroid.y)
def owner(t): return "fr" if WT("From", 2) - 0.1 <= t < WT("moves.") or WT("flips.") - 0.1 <= t < WT("It") else "es"
def frame(t):
    fr = C.base(t); cam = C.NOW["cam"]; who = owner(t)
    C.fill(fr, cam, ES, ESC, 0.5); C.fill(fr, cam, FR, FRC, 0.5)
    C.fill(fr, cam, ISLE, ESC if who == "es" else FRC, 0.85)
    ix, iy = C.scr(cam, *ISL_LL); ppd = cam.s * C.MAP["K"]
    if t < WT("It"):
        if ppd > 30000: C.flag(fr, ix + 12, iy - 8, who, 1.6)
        if WT("island") - 0.1 <= t < WT("From"): C.tag(fr, ix, iy + 150, "PHEASANT ISLAND", (70, 120, 60), t - WT("island") + 0.1, 40)
        C.put(fr, "icon_calendar", [200, 1330], 0, 0, 230, WT("From") - 0.1, WT("Nobody") - 0.1, shadow=False)
        C.put(fr, "es_gardener_thumbs", [560, 1340], 0, 0, 290, WT("Spanish.") - 0.1, WT("From", 2) - 0.1)
        C.put(fr, "fr_gardener_wave", [560, 1340], 0, 0, 290, WT("French.") - 0.1, WT("Nobody") - 0.1)
        C.put(fr, "icon_boxes", [300, 1330], 0, 0, 230, WT("packs.") - 0.1, WT("The") - 0.1, shadow=False)
        if WT("packs.") <= t < WT("The") - 0.1: C.red_x(fr, 300, 1220, t - WT("packs."), 90)
    if WT("It") <= t < WT("About"):
        rx, ry = C.scr(cam, -1.7735, 43.3405)
        if WT("Bidasoa,") - 0.1 <= t < WT("river") + 0.4: C.tag(fr, rx, ry + 140, "BIDASOA RIVER", RIVC, t - WT("Bidasoa,") + 0.1, 40)
        if t < WT("river") + 0.3:
            ax, ay = C.scr(cam, *IRUN); hx, hy = C.scr(cam, *HENDAYE)
            C.tag(fr, ax, ay + 70, "IRUN", ESC, t - WT("It") - 0.4, 34); C.tag(fr, hx, hy - 60, "HENDAYE", FRC, t - WT("It") - 0.6, 34)
            if ppd > 30000: C.flag(fr, ix + 12, iy - 8, who, 1.2)
        if t >= WT("Spain") - 0.1:
            sx, sy = C.scr(cam, *ES_C); C.face(fr, sx, sy, 70, "happy", t - WT("Spain") + 0.1); C.tag(fr, sx, sy + 140, "SPAIN", ESC, t - WT("Spain") + 0.1, 44)
        if t >= WT("France.") - 0.1:
            fx, fy = C.scr(cam, *FR_C); C.face(fr, fx, fy, 70, "happy", t - WT("France.") + 0.1); C.tag(fr, fx, fy + 140, "FRANCE", FRC, t - WT("France.") + 0.1, 44)
    if WT("six") <= t < WT("From") - 0.1: C.sticker(fr, "EVERY 6 MONTHS", "y", t - WT("six"), 1)
    if WT("From") <= t < WT("Nobody") - 0.1: C.sticker(fr, "FEB – JUL: SPAIN", "y", t - WT("From"), 1)
    if WT("From", 2) <= t < WT("Nobody") - 0.1: C.sticker(fr, "AUG – JAN: FRANCE", "b", t - WT("From", 2), 2)
    if WT("moves.") <= t < WT("It") - 0.1: C.sticker(fr, "NOBODY MOVES", "g", t - WT("moves."), 1)
    if WT("packs.") <= t < WT("It") - 0.1: C.sticker(fr, "NOBODY PACKS", "g", t - WT("packs."), 2)
    if WT("flips.") <= t < WT("It") - 0.1: C.stamp(fr, "FLIP!", t - WT("flips."), 540, 1150, 96, -12 if who == "es" else 12)
    return C.finish(fr, t)
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["kare"]:
        for x in map(float, a[1:]):
            t0 = time.time(); frame(x).save(os.path.join(S.S.out, f"py_canli_{x:.2f}.png")); print(x, round(time.time() - t0, 2), "s")
    elif a[:1] == ["parca"]:   # frames a..b-1 -> out/py_parca_<a>.mp4 (no audio); run 4 at once, then "birlestir"
        f0, f1 = int(a[1]), int(a[2]); out = os.path.join(S.S.out, f"py_parca_{f0:05d}.mp4")
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{C.W}x{C.H}", "-r", str(C.FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        t0 = time.time()
        for i in range(f0, f1): p.stdin.write(frame(i / C.FPS).tobytes())
        p.stdin.close(); p.wait(); print(out, round(time.time() - t0), "s")
    elif a[:1] == ["klip"]:
        T = 20.0; out = os.path.join(S.S.out, "py_canli_0-20.mp4"); aud = os.path.join(HERE, "..", "..", "canli_harita", "remotion", "public", "sulun_adasi", "audio.wav")
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{C.W}x{C.H}", "-r", str(C.FPS), "-i", "-", "-i", aud,
                              "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(T), out], stdin=subprocess.PIPE)
        t0 = time.time()
        for i in range(int(T * C.FPS)): p.stdin.write(frame(i / C.FPS).tobytes())
        p.stdin.close(); p.wait(); print(out, round(time.time() - t0), "s")
