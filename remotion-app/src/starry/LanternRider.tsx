import React, {useMemo} from 'react';
import {AbsoluteFill, staticFile, useCurrentFrame} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree, useLoader} from '@react-three/fiber';
import * as THREE from 'three';

// THE LANTERN RIDER: an original painted night. A rider carries a lantern down a coastal road toward a lighthouse;
// the lantern's light wakes the windows one by one and leaves golden brush-strokes that spiral into the sky. 16:9, 10 s.
export const LR_FPS = 30, LR_FRAMES = 300, LR_W = 1280, LR_H = 720;
const HAZE = '#c29385';                                                      // the horizon haze colour painted into the sky/sea (same value as the fog)

const mulberry = (a: number) => () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const sm = (x: number) => x * x * (3 - 2 * x);
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

type Key = {t: number; p: [number, number, number]; l: [number, number, number]};
const KEYS: Key[] = [
  {t: 0.0, p: [0, 26, 120], l: [0, 26, -260]},
  {t: 1.2, p: [0, 26, 118], l: [0, 26, -260]},
  {t: 2.3, p: [3, 25, 96], l: [-2, 18, -230]},
  {t: 3.0, p: [-9, 20, 66], l: [-3, 12, -100]},
  {t: 3.6, p: [-4, 23, 52], l: [1, 11, -90]},
  {t: 4.5, p: [1, 18, 30], l: [0, 8, -100]},
  {t: 5.3, p: [0.5, 11, 14], l: [0, 5, -100]},
  {t: 6.0, p: [0, 4.2, -5], l: [0, 3, -80]},
  {t: 8.0, p: [0.3, 3.0, -36], l: [0, 2.4, -120]},
  {t: 10.0, p: [0.2, 2.4, -66], l: [0, 1.9, -130]},
];
const cr = (p0: number, p1: number, p2: number, p3: number, t: number) => 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t);
const camAt = (t: number) => {
  t = clamp(t, 0, KEYS[KEYS.length - 1].t); let i = 0; while (i < KEYS.length - 2 && t > KEYS[i + 1].t) i++;
  const k0 = KEYS[Math.max(0, i - 1)], k1 = KEYS[i], k2 = KEYS[i + 1], k3 = KEYS[Math.min(KEYS.length - 1, i + 2)]; const u = (t - k1.t) / (k2.t - k1.t);
  const f = (a: 'p' | 'l') => [0, 1, 2].map((c) => cr(k0[a][c], k1[a][c], k2[a][c], k3[a][c], u)) as [number, number, number];
  return {p: f('p'), l: f('l')};
};
const bikeAt = (t: number) => ({z: -45 - 7.5 * (t - 6.0), x: 0.9 * Math.sin(0.55 * t)});
const frontZ = (t: number) => (t < 3 ? 80 : t < 6 ? lerp(80, -45, sm((t - 3) / 3)) : bikeAt(t).z);       // the lantern's light front

const useTex = (names: string[], rep: [number, number][] = [], clampEdge = false) => {
  const tex = useLoader(THREE.TextureLoader, names.map((n) => staticFile(`starry/${n}`)));
  tex.forEach((t, i) => { t.wrapS = t.wrapT = clampEdge ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; if (rep[i]) t.repeat.set(rep[i][0], rep[i][1]); });
  return tex;
};
const useGlowTex = () => useMemo(() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!; const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.45)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); }, []);
const Glow: React.FC<{p: [number, number, number]; s: number; color?: string; o?: number; tex: THREE.Texture}> = ({p, s, color = '#ffd36a', o = 0.9, tex}) => (
  <sprite position={p} scale={[s, s, 1]}><spriteMaterial map={tex} color={color} transparent opacity={o} blending={THREE.AdditiveBlending} depthWrite={false} fog={false} /></sprite>
);

