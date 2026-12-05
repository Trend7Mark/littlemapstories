// three.js layer for the 3D map: the story's countries rise from the map as solid slabs that cast real shadows on the
// sea, a flag on a pole waves on the island, and props stand on the ground as upright cut-outs with shadows.
// It is a transparent canvas over Ground (the flat map plates, drawn with the same camera), so the sea, the coasts
// and every 2D overlay of Frame (cam.scr) stay registered with it: the map plane is z = 0 in both.
import React, { useLayoutEffect, useRef, useState } from "react";
import { cancelRender, continueRender, delayRender, staticFile } from "remotion";
import * as THREE from "three";
import { Cam, H, StoryData, W } from "../lms/map";

export type Slab = { key: string; col: number[]; side?: number[]; show: boolean; opacity?: number };
export type Bill = { name: string; ll: [number, number]; h: number; k: number; flip?: boolean; dy?: number };
export type Flag3 = { ll: [number, number]; kind: "es" | "fr"; size: number; dx?: number };

/** slab thickness on screen (px); props and flags stand on the slab top */
export const SLAB_PX = 26;

type Rig = {
  r: THREE.WebGLRenderer;
  scene: THREE.Scene;
  cam: THREE.PerspectiveCamera;
  sun: THREE.DirectionalLight;
  slabs: Record<string, THREE.Mesh>;
  shadow: THREE.Mesh;
  tex: Record<string, THREE.Texture>;
  bills: THREE.Mesh[];
  flags: { pole: THREE.Mesh; cloth: THREE.Mesh; kind: string }[];
  O: [number, number];
};

const mercs = (lat: number) => (Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI) / 360)) * 180) / Math.PI;
const c3 = (c: number[], k = 1) => new THREE.Color((c[0] / 255) * k, (c[1] / 255) * k, (c[2] / 255) * k);

/** rings (exterior counter-clockwise in lon/lat, holes clockwise right after it) -> THREE.Shapes in world xy */
const shapes = (data: StoryData, rings: number[][][], O: [number, number]) => {
  const { K, LON0, MTOP } = data.map;
  const P = (p: number[]) => new THREE.Vector2((p[0] - LON0) * K - O[0], -((MTOP - mercs(p[1])) * K - O[1]));
  const area = (R: number[][]) => {
    let a = 0;
    for (let i = 0; i < R.length - 1; i++) a += R[i][0] * R[i + 1][1] - R[i + 1][0] * R[i][1];
    return a / 2;
  };
  const out: THREE.Shape[] = [];
  for (const R of rings) {
    const pts = R.slice(0, -1).map(P);
    if (area(R) >= 0 || !out.length) out.push(new THREE.Shape(pts));
    else out[out.length - 1].holes.push(new THREE.Path(pts));
  }
  return out;
};

const flagTexture = (kind: string) => {
  const c = document.createElement("canvas");
  c.width = 192;
  c.height = 128;
  const g = c.getContext("2d")!;
  if (kind === "es") {
    g.fillStyle = "rgb(198,11,30)";
    g.fillRect(0, 0, 192, 128);
    g.fillStyle = "rgb(255,196,0)";
    g.fillRect(0, 32, 192, 64);
  } else {
    ["rgb(0,85,164)", "white", "rgb(239,65,53)"].forEach((col, i) => {
      g.fillStyle = col;
      g.fillRect(i * 64, 0, 64, 128);
    });
  }
  g.strokeStyle = "rgb(52,36,30)";
  g.lineWidth = 6;
  g.strokeRect(3, 3, 186, 122);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
};

