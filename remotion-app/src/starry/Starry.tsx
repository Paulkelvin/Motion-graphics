import React, {useMemo} from 'react';
import {AbsoluteFill, staticFile, useCurrentFrame} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree, useLoader} from '@react-three/fiber';
import * as THREE from 'three';

// "Ride through the painting": the Starry Night (public domain, 1889) opens into a 3D village, the camera swoops past the cypress,
// drops to the street and settles close behind a cyclist, seen from behind. Landscape 16:9 like the clip it recreates.
export const STARRY_FPS = 30, STARRY_FRAMES = 300, SW = 1280, SH = 720;

// ---------------------------------------------------------------- deterministic helpers
const mulberry = (a: number) => () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const sm = (x: number) => x * x * (3 - 2 * x);
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

// ---------------------------------------------------------------- camera path (seconds -> position / look-at), Catmull-Rom through the keys
type Key = {t: number; p: [number, number, number]; l: [number, number, number]};
const KEYS: Key[] = [
  {t: 0.0, p: [0, 30, 120], l: [0, 26, -260]},
  {t: 1.2, p: [0, 30, 118], l: [0, 26, -260]},
  {t: 2.3, p: [3, 28, 96], l: [-2, 22, -230]},
  {t: 3.0, p: [-14, 21, 66], l: [-4, 15, -100]},
  {t: 3.6, p: [-6, 25, 52], l: [1, 12, -90]},
  {t: 4.5, p: [2, 20, 30], l: [0, 9, -100]},
  {t: 5.3, p: [1, 12, 14], l: [0, 6, -100]},
  {t: 6.0, p: [0, 4.2, -5], l: [0, 3, -80]},
  {t: 8.0, p: [0.3, 3.0, -36], l: [0, 2.4, -120]},
  {t: 10.0, p: [0.2, 2.3, -67], l: [0, 1.9, -130]},
];
const cr = (p0: number, p1: number, p2: number, p3: number, t: number) => 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t);
const camAt = (t: number) => {
  t = clamp(t, 0, KEYS[KEYS.length - 1].t); let i = 0; while (i < KEYS.length - 2 && t > KEYS[i + 1].t) i++;
  const k0 = KEYS[Math.max(0, i - 1)], k1 = KEYS[i], k2 = KEYS[i + 1], k3 = KEYS[Math.min(KEYS.length - 1, i + 2)];
  const u = (t - k1.t) / (k2.t - k1.t);
  const f = (a: 'p' | 'l') => [0, 1, 2].map((c) => cr(k0[a][c], k1[a][c], k2[a][c], k3[a][c], u)) as [number, number, number];
  return {p: f('p'), l: f('l')};
};
// the cyclist: ahead of the camera on the street, moving away at 7.5 m/s
const bikeAt = (t: number) => ({z: -45 - 7.5 * (t - 6.0), x: 0.9 * Math.sin(0.55 * t)});

const useTex = (names: string[], rep: [number, number][] = []) => {
  const tex = useLoader(THREE.TextureLoader, names.map((n) => staticFile(`starry/${n}`)));
  tex.forEach((t, i) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; if (rep[i]) t.repeat.set(rep[i][0], rep[i][1]); });
  return tex;
};
const useGlowTex = () => useMemo(() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!; const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.45)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); }, []);
// ---------------------------------------------------------------- stroke texture (oil-paint-like short strokes), generated once
const strokeTexture = (seed: number, tints: string[], horizontal = 0.5) => {
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d')!; const r = mulberry(seed);
  g.fillStyle = '#bcbcbc'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 2600; i++) {
    const x = r() * 512, y = r() * 512, len = 12 + r() * 38, ang = (r() - 0.5) * (1.2 * (1 - horizontal) + 0.5) + (r() < 0.5 ? 0 : Math.PI / 2 * (1 - horizontal));
    g.strokeStyle = tints[Math.floor(r() * tints.length)]; g.globalAlpha = 0.35 + r() * 0.55; g.lineWidth = 2 + r() * 5; g.lineCap = 'round';
    for (const ox of [-512, 0, 512]) for (const oy of [-512, 0, 512]) { g.beginPath(); g.moveTo(x + ox, y + oy); g.lineTo(x + ox + Math.cos(ang) * len, y + oy + Math.sin(ang) * len); g.stroke(); }
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t;
};

