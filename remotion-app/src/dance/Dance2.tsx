import React, {useMemo} from 'react';
import {AbsoluteFill, staticFile, useCurrentFrame} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree, useLoader} from '@react-three/fiber';
import * as THREE from 'three';
import {Caption, Ink, Cloak, Panel, Shoes, Parchment, Fog, FELL, clamp, sine, out, seg, lerp, beats} from './Dance';

// THE DANCING PLAGUE OF 1518, version 2: every plate is a 2.5D scene (picture + AI depth map), and a real perspective camera moves through it.
export const DANCE2_FRAMES = 1740;
export const DW = 1080, DH = 1920, FOV = 32, D0 = 1 / (2 * Math.tan((FOV * Math.PI) / 360));        // distance at which a plane of height 1 exactly fills the frame
export const AR_P = 768 / 1376, AR_W = 1376 / 768;

// ---------------------------------------------------------------- a picture displaced by its depth map (near = toward the camera)
const useDepth = (plate: string, ar: number, amp: number) => {
  const [map, dmap] = useLoader(THREE.TextureLoader, [staticFile(`dance/${plate}.jpg`), staticFile(`dance/depth/${plate}.png`)]);
  map.colorSpace = THREE.SRGBColorSpace;
  const geo = useMemo(() => {
    const ny = 300, nx = Math.round(ny * ar); const g = new THREE.PlaneGeometry(ar, 1, nx, ny);
    const img = dmap.image as HTMLImageElement; const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const cx = c.getContext('2d')!; cx.drawImage(img, 0, 0); const px = cx.getImageData(0, 0, c.width, c.height).data;
    const pos = g.attributes.position as THREE.BufferAttribute, uv = g.attributes.uv as THREE.BufferAttribute;
    for (let i = 0; i < pos.count; i++) { const u = uv.getX(i), v = uv.getY(i); const X = Math.min(c.width - 1, Math.round(u * (c.width - 1))), Y = Math.min(c.height - 1, Math.round((1 - v) * (c.height - 1))); pos.setZ(i, (px[(Y * c.width + X) * 4] / 255 - 0.45) * amp); }
    g.computeBoundingSphere(); return g;
  }, [dmap, ar, amp]);
  return {map, geo};
};
export const Layer: React.FC<{plate: string; ar: number; amp: number; pos?: [number, number, number]; size?: number; alpha?: string; opacity?: number; tint?: string; order?: number; depthWrite?: boolean; blend?: boolean}> = ({plate, ar, amp, pos = [0, 0, 0], size = 1, alpha, opacity = 1, tint = '#ffffff', order = 0, depthWrite = true, blend = false}) => {
  const {map, geo} = useDepth(plate, ar, amp);
  const am = alpha ? useLoader(THREE.TextureLoader, staticFile(alpha)) : null;
  return <mesh geometry={geo} position={pos} scale={[size, size, size]} renderOrder={order}><meshBasicMaterial map={map} alphaMap={am ?? undefined} alphaTest={am && !blend ? 0.5 : 0} transparent={opacity < 1 || blend} depthWrite={depthWrite} opacity={opacity} color={tint} toneMapped={false} side={THREE.DoubleSide} /></mesh>;
};
export const Rig: React.FC<{d: number; x: number; y: number; tx?: number; ty?: number}> = ({d, x, y, tx, ty}) => {
  const {camera} = useThree(); camera.position.set(x, y, d * D0); camera.lookAt(tx ?? x, ty ?? y, d * D0 - 5); const c = camera as THREE.PerspectiveCamera; c.fov = FOV; c.near = 0.01; c.far = 40; c.updateProjectionMatrix(); return null;
};
export const Scene: React.FC<{cam: {d: number; x: number; y: number; tx?: number; ty?: number}; children: React.ReactNode; style?: React.CSSProperties}> = ({cam, children, style}) => (
  <div style={{position: 'absolute', inset: 0, ...style}}>
    <ThreeCanvas width={DW} height={DH} camera={{fov: FOV, near: 0.01, far: 40, position: [0, 0, D0]}} gl={{antialias: true}}>
      <Rig {...cam} />{children}
    </ThreeCanvas>
  </div>
);
// plate fractions -> plane units (x right, y up)
export const PX = (fx: number, ar: number) => (fx - 0.5) * ar, PY = (fy: number) => 0.5 - fy;
export const mixc = (a: number, b: number, k: number) => a + (b - a) * k;

