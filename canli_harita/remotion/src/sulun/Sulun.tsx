// "The Island That Changes Country Every 6 Months" (Pheasant Island in the Bidasoa, Spain/France, since 1659).
// Map, shapes, camera keys and word times come from konular/sulun_adasi/story.py
// (python canli_harita/araclar/disa_aktar.py konular/sulun_adasi).
import React from "react";
import { AbsoluteFill, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import raw from "../../public/sulun_adasi/data.json";
import { Cam, Live, StoryData, blurCams, eback, ease, makeWT } from "../lms/map";
import { Frame, YEL } from "../lms/draw";
import { Atmos, Ground } from "../lms/Ground";
import { Bill, Flag3, Slab, Uc } from "./Uc";

const D = raw as unknown as StoryData;
const WT = makeWT(D);
const G = D.geoms;
const ESC = [232, 138, 32];
const FRC = [52, 88, 200];
const RIVC = [60, 120, 170];
type LL = [number, number];
const ISLE: LL = [-1.76547, 43.34282];
const IRUN: LL = [-1.789, 43.338];
const HENDAYE: LL = [-1.762, 43.356];
const ES_C: LL = [-4.2, 41.4];
const FR_C: LL = [2.4, 46.6];
const BID: LL = [-1.7655, 43.3425];
const ENDS: LL[] = [
  [-1.7668, 43.34255],
  [-1.7643, 43.34315],
];

// ---- who owns the island at time t
type Who = "es" | "fr";
const FLIPS_HOOK = [WT("island"), WT("changes"), WT("country"), WT("every"), WT("six"), WT("months.")];
const owner = (t: number): Who => {
  if (t < WT("From")) {
    // the hook: it flips on every word
    const n = FLIPS_HOOK.filter((w) => t >= w - 0.05).length;
    return n % 2 === 0 ? "es" : "fr";
  }
  if (t < WT("it's", 2) - 0.1) return "es"; // February to July
  if (t < WT("flips.") - 0.1) return "fr"; // August to January
  if (t < WT("It")) return Math.floor((t - WT("flips.") + 0.1) / 0.35) % 2 === 0 ? "es" : "fr";
  if (WT("And", 4) <= t && t < WT("Even", 2)) return Math.floor((t - WT("And", 4)) / 0.55) % 2 === 0 ? "es" : "fr"; // take turns
  if (WT("Six", 2) <= t && t < WT("Six", 3) - 0.1) return "fr"; // the French town's half
  if (WT("Six", 3) - 0.1 <= t && t < WT("One", 2)) return "es";
  if (t >= WT("One", 2)) return Math.floor((t - WT("One", 2)) / 0.6) % 2 === 0 ? "fr" : "es";
  return "es";
};
// between 1659 and "take turns" the island is shared: both colours
const shared = (t: number) => WT("Since") - 0.1 <= t && t < WT("And", 4);

const LIFTS: Record<string, number[]> = {
  ES: [WT("Spain", 1), WT("Spain.", 3)],
  FR: [WT("France.", 1), WT("France.", 3)],
};
const lift = (t: number, key: string) =>
  Math.max(0, ...(LIFTS[key] ?? []).map((e) => ease((t - e + 0.1) / 0.25) * (1 - ease((t - e - 0.95) / 0.5))));
const LIVE: Live = {
  breathe: 1,
  punches: [WT("months."), WT("flips."), WT("visit."), WT("Pyrenees."), WT("wedding."), WT("both."), WT("residents.")],
};

// ---- the 3D version (three.js): the camera looks down at 40 degrees; things standing on the map go to the 3D layer
const D3: StoryData = { ...D, tilt: (40 * Math.PI) / 180 };
type U3 = { bills: Bill[]; flags: Flag3[] };
let U: U3 | null = null;
/** a prop standing on the map: a 2D sprite, or an upright cut-out with a shadow in the 3D version */
const putLL = (f: Frame, name: string, ll: [number, number], h: number, t0: number, t1 = 1e9, opts: { flip?: boolean } = {}) => {
  if (!U) return f.put(name, { ll }, h, t0, t1, { shadow: false, ...opts });
  const t = f.t;
  if (!(t0 - 0.05 <= t && t < t1 + 0.3)) return null;
  const k = eback((t - t0) / 0.4) * (1 - ease((t - t1) / 0.3));
  U.bills.push({ name, ll, h: h * 0.8, k, flip: opts.flip, dy: -4 * Math.sin(t * 2.9 + ll[0] * 997) });
  return null;
};

const scene = (f: Frame) => {
  const { t, cam } = f;
  const S = (ll: number[]) => cam.scr(ll[0], ll[1]);
  const who = owner(t);
  // ---- the two countries; the island in its owner's colour (or striped while shared)
  // three zooms: the whole countries far away, the countries cut to a few degrees around the river in between, the
  // local land only when its box covers the whole screen (whole countries project to millions of px up close)
  const ppd = cam.s * D.map.K;
  const near = false, mid = false; // fills are clipped to the screen (Cam.clipRing), so the whole countries work at every zoom
  if (!U) {
    f.fill(near ? G.ESL : mid ? G.ESM : G.ES, ESC, 0.5, { lift: lift(t, "ES") });
    f.fill(near ? G.FRL : mid ? G.FRM : G.FR, FRC, 0.5, { lift: lift(t, "FR") });
    if (shared(t)) {
      const ph = Math.floor(t / 0.5) % 2;
      f.fill(G.ISLE, ph ? ESC : FRC, 0.85);
    } else f.fill(G.ISLE, who === "es" ? ESC : FRC, 0.85);
  }
  f.setMark();

  const [ix, iy] = S(ISLE);
  const close = ppd > 30000; // the island is big enough to stand things on
  const flagOn = (k = 1.5, need = 30000) => {
    if (ppd <= need) return;
    if (U) {
      if (shared(t))
        U.flags.push({ ll: ISLE, kind: "es", size: k * 0.8, dx: -45 }, { ll: ISLE, kind: "fr", size: k * 0.8, dx: 45 });
      else U.flags.push({ ll: ISLE, kind: who, size: k * 0.9 });
      return;
    }
    if (shared(t)) {
      // shared: both flags side by side
      f.flag(ix - 40, iy - 4, "es", k * 0.9);
      f.flag(ix + 46, iy - 10, "fr", k * 0.9);
    } else f.flag(ix + 12, iy - 8, who, k);
  };

  // ---- hook and the calendar: Spanish February to July, French August to January
  if (t < WT("It")) {
    flagOn(1.6);
    if (t >= WT("island") - 0.1 && t < WT("From")) f.tag(ix, iy + 150, "PHEASANT ISLAND", [70, 120, 60], t - WT("island") + 0.1, 40);
    f.put("icon_calendar", { xy: [200, 1330] }, 230, WT("From") - 0.1, WT("Nobody") - 0.1);
    f.put("es_gardener_thumbs", { xy: [560, 1340] }, 290, WT("Spanish.") - 0.1, WT("From", 2) - 0.1);
    f.put("fr_gardener_wave", { xy: [560, 1340] }, 290, WT("French.") - 0.1, WT("Nobody") - 0.1);
    f.put("icon_boxes", { xy: [300, 1330] }, 230, WT("packs.") - 0.1, WT("The") - 0.1);
    if (t >= WT("packs.") && t < WT("The") - 0.1) f.redX(300, 1220, t - WT("packs."), 90);
  }
  // ---- it sits in the Bidasoa, between Spain and France
  if (WT("It") <= t && t < WT("About")) {
    const [rx, ry] = S([-1.7735, 43.3405]);
    if (t >= WT("Bidasoa,") - 0.1 && t < WT("river") + 0.4) f.tag(rx, ry + 140, "BIDASOA RIVER", RIVC, t - WT("Bidasoa,") + 0.1, 40);
    if (t < WT("river") + 0.3) {
      const [ax, ay] = S(IRUN);
      const [hx, hy] = S(HENDAYE);
      f.tag(ax, ay + 70, "IRUN", ESC, t - WT("It") - 0.4, 34);
      f.tag(hx, hy - 60, "HENDAYE", FRC, t - WT("It") - 0.6, 34);
      flagOn(1.2);
    }
    if (t >= WT("Spain") - 0.1) {
      const [sx, sy] = S(ES_C);
      f.face(sx, sy, 70, "happy", t - WT("Spain") + 0.1);
      f.tag(sx, sy + 140, "SPAIN", ESC, t - WT("Spain") + 0.1, 44);
    }
    if (t >= WT("France.") - 0.1) {
      const [fx, fy] = S(FR_C);
      f.face(fx, fy, 70, "happy", t - WT("France.") + 0.1);
      f.tag(fx, fy + 140, "FRANCE", FRC, t - WT("France.") + 0.1, 44);
    }
    if (t >= WT("river") + 0.6) {
      const [bx, by] = S(BID);
      f.dot(bx, by, 14);
    }
  }
  // ---- about 200 metres; no houses, no people, no visitors
  if (WT("About") <= t && t < WT("In", 2)) {
    flagOn(1.5);
    if (t >= WT("two") - 0.1 && t < WT("No")) {
      const P = ENDS.map((e) => S(e));
      const k = ease((t - WT("two") + 0.1) / 0.6);
      const x1 = P[0][0] + (P[1][0] - P[0][0]) * k;
      const y1 = P[0][1] + (P[1][1] - P[0][1]) * k;
      f.svg(
        <>
          <line x1={P[0][0]} y1={P[0][1] + 70} x2={x1} y2={y1 + 70} stroke="rgb(52,36,30)" strokeWidth={14} strokeLinecap="round" />
          <line x1={P[0][0]} y1={P[0][1] + 70} x2={x1} y2={y1 + 70} stroke="rgb(255,250,238)" strokeWidth={7} strokeLinecap="round" />
        </>,
      );
      f.tag((P[0][0] + P[1][0]) / 2, (P[0][1] + P[1][1]) / 2 + 170, "~200 m", [52, 36, 30], t - WT("metres") + 0.1, 40);
    }
    if (t >= WT("houses.") - 0.1 && t < WT("You're")) f.redX(ix - 60, iy - 10, t - WT("houses.") + 0.1, 46);
    if (t >= WT("people.") - 0.1 && t < WT("You're")) f.redX(ix + 70, iy + 10, t - WT("people.") + 0.1, 46);
    putLL(f, "icon_no_entry", [ISLE[0] + 0.0004, ISLE[1] + 0.00025], 150, WT("allowed") - 0.1, WT("In", 2) - 0.1);
    const p = f.put("tourist_point", { xy: [240, 1340] }, 300, WT("You're") - 0.1, WT("So") - 0.1);
    if (p && t >= WT("visit.") - 0.1) f.bubble(p[0], p[1], "CAN I GO?", t - WT("visit.") + 0.1, false, 36);
    const q = f.put("tourist_shrug", { xy: [240, 1340] }, 300, WT("So"), WT("In", 2) - 0.1);
    if (q && t >= WT("bother?") - 0.1) f.bubble(q[0], q[1], "WHY BOTHER?", t - WT("bother?") + 0.1, false, 36);
  }
  // ---- 1659: twenty-four years of war; somewhere neutral: not Spain, not France
  if (WT("In", 2) <= t && t < WT("The", 4)) {
    const [sx, sy] = S(ES_C);
    const [fx, fy] = S(FR_C);
    const angry = t < WT("They");
    f.face(sx, sy, 70, angry ? "angry" : "worried", t - WT("In", 2) - 0.6);
    f.face(fx, fy, 70, angry ? "angry" : "worried", t - WT("In", 2) - 0.7);
    putLL(f, "icon_swords", [-0.6, 42.7], 200, WT("war") - 0.1, WT("They") - 0.1);
    if (t >= WT("Spain.", 3) - 0.1) f.redX(sx, sy + 10, t - WT("Spain.", 3) + 0.1, 110);
    if (t >= WT("France.", 3) - 0.1) f.redX(fx, fy + 10, t - WT("France.", 3) + 0.1, 110);
    f.put("fr_envoy_bow", { xy: [250, 1340] }, 300, WT("needed") - 0.1, WT("Not", 2) - 0.1);
    f.put("es_envoy_scroll", { xy: [820, 1340] }, 300, WT("neutral") - 0.1, WT("Not", 2) - 0.1);
  }
  // ---- the middle of the river; the treaty on the island
  if (WT("The", 4) <= t && t < WT("And", 3)) {
    if (t < WT("So", 2) + 0.4) {
      const [bx, by] = S(BID);
      if (t >= WT("middle") - 0.1) f.tag(bx, by + 120, "THE MIDDLE!", RIVC, t - WT("middle") + 0.1, 40);
      putLL(f, "icon_boat", [-1.769, 43.3415], 110, WT("middle") - 0.1, 1e9);
      putLL(f, "icon_boat", [-1.762, 43.3438], 110, WT("river.") - 0.1, 1e9, { flip: true });
    }
    if (close) putLL(f, "icon_pavilion", ISLE, 230, WT("tiny") - 0.1, 1e9);
    f.put("envoys_shake", { xy: [540, 1340] }, 320, WT("made") - 0.1, WT("And", 3) - 0.1);
  }
  // ---- the wedding; 1660 the two kings meet on the island
  if (WT("And", 3) <= t && t < WT("Since")) {
    if (close) putLL(f, "icon_pavilion", ISLE, 230, -1, 1e9);
    putLL(f, "icon_rings", [ISLE[0] - 0.0018, ISLE[1] + 0.0016], 140, WT("wedding.") - 0.1, WT("In", 3) - 0.1);
    const k = f.put("fr_king_proud", { xy: [240, 1340] }, 310, WT("Louis") - 0.1, WT("In", 3) - 0.1);
    if (k && t < WT("would")) f.tag(k[0], k[1] - 40, "LOUIS XIV", FRC, t - WT("Louis") + 0.1, 36);
    const p = f.put("princess_wave", { xy: [800, 1340] }, 300, WT("Maria") - 0.1, WT("In", 3) - 0.1);
    if (p) f.tag(p[0], p[1] - 40, "MARIA THERESA", ESC, t - WT("Maria") + 0.1, 34);
    f.put("fr_king_point", { xy: [240, 1340] }, 310, WT("two", 2) - 0.1, WT("Since") - 0.1);
    const q = f.put("es_king_shake", { xy: [820, 1340] }, 310, WT("kings", 2) - 0.1, WT("Since") - 0.1);
    if (q && t >= WT("met") - 0.1) f.bubble(q[0], q[1], "WELCOME, SON-IN-LAW!", t - WT("met") + 0.1, false, 32);
  }
  // ---- since then: both; today they take turns
  if (WT("Since") <= t && t < WT("Even", 2)) {
    if (close) putLL(f, "icon_pavilion", ISLE, 230, -1, WT("both.") - 0.1);
    flagOn(1.2, 12000);
    f.put("icon_calendar", { xy: [220, 1330] }, 230, WT("today,") - 0.1, WT("Even", 2) - 0.1);
    f.put("gardeners_highfive", { xy: [640, 1340] }, 300, WT("turns.") - 0.1, WT("Even", 2) - 0.1);
  }
  // ---- even the gardeners take turns
  if (WT("Even", 2) <= t && t < WT("One", 2)) {
    flagOn(1.5);
    f.put("fr_gardener_mow", { xy: [260, 1340] }, 300, WT("French", 2) - 0.1, WT("Six", 3) - 0.1);
    f.put("es_gardener_rake", { xy: [800, 1340] }, 300, WT("Spanish", 3) - 0.1, WT("One", 2) - 0.1);
    if (t < WT("French", 2) - 0.1) {
      f.put("fr_gardener_wave", { xy: [260, 1340] }, 290, WT("gardeners") - 0.1, WT("French", 2) - 0.2);
      f.put("es_gardener_thumbs", { xy: [800, 1340] }, 290, WT("turns.", 2) - 0.1, WT("French", 2) - 0.2);
    }
  }
  // ---- one tiny island, two countries, zero residents
  if (WT("One", 2) <= t) {
    flagOn(1.2, 12000);
    const [sx, sy] = S(IRUN);
    const [fx, fy] = S(HENDAYE);
    if (t >= WT("countries.") - 0.1) {
      f.face(sx, sy, 50, "happy", t - WT("countries.") + 0.1);
      f.face(fx, fy, 50, "happy", t - WT("countries."));
    }
    f.put("gardeners_highfive", { xy: [540, 1340] }, 300, WT("Zero") - 0.1, 1e9);
  }
};

const overlays = (f: Frame) => {
  const t = f.t;
  const who = owner(t);
  if (WT("six") <= t && t < WT("From") - 0.1) f.sticker("EVERY 6 MONTHS", "y", t - WT("six"), 1);
  if (WT("From") <= t && t < WT("Nobody") - 0.1) f.sticker("FEB → JUL: SPAIN", "y", t - WT("From"), 1);
  if (WT("From", 2) <= t && t < WT("Nobody") - 0.1) f.sticker("AUG → JAN: FRANCE", "b", t - WT("From", 2), 2);
  if (WT("moves.") <= t && t < WT("It") - 0.1) f.sticker("NOBODY MOVES", "g", t - WT("moves."), 1);
  if (WT("packs.") <= t && t < WT("It") - 0.1) f.sticker("NOBODY PACKS", "g", t - WT("packs."), 2);
  if (WT("flips.") <= t && t < WT("It") - 0.1) f.stamp("FLIP!", t - WT("flips."), 540, 1150, 96, who === "es" ? -12 : 12);
  if (WT("houses.") <= t && t < WT("You're") - 0.1) f.sticker("NO HOUSES", "r", t - WT("houses."), 1);
  if (WT("people.") <= t && t < WT("You're") - 0.1) f.sticker("NO PEOPLE", "r", t - WT("people."), 2);
  if (WT("allowed") <= t && t < WT("So") - 0.1) f.sticker("NO VISITORS", "r", t - WT("allowed"), 1);
  f.bigtext("1659", t - WT("1659,") + 0.1, WT("They") - WT("1659,"), 330, 170, YEL);
  if (WT("twenty-four") <= t && t < WT("They") - 0.1) f.sticker("24 YEARS OF WAR", "r", t - WT("twenty-four"), 2);
  if (WT("neutral") <= t && t < WT("Not") - 0.1) f.sticker("SOMEWHERE NEUTRAL", "g", t - WT("neutral"), 1);
  if (WT("Treaty") <= t && t < WT("And", 3) - 0.1) f.sticker("THE TREATY OF THE PYRENEES", "y", t - WT("Treaty"), 1);
  if (WT("wedding.") <= t && t < WT("In", 3) - 0.1) f.sticker("...AND A WEDDING", "y", t - WT("wedding."), 1);
  f.bigtext("1660", t - WT("1660,") + 0.1, WT("met") - WT("1660,") + 0.4, 330, 170, YEL);
  if (WT("both.") <= t && t < WT("And", 4) - 0.1) f.sticker("BELONGS TO BOTH", "g", t - WT("both."), 1);
  if (WT("turns.") <= t && t < WT("Even", 2) - 0.1) f.sticker("THEY TAKE TURNS", "y", t - WT("turns."), 1);
  if (WT("gardeners") <= t && t < WT("Six", 2) - 0.1) f.sticker("EVEN THE GARDENERS", "g", t - WT("gardeners"), 1);
  if (WT("Six", 2) <= t && t < WT("Six", 3) - 0.1) f.sticker("6 MONTHS: A FRENCH TOWN", "b", t - WT("Six", 2), 1);
  if (WT("Six", 3) <= t && t < WT("One", 2) - 0.1) f.sticker("6 MONTHS: A SPANISH TOWN", "y", t - WT("Six", 3), 1);
  if (WT("One", 2) <= t) f.sticker("ONE TINY ISLAND", "g", t - WT("One", 2), 1);
  if (WT("Two", 3) <= t) f.sticker("TWO COUNTRIES", "b", t - WT("Two", 3), 2);
  if (WT("Zero") <= t) f.sticker("ZERO RESIDENTS", "r", t - WT("Zero"), 3);
  f.caption();
};

const SLAB_KEYS = ["ES", "FR", "ESM", "FRM", "ESL", "FRL", "ISLE"];
const SPRITES3 = ["icon_no_entry", "icon_swords", "icon_boat", "icon_pavilion", "icon_rings"];
const slabs3 = (t: number, cam: Cam): Slab[] => {
  // three.js clips huge polygons itself, so the whole-country slabs work at every zoom; switching to the local
  // land mid-flight showed its box edge for a frame or two
  const ppd = cam.s * D.map.K, near = false, mid = ppd > 6000; // three.js: only the river area up close
  const who = owner(t);
  const ic = shared(t) ? (Math.floor(t / 0.5) % 2 ? ESC : FRC) : who === "es" ? ESC : FRC;
  return [
    { key: "ES", col: ESC, show: !near && !mid },
    { key: "FR", col: FRC, show: !near && !mid },
    { key: "ESM", col: ESC, show: mid },
    { key: "FRM", col: FRC, show: mid },
    { key: "ESL", col: ESC, show: near },
    { key: "FRL", col: FRC, show: near },
    { key: "ISLE", col: ic, show: true },
  ];
};

const MapFrame: React.FC<{ alive: boolean; kapak: boolean; kamera?: number[]; uc?: boolean }> = ({ alive, kapak, kamera, uc = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const DD = uc ? D3 : D;
  const cams = kamera ? [new Cam(DD, kamera[0], kamera[1], kamera[2])] : alive ? blurCams(DD, t, LIVE) : blurCams(DD, t).slice(0, 1);
  const cam = cams[0];
  const f = new Frame(DD, cam, t, "sulun_adasi", alive);
  if (kapak) f.figScale = 1.55;
  U = uc ? { bills: [], flags: [] } : null;
  scene(f);
  const u3 = U as U3 | null;
  U = null;
  if (!kapak) overlays(f);
  return (
    <AbsoluteFill style={{ backgroundColor: "rgb(92,138,150)", overflow: "hidden" }}>
      <Ground data={DD} cams={cams} time={t} sea={alive ? 1 : 0} />
      {f.els.slice(0, f.mark)}
      {u3 && (
        <Uc data={DD} cam={cam} time={t} slabKeys={SLAB_KEYS} sprites={SPRITES3} slabs={slabs3(t, cam)} bills={u3.bills} flags={u3.flags} />
      )}
      {alive && <Atmos cam={cam} time={t} frame={frame} clouds={1} vignette={1} grain={1} />}
      {f.els.slice(f.mark)}
    </AbsoluteFill>
  );
};

/** alive: the living map; kapak: the picture alone (cover backgrounds); kamera: [lon, lat, span] holds the camera there */
export const Sulun: React.FC<{ alive?: boolean; kapak?: boolean; kamera?: number[]; uc?: boolean }> = ({
  alive = false,
  kapak = false,
  kamera,
  uc = false,
}) => {
  return (
    <AbsoluteFill>
      <MapFrame alive={alive} kapak={kapak} kamera={kamera} uc={uc} />
      <Audio src={staticFile("sulun_adasi/audio.wav")} />
    </AbsoluteFill>
  );
};

export const SULUN_FRAMES = Math.floor(D.total * D.fps);
