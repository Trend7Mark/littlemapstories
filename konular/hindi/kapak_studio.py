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
    "A": (0, "WHY “TURKEY”?", None),
    "B": (T[9], "NOT FROM TURKEY", "NOT FROM INDIA"),
    "C": (T[48] + 0.4, "NOT MINE!", "WHOSE BIRD IS IT?"),
    "D": (T[29], "DUTCH CHICKEN?!", "IN MALAY"),
    "E": (T[122], "SAME NAME?!", "2 BIRDS, 1 MIX-UP"),
}
# big figures for the covers: sprite, x, foot, height, flip
CAST = {
    "B": [("turkey_shock", 540, 1440, 980, 0)],
    "C": [("tr_point", 215, 960, 500, 0), ("in_point", 865, 960, 500, 1), ("nl_point", 205, 1450, 470, 0), ("my_point", 885, 1450, 480, 1), ("turkey_shrug", 540, 1420, 560, 0)],
    "D": [("my_point", 800, 1430, 860, 1), ("turkey_sulk", 330, 1430, 640, 0)],
    "E": [("guinea_fowl", 235, 1430, 520, 0), ("turkey_proud", 710, 1440, 820, 0)],
}


def bg(t):
    with patch.object(C, "caption"):
        if t == 0:
            return ST.frame(0).convert("RGBA")
        with patch.object(ImageDraw.ImageDraw, "text"), patch.object(C, "put", return_value=None), patch.object(C, "paste"), patch.object(C, "bubble"):
            return ST.frame(t).convert("RGBA")


def render(key):
    t, headline, tag = COVERS[key]
    fr = bg(t)
    if key == "A":
        path = Path(KP.save(fr, str(OUT / key))).replace(OUT / f"{key}.png")
        fr.convert("RGB").crop((0, 135, 1080, 1575)).save(OUT / "A_grid_3x4.png")
        return path
    for name, x, foot, h, flip in CAST[key]:
        im = C.spr(name)
        C.sprite_at(fr, im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im, x, foot, h)
    layer = Image.new("RGBA", fr.size)
    size = 200
    while KP.F(size).getlength(headline) + size / 4 > 950:
        size -= 2
    KP.big(layer, headline, 540, 330, size, col=(255, 214, 64))
    if tag:
        KP.pill(layer, tag, 540, 1520, (214, 48, 40), 68, rot=-3)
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
        source = OUT.parent / "hindi.mp4"
        target = OUT.parent / "hindi_kapakli.mp4"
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
