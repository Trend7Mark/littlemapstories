// "New York Burned City Hall to Celebrate a Cable" (the first Atlantic telegraph cable, 1858, and the one that worked, 1866).
// Map, places, camera keys and word times come from konular/kablo/story.py (python canli_harita/araclar/disa_aktar.py konular/kablo).
import React from "react";
import { AbsoluteFill, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import raw from "../../public/kablo/data.json";
import { Cam, Live, StoryData, along, blurCams, cl, ease, makeWT } from "../lms/map";
import { Frame, YEL, rgb } from "../lms/draw";
import { Atmos, Ground } from "../lms/Ground";

const D = raw as unknown as StoryData;
const WT = makeWT(D);
const G = D.geoms;
const UKC = [60, 80, 160];
const USC = [200, 55, 45];
const CAB_COL = [44, 40, 52];
const DEAD_COL = [150, 146, 150];
const GLOW = [255, 205, 60];
const NEW_COL = [40, 190, 215];
type LL = [number, number];
const NYC_P: LL = [-74.0, 40.71];
const VALENTIA: LL = [-10.3, 51.93];
const TRINITY: LL = [-53.9, 47.7];
const HEARTS: LL = [-53.37, 47.87];
const MID: LL = [-32.5, 52.4];
const LOST: LL = [-31.5, 53.1];
const IE_C: LL = [-8.0, 53.2];
const NF_C: LL = [-56.0, 48.8];
const CABLE58 = [VALENTIA, [-20.0, 52.7], MID, [-45.0, 50.6], TRINITY];
const EAST = [MID, [-20.0, 52.7], VALENTIA];
const WEST = [MID, [-45.0, 50.6], TRINITY];
const CABLE66 = [VALENTIA, [-22.0, 51.6], [-35.0, 50.8], [-46.0, 49.2], HEARTS];
const CABLE65 = [VALENTIA, [-21.0, 52.9], LOST];
const FINISH65 = [LOST, [-44.0, 51.4], HEARTS];
const MAIL = [[-4.6, 52.6], [-10.0, 50.6], [-30.0, 46.5], [-50.0, 42.2], [-69.0, 40.2], [-73.6, 40.45]];
const MODERN = [
  [[-73.0, 40.6], [-40.0, 44.0], [-9.4, 51.6]],
  [[-70.6, 41.4], [-40.0, 47.5], [-5.6, 53.4]],
  [[-74.8, 39.4], [-42.0, 41.0], [-9.0, 43.4]],
  [[-75.9, 36.9], [-40.0, 37.5], [-9.3, 38.7]],
  [[-66.0, 44.6], [-36.0, 50.0], [-4.5, 48.4]],
  [[-80.1, 26.2], [-40.0, 32.0], [-6.4, 36.6]],
  [[-52.7, 47.6], [-30.0, 52.0], [-10.0, 52.2]],
];
// ---- the living extras: when a country lifts off the map, where the camera punches in
const LIFTS: Record<string, number[]> = {
  IE: [WT("Ireland"), WT("Britain's")],
  NF: [WT("Newfoundland."), WT("Newfoundland.", 2)],
  US: [WT("America"), WT("America's")],
};
/** 0..1: up in 0.25 s, held 0.8 s, down in 0.5 s, around each event */
const lift = (t: number, key: string) =>
  Math.max(0, ...(LIFTS[key] ?? []).map((e) => ease((t - e + 0.1) / 0.25) * (1 - ease((t - e - 0.95) / 0.5))));
const LIVE: Live = {
  breathe: 1,
  punches: [WT("fire."), WT("dead."), WT("snapped."), WT("worked!"), WT("fried"), WT("hoax."), WT("cables!")],
};

/** dashed trail that ends at the ship; the ship turns to face where it sails (faces: 1 = sprite drawn facing right).
 *  trail: false leaves the trail out (the ship lays a cable that is drawn separately) */
const voyage = (f: Frame, P: number[][], col: number[], u: number, ship: string, h = 130, faces = 1, trail = true) => {
  u = Math.min(Math.max(u, 0), 1);
  const [lo, la] = along(P, u);
  let dx: number;
  if (u >= 0.98) {
    const [lo1, la1] = along(P, 0.96);
    dx = f.cam.scr(lo, la)[0] - f.cam.scr(lo1, la1)[0];
  } else {
    const [lo2, la2] = along(P, u + 0.02);
    dx = f.cam.scr(lo2, la2)[0] - f.cam.scr(lo, la)[0];
  }
  if (trail && u > 0.01) f.pathLine(P, col, Math.max(0.02, u), 6, true);
  const [x, y] = f.cam.scr(lo, la);
  if (!f.alive) {
    f.sprite(ship, x, y + 10, h, { shadow: false, flip: dx * faces < 0 });
    return;
  }
  const t = f.t;
  const ph = P[0][1];
  const bob = 5 * Math.sin(2 * Math.PI * (t / 1.3) + ph);
  const rock = 3.5 * Math.sin(2 * Math.PI * (t / 1.7) + ph);
  if (u > 0.02 && u < 0.985) {
    const [lb, ab] = along(P, Math.max(0, u - 0.02));
    const [bx, by] = f.cam.scr(lb, ab);
    let ddx = x - bx;
    let ddy = y - by;
    const L = Math.hypot(ddx, ddy) || 1;
    ddx /= L;
    ddy /= L;
    const foam = Array.from({ length: 10 }, (_, j) => {
      const back = h * 0.25 + j * h * 0.11;
      const spread = j * h * 0.035;
      const a = 0.85 * (1 - j / 10);
      const fl = 0.75 + 0.25 * Math.sin(t * 9 + j * 1.7);
      return [-1, 1].map((sd) => (
        <ellipse
          key={`${j}${sd}`}
          cx={x - ddx * back - ddy * spread * sd}
          cy={y + 8 - ddy * back + ddx * spread * sd}
          rx={(h * 0.05 - j * h * 0.003) * fl}
          ry={(h * 0.03 - j * h * 0.002) * fl}
          fill="white"
          fillOpacity={a}
        />
      ));
    });
    f.svg(<>{foam}</>);
  }
  f.svg(<ellipse cx={x} cy={y + 9} rx={h * 0.42} ry={h * 0.06} fill="white" fillOpacity={0.55 + 0.2 * Math.sin(t * 5)} />);
  f.sprite(ship, x, y + 10, h, { shadow: false, flip: dx * faces < 0, rot: rock, dy: bob });
};

/** a cable on the sea floor, drawn as it is laid (prog 0..1) */
const cable = (f: Frame, P: number[][], col: number[], prog = 1, w = 10) => f.pathLine(P, col, cl(prog), w, false);
/** a cable that glows (too much voltage): thick, flickering yellow */
const glowCable = (f: Frame, P: number[][], k: number) => {
  const fl = 0.6 + 0.4 * Math.abs(Math.sin(f.t * 23));
  f.pathLine(P, GLOW, 1, 10 + 10 * k * fl, false);
};
/** signal pulses running along a cable (period: seconds per crossing) */
const pulses = (f: Frame, P: number[][], period: number, n = 3, col = [255, 245, 170], r = 11) => {
  const dots = Array.from({ length: n }, (_, i) => {
    const u = (((f.t / period + i / n) % 1) + 1) % 1;
    const [x, y] = f.cam.scr(...along(P, u));
    return (
      <g key={i}>
        <circle cx={x} cy={y} r={r * 2.2} fill={rgb(col, 0.35)} />
        <circle cx={x} cy={y} r={r} fill={rgb(col)} stroke="rgb(52,36,30)" strokeWidth={3} />
      </g>
    );
  });
  f.svg(<>{dots}</>);
};

const scene = (f: Frame) => {
  const { t, cam } = f;
  const S = (ll: number[]) => cam.scr(ll[0], ll[1]);
  // ---- owners: Britain and Ireland (one kingdom then), Newfoundland (a British colony), the United States
  const sp = (from: LL) => ({ from, u: f.alive ? t / 1.0 : 1 });
  f.fill(G.UK, UKC, 0.72, sp([-1.6, 52.6]));
  f.fill(G.IE, UKC, 0.72, { ...sp(IE_C), lift: lift(t, "IE") });
  f.fill(G.NF, UKC, 0.6, { ...sp(NF_C), lift: lift(t, "NF") });
  f.fill(G.US, USC, 0.5, { ...sp(NYC_P), lift: lift(t, "US") });
  f.setMark();

  // ---- hook: New York throws a party for a cable... and sets City Hall on fire
  if (t < WT("A", 3) + 0.4) {
    const fire = t >= WT("fire.") - 0.1;
    f.put(fire ? "icon_city_hall_fire" : "icon_city_hall", { ll: [-74.05, 40.55] }, fire ? 380 : 330, fire ? WT("fire.") - 0.1 : 0.2, fire ? 1e9 : WT("fire.") - 0.1, { shadow: false });
    f.put("icon_fireworks", { ll: [-75.6, 42.2] }, 230, WT("Parades.") - 0.1, WT("A", 3) + 0.2, { shadow: false });
    f.put("icon_fireworks", { ll: [-72.3, 42.6] }, 260, WT("Fireworks.") - 0.1, WT("A", 3) + 0.2, { shadow: false });
    const p = f.put("newsboy", { xy: [230, 1340] }, 300, WT("party") - 0.1, WT("fire.") - 0.2);
    if (p && t >= WT("cable.") - 0.1) f.bubble(p[0], p[1], "CABLE PARTY!", t - WT("cable.") + 0.1, true, 38);
    f.put("fireman_hose", { xy: [250, 1340] }, 300, WT("fire.") - 0.1, WT("A", 3) + 0.2);
    if (t >= WT("City") - 0.1 && t < WT("fire.") + 0.8) {
      const [x, y] = S(NYC_P);
      f.tag(x, y + 90, "CITY HALL", USC, t - WT("City") + 0.1, 40);
    }
  }
  // ---- a few weeks later: the cable is dead
  if (WT("A", 3) + 0.4 <= t && t < WT("Back")) {
    const dead = t >= WT("dead.") - 0.1;
    cable(f, CABLE58, dead ? DEAD_COL : CAB_COL);
    if (!dead) pulses(f, CABLE58, 2.2, 2);
    f.put("icon_snap", { ll: MID as LL }, 170, WT("dead.") - 0.1, 1e9, { shadow: false });
    const [ix, iy] = S(IE_C);
    const [nx, ny] = S(NF_C);
    f.face(ix, iy, 64, dead ? "sad" : "happy", t - WT("A", 3) - 0.4);
    f.face(nx, ny, 64, dead ? "sad" : "happy", t - WT("A", 3) - 0.5);
  }
  // ---- back then: news crossed the ocean by ship, more than a week
  if (WT("Back") <= t && t < WT("So")) {
    const [nx, ny] = S(NYC_P);
    f.dot(nx, ny, 12);
    f.tag(nx + 30, ny + 80, "NEW YORK", USC, t - WT("Back"), 36);
    const [ex, ey] = S([-1.0, 50.0]);
    if (t >= WT("Europe") - 0.1) f.tag(ex - 60, ey + 90, "EUROPE", UKC, t - WT("Europe") + 0.1, 36);
    if (t >= WT("crossed") - 0.2) voyage(f, MAIL, UKC, ease((t - WT("crossed") + 0.2) / 4.8), "icon_uk_ship", 120, 1);
    const p = f.put("newsboy", { xy: [230, 1340] }, 300, WT("news") - 0.1, WT("So") - 0.1);
    if (p && t >= WT("news") + 0.2 && t < WT("More")) f.bubble(p[0], p[1], "NEWS!", t - WT("news") - 0.2, true, 40);
  }
  // ---- an idea: a wire under the whole Atlantic, Ireland to Newfoundland
  if (WT("So") <= t && t < WT("So", 2)) {
    const p = f.put("eng_idea", { xy: [230, 1340] }, 300, WT("someone") - 0.1, WT("No") - 0.1);
    if (p && t >= WT("wire.") - 0.1 && t < WT("No") - 0.1) f.bubble(p[0], p[1], "A WIRE!", t - WT("wire.") + 0.1, true, 40);
    if (t >= WT("Under") - 0.1) f.pathLine(CABLE58, CAB_COL, ease((t - WT("Under") + 0.1) / 2.9), 7, true);
    const [vx, vy] = S(VALENTIA);
    const [tx, ty] = S(TRINITY);
    if (t >= WT("Ireland") - 0.1) {
      f.dot(vx, vy, 11);
      f.tag(vx - 40, vy + 80, "IRELAND", UKC, t - WT("Ireland") + 0.1, 36);
    }
    if (t >= WT("Newfoundland.") - 0.1) {
      f.dot(tx, ty, 11);
      f.tag(tx + 60, ty - 80, "NEWFOUNDLAND", UKC, t - WT("Newfoundland.") + 0.1, 36);
    }
    f.put("icon_drum", { ll: [-33.0, 47.0] }, 190, WT("cable.", 3) - 0.1, 1e9, { shadow: false });
  }
  // ---- two warships, half each; they meet in the middle, tie the ends, sail apart... snap, snap
  if (WT("So", 2) <= t && t < WT("Then,", 2)) {
    const s1 = WT("Simple.");
    const s2 = WT("tried") + 0.1;
    const snap1 = WT("snapped.");
    const snap2 = WT("snapped", 2);
    let u = 0;
    if (t >= s1 && t < s2) u = 0.42 * ease((Math.min(t, snap1) - s1) / 2.4);
    if (t >= s2) u = 0.42 * ease((Math.min(t, snap2) - s2) / 1.2);
    const broken = (t >= snap1 && t < s2) || t >= snap2;
    if (u > 0.005) {
      cable(f, EAST, broken ? DEAD_COL : CAB_COL, u);
      cable(f, WEST, broken ? DEAD_COL : CAB_COL, u);
    }
    if (t >= WT("two") - 0.1) {
      if (u < 0.005) {
        f.put("icon_uk_ship", { ll: [-30.2, 52.0] }, 130, WT("two") - 0.1, 1e9, { shadow: false });
        f.put("icon_us_ship", { ll: [-34.8, 51.9] }, 130, WT("warships") - 0.1, 1e9, { shadow: false });
      } else {
        voyage(f, EAST, UKC, u, "icon_uk_ship", 130, 1, false);
        voyage(f, WEST, USC, u, "icon_us_ship", 130, -1, false);
      }
    }
    f.put("icon_drum", { ll: [-30.4, 53.6] }, 110, WT("each") - 0.1, WT("They", 2) - 0.1, { shadow: false });
    f.put("icon_drum", { ll: [-34.6, 53.5] }, 110, WT("half.") - 0.1, WT("They", 2) - 0.1, { shadow: false });
    if (t >= WT("tied") - 0.1 && t < s1 + 0.4) {
      const [mx, my] = S(MID);
      f.bubble(mx, my - 20, "KNOT!", t - WT("tied") + 0.1, true, 36);
    }
    f.put("uk_sailor_pull", { xy: [230, 1340] }, 300, WT("each") - 0.1, WT("snapped.") - 0.1);
    f.put("us_sailor_pull", { xy: [580, 1340] }, 280, WT("half.") - 0.1, WT("snapped.") - 0.1);
    if (t >= snap1 - 0.1) f.put("icon_snap", { ll: MID }, 150, broken ? (t >= snap2 ? snap2 : snap1) - 0.1 : -1, broken ? 1e9 : -1, { shadow: false });
  }
  // ---- August 1858: it worked!
  if (WT("Then,", 2) <= t && t < WT("The", 7)) {
    const ok = t >= WT("worked!") - 0.1;
    cable(f, CABLE58, CAB_COL, ease((t - WT("Then,", 2)) / 2.2));
    if (ok) pulses(f, CABLE58, 2.0, 3);
    const [ix, iy] = S(IE_C);
    const [nx, ny] = S(NF_C);
    if (ok) {
      f.face(ix, iy, 64, "happy", t - WT("worked!") + 0.1);
      f.face(nx, ny, 64, "happy", t - WT("worked!"));
    }
    f.put("us_sailor_cheer", { xy: [230, 1340] }, 290, WT("worked!") - 0.1, WT("The", 7) - 0.1);
    f.put("uk_sailor_point", { xy: [580, 1340] }, 300, WT("worked!"), WT("The", 7) - 0.1);
  }
  // ---- the first big message: the queen to the president. Painfully slow.
  if (WT("The", 7) <= t && t < WT("America")) {
    cable(f, CABLE58, CAB_COL);
    const m0 = WT("message:");
    const u = cl((t - m0) / (WT("America") - m0 + 0.6));
    if (t >= m0) {
      const [x, y] = S(along(CABLE58, u));
      f.svg(
        <>
          <circle cx={x} cy={y} r={26} fill={rgb([255, 245, 170], 0.4)} />
          <circle cx={x} cy={y} r={12} fill="rgb(255,245,170)" stroke="rgb(52,36,30)" strokeWidth={3} />
        </>,
      );
      const msg = "HELLO, AMERICA...";
      const n = Math.min(msg.length, Math.floor((t - m0) / 0.55) + 1);
      f.tag(x, y - 70, msg.slice(0, n), [44, 40, 52], 1, 34);
    }
    const [ix, iy] = S(IE_C);
    const [nx, ny] = S(NF_C);
    f.face(ix, iy, 60, "happy", t - WT("The", 7));
    f.face(nx, ny, 60, t >= WT("slow.") - 0.1 ? "sweat" : "happy", t - WT("The", 7));
    const q = f.put("queen_telegram", { xy: [230, 1340] }, 300, WT("queen") - 0.1, WT("America") - 0.1);
    f.put("pres_read", { xy: [580, 1340] }, 310, WT("president.") - 0.1, WT("America") - 0.1);
    if (q && t >= WT("Polite.") - 0.1 && t < WT("And", 2)) f.bubble(q[0], q[1], "DEAR...", t - WT("Polite.") + 0.1, false, 34);
  }
  // ---- America went wild: bells, cannons, fireworks... and City Hall on fire
  if (WT("America") <= t && t < WT("Then", 3)) {
    const fire = t >= WT("fire.", 2) - 0.1;
    f.put(fire ? "icon_city_hall_fire" : "icon_city_hall", { ll: [-74.05, 40.55] }, fire ? 380 : 330, fire ? WT("fire.", 2) - 0.1 : WT("America") + 0.3, fire ? 1e9 : WT("fire.", 2) - 0.1, { shadow: false });
    f.put("icon_fireworks", { ll: [-76.0, 42.4] }, 220, WT("Bells.") - 0.1, 1e9, { shadow: false });
    f.put("icon_fireworks", { ll: [-72.0, 42.9] }, 250, WT("Cannons.") - 0.1, 1e9, { shadow: false });
    f.put("icon_fireworks", { ll: [-73.9, 43.5] }, 200, WT("Fireworks.", 2) - 0.1, 1e9, { shadow: false });
    f.put("pres_cheer", { xy: [230, 1340] }, 310, WT("wild.") - 0.1, WT("fire.", 2) - 0.2);
    f.put("fireman_hose", { xy: [250, 1340] }, 300, WT("fire.", 2) - 0.1, WT("Then", 3) - 0.1);
    const p = f.put("newsboy", { xy: [600, 1340] }, 290, WT("Bells.") - 0.1, WT("Then", 3) - 0.1);
    if (p && t >= WT("Bells.") + 0.2 && t < WT("And", 3)) f.bubble(p[0], p[1], "HOORAY!", t - WT("Bells.") - 0.2, true, 38);
  }
  // ---- the engineer: more power! ...fried. Silence. A hoax?
  if (WT("Then", 3) <= t && t < WT("Eight")) {
    const c0 = WT("cranked");
    const fr = WT("fried");
    if (t < c0) {
      cable(f, CABLE58, CAB_COL);
      pulses(f, CABLE58, 2.0, 3);
    } else if (t < fr) {
      cable(f, CABLE58, CAB_COL);
      glowCable(f, CABLE58, cl((t - c0) / 1.2));
    } else cable(f, CABLE58, DEAD_COL);
    f.put("icon_snap", { ll: MID }, 170, fr - 0.1, 1e9, { shadow: false });
    const [ix, iy] = S(IE_C);
    const [nx, ny] = S(NF_C);
    const ex = t < c0 ? "happy" : t < fr ? "worried" : t < WT("silence.") ? "shocked" : "sad";
    f.face(ix, iy, 62, ex, t - WT("Then", 3));
    f.face(nx, ny, 62, ex, t - WT("Then", 3));
    const p = f.put("eng_idea", { xy: [230, 1340] }, 300, WT("engineer") - 0.1, c0 - 0.1);
    if (p && t >= WT("power!") - 0.1) f.bubble(p[0], p[1], "MORE POWER!", t - WT("power!") + 0.1, true, 40);
    f.put("eng_lever", { xy: [250, 1340] }, 300, c0 - 0.1, fr - 0.1);
    f.put("eng_sooty", { xy: [230, 1340] }, 300, fr - 0.1, WT("Eight") - 0.1);
    f.put("op_sleep", { xy: [600, 1340] }, 290, WT("silence.") - 0.1, WT("Some") - 0.1);
    const q = f.put("newsboy", { xy: [600, 1340] }, 290, WT("Some"), WT("Eight") - 0.1);
    if (q && t >= WT("hoax.") - 0.1) f.bubble(q[0], q[1], "HOAX!", t - WT("hoax.") + 0.1, true, 40);
  }
  // ---- eight years later: the biggest ship on Earth, a huge flop... except for this
  if (WT("Eight") <= t && t < WT("In", 4)) {
    const s0 = WT("except");
    cable(f, CABLE58, DEAD_COL);
    if (t < s0) {
      f.put("icon_great_eastern", { ll: [-16.5, 51.5] }, 230, WT("tried", 2) - 0.1, 1e9, { shadow: false });
      if (t >= WT("Great") - 0.1) {
        const [x, y] = S([-16.5, 51.5]);
        f.tag(x, y + 70, "GREAT EASTERN", UKC, t - WT("Great") + 0.1, 38);
      }
    } else {
      const u = ease((t - s0) / 4.2);
      cable(f, CABLE66, CAB_COL, u);
      voyage(f, CABLE66, UKC, 0.04 + 0.96 * u, "icon_great_eastern", 200, 1, false);
    }
    const [ix, iy] = S(IE_C);
    if (t < s0 + 0.5) f.face(ix, iy, 64, t >= WT("flop") - 0.1 ? "worried" : "happy", t - WT("Eight"));
  }
  // ---- 1866: it reached Newfoundland and worked; last year's lost cable fished up and finished: two cables
  if (WT("In", 4) <= t && t < WT("News", 2)) {
    const s0 = WT("except");
    const u = ease((t - s0) / 4.2);
    cable(f, CABLE58, DEAD_COL);
    const fi = WT("fished");
    const fn = WT("finished");
    // the 1865 cable lies broken on the floor until it is fished up and finished
    if (t < fn) f.pathLine(CABLE65, t >= fi ? CAB_COL : DEAD_COL, 1, 8, t < fi);
    else cable(f, [...CABLE65, ...FINISH65.slice(1)], CAB_COL);
    if (t >= fn) {
      const v = ease((t - fn) / 1.4);
      cable(f, FINISH65, CAB_COL, v);
      if (v < 1) voyage(f, FINISH65, UKC, v, "icon_great_eastern", 170, 1, false);
    }
    cable(f, CABLE66, CAB_COL, u);
    if (t < fi - 0.1) voyage(f, CABLE66, UKC, 0.04 + 0.96 * u, "icon_great_eastern", 200, 1, false);
    else if (t < fn) f.put("icon_great_eastern", { ll: [LOST[0], LOST[1] - 0.6] }, 170, fi - 0.1, fn, { shadow: false });
    if (t >= WT("worked.", 2) - 0.1) pulses(f, CABLE66, 1.8, 3);
    if (t >= WT("cables!") - 0.1) pulses(f, [...CABLE65, ...FINISH65.slice(1)], 1.8, 3, [255, 245, 170], 10);
    const [tx, ty] = S(HEARTS);
    if (t >= WT("Newfoundland.", 2) - 0.1) {
      f.dot(tx, ty, 11);
      f.tag(tx + 200, ty + 64, "NEWFOUNDLAND", UKC, t - WT("Newfoundland.", 2) + 0.1, 34);
    }
    const [ix, iy] = S(IE_C);
    const [nx, ny] = S(NF_C);
    if (t >= WT("worked.", 2) - 0.1) {
      f.face(ix, iy, 62, "happy", t - WT("worked.", 2) + 0.1);
      f.face(nx, ny, 62, "happy", t - WT("worked.", 2));
    }
    f.put("us_sailor_cheer", { xy: [620, 1340] }, 290, WT("worked.", 2) - 0.1, WT("fished") - 0.1);
    f.put("uk_sailor_pull", { xy: [620, 1340] }, 300, WT("fished"), WT("Two", 2) - 0.1);
    f.put("uk_sailor_point", { xy: [620, 1340] }, 300, WT("Two", 2), WT("News", 2) - 0.1);
  }
  // ---- news: over a week by ship, minutes by cable
  if (WT("News", 2) <= t && t < WT("Today")) {
    const both = [...CABLE65, ...FINISH65.slice(1)];
    cable(f, both, CAB_COL);
    cable(f, CABLE66, CAB_COL);
    const fast = t >= WT("now") - 0.1;
    pulses(f, CABLE66, fast ? 0.7 : 1.8, 3);
    pulses(f, both, fast ? 0.7 : 1.8, 3);
    if (t < WT("So:", 3) + 0.3) voyage(f, MAIL, UKC, 0.6 * ease((t - WT("News", 2)) / 3.0), "icon_uk_ship", 110, 1);
    const [nx, ny] = S(NYC_P);
    f.dot(nx, ny, 12);
    // the recap: a party, a fire, a fried wire
    f.put("icon_fireworks", { xy: [210, 1180] }, 220, WT("party,", 2) - 0.1, WT("Today") - 0.1);
    f.put("icon_city_hall_fire", { xy: [490, 1180] }, 250, WT("fire,", 3) - 0.1, WT("Today") - 0.1);
    f.put("icon_snap", { xy: [770, 1150] }, 170, WT("wire...", 3) - 0.1, WT("Today") - 0.1);
  }
  // ---- today: almost all data between continents runs under the sea
  if (WT("Today") <= t) {
    MODERN.forEach((P, i) => {
      const t0 = WT("Today") + 0.3 + i * 0.25;
      if (t >= t0) {
        cable(f, P, NEW_COL, ease((t - t0) / 1.2), 8);
        if (t >= WT("data") - 0.1) pulses(f, P, 1.1 + 0.13 * i, 2, [210, 250, 255], 9);
      }
    });
    const p = f.put("op_tap", { xy: [230, 1340] }, 290, WT("Today") + 0.2, WT("video") - 0.1);
    if (p && t >= WT("data") - 0.1 && t < WT("video") - 0.1) f.bubble(p[0], p[1], "BEEP BEEP", t - WT("data") + 0.1, false, 34);
    const q = t >= WT("video") ? f.put("op_shocked", { xy: [230, 1340] }, 300, WT("video"), 1e9) : null;
    if (q && t >= WT("Hmm.") - 0.1) f.bubble(q[0], q[1], "HMM.", t - WT("Hmm.") + 0.1, false, 38);
  }
};

const overlays = (f: Frame) => {
  const t = f.t;
  f.bigtext("1858", t - 0.2, WT("party") - 0.2, 330, 160, YEL);
  if (WT("cable.") <= t && t < WT("A", 3) - 0.1) f.sticker("A PARTY FOR A CABLE", "y", t - WT("cable."), 1);
  if (WT("fire.") <= t && t < WT("A", 3) - 0.1) f.sticker("CITY HALL ON FIRE", "r", t - WT("fire."), 2);
  if (WT("later...") <= t && t < WT("Back") - 0.1) f.sticker("A FEW WEEKS LATER...", "b", t - WT("later..."), 1);
  if (WT("dead.") <= t && t < WT("Back") - 0.1) f.stamp("DEAD.", t - WT("dead."), 540, 1120, 96);
  if (WT("More") <= t && t < WT("So") - 0.1) f.sticker("MORE THAN A WEEK", "r", t - WT("More"), 1);
  if (WT("Every") <= t && t < WT("So") - 0.1) f.sticker("EVERY. SINGLE. TIME.", "b", t - WT("Every"), 2);
  if (WT("Under") <= t && t < WT("No") - 0.1) f.sticker("UNDER THE ATLANTIC", "b", t - WT("Under"), 1);
  if (WT("much") <= t && t < WT("So", 2) - 0.1) f.sticker("TOO MUCH CABLE", "r", t - WT("much"), 1);
  if (WT("half.") <= t && t < WT("They", 2) - 0.1) f.sticker("HALF EACH", "y", t - WT("half."), 1);
  if (WT("middle") <= t && t < WT("Simple.") - 0.1) f.sticker("MEET IN THE MIDDLE", "g", t - WT("middle"), 1);
  if (WT("Simple.") <= t && t < WT("It") - 0.1) f.sticker("SIMPLE.", "g", t - WT("Simple."), 1);
  if (WT("Neat.") <= t && t < WT("It") - 0.1) f.sticker("NEAT.", "g", t - WT("Neat."), 2);
  if (WT("Done.") <= t && t < WT("It") - 0.1) f.sticker("DONE.", "g", t - WT("Done."), 3);
  if (WT("snapped.") <= t && t < WT("They", 3)) f.stamp("SNAP!", t - WT("snapped."), 540, 1120, 96);
  if (WT("snapped", 2) <= t && t < WT("Then,", 2) - 0.1) f.stamp("SNAP AGAIN!", t - WT("snapped", 2), 540, 1120, 84);
  f.bigtext("AUGUST 1858", t - WT("August") + 0.1, WT("worked!") - WT("August") + 0.2, 330, 110, YEL);
  if (WT("worked!") <= t && t < WT("The", 7) - 0.1) f.sticker("IT WORKED!", "g", t - WT("worked!"), 1);
  if (WT("message:") <= t && t < WT("Short.") - 0.1) f.sticker("THE FIRST BIG MESSAGE", "y", t - WT("message:"), 1);
  if (WT("Short.") <= t && t < WT("America") - 0.1) f.sticker("SHORT.", "g", t - WT("Short."), 1);
  if (WT("Polite.") <= t && t < WT("America") - 0.1) f.sticker("POLITE.", "b", t - WT("Polite."), 2);
  if (WT("slow.") <= t && t < WT("America") - 0.1) f.sticker("PAINFULLY SLOW", "r", t - WT("slow."), 3);
  if (WT("wild.") <= t && t < WT("Then", 3) - 0.1) f.sticker("AMERICA WENT WILD", "y", t - WT("wild."), 1);
  if (WT("fire.", 2) <= t && t < WT("Then", 3) - 0.1) f.sticker("CITY HALL ON FIRE", "r", t - WT("fire.", 2), 2);
  if (WT("power!") <= t && t < WT("fried") - 0.1) f.sticker("MORE VOLTAGE", "y", t - WT("power!"), 1);
  if (WT("cable.", 4) <= t && t < WT("silence.") - 0.1) f.stamp("FRIED.", t - WT("cable.", 4), 540, 1120, 96);
  if (WT("silence.") <= t && t < WT("Eight") - 0.1) f.sticker("SILENCE", "b", t - WT("silence."), 1);
  if (WT("hoax.") <= t && t < WT("Eight") - 0.1) f.sticker("A HOAX?!", "r", t - WT("hoax."), 2);
  if (WT("Eight") <= t && t < WT("biggest") - 0.1) f.sticker("8 YEARS LATER", "y", t - WT("Eight"), 1);
  if (WT("biggest") <= t && t < WT("A", 7) - 0.1) f.sticker("BIGGEST SHIP ON EARTH", "b", t - WT("biggest"), 1);
  if (WT("flop") <= t && t < WT("except") - 0.1) f.sticker("A HUGE FLOP", "r", t - WT("flop"), 1);
  if (WT("except") <= t && t < WT("In", 4) - 0.1) f.sticker("...EXCEPT THIS", "g", t - WT("except"), 1);
  f.bigtext("1866", t - WT("1866,") + 0.1, WT("cable", 5) - WT("1866,") + 0.6, 330, 150, YEL);
  if (WT("worked.", 2) <= t && t < WT("They", 5) - 0.1) f.sticker("IT WORKED!", "g", t - WT("worked.", 2), 1);
  if (WT("lost") <= t && t < WT("Two", 2) - 0.1) f.sticker("LAST YEAR'S LOST CABLE", "b", t - WT("lost"), 1);
  if (WT("cables!") <= t && t < WT("News", 2) - 0.1) f.sticker("TWO CABLES!", "y", t - WT("cables!"), 1);
  if (WT("over") <= t && t < WT("So:", 3) - 0.1) f.sticker("SHIP: OVER A WEEK", "b", t - WT("over"), 1);
  if (WT("minutes.") <= t && t < WT("So:", 3) - 0.1) f.sticker("CABLE: MINUTES", "y", t - WT("minutes."), 2);
  if (WT("great-grandfather") <= t && t < WT("Today") - 0.1) f.sticker("GREAT-GRANDFATHER OF THE INTERNET", "y", t - WT("great-grandfather"), 1);
  if (WT("data") <= t) f.sticker("ALMOST ALL DATA", "y", t - WT("data"), 1);
  if (WT("sea.") <= t) f.sticker("RUNS UNDER THE SEA", "b", t - WT("sea."), 2);
  f.caption();
};

const MapFrame: React.FC<{ alive: boolean; kapak: boolean; kamera?: number[] }> = ({ alive, kapak, kamera }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const cams = kamera ? [new Cam(D, kamera[0], kamera[1], kamera[2])] : alive ? blurCams(D, t, LIVE) : blurCams(D, t).slice(0, 1);
  const cam = cams[0];
  const f = new Frame(D, cam, t, "kablo", alive);
  if (kapak) f.figScale = 1.55;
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
export const Kablo: React.FC<{ alive?: boolean; kapak?: boolean; kamera?: number[] }> = ({ alive = false, kapak = false, kamera }) => {
  return (
    <AbsoluteFill>
      <MapFrame alive={alive} kapak={kapak} kamera={kamera} />
      <Audio src={staticFile("kablo/audio.wav")} />
    </AbsoluteFill>
  );
};

export const KABLO_FRAMES = Math.floor(D.total * D.fps);
