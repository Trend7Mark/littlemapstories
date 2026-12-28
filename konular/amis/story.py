"""Why Do the Amish Live Without Cars? Five-minute HORIZONTAL documentary (1920x1080), engine lms/belgesel.py + lms/belgesel_sahne.py.
python story.py kare 3.2 41 ...  |  python story.py video t0 t1 out.mp4     Plates: $PLAKA folder (araclar/belgesel).
Persecution (T_CR - T_FL): words and map only, no characters, no effects. Jakob Ammann is a name on screen, never drawn."""
import os, sys, json, math, functools, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np, cv2, shapely
from shapely.geometry import Polygon
import lms.belgesel as B, lms.belgesel_sahne as Z
from lms.belgesel_sahne import *
B.SPR[0] = os.path.join(HERE, "sprites"); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True); B.DAY[0] = True      # daylight look: painted farmland, sky and rooms instead of the dark studio
PLAKA = os.environ.get("PLAKA", os.path.join(OUT, "plaka")); at = finder(json.load(open(os.path.join(HERE, "words.json"))))
WHO = at("Who's inside it"); TE = WHO + 3.6; TOTAL = TE + 14.6
# ------------------------------------------------------------------ places and shapes
FARM = (-76.105, 40.045); LANCC, PHL, HAR, BAL, READ = (-76.305, 40.038), (-75.165, 39.953), (-76.884, 40.273), (-76.612, 39.290), (-75.93, 40.336)
ZUR, IXH, PALA, ALS, DET = (8.541, 47.376), (7.361, 49.232), (7.95, 49.40), (7.45, 48.40), (-83.046, 42.331)
@functools.lru_cache(None)
def G(n):
    if n == "ALS": return B.geo(Polygon([(7.58, 47.6), (7.55, 47.9), (7.6, 48.1), (7.75, 48.4), (8.0, 48.7), (8.2, 48.97), (7.9, 49.05), (7.45, 49.05), (7.2, 48.95), (7.1, 48.75), (7.3, 48.55), (7.15, 48.35), (7.1, 48.1), (6.9, 47.85), (7.0, 47.65), (7.2, 47.45), (7.5, 47.45)]))
    if n == "PAL": return B.geo(Polygon([(8.4, 49.62), (8.48, 49.3), (8.25, 49.0), (7.9, 49.05), (7.4, 49.15), (7.33, 49.35), (7.3, 49.6), (7.6, 49.77), (8.1, 49.74)]))
    return B.geo(shapely.from_wkb(ST[n])) if n in ST else B.geo(B.country(n))
ST = pickle.load(open(os.path.join(HERE, "eyalet.pkl"), "rb")); STN = [s for s in ST if s != "LANC"]
@functools.lru_cache(1)
def allst(): return B.geo(shapely.MultiLineString([shapely.get_coordinates(p.exterior) for s in STN for p in (lambda g: g.geoms if hasattr(g, "geoms") else [g])(shapely.from_wkb(ST[s])) if p.area > .02]))
def states(f, a=.45):
    if a <= .01: return
    g = allst()[0 if f.c.span < 9 else 1 if f.c.span < 50 else 2]; g = shapely.clip_by_rect(g, f.c.box[0], f.c.box[1], f.c.box[2], f.c.box[3]); m = np.zeros((H, W), np.uint8)
    q = [np.round(f.c.nn(np.array(l.coords)) * 16).astype(np.int32) for l in (g.geoms if hasattr(g, "geoms") else [g]) if not l.is_empty and "Line" in l.geom_type]
    cv2.polylines(m, q, False, 255, 1, cv2.LINE_AA, 4); f.over(m, (36, 33, 29), a)
EUR = ("Germany", "France", "Switzerland", "Austria", "Belgium", "Netherlands", "Luxembourg", "Italy")
def borders(f, a=.5):
    for n in EUR: f.outline(G(n), (36, 33, 29), a, 1)