// ---------------------------------------------------------------- tiny mesh builder: coloured boxes / gable roofs with world-space UVs for the stroke texture
class MB {
  pos: number[] = []; col: number[] = []; uv: number[] = []; idx: number[] = [];
  quad(a: number[], b: number[], c: number[], d: number[], color: THREE.Color, shade: number, us = 0.06, vs = 0.06, axis: 'xz' | 'xy' | 'zy' = 'xy') {
    const n = this.pos.length / 3; const col = color.clone().multiplyScalar(shade);
    for (const p of [a, b, c, d]) {
      this.pos.push(p[0], p[1], p[2]); this.col.push(col.r, col.g, col.b);
      this.uv.push(axis === 'xz' ? p[0] * us : axis === 'zy' ? p[2] * us : p[0] * us, axis === 'xz' ? p[2] * vs : p[1] * vs);
    }
    this.idx.push(n, n + 1, n + 2, n, n + 2, n + 3);
  }
  box(x: number, y: number, z: number, w: number, h: number, d: number, color: THREE.Color) {
    const x0 = x - w / 2, x1 = x + w / 2, y0 = y, y1 = y + h, z0 = z - d / 2, z1 = z + d / 2;
    this.quad([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], color, 0.78, 0.09, 0.09, 'xy');      // front (+z)
    this.quad([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], color, 0.62, 0.09, 0.09, 'xy');      // back
    this.quad([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], color, 0.70, 0.09, 0.09, 'zy');      // right
    this.quad([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], color, 0.55, 0.09, 0.09, 'zy');      // left
  }
  gable(x: number, y: number, z: number, w: number, d: number, rise: number, color: THREE.Color, ridgeAlongZ: boolean) {
    const x0 = x - w / 2 - 0.5, x1 = x + w / 2 + 0.5, z0 = z - d / 2 - 0.5, z1 = z + d / 2 + 0.5, yr = y + rise;
    if (ridgeAlongZ) {
      this.quad([x0, y, z1], [x, yr, z1], [x, yr, z0], [x0, y, z0], color, 0.95, 0.08, 0.08, 'xz');
      this.quad([x, yr, z1], [x1, y, z1], [x1, y, z0], [x, yr, z0], color, 0.62, 0.08, 0.08, 'xz');
      this.quad([x0, y, z1], [x1, y, z1], [x, yr, z1], [x, yr, z1], color, 0.7);                              // gable end (triangle as degenerate quad)
      this.quad([x1, y, z0], [x0, y, z0], [x, yr, z0], [x, yr, z0], color, 0.6);
    } else {
      this.quad([x0, y, z1], [x1, y, z1], [x1, yr, z], [x0, yr, z], color, 0.95, 0.08, 0.08, 'xz');
      this.quad([x1, y, z0], [x0, y, z0], [x0, yr, z], [x1, yr, z], color, 0.62, 0.08, 0.08, 'xz');
      this.quad([x0, y, z0], [x0, y, z1], [x0, yr, z], [x0, yr, z], color, 0.55);
      this.quad([x1, y, z1], [x1, y, z0], [x1, yr, z], [x1, yr, z], color, 0.7);
    }
  }
  geo() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.col, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2)); g.setIndex(this.idx); return g; }
}

