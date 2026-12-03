import React, {useMemo} from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Caption, Ink, Cloak, Parchment, Fog, FELL, clamp, sine, out, seg, lerp} from './Dance';
import {Layer, Scene, PX, PY, mixc, D0, DW, DH, AR_P, AR_W} from './Dance2';
import K from '../../public/dance/K.json';
import TG from '../../public/dance/targets.json';

// THE DANCING PLAGUE OF 1518, version 3. Every time below comes from the real narration (public/dance/K.json), so picture and voice cannot drift apart.
export const DANCE3_FRAMES = 1650;
const k = K as Record<string, number>;
const WIN = {x: PX(406 / 768, AR_P), y: PY(553 / 1376)};
const f_px = DH * D0;
// project a point of a plate (plate pixels + its depth) to the screen for the current camera, so arrows follow what they point at
export const proj = (cam: {d: number; x: number; y: number}, pt: number[], ar: number, amp: number, PW = 768, PH = 1376) => {
  const X = (pt[0] / PW - 0.5) * ar, Y = 0.5 - pt[1] / PH, Z = (pt[2] - 0.45) * amp, cz = cam.d * D0;
  return {x: DW / 2 + ((X - cam.x) / (cz - Z)) * f_px, y: DH / 2 - ((Y - cam.y) / (cz - Z)) * f_px};
};
export const ease = (x: number) => sine(clamp(x));
export const accel = (x: number) => Math.pow(clamp(x), 1.7);

// ---------------------------------------------------------------- the ink: black (or red) paint floods the frame in blots, then recedes. cov 0..1
const mulberry = (a: number) => () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const BLOTS = (() => { const r = mulberry(1518); return [...Array(20)].map(() => ({x: -120 + r() * 1320, y: -150 + r() * 2220, R: 420 + r() * 300, d: r() * 0.4})); })();
export const InkLayer: React.FC<{cov: number; color: string; seed?: number; alpha?: number}> = ({cov, color, seed = 7, alpha = 1}) => {
  if (cov <= 0.002) return null;
  const circles = BLOTS.map((b) => { const p = clamp((cov - b.d * 0.9) / (1 - b.d * 0.9)); return `<circle cx='${b.x}' cy='${b.y}' r='${(b.R * 1.55 * Math.pow(p, 0.8)).toFixed(1)}'/>`; }).join('');
  const svg = `<svg xmlns='http://www.w3.org/2000/svg' width='1080' height='1920' viewBox='0 0 1080 1920'><defs><filter id='f' x='-20%' y='-20%' width='140%' height='140%'><feTurbulence type='fractalNoise' baseFrequency='0.0075 0.011' numOctaves='3' seed='${seed}' result='n'/><feDisplacementMap in='SourceGraphic' in2='n' scale='190' xChannelSelector='R' yChannelSelector='G'/></filter></defs><g filter='url(#f)' fill='white'>${circles}</g></svg>`;
  const m = `url("data:image/svg+xml;utf8,${encodeURIComponent(svg)}")`;
  return <div style={{position: 'absolute', inset: 0, background: color, opacity: alpha, WebkitMaskImage: m, maskImage: m, WebkitMaskSize: '100% 100%', maskSize: '100% 100%'}} />;
};