def disc(f, lon, lat, km, col, a, w=3, fillk=.16, p=1.0, dash=False):
    """a circle on the ground (tilted with the map)"""
    if a <= .01 or p <= .003: return
    u = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi * p, 181); c = math.cos(math.radians(lat)); P = np.array([B.N(lon + km / (111.32 * c) * math.cos(x), lat + km / 110.6 * math.sin(-x)) for x in u]); q = np.round(np.clip(f.c.nn(P), -9000, 11000) * 16).astype(np.int32); m = np.zeros((H, W), np.uint8)
    if fillk and p > .7: z = np.array([B.N(lon + km / (111.32 * c) * math.cos(x), lat + km / 110.6 * math.sin(-x)) for x in np.linspace(0, 2 * math.pi, 181)]); cv2.fillPoly(m, [np.round(np.clip(f.c.nn(z), -9000, 11000) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); f.over(m, (255, 250, 222), a * min(1, fillk * 2.6) * (p - .7) / .3); m[:] = 0
    L = [q[i:i + 4] for i in range(0, 180, 6)] if dash else [q]
    cv2.polylines(m, L, False, 255, w + 4, cv2.LINE_AA, 4); f.over(m, INK, .35 * a); m[:] = 0; cv2.polylines(m, L, False, 255, w, cv2.LINE_AA, 4); f.over(m, col, a)
def strike(f, x0, x1, y, k, col=RUST, th=9):
    if k > 0: f.rule(x0, y, (x1 - x0) * eout(k), 1, col, th)
def big(f, x, y, s, size, k, col=CREAM, font="play", an="m"): f.text(x, y, s, size, k, col, font, an)
def move(f, n, x, y, h, a=1.0, flip=False, t=0.0): f.sprite(n, x, y, h, a, flip, t)
# ------------------------------------------------------------------ times
A2, A3, A4, A5, A6, A7 = at("But he may pay"), at("There's no telephone"), at("But there may be one"), at("And his house"), at("But his workshop"), at("So what exactly")
T1, T1b, T2 = at("These are the Old"), at("And no they"), at("One big reason"); T3 = at("Draw a circle"); HR, IN, NB, GV, EX = at("About as far as"), at("Inside it your"), at("the neighbor who helps"), at("Now give everyone"), at("The circle explodes")
WK, SHP, LV, WO, NE, DI = at("You can work"), at("Shop an hour"), at("Live an hour"), at("That is what the"), at("Not the engine"), at("The distance"); T4 = at("So in the early"); LN = at("their churches drew"); RI, OW = at("Riding in one"), at("Owning one")
T5, T6, T7 = at("But why would"), at("For that we"), at("In 1525"); FC, AN, T_CR, T_FL, CL = at("They believed faith"), at("Their enemies"), at("It was a crime"), at("Others fled"), at("They learned to")
T8, JA, SC, UB, AD, AM = at("Then in 1693"), at("A leader named"), at("Simple clothes"), at("Untrimmed beards"), at("And distance from"), at("Those who followed"); T9 = at("Many of them lived"); PL, OC, C7, C8 = at("and in the Palatinate"), at("But across the"), at("In the 1700s"), at("More followed"); T10, LAST, NON = at("And the ones"), at("The last Amish"), at("So today there")
T11, PD, ND, KG, OE, NS = at("But their language"), at("At home most"), at("Which is not"), at("It's a kind"), at("In older English"), at("The name stuck"); T12, UW, HQ, DS, HM = at("Now back to"), at("Usually it isn't"), at("And there's no"), at("The rules are set"), at("Small enough"); T13, Q2, TP, HU = at("When a new machine"), at("The question is"), at("A telephone in"), at("So in many")
T14, WI, RA, BT, SO, WS, AE = at("Electricity from the"), at("That's a wire"), at("And after the"), at("But a battery"), at("A solar panel"), at("Some workshops"), at("People even have"); T15, B1, B2, TRC, TW = at("And because every"), at("Here buggies"), at("There only a"), at("Here a tractor"), at("Good luck")
T16, RM, C16, RS, TV, FM, QU, DO, STAY, P85 = at("But what if you"), at("Remember faith"), at("At about sixteen"), at("It's called rumspringa"), at("TV shows"), at("For most"), at("And then comes"), at("Do you want"), at("So how many"), at("about eighty-five"); T17, SCH, LEA, HP = at("But staying close"), at("School usually"), at("And if you're baptized"), at("For some people")
T18, K19, K4, DB, MO, SE, CA, BO, PC = at("But look at"), at("Around 1900"), at("Today there are more"), at("and the number doubles"), at("Most live in"), at("But there are settlements"), at("in Canada"), at("and even in Bolivia"), at("A people without"); T19, CAN, BU, T20, HD = at("So why do the"), at("Because a car"), at("And they built"), at("Now draw your"), at("As far as")
NEAR = (-76.105, 40.046, .66, 30)
# ------------------------------------------------------------------ shots
CA0 = Track((-1, (-76.12, 40.055, .60, 34)), (T1 + .5, (-76.10, 40.055, .50, 34)))
def sA(t):
    f = Day(t, "morning"); k = lambda a, b: fade(t, a, b, .35, .35)
    chapter(f, t, .3, A3, "Lancaster County", "PENNSYLVANIA, USA", 110, 860)
    if t < A3 + .4:
        u = ease((t - A2) / .6); move(f, "eli_stand", 800 - 260 * u, 840, 620, 1 - ease((t - A2 - .35) / .4), t=t); x = 2200 - 1120 * eout((t - A2 - .1) / 1.6); move(f, "car_ride", x, 850, 400, ease((t - A2) / .3) * (1 - ease((t - A3) / .35)), True, t)
        big(f, 1330, 190, "Won't own one.", 78, k(.7, A2 + .1)); big(f, 1310, 190, "Will ride in one.", 78, k(A2 + .5, A3), GOLD)
    if A3 - .1 < t < A5 + .4:
        who(f, t, "eli_think", 540, 840, 600, A3, A5 - .1); a = k(A3 + .1, A4 + .2); f.sprite("telephone", 1310, 790, 430, a, t=t, shadow=False); big(f, 1310, 190, "Not in the kitchen.", 78, a); who(f, t, "phone_hut", 1310, 850, 560, A4 + .1, A5 - .1); big(f, 1310, 190, "At the end of the lane.", 78, k(A4 + .3, A5), GOLD)
    if t > A5 - .1:
        who(f, t, "farmhouse", 560, 840, 520, A5, A7 + .1); a = k(A5 + .3, A6 + .2); f.sprite("power_pole", 1310, 850, 560, a, t=0); big(f, 1310, 170, "Not connected.", 78, a); who(f, t, "workshop", 1310, 850, 560, A6 + .1, A7 + .1); big(f, 1310, 170, "Full of power tools.", 78, k(A6 + .3, A7 + .1), GOLD)
    who(f, t, "eli_think", 560, 900, 700, A7 + .1); big(f, 1290, 440, "So what is", 104, ease((t - A7 - .2) / .5)); big(f, 1290, 560, "the rule?", 104, ease((t - A7 - .5) / .5), GOLD); return f
def sB(t):
    f = Day(t, "morning")
    for i, (n, h, x) in enumerate((("elder", 590, 300), ("ruth", 560, 640), ("eli_stand", 590, 975), ("girl_teen", 520, 1290), ("boy_teen", 540, 1600))): who(f, t, n, x, 860, h, T1 + .05 + .12 * i)
    note(f, t, T1 + .5, T1b, "The Old Order Amish", W / 2, 110, 84, CREAM, "play"); note(f, t, T1b + .1, T2 + .3, "They don't think cars are evil", W / 2, 120, 70, GOLD, "gar"); return f
CB = Track((T2 - .5, (-79.5, 40.4, 19, 22)), (T3 + .5, (-78.6, 40.3, 15, 24)))
def sB2(t):
    f = Frame(CB(t), dim=.30, sat=.7); states(f, .35); k = ease((t - T2 - .05) / .6)
    f.text(W / 2, 330, "Why Do the Amish", 124, k, CREAM, "play", "m"); f.text(W / 2, 450, "Live Without Cars?", 124, k, CREAM, "play", "m"); f.rule(W / 2 - 170 * eout((t - T2 - .3) / .9), 618, 340 * eout((t - T2 - .3) / .9), k); f.text(W / 2, 642, "THE ANSWER IS ON THE MAP", 46, ease((t - T2 - .5) / .7), GOLD, "osw", "m", 7); return f
R0 = 13.0
CC = Track((T3 - .5, (-76.105, 40.046, .72, 30)), (GV + .6, NEAR), (EX + .15, (-76.105, 40.046, .68, 30)), (EX + 2.0, (-76.05, 39.93, 4.1, 26)), (T4 + .5, (-76.05, 39.93, 3.7, 26)))
LIFE = (("family", -.004, -.012, 250, "at", IN), ("school", -.088, .034, 190, "", at("your school")), ("worship", .092, .036, 200, "", at("your church")), ("barn", .088, -.052, 220, "", NB), ("barn_raising", -.082, -.050, 200, "", NB + .7))
def circle_life(f, t, k, t0=None, names=True):
    x, y = f.c.xy(*FARM); f.sprite("farmhouse", x + 8, y - 42, 210, k * (1 if t0 is not None else ease((t - T3 - .2) / .5)), t=0)
    for n, dx, dy, h, _, a in LIFE: X, Y = f.c.xy(FARM[0] + dx, FARM[1] + dy); u = k * (ease((t - a) / .45) if t0 is None else ease((t - t0) / .5)); f.sprite(n, X, Y + 60, h, u, t=t)
    if names and t0 is None:
        for w, dx, dy, a, up in (("parents", -.004, -.012, IN + .3, 95), ("school", -.088, .034, LIFE[1][5], 95), ("church", .092, .036, LIFE[2][5], 95), ("neighbors", -.082, -.050, NB + .8, 95), ("barn", .088, -.052, NB + .2, 95)): X, Y = f.c.xy(FARM[0] + dx, FARM[1] + dy); f.text(X, Y + up - 34, w, 38, k * ease((t - a) / .4), CREAM, "play", "m")
def sC(t):
    c = CC(t); f = Frame(c, dim=.12, sat=.95); near = 1 - ease((t - EX - .1) / .5); f.outline(G("LANC"), CREAM, .25 * (1 - near), 1); states(f, .4 * (1 - near))
    ex = ease((t - EX) / 1.5); km = R0 * max(1, c.span / .68 * (1 + .05 * ex)); p = ease((t - T3 - .3) / 1.9); disc(f, *FARM, km, GOLD, 1 - .45 * ex, 4, .14 * (1 - .5 * ex), p, dash=ex > .02)
    if near > .01:
        circle_life(f, t, near); note(f, t, HR + .1, IN, "As far as a horse can take you, and bring you home", W / 2, 60, 62, CREAM, "play")
        u = (t - HR) / 5.0
        if 0 < u < 1.4: a = -1.9 + 1.5 * u; X, Y = c.xy(FARM[0] + .150 * math.cos(a), FARM[1] + .114 * math.sin(a) ); f.sprite("buggy", X, Y + 16, 110, fade(t, HR, IN + 1.6), math.cos(a + math.pi / 2) < 0, 0)
        for i, (a, d) in enumerate(((.05, .0), (3.1, .15), (1.57, .3))): u = ease((t - GV - .3 - d) / 1.9); X, Y = c.xy(FARM[0] + (.145 + .09 * u) * math.cos(a), FARM[1] - (.098 + .06 * u) * math.sin(a)); f.sprite("car_ride", X, Y + 30, 120, near * ease((t - GV - .2 - d) / .3), math.cos(a) < 0, 0)
    far = ease((t - EX - 1.0) / .7) * (1 - ease((t - T4) / .4)); d0 = c.xy(*FARM); far > 0 and f.dot(*d0, far)
    for q, w, a, side in ((PHL, "work", WK, "r"), (HAR, "shop", SHP, "l"), (BAL, "live", LV, "l")): u = ease((t - a - .1) / 1.1); f.route(FARM, q, u, bend=.06, al=far, w=5); f.pin(*q, t, a + .7, w, "AN HOUR AWAY", side, far * (1 - .92 * ease((t - WO) / .5)), 66)
    dm = ease((t - WO - .1) / .7) * (1 - ease((t - T4) / .4))
    if dm > 0: f.grade(1 - .3 * dm, .62 * dm); big(f, W / 2, 400, "Not the engine.", 110, ease((t - NE) / .35) * dm); big(f, W / 2, 545, "The distance.", 130, ease((t - DI) / .35) * dm, GOLD); big(f, W / 2, 440, "What were they worried about?", 84, fade(t, WO + .1, NE - .05, .4, .3))
    return f
CITY = [(-74.0, 40.7), (-87.6, 41.9), (-75.16, 39.95), (-81.7, 41.5), (-80.0, 40.44), (-84.5, 39.1), (-86.16, 39.77), (-78.9, 42.9), (-77.0, 38.9), (-71.06, 42.36), (-90.2, 38.63), (-76.6, 39.3), (-82.99, 39.96)]
CD = Track((T4 - .5, (-80.5, 40.3, 21, 22)), (RI + .5, (-80.3, 40.3, 18.5, 22)))
def sD(t):
    f = Frame(CD(t), sat=.9); states(f, .4)
    for i, q in enumerate(CITY): u = ease((t - T4 - .5 - .13 * i) / 1.8); f.route(DET, q, u, bend=.12, w=3, col=CREAM, al=.7); x, y = f.c.xy(*q); f.glow(x, y, 26, GOLD, .7 * ease((u - .9) / .1))
    chapter(f, t, T4 + .2, LN, "Early 1900s", "CARS SPREAD ACROSS AMERICA"); u = cl((t - T4) / 7.5); f.sprite("car_old", 1050 + 700 * u, 960, 230, fade(t, T4 + .2, LN + .2), t=t * 6)
    k = fade(t, LN, RI + .3); f.fill(G("LANC"), GOLD, .6 * k, 1, 3); X, Y = f.c.xy(*FARM); f.glow(X, Y, 150, GOLD, .5 * k); f.band(k); f.text(110, 850, "Their churches drew a line.", 74, k); f.rule(112, 836, 760 * eout((t - LN - .2) / .9), k, RUST, 6); return f
def sD2(t):
    f = Day(t, "day"); a, b = RI, OW; who(f, t, "car_ride", 520, 800, 430, a - .1); big(f, 520, 850, "Riding in one", 60, ease((t - a) / .4)); big(f, 520, 200, "Usually fine", 84, ease((t - at("Usually fine")) / .3), GOLD)
    f.rule(958, 260, 4, ease((t - b + .2) / .4) * .7, GOLD, 520); who(f, t, "car_old", 1400, 800, 380, b - .1); big(f, 1400, 850, "Owning one", 60, ease((t - b) / .4)); big(f, 1400, 200, "No", 84, ease((t - at("Owning one No") - .75) / .25), (214, 110, 84)); return f
def sE(t):
    f = Day(t, "room"); who(f, t, "worship", W / 2, 960, 640, T5 + .1); note(f, t, T5 + .2, T6 + .4, "Why would a church decide about cars?", W / 2, 140, 74, CREAM, "play"); return f
CE = Track((T6 - .5, (-60, 41, 82, 18)), (T6 + 3.2, (8.35, 47.55, 5.6, 26)), (T_CR, (8.35, 47.45, 4.4, 28)), (T_FL + 1.2, (7.75, 47.5, 5.2, 26)), (T8 + .5, (7.75, 47.6, 4.9, 26)))
def sF(t):
    d = ease((t - T_CR) / 1.0) * (1 - ease((t - T_FL) / 1.2)); f = Frame(CE(t), dim=.45 * d, sat=1 - .6 * d); borders(f, .55); f.outline(G("Switzerland"), GOLD, .8 * ease((t - T6 - 2.6) / .6) * (1 - .6 * d), 2)
    chapter(f, t, T6 + .3, T7 - .5, "About 500 years back", "TO SWITZERLAND"); f.pin(*ZUR, t, T7 + .3, "Zurich", "SWITZERLAND", "r", 1 - d, 60); k = fade(t, T7 + .1, FC, .5, .4); f.band(fade(t, T7, T_CR)); f.text(110, 800, "1525", 170, k, GOLD); f.text(116, 965, "A SMALL GROUP BEGINS BAPTIZING ADULTS", 30, k, CREAM, "osw", "l", 2)
    x, y = f.c.xy(*ZUR); who(f, t, "villagers_1525", 520, 720, 440, T7 + .5, T_CR - .1); k = fade(t, FC + .1, AN, .4, .3); f.text(110, 850, "Faith had to be a choice.", 74, k); f.text(113, 950, "And a baby can't choose.", 58, k * ease((t - at("and a baby")) / .4), GOLD, "play")
    k = fade(t, AN + .1, T_CR, .4, .3); f.text(110, 850, "Anabaptists", 84, k * ease((t - at("Anabaptists")) / .3)); f.text(113, 955, "“the re-baptizers”", 54, k * ease((t - at("the re-baptizers")) / .3), GOLD, "gar")
    f.text(W / 2, 520, "Many hundreds were executed", 70, fade(t, at("Across Europe"), T_FL - .1, .8, .6), CREAM, "play", "m")
    for i, q in enumerate(((7.75, 46.93), (7.05, 47.22), (7.0, 48.1), (7.55, 49.2), (9.6, 48.4))): u = ease((t - T_FL - .1 - .25 * i) / 2.2); f.route(ZUR, q, u, bend=.07, w=4, col=CREAM, al=.85); X, Y = f.c.xy(*q); f.glow(X, Y, 34, (255, 214, 140), .8 * ease((u - .9) / .1)); f.glow(X, Y, 8, (255, 244, 214), ease((u - .9) / .1))
    who(f, t, "family_flee", 1690, 900, 400, T_FL + .3, CL + 5.5, False); k = fade(t, CL + .1, T8 + .3); f.band(k); f.text(110, 850, "Close together.", 74, k); f.text(113, 948, "A little apart from the world.", 52, k * ease((t - at("and a little apart")) / .4), GOLD, "gar"); return f
def sG(t):
    f = Day(t, "grey"); k = fade(t, T8 + .1, JA, .4, .3); big(f, W / 2, 240, "1693", 220, k, GOLD); s = ease((t - T8 - 1.0) / 1.0); q = 1 - ease((t - JA) / .4)
    move(f, "villagers_1525", 760 - 210 * s, 900, 400, q * ease((t - T8) / .4), t=t); j = ease((t - JA + .1) / .9); move(f, "couple_1700", (1160 + 210 * s) * (1 - j) + 1560 * j, 900, 400 + 160 * j, ease((t - T8) / .4) * (1 - ease((t - AM + .1) / .4)), t=t); f.rule(959, 520, 3, .8 * s * q, GOLD, 380)
    k = fade(t, JA + .1, AM, .5, .3); f.text(150, 120, "Jakob Ammann", 104, k); f.text(154, 258, "wanted stricter rules", 56, k, GOLD, "gar"); f.text(1560, 940, "HIS FOLLOWERS", 30, k, GOLD, "osw", "m", 4)
    for w, a, y in (("Simple clothes", SC, 370), ("Untrimmed beards", UB, 460), ("Distance from promise-breakers", AD, 550)): u = k * ease((t - a) / .35); f.rule(156, y + 38, 36, u, GOLD, 4); f.text(214, y, w, 52, u)
    k = ease((t - AM - .1) / .4); z = at("the Amish", 4) if False else at("Those who followed Ammann became the Amish", end=True) - .55; big(f, W / 2, 330, "Ammann", 150, k * (1 - .65 * ease((t - z) / .4))); f.rule(W / 2 - 60, 560, 120, ease((t - z) / .4), GOLD, 4); big(f, W / 2, 610, "Amish", 210, ease((t - z) / .35), GOLD); return f
PHI = (-75.15, 39.95)
SEA = [PALA, (6.8, 51.2), (4.2, 51.95), (1.6, 51.0), (-1.5, 50.1), (-6.5, 49.0), (-18, 48.6), (-32, 46.8), (-46, 43.6), (-58, 41.2), (-68, 39.6), (-73.6, 38.5), (-75.05, 38.9), (-75.45, 39.5), PHI]      # down the Rhine, through the Channel, up the Delaware
@functools.lru_cache(1)
def sea_path():                                # evenly spaced points of a smooth curve through SEA (projected)
    from scipy.interpolate import PchipInterpolator
    P = np.array([B.N(*q) for q in SEA]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, d[-1], 400); return np.stack([PchipInterpolator(d, P[:, i])(u) for i in (0, 1)], 1)
_route = Frame.route
def route(s, a, b, p, col=GOLD, al=1.0, bend=.18, w=4, head=True, trail=None):
    if a != PALA or b != PHI: return _route(s, a, b, p, col, al, bend, w, head, trail)
    if p <= 0 or al <= 0: return
    w = max(2, round(w * .7)); Q = np.clip(s.c.nn(sea_path()[:max(2, round(min(p, 1) * 400))]), -4000, 6000); q = [np.round(Q * 16).astype(np.int32)]; m = np.zeros((B.H, B.W), np.uint8); cv2.polylines(m, q, False, 255, w + 3, cv2.LINE_AA, 4); s.over(m, INK, .35 * al); m[:] = 0; cv2.polylines(m, q, False, 255, w, cv2.LINE_AA, 4); s.over(m, col, .95 * al); return tuple(Q[-1])
Frame.route = route
@functools.lru_cache(4)
def lane_mask(x0, y0, x1, y1, w0, w1):         # a worn dirt lane on the grass, wider toward the viewer
    u = np.linspace(0, 1, 60); x = x0 + (x1 - x0) * u ** 1.25 - (x1 - x0) * .17 * np.sin(u * math.pi); y = y0 + (y1 - y0) * u; w = w0 + (w1 - w0) * u; m = np.zeros((B.H, B.W), np.uint8); cv2.fillPoly(m, [np.int32(np.r_[np.c_[x, y - w * .45], np.c_[x, y + w * .45][::-1]])], 255, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 3).astype(np.float32); n = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (B.H, B.W)).astype(np.float32), (0, 0), 3); return (m * np.clip(.92 + n * 1.2, .6, 1)).astype(np.uint8)
