// Drawing helpers for Little Map Stories, ported from lms/core.py.
// A scene builds a list of elements in paint order (like drawing on a PIL frame): later pushes sit on top.
import React from "react";
import { Img, staticFile } from "remotion";
import { Cam, H, W, cl, ease, eback, eout, Plate, StoryData } from "./map";

export const INK = "rgb(52,36,30)";
export const YEL = "rgb(255,214,72)";
export const RED = "rgb(226,46,40)";
export const BLU = "rgb(70,120,205)";
export const CREAM = "rgb(255,250,238)";
export const rgb = (c: number[], a = 1) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;
export const CAP_Y = 1420;
const FONT = "Nunito";

let ctx: CanvasRenderingContext2D | null = null;
export const textW = (text: string, size: number) => {
  if (!ctx) ctx = document.createElement("canvas").getContext("2d");
  ctx!.font = `1000 ${size}px ${FONT}`;
  return ctx!.measureText(text).width;
};

/** text with a dark outline outside the letters (PIL stroke_width) */
const outlined = (sw: number, col = INK): React.CSSProperties => ({
  WebkitTextStroke: `${sw * 2}px ${col}`,
  paintOrder: "stroke fill",
  strokeLinejoin: "round",
});
const txt = (size: number): React.CSSProperties => ({
  fontFamily: FONT,
  fontWeight: 1000,
  fontSize: size,
  lineHeight: 1,
  whiteSpace: "nowrap",
});
const abs = (x: number, y: number, extra: React.CSSProperties = {}): React.CSSProperties => ({
  position: "absolute",
  left: x,
  top: y,
  ...extra,
});

export class Frame {
  els: React.ReactNode[] = [];
  constructor(
    public data: StoryData,
    public cam: Cam,
    public t: number,
    public dir: string,
  ) {}
  add(el: React.ReactElement) {
    this.els.push(React.cloneElement(el, { key: this.els.length }));
  }

