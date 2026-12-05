#!/usr/bin/env python3
"""Thumbnail Prompt Studio - teslim yardımcısı.
(From Thumbnail Prompt Studio by Ozan Sihay, CC BY 4.0: https://github.com/ozansihay/thumbnail-prompt-studio)

Her kapağı ortadan 16:9 kırpıp 1280x720 JPEG yapar ve YouTube koyu mod
zemininde genel bakış sayfası üretir: büyük önizleme, 168x94 mobil önizleme,
simüle süre etiketi ve istenirse güvenli alan çizgileri.

Kullanım:
  python thumbnail_sheet.py a.png b.png c.png --labels "A Merak" "B Rakam" "C Mekanizma" --out teslim [--safe]

Gereksinim: Pillow (pip install pillow)
"""
import argparse
import os
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # pragma: no cover
    sys.exit("Pillow gerekli: pip install pillow")

YT_DARK = (15, 15, 15)
PANEL = (33, 33, 33)
TEXT = (241, 241, 241)
MUTED = (170, 170, 170)
SAFE = (0, 229, 255)


def load_font(size):
    for name in ("DejaVuSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf", "Helvetica.ttc"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def crop_16_9(img, vertical=False):
    target = 9 / 16 if vertical else 16 / 9
    w, h = img.size
    if w / h > target:
        nw = int(h * target)
        x = (w - nw) // 2
        return img.crop((x, 0, x + nw, h))
    nh = int(w / target)
    y = (h - nh) // 2
    return img.crop((0, y, w, y + nh))


def duration_badge(draw, box, font):
    x0, y0, x1, y1 = box
    label = "12:34"
    tw = draw.textlength(label, font=font)
    pad = max(2, int((x1 - x0) * 0.012))
    bw, bh = tw + pad * 4, font.size + pad * 2
    bx, by = x1 - bw - pad * 3, y1 - bh - pad * 3
    draw.rounded_rectangle((bx, by, bx + bw, by + bh), radius=pad * 2, fill=(0, 0, 0))
    draw.text((bx + pad * 2, by + pad - 1), label, fill=TEXT, font=font)


def safe_overlay(img):
    over = img.copy()
    d = ImageDraw.Draw(over)
    w, h = over.size
    mx, my = int(w * 0.075), int(h * 0.075)
    d.rectangle((mx, my, w - mx, h - my), outline=SAFE, width=max(2, w // 400))
    # sağ alt süre bölgesi ve alt şerit
    d.rectangle((int(w * 0.80), int(h * 0.84), w, h), outline=(255, 45, 85), width=max(2, w // 400))
    d.line((0, int(h * 0.95), w, int(h * 0.95)), fill=(255, 45, 85), width=max(2, w // 400))
    return over


def main():
    ap = argparse.ArgumentParser(description="Kapak teslim ve mobil test sayfası")
    ap.add_argument("images", nargs="+")
    ap.add_argument("--labels", nargs="*", default=None)
    ap.add_argument("--out", default="teslim")
    ap.add_argument("--safe", action="store_true", help="güvenli alan çizgilerini göster")
    ap.add_argument("--shorts", action="store_true", help="9:16 Shorts kapağı")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    size = (720, 1280) if args.shorts else (1280, 720)
    mobile = (94, 168) if args.shorts else (168, 94)
    labels = args.labels or []

    finals = []
    for i, path in enumerate(args.images):
        img = Image.open(path).convert("RGB")
        if img.size[0] < size[0] or img.size[1] < size[1]:
            print(f"UYARI: {path} 1280x720 altında ({img.size[0]}x{img.size[1]}); Test & Compare kalitesini düşürebilir.")
        img = crop_16_9(img, args.shorts).resize(size, Image.LANCZOS)
        base = os.path.splitext(os.path.basename(path))[0]
        out_path = os.path.join(args.out, f"{base}_{size[0]}x{size[1]}.jpg")
        img.save(out_path, "JPEG", quality=92, optimize=True)
        kb = os.path.getsize(out_path) // 1024
        note = "" if kb < 2000 else " (2 MB üstü: mobil yüklemede sorun olabilir)"
        print(f"{out_path}  {kb} KB{note}")
        finals.append((img, labels[i] if i < len(labels) else base))

    # Genel bakış sayfası
    prev_w = 360 if args.shorts else 640
    prev_h = int(prev_w * size[1] / size[0])
    pad = 32
    row_h = prev_h + pad * 2 + 40
    sheet_w = pad * 3 + prev_w + max(mobile[0], 260)
    sheet = Image.new("RGB", (sheet_w, row_h * len(finals) + pad), YT_DARK)
    d = ImageDraw.Draw(sheet)
    f_title = load_font(22)
    f_small = load_font(14)
    f_badge_big = load_font(max(12, prev_w // 40))
    f_badge_small = load_font(8)

    for idx, (img, label) in enumerate(finals):
        y = pad + idx * row_h
        d.text((pad, y), label, fill=TEXT, font=f_title)
        y += 40
        big = img.resize((prev_w, prev_h), Image.LANCZOS)
        if args.safe:
            big = safe_overlay(big)
        sheet.paste(big, (pad, y))
        duration_badge(d, (pad, y, pad + prev_w, y + prev_h), f_badge_big)

        mx = pad * 2 + prev_w
        d.rounded_rectangle((mx - 10, y - 10, sheet_w - pad + 10, y + mobile[1] + 70), radius=12, fill=PANEL)
        small = img.resize(mobile, Image.LANCZOS)
        sheet.paste(small, (mx, y))
        duration_badge(d, (mx, y, mx + mobile[0], y + mobile[1]), f_badge_small)
        d.text((mx, y + mobile[1] + 10), "Mobil akış testi", fill=TEXT, font=f_small)
        d.text((mx, y + mobile[1] + 30), f"{mobile[0]}x{mobile[1]} px", fill=MUTED, font=f_small)

    sheet_path = os.path.join(args.out, "genel_bakis.png")
    sheet.save(sheet_path)
    print(sheet_path)


if __name__ == "__main__":
    main()
