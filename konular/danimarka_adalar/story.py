"""Denmark Sold Islands to America for Gold. Run with kare <seconds...> or denetle."""

import math
import os
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import lms.core as C

C.setup_map(-150, 55, 85, -45, K=60)
S = C.Story(HERE)
WT, TOTAL = S.WT, S.total
DK, US = (195, 53, 53), (52, 98, 180)
VI = "United States Virgin Islands"


# Use the native ground tint so Greenland extends past the overlay's 80° limit.
def owners(t):
    spread = C.ease((t - WT("spreads")) / (WT("Greenland") - WT("spreads")))
    return {
        "Denmark": DK,
        "United States of America": US,
        VI: DK if t < WT("American", 2) else US,
        "Germany": (95, 88, 86) if WT("Germany") <= t < WT("so") else C.V.LANDC,
        "Greenland": tuple(round(a + (b - a) * spread) for a, b in zip(C.V.LANDC, DK)),
    }


parts = sorted(C.V.countries([VI])[VI].geoms, key=lambda g: -g.area)
CROIX, THOMAS, JOHN = [(p.centroid.x, p.centroid.y) for p in parts[:3]]
CPH = (12.57, 55.68)
ATL = (-29, 30, 125)
ISLES = (-64.83, 18.02, 1.12)
END = (-64.83, 18.0, 1.45)
USA = (-86, 32, 57)
PAIR = (-64.85, 18.25, 0.56)
DEN = (10.3, 55.3, 9)
CANAL = (-73, 12, 25)
ICE = (-42, 71, 85)
C.KEYS[:] = [C.K(WT("Denmark"), ATL, "lin")]


def move(at, view, duration=0.85, mode="ease"):
    _, x, y, span, _ = C.KEYS[-1]
    C.KEYS.extend([C.K(at, (x, y - span * 0.02, span), "lin"), C.K(at + duration, view, mode)])


move(WT("three") - 0.25, ISLES, 0.7)
move(WT("and", 2), USA)
move(WT("in"), (-67, 21, 16), 0.6)
C.KEYS.append(C.K(WT("in") + 1.25, PAIR, "ease"))
quake = WT("earthquake")
for i in range(10):
    offset = 0.012 * (-1) ** i * (1 - i / 9)
    move(quake + i * 0.08, (PAIR[0] + offset, PAIR[1] + offset * 0.5, PAIR[2]), 0.065)
move(WT("in", 2), (-28, 38, 95), 0.55)
C.KEYS.append(C.K(WT("in", 2) + 1.32, DEN, "ease"))
move(WT("then", 5), (-38, 30, 143), 1.25)
WW_END = WT("right") - 0.42
move(WW_END, CANAL, 0.95)
move(WT("so"), USA)
move(WT("Denmark", 5), DEN, 1, "fly")
move(WT("America", 4), ICE, 1.5)
move(WT("on"), (-60, 26, 24), 0.8)
C.KEYS.append(C.K(WT("on") + 1.52, ISLES, "ease"))
move(WT("six"), USA, 1)
move(WT("today"), ISLES, 1)
move(WT("cars") - 0.36, (-64.93, 18.38, 0.38), 0.65)
move(WT("three", 2), END, 0.7)
C.KEYS.append(C.K(TOTAL + 1, END, "lin"))
C.LIVE["punches"] = [
    WT("sold"),
    WT("gold"),
    WT("hit"),
    quake,
    WT("wave"),
    WT("no"),
    WT("tie"),
    WT("nervous"),
    WT("twenty-five"),
    WT("yes"),
    WT("all"),
    WT("up"),
    WT("left"),
    WT("you"),
]


