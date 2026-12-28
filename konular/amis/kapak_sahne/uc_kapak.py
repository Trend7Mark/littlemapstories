"""Three covers for YouTube Test & Compare (skill: thumbnail-prompt-studio-ozan-sihay), three different triggers. python uc_kapak.py -> ../out/kapak/test_<A|B|C>_en.jpg"""
import cv2, numpy as np
from kapak_sahne import W, H, fit, words, pic, save
WH = ((255, 255, 255), (230, 228, 220))
def shade(a, l, r, k):      # calm the empty side for the headline
    u = np.clip((r - np.arange(W)) / (r - l), 0, 1)[None, :, None] * k; return a * (1 - u) + np.float32((8, 11, 18)) * u
def stack(a, L, x, y, w, mx, gap=34):
    for i, s in enumerate(L):
        f = fit(s, w, mx); y += int(f.size * .76); a = words(a, s, f, x, y, *(WH if i < len(L) - 1 else ()), anchor="ls"); y += gap
    return a
def A(l="en", L=("NOT", "HIS CAR")): save(stack(shade(np.clip(pic("arabada") * 1.12 + 3, 0, 255), 380, 900, .62), L, 70, 90, 700, 330), "test_A_" + l)
def B(l="en", L=("ONE", "CIRCLE")): save(stack(shade(np.clip(pic("halka") * 1.14 + 3, 0, 255), 0, 900, .45), L, 70, 80, 690, 330), "test_B_" + l)
def C(l="en", L="TOO FAR"):
    a = np.clip(pic("sofra") * 1.22 + 5, 0, 255); f = fit(L, 1240, 300); save(words(a, L, f, W / 2, 38 + int(f.size * .76), anchor="ms"), "test_C_" + l)
if __name__ == "__main__": A(); B(); C()