const setup = async (canvas: HTMLCanvasElement, data: StoryData, keys: string[], sprites: string[], O: [number, number]): Promise<Rig> => {
  const r = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true });
  r.setSize(W, H, false);
  r.setClearColor(0x000000, 0);
  r.shadowMap.enabled = true;
  r.shadowMap.type = THREE.PCFSoftShadowMap;
  r.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera((data.fov * 180) / Math.PI, W / H, 0.01, 1e6);
  scene.add(new THREE.HemisphereLight(0xfff4e0, 0x6a7890, 1.55));
  const sun = new THREE.DirectionalLight(0xffeccc, 2.3);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.bias = -0.0004;
  sun.shadow.radius = 6;
  scene.add(sun, sun.target);
  const slabs: Record<string, THREE.Mesh> = {};
  for (const k of keys) {
    const g = new THREE.ExtrudeGeometry(shapes(data, data.geoms[k], O), { depth: 1, bevelEnabled: false, curveSegments: 1 });
    const top = new THREE.MeshLambertMaterial({ color: 0xffffff, transparent: true });
    const side = new THREE.MeshLambertMaterial({ color: 0xffffff, transparent: true });
    const m = new THREE.Mesh(g, [top, side]);
    m.castShadow = true;
    m.receiveShadow = true;
    scene.add(m);
    slabs[k] = m;
  }
  // the sea and the low land receive the slabs' shadows: a shadow catcher on the map plane
  const shadow = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShadowMaterial({ opacity: 0.32, color: 0x1c1630 }));
  shadow.receiveShadow = true;
  scene.add(shadow);
  const loader = new THREE.TextureLoader();
  const tex: Record<string, THREE.Texture> = {};
  await Promise.all(
    sprites.map(
      (n) =>
        new Promise<void>((res, rej) =>
          loader.load(
            staticFile(`sulun_adasi/sprites/${n}.png`),
            (t) => {
              t.colorSpace = THREE.SRGBColorSpace;
              t.anisotropy = 4;
              tex[n] = t;
              res();
            },
            undefined,
            rej,
          ),
        ),
    ),
  );
  tex.flag_es = flagTexture("es");
  tex.flag_fr = flagTexture("fr");
  return { r, scene, cam, sun, slabs, shadow, tex, bills: [], flags: [], O };
};

const bill = (rig: Rig, name: string) => {
  const mat = new THREE.MeshLambertMaterial({ map: rig.tex[name], transparent: true, alphaTest: 0.4, side: THREE.DoubleSide });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), mat);
  m.castShadow = true;
  m.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: rig.tex[name], alphaTest: 0.4 });
  rig.scene.add(m);
  return m;
};

