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
    "A": (1.65, "PACK A HARBOUR?", "D-DAY"),
    "B": (42.1, "WHICH BEACH?", "NORMANDY"),
    "C": (26.6, "THOUSANDS AFLOAT", "CHANNEL CROSSING"),
    "D": (14.8, "STORMS EASE", "TIME TO CROSS"),
    "E": (21.2, "BEHIND THE LINES", "BEFORE DAWN"),
}


def bg(t):
    # The beach counter is drawn directly with PIL.
    with patch.object(ST, "title"), patch.object(ST, "label"), patch.object(
        C, "caption"
    ), patch.object(ImageDraw.ImageDraw, "text"):
        return ST.frame(t).convert("RGBA")


def render(key):
    t, headline, tag = COVERS[key]
    fr = bg(t)
    layer = Image.new("RGBA", fr.size)
    size = 170
    while KP.F(size).getlength(headline) + size / 4 > 990:
        size -= 2
    KP.big(layer, headline, 540, 380 if key == "B" else 430, size, col=(255, 214, 64))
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
        print(C.cover_first_frame(str(OUT.parent / "dday.mp4"), str(render(args.key)),
                                  str(OUT.parent / "dday_kapakli.mp4")))
    elif args.command == "bg":
        for t in args.times:
            bg(t).convert("RGB").save(OUT / f"bg_{t:.2f}.jpg", quality=92)
    else:
        sheets()
