// "Why Does Suriname Speak Dutch?" ported from konular/surinam/story.py (same timing, camera and places).
import React from "react";
import { AbsoluteFill, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import raw from "../../public/surinam/data.json";
import { Cam, Live, StoryData, along, blurCams, ease, makeWT } from "../lms/map";
import { Frame, YEL } from "../lms/draw";
import { Atmos, Ground } from "../lms/Ground";

const D = raw as unknown as StoryData;
const WT = makeWT(D);
const G = D.geoms;
const [NLC, ENC, ESC, PTC, FRC] = [
  [225, 115, 35],
  [60, 80, 160],
  [200, 55, 45],
  [40, 130, 80],
  [130, 80, 170],
];
type LL = [number, number];
const NYC_P: LL = [-74.0, 40.71];
const PARA: LL = [-55.17, 5.85];
const BREDA: LL = [4.78, 51.59];
const SR_C: LL = [-55.9, 4.1];
const GY_C: LL = [-58.9, 5.4];
const GF_C: LL = [-53.1, 3.9];
const VE_C: LL = [-65.5, 7.0];
const BR_C: LL = [-60.5, -0.5];
const NL_C: LL = [5.6, 52.3];
const EN_C: LL = [-1.6, 52.6];
const EN_ROUTE = [[-14.0, 47.0], [-15.0, 47.0], [-35.0, 44.0], [-55.0, 42.0], [-68.0, 40.2], [-73.9, 40.42]];
const NL_ROUTE = [[3.3, 51.7], [1.7, 51.1], [0.3, 50.45], [-1.2, 50.15], [-3.0, 49.95], [-6.0, 49.0], [-12.0, 44.0], [-20.0, 30.0], [-28.0, 18.0], [-40.0, 12.0], [-48.5, 11.8]];
const INDIA = [[14.5, -4.0], [-10.0, -2.0], [-36.0, 9.0], [-46.0, 12.5]];
const JAVA = [[14.5, -9.0], [-12.0, -6.0], [-36.0, 0.5], [-45.0, 2.0]];
// ---- the living extras: when a country lifts off the map, where the camera punches in
const SR_LIFT = [0.1, WT("Dutch?"), WT("Suriname."), WT("Dutch", 2), WT("grabs"), WT("independent."), WT("only")];
const LIFTS: Record<string, number[]> = {
  SR: SR_LIFT,
  VE: [WT("Spanish,")],
  BR: [WT("Portuguese,")],
  GY: [WT("English,")],
  GF: [WT("French.")],
  UK: [WT("England")],
  NL: [WT("Netherlands")],
};
/** 0..1: up in 0.25 s, held 0.8 s, down in 0.5 s, around each event */
const lift = (t: number, key: string) =>
  Math.max(0, ...(LIFTS[key] ?? []).map((e) => ease((t - e + 0.1) / 0.25) * (1 - ease((t - e - 0.95) / 0.5))));
const LIVE: Live = {
  breathe: 1,
  punches: [WT("Seriously."), WT("Dutch?"), WT("furious."), WT("grabs"), WT("Again."), WT("independent."), WT("only")],
};
const fsize = (pxd: number, k = 1, lo = 60, hi = 140) => Math.max(lo, Math.min(hi, pxd * k));

/** dashed trail that ends at the ship; the ship turns to face where it sails (faces: 1 = sprite drawn facing right) */
const voyage = (f: Frame, P: number[][], col: number[], u: number, ship: string, h = 130, faces = 1, w = 6) => {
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
  if (u > 0.01) f.pathLine(P, col, Math.max(0.02, u), w, true);
  const [x, y] = f.cam.scr(lo, la);
  if (!f.alive) {
    f.sprite(ship, x, y + 10, h, { shadow: false, flip: dx * faces < 0 });
    return;
  }
  // bob and rock on the waves; a V of foam behind the ship while it sails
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

const scene = (f: Frame) => {
  const { t, cam } = f;
  const pxd = cam.pxd;
  const S = (ll: LL) => cam.scr(ll[0], ll[1]);
  const hist = WT("In", 2) <= t && t < WT("In", 7);
  const grab = WT("grabs");
  // ---- owners / languages
  if (!hist) {
    // the language colours spread out from Suriname (at the start, and again when the story returns to today)
    const t0 = t < WT("In", 2) ? 0 : WT("In", 7);
    const sp = { from: SR_C, u: f.alive ? (t - t0) / 1.0 : 1 };
    f.fill(G.VE, ESC, 0.6, { ...sp, lift: lift(t, "VE") });
    f.fill(G.BR, PTC, 0.6, { ...sp, lift: lift(t, "BR") });
    f.fill(G.GY, ENC, 0.6, { ...sp, lift: lift(t, "GY") });
    f.fill(G.GF, FRC, 0.6, { ...sp, lift: lift(t, "GF") });
    f.fill(G.SR, NLC, 0.75, { ...sp, lift: lift(t, "SR") });
  } else {
    const u = f.alive ? (t - WT("In", 2)) / 0.8 : 1;
    f.fill(G.UK, ENC, 0.72, { from: EN_C, u, lift: lift(t, "UK") });
    f.fill(G.NL, NLC, 0.72, { from: NL_C, u, lift: lift(t, "NL") });
    const l = lift(t, "SR");
    if (t < grab + 0.3) f.fill(G.SR, ENC, 0.72, { lift: l });
    else if (f.alive) {
      // the new owner's colour washes over the country from the port the fleet sailed into
      const w = (t - grab - 0.3) / 0.9;
      if (w < 1) f.fill(G.SR, ENC, 0.72, { lift: l });
      f.fill(G.SR, NLC, 0.75, { from: PARA, u: w, lift: l });
    } else {
      f.fill(G.SR, NLC, 0.75 * ease((t - grab - 0.3) / 0.6));
      f.fill(G.SR, ENC, 0.72 * (1 - ease((t - grab - 0.3) / 0.6)));
    }
  }
  f.setMark();
  // ---- hook: Suriname is surprised; New York is the reason
  if (t < WT("This")) {
    const [x, y] = S(SR_C);
    f.face(x, y, fsize(pxd, 1.1, 70, 150), t >= WT("Dutch?") - 0.2 ? "shocked" : "calm", t - 0.1);
    if (t >= WT("Because") - 0.1) {
      const [nx, ny] = S(NYC_P);
      f.dot(nx, ny, 12);
      f.put("icon_skyscrapers", { ll: [NYC_P[0] - 1.0, NYC_P[1] + 0.6] }, 170, WT("New") - 0.1, WT("This") - 0.1, { shadow: false });
      if (t >= WT("York.")) f.tag(nx + 40, ny + 70, "NEW YORK", ENC, t - WT("York."), 40);
      if (t >= WT("Seriously.")) f.bubble(x, y - 75, "?!", t - WT("Seriously."), true, 44);
    }
  }
  // ---- this is Suriname: a local says hallo
  if (WT("This") <= t && t < WT("All")) {
    const [x, y] = S(SR_C);
    f.face(x, y + 60, fsize(pxd, 1.0, 80, 140), "happy", t - WT("This"));
    if (t >= WT("Suriname.") - 0.1) f.tag(x, y + 230, "SURINAME", NLC, t - WT("Suriname.") + 0.1, 42);
    const p = f.put("sr_man_wave", { xy: [230, 1340] }, 310, WT("This") + 0.2, WT("All") - 0.1);
    if (p && t >= WT("Suriname.") + 0.3) f.bubble(p[0], p[1], "HALLO!", t - WT("Suriname.") - 0.3, true);
  }
  // ---- the neighbours: every one speaks something else
  if (WT("All") <= t && t < WT("In", 2)) {
    const fs = 72;
    const next: Record<string, number> = {
      "Spanish,": WT("Portuguese,"),
      "Portuguese,": WT("English,"),
      "English,": WT("French."),
      "French.": WT("And"),
    };
    for (const [c, w_, txt] of [
      [VE_C, "Spanish,", "¡HOLA!"],
      [BR_C, "Portuguese,", "OLÁ!"],
      [GY_C, "English,", "HELLO!"],
      [GF_C, "French.", "BONJOUR!"],
    ] as [LL, string, string][]) {
      const [x, y] = S(c);
      f.face(x, y, fs, "happy", t - WT("All") - 0.2);
      const w0 = WT(w_);
      if (w0 - 0.1 <= t && t < next[w_] + 0.1) f.bubble(x, y - fs * 0.45, txt, t - w0 + 0.1, true, 38);
    }
    const [x, y] = S(SR_C);
    f.face(x, y, 84, t >= WT("Dutch", 2) - 0.1 ? "smug" : "calm", t - WT("All"));
    if (t >= WT("Dutch", 2) - 0.1) f.bubble(x, y - 70, "HALLO!", t - WT("Dutch", 2) + 0.1, true, 42);
  }
  // ---- Europe, 1600s: rivals
  if (WT("In", 2) <= t && t < WT("In", 3)) {
    const [ex, ey] = S(EN_C);
    const [nx, ny] = S(NL_C);
    const fs = fsize(pxd, 1.4, 80, 120);
    const ang = t >= WT("bitter") - 0.1;
    if (t >= WT("England") - 0.1) f.face(ex, ey, fs, ang ? "angry" : "calm", t - WT("England") + 0.1);
    if (t >= WT("Netherlands") - 0.1) f.face(nx, ny, fs * 0.85, ang ? "angry" : "calm", t - WT("Netherlands") + 0.1);
    f.put("en_officer_point", { xy: [230, 1340] }, 300, WT("England") - 0.1, WT("In", 3) - 0.1);
    f.put("nl_sailor_point", { xy: [560, 1340] }, 300, WT("Netherlands") - 0.1, WT("In", 3) - 0.1, { flip: true });
    (
      [
        ["icon_sugar", "sugar,"],
        ["icon_fur", "furs"],
        ["icon_nl_ship", "ports."],
      ] as [string, string][]
    ).forEach(([nm, w_], j) => f.put(nm, { xy: [220 + j * 300, 600] }, 170, WT(w_) - 0.1, WT("In", 3) - 0.1, { shadow: false }));
  }
  // ---- 1664: English warships take New Amsterdam
  if (WT("In", 3) <= t && t < WT("The", 5)) {
    if (t < WT("New", 2) + 0.5) {
      if (t >= WT("English", 2) - 0.1) voyage(f, EN_ROUTE, ENC, ease((t - WT("English", 2) + 0.1) / 2.6), "icon_en_ship", 130, -1);
      const [x, y] = S(EN_C);
      f.face(x, y, 70, "smug", t - WT("In", 3));
    } else {
      const [nx, ny] = S(NYC_P);
      f.put("icon_new_amsterdam", { ll: [NYC_P[0] - 0.2, NYC_P[1] + 0.1] }, 300, WT("New", 2) + 0.2, WT("The", 5) - 0.1, { shadow: false });
      f.flag(Math.floor(nx) + 140, Math.floor(ny) - 10, t < WT("rename") ? "nl" : "en", 1.1);
      if (t < WT("rename") + 0.6) f.tag(nx + 260, ny + 60, "NEW AMSTERDAM", NLC, t - WT("Amsterdam.") + 0.1, 40);
      if (WT("rename") <= t && t < WT("rename") + 0.6) f.redX(nx + 260, ny + 60, t - WT("rename"), 60);
      if (t >= WT("New", 3) - 0.1) f.tag(nx + 260, ny + 60, "NEW YORK", ENC, t - WT("New", 3) + 0.1, 46);
      const p = f.put("nl_merchant_sad", { xy: [230, 1340] }, 300, WT("give") - 0.1, WT("The", 5) - 0.1);
      f.put("en_officer_laugh", { xy: [560, 1340] }, 300, WT("rename") - 0.2, WT("The", 5) - 0.1);
      if (p && WT("give") <= t && t < WT("English", 3)) f.bubble(p[0], p[1], "OKAY...", t - WT("give"), false, 36);
    }
  }
  // ---- 1667: the furious Dutch grab Suriname
  if (WT("The", 5) <= t && t < WT("Then")) {
    if (t < WT("Suriname.", 2) - 0.1) {
      if (t < WT("a", 4) - 0.1) {
        const [x, y] = S(NL_C);
        f.face(x, y, 80, "angry", t - WT("furious.") + 0.2);
      }
      const [nx, ny] = S(NYC_P);
      f.dot(nx, ny, 10);
      f.flag(Math.floor(nx) + 20, Math.floor(ny), "en", 0.7);
      const [x, y] = S(SR_C);
      f.face(x, y, 70, t < WT("grabs") ? "calm" : "shocked", t - WT("The", 5));
      if (t >= WT("a", 4) - 0.1) voyage(f, NL_ROUTE, NLC, ease((t - WT("a", 4) + 0.1) / 3.0), "icon_nl_ship", 130, 1);
      f.put("nl_sailor_point", { xy: [680, 1340] }, 290, WT("So") - 0.1, WT("Suriname.", 2) - 0.2);
    } else {
      const [x, y] = S(SR_C);
      f.face(x, y + 60, 130, "shocked", t - WT("Suriname.", 2));
      const [px, py] = S(PARA);
      f.flag(Math.floor(px), Math.floor(py), "nl", 1.1);
      f.put("nl_sailor_cheer", { xy: [230, 1340] }, 310, WT("Suriname.", 2) + 0.3, WT("Then") - 0.1);
    }
  }
  // ---- Breda: keep what you grabbed
  if (WT("Then") <= t && t < WT("England", 2)) {
    const [bx, by] = S(BREDA);
    f.dot(bx, by, 12);
    if (t >= WT("Breda") - 0.1) f.tag(bx, by + 70, "BREDA", NLC, t - WT("Breda") + 0.1, 40);
    f.put("en_envoy_scroll", { xy: [230, 1340] }, 300, WT("both", 2) - 0.1, WT("England", 2) - 0.1);
    f.put("nl_envoy_shake", { xy: [560, 1340] }, 300, WT("sides") - 0.1, WT("England", 2) - 0.1);
    if (t >= WT("peace.") - 0.1) f.put("icon_treaty", { xy: [400, 960] }, 200, WT("peace.") - 0.1, WT("rule") - 0.1, { shadow: false });
  }
  // ---- the result + sugar vs a muddy fur town
  if (WT("England", 2) <= t && t < WT("In", 6)) {
    const [nx, ny] = S(NYC_P);
    f.dot(nx, ny, 10);
    f.flag(Math.floor(nx) + 20, Math.floor(ny), "en", 0.9);
    if (t >= WT("York.", 3) - 0.3) f.tag(nx + 60, ny + 70, "NEW YORK", ENC, t - WT("York.", 3) + 0.3, 36);
    if (t >= WT("keep", 2) - 0.2) {
      const [x, y] = S(SR_C);
      f.face(x, y, 75, "happy", t - WT("keep", 2) + 0.2);
      const [px, py] = S(PARA);
      f.flag(Math.floor(px) + 60, Math.floor(py) - 40, "nl", 0.9);
    }
    f.put("en_envoy_smug", { xy: [560, 1340] }, 290, WT("keeps") - 0.1, WT("And", 2) - 0.1);
    f.put("nl_envoy_thumbs", { xy: [800, 1340] }, 290, WT("keep", 2) - 0.1, WT("In", 6) - 0.1);
    if (t >= WT("Sugar", 3) - 0.1) f.put("icon_sugar", { ll: [-38.0, 16.0] }, 150, WT("Sugar", 3) - 0.1, WT("In", 6) - 0.1, { shadow: false });
    if (t >= WT("fur") - 0.1) f.put("icon_fur", { ll: [-55.0, 30.0] }, 140, WT("fur") - 0.1, WT("In", 6) - 0.1, { shadow: false });
  }
  // ---- 1673: New York taken back... and returned
  if (WT("In", 6) <= t && t < WT("Suriname", 4)) {
    const [nx, ny] = S(NYC_P);
    const dutch = WT("back...") - 0.1 <= t && t < WT("return");
    f.put("icon_new_amsterdam", { ll: [NYC_P[0] - 0.2, NYC_P[1] + 0.1] }, 300, WT("In", 6) + 0.3, WT("Suriname", 4) - 0.1, { shadow: false });
    f.flag(Math.floor(nx) + 140, Math.floor(ny) - 10, dutch ? "nl" : "en", 1.1);
    f.put("nl_sailor_cheer", { xy: [230, 1340] }, 300, WT("back...") - 0.2, WT("return") - 0.1);
    f.put("nl_merchant_shocked", { xy: [230, 1340] }, 300, WT("return"), WT("Suriname", 4) - 0.1);
    const q = f.put("en_officer_laugh", { xy: [560, 1340] }, 300, WT("return") + 0.1, WT("Suriname", 4) - 0.1);
    if (q && t >= WT("later.") - 0.1) f.bubble(q[0], q[1], "THANKS!", t - WT("later.") + 0.1, true, 38);
  }
  // ---- 300 years Dutch; plantations; workers from India and Java
  if (WT("Suriname", 4) <= t && t < WT("In", 7)) {
    const [x, y] = S(SR_C);
    const sad = WT("plantations") - 0.1 <= t;
    if (t < WT("Later", 2)) {
      f.face(x, y + 40, fsize(pxd, 1.0, 80, 130), sad ? "sad" : "happy", t - WT("Suriname", 4));
      const [px, py] = S(PARA);
      f.flag(Math.floor(px), Math.floor(py) - 10, "nl", 1.0);
      if (sad) f.put("icon_sugar", { ll: [-53.0, 5.2] }, 150, WT("plantations") - 0.1, WT("Later", 2) - 0.1, { shadow: false });
    } else {
      f.face(x, y, 70, "happy", t - WT("Later", 2));
      for (const [t0, P] of [
        [WT("Later", 2), INDIA],
        [WT("Later", 2) + 0.35, JAVA],
      ] as [number, number[][]][])
        if (t >= t0) voyage(f, P, [30, 120, 70], ease((t - t0) / 2.7), "icon_nl_ship", 105, 1, 9);
    }
  }
  // ---- 1975: independence, Dutch stays
  if (WT("In", 7) <= t && t < WT("So", 2)) {
    const [x, y] = S(SR_C);
    f.face(x, y + 60, 130, "happy", t - WT("In", 7));
    const [px, py] = S(PARA);
    f.flag(Math.floor(px), Math.floor(py), t >= WT("independent.") - 0.1 ? "sr" : "nl", 1.2);
    const p = f.put("sr_man_talk", { xy: [230, 1340] }, 310, WT("Suriname", 5) - 0.1, WT("So", 2) - 0.1);
    if (p && t >= WT("stays.", 2) - 0.1) f.bubble(p[0], p[1], "HALLO!", t - WT("stays.", 2) + 0.1, true);
  }
  // ---- the trade: skyscrapers vs rainforest
  if (WT("So", 2) <= t && t < WT("and", 8)) {
    const [nx, ny] = S(NYC_P);
    f.dot(nx, ny, 10);
    f.put("icon_skyscrapers", { ll: [-65.0, 35.5] }, 170, WT("skyscrapers.") - 0.2, WT("and", 8) - 0.1, { shadow: false });
    f.put("icon_rainforest", { ll: [-68.0, -5.0] }, 160, WT("rainforest...") - 0.2, WT("and", 8) - 0.1, { shadow: false });
    const [x, y] = S(SR_C);
    f.face(x, y, 75, t < WT("skyscrapers.") ? "worried" : "smug", t - WT("So", 2));
  }
  // ---- ending: the only Dutch-speaking country in South America
  if (WT("and", 8) <= t) {
    const [x, y] = S(SR_C);
    f.face(x, y, fsize(pxd, 2.6, 70, 110), t >= WT("Honestly?") ? "laugh" : "happy", t - WT("and", 8));
    f.put(t >= WT("Honestly?") ? "sr_man_shrug" : "sr_man_wave", { xy: [230, 1340] }, 300, WT("only") - 0.1);
  }
};

const overlays = (f: Frame) => {
  const t = f.t;
  if (0.2 <= t && t < WT("Because") - 0.1) f.bigtext("DUTCH... IN SOUTH AMERICA?!", t - 0.2, 99, 420, 64, YEL);
  if (WT("Because") <= t && t < WT("This") - 0.1) f.sticker("BECAUSE OF NEW YORK", "b", t - WT("Because"), 1);
  if (WT("Dutch", 2) - 0.1 <= t && t < WT("In", 2) - 0.1) f.sticker("DUTCH?!", "y", t - WT("Dutch", 2) + 0.1, 1);
  f.bigtext("1600s", t - WT("1600s,") + 0.1, WT("bitter") - WT("1600s,"), 400, 140);
  if (WT("rivals.") <= t && t < WT("Both") - 0.1) f.sticker("RIVALS", "r", t - WT("rivals."), 1);
  f.bigtext("1664", t - WT("1664,") + 0.1, WT("warships") - WT("1664,"));
  if (WT("fight.") <= t && t < WT("rename") - 0.2) f.sticker("NO FIGHT", "y", t - WT("fight."), 1);
  if (WT("furious.") <= t && t < WT("So") - 0.1) f.sticker("FURIOUS", "r", t - WT("furious."), 1);
  f.bigtext("1667", t - WT("1667,") + 0.1, WT("fleet") - WT("1667,"));
  if (WT("sugar", 2) <= t && t < WT("Suriname.", 2) - 0.1) f.sticker("ENGLISH SUGAR COLONY", "b", t - WT("sugar", 2), 1);
  if (WT("Suriname.", 2) <= t && t < WT("Then") - 0.1) f.sticker("NOW DUTCH!", "y", t - WT("Suriname.", 2), 1);
  if (WT("peace.") <= t && t < WT("rule") - 0.1) f.sticker("PEACE TALKS", "g", t - WT("peace."), 1);
  if (WT("simple:") <= t && t < WT("England", 2) - 0.1) f.sticker("KEEP WHAT YOU GRABBED", "y", t - WT("simple:"), 1);
  if (WT("keeps") <= t && t < WT("And", 2) - 0.1) f.sticker("ENGLAND: NEW YORK", "b", t - WT("keeps"), 1);
  if (WT("keep", 2) <= t && t < WT("And", 2) - 0.1) f.sticker("DUTCH: SURINAME", "y", t - WT("keep", 2), 2);
  if (WT("gold") <= t && t < WT("muddy") - 0.1) f.sticker("SUGAR = GOLD", "y", t - WT("gold"), 1);
  if (WT("muddy") <= t && t < WT("In", 6) - 0.1) f.sticker("NEW YORK = MUD + FUR", "b", t - WT("muddy"), 1);
  f.bigtext("1673", t - WT("1673") + 0.1, WT("even") - WT("1673") + 0.3);
  if (WT("Again.") <= t && t < WT("Suriname", 4) - 0.1) f.stamp("AGAIN.", t - WT("Again."), 540, 330, 96);
  if (WT("three") <= t && t < WT("Its") - 0.1) f.sticker("300 YEARS DUTCH", "y", t - WT("three"), 1);
  if (WT("enslaved") <= t && t < WT("Later", 2) - 0.1) f.sticker("BUILT ON SLAVERY", "r", t - WT("enslaved"), 1);
  if (WT("India") <= t && t < WT("In", 7) - 0.1) f.sticker("FROM INDIA", "g", t - WT("India"), 1);
  if (WT("Java.") <= t && t < WT("In", 7) - 0.1) f.sticker("FROM JAVA", "g", t - WT("Java."), 2);
  f.bigtext("1975: INDEPENDENCE", t - WT("1975") + 0.1, WT("Dutch", 10) - WT("1975") - 0.2, 400, 78, YEL);
  if (WT("Dutch", 10) <= t && t < WT("So", 2) - 0.1) f.sticker("DUTCH STAYS", "y", t - WT("Dutch", 10), 1);
  if (WT("trade?") <= t && t < WT("New", 7) - 0.1) f.sticker("BAD TRADE?", "r", t - WT("trade?"), 1);
  if (WT("skyscrapers.") <= t && t < WT("and", 8) - 0.1) f.sticker("NEW YORK: SKYSCRAPERS", "b", t - WT("skyscrapers."), 1);
  if (WT("rainforest...") <= t && t < WT("and", 8) - 0.1) f.sticker("SURINAME: RAINFOREST", "g", t - WT("rainforest..."), 2);
  if (t >= WT("only")) f.sticker("THE ONLY DUTCH-SPEAKING", "y", t - WT("only"), 1);
  if (t >= WT("South", 3)) f.sticker("COUNTRY IN SOUTH AMERICA", "y", t - WT("South", 3), 2);
  if (t >= WT("Both", 3)) f.sticker("WIN-WIN?", "g", t - WT("Both", 3), 3);
  f.caption();
};

const MapFrame: React.FC<{ alive: boolean; kapak: boolean; kamera?: number[] }> = ({ alive, kapak, kamera }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const cams = kamera ? [new Cam(D, kamera[0], kamera[1], kamera[2])] : alive ? blurCams(D, t, LIVE) : blurCams(D, t).slice(0, 1);
  const cam = cams[0];
  const f = new Frame(D, cam, t, "surinam", alive);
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

/** alive: the "living map" version (moving sea, cloud shadows, lifted countries, squash and sway, ...) */
/** kapak: the picture alone (no captions, stickers or big texts), as a background for covers */
/** kamera: [lon, lat, span] holds the camera there (covers) */
export const Surinam: React.FC<{ alive?: boolean; kapak?: boolean; kamera?: number[] }> = ({ alive = false, kapak = false, kamera }) => {
  return (
    <AbsoluteFill>
      <MapFrame alive={alive} kapak={kapak} kamera={kamera} />
      <Audio src={staticFile("surinam/audio.wav")} />
    </AbsoluteFill>
  );
};

export const SURINAM_FRAMES = Math.floor(D.total * D.fps);