// ---------------------------------------------------------------- mesh builder
class MB {
  pos: number[] = []; col: number[] = []; uv: number[] = []; idx: number[] = [];
  quad(a: number[], b: number[], c: number[], d: number[], color: THREE.Color, shade: number, us = 0.09, vs = 0.09, axis: 'xz' | 'xy' | 'zy' = 'xy') {
    const n = this.pos.length / 3; const col = color.clone().multiplyScalar(shade);
    for (const p of [a, b, c, d]) { this.pos.push(p[0], p[1], p[2]); this.col.push(col.r, col.g, col.b); this.uv.push(axis === 'xz' ? p[0] * us : axis === 'zy' ? p[2] * us : p[0] * us, axis === 'xz' ? p[2] * vs : p[1] * vs); }
    this.idx.push(n, n + 1, n + 2, n, n + 2, n + 3);
  }
  box(x: number, y: number, z: number, w: number, h: number, d: number, color: THREE.Color) {
    const x0 = x - w / 2, x1 = x + w / 2, y0 = y, y1 = y + h, z0 = z - d / 2, z1 = z + d / 2;
    this.quad([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], color, 0.85, 0.09, 0.09, 'xy'); this.quad([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], color, 0.65, 0.09, 0.09, 'xy');
    this.quad([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], color, 0.78, 0.09, 0.09, 'zy'); this.quad([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], color, 0.58, 0.09, 0.09, 'zy');
    this.quad([x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], color, 1.0, 0.09, 0.09, 'xz');
  }
  gable(x: number, y: number, z: number, w: number, d: number, rise: number, color: THREE.Color, ridgeAlongZ: boolean) {
    const x0 = x - w / 2 - 0.5, x1 = x + w / 2 + 0.5, z0 = z - d / 2 - 0.5, z1 = z + d / 2 + 0.5, yr = y + rise;
    if (ridgeAlongZ) {
      this.quad([x0, y, z1], [x, yr, z1], [x, yr, z0], [x0, y, z0], color, 1.0, 0.08, 0.08, 'xz'); this.quad([x, yr, z1], [x1, y, z1], [x1, y, z0], [x, yr, z0], color, 0.66, 0.08, 0.08, 'xz');
      this.quad([x0, y, z1], [x1, y, z1], [x, yr, z1], [x, yr, z1], color, 0.75); this.quad([x1, y, z0], [x0, y, z0], [x, yr, z0], [x, yr, z0], color, 0.65);
    } else {
      this.quad([x0, y, z1], [x1, y, z1], [x1, yr, z], [x0, yr, z], color, 1.0, 0.08, 0.08, 'xz'); this.quad([x1, y, z0], [x0, y, z0], [x0, yr, z], [x1, yr, z], color, 0.66, 0.08, 0.08, 'xz');
      this.quad([x0, y, z0], [x0, y, z1], [x0, yr, z], [x0, yr, z], color, 0.6); this.quad([x1, y, z1], [x1, y, z0], [x1, yr, z], [x1, yr, z], color, 0.75);
    }
  }
  geo() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.col, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2)); g.setIndex(this.idx); return g; }
}