// ---------------------------------------------------------------- the village (houses, lit windows, lamps, church)
const WALLS = ['#5c699e', '#6674a8', '#525f92', '#6c7699', '#5a6699', '#757ea4'].map((c) => new THREE.Color(c));
const ROOFS = ['#8e2a2c', '#b5562a', '#27506a', '#2f6560', '#7a2a38', '#22346a', '#a05a2c', '#3a4a80'].map((c) => new THREE.Color(c));
const BUCKET = 14, NB = 12;
const buildVillage = () => {
  const r = mulberry(11); const walls = new MB(), roofs = new MB(), trim = new MB(); const glass = [...Array(NB)].map(() => new MB()); const lamps: [number, number, number][] = [];
  const bk = (z: number) => clamp(Math.floor((46 - z) / BUCKET), 0, NB - 1);
  const house = (x: number, z: number, w: number, d: number, h: number, ridgeZ: boolean) => {
    walls.box(x, 0, z, w, h, d, WALLS[Math.floor(r() * WALLS.length)]);
    roofs.gable(x, h, z, w, d, 2.2 + r() * 2.2, ROOFS[Math.floor(r() * ROOFS.length)], ridgeZ);
    const side = x < 0 ? 1 : -1; const xf = x + side * (w / 2 + 0.04);
    for (let wz = z - d / 2 + 1.6; wz < z + d / 2 - 1; wz += 2.6) for (const wy of [1.8, h - 2.5]) if (r() < 0.66) {
      const warm = new THREE.Color(r() < 0.75 ? '#ffb23d' : '#ffd86a'); const sz = 0.55, sy = 0.8;
      trim.quad([xf, wy - 0.18, wz - sz - 0.2], [xf, wy - 0.18, wz + sz + 0.2], [xf, wy + 2 * sy + 0.18, wz + sz + 0.2], [xf, wy + 2 * sy + 0.18, wz - sz - 0.2], new THREE.Color('#1c2038'), 1, 0.5, 0.5, 'zy');   // dark frame
      glass[bk(wz)].quad([xf + side * 0.02, wy, wz - sz], [xf + side * 0.02, wy, wz + sz], [xf + side * 0.02, wy + 2 * sy, wz + sz], [xf + side * 0.02, wy + 2 * sy, wz - sz], warm, 1.15, 0.5, 0.5, 'zy');
    }
    if (r() < 0.45) { const dz = z + (r() - 0.5) * (d - 3); trim.quad([xf, 0, dz - 0.55], [xf, 0, dz + 0.55], [xf, 2.3, dz + 0.55], [xf, 2.3, dz - 0.55], new THREE.Color('#2a1c22'), 1, 0.5, 0.5, 'zy'); }
    if (r() < 0.32) lamps.push([x + side * (w / 2 + 0.7), 3.2, z + (r() - 0.5) * d]);
  };
  for (let z = 44; z > -108; z -= 8.2) {
    const plaza = z < 0 && z > -58;
    for (const s of [-1, 1]) {
      const off = plaza ? 24 + r() * 5 : 12 + r() * 1.5, w = 6 + r() * 3, d = 6.2 + r() * 2.4, h = 5.5 + r() * 3.6;
      if (plaza && r() < 0.3) continue;
      house(s * off, z + (r() - 0.5) * 1.5, w, d, h, r() < 0.7);
    }
  }
  for (let z = 50; z > -100; z -= 9) for (const s of [-1, 1]) for (const k of [1, 2]) house(s * (18 + k * 11 + r() * 3), z + r() * 3, 7 + r() * 3, 7 + r() * 3, 5 + r() * 4, r() < 0.5);
  walls.box(0, 0, -115, 12, 18, 12, new THREE.Color('#9aa4c8')); roofs.gable(0, 18, -115, 12, 12, 7, new THREE.Color('#3a4f8a'), true);
  walls.box(0, 18, -115, 4.4, 14, 4.4, new THREE.Color('#aab4d6')); roofs.gable(0, 32, -115, 4.4, 4.4, 12, new THREE.Color('#2c3c70'), false);
  for (const wy of [6, 10, 14]) glass[11].quad([-1.2, wy, -108.9], [1.2, wy, -108.9], [1.2, wy + 2.4, -108.9], [-1.2, wy + 2.4, -108.9], new THREE.Color('#ffd070'), 1.2, 0.5, 0.5, 'xy');
  return {walls: walls.geo(), roofs: roofs.geo(), trim: trim.geo(), glass: glass.map((g) => g.geo()), lamps};
};