// ---------------------------------------------------------------- hand-drawn extras: a wavy underline and an arrow that tracks a target
export const Underline: React.FC<{x: number; y: number; w: number; t: number; a: number; b: number; fadeA: number; fadeB: number; wave?: number}> = ({x, y, w, t, a, b, fadeA, fadeB, wave = 9}) => {
  const p = seg(t, a, b), op = 1 - seg(t, fadeA, fadeB); if (p <= 0 || op <= 0) return null;
  const d = `M ${x} ${y} q ${w * 0.12} ${-wave} ${w * 0.25} 0 t ${w * 0.25} 0 t ${w * 0.25} 0 t ${w * 0.25} ${-wave * 0.3}`;
  return <svg width={DW} height={DH} style={{position: 'absolute', left: 0, top: 0, opacity: op}}><path d={d} fill="none" stroke="#fff0cf" strokeWidth={8} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ease(p)} style={{filter: 'drop-shadow(0 0 10px rgba(255,170,70,0.7))'}} /></svg>;
};
export const Arrow: React.FC<{from: {x: number; y: number}; to: {x: number; y: number}; t: number; a: number; b: number; fadeA: number; fadeB: number; bend?: number}> = ({from, to, t, a, b, fadeA, fadeB, bend = 0.25}) => {
  const p = seg(t, a, b), op = 1 - seg(t, fadeA, fadeB); if (p <= 0 || op <= 0) return null;
  const mx = (from.x + to.x) / 2, my = (from.y + to.y) / 2, dx = to.x - from.x, dy = to.y - from.y; const cx = mx - dy * bend, cy = my + dx * bend;
  const ang = Math.atan2(to.y - cy, to.x - cx), hl = 46; const h1 = {x: to.x - hl * Math.cos(ang - 0.5), y: to.y - hl * Math.sin(ang - 0.5)}, h2 = {x: to.x - hl * Math.cos(ang + 0.5), y: to.y - hl * Math.sin(ang + 0.5)};
  return (
    <svg width={DW} height={DH} style={{position: 'absolute', left: 0, top: 0, opacity: op}}>
      <path d={`M ${from.x} ${from.y} Q ${cx} ${cy} ${to.x} ${to.y}`} fill="none" stroke="#fff0cf" strokeWidth={8} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ease(p)} style={{filter: 'drop-shadow(0 0 10px rgba(255,170,70,0.7))'}} />
      <path d={`M ${h1.x} ${h1.y} L ${to.x} ${to.y} L ${h2.x} ${h2.y}`} fill="none" stroke="#fff0cf" strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" opacity={seg(p, 0.86, 1)} style={{filter: 'drop-shadow(0 0 10px rgba(255,170,70,0.7))'}} />
    </svg>
  );
};

// ---------------------------------------------------------------- times
const T = {
  dive0: k.strasbourg_end - 0.5, swap: k.woman + 0.28, p2in: k.woman + 0.2, cloak: k.stop_end - 0.05,
  ink1a: k.hundreds_end - 0.35, ink1b: k.doctors - 0.45, p4in: k.hundreds_end + 0.1,
  pass0: k.dance_it_out - 0.35, pass1: k.council + 0.6, whip0: k.guildhalls_end - 0.1, whip1: k.guildhalls_end + 0.45,
  cut: k.made - 0.1, parch: k.soon + 0.35, wag0: k.dancers - 0.1, dawn: k.over + 0.4, dip: k.what + 1.0, theory0: k.what + 1.05,
  red0: k.spread - 0.1, endIn: k.sickness_end + 0.05, END: 55.0,
};
const beats = (() => { const b: number[] = []; let t = T.cut + 0.1, iv = 0.8; while (t < T.parch + 0.5) { b.push(t); iv *= 0.95; t += iv; } return b; })();

// ---------------------------------------------------------------- cameras (one function per shot, shared by the scene and by the labels)
const p1Cam = (t: number) => { const a = ease(seg(t, 0, 3.3)), b = accel(seg(t, T.dive0, T.swap + 0.1)); return {d: mixc(mixc(0.86, 0.66, a), 0.43, b), x: mixc(mixc(PX(0.27, AR_W), PX(0.70, AR_W), a), PX(0.836, AR_W), b), y: mixc(mixc(0.0, -0.02, a), PY(0.52), b)}; };
const p2Cam = (t: number) => { const s = ease(seg(t, T.p2in, k.stop_end + 1.0)); return {d: mixc(0.9, 0.68, s), x: mixc(0.045, 0.02, s), y: mixc(-0.1, -0.07, s)}; };
const p3Cam = (t: number) => { const s = ease(seg(t, T.cloak - 0.15, T.ink1a + 0.3)); return {d: mixc(0.9, 0.62, s), x: mixc(PX(0.22, AR_W), PX(0.62, AR_W), s), y: mixc(0.0, -0.03, s)}; };
const p4Cam = (t: number) => {
  const a = ease(seg(t, T.p4in, T.pass0)), b = ease(seg(t, T.pass0, T.pass1)); const d = t < T.pass0 ? mixc(0.88, 0.52, a) : mixc(0.52, -0.12, Math.pow(b, 1.15)) - 0.06 * seg(t, T.pass1, T.whip1);
  const m = ease(seg(t, T.p4in + 0.3, T.pass0 + 1.0)); return {d, x: mixc(0.0, WIN.x, m), y: mixc(0.03, WIN.y, m)};
};
const p6Cam = (t: number) => { const s = ease(seg(t, T.whip0, T.cut)); return {d: mixc(0.88, 0.6, s), x: mixc(0.02, -0.02, s), y: mixc(0.0, 0.03, s)}; };

