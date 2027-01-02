"""PLAKA=<plates> python kapak_iran.py [A B] -> out/kapak_<k>.jpg, 1080x1920 : Iran itself, burning.  A: the map and the family, B: the unanswered question about its leader"""
import os, sys, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
def cover(k="A"):
    import importlib.util; import short as M; q = importlib.util.spec_from_file_location("kg", os.path.join(HERE, "..", "ayni_gece", "kapak_gece.py")); G = importlib.util.module_from_spec(q); q.loader.exec_module(G); G.HERE = HERE
    if not getattr(M, "_yuklu", 0): M.load(); M._yuklu = 1
    f = M.Frame(M.Cam(53.6, 34.0 if k == "A" else 33.4, 21.5 if k == "A" else 22.5, 14)); a = f.a.astype(np.float32); f.a = np.clip(a * np.array((.34, .42, .62), np.float32), 0, 255).astype(np.uint8); M.borders(f, .4); f.fill(M.G("Iran"), (226, 62, 30), .78, 1, 9)
    P = {n: f.c.xy(*p) for n, p in dict(teh=M.TEH, mes=M.MES, isf=M.ISF, teb=M.TEB, bnd=M.BND, sir=(52.5, 29.6), ahv=(48.7, 31.3), ker=(57.1, 30.3)).items()}; a = f.a.astype(np.float32)
    for n, r, g in (("teh", 210, .6), ("mes", 190, .55), ("isf", 200, .55), ("teb", 150, .45), ("ker", 170, .4), ("sir", 160, .4)): a = G.glow(a, *P[n], r, (255, 120, 40), g)
    for n, h in (("teb", 250), ("mes", 330), ("teh", 360), ("ahv", 230), ("ker", 300), ("isf", 340)): a = G.over(a, G.place(G.sprite("smoke_column", h), P[n][0], P[n][1] + 20), (255, 120, 50))
    for n, h in (("teh", 210), ("mes", 170), ("isf", 230)): a = G.over(a, G.place(G.sprite("blast_flash", h), P[n][0], P[n][1] + h * .4), (255, 160, 70))
    if k == "A": a = G.over(a, G.place(G.sprite("azadi_tower", 520), 265, 1730), (255, 130, 50)); a = G.over(a, G.place(G.sprite("iran_family", 640), 760, 1740), (255, 130, 50))
    else: a = G.over(a, G.place(G.sprite("mojtaba_khamenei", 860), 320, 1790), (255, 110, 40)); a = G.over(a, G.place(G.sprite("trump", 800)[:, ::-1], 800, 1790), (255, 110, 40))
    a = np.clip(a, 0, 255) * (1 - .62 * np.clip((760 - G.Y) / 420, 0, 1))[..., None]; l = (("İRAN", 660, 400), ("YENİDEN YANIYOR", 980, 560)) if k == "A" else (("HAMANEY", 860, 390), ("YAŞIYOR MU?", 900, 565))
    for s, w, y in l: a = G.K.words(a, s, w, y)
    return np.clip(a, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    os.makedirs(HERE + "/out", exist_ok=True)
    for k in sys.argv[1:] or ["A"]: cv2.imwrite(f"{HERE}/out/kapak_{k}.jpg", cover(k)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94])
