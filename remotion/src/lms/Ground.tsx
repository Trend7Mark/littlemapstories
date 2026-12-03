// Map ground and atmosphere, drawn with WebGL.
// Ground: the flat plates through the tilted camera (perspective-correct, mipmapped), with a moving sea
//   (soft waves + glints anchored to the map) and motion blur on fast camera moves (several sub-frame cameras).
// Atmos: a full-screen pass over the map layers: drifting cloud shadows anchored to the map, a warm vignette
//   and paper grain. It is a multiply layer, so it only darkens.
// Each canvas is drawn synchronously for its frame, so a screenshot never catches a half-painted map.
import React, { useLayoutEffect, useRef, useState } from "react";
import { cancelRender, continueRender, delayRender, staticFile } from "remotion";
import { Cam, H, Plate, StoryData, W, cl } from "./map";

const VS = `#version 300 es
in vec4 pos; in vec2 tc; out vec2 vtc;
void main() { gl_Position = pos; vtc = tc; }`;

const FS_GROUND = `#version 300 es
precision highp float;
in vec2 vtc; uniform sampler2D tex; uniform float alpha, feather, time, pxu, sea;
uniform vec4 rect; out vec4 o;
float wave(vec2 m, float L) {
  vec2 p = m / L; float T = time;
  return (sin(6.2832 * (0.9 * p.x + 0.4 * p.y) + 1.5 * T) + 0.7 * sin(6.2832 * (-0.5 * p.x + 1.1 * p.y) + 2.1 * T)
        + 0.45 * sin(6.2832 * 1.7 * (p.x + p.y) - 1.3 * T)) / 2.15;
}
void main() {
  vec2 e = min(vtc, 1.0 - vtc);
  float m = feather > 0.0 ? smoothstep(0.0, feather, min(e.x, e.y)) : 1.0;
  vec4 c = texture(tex, vtc);
  if (sea > 0.0) {
    vec2 mp = rect.xy + vtc * rect.zw;                 // map (uv) coordinates
    float isSea = smoothstep(0.02, 0.10, c.b - c.r);
    float l = log2(70.0 / pxu); float k = floor(l); float f = l - k;   // waves about 70 px long on screen
    float w = mix(wave(mp, exp2(k)), wave(mp, exp2(k + 1.0)), f);
    float w2 = mix(wave(mp * 1.7 + 3.1, exp2(k)), wave(mp * 1.7 + 3.1, exp2(k + 1.0)), f);
    float swell = mix(wave(mp * 0.31 + 7.0, exp2(k)), wave(mp * 0.31 + 7.0, exp2(k + 1.0)), f);
    // body of the water: rolling light and dark
    c.rgb *= 1.0 + sea * isSea * (0.09 * w + 0.05 * swell);
    // wave crests: thin pale ridges that travel
    float crest = smoothstep(0.62, 0.80, 0.5 + 0.5 * w) * (1.0 - smoothstep(0.80, 0.95, 0.5 + 0.5 * w));
    c.rgb = mix(c.rgb, vec3(0.86, 0.95, 0.97), sea * isSea * 0.22 * crest * (0.55 + 0.45 * w2));
    // sun glints
    c.rgb += sea * isSea * 0.35 * pow(clamp(0.5 + 0.5 * w * w2, 0.0, 1.0), 16.0);
    // coast foam: white that laps in and out along the shore
    vec2 px1 = vec2(1.0 / (pxu * rect.z), 1.0 / (pxu * rect.w));   // one screen pixel in texture units
    float lap = 0.5 + 0.5 * sin(1.9 * time + 0.9 * swell * 3.0);
    float r = 5.0 + 9.0 * lap;
    float land = 0.0;
    for (int i = 0; i < 8; i++) {
      float a = 0.7854 * float(i);
      vec4 q = texture(tex, vtc + vec2(cos(a), sin(a)) * r * px1);
      land = max(land, 1.0 - smoothstep(0.02, 0.10, q.b - q.r));
    }
    c.rgb = mix(c.rgb, vec3(0.97, 0.98, 0.96), sea * isSea * land * (0.35 + 0.3 * (1.0 - lap)));
  }
  if (sea > 0.0) {
    // livelier grade: richer colour, a little more contrast; the sea deeper and bluer, the land warmer
    float isW = smoothstep(0.02, 0.10, c.b - c.r);
    float g = dot(c.rgb, vec3(0.299, 0.587, 0.114));
    c.rgb = mix(vec3(g), c.rgb, 1.0 + 0.45 * sea);
    c.rgb = (c.rgb - 0.5) * (1.0 + 0.10 * sea) + 0.5;
    c.rgb *= mix(vec3(1.04, 1.01, 0.92), vec3(0.90, 1.00, 1.10), isW * sea);
    c.rgb = clamp(c.rgb, 0.0, 1.0);
  }
  o = vec4(c.rgb, alpha * m);
}`;

