"""Captions and part labels over a rendered still. python yazi.py <render dir> <out dir>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
F = os.path.join(os.path.dirname(__file__), '../../fonts/Nunito.ttf'); W, T, R, O = '#ffffff', '#4df0d8', '#ff5a4d', '#ffa35c'
def font(s):
    f = ImageFont.truetype(F, s); f.set_variation_by_axes([1000]); return f
def caption(d, parts, y=1420, s=92):
    f = font(s); g = d.textlength(' ', f); w = sum(d.textlength(t, f) for t, _ in parts) + g * (len(parts) - 1); x = 540 - w / 2
    for t, c in parts: d.text((x, y), t, c, f, anchor='lm', stroke_width=9, stroke_fill='#10131c'); x += d.textlength(t, f) + g
def label(d, t, at, to, c):
    f = font(50); w = d.textlength(t, f) / 2 + 26; d.line([at, to], fill=c, width=6); d.ellipse([to[0] - 11, to[1] - 11, to[0] + 11, to[1] + 11], fill=c)
    d.rounded_rectangle([at[0] - w, at[1] - 40, at[0] + w, at[1] + 40], 20, '#10131c', c, 5); d.text(at, t, c, f, anchor='mm')
S = {'kapi': ([('INCLUDING', W), ('YOU', R)], []),
     'tel': ([('A', W), ('BENT WIRE', R), ('TOO', W)], [('BOLT', (250, 560), (520, 720), T)]),
     'yuksek': ([('TOO HIGH', R)], [('TOP HALF', (830, 700), (610, 760), T), ('BOTTOM HALF', (800, 1130), (595, 985), O)]),
     'dogru': ([('ALL', W), ('FIVE CUTS', T)], [('5 PINS', (630, 540), (630, 850), T)])}
if __name__ == '__main__':
    ims = []
    for n, (c, L) in S.items():
        im = Image.open(f'{sys.argv[1]}/{n}.png').convert('RGB'); d = ImageDraw.Draw(im); [label(d, *l) for l in L]; caption(d, c); im.save(f'{sys.argv[2]}/{n}.jpg', quality=93); ims.append(im.resize((540, 960)))
    s = Image.new('RGB', (2160 + 60, 960), '#ffffff'); [s.paste(i, (k * 560, 0)) for k, i in enumerate(ims)]; s.save(f'{sys.argv[2]}/ekranlar.jpg', quality=92)
