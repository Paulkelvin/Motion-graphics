import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Caption, Ink, Cloak, Parchment, Fog, FELL, clamp, sine, out, seg, lerp} from './Dance';
import {Layer, Scene, PX, PY, mixc, D0, DW, DH, AR_P, AR_W} from './Dance2';
import {InkLayer, Underline, Arrow, proj, ease, accel} from './Dance3';
import K4 from '../../public/dance/K4.json';
import TG from '../../public/dance/targets.json';

// THE DANCING PLAGUE OF 1518, v4: the compulsion is in the story and in the pictures. Every time comes from the narration (public/dance/K4.json).
export const DANCE4_FRAMES = 1700;
const k = K4 as Record<string, number>;
const WIN = {x: PX(406 / 768, AR_P), y: PY(553 / 1376)};
const T = {
  dive0: k.strasbourg_end - 0.5, swap: k.woman + 0.28, cloak: k.stop_end - 0.1,
  dive2a: k.bodies - 2.0, swap2: k.taken - 0.85,                                  // crowd -> trance (dive)
  tilt0: k.chroniclers - 0.25, tilt1: k.chroniclers + 0.35,                       // trance -> feet (tilt whip)
  inkA: k.begged + 1.2, inkP: k.doctors - 0.2, inkB: k.doctors + 0.45,            // feet -> doctors (ink)
  pass0: k.dancing - 0.2, pass1: k.hired + 0.2, whip0: k.hired + 0.15, whip1: k.musicians - 0.05,
  parch: k.soon + 0.3, wag0: k.dancers - 0.15, shr0: k.shrine_end - 0.2, shr1: k.red + 0.15, dawn: k.over - 1.1,
  dip: k.what - 0.25, theory0: k.what + 0.1, fam0: k.fear - 0.3, red0: k.sickness - 0.8, endIn: k.sickness_end + 0.0, END: 56.67,
};
const beats = (() => { const b: number[] = []; let t = k.bled - 0.1, iv = 0.8; while (t < T.inkP) { b.push(t); iv *= 0.95; t += iv; } return b; })();
const pt = (px: number, py: number, pw = 768, ph = 1376) => ({x: PX(px / pw, pw / ph), y: PY(py / ph)});