def flag(fr, x, y, us=False, width=128, lift=1, stars=48):
    """Dannebrog or the 1917 US ensign. The halyard moves along a fixed pole."""
    d = ImageDraw.Draw(fr)
    h = round(width * (0.53 if us else 0.75))
    mast = width * 1.65
    top = y - h - 10 - (mast - h - 10) * lift
    d.line((x, y, x, y - mast), C.INK, 7)

    def point(u, v):
        return x + width * u, top + h * (v + 0.07 * u * math.sin(6 * u - 7 * C.NOW["t"]))

    def band(a, b, c, e, color, edge=False):
        line = [a + (c - a) * i / 24 for i in range(25)]
        p = [point(u, b) for u in line] + [point(u, e) for u in reversed(line)]
        if edge:
            d.line(p + [p[0]], C.INK, 4)
        else:
            d.polygon(p, color)

    red = (195, 23, 48)
    band(0, 0, 1, 1, red)
    if us:
        for i in range(1, 13, 2):
            band(0, i / 13, 1, (i + 1) / 13, "white")
        band(0, 0, 0.41, 7 / 13, (32, 52, 106))
        if stars == 50:  # 9 rows of 6 and 5
            for j in range(9):
                n = 6 if j % 2 == 0 else 5
                for i in range(n):
                    u = (i + (0.5 if n == 6 else 1.0)) * 0.41 / 6
                    d.circle(point(u, (j + 0.5) * 7 / 117), width * 0.011, "white")
        else:
            for i in range(8):
                for j in range(6):
                    d.circle(point((i + 0.5) * 0.41 / 8, (j + 0.5) * 7 / 78), width * 0.011, "white")
    else:
        band(0, 6 / 14, 1, 8 / 14, "white")
        band(6 / 18, 0, 8 / 18, 1, "white")
    band(0, 0, 1, 1, None, True)
    C.reg("flag", (x - 4, y - mast - h * 0.07, x + width + 3, y), "USA" if us else "Denmark")


