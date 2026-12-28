"""The Hasidic cover's layout for the Amish: farmer, horse, elder in one row, one golden line. python uclu.py [en es pt-BR fr de tr] -> ../out/kapak/uclu_<cizgi|boyama>_<lang>.jpg"""
import sys, cv2, numpy as np
from kapak_sahne import W, H, fit, words, pic, save, TA
def cover(n, l="en", d=52):
    s = np.clip(pic("uclu_" + n) * 1.10 + 2, 0, 255); a = np.zeros_like(s); a[d:] = s[:H - d]
    a[:d] = s[1:d + 1][::-1] if s[:120].std() < 40 else cv2.GaussianBlur(s[:d], (0, 0), 20)          # the wall goes on upwards
    k = np.clip(1 - np.arange(H) / 330, 0, 1)[:, None, None] * .45; a = a * (1 - k) + np.float32((12, 12, 12)) * k
    t = " ".join(TA[l]); f = fit(t, 1760, 200); a = words(a, t, f, W / 2, 40 + int(f.size * .76), anchor="ms"); save(a, f"uclu_{n}_{l}")
if __name__ == "__main__":
    for l in sys.argv[1:] or ["en"]: cover("cizgi", l); cover("boyama", l)