const p1Cam = (t: number) => { const a = ease(seg(t, 0, 3.3)), b = accel(seg(t, T.dive0, T.swap + 0.1)); return {d: mixc(mixc(0.86, 0.66, a), 0.43, b), x: mixc(mixc(PX(0.27, AR_W), PX(0.70, AR_W), a), PX(0.836, AR_W), b), y: mixc(mixc(0.0, -0.02, a), PY(0.52), b)}; };
const p2Cam = (t: number) => { const s = ease(seg(t, T.swap - 0.1, k.stop_end + 1.0)); return {d: mixc(0.9, 0.68, s), x: mixc(0.045, 0.02, s), y: mixc(-0.1, -0.07, s)}; };
const p3Cam = (t: number) => { const s = ease(seg(t, T.cloak - 0.15, T.dive2a)), b = accel(seg(t, T.dive2a, T.swap2 + 0.1)); return {d: mixc(mixc(0.9, 0.62, s), 0.4, b), x: mixc(mixc(PX(0.22, AR_W), PX(0.62, AR_W), s), PX(0.62, AR_W), b), y: mixc(mixc(0.0, -0.03, s), PY(0.6), b)}; };
const p11Cam = (t: number) => { const s = ease(seg(t, T.swap2, T.tilt1)); return {d: mixc(0.9, 0.58, s), x: mixc(0.02, PX(0.54, AR_P), s), y: mixc(0.0, PY(0.45), s)}; };
const p12Cam = (t: number, pulse = 0) => { const s = ease(seg(t, T.tilt0, T.inkP)); return {d: mixc(0.86, 0.66, s) * (1 - 0.022 * pulse), x: mixc(0.03, -0.02, s), y: mixc(PY(0.82), PY(0.5), s)}; };
const p4Cam = (t: number) => {
  const a = ease(seg(t, T.inkP, T.pass0)), b = ease(seg(t, T.pass0, T.pass1)); const d = t < T.pass0 ? mixc(0.88, 0.52, a) : mixc(0.52, -0.12, Math.pow(b, 1.15)) - 0.06 * seg(t, T.pass1, T.whip1);
  const m = ease(seg(t, T.inkP + 0.2, T.pass0 + 0.8)); return {d, x: mixc(0.0, WIN.x, m), y: mixc(0.03, WIN.y, m)};
};
const p6Cam = (t: number) => { const s = ease(seg(t, T.whip0, T.parch)); return {d: mixc(0.88, 0.56, s), x: mixc(0.02, -0.02, s), y: mixc(0.0, 0.03, s)}; };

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
  const head = proj(cam, [TG.p2_head[0], TG.p2_head[1], TG.p2_head[2]], AR_P, 0.42); const a = k.troffea - 0.5, fa = k.could - 0.15;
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
      <Ink text="30+" x={86} y={250} size={230} rot={-4} t={t} a={k.thirty - 0.3} b={k.thirty + 0.25} fadeA={k.weeks - 0.3} fadeB={k.weeks + 0.1} />
      <Ink text="100s?" x={86} y={430} size={230} rot={-4} t={t} a={k.hundreds - 0.3} b={k.hundreds + 0.55} fadeA={T.dive2a} fadeB={T.dive2a + 0.45} />
      <Underline x={96} y={430 + 230 * 1.12} w={560} t={t} a={k.hundreds + 0.5} b={k.hundreds + 0.95} fadeA={T.dive2a} fadeB={T.dive2a + 0.4} wave={12} />
    </AbsoluteFill>
  );
};
const Trance: React.FC<{t: number}> = ({t}) => {
  const cam = p11Cam(t); const wob = Math.sin(t * 2.4) * 0.006;
  return <AbsoluteFill style={{filter: `saturate(${lerp(1, 0.78, seg(t, T.swap2, T.tilt0))}) contrast(1.05)`}}><Scene cam={{...cam, x: cam.x + wob}}><Layer plate="P11" ar={AR_P} amp={0.4} /></Scene></AbsoluteFill>;
};
const Feet: React.FC<{t: number}> = ({t}) => {
  let pulse = 0; for (const b of beats) { const d = t - b; if (d >= 0 && d < 0.35) pulse = Math.max(pulse, Math.exp(-d * 11) * Math.sin(Math.min(1, d / 0.05) * Math.PI / 2)); }
  return <AbsoluteFill style={{filter: `brightness(${1 + 0.1 * pulse}) saturate(1.12)`}}><Scene cam={p12Cam(t, pulse)}><Layer plate="P12" ar={AR_P} amp={0.4} /></Scene></AbsoluteFill>;
};
const WindowShot: React.FC<{t: number}> = ({t}) => {
  const cam = p4Cam(t); const sharp = ease(seg(t, T.inkP, T.inkP + 0.9));
  const l = proj(cam, [TG.p4_left[0], TG.p4_left[1], TG.p4_left[2]], AR_P, 0.38); const a = k.doctors + 0.25, fa = k.dancing + 0.4;
  return (
    <AbsoluteFill>
      <Scene cam={cam}>
        <Layer plate="P4" ar={AR_P} amp={0.38} alpha="dance/P4_alpha.png" />
        <Layer plate="P5b" ar={AR_P} amp={0.0} pos={[WIN.x, WIN.y, -0.56]} size={0.7} order={-2} depthWrite={false} />
        <Layer plate="P5" ar={AR_P} amp={0.32} pos={[WIN.x, WIN.y, -0.5]} size={0.62} opacity={sharp} order={-1} />
      </Scene>
      <Ink text="the doctors" x={90} y={250} size={140} rot={-4} t={t} a={a} b={a + 0.85} fadeA={fa} fadeB={fa + 0.45} />
      <Arrow from={{x: 300, y: 420}} to={{x: l.x, y: l.y - 90}} t={t} a={a + 0.8} b={a + 1.3} fadeA={fa} fadeB={fa + 0.45} bend={0.22} />
      <div style={{position: 'absolute', left: lerp(-600, 1500, seg(t, T.pass0 + 0.5, T.pass0 + 1.25)), top: -100, width: 260, height: DH + 200, background: 'linear-gradient(90deg, rgba(255,225,160,0), rgba(255,240,200,0.65), rgba(255,255,255,0.8), rgba(255,240,200,0.65), rgba(255,225,160,0))', transform: 'rotate(16deg)', mixBlendMode: 'screen', opacity: clamp(1 - Math.abs(t - (T.pass0 + 0.9)) / 0.6) * 0.8, filter: 'blur(14px)'}} />
    </AbsoluteFill>
  );
};
const Guild2: React.FC<{t: number}> = ({t}) => {
  const cam = p6Cam(t); const fid = proj(cam, [TG.p6_fiddler[0], TG.p6_fiddler[1], TG.p6_fiddler[2]], AR_P, 0.36); const a = k.musicians - 0.1, fa = k.worse - 0.4;
  const dark = 1 - 0.18 * seg(t, k.but, k.worse_end);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{filter: `brightness(${(0.96 + 0.06 * Math.sin(t * 23) * Math.sin(t * 7.3)) * dark})`}}><Scene cam={cam}><Layer plate="P6" ar={AR_P} amp={0.36} /></Scene></AbsoluteFill>
      <Ink text="musicians" x={450} y={640} size={135} rot={3} t={t} a={a} b={a + 0.85} fadeA={fa} fadeB={fa + 0.4} />
      <Arrow from={{x: 470, y: 790}} to={{x: fid.x + 20, y: fid.y - 50}} t={t} a={a + 0.8} b={a + 1.3} fadeA={fa} fadeB={fa + 0.4} bend={0.2} />
    </AbsoluteFill>
  );
};
const Wagons2: React.FC<{t: number}> = ({t}) => {
  const s = ease(seg(t, T.wag0, T.shr1)); const cam = {d: mixc(0.88, 0.62, s), x: mixc(0.03, -0.035, s), y: mixc(-0.03, 0.03, s)};
  return <AbsoluteFill style={{filter: 'saturate(0.95)'}}><Scene cam={cam}><Layer plate="P9" ar={AR_P} amp={0.42} /></Scene></AbsoluteFill>;
};
const Shrine: React.FC<{t: number}> = ({t}) => {
  const s = ease(seg(t, T.shr0, k.shoes_end + 0.4)); const cam = {d: mixc(0.9, 0.56, s), x: mixc(0.0, PX(0.36, AR_P), s), y: mixc(0.0, PY(0.74), s)};
  const pu = Math.exp(-Math.max(0, t - k.red) * 3.5) * seg(t, k.red - 0.1, k.red + 0.05);
  return <AbsoluteFill style={{filter: `saturate(${1 + 0.45 * pu}) brightness(${1 + 0.12 * pu})`}}><Scene cam={cam}><Layer plate="P13" ar={AR_P} amp={0.36} /></Scene></AbsoluteFill>;
};
const Dawn2: React.FC<{t: number}> = ({t}) => {
  const s = ease(seg(t, T.dawn, T.dip)); const sh = pt(245, 1226);
  const cam = {d: mixc(0.88, 0.5, s), x: mixc(-0.04, sh.x * 0.6, s), y: mixc(0.03, sh.y * 0.7 - 0.05, s)};
  return <AbsoluteFill><Scene cam={cam}><Layer plate="P10" ar={AR_P} amp={0.5} /></Scene><Fog t={t} a={0.3} /></AbsoluteFill>;
};
const Crowd5: React.FC<{t: number}> = ({t}) => { const s = ease(seg(t, T.theory0, T.fam0 + 0.5)); return <AbsoluteFill><Scene cam={{d: mixc(0.55, 0.9, s), x: 0, y: mixc(0, 0.05, s)}}><Layer plate="P5" ar={AR_P} amp={0.35} /></Scene></AbsoluteFill>; };
const Famine: React.FC<{t: number}> = ({t}) => {
  const s = ease(seg(t, T.fam0, T.endIn)); const cam = {d: mixc(0.9, 0.6, s), x: mixc(0.0, PX(0.6, AR_P), s), y: mixc(0.0, PY(0.55), s)};
  const loaf = proj(cam, [170, 1090, 0.639], AR_P, 0.4);
  const w = (txt: string, at: number, y: number, x: number) => (<>
    <Ink text={txt} x={x} y={y} size={150} rot={-3} t={t} a={at} b={at + 0.7} family={FELL} color="#f3e3c4" fadeA={k.sickness - 0.1} fadeB={k.sickness + 0.35} />
    <Underline x={x + 8} y={y + 150 * 1.22} w={txt.length * 78} t={t} a={at + 0.55} b={at + 1.05} fadeA={k.sickness - 0.1} fadeB={k.sickness + 0.35} />
  </>);
  return (
    <AbsoluteFill>
      <Scene cam={cam}><Layer plate="P14" ar={AR_P} amp={0.4} /></Scene>
      {w('FEAR', k.fear - 0.25, 280, 110)}{w('FAMINE', k.famine - 0.25, 480, 170)}{w('STRESS', k.stress - 0.25, 680, 130)}
      <Arrow from={{x: 520, y: 640}} to={{x: loaf.x, y: loaf.y - 60}} t={t} a={k.famine + 0.5} b={k.famine + 1.0} fadeA={k.sickness - 0.1} fadeB={k.sickness + 0.35} bend={0.25} />
    </AbsoluteFill>
  );
};
const Ending: React.FC<{t: number}> = ({t}) => {
  const s = ease(seg(t, T.endIn, T.END - 0.2)); const cam = {d: mixc(0.68, 0.95, s), x: PX(0.5, AR_P), y: mixc(PY(0.53), PY(0.56), s)};
  return <AbsoluteFill style={{filter: `saturate(${lerp(1, 0.25, seg(t, T.endIn + 0.4, T.END - 0.5))}) brightness(${lerp(1, 0.78, seg(t, T.endIn + 0.4, T.END - 0.5))})`}}><Scene cam={cam}><Layer plate="P2" ar={AR_P} amp={0.42} /></Scene></AbsoluteFill>;
};
const win = (t: number, a: number, b: number, fi = 0.5, fo = 0.5) => ease(seg(t, a, a + fi)) * (1 - ease(seg(t, b - fo, b)));