const Glow: React.FC<{p: [number, number, number]; s: number; color?: string; o?: number; tex: THREE.Texture}> = ({p, s, color = '#ffd36a', o = 0.9, tex}) => (
  <sprite position={p} scale={[s, s, 1]}><spriteMaterial map={tex} color={color} transparent opacity={o} blending={THREE.AdditiveBlending} depthWrite={false} fog={false} /></sprite>
);
// the lantern's light front: sweeps down the street while the camera descends, then rides with the cyclist
const frontZ = (t: number) => (t < 3 ? 80 : t < 6 ? lerp(80, -45, sm((t - 3) / 3)) : bikeAt(t).z);
const Village: React.FC<{fade: number; t: number}> = ({fade, t}) => {
  const v = useMemo(buildVillage, []); const [wallT, roofT] = useTex(['wall.png', 'roof.png'], [[1, 1], [1, 1]]); const gt = useGlowTex();
  const o = clamp(fade); const zf = frontZ(t);
  return (
    <group>
      <mesh geometry={v.walls}><meshBasicMaterial vertexColors map={wallT} transparent opacity={o} /></mesh>
      <mesh geometry={v.roofs}><meshBasicMaterial vertexColors map={roofT} transparent opacity={o} side={THREE.DoubleSide} /></mesh>
      <mesh geometry={v.trim}><meshBasicMaterial vertexColors transparent opacity={o} side={THREE.DoubleSide} /></mesh>
      {v.glass.map((g, k) => { const zc = 46 - (k + 0.5) * BUCKET; const a = clamp((zc + 8 - zf) / 16); return <mesh key={k} geometry={g}><meshBasicMaterial vertexColors transparent opacity={o * (0.28 + 0.72 * sm(a))} fog={false} side={THREE.DoubleSide} /></mesh>; })}
      {v.lamps.map((p, i) => <Glow key={i} tex={gt} p={p} s={5} o={0.8 * o * (0.35 + 0.65 * sm(clamp((p[2] + 8 - zf) / 16)))} />)}
      <Glow tex={gt} p={[0, 46, -115]} s={36} color="#fffbe0" o={o} />
    </group>
  );
};