// ---------------------------------------------------------------- shots
const DANCER1 = {x: PX(0.836, AR_W), y: PY(0.52)};
const p1Cam = (t: number) => {                                                  // the camera walks down the street toward the dancer, passing the walls
  const a = sine(seg(t, 0, 3.4)), b = sine(seg(t, 3.0, 4.45));
  return {d: mixc(mixc(0.86, 0.66, a), 0.43, b), x: mixc(mixc(PX(0.27, AR_W), PX(0.70, AR_W), a), DANCER1.x, b), y: mixc(mixc(0.0, -0.02, a), DANCER1.y + 0.0, b)};
};
const Street1: React.FC<{t: number}> = ({t}) => {                              // 0-4.5 P1 + the year in the world
  const cam = p1Cam(t); const yearX = PX(0.335, AR_W);
  return (
    <AbsoluteFill>
      <Scene cam={cam}><Layer plate="P1" ar={AR_W} amp={0.3} /></Scene>
      <div style={{position: 'absolute', left: DW / 2 + (yearX - cam.x) * DH * 0.22 - 290, top: 760, width: 580, textAlign: 'center', fontFamily: FELL, fontSize: 210, letterSpacing: 18, color: '#ffd9a0', textShadow: '0 0 40px rgba(255,170,70,0.75), 0 6px 22px rgba(0,0,0,0.85)', opacity: 1 - seg(t, 3.1, 3.7)}}>
        {['1', '5', '1', '8'].map((dg, i) => <span key={i} style={{opacity: out(seg(t, 0.55 + i * 0.3, 0.95 + i * 0.3)), display: 'inline-block', transform: `translateY(${(1 - out(seg(t, 0.55 + i * 0.3, 0.95 + i * 0.3))) * 18}px)`}}>{dg}</span>)}
      </div>
    </AbsoluteFill>
  );
};
const Dancer2: React.FC<{t: number}> = ({t}) => {                              // 4.0-14.7 P2, begins on the dancer where P1 ended
  const k = sine(seg(t, 4.1, 14.5)); const cam = {d: mixc(0.86, 0.66, k), x: PX(0.55, AR_P) * (1 - 0.0) + 0.0, y: mixc(PY(0.555), PY(0.52), k)};
  const op = sine(seg(t, 4.22, 4.42)); const arrow = seg(t, 11.55, 12.15);
  return (
    <AbsoluteFill style={{opacity: op}}>
      <Scene cam={{...cam, x: mixc(PX(0.6, AR_P), PX(0.5, AR_P), k)}}><Layer plate="P2" ar={AR_P} amp={0.42} /></Scene>
      <Ink text="Frau Troffea" x={95} y={420} size={165} rot={-5} t={t} a={10.9} b={11.9} />
      <svg width={DW} height={DH} style={{position: 'absolute', left: 0, top: 0, opacity: 1 - seg(t, 13.5, 14.2)}}>
        <path d="M 520 585 C 600 640 640 700 612 790" fill="none" stroke="#fff0cf" strokeWidth={9} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - arrow} style={{filter: 'drop-shadow(0 0 10px rgba(255,170,70,0.7))'}} />
        <path d="M 586 764 L 612 792 L 640 760" fill="none" stroke="#fff0cf" strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" opacity={seg(t, 12.05, 12.2)} />
      </svg>
    </AbsoluteFill>
  );
};
const Crowd2: React.FC<{t: number}> = ({t}) => {                               // 14.3-22.0 P3: the camera moves along the crowd and into it
  const k = sine(seg(t, 14.3, 21.8)); const cam = {d: mixc(0.9, 0.62, k), x: mixc(PX(0.22, AR_W), PX(0.62, AR_W), k), y: mixc(0.0, -0.03, k)};
  return (
    <AbsoluteFill>
      <Scene cam={cam}><Layer plate="P3" ar={AR_W} amp={0.3} /></Scene>
      <Ink text="30+" x={86} y={250} size={230} rot={-4} t={t} a={16.15} b={16.7} />
      {t >= 19.6 && <Ink text="100s?" x={86} y={470} size={230} rot={-4} t={t} a={19.6} b={20.3} />}
    </AbsoluteFill>
  );
};
const WIN = {x: PX(406 / 768, AR_P), y: PY(553 / 1376)};
const useBars = () => useMemo(() => {                                           // the window's mullion and transom as a transparent texture laid over the glass
  const c = document.createElement('canvas'); c.width = 512; c.height = 1024; const g = c.getContext('2d')!; g.clearRect(0, 0, 512, 1024); g.strokeStyle = '#2a1a0e'; g.lineCap = 'butt';
  g.lineWidth = 26; g.beginPath(); g.moveTo(256, 0); g.lineTo(256, 1024); g.stroke(); g.lineWidth = 20; g.beginPath(); g.moveTo(0, 440); g.lineTo(512, 440); g.stroke();
  g.lineWidth = 40; g.strokeRect(0, 0, 512, 1024); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}, []);