@functools.lru_cache(4)
def lane_soft(p): x = np.arange(B.W, dtype=np.float32)[None]; return (lane_mask(*p) * np.clip((p[2] - x) / ((p[2] - p[0]) * .3), 0, 1) ** .7).astype(np.uint8)      # the far end melts into the grass
def lane(f, p, a=1.0, soft=False): a > .01 and f.over(lane_soft(p) if soft else lane_mask(*p), (206, 182, 142), a)
CH = Track((T9 - .5, (7.7, 48.6, 5.6, 26)), (OC - .2, (7.8, 48.8, 4.9, 26)), (OC + 2.4, (-35, 46, 102, 16)), (C8 - .3, (-36, 46, 100, 16)), (C8 + 1.7, (-80.6, 40.4, 13.5, 24)), (T10 + .5, (-80.8, 40.4, 12.6, 24)))
def sH(t):
    f = Frame(CH(t), sat=.95); w = f.c.span; eu = 1 - ease((w - 14) / 22) if t < C7 else 0; us = ease((t - C8 - .6) / .8); borders(f, .5 * eu); states(f, .5 * us)
    for n, p, a, s in (("ALS", ALS, at("in Alsace"), "TODAY IN FRANCE"), ("PAL", PALA, PL + .3, "GERMANY")): k = eu * ease((t - a) / .5); f.fill(G(n), (196, 158, 96), .42 * k, .9, 2, 2); x, y = f.c.xy(*p); k *= 1 - ease((t - OC + .3) / .35); f.text(x, y - 46, "Alsace" if n == "ALS" else "Palatinate", 56, k, CREAM, "play", "m"); f.text(x, y + 26, s, 28, k, CREAM, "osw", "m", 2)
    who(f, t, "couple_1700", 1560, 900, 430, T9 + .4, OC); k = fade(t, at("Pennsylvania promised"), C7 + .1); f.band(fade(t, OC + .6, C8)); f.text(110, 850, "Religious freedom.", 74, k); f.text(113, 948, "And farmland.", 54, k * ease((t - at("And farmland")) / .35), GOLD, "gar")
    g = ease((w - 30) / 30)
    if t > OC and t < C8 + 1.8:
        k = 1 - ease((t - C8 - .9) / .6); f.route(PALA, PHI, ease((t - OC - 1.4) / 2.6), bend=.16, w=4, al=.45 * k); q = f.route(PALA, PHI, ease((t - C7) / (C8 - C7 + .1)), bend=.16, w=5, al=k); X, Y = f.c.xy(*PHI); f.pin(*PHI, t, at("Pennsylvania promised"), "Pennsylvania", "", "d", g, 50)
        if q: f.sprite("ship", q[0], q[1] + 50, 150, g * fade(t, C7 + .35, C8 - .1), t=t)
    chapter(f, t, C7 + .1, C8 + .1, "The 1700s", "AMISH FAMILIES CROSS THE ATLANTIC")
    for n, p, l, a in (("PA", (-77.6, 41.45), "Pennsylvania", C8 + .5), ("OH", (-82.7, 40.35), "Ohio", at("to Ohio")), ("IN", (-86.2, 40.1), "Indiana", at("and Indiana"))): k = ease((t - a) / .5) * us; f.fill(G(n), (196, 158, 96), .36 * k, .9, 2); x, y = f.c.xy(*p); f.text(x, y - 34, l, 48, k, CREAM, "play", "m")
    f.route((-76.2, 40.2), (-81.6, 40.5), ease((t - at("to Ohio") + .4) / .8), bend=.2, w=5, al=us); f.route((-81.6, 40.5), (-85.2, 40.7), ease((t - at("and Indiana") + .2) / .8), bend=.2, w=5, al=us); chapter(f, t, C8 + .9, T10, "The 1800s", "MORE FAMILIES, FARTHER WEST"); return f
