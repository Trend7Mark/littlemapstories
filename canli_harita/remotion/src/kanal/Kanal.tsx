// Channel intro (3.5 s) and outro (15 s) for horizontal Little Map Stories videos.
// Assets in public/kanal/ (generated, git-ignored): bg.png (a clean map still of the story), intro.wav, outro.wav
// (python canli_harita/araclar/kanal_ses.py). Characters come from the story's own sprite folder (prop spr).
import React from "react";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";

export const INTRO_FRAMES = 105;
export const OUTRO_FRAMES = 450;
const FPS = 30;
const INK = "rgb(52,36,30)";
const YEL = "rgb(255,214,72)";
const RED = "rgb(226,46,40)";
const CREAM = "rgb(255,250,238)";
const cl = (x: number) => Math.max(0, Math.min(1, x));
const ease = (x: number) => { const t = cl(x); return t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2; };
const eback = (x: number) => { const t = cl(x), c = 1.9; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2; };
const txt = (size: number, sw: number, col = YEL): React.CSSProperties => ({
  fontFamily: "Nunito", fontWeight: 1000, fontSize: size, lineHeight: 1, whiteSpace: "nowrap", color: col,
  WebkitTextStroke: `${sw * 2}px ${INK}`, paintOrder: "stroke fill",
});
const pill = (bg: string): React.CSSProperties => ({
  background: bg, border: `6px solid ${INK}`, borderRadius: 26, boxShadow: `0 8px 0 rgba(52,36,30,0.35)`,
});

/** a character: pops up from its feet with a squash, then sways a little */
const Fig: React.FC<{ src: string; x: number; foot: number; h: number; t: number; flip?: boolean }> = ({ src, x, foot, h, t, flip }) => {
  if (t < 0) return null;
  const s = eback(t / 0.45);
  const sq = 1 + 0.08 * Math.sin(t * 9) * Math.exp(-t * 4);
  const sway = Math.sin(t * 2.2) * 1.6;
  return (
    <Img src={staticFile(src)} style={{
      position: "absolute", left: x, top: foot - h, height: h, transformOrigin: "50% 100%",
      transform: `translateX(-50%) scale(${(flip ? -1 : 1) * s / sq}, ${s * sq}) rotate(${sway}deg)`,
      filter: "drop-shadow(0 10px 6px rgba(40,30,20,0.35))",
    }} />
  );
};

const Bg: React.FC<{ t: number; zoom: number; dim?: number }> = ({ t, zoom, dim = 0 }) => (
  <AbsoluteFill style={{ overflow: "hidden", background: "#3d8fc0" }}>
    <Img src={staticFile("kanal/bg.png")} style={{ width: 1920, height: 1080, transform: `scale(${zoom}) translateX(${-t * 6}px)`, transformOrigin: "50% 45%" }} />
    {dim > 0 && <AbsoluteFill style={{ background: `rgba(24,36,60,${dim})` }} />}
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(20,20,40,0.38) 100%)" }} />
  </AbsoluteFill>
);

/** red map pin, tip at (x, y) */
const Pin: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <svg style={{ position: "absolute", left: x - 60 * s, top: y - 150 * s, overflow: "visible" }} width={120 * s} height={150 * s} viewBox="0 0 120 150">
    <path d="M60 148 C40 110 6 86 6 56 A54 54 0 1 1 114 56 C114 86 80 110 60 148 Z" fill={RED} stroke={INK} strokeWidth={7} strokeLinejoin="round" />
    <circle cx={60} cy={56} r={22} fill={CREAM} stroke={INK} strokeWidth={6} />
    <path d="M26 40 A40 40 0 0 1 52 16" stroke="rgba(255,255,255,0.55)" strokeWidth={8} fill="none" strokeLinecap="round" />
  </svg>
);