const Bars: React.FC = () => { const tex = useBars(); return <mesh position={[WIN.x, WIN.y, 0.012]}><planeGeometry args={[172 / 1376, 384 / 1376]} /><meshBasicMaterial map={tex} transparent toneMapped={false} /></mesh>; };
const Haze: React.FC<{o: number}> = ({o}) => <mesh position={[WIN.x, WIN.y, 0.006]}><planeGeometry args={[172 / 1376, 384 / 1376]} /><meshBasicMaterial color="#fff0cc" transparent opacity={o} toneMapped={false} /></mesh>;
const WindowShot: React.FC<{t: number}> = ({t}) => {                            // 21.5-27.9: council room, the camera walks to the window, goes THROUGH the glass opening into the square
  const a = sine(seg(t, 21.5, 24.3)), b = seg(t, 24.2, 27.1), bb = sine(b);
  const d = t < 24.2 ? mixc(0.88, 0.5, a) : mixc(0.5, -0.12, Math.pow(bb, 1.15));          // d<0 = beyond the plane: we are in the room outside
  const cam = {d, x: mixc(0.0, WIN.x, sine(seg(t, 21.8, 25.2))), y: mixc(0.03, WIN.y, sine(seg(t, 21.8, 25.2)))};
  const sharp = sine(seg(t, 23.2, 25.4));
  return (
    <Scene cam={cam}>
      <Layer plate="P4" ar={AR_P} amp={0.38} alpha="dance/P4_alpha.png" />
      <Bars /><Haze o={0.28 * (1 - seg(t, 23.6, 25.2))} />
      <Layer plate="P5b" ar={AR_P} amp={0.0} pos={[WIN.x, WIN.y, -0.56]} size={0.7} order={-2} depthWrite={false} />
      <group position={[0, 0, 0]}><Layer plate="P5" ar={AR_P} amp={0.32} pos={[WIN.x, WIN.y, -0.5]} size={0.62} opacity={sharp} order={-1} /></group>
    </Scene>
  );
};
const Guild2: React.FC<{t: number}> = ({t}) => {                               // 27.3-30.05 P6
  const k = sine(seg(t, 27.3, 30.1)); const cam = {d: mixc(0.88, 0.6, k), x: mixc(0.02, -0.02, k), y: mixc(0.0, 0.03, k)};
  return <AbsoluteFill style={{filter: `brightness(${0.96 + 0.06 * Math.sin(t * 23) * Math.sin(t * 7.3)})`}}><Scene cam={cam}><Layer plate="P6" ar={AR_P} amp={0.36} /></Scene></AbsoluteFill>;
};
const Shoes2: React.FC<{t: number}> = ({t}) => {
  let pulse = 0; for (const b of beats) { const d = t - b; if (d >= 0 && d < 0.35) pulse = Math.max(pulse, Math.exp(-d * 11) * Math.sin(Math.min(1, d / 0.05) * Math.PI / 2)); }
  const k = sine(seg(t, 30.0, 33.0)); const cam = {d: mixc(0.86, 0.66, k) * (1 - 0.022 * pulse), x: 0.0, y: mixc(-0.06, -0.1, k)};
  return <AbsoluteFill style={{filter: `brightness(${1 + 0.1 * pulse}) saturate(1.1)`}}><Scene cam={cam}><Layer plate="P8" ar={AR_P} amp={0.3} /></Scene></AbsoluteFill>;
};
const Wagons2: React.FC<{t: number}> = ({t}) => {                              // 34.85-41.5 P9
  const k = sine(seg(t, 34.85, 41.5)); const cam = {d: mixc(0.88, 0.58, k), x: mixc(0.03, -0.035, k), y: mixc(-0.03, 0.03, k)}; const e = seg(t, 39.6, 41.4);
  return <AbsoluteFill style={{filter: `brightness(${lerp(0.9, 1.14, e)}) saturate(${lerp(0.9, 1.1, e)})`}}><Scene cam={cam}><Layer plate="P9" ar={AR_P} amp={0.42} /></Scene></AbsoluteFill>;
};
const Dawn2: React.FC<{t: number}> = ({t}) => {                                // 41.3-45.7 P10: the camera drifts down the empty street toward the shoe
  const k = sine(seg(t, 41.3, 45.9)); const cam = {d: mixc(0.88, 0.5, k), x: mixc(-0.04, 0.0, k), y: mixc(0.03, -0.14, k)};
  return <AbsoluteFill style={{opacity: sine(seg(t, 41.28, 41.6)), filter: `brightness(${lerp(1.02, 0.96, seg(t, 41.3, 42.4))}) contrast(1.06)`}}><Scene cam={cam}><Layer plate="P10" ar={AR_P} amp={0.5} /></Scene><Fog t={t} a={0.3} /></AbsoluteFill>;
};
const Theory2: React.FC<{t: number}> = ({t}) => {                              // 45.6-53.05 P1 again, then the walk to the dancer
  const a = sine(seg(t, 45.6, 52.3)), b = sine(seg(t, 51.4, 53.05));
  const cam = {d: mixc(mixc(0.86, 0.62, a), 0.43, b), x: mixc(mixc(PX(0.4, AR_W), PX(0.74, AR_W), a), DANCER1.x, b), y: mixc(-0.02, DANCER1.y, b)};
  const word = (txt: string, at: number, y: number, x: number) => <div style={{position: 'absolute', left: x, top: y, fontFamily: FELL, fontSize: 150, letterSpacing: 14, color: '#f3e3c4', opacity: out(seg(t, at, at + 0.35)) * (1 - seg(t, 51.7, 52.4)), transform: `translateY(${(1 - out(seg(t, at, at + 0.35))) * 22}px)`, textShadow: '0 0 36px rgba(150,190,220,0.6), 0 6px 22px rgba(0,0,0,0.9)'}}>{txt}</div>;
  return <AbsoluteFill><Scene cam={cam}><Layer plate="P1" ar={AR_W} amp={0.3} /></Scene>{word('FEAR', 47.05, 330, 100)}{word('FAMINE', 47.75, 520, 190)}{word('STRESS', 50.05, 710, 150)}</AbsoluteFill>;
};
const Ending2: React.FC<{t: number}> = ({t}) => {                              // 52.7-57.8 P2 again, drifting away
  const k = sine(seg(t, 52.7, 57.6)); const cam = {d: mixc(0.66, 0.9, k), x: PX(0.5, AR_P), y: mixc(PY(0.52), PY(0.56), k)}; const op = sine(seg(t, 52.7, 53.15));
  return <AbsoluteFill style={{opacity: op, filter: `saturate(${lerp(1, 0.25, seg(t, 53.0, 57.0))}) brightness(${lerp(1, 0.78, seg(t, 53.0, 57.0))})`}}><Scene cam={cam}><Layer plate="P2" ar={AR_P} amp={0.42} /></Scene></AbsoluteFill>;
};

