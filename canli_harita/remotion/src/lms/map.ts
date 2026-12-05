// Little Map Stories camera, ported from lms/core.py: a flat Mercator map plane seen by a camera tilted 10 degrees.
// Everything is in the same units as the Python engine, so camera keys and places exported from a story work unchanged.

export type Key = [number, number, number, number, string]; // t, lon, lat, span, mode
export type Plate = { name: string; src: string; u0: number; v0: number; s: number; w: number; h: number };
export type StoryData = {
  W: number;
  H: number;
  fps: number;
  total: number;
  tilt: number;
  fov: number;
  map: { K: number; LON0: number; MTOP: number };
  keys: Key[];
  words: [number, number, string][];
  plates: Plate[];
  geoms: Record<string, number[][][]>;
  sizes: Record<string, [number, number]>;
  /** windmill sprites split into <name>_base and <name>_blades: hub point in sprite pixels */
  mills?: Record<string, [number, number]>;
};

export const W = 1080;
export const H = 1920;

export const cl = (x: number) => Math.max(0, Math.min(1, x));
export const ease = (x: number) => {
  x = cl(x);
  return x * x * (3 - 2 * x);
};
export const eout = (x: number) => 1 - (1 - cl(x)) ** 3;
export const eback = (x: number) => {
  x = cl(x);
  const c = 1.9;
  return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2;
};

const rad = (d: number) => (d * Math.PI) / 180;
const deg = (r: number) => (r * 180) / Math.PI;
export const mercs = (lat: number) => {
  lat = Math.max(-80, Math.min(80, lat));
  return deg(Math.log(Math.tan(Math.PI / 4 + rad(lat) / 2)));
};
const imercs = (my: number) => deg(2 * Math.atan(Math.exp(rad(my))) - Math.PI / 2);

type V3 = [number, number, number];
const dot3 = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

export class Cam {
  s: number;
  C: V3;
  f: V3;
  r: V3 = [1, 0, 0];
  u: V3;
  F: number;
  constructor(
    public data: StoryData,
    lon: number,
    lat: number,
    span: number,
  ) {
    const { K } = data.map;
    const [tu, tv] = this.uv(lon, lat);
    this.F = H / 2 / Math.tan(data.fov / 2);
    this.s = W / (span * K);
    const D = this.F / this.s;
    const st = Math.sin(data.tilt);
    const ct = Math.cos(data.tilt);
    this.C = [tu, tv + D * st, D * ct];
    this.f = [0, -st, -ct];
    this.u = [0, -ct, st];
  }
  uv(lon: number, lat: number): [number, number] {
    const { K, LON0, MTOP } = this.data.map;
    return [(lon - LON0) * K, (MTOP - mercs(lat)) * K];
  }
  /** screen point of a uv point on the map, and its depth */
  projUV(u: number, v: number): [number, number, number] {
    const d: V3 = [u - this.C[0], v - this.C[1], -this.C[2]];
    const zz = dot3(d, this.f);
    return [W / 2 + (this.F * dot3(d, this.r)) / zz, H / 2 - (this.F * dot3(d, this.u)) / zz, zz];
  }
  /** screen points of a lon/lat ring, clipped (in homogeneous space, so it stays exact) to the screen grown by m px:
   *  a whole country seen from up close projects to millions of px and SVG draws such a path wrongly */
  clipRing(P: number[][], m = 1200): number[][] {
    let Q = P.map(([lo, la]) => {
      const [u, v] = this.uv(lo, la);
      const d: V3 = [u - this.C[0], v - this.C[1], -this.C[2]];
      return [this.F * dot3(d, this.r), -this.F * dot3(d, this.u), dot3(d, this.f)];
    });
    // x = W/2 + X/Z, y = H/2 + Y/Z; keep Z > eps, x in [-m, W+m], y in [-m, H+m]
    const planes: ((p: number[]) => number)[] = [
      (p) => p[2] - 1e-6,
      (p) => p[0] + (W / 2 + m) * p[2],
      (p) => (W / 2 + m) * p[2] - p[0],
      (p) => p[1] + (H / 2 + m) * p[2],
      (p) => (H / 2 + m) * p[2] - p[1],
    ];
    for (const g of planes) {
      if (Q.length < 3) return [];
      const out: number[][] = [];
      for (let i = 0; i < Q.length; i++) {
        const a = Q[i], b = Q[(i + 1) % Q.length];
        const ga = g(a), gb = g(b);
        if (ga >= 0) out.push(a);
        if (ga >= 0 !== gb >= 0) {
          const k = ga / (ga - gb);
          out.push([a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]);
        }
      }
      Q = out;
    }
    return Q.length < 3 ? [] : Q.map((p) => [W / 2 + p[0] / p[2], H / 2 + p[1] / p[2]]);
  }
  /** screen point of a lon/lat */
  scr(lon: number, lat: number): [number, number] {
    const [u, v] = this.uv(lon, lat);
    const p = this.projUV(u, v);
    return [p[0], p[1]];
  }
  /** px per degree of longitude at the centre (pxd in the Python stories) */
  get pxd() {
    return this.s * this.data.map.K;
  }
  /** inverse homography, column-major mat3 for GLSL: (x, y, 1) -> (u, v, 1) * k */
  inverse(): number[] {
    const [a, b, c] = this.rows(); // rows: x*w, y*w, w
    const m = [a, b, c];
    const det =
      m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) -
      m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0]) +
      m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]);
    const inv = [
      [(m[1][1] * m[2][2] - m[1][2] * m[2][1]) / det, (m[0][2] * m[2][1] - m[0][1] * m[2][2]) / det, (m[0][1] * m[1][2] - m[0][2] * m[1][1]) / det],
      [(m[1][2] * m[2][0] - m[1][0] * m[2][2]) / det, (m[0][0] * m[2][2] - m[0][2] * m[2][0]) / det, (m[0][2] * m[1][0] - m[0][0] * m[1][2]) / det],
      [(m[1][0] * m[2][1] - m[1][1] * m[2][0]) / det, (m[0][1] * m[2][0] - m[0][0] * m[2][1]) / det, (m[0][0] * m[1][1] - m[0][1] * m[1][0]) / det],
    ];
    // column-major
    return [inv[0][0], inv[1][0], inv[2][0], inv[0][1], inv[1][1], inv[2][1], inv[0][2], inv[1][2], inv[2][2]];
  }
  /** rows of the uv -> screen homography: [x*w, y*w, w] = rows . (u, v, 1) */
  rows(): number[][] {
    const { C, f, r, u, F } = this;
    const fC = dot3(f, C);
    const wr = [f[0], f[1], -fC];
    const xr = [(W / 2) * wr[0] + F * r[0], (W / 2) * wr[1] + F * r[1], (W / 2) * wr[2] - F * dot3(r, C)];
    const yr = [(H / 2) * wr[0] - F * u[0], (H / 2) * wr[1] - F * u[1], (H / 2) * wr[2] + F * dot3(u, C)];
    return [xr, yr, wr];
  }
}