LAMP = [(7.2, 47.0), (7.1, 47.3), (6.9, 47.6), (7.35, 48.1), (7.5, 48.5), (7.25, 48.75), (7.7, 48.9), (7.9, 49.2), (8.3, 49.35), (8.7, 49.8), (8.9, 50.4), (9.2, 50.7), (10.6, 48.9), (11.6, 48.4), (6.3, 48.6), (8.0, 49.6)]
CJ = Track((T10 - .5, (8.6, 48.8, 9.5, 22)), (T11 + .5, (8.3, 49.0, 7.4, 22)))
def sI(t):
    e = ease((t - LAST - .5) / 1.6); n = ease((t - NON) / .8); f = Frame(CJ(t), dim=.28 + .22 * n, sat=.7 - .4 * n); borders(f, .45)
    for i, q in enumerate(LAMP): off = at("Little by little") + i * (LAST - at("Little by little") + .6) / len(LAMP); k = ease((t - T10) / .6) * (1 - ease((t - off) / .9)); x, y = f.c.xy(*q); f.glow(x, y, 46, (255, 206, 130), .8 * k); f.glow(x, y, 10, (255, 244, 214), k)
    z = at("came to an end") + 1.2; k = ease((t - T10) / .6) * (1 - ease((t - z) / 1.0)); x, y = f.c.xy(*IXH); f.glow(x, y, 60, (255, 206, 130), .9 * k); f.glow(x, y, 12, (255, 244, 214), k); f.pin(*IXH, t, LAST + .3, "Ixheim", "GERMANY", "r", 1 - ease((t - NON + .5) / .5), 54); note(f, t, T10 + .3, LAST - .1, "They joined other churches", W / 2, 940, 56, CREAM)
    f.text(110, 800, "1937", 170, fade(t, LAST + .4, NON, .5, .4), GOLD); f.text(116, 965, "THE LAST AMISH CONGREGATION IN EUROPE ENDS", 30, fade(t, LAST + .4, NON, .5, .4), CREAM, "osw", "l", 2); big(f, W / 2, 430, "No Amish communities", 100, n); big(f, W / 2, 550, "are left in Europe.", 100, n, GOLD); return f
