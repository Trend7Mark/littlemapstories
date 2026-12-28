"""The Hasidic cover's layout for the Amish: farmer, horse, elder in one row, one golden line. python uclu.py [en es pt-BR fr de tr] -> ../out/kapak/uclu_<cizgi|boyama>_<lang>.jpg"""
import sys, cv2, numpy as np
from kapak_sahne import W, H, fit, words, pic, save, TA
def cover(n, l="en", d=52):
    s = np.clip(pic("uclu_" + n) * 1.10 + 2, 0, 255); a = np.zeros_like(s); a[d:] = s[:H - d]
    a[:d] = s[1:d + 1][::-1] if s[:120].std() < 40 else cv2.GaussianBlur(s[:d], (0, 0), 20)          # the wall goes on upwards
    k = np.clip(1 - np.arange(H) / 330, 0, 1)[:, None, None] * .45; a = a * (1 - k) + np.float32((12, 12, 12)) * k
    t = " ".join(TA[l]); f = fit(t, 1760, 200); a = words(a, t, f, W / 2, 40 + int(f.size * .76), anchor="ms"); save(a, f"uclu_{n}_{l}")
def dikey(l="en"):
    """the Short's cover, 1080x1920: farmer and horse, two lines; everything inside the 3:4 grid (y 240-1680)"""
    import kapak_sahne as KS
    s = np.clip(pic("uclu_boyama") * 1.10 + 2, 0, 255); c = cv2.resize(s[60:1080, 10:1190], (1080, 934), interpolation=cv2.INTER_AREA); a = np.zeros((1920, 1080, 3), np.float32) + np.float32((14, 14, 14)); y0 = 700
    r = cv2.GaussianBlur(cv2.resize(s[0:90, 100:700], (1080, 1920)), (0, 0), 30); a = r * .9; Yy, Xx = np.mgrid[0:934, 0:1080].astype(np.float32); m = np.clip(Yy / 90, 0, 1) * np.clip((934 - Yy) / 190, 0, 1) * np.clip((1080 - Xx) / 90, 0, 1)
    a[y0:y0 + 934] = a[y0:y0 + 934] * (1 - m[..., None]) + c * m[..., None]; KS.W, KS.H = 1080, 1920; y = 280
    for i, t in enumerate(TA[l]): f = fit(t, 960, 220); y += int(f.size * .76); a = KS.words(a, t, f, 540, y, *(((255, 255, 255), (230, 228, 220)) if i == 0 else ()), anchor="ms"); y += 44
    KS.W, KS.H = W, H; cv2.imwrite(f"{KS.O}/uclu_dikey_{l}.jpg", np.clip(a, 0, 255).astype(np.uint8)[..., ::-1], [1, 95])
if __name__ == "__main__":
    for l in sys.argv[1:] or ["en"]: cover("boyama", l)
    dikey(); dikey("tr")