/** camera at time t from the story's keys (same interpolation as lms/core.py camera()) */
export type Live = { breathe?: number; punches?: number[] };
/** camera at time t; live: a slow "breathing" drift and short zoom punches on chosen words */
export const camera = (data: StoryData, t: number, live: Live = {}): Cam => {
  const KS = data.keys;
  let a = KS[KS.length - 1];
  let b = a;
  for (let i = 0; i < KS.length - 1; i++) {
    if (KS[i][0] <= t && t <= KS[i + 1][0]) {
      a = KS[i];
      b = KS[i + 1];
      break;
    }
  }
  const uu = (t - a[0]) / Math.max(1e-6, b[0] - a[0]);
  const mode = b[4];
  const A = [a[1], mercs(a[2]), Math.log(a[3])];
  const B = [b[1], mercs(b[2]), Math.log(b[3])];
  const k = mode === "lin" ? uu : uu * uu * uu * (uu * (uu * 6 - 15) + 10);
  const lon = A[0] + (B[0] - A[0]) * k;
  const my = A[1] + (B[1] - A[1]) * k;
  let ls = A[2] + (B[2] - A[2]) * k;
  if (mode === "fly") {
    const dist = Math.hypot(B[0] - A[0], B[1] - A[1]);
    ls += Math.sin(Math.PI * uu) * Math.min(1, Math.log(Math.max(1, dist / 18)) * 0.8);
  }
  let span = Math.exp(ls);
  let lo = lon;
  let la = imercs(my);
  const br = live.breathe ?? 0;
  if (br) {
    const P = 2 * Math.PI;
    span *= 1 + 0.012 * br * Math.sin((P * t) / 5.3);
    lo += span * 0.004 * br * Math.sin((P * t) / 7.1 + 1.3);
    la += span * 0.003 * br * Math.sin((P * t) / 6.3 + 0.4);
  }
  for (const p of live.punches ?? []) {
    const u = (t - p) / 0.45;
    if (u > 0 && u < 1) span *= 1 - 0.07 * Math.sin(Math.PI * Math.min(1, u * 2.2)) * (1 - u) ** 0.5;
  }
  return new Cam(data, lo, la, span);
};

/** the cameras a motion-blurred frame averages: [cam] when the picture barely moves, otherwise samples over half a frame */
export const blurCams = (data: StoryData, t: number, live: Live = {}): Cam[] => {
  const cam = camera(data, t, live);
  const dt = 0.5 / data.fps;
  const prev = camera(data, t - dt, live);
  const move = Math.hypot(cam.C[0] - prev.C[0], cam.C[1] - prev.C[1]) * cam.s + Math.abs(Math.log(cam.s / prev.s)) * 900;
  if (move < 2) return [cam];
  // the streak is at most 18 px long and always made of 10 samples (under 2 px apart), so it reads as one smooth
  // blur, never as stepped copies, and it grows and shrinks continuously from frame to frame
  const span = dt * Math.min(1, 18 / move) * Math.min(1, (move - 2) / 4);
  const n = 10;
  return Array.from({ length: n }, (_, i) => (i === 0 ? cam : camera(data, t - (span * i) / (n - 1), live)));
};

/** time of the n-th occurrence of a word (case and punctuation ignored), like S.WT in Python */
export const makeWT = (data: StoryData) => {
  const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9]/g, "");
  return (word: string, n = 1, end = false): number => {
    let k = 0;
    for (const [a, b, w] of data.words) {
      if (norm(w) === norm(word)) {
        k++;
        if (k === n) return end ? b : a;
      }
    }
    throw new Error(`word not found: ${word} ${n}`);
  };
};

/** point at fraction u along a polyline of lon/lat points (by length in degrees) */
export const along = (P: number[][], u: number): [number, number] => {
  const seg = P.slice(1).map((p, i) => Math.hypot(p[0] - P[i][0], p[1] - P[i][1]));
  const L = seg.reduce((a, b) => a + b, 0);
  let s = cl(u) * L;
  for (let i = 0; i < seg.length; i++) {
    if (s <= seg[i] || i === seg.length - 1) {
      const v = s / Math.max(seg[i], 1e-9);
      return [P[i][0] + (P[i + 1][0] - P[i][0]) * v, P[i][1] + (P[i + 1][1] - P[i][1]) * v];
    }
    s -= seg[i];
  }
  return [P[P.length - 1][0], P[P.length - 1][1]];
};