const FS_ATMOS = `#version 300 es
precision highp float;
in vec2 vtc; uniform mat3 inv; uniform float time, pxu, clouds, vignette, grain, frame; out vec4 o;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) { float a = 0.5, s = 0.0; for (int i = 0; i < 5; i++) { s += a * noise(p); p *= 2.03; a *= 0.5; } return s; }
float cloud(vec2 m, float L) { return fbm(m / L + vec2(time * 0.05, time * 0.018)); }
void main() {
  vec2 px = vec2(vtc.x * ${W}.0, vtc.y * ${H}.0);
  vec3 q = inv * vec3(px, 1.0);
  vec2 m = q.xy / q.z;                                  // map (uv) point under this pixel
  float dark = 0.0;
  if (clouds > 0.0) {
    float l = log2(520.0 / pxu); float k = floor(l); float f = l - k;   // clouds about 500 px across
    float c = mix(cloud(m, exp2(k)), cloud(m, exp2(k + 1.0)), f);
    dark += clouds * 0.11 * smoothstep(0.42, 0.80, c);
  }
  vec2 d = vtc - vec2(0.5, 0.47);
  float v = smoothstep(0.32, 0.95, length(d * vec2(1.0, 0.75)));
  vec3 col = vec3(1.0) - dark * vec3(0.80, 0.72, 0.50);   // cool blue-grey shadow
  col *= 1.0 - vignette * 0.20 * v * vec3(0.75, 0.85, 1.0);   // warm (blue goes first) vignette
  col *= 1.0 - grain * 0.035 * hash(px + frame * 17.0);
  o = vec4(col, 1.0);
}`;

type Prog = { prog: WebGLProgram; buf: WebGLBuffer };
type GL = { gl: WebGL2RenderingContext; p: Prog; tex: Record<string, WebGLTexture> };

const loadImage = (src: string) =>
  new Promise<HTMLImageElement>((res, rej) => {
    const im = new Image();
    im.onload = () => res(im);
    im.onerror = () => rej(new Error("could not load " + src));
    im.src = src;
  });

const context = (canvas: HTMLCanvasElement) => {
  const gl = canvas.getContext("webgl2", { preserveDrawingBuffer: true, premultipliedAlpha: false, antialias: true });
  if (!gl) throw new Error("WebGL2 not available (render with --gl=swangle or --gl=angle)");
  return gl;
};
const program = (gl: WebGL2RenderingContext, fs: string): Prog => {
  const sh = (type: number, src: string) => {
    const s = gl.createShader(type)!;
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) || "shader");
    return s;
  };
  const prog = gl.createProgram()!;
  gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS));
  gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, fs));
  gl.linkProgram(prog);
  return { prog, buf: gl.createBuffer()! };
};
const quad = (gl: WebGL2RenderingContext, p: Prog, verts: number[][], tcs: number[][]) => {
  const idx = [0, 1, 2, 0, 2, 3];
  gl.bindBuffer(gl.ARRAY_BUFFER, p.buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(idx.flatMap((i) => [...verts[i], ...tcs[i]])), gl.DYNAMIC_DRAW);
  const posL = gl.getAttribLocation(p.prog, "pos");
  const tcL = gl.getAttribLocation(p.prog, "tc");
  gl.enableVertexAttribArray(posL);
  gl.vertexAttribPointer(posL, 4, gl.FLOAT, false, 24, 0);
  gl.enableVertexAttribArray(tcL);
  gl.vertexAttribPointer(tcL, 2, gl.FLOAT, false, 24, 16);
  gl.drawArrays(gl.TRIANGLES, 0, 6);
};
const TC = [
  [0, 0],
  [1, 0],
  [1, 1],
  [0, 1],
];

const setupGround = async (canvas: HTMLCanvasElement, plates: Plate[]): Promise<GL> => {
  const gl = context(canvas);
  const p = program(gl, FS_GROUND);
  const tex: Record<string, WebGLTexture> = {};
  for (const pl of plates) {
    const im = await loadImage(staticFile(pl.src));
    const t = gl.createTexture()!;
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    const ext = gl.getExtension("EXT_texture_filter_anisotropic");
    if (ext) gl.texParameterf(gl.TEXTURE_2D, ext.TEXTURE_MAX_ANISOTROPY_EXT, 8);
    tex[pl.name] = t;
  }
  return { gl, p, tex };
};