CK = Track((T11 - .5, (7.6, 51.0, 14, 22)), (T12 + .5, (7.6, 50.9, 12.6, 22)))
def sJ(t):
    f = Frame(CK(t), dim=.22, sat=.75); borders(f, .45); x0 = 1420; k = ease((t - PD - .6) / .5); note(f, t, T11 + .2, PD + .3, "But their language made the trip", W / 2, 440, 84, CREAM, "play")
    who(f, t, "ruth", 1500, 990, 440, PD + .2); who(f, t, "eli_stand", 1765, 990, 470, PD + .35); big(f, x0, 110, "Pennsylvania Dutch", 88, k)
    nd = ease((t - ND) / .4); kg = ease((t - KG) / .5); x, y = f.c.xy(5.55, 52.3); f.fill(G("Netherlands"), (150, 96, 80), .5 * nd * (1 - .6 * kg), .9, 2); f.text(x, y - 40, "Netherlands", 44, nd * (1 - .5 * kg), CREAM, "play", "m"); strike(f, x - 125, x + 125, y - 8, (t - at("Which is not Dutch", end=True) + .3) / .35)
    f.fill(G("Germany"), (178, 152, 106), .18 * kg, .5, 1); f.fill(G("PAL"), (220, 176, 100), .75 * ease((t - at("and its closest")) / .6), 1, 3); x, y = f.c.xy(*PALA); f.text(x - 135, y - 34, "Palatinate", 60, ease((t - at("and its closest") - .3) / .5), GOLD, "play", "r")
    f.text(x0, 232, "a kind of German", 56, kg * (1 - ease((t - OE) / .3)), GOLD, "gar", "m"); f.text(x0, 232, "older English: “Dutch” = German speakers", 48, ease((t - OE - .3) / .4), GOLD, "gar", "m"); return f
HOMES = np.random.default_rng(21).uniform((-1, -1), (1, 1), (60, 2)); HOMES = np.array([h for h in HOMES if h[0] ** 2 + h[1] ** 2 < 1 and h[0] ** 2 + h[1] ** 2 > .05]); _k = []
for h in HOMES:
    if all((h[0] - g[0]) ** 2 + ((h[1] - g[1]) * .9) ** 2 > .029 for g in _k): _k.append(h)
HOMES = sorted(_k[:30], key=lambda h: -h[1])
CL2 = Track((DS - .5, (-76.145, 40.045, .37, 32)), (T13 + .5, (-76.145, 40.045, .34, 32)))
def sK(t):
    f = Day(t, "room"); a = at("the Ordnung"); note(f, t, T12 + .1, a, "Back to the rules", W / 2, 440, 90, CREAM, "play"); k = fade(t, a, HQ + .1, .4, .3); f.text(900, 300, "Ordnung", 170, k); f.rule(908, 540, 200 * eout((t - a - .3) / .8), k); f.text(905, 560, "“order”", 74, k * ease((t - at("German for order") - .3) / .4), GOLD, "gar"); f.text(905, 690, "usually not written down", 50, k * ease((t - UW) / .4), CREAM, "gar"); who(f, t, "elder", 520, 930, 660, a - .1, HQ + .1)
    big(f, W / 2, 360, "No headquarters.", 110, ease((t - HQ - .3) / .35)); big(f, W / 2, 510, "No president.", 110, ease((t - at("No Amish president")) / .35), GOLD); return f
def sK2(t):
    f = Frame(CL2(t), sat=.95); disc(f, *FARM, 6.6, GOLD, .9 * ease((t - DS) / .6), 3, .10); f.outline(G("LANC"), CREAM, .2, 1); m = 1 - ease((t - HM) / .4)
    for i, h in enumerate(HOMES): X, Y = f.c.xy(FARM[0] + h[0] * .070, FARM[1] + h[1] * .053); f.sprite("farmhouse", X, Y + 40, 88, ease((t - DS - .6 - i * .07) / .3) * (.45 + .55 * m), t=0)
    f.band(1.0); chapter(f, t, DS + .2, HM + .1, "One church district", "ABOUT 20 TO 40 FAMILIES"); who(f, t, "worship", W / 2, 900, 520, HM); note(f, t, HM + .4, T13, "Worship in somebody's home", W / 2, 955, 58, GOLD); return f