// ---------------------------------------------------------------- street, ground, cypress, painting backdrop
const Street: React.FC<{fade: number}> = ({fade}) => {
  const [cob, roof] = useTex(['cobble.png', 'roof.png'], [[4, 46], [30, 10]]); const gt = useGlowTex(); const r = useMemo(() => mulberry(77), []);
  const far = useMemo(() => [...Array(70)].map(() => [(r() - 0.5) * 380, 0.6 + r() * 2.6, -125 - r() * 125] as [number, number, number]), [r]);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, -35]}><planeGeometry args={[54, 180]} /><meshBasicMaterial color="#d3b2d6" map={cob} transparent opacity={clamp(fade)} /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.05, -70]}><planeGeometry args={[900, 380]} /><meshBasicMaterial color="#3f7c7a" map={roof} transparent opacity={clamp(fade)} /></mesh>
      {far.map((p, i) => <Glow key={i} tex={gt} p={p} s={2.2} o={0.85 * clamp(fade)} />)}
    </group>
  );
};
const Cypress: React.FC<{fade: number}> = ({fade}) => {
  const [bark] = useTex(['bark.png'], [[1, 1]]);
  const g = useMemo(() => {
    const pts: THREE.Vector2[] = []; const r = mulberry(3);
    for (let i = 0; i <= 40; i++) { const t = i / 40; const rad = (1 - Math.pow(t, 1.6)) * (5.2 + 2.6 * Math.sin(t * 15)) * (0.55 + 0.45 * Math.sin(t * 3.14)) + 0.3; pts.push(new THREE.Vector2(rad, t * 62)); }
    const geo = new THREE.LatheGeometry(pts, 20); const p = geo.attributes.position; const c: number[] = []; const uvs: number[] = [];
    for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setX(i, p.getX(i) * (1 + 0.14 * Math.sin(y * 0.9 + p.getZ(i)))); const k = 0.18 + 0.2 * r(); c.push(0.008 + k * 0.02, 0.03 + k * 0.07, 0.02 + k * 0.045); uvs.push(Math.atan2(p.getZ(i), p.getX(i)) * 0.8, y * 0.09); }
    geo.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2)); return geo;
  }, []);
  return <mesh geometry={g} position={[-20.6, 0, 48]}><meshBasicMaterial vertexColors map={bark} transparent opacity={clamp(fade)} /></mesh>;
};
const Backdrop: React.FC<{t: number}> = ({t}) => {
  const [tex] = useTex(['sky.jpg'], [[1, 1]]); tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping;
  const geo = useMemo(() => new THREE.PlaneGeometry(486, 300, 90, 56), []);
  const base = useMemo(() => Float32Array.from(geo.attributes.position.array as ArrayLike<number>), [geo]);
  const pos = geo.attributes.position as THREE.BufferAttribute;                       // the painting breathes: slow swirling ripples across the canvas
  for (let i = 0; i < pos.count; i++) {
    const x = base[i * 3], y = base[i * 3 + 1];
    pos.setXY(i, x + 1.1 * Math.sin(y * 0.09 + t * 1.3) + 0.8 * Math.sin(x * 0.05 - t * 0.9), y + 1.1 * Math.cos(x * 0.08 + t * 1.1) + 0.7 * Math.cos(y * 0.05 + t * 0.7));
  }
  pos.needsUpdate = true;
  return <mesh position={[0, 20, -260]} geometry={geo} renderOrder={-1}><meshBasicMaterial map={tex} fog={false} depthWrite={false} toneMapped={false} /></mesh>;
};

// ---------------------------------------------------------------- our twist: the rider carries a lantern; its light wakes the windows and leaves golden brush-strokes that spiral up into the sky
const Lantern: React.FC<{t: number}> = ({t}) => {
  const gt = useGlowTex(); const b = bikeAt(t); const N = 90;
  const pts = useMemo(() => [...Array(N)].map((_, j) => ({tb: 5.4 + j * 0.055, sw: (j * 2.399) % (Math.PI * 2)})), []);
  return (
    <group>
      <Glow tex={gt} p={[b.x, 1.2, b.z - 1.1]} s={3.2} color="#ffc860" o={0.8} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[b.x, 0.06, b.z - 3.2]}><planeGeometry args={[9, 9]} /><meshBasicMaterial map={gt} color="#ff9a40" transparent opacity={0.38} blending={THREE.AdditiveBlending} depthWrite={false} fog={false} /></mesh>
      {pts.map((p, j) => { const age = t - p.tb; if (age < 0 || age > 3.4) return null; const bb = bikeAt(p.tb); const k = age / 3.4; const ang = p.sw + age * 2.2; const rr = 0.3 + 1.5 * k;
        return <Glow key={j} tex={gt} p={[bb.x + Math.sin(ang) * rr, 0.5 + age * 1.15 + Math.cos(ang) * 0.35 * k, bb.z + 1.6 + Math.cos(ang) * rr * 0.6]} s={0.6 + 0.6 * (1 - k)} color={j % 3 ? '#ffc23a' : '#ffe58a'} o={0.7 * (1 - k) * clamp((age - 0.5) / 0.8)} />; })}
    </group>
  );
};