const drawGround = (g: GL, cams: Cam[], plates: Plate[], time: number, sea: number) => {
  const { gl, p } = g;
  gl.viewport(0, 0, W, H);
  gl.clearColor(92 / 255, 138 / 255, 150 / 255, 1);
  gl.clear(gl.COLOR_BUFFER_BIT);
  gl.useProgram(p.prog);
  gl.enable(gl.BLEND);
  const U = (n: string) => gl.getUniformLocation(p.prog, n);
  // motion blur: average of the sub-frame cameras (sample i is mixed in with weight 1/(i+1))
  cams.forEach((cam, i) => {
    const [xr, yr, wr] = cam.rows();
    const clip = (u: number, v: number) => {
      const w = wr[0] * u + wr[1] * v + wr[2];
      const x = xr[0] * u + xr[1] * v + xr[2];
      const y = yr[0] * u + yr[1] * v + yr[2];
      return [(2 / W) * x - w, w - (2 / H) * y, 0, w];
    };
    const weight = 1 / (i + 1);
    for (const pl of plates) {
      const world = pl.name === "world";
      const a = world ? 1 : cl((cam.pxd - 28) / 14);
      if (a <= 0.01) continue;
      const u1 = pl.u0 + pl.w / pl.s;
      const v1 = pl.v0 + pl.h / pl.s;
      // the world plate of each sample is blended in with its weight; detail plates on top of it with weight * a
      if (world) gl.blendFuncSeparate(gl.CONSTANT_ALPHA, gl.ONE_MINUS_CONSTANT_ALPHA, gl.ONE, gl.ONE);
      else gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE);
      gl.blendColor(0, 0, 0, weight);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, g.tex[pl.name]);
      gl.uniform1i(U("tex"), 0);
      gl.uniform1f(U("alpha"), world ? 1 : a * weight);
      gl.uniform1f(U("feather"), world ? 0 : 0.06);
      gl.uniform1f(U("time"), time);
      gl.uniform1f(U("pxu"), cam.s);
      gl.uniform1f(U("sea"), sea);
      gl.uniform4f(U("rect"), pl.u0, pl.v0, pl.w / pl.s, pl.h / pl.s);
      quad(gl, p, [clip(pl.u0, pl.v0), clip(u1, pl.v0), clip(u1, v1), clip(pl.u0, v1)], TC);
    }
  });
  gl.finish();
};

const useGL = <T,>(make: (c: HTMLCanvasElement) => Promise<T>) => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [g, setG] = useState<T | null>(null);
  const [handle] = useState(() => delayRender("webgl layer"));
  useLayoutEffect(() => {
    make(ref.current!)
      .then((x) => {
        setG(x);
        continueRender(handle);
      })
      .catch((e) => cancelRender(e));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [handle]);
  return [ref, g] as const;
};

const canvasStyle: React.CSSProperties = { position: "absolute", left: 0, top: 0, width: W, height: H };

export const Ground: React.FC<{ data: StoryData; cams: Cam[]; time: number; sea?: number }> = ({ data, cams, time, sea = 0 }) => {
  const [ref, g] = useGL((c) => setupGround(c, data.plates));
  useLayoutEffect(() => {
    if (g) drawGround(g, cams, data.plates, time, sea);
  });
  return <canvas ref={ref} width={W} height={H} style={canvasStyle} />;
};

export const Atmos: React.FC<{ cam: Cam; time: number; frame: number; clouds?: number; vignette?: number; grain?: number }> = ({
  cam,
  time,
  frame,
  clouds = 0,
  vignette = 0,
  grain = 0,
}) => {
  const [ref, g] = useGL(async (c) => {
    const gl = context(c);
    return { gl, p: program(gl, FS_ATMOS) };
  });
  useLayoutEffect(() => {
    if (!g) return;
    const { gl, p } = g;
    gl.viewport(0, 0, W, H);
    gl.disable(gl.BLEND);
    gl.useProgram(p.prog);
    const U = (n: string) => gl.getUniformLocation(p.prog, n);
    gl.uniformMatrix3fv(U("inv"), false, new Float32Array(cam.inverse()));
    gl.uniform1f(U("time"), time);
    gl.uniform1f(U("frame"), frame % 97);
    gl.uniform1f(U("pxu"), cam.s);
    gl.uniform1f(U("clouds"), clouds);
    gl.uniform1f(U("vignette"), vignette);
    gl.uniform1f(U("grain"), grain);
    const full = [
      [-1, 1, 0, 1],
      [1, 1, 0, 1],
      [1, -1, 0, 1],
      [-1, -1, 0, 1],
    ];
    quad(gl, p, full, TC);
    gl.finish();
  });
  return <canvas ref={ref} width={W} height={H} style={{ ...canvasStyle, mixBlendMode: "multiply" }} />;
};