// ---------------------------------------------------------------- the village: terraces climbing on the left, the sea on the right, a lighthouse ahead
const WALLS = ['#d9d2c4', '#cfc8ba', '#c2cbd0', '#d6c6b2', '#bfc6b8', '#dccfc0'].map((c) => new THREE.Color(c));
const ROOFS = ['#b4552f', '#c46a35', '#8f3d2c', '#a55a38', '#6f4a58', '#2f5a64'].map((c) => new THREE.Color(c));
const DOORS = ['#1f5a66', '#8a3a2a', '#2f4a7a', '#274f3c'].map((c) => new THREE.Color(c));
const BUCKET = 14, NB = 12;
const buildVillage = () => {
  const r = mulberry(31); const walls = new MB(), roofs = new MB(), trim = new MB(), ground = new MB(); const glass = [...Array(NB)].map(() => new MB()); const lamps: [number, number, number][] = [];
  const bk = (z: number) => clamp(Math.floor((46 - z) / BUCKET), 0, NB - 1);
  const house = (x: number, y: number, z: number, w: number, d: number, h: number, ridgeZ: boolean, faceX: number) => {
    walls.box(x, y, z, w, h, d, WALLS[Math.floor(r() * WALLS.length)]); roofs.gable(x, y + h, z, w, d, 1.6 + r() * 1.8, ROOFS[Math.floor(r() * ROOFS.length)], ridgeZ);
    const xf = x + faceX * (w / 2 + 0.04);
    for (let wz = z - d / 2 + 1.5; wz < z + d / 2 - 0.9; wz += 2.5) for (const wy of [y + 1.8, y + h - 2.4]) if (r() < 0.6) {
      const warm = new THREE.Color(r() < 0.7 ? '#ffb23d' : '#ffd86a'); const sz = 0.5, sy = 0.78;
      trim.quad([xf, wy - 0.2, wz - sz - 0.22], [xf, wy - 0.2, wz + sz + 0.22], [xf, wy + 2 * sy + 0.2, wz + sz + 0.22], [xf, wy + 2 * sy + 0.2, wz - sz - 0.22], new THREE.Color('#2a3a52'), 1, 0.5, 0.5, 'zy');
      glass[bk(wz)].quad([xf + faceX * 0.02, wy, wz - sz], [xf + faceX * 0.02, wy, wz + sz], [xf + faceX * 0.02, wy + 2 * sy, wz + sz], [xf + faceX * 0.02, wy + 2 * sy, wz - sz], warm, 1.15, 0.5, 0.5, 'zy');
    }
    if (r() < 0.55) { const dz = z + (r() - 0.5) * (d - 3); trim.quad([xf, y, dz - 0.6], [xf, y, dz + 0.6], [xf, y + 2.4, dz + 0.6], [xf, y + 2.4, dz - 0.6], DOORS[Math.floor(r() * DOORS.length)], 1, 0.5, 0.5, 'zy'); }
    if (r() < 0.3) lamps.push([x + faceX * (w / 2 + 0.7), y + 3.2, z + (r() - 0.5) * d]);
  };
  // left: three stepped terraces with houses facing the road
  for (let z = 46; z > -112; z -= 8.4) {
    house(-9.5 - r() * 1.2, 0, z + (r() - 0.5), 6 + r() * 3, 6 + r() * 2.4, 5 + r() * 3, r() < 0.75, 1);
    if (r() < 0.8) house(-20 - r() * 2, 3.2, z + (r() - 0.5) * 2, 7 + r() * 3, 6.5 + r() * 2.4, 5 + r() * 3.5, r() < 0.5, 1);
    if (r() < 0.7) house(-32 - r() * 3, 6.8, z + (r() - 0.5) * 3, 7 + r() * 3, 7 + r() * 2.4, 5 + r() * 3, r() < 0.5, 1);
  }
  // right: a low sea wall, and rooftops of the lower town stepping down toward the water
  for (let z = 50; z > -125; z -= 3) walls.box(6.2, 0, z, 0.9, 1.1, 3.1, new THREE.Color('#9a9a94'));
  for (let z = 46; z > -112; z -= 11) house(15 + r() * 6, -7.5, z + (r() - 0.5) * 3, 6 + r() * 3, 6 + r() * 2, 4.5 + r() * 2.5, r() < 0.5, -1);
  // terraced ground on the left (grass / rock steps) and the road bed
  ground.box(-26, -4, -35, 40, 4, 220, new THREE.Color('#40604c')); ground.box(-48, -2, -35, 40, 6, 220, new THREE.Color('#4a6a50')); ground.box(-70, 0, -35, 40, 10, 220, new THREE.Color('#54705a'));
  // the lighthouse at the end of the headland
  walls.box(2.5, 0, -128, 8.4, 3, 8.4, new THREE.Color('#bfbab0'));
  for (let k = 0; k < 4; k++) walls.box(2.5, 3 + k * 7, -128, 6.4 - k * 0.7, 7, 6.4 - k * 0.7, new THREE.Color(k % 2 ? '#a83a30' : '#e8e2d4'));
  walls.box(2.5, 31, -128, 5.2, 1.0, 5.2, new THREE.Color('#2a3140')); walls.box(2.5, 32, -128, 3.4, 3.4, 3.4, new THREE.Color('#ffe9a0')); roofs.gable(2.5, 35.4, -128, 4.2, 4.2, 3.2, new THREE.Color('#2a3140'), false);
  return {walls: walls.geo(), roofs: roofs.geo(), trim: trim.geo(), ground: ground.geo(), glass: glass.map((g) => g.geo()), lamps};
};