// ---------------------------------------------------------------- shots
const Street1: React.FC<{t: number}> = ({t}) => {
  const cam = p1Cam(t); const yearOp = (i: number) => out(seg(t, 0.55 + i * 0.3, 0.95 + i * 0.3));
  return (
    <AbsoluteFill>
      <Scene cam={cam}><Layer plate="P1" ar={AR_W} amp={0.3} /></Scene>
      <div style={{position: 'absolute', left: DW / 2 - 290 + (PX(0.335, AR_W) - cam.x) * DH * 0.22, top: 760, width: 580, textAlign: 'center', fontFamily: FELL, fontSize: 210, letterSpacing: 18, color: '#ffd9a0', textShadow: '0 0 40px rgba(255,170,70,0.75), 0 6px 22px rgba(0,0,0,0.85)', opacity: 1 - seg(t, k.eighteen_end + 0.15, k.eighteen_end + 0.75)}}>
        {['1', '5', '1', '8'].map((dg, i) => <span key={i} style={{opacity: yearOp(i), display: 'inline-block', transform: `translateY(${(1 - yearOp(i)) * 18}px)`}}>{dg}</span>)}
      </div>
      <Ink text="Strasbourg" x={110} y={330} size={150} rot={-3} t={t} a={k.strasbourg - 0.15} b={k.strasbourg + 0.75} fadeA={T.swap - 0.2} fadeB={T.swap + 0.55} />
      <Underline x={120} y={330 + 150 * 1.18} w={610} t={t} a={k.strasbourg + 0.6} b={k.strasbourg + 1.15} fadeA={T.swap - 0.2} fadeB={T.swap + 0.55} />
    </AbsoluteFill>
  );
};
const Dancer2: React.FC<{t: number}> = ({t}) => {
  const cam = p2Cam(t); const op = ease(seg(t, T.swap - 0.1, T.swap + 0.12));
  const head = proj(cam, [TG.p2_head[0], TG.p2_head[1], TG.p2_head[2]], AR_P, 0.42);
  const a = k.troffea - 0.5, fa = k.stop - 0.15;
  return (
    <AbsoluteFill style={{opacity: op}}>
      <Scene cam={cam}><Layer plate="P2" ar={AR_P} amp={0.42} /></Scene>
      <Ink text="Frau Troffea" x={95} y={420} size={165} rot={-4} t={t} a={a} b={a + 0.95} fadeA={fa} fadeB={fa + 0.5} />
      <Arrow from={{x: 640, y: 560}} to={{x: head.x - 26, y: head.y - 70}} t={t} a={a + 0.85} b={a + 1.4} fadeA={fa} fadeB={fa + 0.5} bend={-0.28} />
    </AbsoluteFill>
  );
};
const Crowd2: React.FC<{t: number}> = ({t}) => {
  const cam = p3Cam(t);
  return (
    <AbsoluteFill>
      <Scene cam={cam}><Layer plate="P3" ar={AR_W} amp={0.3} /></Scene>
      <Ink text="30+" x={86} y={250} size={230} rot={-4} t={t} a={k.thirty - 0.3} b={k.thirty + 0.25} fadeA={k.hundreds - 0.55} fadeB={k.hundreds - 0.1} />
      <Ink text="100s?" x={86} y={430} size={230} rot={-4} t={t} a={k.hundreds - 0.3} b={k.hundreds + 0.55} />
      <Underline x={96} y={430 + 230 * 1.12} w={560} t={t} a={k.hundreds + 0.5} b={k.hundreds + 0.95} fadeA={T.ink1a + 0.45} fadeB={T.ink1a + 0.7} wave={12} />
    </AbsoluteFill>
  );
};
const WindowShot: React.FC<{t: number}> = ({t}) => {
  const cam = p4Cam(t); const glass = 0.5 * (1 - seg(t, T.p4in + 1.0, T.pass0 + 0.4)); const sharp = ease(seg(t, T.p4in, T.p4in + 0.9));
  const l = proj(cam, [TG.p4_left[0], TG.p4_left[1], TG.p4_left[2]], AR_P, 0.38);
  const a = k.doctors - 0.1, fa = k.dance_it_out - 0.9;
  return (
    <AbsoluteFill>
      <Scene cam={cam}>
        <Layer plate="P4" ar={AR_P} amp={0.38} alpha="dance/P4_alpha.png" />
        <Layer plate="P4" ar={AR_P} amp={0.38} alpha="dance/P4_glass.png" blend opacity={glass} order={5} depthWrite={false} />
        <Layer plate="P5b" ar={AR_P} amp={0.0} pos={[WIN.x, WIN.y, -0.56]} size={0.7} order={-2} depthWrite={false} />
        <Layer plate="P5" ar={AR_P} amp={0.32} pos={[WIN.x, WIN.y, -0.5]} size={0.62} opacity={sharp} order={-1} />
      </Scene>
      <Ink text="the doctors" x={90} y={250} size={140} rot={-4} t={t} a={a} b={a + 0.85} fadeA={fa} fadeB={fa + 0.45} />
      <Arrow from={{x: 300, y: 420}} to={{x: l.x, y: l.y - 90}} t={t} a={a + 0.8} b={a + 1.35} fadeA={fa} fadeB={fa + 0.45} bend={0.22} />
      <div style={{position: 'absolute', left: lerp(-600, 1500, seg(t, T.pass0 + 0.55, T.pass0 + 1.35)), top: -100, width: 260, height: DH + 200, background: 'linear-gradient(90deg, rgba(255,225,160,0), rgba(255,240,200,0.65), rgba(255,255,255,0.8), rgba(255,240,200,0.65), rgba(255,225,160,0))', transform: 'rotate(16deg)', mixBlendMode: 'screen', opacity: clamp(1 - Math.abs(t - (T.pass0 + 0.95)) / 0.6) * 0.8, filter: 'blur(14px)'}} />
    </AbsoluteFill>
  );
};
const Guild2: React.FC<{t: number}> = ({t}) => {
  const cam = p6Cam(t); const fid = proj(cam, [TG.p6_fiddler[0], TG.p6_fiddler[1], TG.p6_fiddler[2]], AR_P, 0.36);
  const a = k.musicians - 0.25, fa = T.cut - 0.55;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{filter: `brightness(${0.96 + 0.06 * Math.sin(t * 23) * Math.sin(t * 7.3)})`}}><Scene cam={cam}><Layer plate="P6" ar={AR_P} amp={0.36} /></Scene></AbsoluteFill>
      <Ink text="musicians" x={450} y={640} size={135} rot={3} t={t} a={a} b={a + 0.85} fadeA={fa} fadeB={fa + 0.4} />
      <Arrow from={{x: 470, y: 790}} to={{x: fid.x + 20, y: fid.y - 50}} t={t} a={a + 0.8} b={a + 1.3} fadeA={fa} fadeB={fa + 0.4} bend={0.2} />
    </AbsoluteFill>
  );
};
const Shoes2: React.FC<{t: number}> = ({t}) => {
  let pulse = 0; for (const b of beats) { const d = t - b; if (d >= 0 && d < 0.35) pulse = Math.max(pulse, Math.exp(-d * 11) * Math.sin(Math.min(1, d / 0.05) * Math.PI / 2)); }
  const s = ease(seg(t, T.cut, T.parch + 0.7)); const cam = {d: mixc(0.86, 0.66, s) * (1 - 0.022 * pulse), x: 0.0, y: mixc(-0.06, -0.1, s)};
  return <AbsoluteFill style={{filter: `brightness(${1 + 0.1 * pulse}) saturate(1.1)`}}><Scene cam={cam}><Layer plate="P8" ar={AR_P} amp={0.3} /></Scene></AbsoluteFill>;
};
const Wagons2: React.FC<{t: number}> = ({t}) => {
  const s = ease(seg(t, T.wag0, T.dawn)); const cam = {d: mixc(0.88, 0.58, s), x: mixc(0.03, -0.035, s), y: mixc(-0.03, 0.03, s)}; const e = seg(t, k.september, k.over_end);
  return <AbsoluteFill style={{filter: `brightness(${lerp(0.9, 1.14, e)}) saturate(${lerp(0.9, 1.1, e)})`}}><Scene cam={cam}><Layer plate="P9" ar={AR_P} amp={0.42} /></Scene></AbsoluteFill>;
};
const Dawn2: React.FC<{t: number}> = ({t}) => {
  const s = ease(seg(t, T.dawn, T.dip)); const cam = {d: mixc(0.88, 0.5, s), x: mixc(-0.04, 0.0, s), y: mixc(0.03, -0.14, s)};
  return <AbsoluteFill style={{opacity: ease(seg(t, T.dawn, T.dawn + 0.5)), filter: `brightness(${lerp(1.02, 0.96, seg(t, T.dawn, T.dawn + 1.1))}) contrast(1.06)`}}><Scene cam={cam}><Layer plate="P10" ar={AR_P} amp={0.5} /></Scene><Fog t={t} a={0.3} /></AbsoluteFill>;
};
const Theory: React.FC<{t: number}> = ({t}) => {                                  // the crowd seen from above, pulling back; the words that explain it are written in
  const s = ease(seg(t, T.theory0, T.endIn)); const cam = {d: mixc(0.55, 0.9, s), x: mixc(0.0, 0.0, s), y: mixc(0.0, 0.05, s)};
  const w = (txt: string, at: number, y: number, x: number, ux: number) => (<>
    <Ink text={txt} x={x} y={y} size={150} rot={-3} t={t} a={at} b={at + 0.7} family={FELL} color="#f3e3c4" fadeA={k.sickness - 0.2} fadeB={k.sickness + 0.35} />
    <Underline x={ux} y={y + 150 * 1.22} w={txt.length * 78} t={t} a={at + 0.55} b={at + 1.05} fadeA={k.sickness - 0.2} fadeB={k.sickness + 0.35} />
  </>);
  return (
    <AbsoluteFill>
      <Scene cam={cam}><Layer plate="P5" ar={AR_P} amp={0.35} /></Scene>
      {w('FEAR', k.fear - 0.25, 300, 110, 118)}{w('FAMINE', k.famine - 0.25, 500, 170, 178)}{w('STRESS', k.stress - 0.25, 700, 130, 138)}
    </AbsoluteFill>
  );
};
const Ending: React.FC<{t: number}> = ({t}) => {
  const s = ease(seg(t, T.endIn, T.END - 0.2)); const cam = {d: mixc(0.68, 0.95, s), x: PX(0.5, AR_P), y: mixc(PY(0.53), PY(0.56), s)};
  return <AbsoluteFill style={{filter: `saturate(${lerp(1, 0.25, seg(t, T.endIn + 0.4, T.END - 0.5))}) brightness(${lerp(1, 0.78, seg(t, T.endIn + 0.4, T.END - 0.5))})`}}><Scene cam={cam}><Layer plate="P2" ar={AR_P} amp={0.42} /></Scene></AbsoluteFill>;
};