  // ---------------------------------------------------------------- map ground
  ground() {
    const pxd = this.cam.pxd;
    for (const p of this.data.plates) this.plate(p, p.name === "world" ? 1 : cl((pxd - 28) / 14));
  }
  plate(p: Plate, a: number) {
    if (a <= 0.01) return;
    // skip plates that are nowhere near the view
    const c = this.cam.projUV(p.u0 + p.w / p.s / 2, p.v0 + p.h / p.s / 2);
    if (p.name !== "world" && (c[2] <= 0 || Math.abs(c[0] - W / 2) > W * 3 || Math.abs(c[1] - H / 2) > H * 3)) return;
    const fade = "transparent, black 6%, black 94%, transparent";
    this.add(
      <Img
        src={staticFile(p.src)}
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          width: p.w,
          height: p.h,
          transformOrigin: "0 0",
          transform: this.cam.plateMatrix(p),
          opacity: a,
          ...(p.name === "world"
            ? {}
            : {
                WebkitMaskImage: `linear-gradient(to right, ${fade}), linear-gradient(to bottom, ${fade})`,
                WebkitMaskComposite: "source-in",
                maskComposite: "intersect",
              }),
        }}
      />,
    );
  }

  // ---------------------------------------------------------------- geometry overlays (screen space SVG)
  svg(children: React.ReactNode) {
    this.add(
      <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
        {children}
      </svg>,
    );
  }
  pts(P: number[][]) {
    return P.map(([lo, la]) => this.cam.scr(lo, la));
  }
  fill(rings: number[][][], col: number[], a: number) {
    if (a <= 0.01) return;
    const d = rings
      .map((R) => {
        const Q = this.pts(R);
        return "M" + Q.map((q) => `${q[0].toFixed(1)},${q[1].toFixed(1)}`).join("L") + "Z";
      })
      .join("");
    this.svg(<path d={d} fill={rgb(col)} fillOpacity={a} />);
  }
  /** a line drawn as it is spoken (prog 0..1); dashed for sea routes */
  pathLine(P: number[][], col: number[], prog = 1, w = 12, dash = false) {
    const Q: number[][] = [];
    for (let i = 0; i < P.length - 1; i++) {
      const [a, b] = P[i];
      const [c, d] = P[i + 1];
      const n = Math.max(2, Math.floor(Math.hypot(c - a, d - b) * 12));
      for (let j = 0; j < n; j++) Q.push(this.cam.scr(a + ((c - a) * j) / n, b + ((d - b) * j) / n));
    }
    Q.push(this.cam.scr(P[P.length - 1][0], P[P.length - 1][1]));
    const R = Q.slice(0, Math.max(2, Math.floor(Q.length * prog)));
    const d = "M" + R.map((q) => `${q[0].toFixed(1)},${q[1].toFixed(1)}`).join("L");
    if (dash) {
      // 4 points on, 2 off (like the Python dashes), along the sampled line
      const segs: string[] = [];
      for (let i = 0; i < R.length - 2; i += 6)
        segs.push("M" + R.slice(i, i + 4).map((q) => `${q[0].toFixed(1)},${q[1].toFixed(1)}`).join("L"));
      this.svg(<path d={segs.join("")} stroke={rgb(col)} strokeWidth={w} fill="none" />);
    } else
      this.svg(
        <>
          <path d={d} stroke={CREAM} strokeWidth={w + 8} fill="none" strokeLinejoin="round" />
          <path d={d} stroke={rgb(col)} strokeWidth={w} fill="none" strokeLinejoin="round" />
        </>,
      );
  }
  dot(x: number, y: number, r = 13) {
    this.svg(<circle cx={x} cy={y} r={r} fill="white" stroke={INK} strokeWidth={4} />);
  }

  // ---------------------------------------------------------------- faces, sprites
  /** cartoon face on a country; s = eye spacing in px; pops in over 0.3 s */
  face(x: number, y: number, s: number, expr: string, ds = 1) {
    const k = eback(ds / 0.3);
    if (k < 0.05) return;
    const file = "face_" + (expr === "calm" ? "happy" : expr);
    const [iw, ih] = this.data.sizes[file];
    const w = s * 2.3 * k;
    const h = (w * ih) / iw;
    this.add(
      <Img
        src={staticFile(`${this.dir}/faces/${file}.png`)}
        style={abs(x - w / 2, y - h * 0.45, { width: w, height: h })}
      />,
    );
  }
  sprite(name: string, x: number, foot: number, h: number, opts: { shadow?: boolean; flip?: boolean } = {}) {
    if (h < 4) return;
    const { shadow = true, flip = false } = opts;
    const [iw, ih] = this.data.sizes[name];
    const w = (h * iw) / ih;
    if (shadow) {
      const sw = w * 0.75;
      this.add(
        <div
          style={abs(x - sw / 2, foot - sw * 0.08, {
            width: sw,
            height: sw * 0.16,
            borderRadius: "50%",
            background: "rgba(36,30,52,0.33)",
            filter: "blur(5px)",
          })}
        />,
      );
    }
    this.add(
      <Img
        src={staticFile(`${this.dir}/sprites/${name}.png`)}
        style={abs(x - w / 2, foot - h, { width: w, height: h, scale: flip ? "-1 1" : undefined })}
      />,
    );
  }
  /** character/icon that pops in at t0 and out at t1, feet at a lon/lat or a screen point; returns its head top */
  put(
    name: string,
    anc: { ll?: [number, number]; xy?: [number, number] },
    h: number,
    t0: number,
    t1 = 1e9,
    opts: { shadow?: boolean; flip?: boolean } = {},
  ): [number, number] | null {
    const t = this.t;
    if (!(t0 - 0.05 <= t && t < t1 + 0.3)) return null;
    const k = eback((t - t0) / 0.4) * (1 - ease((t - t1) / 0.3));
    if (k < 0.03) return null;
    const [x, y] = anc.ll ? this.cam.scr(anc.ll[0], anc.ll[1]) : anc.xy!;
    this.sprite(name, x, y, h * k, opts);
    return [x, y - h * k];
  }

  // ---------------------------------------------------------------- jokes: bubbles, tags, stickers, numbers, stamps
  /** speech bubble (or yellow burst) drawn entirely above (x, y) = the speaker's head top */
  bubble(x: number, y: number, text: string, ds: number, burst = false, size = 44) {
    const k = eback(ds / 0.3);
    if (k < 0.05) return;
    const fs = Math.floor(size * k);
    const tw = textW(text, fs);
    x = Math.min(Math.max(x, tw / 2 + 60), W - tw / 2 - 60);
    const lift = (burst ? (tw / 2 + 44) * 0.6 : size * 0.85 + 34) * k + 18;
    y = Math.max(170 + lift * 0.5, y - lift);
    if (burst) {
      const r1 = (tw / 2 + 44) * k;
      const r2 = (tw / 2 + 14) * k;
      const n = 14;
      const P = Array.from({ length: 2 * n }, (_, i) => {
        const r = i % 2 === 0 ? r1 : r2;
        return `${x + r * Math.cos((Math.PI * i) / n)},${y + r * 0.6 * Math.sin((Math.PI * i) / n)}`;
      }).join(" ");
      this.svg(<polygon points={P} fill={YEL} stroke={INK} strokeWidth={5} strokeLinejoin="round" />);
    } else {
      const bw = tw / 2 + 26;
      const bh = size * 0.85 * k;
      this.svg(
        <>
          <polygon
            points={`${x - 18},${y + bh - 2} ${x + 10},${y + bh - 2} ${x - 26},${y + bh + 34 * k}`}
            fill="rgb(255,252,244)"
            stroke={INK}
            strokeWidth={3}
          />
          <rect x={x - bw} y={y - bh} width={bw * 2} height={bh * 2} rx={22} fill="rgb(255,252,244)" stroke={INK} strokeWidth={5} />
        </>,
      );
    }
    this.text(text, x, y + 2, fs, INK);
  }
  /** plain centred text (no outline) */
  text(text: string, x: number, y: number, size: number, col: string) {
    this.add(
      <div style={abs(x, y, { ...txt(size), color: col, translate: "-50% -50%" })}>{text}</div>,
    );
  }
  /** place-name label */
  tag(x: number, y: number, text: string, col: number[], ds: number, size = 48) {
    const k = eback(ds / 0.3);
    if (k < 0.05) return;
    const fs = Math.floor(size * k);
    const tw = textW(text, fs);
    x = Math.min(Math.max(x, tw / 2 + 50), W - tw / 2 - 50);
    y = Math.min(y, CAP_Y - 100);
    const hh = size * 0.8 * k;
    this.svg(<rect x={x - tw / 2 - 22} y={y - hh} width={tw + 44} height={hh * 2} rx={16} fill={rgb(col)} stroke={INK} strokeWidth={5} />);
    this.text(text, x, y + 2, fs, "rgb(255,250,240)");
  }
  /** top-of-screen sticker; style y/r/g/b; slot 1..4 stacks them */
  sticker(text: string, style: "y" | "r" | "g" | "b", ds: number, slot: number) {
    if (ds < 0) return;
    const a = eback(ds / 0.32);
    const col = { y: YEL, r: "rgb(226,72,56)", g: "rgb(120,190,90)", b: BLU }[style];
    let fs = 82;
    while (textW(text, fs) > W * 0.84) fs -= 4;
    const rot = slot % 2 === 0 ? 4 : -3; // PIL rotates counter-clockwise
    this.add(
      <div
        style={abs(W / 2, 250 + slot * 150, {
          ...txt(fs),
          translate: "-50% -50%",
          scale: String(Math.max(0.05, a)),
          rotate: `${rot}deg`,
          padding: `${fs * 0.125 + 18}px 33px`,
          background: col,
          border: `6px solid ${INK}`,
          borderRadius: 22,
          color: style === "y" ? "rgb(40,28,24)" : "rgb(255,250,240)",
        })}
      >
        {text}
      </div>,
    );
  }
  /** big number/word that pops for dur seconds */
  bigtext(text: string, ds: number, dur: number, y = 330, size = 170, col = CREAM) {
    if (ds < 0 || ds > dur) return;
    const k = eback(ds / 0.35) * (1 - ease((ds - dur + 0.3) / 0.3));
    if (k < 0.03) return;
    this.add(
      <div style={abs(W / 2, y, { ...txt(Math.floor(size * k)), ...outlined(12), color: col, translate: "-50% -50%" })}>{text}</div>,
    );
  }
  /** red rubber stamp slammed down */
  stamp(text: string, ds: number, x = W / 2, y = 1150, size = 84, rot = -12) {
    if (ds < 0) return;
    const k = 1 + 1.5 * (1 - eout(ds / 0.25));
    const fs = Math.floor(size * k);
    this.add(
      <div
        style={abs(x, y, {
          ...txt(fs),
          translate: "-50% -50%",
          rotate: `${-rot}deg`,
          color: "rgba(210,40,40,0.92)",
          border: `${Math.floor(10 * k)}px solid rgba(210,40,40,0.92)`,
          borderRadius: 18,
          padding: `${fs * 0.4}px 34px`,
        })}
      >
        {text}
      </div>,
    );
  }
  redX(x: number, y: number, ds: number, s = 70) {
    const k = eback(ds / 0.25);
    if (k < 0.03) return;
    s *= k;
    const L = (a: number[], b: number[]) => (
      <>
        <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={INK} strokeWidth={30} />
        <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke="rgb(220,50,40)" strokeWidth={20} />
      </>
    );
    this.svg(
      <>
        {L([x - s, y - s], [x + s, y + s])}
        {L([x - s, y + s], [x + s, y - s])}
      </>,
    );
  }
  /** flag on a pole, pole foot at (x, y): nl / en (St George) / sr */
  flag(x: number, y: number, kind: "nl" | "en" | "sr", s = 1) {
    const w = 70 * s;
    const h = 46 * s;
    const fx = x + 4;
    const fy = y - 112 * s + 4;
    let body: React.ReactNode;
    if (kind === "nl")
      body = ["rgb(174,28,40)", "white", "rgb(33,70,139)"].map((c, i) => (
        <rect key={i} x={fx} y={fy + (i * h) / 3} width={w} height={h / 3 + 0.5} fill={c} />
      ));
    else if (kind === "en")
      body = (
        <>
          <rect x={fx} y={fy} width={w} height={h} fill="white" />
          <rect x={fx} y={fy + h / 2 - 5 * s} width={w} height={10 * s} fill="rgb(206,17,36)" />
          <rect x={fx + w / 2 - 5 * s} y={fy} width={10 * s} height={h} fill="rgb(206,17,36)" />
        </>
      );
    else {
      const r = h * 0.17;
      const cx = fx + w / 2;
      const cy = fy + h / 2;
      const star = Array.from({ length: 10 }, (_, i) => {
        const rr = r * (i % 2 === 0 ? 1 : 0.42);
        return `${cx + rr * Math.sin((i * Math.PI) / 5)},${cy - rr * Math.cos((i * Math.PI) / 5)}`;
      }).join(" ");
      body = (
        <>
          {(
            [
              [0, 0.2, "rgb(55,126,63)"],
              [0.2, 0.3, "white"],
              [0.3, 0.7, "rgb(180,10,26)"],
              [0.7, 0.8, "white"],
              [0.8, 1, "rgb(55,126,63)"],
            ] as [number, number, string][]
          ).map(([a, b, c], i) => (
            <rect key={i} x={fx} y={fy + a * h} width={w} height={(b - a) * h + 0.5} fill={c} />
          ))}
          <polygon points={star} fill="rgb(236,200,26)" />
        </>
      );
    }
    this.svg(
      <>
        <line x1={x} y1={y} x2={x} y2={y - 110 * s} stroke={INK} strokeWidth={5 * s} />
        {body}
        <rect x={fx - 1} y={fy - 1} width={w + 2} height={h + 2} fill="none" stroke={INK} strokeWidth={3} />
      </>,
    );
  }

  // ---------------------------------------------------------------- captions: 3-word chunks, current word yellow
  caption() {
    const t = this.t;
    const words = this.data.words;
    const chunks: [number, number, string][][] = [];
    let cur: [number, number, string][] = [];
    for (const w of words) {
      cur.push(w);
      if (cur.length >= 3 || ".,?!".includes(w[2][w[2].length - 1])) {
        chunks.push(cur);
        cur = [];
      }
    }
    if (cur.length) chunks.push(cur);
    for (let i = 0; i < chunks.length; i++) {
      const c = chunks[i];
      let end = i + 1 < chunks.length ? chunks[i + 1][0][0] : c[c.length - 1][1] + 0.6;
      end = Math.min(end, c[c.length - 1][1] + 0.7);
      if (c[0][0] - 0.05 <= t && t < end) {
        let fs = 74;
        const line = c.map((w) => w[2]).join(" ");
        while (textW(line, fs) > 820 && fs > 48) fs -= 4;
        this.add(
          <div style={abs(W / 2, CAP_Y, { ...txt(fs), ...outlined(10), translate: "-50% -50%", color: "rgb(255,252,244)" })}>
            {c.map(([a, b, w], j) => (
              <span key={j} style={{ color: a - 0.03 <= t && t < b + 0.05 ? YEL : undefined }}>
                {w}
                {j < c.length - 1 ? " " : ""}
              </span>
            ))}
          </div>,
        );
        return;
      }
    }
  }
}