export const Dance2: React.FC = () => {
  const f = useCurrentFrame(); const t = f / 30;
  const redA = t < 29.95 ? 0 : t < 30.6 ? 0.34 * seg(t, 29.95, 30.6) : t < 34.7 ? 0.34 : 0.34 * (1 - seg(t, 34.7, 36.2));
  const flash = t >= 30.0 && t < 30.14 ? 0.55 * (1 - (t - 30.0) / 0.14) : 0;
  const lightLeak = 0; const fadeOut = seg(t, 56.55, 57.7);
  // 27.15-27.65: lateral slide with blur from the window shot into the guildhall (a camera whip, not an iris)
  const sl = sine(seg(t, 27.15, 27.65)); const slideOut = t >= 27.15 && t < 27.7;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {t < 4.6 && <Street1 t={t} />}
      {t >= 4.0 && t < 14.8 && <Dancer2 t={t} />}
      {t >= 14.3 && t < 22.1 && <Crowd2 t={t} />}
      <Cloak t={t} />
      {t >= 21.4 && t < 27.75 && <div style={{position: 'absolute', inset: 0, transform: `translateX(${-sl * DW * 0.45}px)`, filter: `blur(${sl * 26}px)`, opacity: 1 - sl * 0.2}}><WindowShot t={t} /></div>}
      <Panel t={t} />
      {t >= 27.15 && t < 30.05 && <div style={{position: 'absolute', inset: 0, transform: `translateX(${(1 - sl) * DW * 0.7}px)`, filter: `blur(${(1 - sl) * 26}px)`}}><Guild2 t={t} /></div>}
      {t >= 30.0 && t < 33.1 && <Shoes2 t={t} />}
      <Parchment t={t} />
      {t >= 34.8 && t < 41.6 && <Wagons2 t={t} />}
      {t >= 41.3 && t < 45.7 && <Dawn2 t={t} />}
      {t >= 45.6 && t < 53.2 && <Theory2 t={t} />}
      {t >= 52.7 && <Ending2 t={t} />}
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 48%, rgba(0,0,0,${0.5 + 0.2 * seg(t, 53, 57)}) 100%)`}} />
      <AbsoluteFill style={{background: 'rgb(185,24,16)', opacity: redA, mixBlendMode: 'soft-light'}} />
      <AbsoluteFill style={{background: 'rgb(150,10,6)', opacity: redA * 0.4, mixBlendMode: 'multiply'}} />
      <AbsoluteFill style={{background: '#fff', opacity: flash}} />
      <AbsoluteFill style={{background: 'rgb(255,226,170)', opacity: lightLeak, mixBlendMode: 'screen'}} />
      <Label t={t} a={2.75} b={3.9} text="Strasbourg" x={110} y={330} size={150} rot={-4} path="M 470 520 C 620 560 700 640 720 760" head="M 690 735 L 722 768 L 744 726" />
      <Label t={t} a={22.1} b={23.6} text="the doctors" x={90} y={250} size={140} rot={-5} path="M 330 420 C 300 560 260 700 250 840" head="M 222 806 L 250 846 L 284 806" />
      <Label t={t} a={27.75} b={29.3} text="musicians" x={560} y={760} size={130} rot={4} path="M 620 880 C 560 960 470 1040 430 1130" head="M 436 1090 L 428 1134 L 470 1124" />
      <Caption t={t} />
      <AbsoluteFill style={{background: '#000', opacity: fadeOut}} />
    </AbsoluteFill>
  );
};

// handwritten labels that point at what the narration names
export const Label: React.FC<{t: number; a: number; b: number; text: string; x: number; y: number; size?: number; rot?: number; path: string; head: string}> = ({t, a, b, text, x, y, size = 130, rot = -4, path, head}) => {
  const vis = seg(t, a, a + 0.12) * (1 - seg(t, b, b + 0.4)); if (vis <= 0.001) return null; const w = seg(t, a, a + 0.9), ar = seg(t, a + 0.7, a + 1.2);
  return (
    <AbsoluteFill style={{opacity: vis}}>
      <Ink text={text} x={x} y={y} size={size} rot={rot} t={t} a={a} b={a + 0.9} />
      <svg width={DW} height={DH} style={{position: 'absolute', left: 0, top: 0}}>
        <path d={path} fill="none" stroke="#fff0cf" strokeWidth={8} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ar} style={{filter: 'drop-shadow(0 0 10px rgba(255,170,70,0.7))'}} />
        <path d={head} fill="none" stroke="#fff0cf" strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" opacity={seg(ar, 0.85, 1)} />
      </svg>
    </AbsoluteFill>
  );
};