const Village: React.FC<{fade: number; t: number}> = ({fade, t}) => {
  const v = useMemo(buildVillage, []); const [wallT, roofT, groundT] = useTex(['wall.png', 'roof.png', 'bark.png'], [[1, 1], [1, 1], [1, 1]]); const gt = useGlowTex();
  const o = clamp(fade); const zf = frontZ(t);
  return (
    <group>
      <mesh geometry={v.ground}><meshBasicMaterial vertexColors map={groundT} transparent opacity={o} /></mesh>
      <mesh geometry={v.walls}><meshBasicMaterial vertexColors map={wallT} transparent opacity={o} /></mesh>
      <mesh geometry={v.roofs}><meshBasicMaterial vertexColors map={roofT} transparent opacity={o} side={THREE.DoubleSide} /></mesh>
      <mesh geometry={v.trim}><meshBasicMaterial vertexColors transparent opacity={o} side={THREE.DoubleSide} /></mesh>
      {v.glass.map((g, k) => { const zc = 46 - (k + 0.5) * BUCKET; const a = clamp((zc + 8 - zf) / 16); return <mesh key={k} geometry={g}><meshBasicMaterial vertexColors transparent opacity={o * (0.25 + 0.75 * sm(a))} fog={false} side={THREE.DoubleSide} /></mesh>; })}
      {v.lamps.map((p, i) => <Glow key={i} tex={gt} p={p} s={5} o={0.8 * o * (0.3 + 0.7 * sm(clamp((p[2] + 8 - zf) / 16)))} />)}
      <Glow tex={gt} p={[2.5, 33.7, -128]} s={13} color="#ffe9a0" o={0.9 * o} />
      <Beam t={t} fade={o} />
    </group>
  );
};
const Beam: React.FC<{t: number; fade: number}> = ({t, fade}) => {
  const gt = useGlowTex(); const ang = (t / 6) * Math.PI * 2; const c = camAt(t);
  const toCam = Math.atan2(c.p[0] - 2.5, c.p[2] + 128);                                  // beam direction vs. the direction to the camera: fade when it points at the lens
  return <group position={[2.5, 33.7, -128]} rotation={[0, ang, 0]}>
    {[0, Math.PI].map((a, i) => { const dirA = Math.PI / 2 - ang - a; const face = Math.cos(dirA - (Math.PI / 2 - toCam)); const vis = clamp(1 - Math.max(0, face) * 1.15); return <mesh key={i} rotation={[0, a, 0]} position={[0, 0, 0]}><planeGeometry args={[150, 2.6]} /><meshBasicMaterial map={gt} color="#fff2c0" transparent opacity={0.20 * fade * vis} blending={THREE.AdditiveBlending} depthWrite={false} fog={false} side={THREE.DoubleSide} /></mesh>; })}
  </group>;
};