export const KanalIntro: React.FC<{ spr?: string }> = ({ spr = "abd_savas/sprites" }) => {
  const f = useCurrentFrame(); const t = f / FPS;
  const out = ease((t - 2.85) / 0.6);                       // dive into the pin
  const zoom = 1.12 - 0.07 * ease(t / 1.2) + 2.2 * out;
  const land = 0.45;
  const py = t < land ? -200 + (470 + 200) * ease(t / land) ** 2 : 470;
  const bounce = t < land ? 1 : 1 + 0.25 * Math.sin((t - land) * 22) * Math.exp(-(t - land) * 7);
  const name = "LITTLE MAP STORIES";
  return (
    <AbsoluteFill style={{ transform: `scale(${1 + 2.5 * out})`, transformOrigin: "50% 52%" }}>
      <Bg t={t} zoom={zoom} dim={0.12} />
      {t > land && (
        <div style={{ position: "absolute", left: 960 - 130 * ease((t - land) / 0.8), top: 470 - 22 * ease((t - land) / 0.8),
          width: 260 * ease((t - land) / 0.8), height: 44 * ease((t - land) / 0.8), borderRadius: "50%",
          border: `5px solid rgba(255,250,238,${0.9 * (1 - cl((t - land) / 0.8))})` }} />
      )}
      <div style={{ position: "absolute", left: 960 - 34, top: 462, width: 68, height: 16, borderRadius: "50%", background: `rgba(30,20,20,${0.3 * cl(t / land)})` }} />
      <Pin x={960} y={py} s={1.15 * (t < land ? 1 : 1 / bounce ** 0.5)} />
      <div style={{ position: "absolute", top: 520, width: 1920, display: "flex", justifyContent: "center" }}>
        {name.split("").map((ch, i) => {
          const tt = t - 0.62 - i * 0.035; const s = tt < 0 ? 0 : eback(tt / 0.3);
          return <span key={i} style={{ ...txt(116, 8), display: "inline-block", width: ch === " " ? 40 : undefined, transform: `scale(${s}) translateY(${(1 - s) * 40}px)` }}>{ch}</span>;
        })}
      </div>
      {t > 1.35 && (
        <div style={{ position: "absolute", top: 680, width: 1920, display: "flex", justifyContent: "center" }}>
          <div style={{ ...pill(CREAM), padding: "14px 40px", transform: `scale(${eback((t - 1.35) / 0.35)})` }}>
            <span style={txt(54, 0, INK)}>HISTORY ON A MAP</span>
          </div>
        </div>
      )}
      <Fig src={`${spr}/newsboy_shout.png`} x={180} foot={1070} h={330} t={t - 1.0} />
      <Fig src={`${spr}/sailor_salute.png`} x={1745} foot={1070} h={360} t={t - 1.15} flip />
      <AbsoluteFill style={{ background: `rgba(255,250,238,${out})` }} />
      <Audio src={staticFile("kanal/intro.wav")} />
    </AbsoluteFill>
  );
};

const Thumb: React.FC<{ on: boolean }> = ({ on }) => (
  <svg width={90} height={90} viewBox="0 0 24 24">
    <path d="M2 21h3V10H2v11zm19-10c0-1.1-.9-2-2-2h-6.3l1-4.6v-.3c0-.4-.2-.8-.4-1.1L12.2 2 6.6 7.6c-.4.3-.6.8-.6 1.4v10c0 1.1.9 2 2 2h9c.8 0 1.5-.5 1.8-1.2l3-7.1c.1-.2.2-.5.2-.7v-2z"
      fill={on ? "rgb(255,255,255)" : INK} />
  </svg>
);
const Bell: React.FC<{ a: number }> = ({ a }) => (
  <svg width={110} height={110} viewBox="0 0 24 24" style={{ transform: `rotate(${a}deg)`, transformOrigin: "50% 10%" }}>
    <path d="M12 22c1.1 0 2-.9 2-2h-4c0 1.1.9 2 2 2zm6-6v-5c0-3.1-1.6-5.6-4.5-6.3V4c0-.8-.7-1.5-1.5-1.5S10.5 3.2 10.5 4v.7C7.6 5.4 6 7.9 6 11v5l-2 2v1h16v-1l-2-2z"
      fill={YEL} stroke={INK} strokeWidth={1.2} />
  </svg>
);
/** pointer hand that taps at time tc on (x, y) */
const Cursor: React.FC<{ t: number; path: [number, number, number][] }> = ({ t, path }) => {
  let x = path[0][1], y = path[0][2], press = 0;
  for (let i = 1; i < path.length; i++) {
    const [t1, x1, y1] = path[i], [t0, x0, y0] = path[i - 1];
    if (t >= t0) { const u = ease((t - t0) / Math.max(0.01, t1 - t0 - 0.25)); x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u; }
    if (t > t1 - 0.05 && t < t1 + 0.25) press = Math.sin(((t - t1 + 0.05) / 0.3) * Math.PI);
  }
  return (
    <svg style={{ position: "absolute", left: x - 18, top: y - 6, transform: `scale(${1 - 0.18 * press})`, transformOrigin: "18px 6px" }} width={84} height={100} viewBox="0 0 42 50">
      <path d="M14 3c2 0 3 1.5 3 3v13l2-.5c1.7 0 3 .6 3.5 1.8 1.6-.4 3.4.2 4 1.6 1.7-.3 3.5.5 3.5 2.6V34c0 7-4 13-11 13h-2c-5 0-8-3-10-7L3 30c-1-2 0-4 2-4.4 1.5-.3 3 .5 4 1.8l2 2.6V6c0-1.6 1.2-3 3-3z"
        fill="white" stroke={INK} strokeWidth={2.6} strokeLinejoin="round" />
    </svg>
  );
};