def sL(t):
    f = Day(t, "room"); k = 1 - ease((t - TP + .1) / .4); who(f, t, "elder", 420, 920, 620, T13 + .1, TP); m = at("is it modern"); big(f, 1180, 300, "“Is it modern?”", 100, k * ease((t - m) / .3) * (1 - .55 * ease((t - Q2) / .4))); strike(f, 850, 1510, 372, (t - Q2 + .1) / .4 if t < TP - .1 else 0); big(f, 1180, 500, "“What will it do to us?”", 100, k * ease((t - at("what will it do")) / .3), GOLD)
    q = 1 - ease((t - HU - .1) / .4); f.sprite("family", 560, 920, 560, q * ease((t - TP) / .4), t=t); r = 3 * math.sin(t * 34) * (t < HU); f.sprite("telephone", 1330 + r, 820, 470, q * ease((t - TP - .1) / .4), t=0, shadow=False); note(f, t, at("It can interrupt"), HU + .1, "It can interrupt dinner", W / 2, 110, 84, GOLD, "play"); return f
CM = Track((HU - .5, (-76.10, 40.05, .24, 34)), (T14 + .5, (-76.095, 40.05, .21, 34)))
def sL2(t):
    f = Day(t, "day"); q = ease((t - HU - .2) / .5); f.sprite("farmhouse", 430, 780, 470, q, t=0); sh = at("into a hut"); f.sprite("farmhouse", 1530, 706, 170, ease((t - at("sometimes shared")) / .4), t=0); f.sprite("farmhouse", 1740, 850, 280, ease((t - at("sometimes shared") - .2) / .4), True, t=0)
    lane(f, (560, 744, 1100, 872, 16, 74), ease((t - HU - .6) / .8), True)
    f.sprite("phone_hut", 1130, 880, 470, ease((t - sh + .1) / .4), t=0); f.band(1.0); note(f, t, HU + .3, sh + 1.0, "Outside, at the end of the lane", W / 2, 965, 58); note(f, t, at("sometimes shared"), T14 + .3, "Sometimes shared by several families", W / 2, 965, 58, GOLD); return f
def sM(t):
    f = Day(t, "day"); ro = ease((t - WS + .15) / .35)
    if ro > 0: f.a = cv2.addWeighted(f.a, 1 - ro, Day(t, "room").a, ro, 0)      # the workshop stands indoors
    q = 1 - ease((t - BT + .1) / .4); q0, q = q, q * (1 - ease((t - RA + .1) / .35))      # the wire leads indoors: radio and television stand in the room
    if t < BT + .4:
        f.sprite("power_pole", 300, 900, 660, q * ease((t - T14) / .4), t=0); f.sprite("farmhouse", 1040, 900, 540, q * ease((t - T14 - .2) / .4), t=0); p = ease((t - WI) / 1.6); u = np.linspace(0, p, 60); P = np.stack([408 + 452 * u, 336 + 139 * u + 130 * np.sin(np.pi * u) * .8], -1); m = np.zeros((H, W), np.uint8)
        if p > .01: cv2.polylines(m, [np.round(P * 16).astype(np.int32)], False, 255, 7, cv2.LINE_AA, 4); f.over(m, (18, 16, 15), .95 * q); f.glow(*P[-1], 60, (255, 214, 120), .8 * q)
        note(f, t, WI + .2, RA, "A wire from the outside world", W / 2, 110, 74, CREAM, "play"); f.sprite("radio_tv", 1620, 900, 290, q0 * ease((t - at("the radio and")) / .4), t=0); note(f, t, RA + .1, BT, "Then the radio. Then the television.", W / 2, 110, 74, CREAM, "play")
    who(f, t, "solar", W / 2, 860, 520, BT, WS + .1); note(f, t, BT + .1, WS, "A battery? A solar panel?", W / 2, 130, 80, CREAM, "play"); note(f, t, at("In many communities"), WS, "In many communities, that's fine", W / 2, 920, 60, GOLD)
    who(f, t, "workshop", 620, 940, 700, WS + .1); k = ease((t - WS - .3) / .4); f.text(930, 330, "Compressed air", 88, k); f.text(934, 450, "runs the tools", 56, k, GOLD, "gar"); f.text(930, 600, "“Amish electricity”", 78, ease((t - at("Amish electricity")) / .3), GOLD); return f
CN = Track((T15 - .5, (-76.11, 40.05, .42, 32)), (T16 + .5, (-76.10, 40.05, .36, 32)))
def sN(t):
    f = Frame(CN(t), dim=.05); y = np.linspace(-20, H + 20, 40); x = 960 + 26 * np.sin(y / 210); m = np.zeros((H, W), np.uint8); q = [np.round(np.stack([x, y], -1) * 16).astype(np.int32)]; k = ease((t - T15 - .2) / .6); cv2.polylines(m, q, False, 255, 46, cv2.LINE_AA, 4); m[:] = (m * np.maximum(np.clip((np.arange(H) - 190) / 170, 0, 1), ease((t - B1) / .5))[:, None]).astype(np.uint8); f.over(m, (58, 54, 50), .85 * k); m[:] = 0; [cv2.polylines(m, [q[0][i:i + 2]], False, 255, 4, cv2.LINE_AA, 4) for i in range(0, 38, 3)]; m[:] = (m * np.maximum(np.clip((np.arange(H) - 190) / 170, 0, 1), ease((t - B1) / .5))[:, None]).astype(np.uint8); f.over(m, (226, 200, 130), .8 * k)
    s = 1 - ease((t - TRC + .1) / .4); note(f, t, T15 + .3, B1 - .1, "Every district decides for itself", W / 2, 110, 78, CREAM, "play"); f.sprite("elder", 480, 820, 400, k * (1 - ease((t - B1) / .4)), t=t); f.sprite("elder", 1440, 820, 400, k * (1 - ease((t - B1) / .4)), True, t=t); f.band(1.0)
    f.text(480, 110, "HERE", 40, ease((t - B1) / .3), GOLD, "osw", "m", 6); f.text(1440, 110, "ACROSS THE ROAD", 40, ease((t - B2) / .3) * s, GOLD, "osw", "m", 6)
    a, b = s * ease((t - B1) / .4), s * ease((t - B2) / .4); f.sprite("buggy", 480, 760, 370, a, t=0); f.glow(745, 640, 70, (255, 240, 190), .0); f.glow(236, 640, 80, (255, 90, 70), .9 * a); m[:] = 0; cv2.circle(m, (236, 640), 13, 255, -1, cv2.LINE_AA); f.over(m, (60, 26, 22), a); m[:] = 0; cv2.circle(m, (236, 640), 9, 255, -1, cv2.LINE_AA); f.over(m, (255, 74, 54), a); big(f, 480, 850, "electric lights", 60, a); f.sprite("buggy", 1420, 760, 370, b, t=0); f.sprite("lantern", 1150, 700, 165, b, t=0, shadow=False); f.glow(1150, 640, 120, (255, 190, 90), .55 * b); big(f, 1420, 850, "only a lantern", 60, b)
    c = ease((t - TRC) / .4); jig = 5 * abs(math.sin(t * 13)) * ease((t - TW) / .3); f.sprite("tractor", 480, 780 - jig, 400, c, t=0); big(f, 480, 850, "a tractor is fine", 60, c); big(f, 480, 930, "with steel wheels", 50, ease((t - at("if it has")) / .4), GOLD, "gar"); big(f, 1440, 420, "Good luck", 84, ease((t - TW) / .3)); big(f, 1440, 530, "driving that to town.", 60, ease((t - TW - .3) / .3), GOLD, "gar"); return f
