// Map ground: the flat plates drawn through the tilted camera with WebGL (perspective-correct, mipmapped).
// One canvas, drawn synchronously for every frame, so a screenshot never catches a half-painted ground
// (big CSS-3D images could be captured stale while Chrome was still rasterising them).
import React, { useLayoutEffect, useRef, useState } from "react";
import { cancelRender, continueRender, delayRender, staticFile } from "remotion";
import { Cam, H, Plate, StoryData, W, cl } from "./map";

const VS = `#version 300 es
in vec4 pos; in vec2 tc; out vec2 vtc;
void main() { gl_Position = pos; vtc = tc; }`;
const FS = `#version 300 es
precision highp float;
in vec2 vtc; uniform sampler2D tex; uniform float alpha; uniform float feather; out vec4 o;
void main() {
  vec2 e = min(vtc, 1.0 - vtc);
  float m = feather > 0.0 ? smoothstep(0.0, feather, min(e.x, e.y)) : 1.0;
  vec4 c = texture(tex, vtc);
  o = vec4(c.rgb, alpha * m);
}`;

type GL = { gl: WebGL2RenderingContext; prog: WebGLProgram; buf: WebGLBuffer; tex: Record<string, WebGLTexture> };

const loadImage = (src: string) =>
  new Promise<HTMLImageElement>((res, rej) => {
    const im = new Image();
    im.onload = () => res(im);
    im.onerror = () => rej(new Error("could not load " + src));
    im.src = src;
  });

const setup = async (canvas: HTMLCanvasElement, plates: Plate[]): Promise<GL> => {
  const gl = canvas.getContext("webgl2", { preserveDrawingBuffer: true, premultipliedAlpha: false, antialias: true });
  if (!gl) throw new Error("WebGL2 not available (render with --gl=swangle or --gl=angle)");
  const sh = (type: number, src: string) => {
    const s = gl.createShader(type)!;
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) || "shader");
    return s;
  };
  const prog = gl.createProgram()!;
  gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS));
  gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS));
  gl.linkProgram(prog);
  const buf = gl.createBuffer()!;
  const tex: Record<string, WebGLTexture> = {};
  for (const p of plates) {
    const im = await loadImage(staticFile(p.src));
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
    tex[p.name] = t;
  }
  return { gl, prog, buf, tex };
};

const draw = (g: GL, cam: Cam, plates: Plate[]) => {
  const { gl, prog, buf } = g;
  gl.viewport(0, 0, W, H);
  gl.clearColor(92 / 255, 138 / 255, 150 / 255, 1);
  gl.clear(gl.COLOR_BUFFER_BIT);
  gl.useProgram(prog);
  gl.enable(gl.BLEND);
  gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
  const [xr, yr, wr] = cam.rows();
  // clip-space homogeneous position of a uv point (linear in u, v, so the GPU clips and interpolates correctly)
  const clip = (u: number, v: number) => {
    const w = wr[0] * u + wr[1] * v + wr[2];
    const x = xr[0] * u + xr[1] * v + xr[2];
    const y = yr[0] * u + yr[1] * v + yr[2];
    return [(2 / W) * x - w, w - (2 / H) * y, 0, w];
  };
  const pxd = cam.pxd;
  const posL = gl.getAttribLocation(prog, "pos");
  const tcL = gl.getAttribLocation(prog, "tc");
  for (const p of plates) {
    const world = p.name === "world";
    const a = world ? 1 : cl((pxd - 28) / 14);
    if (a <= 0.01) continue;
    const u0 = p.u0;
    const v0 = p.v0;
    const u1 = p.u0 + p.w / p.s;
    const v1 = p.v0 + p.h / p.s;
    const c = [clip(u0, v0), clip(u1, v0), clip(u1, v1), clip(u0, v1)];
    const t = [
      [0, 0],
      [1, 0],
      [1, 1],
      [0, 1],
    ];
    const idx = [0, 1, 2, 0, 2, 3];
    const arr = new Float32Array(idx.flatMap((i) => [...c[i], ...t[i]]));
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, arr, gl.DYNAMIC_DRAW);
    gl.enableVertexAttribArray(posL);
    gl.vertexAttribPointer(posL, 4, gl.FLOAT, false, 24, 0);
    gl.enableVertexAttribArray(tcL);
    gl.vertexAttribPointer(tcL, 2, gl.FLOAT, false, 24, 16);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, g.tex[p.name]);
    gl.uniform1i(gl.getUniformLocation(prog, "tex"), 0);
    gl.uniform1f(gl.getUniformLocation(prog, "alpha"), a);
    gl.uniform1f(gl.getUniformLocation(prog, "feather"), world ? 0 : 0.06);
    gl.drawArrays(gl.TRIANGLES, 0, 6);
  }
  gl.finish();
};

export const Ground: React.FC<{ data: StoryData; cam: Cam }> = ({ data, cam }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [g, setG] = useState<GL | null>(null);
  const [handle] = useState(() => delayRender("map plates"));
  useLayoutEffect(() => {
    setup(ref.current!, data.plates)
      .then((x) => {
        setG(x);
        continueRender(handle);
      })
      .catch((e) => cancelRender(e));
  }, [data, handle]);
  useLayoutEffect(() => {
    if (g) draw(g, cam, data.plates);
  });
  return <canvas ref={ref} width={W} height={H} style={{ position: "absolute", left: 0, top: 0, width: W, height: H }} />;
};
