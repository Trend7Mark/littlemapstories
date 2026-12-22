"""Run with no arguments for all covers, or ilk-kare X for a covered video."""
import argparse
import shutil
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
T = ST.T
COVERS = {
    "A": (0, "HINDI IN THE PACIFIC?", None),
    "B": (T[30] + 0.45, "SUGAR DID THIS?", "HINDI IN FIJI"),
    "C": (T[75], "72 DAYS AT SEA", "INDIA TO FIJI"),
    "D": (T[154], "WHO WERE THEY?", "FIJI, 1879"),
    "E": (T[140], "A NEW LANGUAGE", "BORN IN FIJI"),
}


def bg(t):
    if t == 0:
        return ST.frame(0).convert("RGBA")
    with patch.object(C, "caption"), patch.object(ImageDraw.ImageDraw, "text"):
        return ST.frame(t).convert("RGBA")


def render(key):
    t, headline, tag = COVERS[key]
    fr = bg(t)
    if key == "A":
        path = Path(KP.save(fr, str(OUT / key))).replace(OUT / f"{key}.png")
        fr.convert("RGB").crop((0, 135, 1080, 1575)).save(OUT / "A_grid_3x4.png")
        return path
    layer = Image.new("RGBA", fr.size)
    size = 170
    while KP.F(size).getlength(headline) + size / 4 > 990:
        size -= 2
    KP.big(layer, headline, 540, 330, size, col=(255, 214, 64))
    if tag:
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
        source = OUT.parent / "fiji.mp4"
        target = OUT.parent / "fiji_kapakli.mp4"
        cover = render(args.key)
        shutil.copyfile(cover, OUT.parent / "kapak_1080x1920.png")
        shutil.copyfile(OUT / f"{args.key}_grid_3x4.png", OUT.parent / "kapak_grid_3x4.png")
        if args.key == "A":
            # Already opens on this frame. Preserve the original encoding.
            shutil.copyfile(source, target)
        else:
            C.cover_first_frame(str(source), str(cover), str(target))
        print(target)
    elif args.command == "bg":
        for t in args.times:
            bg(t).convert("RGB").save(OUT / f"bg_{t:.2f}.jpg", quality=92)
    else:
        sheets()