// ---------------------------------------------------------------- road, olive tree, painted backdrop that rides with the camera (so the horizon always meets the eye line)
const Road: React.FC<{fade: number}> = ({fade}) => {
  const [cob] = useTex(['cobble.png'], [[3, 46]]);
  return <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0.5, 0.02, -35]}><planeGeometry args={[11.4, 190]} /><meshBasicMaterial color="#d8b8a0" map={cob} transparent opacity={clamp(fade)} /></mesh>;
};
const Olive: React.FC<{fade: number}> = ({fade}) => {
  const [bark, leaf] = useTex(['bark.png', 'roof.png'], [[1, 2], [2, 2]]); const o = clamp(fade);
  const blobs = useMemo(() => { const r = mulberry(9); return [...Array(9)].map(() => [(r() - 0.5) * 9, 9 + r() * 7, (r() - 0.5) * 7, 3.6 + r() * 2.6] as [number, number, number, number]); }, []);
  return (
    <group position={[-13, 0, 50]}>
      <mesh position={[0, 5, 0]} rotation={[0, 0, 0.12]}><cylinderGeometry args={[0.9, 1.5, 11, 8]} /><meshBasicMaterial color="#6a5a4a" map={bark} transparent opacity={o} /></mesh>
      {blobs.map((b, i) => <mesh key={i} position={[b[0], b[1], b[2]]}><icosahedronGeometry args={[b[3], 1]} /><meshBasicMaterial color="#6a8a70" map={leaf} transparent opacity={o} /></mesh>)}
    </group>
  );
};
const Backdrop: React.FC<{t: number; ct?: number}> = ({t, ct}) => {
  const [tex] = useTex(['sky2.jpg'], [[1, 1]], true); const c = camAt(ct ?? t);
  const geo = useMemo(() => new THREE.PlaneGeometry(760, 427.5, 96, 60), []);
  const base = useMemo(() => Float32Array.from(geo.attributes.position.array as ArrayLike<number>), [geo]);
  const pos = geo.attributes.position as THREE.BufferAttribute;                      // the sky breathes: slow swirling ripples
  for (let i = 0; i < pos.count; i++) { const x = base[i * 3], y = base[i * 3 + 1]; pos.setXY(i, x + 1.0 * Math.sin(y * 0.09 + t * 1.3) + 0.7 * Math.sin(x * 0.05 - t * 0.9), y + 1.0 * Math.cos(x * 0.08 + t * 1.1) + 0.6 * Math.cos(y * 0.05 + t * 0.7)); }
  pos.needsUpdate = true;
  // horizon (v = 0.64) sits exactly on the camera's eye height and the plane keeps its distance, so the sky never grows as we travel
  return <mesh position={[c.p[0], c.p[1] + 0.14 * 427.5, c.p[2] - 560]} geometry={geo} renderOrder={-1}><meshBasicMaterial map={tex} fog={false} depthWrite={false} toneMapped={false} /></mesh>;
};

// ---------------------------------------------------------------- the rider (seen from behind) and the lantern twist
const Cyclist: React.FC<{t: number}> = ({t}) => {
  const b = bikeAt(t); const spin = t * 7 * 2.2, ped = t * 7;
  const skin = '#e9b48f', shirt = '#2f5ec8', hat = '#d83a2a', dark = '#161a30';
  const leg = (side: number) => { const a = ped + (side > 0 ? 0 : Math.PI); return <group position={[side * 0.16, 0.95, -0.05]} rotation={[Math.sin(a) * 0.5, 0, 0]}><mesh position={[0, -0.32, 0]}><capsuleGeometry args={[0.09, 0.5, 4, 8]} /><meshBasicMaterial color={dark} fog={false} /></mesh></group>; };
  return (
    <group position={[b.x, 0, b.z]} scale={1.3} rotation={[0, 0, Math.sin(t * 3) * 0.03]}>
      {[-0.95, 0.85].map((z, i) => <mesh key={i} position={[0, 0.42, z]} rotation={[0, Math.PI / 2, spin]}><torusGeometry args={[0.42, 0.04, 6, 24]} /><meshBasicMaterial color="#f0e8d0" fog={false} /></mesh>)}
      <mesh position={[0, 0.8, -0.05]} rotation={[Math.PI / 2 - 0.45, 0, 0]}><cylinderGeometry args={[0.035, 0.035, 1.5, 6]} /><meshBasicMaterial color="#b02a3a" fog={false} /></mesh>
      <mesh position={[0, 1.15, -0.78]}><boxGeometry args={[0.55, 0.05, 0.05]} /><meshBasicMaterial color="#222" fog={false} /></mesh>
      {leg(-1)}{leg(1)}
      <mesh position={[0, 1.45, -0.12]} rotation={[0.35, 0, 0]}><capsuleGeometry args={[0.2, 0.55, 4, 10]} /><meshBasicMaterial color={shirt} fog={false} /></mesh>
      <mesh position={[-0.27, 1.45, -0.42]} rotation={[0.9, 0, 0.25]}><capsuleGeometry args={[0.065, 0.45, 4, 8]} /><meshBasicMaterial color={shirt} fog={false} /></mesh>
      <mesh position={[0.27, 1.45, -0.42]} rotation={[0.9, 0, -0.25]}><capsuleGeometry args={[0.065, 0.45, 4, 8]} /><meshBasicMaterial color={shirt} fog={false} /></mesh>
      <mesh position={[0, 1.88, -0.3]}><sphereGeometry args={[0.17, 12, 12]} /><meshBasicMaterial color={skin} fog={false} /></mesh>
      <mesh position={[0, 1.97, -0.28]}><sphereGeometry args={[0.19, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2]} /><meshBasicMaterial color={hat} fog={false} /></mesh>
      <mesh position={[0.05 + Math.sin(t * 6) * 0.05, 1.7, 0.1]} rotation={[0.3, Math.sin(t * 6) * 0.3, 0]}><boxGeometry args={[0.1, 0.05, 0.6]} /><meshBasicMaterial color={hat} fog={false} /></mesh>
    </group>
  );
};
const Lantern: React.FC<{t: number}> = ({t}) => {
  const gt = useGlowTex(); const b = bikeAt(t); const N = 80;
  const pts = useMemo(() => [...Array(N)].map((_, j) => ({tb: 5.4 + j * 0.06, sw: (j * 2.399) % (Math.PI * 2)})), []);
  return (
    <group>
      <Glow tex={gt} p={[b.x, 1.3, b.z - 1.5]} s={2.6} color="#ffc860" o={0.75} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[b.x, 0.06, b.z - 3.4]}><planeGeometry args={[8, 8]} /><meshBasicMaterial map={gt} color="#ff9a40" transparent opacity={0.34} blending={THREE.AdditiveBlending} depthWrite={false} fog={false} /></mesh>
      {pts.map((p, j) => { const age = t - p.tb; if (age < 0.6 || age > 3.6) return null; const bb = bikeAt(p.tb); const k = age / 3.6; const ang = p.sw + age * 2.2; const rr = 0.4 + 1.8 * k;
        return <Glow key={j} tex={gt} p={[bb.x + Math.sin(ang) * rr, 0.8 + age * 1.2 + Math.cos(ang) * 0.35 * k, bb.z + 2.4 + Math.cos(ang) * rr * 0.6]} s={0.7 + 0.6 * (1 - k)} color={j % 3 ? '#ffc23a' : '#ffe58a'} o={0.7 * (1 - k) * clamp((age - 0.6) / 0.8)} />; })}
    </group>
  );
};