export const KanalOutro: React.FC<{ spr?: string }> = ({ spr = "abd_savas/sprites" }) => {
  const f = useCurrentFrame(); const t = f / FPS;
  const fadeIn = cl(t / 0.4);
  const LIKE = 2.0, SUB = 3.6, BELL = 4.8;
  const liked = t >= LIKE, subbed = t >= SUB;
  const pop = (tc: number) => (t < tc ? 1 : 1 + 0.22 * Math.sin((t - tc) * 18) * Math.exp(-(t - tc) * 6));
  const appear = (t0: number) => (t < t0 ? 0 : eback((t - t0) / 0.4));
  const frame = (y: number, d: number) => (
    <div style={{ position: "absolute", left: 1170, top: y, width: 640, height: 360, borderRadius: 22, border: "7px dashed rgba(255,250,238,0.95)",
      background: "rgba(20,30,50,0.35)", display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${appear(d)})` }}>
      <span style={txt(48, 5, CREAM)}>WATCH NEXT ▶</span>
    </div>
  );
  return (
    <AbsoluteFill style={{ opacity: fadeIn }}>
      <Bg t={t} zoom={1.08 + 0.004 * t} dim={0.38} />
      <div style={{ position: "absolute", top: 60, width: 1920, display: "flex", justifyContent: "center" }}>
        <span style={{ ...txt(104, 8), display: "inline-block", transform: `scale(${appear(0.15)}) rotate(-2deg)` }}>THANKS FOR WATCHING!</span>
      </div>
      {/* like */}
      <div style={{ position: "absolute", left: 130, top: 270, display: "flex", alignItems: "center", gap: 28, transform: `scale(${appear(0.6) * pop(LIKE)})`, transformOrigin: "20% 50%" }}>
        <div style={{ ...pill(liked ? "rgb(62,120,230)" : CREAM), width: 150, height: 150, display: "flex", alignItems: "center", justifyContent: "center" }}><Thumb on={liked} /></div>
        <span style={txt(66, 6, liked ? YEL : CREAM)}>{liked ? "LIKED!" : "LIKE"}</span>
      </div>
      {/* subscribe + bell */}
      <div style={{ position: "absolute", left: 130, top: 470, display: "flex", alignItems: "center", gap: 28, transform: `scale(${appear(0.85) * pop(SUB)})`, transformOrigin: "20% 50%" }}>
        <div style={{ ...pill(subbed ? "rgb(150,150,150)" : RED), padding: "30px 44px" }}>
          <span style={txt(66, 0, "white")}>{subbed ? "SUBSCRIBED ✓" : "SUBSCRIBE"}</span>
        </div>
        <div style={{ transform: `scale(${appear(BELL - 0.25)})` }}><Bell a={t > BELL ? 22 * Math.sin((t - BELL) * 20) * Math.exp(-(t - BELL) * 2.2) : 0} /></div>
      </div>
      <div style={{ position: "absolute", left: 130, top: 690, transform: `scale(${appear(5.4)})`, transformOrigin: "0 50%" }}>
        <span style={txt(48, 5, CREAM)}>MORE MAP STORIES ▶</span>
      </div>
      {frame(220, 1.1)}
      {frame(630, 1.3)}
      <Fig src={`${spr}/worker_flex.png`} x={330} foot={1075} h={300} t={t - 5.6} />
      <Fig src={`${spr}/pres_point.png`} x={1010} foot={1075} h={400} t={t - 1.6} />
      <Fig src={`${spr}/sailor_salute.png`} x={640} foot={1075} h={300} t={t - 5.8} />
      {t > 1.0 && t < 6.0 && <Cursor t={t} path={[[1.0, 720, 1000], [LIKE, 205, 345], [SUB, 330, 545], [BELL, 790, 560]]} />}
      <AbsoluteFill style={{ background: `rgba(0,0,0,${cl((t - 14.4) / 0.6)})` }} />
      <Audio src={staticFile("kanal/outro.wav")} />
    </AbsoluteFill>
  );
};