def sO(t):
    f = Day(t, "day"); y = at("and you want the"); who(f, t, "boy_teen", 640, 930, 640, T16 + .1, y); who(f, t, "choice", 640, 930, 650, y, C16 + .1); f.text(980, 330, "What if you grow up Amish", 66, fade(t, T16 + .2, RM, .4, .3)); f.text(980, 440, "and you want the car?", 66, fade(t, y, RM, .3, .3), GOLD); k = fade(t, RM + .1, C16, .4, .3); f.text(980, 380, "Faith has to be", 92, k); f.text(980, 500, "a choice.", 92, k, GOLD)
    k = fade(t, C16 + .1, TV, .4, .3); f.text(960, 160, "Age 16", 60, k * (1 - ease((t - RS) / .3)), GOLD, "play", "m"); rs = at("rumspringa"); big(f, W / 2, 110, "rumspringa", 120, k * ease((t - rs) / .3)); big(f, W / 2, 262, "“running around”", 58, k * ease((t - at("running around")) / .3), GOLD, "gar"); who(f, t, "girl_teen", 1210, 950, 560, C16 + .2, TV); who(f, t, "boy_teen", 760, 950, 590, C16 + .1, TV)
    w = fade(t, TV, FM, .3, .3); f.sprite("tv", W / 2, 920, 580, w, t=0); X, Y = W / 2 - 45, 530
    if w > .02:
        for i in range(5): a = t * 5 + i * 1.26; f.glow(X + 90 * math.cos(a), Y + 60 * math.sin(a * 1.3), 90, ((255, 120, 90), (120, 200, 255), (255, 220, 120), (170, 120, 255), (120, 255, 170))[i], .55 * w)
    note(f, t, TV + .2, FM, "One wild party?", W / 2, 130, 84, CREAM, "play")
    for n, x, h, a, l in (("singing", 400, 420, at("singing volleyball") - .1, "singing"), ("volleyball", 980, 430, at("volleyball and") - .1, "volleyball"), ("couple", 1530, 430, at("and finding someone"), "finding someone to marry")):
        e = QU - .05
        if n != "couple": who(f, t, n, x, 800, h, a, e)
        else: who(f, t, "boy_teen", x - 110, 800, h, a, e); who(f, t, "girl_teen", x + 110, 800, h - 15, a + .1, e)
        f.text(x, 840, l, 54, fade(t, a, e, .35, .3), GOLD, "gar", "m")
    return f