const Rig: React.FC<{t: number}> = ({t}) => {
  const {camera} = useThree(); const c = camAt(t);
  camera.position.set(...c.p); camera.lookAt(...c.l); (camera as THREE.PerspectiveCamera).fov = 40; camera.updateProjectionMatrix();
  return null;
};

export const LanternRider: React.FC = () => {
  const f = useCurrentFrame(); const t = f / LR_FPS;
  const fade = sm(clamp((t - 0.9) / 0.9));                                          // the 3D coast comes up out of the painting
  const fog = useMemo(() => new THREE.Fog(HAZE, 45, 215), []);
  return (
    <AbsoluteFill style={{background: '#07202e'}}>
      <ThreeCanvas width={LR_W} height={LR_H} camera={{fov: 40, near: 0.3, far: 900, position: [0, 26, 120]}} gl={{antialias: true}}>
        <primitive object={fog} attach="fog" />
        <Rig t={t} />
        <Backdrop t={t} />
        <Road fade={fade} />
        <Olive fade={fade} />
        <Village fade={fade} t={t} />
        {t > 5.2 && <Cyclist t={t} />}
        {t > 5.4 && <Lantern t={t} />}
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

// the opening picture on its own: sky, moon, stars and sea breathing for 10 s, camera held at the very first frame
export const SKY_FRAMES = 300;
const FixedRig: React.FC = () => { const {camera} = useThree(); const c = camAt(0); camera.position.set(...c.p); camera.lookAt(c.l[0], c.l[1] + 22, c.l[2]); (camera as THREE.PerspectiveCamera).fov = 40; camera.updateProjectionMatrix(); return null; };
export const SkyOnly: React.FC = () => {
  const f = useCurrentFrame(); const t = f / LR_FPS;
  return (
    <AbsoluteFill style={{background: '#131927'}}>
      <ThreeCanvas width={LR_W} height={LR_H} camera={{fov: 40, near: 0.3, far: 900, position: [0, 26, 120]}} gl={{antialias: true}}>
        <FixedRig />
        <Backdrop t={t} ct={0} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
