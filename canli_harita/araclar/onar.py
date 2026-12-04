"""Repair frames that caught another frame's overlays during a long Remotion render.

Some screenshots of a long software-GL render show stickers or sprites of a neighbouring frame (random: rendering
the same frames again comes out clean). Render the video twice, list the frames where the two renders differ,
draw those frames again as stills and put them into the first render.

    python canli_harita/araclar/onar.py <Comp> out/a.mp4 out/b.mp4 out/fixed.mp4     (run in canli_harita/remotion)
"""
import os, sys, subprocess, numpy as np
from PIL import Image
comp, A, B, OUT = sys.argv[1:5]
W, H, w, h = 1080, 1920, 270, 480
def frames(f, ww, hh, fmt="gray", ch=1):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-vf", f"scale={ww}:{hh}", "-f", "rawvideo", "-pix_fmt", fmt, "-"], stdout=subprocess.PIPE)
    n = ww * hh * ch
    while True:
        b = p.stdout.read(n)
        if len(b) < n: return
        yield np.frombuffer(b, np.uint8)
bad = []
for i, (a, b) in enumerate(zip(frames(A, w, h), frames(B, w, h))):
    d = (np.abs(a.astype(np.int16) - b.astype(np.int16)) > 30).sum()
    if d > 60: bad.append(i)
print(len(bad), "frames differ:", bad[:80], "..." if len(bad) > 80 else "")
fix = os.path.join("out", "onar"); os.makedirs(fix, exist_ok=True)
open(os.path.join(fix, "frames.txt"), "w").write(" ".join(map(str, bad)))
subprocess.run(["node", "onar.mjs", comp, os.path.join(fix, "frames.txt"), fix], check=True, stdout=subprocess.DEVNULL)
fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", A],
                     capture_output=True, text=True).stdout.strip().strip(",")
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", fps, "-i", "-", "-i", A,
                        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                        "-c:a", "copy", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
S = set(bad)
for i, fr in enumerate(frames(A, W, H, "rgb24", 3)):
    if i in S: fr = np.asarray(Image.open(os.path.join(fix, f"f_{i}.png")).convert("RGB")).tobytes()
    else: fr = fr.tobytes()
    enc.stdin.write(fr)
enc.stdin.close(); enc.wait(); print(OUT)