const draw = (rig: Rig, data: StoryData, c: Cam, t: number, slabs: Slab[], bills: Bill[], flags: Flag3[]) => {
  const { O } = rig;
  const w = (u: number, v: number, z = 0) => new THREE.Vector3(u - O[0], -(v - O[1]), z);
  const px = 1 / c.s; // world units per screen pixel at the centre
  const hz = SLAB_PX * px;
  // camera: the same eye, direction and lens as the 2D Cam
  const cam = rig.cam;
  cam.position.copy(w(c.C[0], c.C[1], c.C[2]));
  cam.up.set(c.u[0], -c.u[1], c.u[2]);
  const D = c.C[2] / -c.f[2];
  const look = w(c.C[0] + c.f[0] * D, c.C[1] + c.f[1] * D, 0);
  cam.lookAt(look);
  cam.near = D * 0.02;
  cam.far = D * 40;
  cam.updateProjectionMatrix();
  // sun from the upper left, its shadow box around what the camera sees
  const ext = (W * px) * 1.6;
  const sun = rig.sun;
  sun.target.position.copy(look);
  sun.position.copy(look).add(new THREE.Vector3(-0.55, 0.75, 1.0).multiplyScalar(ext * 2));
  const sc = sun.shadow.camera;
  sc.left = -ext;
  sc.right = ext;
  sc.top = ext * 1.6;
  sc.bottom = -ext * 1.6;
  sc.near = ext * 0.2;
  sc.far = ext * 6;
  sc.updateProjectionMatrix();
  rig.shadow.position.copy(look).setZ(0.02 * px);
  rig.shadow.scale.set(ext * 8, ext * 8, 1);
  // slabs
  for (const m of Object.values(rig.slabs)) m.visible = false;
  for (const s of slabs) {
    const m = rig.slabs[s.key];
    if (!m || !s.show) continue;
    m.visible = true;
    m.scale.set(1, 1, hz);
    const [top, side] = m.material as THREE.MeshLambertMaterial[];
    top.color = c3(s.col);
    side.color = c3(s.side ?? s.col, s.side ? 1 : 0.62);
    top.opacity = side.opacity = s.opacity ?? 1;
    top.transparent = side.transparent = (s.opacity ?? 1) < 1;
  }
  // upright cut-outs facing the camera, feet on the slab top
  while (rig.bills.length < bills.length) rig.bills.push(new THREE.Mesh());
  rig.bills.forEach((m) => (m.visible = false));
  bills.forEach((b, i) => {
    if (b.k < 0.03) return;
    let m = rig.bills[i];
    if (!(m.material instanceof THREE.MeshLambertMaterial) || (m.material.map !== rig.tex[b.name])) {
      if (m.parent) rig.scene.remove(m);
      m = rig.bills[i] = bill(rig, b.name);
    }
    const [iw, ih] = data.sizes[b.name];
    const hh = b.h * px * b.k;
    const [u, v] = c.uv(b.ll[0], b.ll[1]);
    m.visible = true;
    m.scale.set(((hh * iw) / ih) * (b.flip ? -1 : 1), hh, 1);
    m.position.copy(w(u, v, hz + hh / 2 + (b.dy ?? 0) * px));
    m.rotation.set(Math.PI / 2 - 0.12, 0, 0); // stand up, leaning back a touch toward the camera
  });
  // flags: a pole and a waving cloth
  while (rig.flags.length < flags.length) {
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 10), new THREE.MeshLambertMaterial({ color: 0x3a2a22 }));
    pole.rotation.x = Math.PI / 2;
    pole.castShadow = true;
    const cloth = new THREE.Mesh(
      new THREE.PlaneGeometry(1, 1, 16, 6),
      new THREE.MeshLambertMaterial({ map: rig.tex.flag_es, side: THREE.DoubleSide }),
    );
    cloth.castShadow = true;
    rig.scene.add(pole, cloth);
    rig.flags.push({ pole, cloth, kind: "es" });
  }
  rig.flags.forEach((f) => (f.pole.visible = f.cloth.visible = false));
  flags.forEach((fl, i) => {
    const f = rig.flags[i];
    const [u, v] = c.uv(fl.ll[0], fl.ll[1]);
    const ph = (fl.size * 150) * px;
    f.pole.visible = f.cloth.visible = true;
    f.pole.scale.set(3 * px * fl.size, ph, 3 * px * fl.size);
    f.pole.position.copy(w(u + (fl.dx ?? 0) * px, v, hz + ph / 2));
    const mat = f.cloth.material as THREE.MeshLambertMaterial;
    if (f.kind !== fl.kind) {
      mat.map = rig.tex["flag_" + fl.kind];
      mat.needsUpdate = true;
      f.kind = fl.kind;
    }
    const cw = 90 * px * fl.size;
    const ch = 60 * px * fl.size;
    const g = f.cloth.geometry as THREE.PlaneGeometry;
    const pos = g.attributes.position as THREE.BufferAttribute;
    const base = (g.userData.base ??= Float32Array.from(pos.array as Float32Array)) as Float32Array;
    for (let j = 0; j < pos.count; j++) {
      const x = base[j * 3] + 0.5; // 0 at the pole .. 1 at the free end
      const y = base[j * 3 + 1];
      pos.setXYZ(j, x * cw, y * ch, 0.22 * x * ch * Math.sin(6.2832 * x * 1.1 - 6.5 * t));
    }
    pos.needsUpdate = true;
    g.computeVertexNormals();
    f.cloth.rotation.set(Math.PI / 2, 0, 0);
    f.cloth.position.copy(w(u + (fl.dx ?? 0) * px, v, hz + ph - ch / 2));
  });
  rig.r.render(rig.scene, cam);
  const gl = rig.r.getContext();
  gl.finish();
};

export const Uc: React.FC<{
  data: StoryData;
  cam: Cam;
  time: number;
  slabKeys: string[];
  sprites: string[];
  slabs: Slab[];
  bills: Bill[];
  flags: Flag3[];
}> = ({ data, cam, time, slabKeys, sprites, slabs, bills, flags }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [rig, setRig] = useState<Rig | null>(null);
  const [handle] = useState(() => delayRender("three layer"));
  useLayoutEffect(() => {
    const isle = data.geoms.ISLE?.[0]?.[0] ?? [0, 0];
    const O: [number, number] = [(isle[0] - data.map.LON0) * data.map.K, (data.map.MTOP - mercs(isle[1])) * data.map.K];
    setup(ref.current!, data, slabKeys, sprites, O)
      .then((x) => {
        setRig(x);
        continueRender(handle);
      })
      .catch((e) => cancelRender(e));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [handle]);
  useLayoutEffect(() => {
    if (rig) draw(rig, data, cam, time, slabs, bills, flags);
  });
  return <canvas ref={ref} width={W} height={H} style={{ position: "absolute", left: 0, top: 0, width: W, height: H }} />;
};