export const Dance4: React.FC = () => {
  const f = useCurrentFrame(); const t = f / 30;
  const redA = (() => { const a = seg(t, k.bled - 0.4, k.bled + 0.5), b = 1 - seg(t, T.inkP, T.inkP + 1.2); return 0.34 * Math.min(a, b); })();
  const sl = ease(seg(t, T.whip0, T.whip1)); const tl = ease(seg(t, T.tilt0, T.tilt1));
  const inkCov1 = t < T.inkA ? 0 : t < T.inkP ? ease(seg(t, T.inkA, T.inkP)) : 1 - ease(seg(t, T.inkP, T.inkB));
  const spread = ease(seg(t, T.red0, T.endIn - 0.1)); const inkCov2 = t < T.endIn ? spread : 1 - ease(seg(t, T.endIn, T.endIn + 1.1));
  const dip = clamp(1 - Math.abs(t - T.dip) / 0.28); const fadeOut = seg(t, T.END - 1.1, T.END - 0.1);
  const showP1 = t < T.swap + 0.4, showP2 = t >= T.swap - 0.15 && t < T.cloak + 1.3, showP3 = t >= T.cloak - 0.2 && t < T.swap2 + 0.3;
  const showTr = t >= T.swap2 - 0.1 && t < T.tilt1 + 0.1, showFeet = t >= T.tilt0 && t < T.inkP + 0.05;
  const showWin = t >= T.inkP - 0.05 && t < T.whip1 + 0.05;
  const shrO = win(t, T.shr0, T.dawn + 0.6, 0.55, 0.6), dawnO = ease(seg(t, T.dawn, T.dawn + 0.7));
  const famO = ease(seg(t, T.fam0 - 0.1, T.fam0 + 0.5));
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {showP1 && <Street1 t={t} />}
      {showP2 && <Dancer2 t={t} />}
      {showP3 && <Crowd2 t={t} />}
      <Cloak t={t} a={T.cloak - 1.15} b={T.cloak + 1.15} />
      {showTr && <div style={{position: 'absolute', inset: 0, transform: `translateY(${-tl * DH * 0.55}px)`, filter: `blur(${tl * 30}px)`}}><Trance t={t} /></div>}
      {showFeet && <div style={{position: 'absolute', inset: 0, transform: `translateY(${(1 - tl) * DH * 0.7}px)`, filter: `blur(${(1 - tl) * 30}px)`}}><Feet t={t} /></div>}
      {showWin && <div style={{position: 'absolute', inset: 0, transform: `translateX(${-sl * DW * 0.45}px)`, filter: `blur(${sl * 26}px)`, opacity: 1 - sl * 0.2}}><WindowShot t={t} /></div>}
      {t >= T.whip0 && t < T.wag0 + 0.1 && <div style={{position: 'absolute', inset: 0, transform: `translateX(${(1 - sl) * DW * 0.7}px)`, filter: `blur(${(1 - sl) * 26}px)`}}><Guild2 t={t} /></div>}
      <Parchment t={t} r0={T.parch} xa={k.banned - 0.1} xb={k.banned + 0.25} g0={T.wag0 + 0.05} />
      {t >= T.wag0 && t < T.shr0 + 0.7 && <Wagons2 t={t} />}
      {t >= T.shr0 && t < T.dawn + 0.7 && <div style={{position: 'absolute', inset: 0, opacity: shrO}}><Shrine t={t} /></div>}
      {t >= T.dawn && t < T.dip + 0.05 && <div style={{position: 'absolute', inset: 0, opacity: dawnO}}><Dawn2 t={t} /></div>}
      {t >= T.theory0 - 0.1 && t < T.fam0 + 0.6 && <Crowd5 t={t} />}
      {t >= T.fam0 - 0.1 && t < T.endIn + 0.05 && <div style={{position: 'absolute', inset: 0, opacity: famO}}><Famine t={t} /></div>}
      {t >= T.endIn - 0.05 && <Ending t={t} />}
      <InkLayer cov={inkCov1} color="#0b0706" seed={11} />
      {t >= T.red0 && <InkLayer cov={inkCov2} color={t < T.endIn - 0.9 ? 'rgb(120,8,8)' : '#0a0607'} seed={23} alpha={t < T.endIn - 0.9 ? 0.78 : 1} />}
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 48%, rgba(0,0,0,${0.5 + 0.2 * seg(t, T.endIn, T.END)}) 100%)`}} />
      <AbsoluteFill style={{background: 'rgb(185,24,16)', opacity: redA, mixBlendMode: 'soft-light'}} />
      <AbsoluteFill style={{background: 'rgb(150,10,6)', opacity: redA * 0.4, mixBlendMode: 'multiply'}} />
      <AbsoluteFill style={{background: '#000', opacity: dip}} />
      <Caption t={t} />
      <AbsoluteFill style={{background: '#000', opacity: fadeOut}} />
    </AbsoluteFill>
  );
};