def sP(t):
    f = Day(t, "evening"); q = 1 - ease((t - STAY + .1) / .4); who(f, t, "choice", 480, 930, 680, QU + .05, STAY); f.text(880, 240, "Do you want to be baptized,", 66, q * ease((t - DO) / .4)); f.text(880, 340, "and promise to keep the rules?", 66, q * ease((t - at("and promise to")) / .4)); f.text(880, 500, "Or not?", 100, q * ease((t - at("Or not")) / .25), GOLD)
    k = ease((t - STAY) / .4); big(f, W / 2, 110, "How many stay?", 80, k); p = ease((t - P85) / .4); big(f, W / 2, 690, "about 85%", 190, p, GOLD); big(f, W / 2, 925, "on average", 50, p, CREAM, "gar")
    for i in range(20): a = ease((t - STAY - .2 - i * .03) / .3); g = i < 17; f.sprite("boy_teen" if i % 2 else "girl_teen", 270 + (i % 10) * 153, 450 + (i // 10) * 215, 190, a * (1 if g else 1 - .72 * p), t=t)
    return f
def sQ(t):
    f = Day(t, "grey"); note(f, t, T17 + .1, SCH, "Staying close comes at a cost", W / 2, 440, 90, CREAM, "play"); k = fade(t, SCH, LEA, .4, .3); f.sprite("school", 620, 880, 520, k, t=0); f.text(1060, 380, "School usually ends", 72, k); f.text(1060, 480, "after eighth grade", 72, k, GOLD)
    lv = at("and then you leave"); u = eout((t - lv) / 5.5); who(f, t, "couple_apart", 480, 900, 560, LEA + .1); f.sprite("leaving", 860 + 640 * u, 900, 520, ease((t - LEA - .2) / .5), t=t); d = ease((t - at("even your own family")) / .8); note(f, t, at("even your own family"), HP, "Even your own family may keep its distance", W / 2, 140, 66, CREAM, "play"); note(f, t, HP + .1, T18 + .2, "For some, a very high price", W / 2, 140, 70, GOLD, "play"); return f
@functools.lru_cache(1)
def dots():
    r = np.random.default_rng(3); o = []; 
    for s, n, c, sd in (("PA", 95, (-76.6, 40.3), 1.1), ("OH", 100, (-81.7, 40.6), .9), ("IN", 70, (-85.6, 41.0), .9)):
        g = shapely.from_wkb(ST[s]).buffer(-.12); k = 0
        while k < n:
            p = (r.normal(c[0], sd), r.normal(c[1], sd * .55))
            if shapely.contains_xy(g, *p): o.append((p, r.random())); k += 1
    return sorted(o, key=lambda q: q[1])
FAR = [(-63.2, -17.4), (-75.2, 44.6), (-77.0, 42.8), (-79.0, 42.3), (-90.7, 43.7), (-89.5, 44.4), (-85.4, 41.9), (-84.9, 43.6), (-92.6, 39.8), (-93.4, 37.4), (-87.3, 36.8), (-85.0, 37.4), (-87.4, 35.2), (-91.9, 43.5), (-91.7, 42.6), (-92.0, 40.8), (-95.2, 38.0), (-88.5, 39.7), (-81.0, 38.0), (-78.6, 37.2), (-69.5, 45.6), (-80.9, 42.8), (-80.9, 43.6)]   # New York, Wisconsin, Michigan, Missouri, Kentucky, Tennessee, Minnesota, Iowa, Kansas, Illinois, West Virginia, Virginia, Maine, Ontario
CS = Track((T18 - .5, (-81.0, 40.7, 15, 22)), (SE - .2, (-81.0, 40.7, 13.6, 22)), (CA + .5, (-82, 17, 158, 0)), (PC + .5, (-82, 17, 156, 0)), (PC + 2.2, (-81.0, 40.8, 14, 22)), (T19 + .5, (-81.0, 40.8, 13.4, 22)))
def sR(t):
    f = Frame(CS(t), dim=.12, sat=.85); w = f.c.span; states(f, .5); far = ease((w - 18) / 14)
    for n, p, l in (("PA", (-77.7, 41.75), "Pennsylvania"), ("OH", (-82.8, 39.55), "Ohio"), ("IN", (-86.3, 39.55), "Indiana")): k = ease((t - MO - .5) / .6); f.fill(G(n), (196, 158, 96), .30 * k, .9, 2); x, y = f.c.xy(*p); f.text(x, y - 30, l, 44, k * (1 - far) * (1 - ease((t - PC) / .5)), CREAM, "play", "m")
    D = dots(); n = 4 + 12 * ease((t - DB + .3) / .3) if False else 5 + (len(D) - 5) * (ease((t - K4) / 2.6) ** 2.2); a = ease((t - K19 + .3) / .5)
    for i, (p, _) in enumerate(D):
        k = a * cl(n - i)
        if k > 0: x, y = f.c.xy(*p); f.glow(x, y, 20 - 10 * far, (255, 206, 130), .75 * k); f.glow(x, y, 5, (255, 244, 214), k)
    for i, p in enumerate(FAR):
        k = ease((t - SE - .3 - i * .07) / .5) * far; x, y = f.c.xy(*p); f.glow(x, y, 13, (255, 206, 130), .8 * k); f.glow(x, y, 5, (255, 244, 214), k)
    f.band(1.0); g = 1 - ease((t - SE + .1) / .4); k = fade(t, K19, K4 + .1); f.text(110, 790, "Around 1900", 60, k, GOLD, "gar"); f.text(110, 860, "a few thousand", 110, k); k = fade(t, K4 + .1, MO, .4, .3); f.text(110, 790, "Today", 60, k, GOLD, "gar"); f.text(110, 860, "more than 400,000", 110, k); f.text(1810, 905, "doubles about every 20 years", 50, k * ease((t - DB) / .4), GOLD, "gar", "r"); f.text(1810, 1020, "DOTS ARE ILLUSTRATIVE", 26, .9 * a * (1 - far), CREAM, "osw", "r", 1)
    k = fade(t, SE + .1, PC, .5, .4); f.text(110, 850, "More than 30 states", 84, k); f.text(113, 955, "Canada, and even Bolivia", 54, k * ease((t - CA) / .4), GOLD, "gar"); x, y = f.c.xy(-97, 56); f.text(x, y - 30, "Canada", 52, k * ease((t - CA) / .4), CREAM, "play", "m"); f.fill(G("Bolivia"), (196, 158, 96), .6 * ease((t - BO) / .5), 1, 2); x, y = f.c.xy(-64.7, -16.7); f.text(x + 60, y - 26, "Bolivia", 48, k * ease((t - BO - .3) / .4), CREAM, "play", "l")
    f.sprite("buggy", 300 + 1250 * cl((t - PC - 1.0) / (T19 - PC)), 960, 250, ease((t - PC - 1.0) / .5), t=0); note(f, t, at("and they're growing"), T19, "Growing much faster than the country around them", W / 2, 90, 60, CREAM, "play"); return f
CT = Track((T19 - .5, (-76.105, 40.046, .76, 30)), (T20 + .5, (-76.105, 40.046, .67, 30)))
def sS(t):
    f = Frame(CT(t), dim=.2, sat=.95); g = ease((t - BU) / .6); disc(f, *FARM, R0, GOLD, 1, 4, .14 + .10 * g); circle_life(f, t, 1, T19 - .1); note(f, t, T19 + .2, CAN, "Why do the Amish live without cars?", W / 2, 60, 70, CREAM, "play")
    u = ease((t - CAN - .1) / 2.4); X, Y = f.c.xy(FARM[0] + .175 + .24 * u, FARM[1] + .01 + .05 * u); f.sprite("car_ride", X, Y, 125, ease((t - CAN) / .3), t=0); note(f, t, CAN + .1, BU, "A car can take you anywhere", W / 2, 60, 70, CREAM, "play"); note(f, t, BU + .1, T20 + .2, "They built their life around staying near", W / 2, 60, 70, GOLD, "play"); return f
CV = Track((T20 - .5, (-76.10, 40.05, .60, 0)), (TE + .8, (-76.10, 40.05, .52, 0)))
def sT(t):
    f = Frame(CV(t), dim=.22, sat=.95); k = ease((t - T20 - .3) / .5); p = ease((t - T20 - .3) / 2.0); m = np.zeros((H, W), np.uint8)
    for i in range(0, int(90 * p), 3): cv2.ellipse(m, (960, 500), (370, 370), 0, i * 4 - 90, i * 4 - 82, 255, 6, cv2.LINE_AA)
    f.glow(960, 500, 560, (255, 252, 238), .85 * k); f.over(m, GOLD, k); f.sprite("buggy", 960, 590, 170, fade(t, HD - .2, WHO - .1), t=0); note(f, t, T20 + .2, WHO + .1, "Now draw your own circle", W / 2, 910, 84, CREAM, "play")
    a = ease((t - WHO) / .3); f.text(960, 390, "Who's", 118, a, CREAM, "play", "m"); f.text(960, 505, "inside it?", 118, a, GOLD, "play", "m"); return f
CU = Track((TE - .5, (-79.5, 40.4, 19, 22)), (TOTAL + 1, (-79.5, 40.6, 16.5, 22)))
def sU(t):
    """closing card: like, subscribe, comment; an empty 16:9 frame and a circle wait for YouTube's own end screen elements"""
    f = Frame(CU(t), dim=.42, sat=.75); states(f, .25)
    for i, (p, _) in enumerate(dots()[:60]): x, y = f.c.xy(*p); f.glow(x, y, 16, (255, 214, 140), .5 + .2 * math.sin(t * 1.3 + i))
    a = ease((t - TE - .3) / .8); f.text(130, 92, "Thank you for watching", 76, a); f.rule(133, 204, 170 * eout((t - TE - .4) / .9), a)
    b = ease((t - TE - .8) / .8); f.text(130, 262, "WATCH NEXT", 38, b, GOLD, "osw", "l", 5); panel(f, 130, 330, 896, 504, b)
    f.text(1450, 262, "SUBSCRIBE", 38, b, GOLD, "osw", "m", 5); slot(f, 1450, 500, 165, b)
    for x, n, w, t0 in ((1230, "ikon_yorum", "Comment", TE + 3.3), (1450, "ikon_begen", "Like", TE + 4.3), (1670, "ikon_zil", "Subscribe", TE + 5.3)):
        k = ease((t - TE - 1.0) / .7); h = ease((t - t0) / .25); p = 1 + .28 * h * math.exp(-max(0, t - t0) * 3.2); f.glow(x, 760, 120, (235, 205, 150), .22 * h * math.exp(-max(0, t - t0 - .3) * .9)); f.sprite(n, x, 760 + 48 * p, 96 * p, k * (.55 + .45 * h), shadow=False); f.text(x, 822, w, 40, k * (.6 + .4 * h), CREAM, "gar", "m")
    f.text(W / 2, 925, "Who would be inside your circle? Tell us in the comments.", 56, ease((t - TE - 1.6) / .7), CREAM, "gar", "m"); return f
SHOTS = [(0, sA), (T1 - .1, sB), (T2 - .1, sB2), (T3 - .1, sC), (T4 - .1, sD), (RI - .1, sD2), (T5 - .1, sE), (T6 - .1, sF), (T8 - .1, sG), (T9 - .1, sH), (T10 - .1, sI), (T11 - .1, sJ), (T12 - .1, sK), (DS - .1, sK2), (T13 - .1, sL), (HU - .1, sL2), (T14 - .1, sM), (T15 - .1, sN), (T16 - .1, sO), (QU - .1, sP), (T17 - .1, sQ), (T18 - .1, sR), (T19 - .1, sS), (T20 - .1, sT), (TE, sU)]
frame = make_frame(SHOTS, TOTAL)
def load(): B.load(PLAKA, ["dunya", "atlantik", "avrupa", "abd", "ren", "panc", "lanc"])
if __name__ == "__main__": main(__file__, OUT, frame, load, TOTAL)
