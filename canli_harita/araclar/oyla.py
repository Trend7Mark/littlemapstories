"""Pick every frame from three renders of the same composition by majority (two that agree win).

Long software-GL renders sometimes screenshot a frame before the page has finished repainting: a sticker, caption
or sprite of an earlier frame stays on it (rendering the same frames again usually comes out clean). The faults
are random, so two independent renders rarely share one. For each frame:
  P and Q agree -> P; else A and P agree -> P; else A and Q agree -> Q; else all differ -> drawn again as a still.

    python canli_harita/araclar/oyla.py <Comp> out/a.mp4 out/p.mp4 out/q.mp4 out/final.mp4   (run in canli_harita/remotion)

Render P and Q with parca_render.sh (different chunk sizes), A can be a plain full render.
"""
import os, sys, subprocess, numpy as np
from PIL import Image
comp, A, P, Q, OUT = sys.argv[1:6]
W, H = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", P],
                                capture_output=True, text=True).stdout.strip().strip(",").split(","))
w, h = (270, 480) if H > W else (480, 270)
def frames(f, ww, hh, fmt="gray", ch=1):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-vf", f"scale={ww}:{hh}", "-f", "rawvideo", "-pix_fmt", fmt, "-"], stdout=subprocess.PIPE)
    n = ww * hh * ch
    while True:
        b = p.stdout.read(n)
        if len(b) < n: return
        yield np.frombuffer(b, np.uint8)
same = lambda x, y: (np.abs(x.astype(np.int16) - y.astype(np.int16)) > 30).sum() <= 60
pick, redo, qbad = [], [], []
for i, (a, p, q) in enumerate(zip(frames(A, w, h), frames(P, w, h), frames(Q, w, h))):
    if same(p, q): pick.append("P")
    elif same(a, p): pick.append("P"); qbad.append(i)
    elif same(a, q): pick.append("Q")
    else: pick.append("S"); redo.append(i)
pbad = [i for i, k in enumerate(pick) if k == "Q"]
print(len(pick), "frames; P faulty:", pbad, "; Q faulty:", qbad, "; all differ (drawn again):", redo)
fix = os.path.join("out", "oyla"); os.makedirs(fix, exist_ok=True)
todo = [i for i in redo if not os.path.exists(os.path.join(fix, f"f_{i}.png"))]
if todo:
    open(os.path.join(fix, "frames.txt"), "w").write(" ".join(map(str, todo)))
    subprocess.run(["node", "onar.mjs", comp, os.path.join(fix, "frames.txt"), fix], check=True, stdout=subprocess.DEVNULL)
fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", P],
                     capture_output=True, text=True).stdout.strip().strip(",")
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", fps, "-i", "-", "-i", P,
                        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                        "-c:a", "copy", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i, (p, q) in enumerate(zip(frames(P, W, H, "rgb24", 3), frames(Q, W, H, "rgb24", 3))):
    k = pick[i] if i < len(pick) else "P"
    fr = p if k == "P" else q if k == "Q" else np.asarray(Image.open(os.path.join(fix, f"f_{i}.png")).convert("RGB"))
    enc.stdin.write(np.ascontiguousarray(fr).tobytes())
enc.stdin.close(); enc.wait(); print(OUT)
