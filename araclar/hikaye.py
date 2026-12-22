"""Story teaser from a finished Short: its opening up to a cut, then a "full story on our profile" card.

    python3 araclar/hikaye.py konular/<konu> <cut_s>     writes out/<konu>_hikaye.mp4 and out/hikaye_ekran.jpg

Cut just after the last word of a sentence that leaves the question open. Nothing is posted.
"""
import os, subprocess, sys

konu, cut = os.path.abspath(sys.argv[1]), round(float(sys.argv[2]) * 30) / 30
name = os.path.basename(konu)
sys.path[:0] = [konu, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
os.chdir(konu)
import lms.kapak as KP
import story as ST
from PIL import Image

fr = ST.frame(cut).convert("RGBA")
fr = Image.blend(fr, Image.new("RGBA", fr.size, (9, 32, 60, 255)), 0.62)
KP.big(fr, "FULL STORY", 540, 800, 150, col=(255, 214, 64))
KP.big(fr, "ON OUR PROFILE", 540, 965, 112, col=(255, 246, 224))
KP.pill(fr, "@littlemapstories", 540, 1150, (214, 48, 40), 62, rot=0)
fr.convert("RGB").save("out/hikaye_son.png")
src, dst = f"out/{name}_kapakli.mp4", f"out/{name}_hikaye.mp4"
same = "fps=30,settb=1/30,format=yuv420p,setsar=1"
graph = (f"[0:v]trim=0:{cut},setpts=PTS-STARTPTS,{same}[a];[1:v]{same}[b];"
         f"[a][b]xfade=transition=fade:duration=0.3:offset={cut - 0.3}[v];"
         f"[0:a]atrim=0:{cut},afade=t=out:st={cut - 0.15}:d=0.15,apad=pad_dur=2.4[s]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-loop", "1", "-framerate", "30", "-t", "2.7", "-i", "out/hikaye_son.png",
                "-filter_complex", graph, "-map", "[v]", "-map", "[s]", "-c:v", "libx264", "-preset", "fast", "-crf", "18",
                "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-movflags", "+faststart", dst], check=True)
sheet = Image.new("RGB", (5 * 432, 768))
for i, t in enumerate((0, cut * 0.4, cut * 0.7, cut - 0.4, cut + 1.2)):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", dst, "-frames:v", "1", "-vf", "scale=432:768", "out/_h.png"], check=True)
    sheet.paste(Image.open("out/_h.png"), (i * 432, 0))
os.remove("out/_h.png")
sheet.save("out/hikaye_ekran.jpg", quality=92)
print(dst)