// ---------------------------------------------------------------- the cyclist, seen from behind
const Cyclist: React.FC<{t: number}> = ({t}) => {
  const b = bikeAt(t); const spin = t * 7 * 2.2, ped = t * 7;
  const skin = '#e9b48f', shirt = '#2b4fb8', hat = '#c8352a', dark = '#14172b';
  const leg = (side: number) => { const a = ped + (side > 0 ? 0 : Math.PI); return <group position={[side * 0.16, 0.95, -0.05]} rotation={[Math.sin(a) * 0.5, 0, 0]}><mesh position={[0, -0.32, 0]}><capsuleGeometry args={[0.09, 0.5, 4, 8]} /><meshBasicMaterial color={dark} /></mesh></group>; };
  return (
    <group position={[b.x, 0, b.z]} rotation={[0, 0, Math.sin(t * 3) * 0.03]}>
      {[-0.95, 0.85].map((z, i) => <mesh key={i} position={[0, 0.42, z]} rotation={[0, Math.PI / 2, spin]}><torusGeometry args={[0.42, 0.035, 6, 24]} /><meshBasicMaterial color="#e8e2d0" /></mesh>)}
      <mesh position={[0, 0.8, -0.05]} rotation={[Math.PI / 2 - 0.45, 0, 0]}><cylinderGeometry args={[0.03, 0.03, 1.5, 6]} /><meshBasicMaterial color="#9a2230" /></mesh>
      <mesh position={[0, 1.15, -0.78]}><boxGeometry args={[0.55, 0.04, 0.04]} /><meshBasicMaterial color="#222" /></mesh>
      {leg(-1)}{leg(1)}
      <mesh position={[0, 1.45, -0.12]} rotation={[0.35, 0, 0]}><capsuleGeometry args={[0.2, 0.55, 4, 10]} /><meshBasicMaterial color={shirt} /></mesh>
      <mesh position={[-0.27, 1.45, -0.42]} rotation={[0.9, 0, 0.25]}><capsuleGeometry args={[0.065, 0.45, 4, 8]} /><meshBasicMaterial color={shirt} /></mesh>
      <mesh position={[0.27, 1.45, -0.42]} rotation={[0.9, 0, -0.25]}><capsuleGeometry args={[0.065, 0.45, 4, 8]} /><meshBasicMaterial color={shirt} /></mesh>
      <mesh position={[0, 1.88, -0.3]}><sphereGeometry args={[0.17, 12, 12]} /><meshBasicMaterial color={skin} /></mesh>
      <mesh position={[0, 1.97, -0.28]}><sphereGeometry args={[0.19, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2]} /><meshBasicMaterial color={hat} /></mesh>
      <mesh position={[0, 1.62, -0.42]} rotation={[0.25, 0, 0]}><boxGeometry args={[0.38, 0.1, 0.05]} /><meshBasicMaterial color={hat} /></mesh>
    </group>
  );
};

const Rig: React.FC<{t: number}> = ({t}) => {
  const {camera} = useThree(); const c = camAt(t);
  camera.position.set(...c.p); camera.lookAt(...c.l); (camera as THREE.PerspectiveCamera).fov = 40; camera.updateProjectionMatrix();
  return null;
};

export const Starry: React.FC = () => {
  const f = useCurrentFrame(); const t = f / STARRY_FPS;
  const fade = sm(clamp((t - 0.9) / 0.9));                                   // the 3D village comes up out of the painting
  const fog = useMemo(() => new THREE.Fog('#2a4a8e', 40, 300), []);
  return (
    <AbsoluteFill style={{background: '#0b1230'}}>
      <ThreeCanvas width={SW} height={SH} camera={{fov: 40, near: 0.3, far: 900, position: [0, 30, 120]}} gl={{antialias: true}}>
        <primitive object={fog} attach="fog" />
        <Rig t={t} />
        <Backdrop t={t} />
        <Street fade={fade} />
        <Cypress fade={fade} />
        <Village fade={fade} t={t} />
        {t > 5.2 && <Cyclist t={t} />}
        {t > 5.4 && <Lantern t={t} />}
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
