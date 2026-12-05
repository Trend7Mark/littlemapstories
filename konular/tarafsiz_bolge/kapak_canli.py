"""Neutral zone covers (Python living look). The text is the title: "The Diamond That Belonged to Nobody".
python kapak_canli.py              -> out/kapak/V*_1080x1920.png, V*_grid_3x4.png, kapak_secenekleri.jpg
python kapak_canli.py ilk-kare V1  -> cover on the first frames of out/tarafsiz_bolge.mp4 -> out/tarafsiz_bolge_kapakli.mp4"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv_ = sys.argv[:]; sys.argv = sys.argv[:1]
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import story as ST
import lms.core as C, lms.kapak as KP
W = C.W / 2
OUT = os.path.join(HERE, "out", "kapak"); os.makedirs(OUT, exist_ok=True)
def bg(t):
    fr = ST.scene(t); ST.characters(fr, t); return C.atmos(fr, t)   # no captions, stickers or big texts
made = []
def cover(t, name, y=300):
    fr = bg(t)
    KP.big(fr, "THE DIAMOND THAT", W, y, 86); KP.big(fr, "BELONGED", W, y + 106, 86)
    KP.pill(fr, "TO NOBODY!", W, y + 246, C.RED, 88, rot=-3)
    made.append(KP.save(fr, os.path.join(OUT, name)))
cover(6.0, "V1_whose_is_this")
cover(30.9, "V2_neutral_zone")
cover(34.9, "V3_shared_wells")
cover(65.4, "V4_two_owners")
print(KP.compare_sheet(made, os.path.join(OUT, "kapak_secenekleri.jpg")))
args = sys.argv_[1:]
if args[:1] == ["ilk-kare"]:
    pick = next(p for p in made if os.path.basename(p).startswith(args[1]))
    o = os.path.join(HERE, "out")
    print(C.cover_first_frame(os.path.join(o, "tarafsiz_bolge.mp4"), pick, os.path.join(o, "tarafsiz_bolge_kapakli.mp4")))
