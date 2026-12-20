"""Run with no arguments for all covers, or ilk-kare X for a covered video."""
import argparse
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

from PIL import Image, ImageDraw
import story as ST
import lms.core as C
import lms.kapak as KP

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "kapak"
COVERS = {
    # Time, headline, pill, square-pixel crop (left, top, width)
    "A": (2.75, "A TRAIN|ON A BOAT?", "LAKE VAN", (360, 550, 405)),
    "B": (42.3, "IT WILL NEVER|SEE THE SEA", "LAKE VAN", (146, 392, 666)),
    "C": (19.5, "WHY NOT|GO AROUND?", "MOUNTAINS!", (118, 440, 720)),
    "D": (28, "UP TO|50 WAGONS", "PER FERRY", (20, 215, 882)),
    "E": (9.6, "NEXT STOP?", "A LAKE!", (104, 0, 900)),
}


def bg(t):
    with patch.object(C, "headline"), patch.object(C, "caption"), patch.object(
        ImageDraw.ImageDraw, "text"
    ):
        return ST.frame(t).convert("RGBA")


def render(key):
    t, headline, tag, (x, y, width) = COVERS[key]
    fr = bg(t).crop((x, y, x + width, y + width * 16 // 9))
    fr = fr.resize((1080, 1920), Image.Resampling.LANCZOS)
    layer = Image.new("RGBA", fr.size)
    lines = headline.split("|")
    for i, line in enumerate(lines):
        size = 168
        while KP.F(size).getlength(line) + size / 4 > 990:
            size -= 2
        KP.big(layer, line, 540, 390 if len(lines) == 1 else 360 + 160*i,
               size, col=(255, 214, 64) if i == len(lines)-1 else C.CREAM)
    KP.pill(layer, tag, 540, 1510, (214, 48, 40), 68, rot=-3)
    x, y, right, bottom = layer.getbbox()
    assert x > 0 and right < 1080 and y >= 240 and bottom <= 1680
    fr.alpha_composite(layer)
    return Path(KP.save(fr, str(OUT / key))).replace(OUT / f"{key}.png")


def sheets():
    paths = [str(render(key)) for key in COVERS]
    KP.compare_sheet(paths, str(OUT / "kapaklar.jpg"), w=300)
    grid = Image.new("RGB", (310 * len(paths) - 10, 450), "#1e1e24")
    for i, key in enumerate(COVERS):
        with Image.open(OUT / f"{key}_grid_3x4.png") as crop:
            grid.paste(crop.resize((300, 400), Image.Resampling.LANCZOS), (310*i, 0))
        ImageDraw.Draw(grid).text((310*i+150, 425), key, font=KP.F(32), anchor="mm")
    grid.save(OUT / "kapaklar_grid_3x4.jpg", quality=95)
    subprocess.run([sys.executable, HERE.parents[1] / "araclar/thumbnail_sheet.py",
                    *paths, "--labels", *COVERS, "--shorts", "--safe",
                    "--out", OUT / "teslim"], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("ilk-kare").add_argument("key", choices=COVERS)
    commands.add_parser("bg").add_argument("times", nargs="+", type=float)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.command == "ilk-kare":
        print(C.cover_first_frame(str(OUT.parent / "van_tren.mp4"), str(render(args.key)),
                                  str(OUT.parent / "van_tren_kapakli.mp4")))
    elif args.command == "bg":
        for t in args.times:
            bg(t).convert("RGB").save(OUT / f"bg_{t:.2f}.jpg", quality=92)
    else:
        sheets()
