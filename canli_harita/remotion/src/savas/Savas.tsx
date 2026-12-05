// "Hitler Declared War on America. Not the Other Way Around." Long-form, HORIZONTAL (1920x1080) living map.
// Map, places, camera keys and word times come from konular/abd_savas/story.py
// (python canli_harita/araclar/disa_aktar.py konular/abd_savas). Asia and the western Pacific are at lon - 360.
import React from "react";
import { AbsoluteFill, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import raw from "../../public/abd_savas/data.json";
import { Cam, Live, StoryData, along, blurCams, cl, ease, makeWT } from "../lms_h/map";
import { Frame, YEL, rgb } from "../lms_h/draw";
import { Atmos, Ground } from "../lms_h/Ground";

const D = raw as unknown as StoryData;
const WT = makeWT(D);
const G = D.geoms;
type LL = [number, number];
// ---- colours of the sides
const USC = [66, 108, 200];
const UKC = [70, 150, 104];
const DEC = [118, 108, 100];
const ITC = [150, 142, 86];
const JPC = [206, 66, 56];
const CNC = [232, 178, 84];
const NEIC = [238, 140, 60];
const OIL = [44, 40, 52];
const GREY = [150, 146, 150];
// ---- places
const BERLIN: LL = [13.4, 52.5];
const WASH: LL = [-77.0, 38.9];
const NYC: LL = [-74.0, 40.7];
const LIVERPOOL: LL = [-3.0, 53.4];
const TOKYO: LL = [-220.3, 35.7];
const CALIF: LL = [-122.4, 37.8];
const PEARL: LL = [-157.95, 21.36];
const OPANA: LL = [-158.03, 21.69];
const RJ: LL = [-27.0, 51.9];
const HITO: LL = [-212.4, 44.8];
const SAIGON: LL = [-253.3, 10.8];
const PALEMBANG: LL = [-255.3, -2.9];
const BALIK: LL = [-243.2, -1.3];
const MANILA: LL = [-239.0, 14.6];
const MALAYA: LL = [-257.8, 5.0];
const GUAM: LL = [-215.2, 13.4];
const WAKE: LL = [-193.4, 19.3];
const HK: LL = [-245.8, 22.3];
// ---- country centres (faces)
const US_C: LL = [-98.0, 39.5];
const DE_C: LL = [10.4, 51.0];
const UK_C: LL = [-1.8, 52.8];
const JP_C: LL = [-221.6, 36.8];
const CN_C: LL = [-256.0, 33.0];
// ---- routes
const CONVOY = [NYC, [-63.6, 44.6], [-45.0, 50.0], [-25.0, 54.5], [-10.0, 55.0], LIVERPOOL];
const OILROUTE = [CALIF, [-150.0, 41.0], [-185.0, 40.0], [-205.0, 37.5], TOKYO];
const KIDO = [HITO, [-200.0, 42.5], [-180.0, 40.0], [-165.0, 32.0], [-158.3, 26.5]];
const RAID = [[-158.4, 23.3], [-158.15, 22.3], OPANA, [-158.0, 21.5], PEARL];

// slots for characters at the sides of the frame (feet)
const L1: LL = [230, 940];
const R1: LL = [1690, 940];
const R2: LL = [1440, 940];
const CH = 330;

const LIFTS: Record<string, number[]> = {
  US: [WT("States."), WT("America?", 2), WT("Philippines.") , WT("States.", 2)],
  DE: [WT("Germany?"), WT("Germany", 2), WT("Germany?", 3)],
  JP: [WT("Japan"), WT("Japan.", 2), WT("attacked.", 2)],
  UK: [WT("alone.")],
};
const lift = (t: number, key: string) =>
  Math.max(0, ...(LIFTS[key] ?? []).map((e) => ease((t - e + 0.1) / 0.25) * (1 - ease((t - e - 0.95) / 0.5))));
const LIVE: Live = {
  breathe: 1,
  punches: [WT("Hitler."), WT("No."), WT("France."), WT("sank"), WT("shut."), WT("Empty."), WT("explodes."), WT("killed."),
    WT("attacked.", 2), WT("States.", 2), WT("built.")],
};

/** dashed trail that ends at a moving icon; it turns to face where it goes (faces: 1 = sprite drawn facing right) */
const voyage = (f: Frame, P: number[][], col: number[], u: number, icon: string, h = 110, faces = 1, trail = true, bob = true) => {
  u = cl(u);
  const [lo, la] = along(P, u);
  const [lo2, la2] = along(P, Math.min(1, u + 0.02));
  const [lo1, la1] = along(P, Math.max(0, u - 0.02));
  const dx = f.cam.scr(lo2, la2)[0] - f.cam.scr(lo1, la1)[0];
  if (trail && u > 0.01) f.pathLine(P, col, Math.max(0.02, u), 6, true);
  const [x, y] = f.cam.scr(lo, la);
  const t = f.t;
  const ph = P[0][1];
  f.sprite(icon, x, y + 10, h, {
    shadow: false,
    flip: dx * faces < 0,
    rot: f.alive && bob ? 3 * Math.sin(2 * Math.PI * (t / 1.7) + ph) : 0,
    dy: f.alive && bob ? 4 * Math.sin(2 * Math.PI * (t / 1.3) + ph) : 0,
  });
};
/** solid line that grows (a pact, a pipeline, a route that is not travelled) */
const line = (f: Frame, P: number[][], col: number[], prog = 1, w = 8) => f.pathLine(P, col, cl(prog), w, false);
/** pops an explosion at a place for a short while */
const boom = (f: Frame, ll: LL, t0: number, h = 150, dur = 1.6) => f.put("icon_explosion", { ll }, h, t0, t0 + dur, { shadow: false });
/** a flight of planes moving along a path (u 0..1), spread a little */
const flight = (f: Frame, P: number[][], u: number, icon = "icon_fighter", n = 5, h = 70, faces = 1) => {
  for (let i = 0; i < n; i++) {
    const v = cl(u - i * 0.035);
    if (v <= 0) continue;
    const [lo, la] = along(P, v);
    const [lo2, la2] = along(P, Math.min(1, v + 0.02));
    const [x, y] = f.cam.scr(lo, la);
    const dx = f.cam.scr(lo2, la2)[0] - x;
    const off = ((i % 2) * 2 - 1) * (18 + 12 * i);
    f.sprite(icon, x + off, y + 10 - i * 6, h, { shadow: false, flip: dx * faces < 0, dy: f.alive ? 3 * Math.sin(f.t * 5 + i) : 0 });
  }
};
const between = (t: number, a: number, b: number) => a <= t && t < b;

const scene = (f: Frame) => {
  const { t, cam } = f;
  const S = (ll: number[]) => cam.scr(ll[0], ll[1]);
  const spread = (from: LL, t0: number, d = 1.0) => ({ from, u: f.alive ? (t - t0) / d : t >= t0 ? 1 : 0 });

  // ---------------------------------------------------------------- owners (they change as the war spreads)
  f.fill(G.US, USC, 0.56, { lift: lift(t, "US") });
  f.fill(G.UK, UKC, 0.6, { lift: lift(t, "UK") });
  f.fill(G.DE, DEC, 0.66, { lift: lift(t, "DE") });
  f.fill(G.IT, ITC, 0.5, t < WT("Italy") ? {} : { lift: ease((t - WT("Italy") + 0.1) / 0.25) * (1 - ease((t - WT("Italy") - 0.95) / 0.5)) });
  const conq: [string, string, number, LL][] = [
    ["PL", "Poland.", 1, [19.0, 52.0]],
    ["DK", "Denmark,", 1, [9.5, 56.0]],
    ["NO", "Norway,", 1, [10.0, 61.0]],
    ["NL", "Netherlands,", 1, [5.5, 52.2]],
    ["BE", "Belgium.", 1, [4.5, 50.6]],
    ["FR", "France.", 1, [2.4, 47.0]],
  ];
  for (const [k, w, n, from] of conq) {
    const t0 = WT(w, n) - 0.1;
    if (t >= t0) f.fill(G[k], DEC, 0.55, spread(from, t0));
  }
  f.fill(G.JP, JPC, 0.62, { lift: lift(t, "JP") });
  f.fill(G.CN, CNC, 0.45);
  for (const [k, w] of [["VN", "Vietnam,"], ["KH", "Cambodia,"], ["LA", "Laos."]] as [string, string][]) {
    const t0 = WT(w) - 0.1;
    f.fill(G[k], t >= t0 ? JPC : [200, 170, 120], t >= t0 ? 0.55 : 0.3, t >= t0 ? spread(SAIGON, t0, 0.8) : {});
  }
  f.fill(G.ID, NEIC, 0.5);
  f.fill(G.MY, UKC, 0.5);
  f.fill(G.PH, USC, 0.45);
  f.setMark();

  // ---------------------------------------------------------------- hook: one man declared war on the biggest factory on Earth
  if (t < WT("Wait.")) {
    const [bx, by] = S(BERLIN);
    if (t >= WT("declared") - 0.1) f.tag(bx, by + 60, "BERLIN", DEC, t - WT("declared") + 0.1, 34);
    f.put("icon_factory", { ll: [-88.0, 41.0] }, 170, WT("factory") - 0.1, WT("Wait.") - 0.1, { shadow: false });
    const p = f.put("leader_podium", { xy: L1 }, CH, WT("man") - 0.1, WT("Wait.") - 0.1);
    if (p && between(t, WT("declared") - 0.1, WT("Nobody"))) f.bubble(p[0], p[1], "WAR!", t - WT("declared") + 0.1, true, 44);
    const q = f.put("pres_point", { xy: R1 }, CH, WT("country") - 0.1, WT("Wait.") - 0.1);
    if (q && t >= WT("States.") - 0.1) f.bubble(q[0], q[1], "ON US?!", t - WT("States.") + 0.1, false, 40);
    const [ux, uy] = S(US_C);
    if (t >= WT("country") - 0.1) f.face(ux, uy, 60, "shocked", t - WT("country") + 0.1);
  }
  // ---------------------------------------------------------------- wait... didn't America declare war on Germany? No.
  if (between(t, WT("Wait."), WT("1939."))) {
    const p = f.put("newsboy_shout", { xy: L1 }, CH, WT("Wait.") - 0.1, WT("1939.") - 0.1);
    if (p && between(t, WT("Didn't") - 0.1, WT("No."))) f.bubble(p[0], p[1], "AMERICA STARTED IT?", t - WT("Didn't") + 0.1, false, 34);
    const [ux, uy] = S(US_C);
    const [dx, dy] = S(DE_C);
    f.face(ux, uy, 56, t >= WT("No.") - 0.1 ? "smug" : "worried", t - WT("Wait."));
    f.face(dx, dy, 44, "angry", t - WT("Wait.") - 0.1);
  }
  // ---------------------------------------------------------------- 1939: war in Europe; Germany takes country after country
  if (between(t, WT("1939."), WT("America?", 2))) {
    const [dx, dy] = S(DE_C);
    f.face(dx, dy, 46, t >= WT("takes") - 0.1 ? "smug" : "angry", t - WT("explodes") + 0.1);
    f.put("icon_tank", { ll: [17.0, 51.0] }, 90, WT("takes") - 0.1, WT("Then") - 0.1, { shadow: false });
    f.put("icon_tank", { ll: [3.5, 48.0] }, 100, WT("France.") - 0.1, 1e9, { shadow: false });
    f.put("leader_smug", { xy: L1 }, CH, WT("Germany", 2) - 0.1, WT("America?", 2) - 0.1);
    const q = f.put("brit_worried", { xy: R1 }, CH, WT("France.") - 0.1, WT("America?", 2) - 0.1);
    if (q && t >= WT("weeks.") - 0.1) f.bubble(q[0], q[1], "OH DEAR...", t - WT("weeks.") + 0.1, false, 36);
    for (const [w, ll, name] of [
      ["Poland.", [20.5, 52.3], "POLAND"],
      ["Denmark,", [9.5, 56.2], "DENMARK"],
      ["Norway,", [9.0, 62.0], "NORWAY"],
      ["Netherlands,", [5.4, 52.6], "NETHERLANDS"],
      ["Belgium.", [4.5, 50.6], "BELGIUM"],
      ["France.", [2.0, 46.6], "FRANCE"],
    ] as [string, LL, string][]) {
      const t0 = WT(w) - 0.1;
      if (between(t, t0, t0 + 2.6)) {
        const [x, y] = S(ll);
        f.tag(x, y + 50, name, DEC, t - t0, 30);
      }
    }
  }
  // ---------------------------------------------------------------- America watches, two oceans away; America First
  if (between(t, WT("America?", 2), WT("But"))) {
    const [ux, uy] = S(US_C);
    f.face(ux, uy, 60, t >= WT("out") - 0.1 ? "worried" : "calm", t - WT("America?", 2) + 0.1);
    if (t >= WT("Two") - 0.1 && t < WT("Most", 2)) {
      const [ax, ay] = S([-40.0, 33.0]);
      const [px, py] = S([-150.0, 22.0]);
      f.tag(ax, ay, "ATLANTIC", [70, 120, 205], t - WT("Two") + 0.1, 32);
      f.tag(px, py, "PACIFIC", [70, 120, 205], t - WT("oceans") + 0.1, 32);
    }
    const p = f.put("protester_sign", { xy: L1 }, CH, WT("Most", 2) - 0.1, WT("But") - 0.1);
    if (p && t >= WT("stay") - 0.1) f.bubble(p[0], p[1], "STAY OUT!", t - WT("stay") + 0.1, true, 40);
    f.put("family_radio", { xy: R1 }, CH, WT("remembered") - 0.1, WT("But") - 0.1);
  }
  // ---------------------------------------------------------------- Roosevelt sees Britain alone: help, not soldiers: stuff. Lend-Lease.
  if (between(t, WT("But"), WT("Out", 2))) {
    const [kx, ky] = S(UK_C);
    f.face(kx, ky, 46, t >= WT("help.") - 0.1 ? "happy" : "worried", t - WT("alone.") + 0.1);
    const [ux, uy] = S(US_C);
    f.face(ux, uy, 56, "calm", t - WT("But"));
    if (t >= WT("help.") - 0.1) voyage(f, CONVOY, USC, ease((t - WT("help.") + 0.1) / 6.0), "icon_cargo_ship", 90, 1);
    const items: [string, string, LL][] = [
      ["Planes.", "icon_fighter", [-108.0, 44.0]],
      ["Tanks.", "icon_tank", [-96.0, 35.0]],
      ["Ships.", "icon_cargo_ship", [-80.0, 31.0]],
      ["Food.", "icon_oil_barrel", [-88.0, 44.0]],
    ];
    for (const [w, ic, ll] of items) f.put(ic, { ll }, ic === "icon_oil_barrel" ? 70 : 80, WT(w) - 0.1, WT("arsenal") - 0.1, { shadow: false });
    f.put("icon_factory", { ll: [-92.0, 39.0] }, 140, WT("arsenal") - 0.1, 1e9, { shadow: false });
    const p = f.put("pres_point", { xy: L1 }, CH, WT("President,") - 0.1, WT("Lend-Lease.") - 0.1);
    if (p && t >= WT("alone.") - 0.1 && t < WT("So")) f.bubble(p[0], p[1], "HMM...", t - WT("alone.") + 0.1, false, 38);
    const q = f.put("pres_sign", { xy: L1 }, CH, WT("Lend-Lease.") - 0.1, WT("Out", 2) - 0.1);
    if (q && between(t, WT("Take") - 0.1, WT("America", 6) - 0.1)) f.bubble(q[0], q[1], "PAY US LATER", t - WT("Take") + 0.1, false, 36);
    f.put("brit_handshake", { xy: R1 }, CH, WT("help.") - 0.1, WT("Out", 2) - 0.1);
    f.put("worker_crate", { xy: R2 }, CH * 0.95, WT("Food.") - 0.1, WT("Out", 2) - 0.1);
  }
  // ---------------------------------------------------------------- the Atlantic: convoys, U-boats, the Reuben James... and still no war
  if (between(t, WT("Out", 2), WT("turn"))) {
    const t0 = WT("Out", 2);
    const u = ((t - t0) / 9.0) % 1;
    voyage(f, CONVOY, USC, 0.15 + 0.7 * u, "icon_cargo_ship", 80, 1);
    voyage(f, CONVOY, USC, 0.1 + 0.7 * u, "icon_battleship", 80, 1, false);
    if (t >= WT("submarines") - 0.1) f.put("icon_submarine", { ll: [-30.0, 49.5] }, 70, WT("submarines") - 0.1, WT("turn") - 0.1, { shadow: false });
    if (t >= WT("sank") - 0.1) {
      boom(f, RJ, WT("sank") - 0.1, 160, 2.2);
      const [x, y] = S(RJ);
      f.tag(x, y + 70, "USS REUBEN JAMES", USC, t - WT("Reuben") + 0.1, 30);
    }
    f.put("uboat_binoculars", { xy: L1 }, CH, WT("German") - 0.1, WT("sank") - 0.1);
    f.put("uboat_point", { xy: L1 }, CH, WT("sank") - 0.1, WT("turn") - 0.1);
    f.put("sailor_salute", { xy: R1 }, CH, WT("destroyers") - 0.1, WT("sank") - 0.1);
    f.put("sailor_shock", { xy: R1 }, CH, WT("sank") - 0.1, WT("turn") - 0.1);
  }
  // ---------------------------------------------------------------- the Pacific: Japan at war with China; empire, army, navy; no oil
  if (between(t, WT("turn"), WT("July"))) {
    const [jx, jy] = S(JP_C);
    const [cx, cy] = S(CN_C);
    if (t >= WT("Japan") - 0.1) f.face(jx, jy, 46, t >= WT("oil.") - 0.1 ? "worried" : "angry", t - WT("Japan") + 0.1);
    if (t >= WT("China") - 0.1) f.face(cx, cy, 56, "sad", t - WT("China") + 0.1);
    if (between(t, WT("China") - 0.1, WT("Japan", 2))) f.bigtext("1937", t - WT("1937.") + 0.1, 2.0, 300, 140);
    f.put("icon_tank", { ll: [-243.0, 38.5] }, 80, WT("army,") - 0.1, WT("problem.") - 0.1, { shadow: false });
    f.put("icon_carrier", { ll: [-213.0, 30.0] }, 90, WT("navy.") - 0.1, WT("problem.") - 0.1, { shadow: false });
    if (t >= WT("oil.") - 0.1 && t < WT("from...", 2) - 0.1) {
      f.put("icon_oil_barrel", { ll: [-219.0, 39.5] }, 90, WT("oil.") - 0.1, WT("from...", 2) - 0.1, { shadow: false });
      const [x, y] = S([-219.0, 39.5]);
      f.redX(x, y - 45, t - WT("oil.") + 0.1, 50);
    }
    if (t >= WT("from...", 2) - 0.2) {
      line(f, OILROUTE, OIL, ease((t - WT("from...", 2) + 0.2) / 1.6), 8);
      voyage(f, OILROUTE, OIL, ((t - WT("from...", 2)) / 4.0) % 1, "icon_oil_barrel", 60, 1, false, false);
      const [x, y] = S(CALIF);
      f.dot(x, y, 11);
    }
    const p = f.put("admiral_point", { xy: L1 }, CH, WT("empire,") - 0.1, WT("problem.") - 0.1);
    if (p && t >= WT("navy.") - 0.1) f.bubble(p[0], p[1], "BIG NAVY!", t - WT("navy.") + 0.1, true, 38);
    const q = f.put("admiral_map", { xy: L1 }, CH, WT("problem.") - 0.1, WT("July") - 0.1);
    if (q && between(t, WT("oil.") - 0.1, WT("And", 6))) f.bubble(q[0], q[1], "NO OIL?!", t - WT("oil.") + 0.1, false, 38);
    f.put("china_farmer", { xy: R1 }, CH, WT("China") - 0.1, WT("empire,") - 0.1);
  }
  // ---------------------------------------------------------------- July 1941: into Indochina; America answers; the tap is shut
  if (between(t, WT("July"), WT("admirals"))) {
    const shut = t >= WT("licence.") - 0.1;
    line(f, OILROUTE, shut ? GREY : OIL, 1, 8);
    if (!shut) voyage(f, OILROUTE, OIL, ((t - WT("July")) / 4.0) % 1, "icon_oil_barrel", 60, 1, false, false);
    f.put("icon_valve", { ll: [-185.0, 40.0] }, 110, WT("licence.") - 0.1, 1e9, { shadow: false });
    for (const [w, ll, name] of [
      ["Vietnam,", [-254.0, 16.0], "VIETNAM"],
      ["Cambodia,", [-255.2, 12.5], "CAMBODIA"],
      ["Laos.", [-257.5, 19.5], "LAOS"],
    ] as [string, LL, string][]) {
      const t0 = WT(w) - 0.1;
      if (between(t, t0, WT("America", 7))) {
        const [x, y] = S(ll);
        f.tag(x, y, name, JPC, t - t0, 28);
      }
    }
    const [jx, jy] = S(JP_C);
    f.face(jx, jy, 42, t >= WT("shut.") - 0.1 ? "shocked" : "smug", t - WT("July"));
    const [ux, uy] = S(US_C);
    if (t >= WT("America", 7) - 0.1) f.face(ux, uy, 52, "angry", t - WT("America", 7) + 0.1);
    f.put("admiral_point", { xy: L1 }, CH, WT("marched") - 0.1, WT("answered.") - 0.1);
    const p = f.put("pres_sign", { xy: L1 }, CH, WT("answered.") - 0.1, WT("admirals") - 0.1);
    if (p && between(t, WT("frozen.") - 0.1, WT("Britain", 2))) f.bubble(p[0], p[1], "FROZEN!", t - WT("frozen.") + 0.1, true, 40);
    f.put("brit_handshake", { xy: R1 }, CH, WT("Britain", 2) - 0.1, WT("admirals") - 0.1);
  }
  // ---------------------------------------------------------------- fuel for two years; two choices
  if (between(t, WT("admirals"), WT("south,"))) {
    line(f, OILROUTE, GREY, 1, 8);
    const [jx, jy] = S(JP_C);
    f.face(jx, jy, 46, t >= WT("Empty.") - 0.1 ? "sad" : "worried", t - WT("admirals"));
    f.put("icon_carrier", { ll: [-213.0, 30.0] }, 90, WT("ships", 2) - 0.1, WT("two", 3) - 0.1, { shadow: false });
    const p = f.put("admiral_map", { xy: L1 }, CH, WT("admirals") - 0.1, WT("two", 3) - 0.1);
    if (p && t >= WT("math.") - 0.1) f.bubble(p[0], p[1], "2 YEARS...", t - WT("math.") + 0.1, false, 36);
    f.put("admiral_point", { xy: L1 }, CH, WT("two", 3) - 0.1, WT("south,") - 0.1);
    const [cx, cy] = S(CN_C);
    if (t >= WT("China.", 2) - 0.1) f.face(cx, cy, 54, "worried", t - WT("China.", 2) + 0.1);
  }
  // ---------------------------------------------------------------- the oil is south: the Dutch East Indies; in the way: Malaya, the Philippines; behind them Hawaii
  if (between(t, WT("south,"), WT("Six", 2))) {
    if (t < WT("behind")) {
      for (const [ll, w] of [[PALEMBANG, "Dutch"], [BALIK, "Indies."]] as [LL, string][])
        f.put("icon_oil_barrel", { ll }, 80, WT(w, w === "Dutch" ? 2 : 1) - 0.1, WT("behind") - 0.1, { shadow: false });
      const tagAt = (ll: LL, text: string, col: number[], t0: number, t1: number, size = 28) => {
        if (!between(t, t0, t1)) return;
        const [x, y] = S(ll);
        f.tag(x, y, text, col, t - t0, size);
      };
      tagAt([-248.0, -6.5], t < WT("Indonesia.") - 0.1 ? "DUTCH EAST INDIES" : "INDONESIA", NEIC, WT("Dutch", 2) - 0.1, WT("behind"));
      tagAt([-259.0, 1.5], "BRITISH MALAYA", UKC, WT("British", 2) - 0.1, WT("behind"));
      tagAt([-237.0, 19.0], "AMERICAN PHILIPPINES", USC, WT("Philippines.") - 0.1, WT("behind"));
      const p = f.put("admiral_point", { xy: L1 }, CH, WT("south,") - 0.1, WT("behind") - 0.1);
      if (p && t >= WT("way") - 0.1) f.bubble(p[0], p[1], "IN THE WAY!", t - WT("way") + 0.1, false, 34);
      f.put("brit_soldier_crate", { xy: R2 }, CH, WT("British", 2) - 0.1, WT("behind") - 0.1);
      f.put("sailor_salute", { xy: R1 }, CH, WT("Americans", 2) - 0.1, WT("behind") - 0.1);
    }
    if (t >= WT("Hawaii,") - 0.1) {
      const [x, y] = S(PEARL);
      f.dot(x, y, 10);
      f.tag(x, y + 60, "PEARL HARBOR", USC, t - WT("Pearl") + 0.1, 30);
    }
    if (t >= WT("Fleet.") - 0.1) {
      f.put("icon_battleship", { ll: [-157.4, 20.2] }, 90, WT("Fleet.") - 0.1, 1e9, { shadow: false });
      f.put("icon_carrier", { ll: [-158.9, 20.6] }, 80, WT("Fleet.") + 0.1, 1e9, { shadow: false });
    }
    const p = f.put("admiral_point", { xy: L1 }, CH, WT("plan:") - 0.1, WT("Six", 2) - 0.1);
    if (p && t >= WT("first.", 2) - 0.1) f.bubble(p[0], p[1], "HIT IT FIRST!", t - WT("first.", 2) + 0.1, true, 36);
    f.put("jp_pilot_thumb", { xy: R1 }, CH, WT("hard") - 0.1, WT("Six", 2) - 0.1);
  }
  // ---------------------------------------------------------------- six carriers across the empty North Pacific, radios off
  if (between(t, WT("Six", 2), WT("Sunday,"))) {
    const u = ease((t - WT("Six", 2) + 0.1) / (WT("Sunday,") - WT("Six", 2)));
    voyage(f, KIDO, JPC, u, "icon_carrier", 90, 1);
    const [x, y] = S(PEARL);
    f.dot(x, y, 10);
    f.tag(x, y + 60, "PEARL HARBOR", USC, 1, 28);
    f.put("jp_pilot_climb", { xy: L1 }, CH, WT("Six", 2) - 0.1, WT("Sunday,") - 0.1);
  }
  // ---------------------------------------------------------------- December 7th: radar blip, "don't worry about it", the attack
  if (between(t, WT("Sunday,"), WT("wasn't"))) {
    const [ox, oy] = S(OPANA);
    const [px, py] = S(PEARL);
    f.put("icon_radar", { ll: OPANA }, 120, WT("hill") - 0.1, 1e9, { shadow: false });
    if (t >= WT("hill") - 0.1) f.tag(ox, oy + 50, "OPANA RADAR", USC, t - WT("hill") + 0.1, 26);
    f.tag(px, py + 70, "PEARL HARBOR", USC, t - WT("Sunday,"), 28);
    // the fleet in the harbour
    const ships: LL[] = [[-157.96, 21.37], [-157.945, 21.365], [-157.93, 21.36]];
    ships.forEach((ll, i) => f.put("icon_battleship", { ll }, 60, WT("Sunday,") + 0.2 * i, 1e9, { shadow: false }));
    // the blip: planes far to the north, coming in
    const t1 = WT("huge.") - 0.1;
    const t2 = WT("Fifty");
    const t3 = WT("fall.");
    if (t >= t1) {
      const u = t < t2 ? 0.3 * ease((t - t1) / (t2 - t1)) : 0.3 + 0.7 * ease((t - t2) / (t3 - t2 + 0.4));
      flight(f, RAID, u, "icon_fighter", 6, 60, 1);
    }
    // B-17s expected from California: a ghost flight in the thought bubble's time
    if (between(t, WT("bombers,") - 0.1, WT("four") - 0.1)) {
      const [cx, cy] = S([-157.5, 21.3]);
      f.sprite("icon_bomber", cx + 120, cy, 90, { shadow: false, flip: true });
    }
    if (t >= t3 - 0.1) {
      for (let i = 0; i < 6; i++) boom(f, [-157.97 + i * 0.008, 21.365 - (i % 2) * 0.006], t3 - 0.1 + i * 0.5, 90, 2.5);
      if (t >= WT("battleships") - 0.1) for (let i = 0; i < 4; i++) boom(f, [-157.955 + i * 0.01, 21.37], WT("battleships") + i * 0.35, 100, 3);
      if (t >= WT("Arizona") - 0.1) boom(f, [-157.95, 21.367], WT("Arizona") - 0.1, 180, 3.2);
      if (between(t, WT("Arizona") - 0.1, WT("Two", 6))) f.tag(px + 40, py - 110, "USS ARIZONA", USC, t - WT("Arizona") + 0.1, 28);
    }
    // the carriers: out at sea
    if (t >= WT("missing") - 0.1) {
      const [sx, sy] = [1500, 300];
      f.sprite("icon_carrier", sx, sy + Math.sin(t * 2) * 4, 80, { shadow: false });
      f.sprite("icon_carrier", sx + 140, sy + 40, 80, { shadow: false });
      f.sprite("icon_carrier", sx + 40, sy + 90, 80, { shadow: false });
      f.tag(sx + 70, sy + 160, "OUT AT SEA", USC, t - WT("missing") + 0.1, 30);
    }
    const p = f.put("radar_alarm", { xy: L1 }, CH, WT("soldiers", 2) - 0.1, WT("officer") - 0.1);
    if (p && t >= WT("north.") - 0.1) f.bubble(p[0], p[1], "SIR?!", t - WT("north.") + 0.1, true, 38);
    const q = f.put("officer_relax", { xy: R1 }, CH, WT("officer") - 0.1, WT("Fifty") - 0.1);
    if (q && between(t, WT("bombers,") - 0.1, WT("four") - 0.1)) f.bubble(q[0], q[1], "OUR BOMBERS...", t - WT("bombers,") + 0.1, false, 32);
    if (q && t >= WT("Don't") - 0.1) f.bubble(q[0], q[1], "DON'T WORRY ABOUT IT.", t - WT("Don't") + 0.1, false, 32);
    f.put("sailor_shock", { xy: R1 }, CH, WT("Fifty"), WT("missing") - 0.1);
    f.put("sailor_salute", { xy: R1 }, CH, WT("missing"), WT("wasn't") - 0.1);
  }
  // ---------------------------------------------------------------- the same day: the Philippines, Guam, Wake, Hong Kong, Malaya
  if (between(t, WT("wasn't"), WT("next"))) {
    const hits: [string, number, LL, string][] = [
      ["Hawaii.", 3, PEARL, "HAWAII"],
      ["Philippines,", 2, MANILA, "PHILIPPINES"],
      ["Guam,", 1, GUAM, "GUAM"],
      ["Wake", 1, WAKE, "WAKE"],
      ["Hong", 1, HK, "HONG KONG"],
      ["Malaya.", 1, MALAYA, "MALAYA"],
    ];
    for (const [w, n, ll, name] of hits) {
      const t0 = WT(w, n) - 0.1;
      if (t >= t0) {
        f.put("icon_explosion", { ll }, 80, t0, 1e9, { shadow: false });
        const [x, y] = S(ll);
        f.tag(x, y + 44, name, JPC, t - t0, 24);
      }
    }
    const [jx, jy] = S(JP_C);
    f.face(jx, jy, 40, "angry", t - WT("wasn't"));
    f.put("jp_pilot_thumb", { xy: R1 }, CH, WT("same") - 0.1, WT("next") - 0.1);
  }
  // ---------------------------------------------------------------- the next day: infamy; Congress votes war on Japan; Jeannette Rankin, the one no
  if (between(t, WT("next"), WT("Germany?", 3))) {
    const [wx, wy] = S(WASH);
    f.dot(wx, wy, 11);
    f.tag(wx, wy + 60, "WASHINGTON", USC, t - WT("Congress.", 2) + 0.1, 30);
    const p = f.put("pres_mic", { xy: L1 }, CH, WT("Roosevelt", 2) - 0.1, WT("Congress", 3) - 0.1);
    if (p && t >= WT("infamy,") - 0.1) f.bubble(p[0], p[1], "INFAMY!", t - WT("infamy,") + 0.1, true, 40);
    f.put("pres_sign", { xy: L1 }, CH, WT("Congress", 3) - 0.1, WT("Germany?", 3) - 0.1);
    const q = f.put("rankin_no", { xy: R1 }, CH, WT("Rankin.") - 0.1, WT("Germany?", 3) - 0.1);
    if (q && t >= WT("Rankin.") + 0.2) f.bubble(q[0], q[1], "NO.", t - WT("Rankin.") - 0.2, false, 40);
  }
  // ---------------------------------------------------------------- and Germany? Not a word. Only Japan. The pact said: if someone attacks you...
  if (between(t, WT("Germany?", 3), WT("Instead,"))) {
    const [dx, dy] = S(DE_C);
    const [ux, uy] = S(US_C);
    const [jx, jy] = S(JP_C);
    f.face(dx, dy, cam.pxd > 10 ? 46 : 36, t >= WT("still.", 3) - 0.1 ? "smug" : "calm", t - WT("Germany?", 3) + 0.1);
    f.face(ux, uy, cam.pxd > 10 ? 56 : 40, "angry", t - WT("Germany?", 3));
    if (t >= WT("pact.") - 0.1) f.face(jx, jy, 36, t >= WT("attacked.", 2) - 0.1 ? "smug" : "calm", t - WT("pact.") + 0.1);
    const p = f.put("leader_smug", { xy: L1 }, CH, WT("Germany?", 3) - 0.1, WT("Instead,") - 0.1);
    if (p && between(t, WT("still.", 3) - 0.1, WT("Instead,"))) f.bubble(p[0], p[1], "SIT STILL? HMM...", t - WT("still.", 3) + 0.1, false, 32);
    f.put("admiral_bow", { xy: R1 }, CH, WT("pact.") - 0.1, WT("Instead,") - 0.1);
    f.put("icon_tank", { ll: [-30.0, 48.0] }, 80, WT("tanks", 2) - 0.1, WT("Instead,") - 0.1, { shadow: false });
  }
  // ---------------------------------------------------------------- December 11th: war on the United States; Italy follows; America answers; one world war
  if (between(t, WT("Instead,"), WT("Why"))) {
    const [dx, dy] = S(DE_C);
    if (t < WT("answered", 2)) f.face(dx, dy, 44, "angry", t - WT("Instead,"));
    const p = f.put("leader_podium", { xy: L1 }, CH, WT("Instead,") - 0.1, WT("answered", 2) - 0.1);
    if (p && t >= WT("declared", 3) - 0.1) f.bubble(p[0], p[1], "WAR ON AMERICA!", t - WT("declared", 3) + 0.1, true, 36);
    const [ix, iy] = S([12.5, 42.8]);
    if (between(t, WT("Italy") - 0.1, WT("answered", 2))) f.tag(ix, iy, "ITALY TOO", ITC, t - WT("Italy") + 0.1, 30);
    const q = f.put("pres_sign", { xy: R1 }, CH, WT("answered", 2) - 0.1, WT("Why") - 0.1);
    if (q && t >= WT("hours.", 2) - 0.1 && t < WT("one", 4)) f.bubble(q[0], q[1], "DEAL.", t - WT("hours.", 2) + 0.1, false, 38);
    if (t >= WT("one", 4) - 0.1) {
      for (const ll of [[-98.0, 39.5], [10.4, 51.0], [-221.6, 36.8], [-1.8, 52.8]] as LL[]) {
        const [x, y] = S(ll);
        f.svg(<circle cx={x} cy={y} r={20 + 6 * Math.sin(t * 4)} fill={rgb([255, 120, 60], 0.35)} />);
      }
    }
  }
  // ---------------------------------------------------------------- why? weak, soft, divided; Japan would keep it busy; U-boats
  if (between(t, WT("Why"), WT("What", 3))) {
    const p = f.put("leader_shout", { xy: L1 }, CH, WT("Why") - 0.1, WT("What", 3) - 0.1);
    if (p && t >= WT("weak.") - 0.1 && t < WT("Japan", 13)) {
      const word = t >= WT("Divided.") - 0.1 ? "DIVIDED!" : t >= WT("Soft.") - 0.1 ? "SOFT!" : "WEAK!";
      f.bubble(p[0], p[1], word, 0.5, true, 40);
    }
    f.put("uboat_point", { xy: R1 }, CH, WT("submarines", 2) - 0.1, WT("What", 3) - 0.1);
    if (t >= WT("submarines", 2) - 0.1) f.put("icon_submarine", { ll: [-20.0, 48.0] }, 90, WT("submarines", 2) - 0.1, 1e9, { shadow: false });
    const [dx, dy] = S(DE_C);
    f.face(dx, dy, 44, "smug", t - WT("Why"));
  }
  // ---------------------------------------------------------------- America built
  if (between(t, WT("What", 3), WT("So:", 5))) {
    const [ux, uy] = S(US_C);
    f.face(ux, uy, 60, "happy", t - WT("built.") + 0.1);
    const fac: LL[] = [[-88.0, 42.0], [-83.0, 42.4], [-75.0, 40.0], [-122.3, 37.8]];
    fac.forEach((ll, i) => f.put("icon_factory", { ll }, 110, WT("built.") - 0.1 + i * 0.3, 1e9, { shadow: false }));
    const sh: LL[] = [[-74.0, 37.0], [-70.0, 39.5], [-79.0, 32.0], [-124.0, 34.0]];
    sh.forEach((ll, i) => f.put("icon_cargo_ship", { ll }, 70, WT("Ships", 6) - 0.1 + i * 0.35, 1e9, { shadow: false }));
    const pl: LL[] = [[-104.0, 44.0], [-96.0, 45.0], [-110.0, 38.0], [-90.0, 34.0]];
    pl.forEach((ll, i) => f.put("icon_bomber", { ll }, 70, WT("Planes", 2) - 0.1 + i * 0.3, 1e9, { shadow: false }));
    f.put("welder_weld", { xy: L1 }, CH, WT("What", 3) - 0.1, WT("Planes", 2) - 0.1);
    f.put("welder_proud", { xy: L1 }, CH, WT("Planes", 2) - 0.1, WT("So:", 5) - 0.1);
    f.put("worker_flex", { xy: R1 }, CH, WT("built.") - 0.1, WT("So:", 5) - 0.1);
    f.put("leader_shout", { xy: R2 }, CH * 0.9, WT("laughed") - 0.1, WT("So:", 5) - 0.1);
  }
  // ---------------------------------------------------------------- recap
  if (t >= WT("So:", 5)) {
    f.put("icon_valve", { ll: [-185.0, 40.0] }, 100, WT("tap", 2) - 0.1, 1e9, { shadow: false });
    f.put("icon_radar", { ll: [-157.9, 23.0] }, 100, WT("radar", 2) - 0.1, 1e9, { shadow: false });
    const q = f.put("officer_relax", { xy: R1 }, CH, WT("words:", 3) - 0.1, WT("America", 15) - 0.1);
    if (q && t >= WT("don't", 2) - 0.1) f.bubble(q[0], q[1], "DON'T WORRY ABOUT IT.", t - WT("don't", 2) + 0.1, false, 32);
    const p = f.put("leader_podium", { xy: L1 }, CH, WT("decision") - 0.1, 1e9);
    if (p && t >= WT("chose") - 0.1) f.bubble(p[0], p[1], "OOPS.", t - WT("mistake") + 0.1, false, 40);
    const [dx, dy] = S(DE_C);
    if (t >= WT("decision") - 0.1) f.face(dx, dy, 36, t >= WT("mistake") - 0.1 ? "sweat" : "smug", t - WT("decision") + 0.1);
    const [ux, uy] = S(US_C);
    f.face(ux, uy, 44, "happy", t - WT("So:", 5));
  }
};

const overlays = (f: Frame) => {
  const t = f.t;
  const st = (w: string, n: number, end: number, text: string, style: "y" | "r" | "g" | "b", slot: number) => {
    const a = WT(w, n);
    if (a <= t && t < end) f.sticker(text, style, t - a, slot);
  };
  f.bigtext("DECEMBER 11, 1941", t - 0.15, WT("one") - 0.1 + 1.6, 300, 110, YEL);
  st("forced", 1, WT("His"), "NOBODY FORCED HIM", "r", 1);
  st("asked", 1, WT("His"), "NOBODY EVEN ASKED", "b", 2);
  st("Wait.", 1, WT("1939.") - 0.1, "WAIT.", "y", 1);
  if (WT("No.") <= t && t < WT("1939.") - 0.1) f.stamp("NO.", t - WT("No."), 960, 560, 110);
  f.bigtext("1939", t - WT("1939.") + 0.1, 1.8, 300, 150, YEL);
  st("weeks.", 1, WT("America?", 2) - 0.1, "FRANCE: 6 WEEKS", "r", 1);
  st("Two", 1, WT("Most", 2) - 0.1, "TWO OCEANS AWAY", "b", 1);
  st("stay", 1, WT("They", 1), "STAY OUT OF IT", "y", 1);
  st("First.", 1, WT("But") - 0.1, "AMERICA FIRST", "b", 1);
  st("alone.", 1, WT("So") - 0.1, "BRITAIN ALONE", "r", 1);
  st("soldiers.", 1, WT("Planes.") - 0.1, "NOT SOLDIERS. STUFF.", "y", 1);
  st("Lend-Lease.", 1, WT("arsenal") - 0.1, "LEND-LEASE", "g", 1);
  st("arsenal", 1, WT("Out", 2) - 0.1, "ARSENAL OF DEMOCRACY", "y", 1);
  st("convoys.", 1, WT("German") - 0.1, "GUARDING BRITISH CONVOYS", "b", 1);
  st("Reuben", 1, WT("still...", 2) - 0.1, "SUNK BY A U-BOAT", "r", 1);
  st("hundred", 1, WT("still...", 2) - 0.1, "~100 SAILORS DIED", "b", 2);
  if (WT("war.", 5) <= t && t < WT("turn") - 0.1) f.stamp("NO WAR.", t - WT("war.", 5), 960, 560, 100);
  st("Pacific.", 1, WT("Japan") - 0.1, "THE PACIFIC", "b", 1);
  st("oil.", 1, WT("from...", 2) - 0.1, "NO OIL", "r", 1);
  st("States.", 2, WT("July") - 0.1, "MOST OF ITS OIL: USA", "y", 1);
  f.bigtext("JULY 1941", t - WT("July") + 0.1, 1.8, 300, 110, YEL);
  st("frozen.", 1, WT("oil?") - 0.1, "JAPANESE MONEY: FROZEN", "b", 1);
  if (WT("shut.") <= t && t < WT("admirals") - 0.1) f.stamp("TAP SHUT.", t - WT("shut."), 960, 560, 96);
  st("years.", 1, WT("Empty.") - 0.1, "FUEL: ~2 YEARS", "y", 1);
  if (WT("Empty.") <= t && t < WT("So", 2) - 0.1) f.stamp("EMPTY.", t - WT("Empty."), 960, 560, 100);
  st("Give", 1, WT("south,") - 0.1, "1. GIVE UP CHINA", "y", 1);
  st("take", 2, WT("south,") - 0.1, "2. TAKE THE OIL", "r", 2);
  st("Indies.", 1, WT("way") - 0.1, "THE OIL IS HERE", "y", 1);
  st("first.", 2, WT("Six", 2) - 0.1, "THE PLAN: HIT THE FLEET FIRST", "r", 1);
  st("carriers", 1, WT("Quietly.") - 0.1, "6 AIRCRAFT CARRIERS", "r", 1);
  st("Radios", 1, WT("Sunday,") - 0.1, "RADIOS OFF", "b", 1);
  f.bigtext("DECEMBER 7, 1941", t - WT("Sunday,") + 0.1, 3.0, 300, 110, YEL);
  st("Seven", 1, WT("hill") - 0.1, "7:00 AM", "y", 1);
  st("huge.", 1, WT("They", 2) - 0.1, "SOMETHING HUGE", "r", 1);
  st("Don't", 1, WT("Fifty") - 0.1, "\"DON'T WORRY ABOUT IT.\"", "y", 1);
  st("Fifty", 1, WT("In", 20) - 0.1, "50 MINUTES LATER", "r", 1);
  st("battleships", 1, WT("Two", 6) - 0.1, "8 BATTLESHIPS HIT", "r", 1);
  st("killed.", 1, WT("But", 4) - 0.1, "2,403 AMERICANS KILLED", "r", 1);
  st("carriers.", 2, WT("wasn't") - 0.1, "THE CARRIERS: AWAY", "y", 1);
  st("that.", 3, WT("wasn't") - 0.1, "REMEMBER THAT.", "b", 2);
  st("Half", 1, WT("next") - 0.1, "HALF THE PACIFIC, ALL AT ONCE", "r", 1);
  st("date", 1, WT("Congress", 3) - 0.1, "\"A DATE WHICH WILL LIVE IN INFAMY\"", "y", 1);
  st("Japan.", 6, WT("Senate:") - 0.1, "WAR ON JAPAN", "r", 1);
  st("Senate:", 1, WT("one", 3) - 0.1, "SENATE: 82 - 0", "b", 1);
  st("House:", 1, WT("one", 3) - 0.1, "HOUSE: 388 - 1", "y", 2);
  st("Rankin.", 1, WT("Germany?", 3) - 0.1, "THE ONE NO", "r", 1);
  st("word.", 1, WT("America", 10) - 0.1, "GERMANY? NOT A WORD.", "b", 1);
  st("Only", 2, WT("pact.") - 0.1, "ONLY JAPAN", "r", 1);
  st("pact.", 1, WT("Japan", 10) - 0.1, "THE PACT: IF YOU ARE ATTACKED, I HELP", "y", 1);
  if (WT("attacked.", 2) <= t && t < WT("So", 4) - 0.1) f.stamp("JAPAN ATTACKED.", t - WT("attacked.", 2), 960, 560, 84);
  st("duty", 2, WT("Instead,") - 0.1, "NO DUTY AT ALL", "g", 1);
  f.bigtext("DECEMBER 11, 1941", t - WT("Instead,") + 0.1, 3.0, 300, 110, YEL);
  if (WT("States.", 3) <= t && t < WT("Italy") - 0.1) f.stamp("WAR.", t - WT("States.", 3), 960, 560, 110);
  st("world", 2, WT("Why") - 0.1, "A WORLD WAR", "r", 1);
  st("Why", 1, WT("weak.") - 0.1, "WHY?", "y", 1);
  st("argue.", 1, WT("weak.") - 0.1, "HISTORIANS STILL ARGUE", "b", 2);
  st("busy.", 1, WT("What", 3) - 0.1, "JAPAN WOULD KEEP IT BUSY", "y", 1);
  st("hunt", 1, WT("What", 3) - 0.1, "U-BOATS HUNT FREELY", "b", 2);
  st("built.", 1, WT("Ships", 6) - 0.1, "AMERICA BUILT", "g", 1);
  st("Ships", 6, WT("Planes", 2) - 0.1, "SHIPS, FASTER THAN EVER", "b", 1);
  st("Planes", 2, WT("So:", 5) - 0.1, "PLANES BY THE 100,000", "y", 1);
  st("did", 5, WT("Hitler", 6) - 0.1, "AMERICA DID NOT CHOOSE WAR WITH HITLER", "b", 1);
  st("Hitler", 6, WT("It", 14) - 0.1, "HITLER CHOSE WAR WITH AMERICA", "r", 1);
  st("biggest", 1, 1e9, "HIS BIGGEST MISTAKE?", "y", 1);
  f.caption();
};

const MapFrame: React.FC<{ alive: boolean; kapak: boolean; kamera?: number[] }> = ({ alive, kapak, kamera }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const cams = kamera ? [new Cam(D, kamera[0], kamera[1], kamera[2])] : alive ? blurCams(D, t, LIVE) : blurCams(D, t).slice(0, 1);
  const cam = cams[0];
  const f = new Frame(D, cam, t, "abd_savas", alive);
  if (kapak) f.figScale = 1.4;
  scene(f);
  if (!kapak) overlays(f);
  return (
    <AbsoluteFill style={{ backgroundColor: "rgb(92,138,150)", overflow: "hidden" }}>
      <Ground data={D} cams={cams} time={t} sea={alive ? 1 : 0} />
      {f.els.slice(0, f.mark)}
      {alive && <Atmos cam={cam} time={t} frame={frame} clouds={1} vignette={1} grain={1} />}
      {f.els.slice(f.mark)}
    </AbsoluteFill>
  );
};

/** alive: the living map; kapak: the picture alone (cover backgrounds); kamera: [lon, lat, span] holds the camera there */
export const Savas: React.FC<{ alive?: boolean; kapak?: boolean; kamera?: number[] }> = ({ alive = false, kapak = false, kamera }) => {
  return (
    <AbsoluteFill>
      <MapFrame alive={alive} kapak={kapak} kamera={kamera} />
      <Audio src={staticFile("abd_savas/audio.wav")} />
    </AbsoluteFill>
  );
};

export const SAVAS_FRAMES = Math.floor(D.total * D.fps);