export const Dance3: React.FC = () => {
  const f = useCurrentFrame(); const t = f / 30;
  const redA = t < T.cut - 0.05 ? 0 : t < T.cut + 0.6 ? 0.34 * seg(t, T.cut - 0.05, T.cut + 0.6) : t < T.wag0 + 0.2 ? 0.34 : 0.34 * (1 - seg(t, T.wag0 + 0.2, T.wag0 + 1.7));
  const flash = t >= T.cut && t < T.cut + 0.14 ? 0.55 * (1 - (t - T.cut) / 0.14) : 0;
  const sl = ease(seg(t, T.whip0, T.whip1));
  // ink 1 (crowd -> council room): black ink floods, then recedes from the new picture
  const inkCov1 = t < T.ink1a ? 0 : t < (T.ink1a + T.ink1b) / 2 ? ease(seg(t, T.ink1a, (T.ink1a + T.ink1b) / 2)) : 1 - ease(seg(t, (T.ink1a + T.ink1b) / 2, T.ink1b));
  // ink 2 (the sickness spreads, then black, then recedes from the lone dancer)
  const spread = ease(seg(t, T.red0, T.endIn)); const inkCov2 = t < T.endIn ? spread : 1 - ease(seg(t, T.endIn, T.endIn + 1.1));
  const dip = clamp(1 - Math.abs(t - T.dip) / 0.28);
  const fadeOut = seg(t, T.END - 1.1, T.END - 0.1);
  const showP1 = t < T.swap + 0.4, showP2 = t >= T.swap - 0.15 && t < T.cloak + 1.3, showP3 = t >= T.cloak - 0.2 && t < (T.ink1a + T.ink1b) / 2 + 0.05;
  const showWin = t >= (T.ink1a + T.ink1b) / 2 - 0.05 && t < T.whip1 + 0.05;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {showP1 && <Street1 t={t} />}
      {showP2 && <Dancer2 t={t} />}
      {showP3 && <Crowd2 t={t} />}
      <Cloak t={t} a={T.cloak - 1.15} b={T.cloak + 1.15} />
      {showWin && <div style={{position: 'absolute', inset: 0, transform: `translateX(${-sl * DW * 0.45}px)`, filter: `blur(${sl * 26}px)`, opacity: 1 - sl * 0.2}}><WindowShot t={t} /></div>}
      {t >= T.whip0 && t < T.cut && <div style={{position: 'absolute', inset: 0, transform: `translateX(${(1 - sl) * DW * 0.7}px)`, filter: `blur(${(1 - sl) * 26}px)`}}><Guild2 t={t} /></div>}
      {t >= T.cut && t < T.parch + 0.8 && <Shoes2 t={t} />}
      <Parchment t={t} r0={T.parch} xa={k.banned - 0.1} xb={k.banned + 0.25} g0={T.wag0 + 0.05} />
      {t >= T.wag0 && t < T.dawn + 0.6 && <Wagons2 t={t} />}
      {t >= T.dawn && t < T.dip + 0.05 && <Dawn2 t={t} />}
      {t >= T.theory0 - 0.1 && t < T.endIn + 0.05 && <Theory t={t} />}
      {t >= T.endIn - 0.05 && <Ending t={t} />}
      <InkLayer cov={inkCov1} color="#0b0706" seed={11} />
      {t >= T.red0 && <InkLayer cov={inkCov2} color={t < T.endIn - 0.9 ? 'rgb(120,8,8)' : '#0a0607'} seed={23} alpha={t < T.endIn - 0.9 ? 0.78 : 1} />}
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 48%, rgba(0,0,0,${0.5 + 0.2 * seg(t, T.endIn, T.END)}) 100%)`}} />
      <AbsoluteFill style={{background: 'rgb(185,24,16)', opacity: redA, mixBlendMode: 'soft-light'}} />
      <AbsoluteFill style={{background: 'rgb(150,10,6)', opacity: redA * 0.4, mixBlendMode: 'multiply'}} />
      <AbsoluteFill style={{background: '#fff', opacity: flash}} />
      <AbsoluteFill style={{background: '#000', opacity: dip}} />
      <Caption t={t} />
      <AbsoluteFill style={{background: '#000', opacity: fadeOut}} />
    </AbsoluteFill>
  );
};