def road(fr, k):
    """two-lane road strip for 'drive on the left': grey band, dashed centre line, arrow in the lower (left-hand) lane"""
    if k <= 0.02:
        return
    lay = Image.new("RGBA", fr.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, x1, y0, y1 = 140, 900, 1030, 1200
    x0 = x1 - (x1 - x0) * k
    d.rounded_rectangle((x0, y0, x1, y1), 26, fill=(92, 92, 100, 235), outline=C.INK + (255,), width=5)
    for x in range(int(x0) + 30, int(x1) - 40, 70):
        d.rectangle((x, 1111, x + 38, 1119), fill=(255, 255, 255, 230))
    if k > 0.9:
        d.polygon([(200, 1160), (240, 1137), (240, 1183)], fill=(255, 214, 64, 255))
    fr.alpha_composite(lay)


def frame(t):
    C.V.STORY.update(owners(t))
    fr = C.base(t)
    scene(fr, t)
    return C.finish(fr, t)


def audit_frame(t):
    """Only terrain, grading and grain are omitted. All registered elements draw at full size."""
    C.NOW.update(t=t, cam=C.camera(t))
    C.REG.clear()
    fr = Image.new("RGBA", (C.W, C.H), (92, 138, 150))
    scene(fr, t)
    C.caption(fr, t)
    return fr.convert("RGB")


def scene(fr, t):
    cam = C.NOW["cam"]

    def pos(p):
        return C.scr(cam, *p)

    def actor(name, x, y, h, start, line=None, cue=None, burst=False):
        head = C.put(fr, name, [x, y], 0, 0, h, start)
        if head and line:
            C.bubble(fr, *head, line, t - (start if cue is None else cue), burst)

    def title(label, start, style="y", slot=1):
        C.sticker(fr, label, style, t - start, slot)

    def label(p, text, start, dy=90, color=DK):
        x, y = pos(p)
        C.tag(fr, x, y + dy, text, color, t - start, 38)

    def year(text, start, dur=4):
        C.bigtext(fr, text, t - start, dur, 305, 139)

    if t < WT("three"):
        C.put(fr, "gov_coins" if t >= WT("sold") else "gov_proud", [455, 920], 0, 0, 340, WT("Denmark") - 0.6, WT("three") - 0.25)
        C.put(fr, "gold", [655, 1255], 0, 0, 155, WT("Denmark") - 0.6, WT("three") - 0.25)
        if t < WT("three") - 0.25:
            C.path_line(fr, cam, [(7.5, 53.5), (-5, 50), (-30, 38), THOMAS], DK, C.cl((t - WT("once")) / 1.6), 9, True)
            C.face(fr, *pos(CPH), 87, "smug" if t < WT("sold") else "laugh")
            label(CPH, "DENMARK", WT("Denmark") - 0.5, -138)
            flag(fr, *pos(THOMAS), width=102)
            label(THOMAS, "CARIBBEAN", WT("little"))
            if t >= WT("sold"):
                C.stamp(fr, "SOLD", t - WT("sold"), x=250, y=860, size=48)
        if t >= WT("gold"):
            C.bigtext(fr, "GOLD!", t - WT("gold"), WT("three") - 0.25 - WT("gold") + 0.3, 468, 107, C.YEL)
    elif t < WT("and", 2):
        if t < WT("danish"):
            title("THREE ISLANDS", WT("three"))
        else:
            title("DANISH WEST INDIES", WT("danish"), "r")
        actor("woman_laugh", 196, 1185, 298, WT("islands"))
        actor("fisher_shrug", 393, 1200, 236, WT("islands") + 0.25)
        actor("gov_proud", 800, 1070, 253, WT("danish"))
        if t < WT("flags"):
            label(THOMAS, "St. Thomas", WT("Saint"), -92)
            label(JOHN, "St. John", WT("Saint", 2), 104)
            label(CROIX, "St. Croix", WT("Saint", 3), -110)
        else:
            for p in (THOMAS, JOHN, CROIX):
                flag(fr, *pos(p), width=94)
            if t >= WT("street"):
                C.tag(fr, 260, 825, "DANISH STREET NAMES", DK, t - WT("street"), 36)
            actor("palm", 360, 675, 110, WT("palm"))
            actor("palm", 775, 1265, 125, WT("trees"))
    elif t < WT("in"):
        title("AMERICA", WT("America"), "b")
        if t >= WT("wanted"):
            C.face(fr, *pos((-94, 38)), 116, "smug")
        actor("dip_offer", 740, 1050, 355, WT("and", 2) + 0.5, "MINE?", WT("wanted"))
        C.tag(fr, 380, 1120, "STILL WAITING...", US, t - WT("long"), 46)
    elif t < WT("in", 2):
        year("1867", WT("1867"), 11)
        if WT("almost") <= t < WT("then", 2):
            label(THOMAS, "St. Thomas", WT("almost"), -95)
            label(JOHN, "St. John", WT("two"), -95)
            actor("dip_offer", 540, 1310, 300, WT("almost"), "DEAL?", WT("bought"))
        elif t >= WT("then", 2):
            actor("gov_shock", 237, 1260, 295, WT("then", 2))
            if t < quake:
                actor("storm", 570, 734, 286, WT("hurricane"))
            elif t < WT("giant"):
                title("EARTHQUAKE!", quake, "r", 2)
            elif t < WT("American"):
                actor("wave", 605, 1240, 310, WT("giant"))
            else:
                actor(
                    "sen_stop" if t >= WT("maybe") else "sen_no",
                    715,
                    1310,
                    272,
                    WT("American"),
                    "MAYBE NOT.",
                    WT("maybe"),
                )
                title("US SENATE", WT("Senate"), "b", 2)
    elif t < WT("then", 5):
        year("1902", WT("1902"), 9.3)
        if t < WT("vote"):
            actor("mp_no", 710, 1180, 380, WT("they"), "NO!", WT("no"), True)
            if WT("tried") <= t < WT("half"):
                C.face(fr, *pos((9.4, 56.5)), 99, "worried")
            actor("mp_yes", 270, 1180, 380, WT("half"), "YES!", WT("Denmark", 3), True)
        else:
            k = C.ease((t - WT("vote")) / 0.35)
            actor("mp_yes", 270 - 73 * k, 1180, 380 - 53 * k, WT("half"))
            actor("mp_no", 710 + 83 * k, 1180, 380 - 53 * k, WT("they"))
            actor("scale", 499, 1130, 305, WT("vote"))
            for x, n, color in [(208, 1, (43, 140, 79)), (797, 2, DK)]:
                C.tag(fr, x, 702, "32", color, t - WT("thirty-two", n), 98)
            title("TIE" if t < WT("means") else "TIE = NO", WT("tie"), "r")
    elif t < WT("so"):
        if t < WW_END:
            title("WORLD WAR I", WT("first"), "r")
        elif t >= WT("right"):
            title("BRAND NEW CANAL", WT("right"), "b")
        if WT("war") <= t < WW_END:
            C.face(fr, *pos((-87, 39)), 84, "sweat" if t >= WT("nervous") else "worried")
            if t >= WT("Germany"):
                C.path_line(
                    fr, cam, [(9, 55), (-10, 52), (-30, 45), (-48, 34), THOMAS], DK, C.cl((t - WT("could")) / 0.65), 10, True
                )
                C.dot(fr, *pos(THOMAS), 17)
                label((10, 51), "GERMANY?", WT("Germany"), 40, (76, 66, 66))
                label(CPH, "DENMARK", WT("Denmark", 4), -80)
            actor("dip_nervous", 720, 1345, 280, WT("America", 2), "WHAT IF?", WT("if"))
        elif t >= WW_END:
            if t >= WT("next"):
                C.path_line(fr, cam, [(-79.7, 9.1), (-72, 14), THOMAS], DK, C.cl((t - WT("next")) / 0.7), 8, True)
                C.dot(fr, *pos(THOMAS), 17)
                label(THOMAS, "ISLANDS", WT("next"), -80)
                C.dot(fr, *pos((-79.7, 9.1)), 16)
                label((-79.7, 9.1), "PANAMA CANAL", WT("brand"), 100, US)
            C.put(fr, "sub", [620 - 260 * C.ease((t - WT("right")) / 2.6), 917], 0, 0, 145, WT("right"), flip=True)
    elif t < WT("Denmark", 5):
        year("1916", WT("1916"))
        actor("dip_offer", 734, 1200, 391, WT("1916"), "OFFER?", WT("offer"))
        if t >= WT("America", 3):
            C.face(fr, *pos((-95, 39)), 105, "happy")
        C.bigtext(fr, "$25,000,000", t - WT("twenty-five"), 4, 552, 128, C.YEL)
        actor("gold", 328, 1220, 172, WT("in", 4))
    elif t < WT("America", 4):
        if t < WT("but"):
            title("DENMARK VOTES", WT("held") + 0.35, "r")
            C.tag(fr, 540, 575, "DEC 1916", DK, t - WT("vote", 2), 40)
            actor("ballot", 297, 1170, 268, WT("vote", 2))
            actor("mp_yes", 718, 1180, 393, WT("held") + 0.35, "YES!", WT("yes"), True)
        else:
            actor("gov_proud", 283, 1160, 385, WT("but"), "ONE THING...", WT("asked"))
            actor("dip_note", 722, 1170, 365, WT("little", 2))
            title("A LITTLE NOTE", WT("one"))
            C.tag(fr, 540, 575, "SIGNED AUG 1916", US, t - WT("one"), 40)
    elif t < WT("on"):
        C.bigtext(fr, "ALL OF GREENLAND", t - WT("all"), 4, 244, 81)
        k = C.ease((t - WT("America", 4)) / 0.7)
        actor(
            "dip_sign" if t >= WT("signed") else "dip_note",
            722 - 489 * k,
            1170 + 135 * k,
            365 - 69 * k,
            WT("little", 2),
            "SIGNED!" if t >= WT("signed") else "FINE BY ME.",
            WT("mind"),
        )
        if t >= WT("spreads"):
            C.face(fr, *pos((-41, 74)), 98, "happy", t - WT("spreads"))
    elif t < WT("six"):
        title("31 MARCH", WT("thirty-first"))
        C.bigtext(fr, "1917", t - WT("1917"), 6, 559, 112)
        actor("sailor_salute" if t >= WT("up") else "sailor_rope", 304, 1245, 325, WT("1917"))
        if t >= WT("the", 9):
            us = t >= WT("American", 2)
            lift = (
                C.ease((t - WT("American", 2)) / 1.24) if us else 1 - C.ease((t - WT("came", 2)) / 0.78)
            )
            flag(fr, *pos(CROIX), us, 185, lift)
    elif t < WT("today"):
        title("SIX DAYS LATER", WT("six"))
        actor("sailor_salute", 738, 1180, 357, WT("six") + 0.7)
        if t >= WT("America", 6):
            C.face(fr, *pos((-95, 39)), 115, "worried")
        title("US JOINS WWI", WT("joined"), "b", 2)
    elif t < WT("three", 2):
        title("US VIRGIN ISLANDS", WT("US"), "b")
        C.put(fr, "woman_laugh", [264, 1230], 0, 0, 354, WT("US"), WT("cars") - 0.36)
        if WT("US") <= t < WT("cars") - 0.36:
            flag(fr, *pos(CROIX), True, 154, stars=50)
        if t >= WT("cars"):
            road(fr, C.ease((t - WT("cars")) / 0.4))
            actor("car", 760 - 460 * C.ease((t - WT("cars") - 0.3) / 1.8), 1192, 92, WT("cars"))
            title("KEEP LEFT!", WT("drive"), "y", 2)
    else:
        title("THREE ISLANDS", WT("three", 2), "b")
        title("ONE TIE", WT("one", 2), "r", 2)
        C.bigtext(fr, "$25,000,000", t - WT("twenty-five", 2), TOTAL, 850, 95, C.YEL)
        actor("gold", 765, 1345, 130, WT("gold", 3))
        actor("gov_coins", 215, 1345, 250, WT("three", 2), "WOULD YOU SELL?", WT("would"))


def audio():
    s = C.Sfx(TOTAL)
    for at, _, _, _, mode in C.KEYS[1:-1]:
        if mode == "lin" and not quake <= at < WT("then", 4):
            s.add("whoosh", at, d=1.0)
    for sound, cues in [
        (
            "pop",
            [
                WT("Thomas"),
                WT("John"),
                WT("Croix"),
                WT("flags"),
                WT("palm"),
                WT("thirty-two"),
                WT("thirty-two", 2),
                WT("note"),
                WT("cars"),
            ],
        ),
        (
            "thud",
            [
                WT("sold"),
                WT("1867"),
                WT("hit"),
                quake,
                WT("1902"),
                WT("tie"),
                WT("first"),
                WT("1916"),
                WT("twenty-five"),
                WT("1917"),
                WT("joined"),
                WT("three", 2),
                WT("one", 2),
                WT("twenty-five", 2),
            ],
        ),
        ("boing", [WT("wanted"), WT("maybe"), WT("half"), WT("nervous"), WT("left")]),
        ("ding", [WT("gold"), WT("gold", 2), WT("yes"), WT("signed"), WT("up"), WT("gold", 3)]),
    ]:
        for at in cues:
            s.add(sound, at, 0.75)
    s.add("waves", WT("giant"), 0.7, d=1.4)
    return s.write(os.path.join(S.out, "sfx.wav")), C.make_music(TOTAL, os.path.join(S.out, "music.wav"))


if __name__ == "__main__":
    C.main(S, audit_frame if sys.argv[1:2] == ["denetle"] else frame, audio, "danimarka_adalar")
