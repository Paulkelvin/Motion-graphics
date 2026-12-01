import React from 'react';
import {AbsoluteFill, Easing, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';
import timing from '../../public/mh370/timing.json';
import {W, H, PW, PH, MONO, cam, lin, Plate, Cell, Route} from './Chunk1';

// Chunk 1, version 3: calm, designed, and built around "a picture coming out of a picture" (the study's container dives).
// Every change is either a portal (the next picture opens out of an object in the current one), a gentle fade, a radar sweep or a hard cut that the story asks for.
export const C1C_FRAMES = 600;
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const io = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.65, 0, 0.35, 1)});   // soft in-out
const mix = (a: number, b: number, t: number) => a + (b - a) * t;
const bez = (p: number[][], t: number) => { const u = 1 - t; const k = [u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t]; return [0, 1].map((a) => k[0] * p[0][a] + k[1] * p[1][a] + k[2] * p[2][a] + k[3] * p[3][a]); };
const sx = (x: number) => x * 0.9375, sy = (y: number) => y * 0.9375 - 5;                // plate -> screen

type Portal = {x: number; y: number; w: number; h: number; round?: boolean};
type Tr = {type: 'hard' | 'fade' | 'sweep' | 'portal'; T: number; portal?: Portal};

// ---------------------------------------------------------------- shot wrapper: portal-in / fade / sweep, and the dive on the shot underneath
const Shot: React.FC<{from: number; tr: Tr; next?: {from: number; tr: Tr}; children: React.ReactNode}> = ({from, tr, next, children}) => {
  const g = useCurrentFrame() + from, f = g - from;
  let outerClip: string | undefined, innerT = '', opacity = 1, mask: string | undefined, glow: React.ReactNode = null, oT = '', oOrigin = '50% 50%', oBlur = '';
  if (f < tr.T) {
    const p = io(f, 0, tr.T);
    if (tr.type === 'fade') opacity = p;
    if (tr.type === 'sweep') { const a = 360 * lin(f, 0, tr.T); mask = `conic-gradient(from 0deg at 50% 50%, #000 0deg, #000 ${a}deg, transparent ${a + 0.01}deg)`; }
    if (tr.type === 'portal' && tr.portal) {
      const r = tr.portal, c0 = [r.x + r.w / 2, r.y + r.h / 2];
      const cx = mix(c0[0], W / 2, p), cy = mix(c0[1], H / 2, p), k = mix(r.w / W, 1, p);
      innerT = `translate(${cx - W / 2}px, ${cy - H / 2}px) scale(${k})`;
      if (r.round) { const rad = mix(r.w / 2, 780, p * p); outerClip = `circle(${rad}px at ${cx}px ${cy}px)`; }
      else { const w = mix(r.w, W + 4, p), h = mix(r.h, H + 4, p); outerClip = `inset(${cy - h / 2}px ${W - (cx + w / 2)}px ${H - (cy + h / 2)}px ${cx - w / 2}px round ${mix(6, 0, p)}px)`; }
      glow = f < tr.T - 2 ? <div style={{position: 'absolute', left: cx - (r.round ? mix(r.w / 2, 780, p * p) : mix(r.w, W, p) / 2), top: cy - (r.round ? mix(r.w / 2, 780, p * p) : mix(r.h, H, p) / 2), width: r.round ? 2 * mix(r.w / 2, 780, p * p) : mix(r.w, W, p), height: r.round ? 2 * mix(r.w / 2, 780, p * p) : mix(r.h, H, p), borderRadius: r.round ? '50%' : 6, boxShadow: '0 0 0 2px rgba(190,255,225,0.55), 0 0 40px 6px rgba(140,255,200,0.35)', opacity: 1 - p * 0.6}} /> : null;
    }
  }
  if (next && g >= next.from && next.tr.T > 0 && next.tr.type === 'portal' && next.tr.portal) {          // the old picture dives toward the object the next one opens from
    const q = io(g - next.from, 0, next.tr.T), r = next.tr.portal;
    oOrigin = `${r.x + r.w / 2}px ${r.y + r.h / 2}px`; oT = `scale(${1 + 0.9 * q})`; oBlur = `blur(${q * 3}px)`;
  }
  return (
    <AbsoluteFill style={{clipPath: outerClip, opacity, WebkitMaskImage: mask, maskImage: mask}}>
      <AbsoluteFill style={{transform: (innerT + ' ' + oT).trim() || undefined, transformOrigin: oT ? oOrigin : undefined, filter: oBlur || undefined}}>{children}</AbsoluteFill>
      {glow}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- captions
const Caption: React.FC = () => {
  const frame = useCurrentFrame();
  const all = timing.beats.flatMap((b: any) => b.words);
  let cur: any = null;
  for (let i = 0; i < all.length; i++) { const nxt = all[i + 1]; const endF = nxt && nxt.start - all[i].start < 30 ? nxt.start : all[i].start + 36; if (frame >= all[i].start && frame < endF) cur = all[i]; }
  if (!cur) return null;
  const pop = spring({frame: frame - cur.start, fps: 30, config: {damping: 16, stiffness: 200, mass: 0.6}});
  return (
    <div style={{position: 'absolute', left: 0, width: W, top: H * 0.71, display: 'flex', justifyContent: 'center', transform: `translateY(-50%) scale(${0.92 + 0.08 * pop})`}}>
      <div style={{fontFamily: MONO, fontSize: 41, color: '#fff', background: 'rgba(0,0,0,0.55)', padding: '4px 16px', borderRadius: 8, letterSpacing: 0.5}}>{cur.word}</div>
    </div>
  );
};

// ---------------------------------------------------------------- 1. split-flap board (rows sized to the panel; tight letter gaps; clear space between the rows)
const L = 176, T = 246, BW = 416, BH = 250;                                           // panel in plate coordinates
const Flipboard: React.FC = () => {
  const f = useCurrentFrame();
  const row = (text: string, start: number, charset: string, y: number, cw: number, ch: number, seed: number, flips: number, gap: number) => {
    const total = text.length * cw + (text.length - 1) * gap;
    return (<div style={{position: 'absolute', left: L + (BW - total) / 2, top: y, display: 'flex'}}>
      {text.split('').map((c, i) => <Cell key={i} target={c} start={start + i * 2} charset={charset} flips={flips + (i % 2)} w={cw} h={ch} seed={seed + i * 7} frame={f} gap={i === text.length - 1 ? 0 : gap} />)}
    </div>);
  };
  return (<>
    <div style={{position: 'absolute', left: L - 6, top: T - 6, width: BW + 12, height: BH + 12, background: '#050403', border: '3px solid #2a241a', boxShadow: '0 0 40px #000a, 0 0 70px #ffb85a22'}} />
    {row('239', 1, '0123456789', T + 14, 86, 110, 3, 4, 8)}
    {row('BEIJING', 4, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', T + 14 + 110 + 26, 48, 68, 11, 3, 4)}
  </>);
};

// ---------------------------------------------------------------- 2. 239 dots -> one dot -> the route that stops short
const ARC = [[90, 690], [230, 500], [430, 330], [630, 190]];                           // Kuala Lumpur (low left) -> Beijing (upper right)
const DotsRoute: React.FC = () => {
  const f = useCurrentFrame();
  const dots = [...Array(239)].map((_, i) => { const c = i % 12, r = Math.floor(i / 12); return {c, r, x: 360 + (c - 5.5) * 48, y: 520 + (r - 9.5) * 48, h: ((i * 2654435761) % 1000) / 1000}; });
  const KL = ARC[0];
  const arcDraw = io(f, 43, 76);
  const travel = 0.62 * io(f, 47, 84);                                                  // reaches 0.62 at 'It' (f82)
  const extra = f > 82 ? 0.08 * io(f, 82, 92) : 0;
  const t = travel + extra, dot = bez(ARC, t);
  const stopped = f >= 92, fadeOut = f < 101 ? 1 : Math.max(0, 1 - (f - 101) / 16) * (Math.floor((f - 101) / 3) % 2 ? 1 : 0.4);
  const pts = [...Array(61)].map((_, i) => bez(ARC, i / 60)); const d = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ');
  const end = ARC[3];
  return (
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 42%, #0e2a34 0%, #06141b 60%, #030a0f 100%)'}}>
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: 0.22}}>
        {[...Array(9)].map((_, i) => <ellipse key={i} cx={360} cy={700} rx={140 + i * 70} ry={60 + i * 40} fill="none" stroke="#6fb8a2" strokeWidth={1} transform={`rotate(-18 360 700)`} />)}
      </svg>
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        {dots.map((o, i) => {
          const appear = io(f, o.h * 10, o.h * 10 + 12) * (1 - 0); const go = io(f, 30 + o.h * 8, 46 + o.h * 8);
          const x = mix(o.x, KL[0], go), y = mix(o.y, KL[1], go), op = appear * (1 - go) * 0.95;
          return op > 0.01 ? <circle key={i} cx={x} cy={y} r={mix(8, 4, go)} fill="#e8f6ee" opacity={op} /> : null;
        })}
        <path d={d} fill="none" stroke="rgba(235,245,240,0.85)" strokeWidth={5} strokeLinecap="round" pathLength={1} style={{strokeDasharray: '0.005 0.02', clipPath: `inset(0 ${100 - arcDraw * 100}% 0 0)`}} />
        <circle cx={KL[0]} cy={KL[1]} r={11} fill="#d8ffe6" opacity={f > 40 ? 1 : 0} />
        <circle cx={end[0]} cy={end[1]} r={16} fill="none" stroke="#d8ffe6" strokeWidth={3} opacity={arcDraw > 0.98 ? 1 : 0} />
        {f >= 44 && <circle cx={dot[0]} cy={dot[1]} r={15} fill="#ffd68a" opacity={fadeOut} style={{filter: 'drop-shadow(0 0 14px rgba(255,200,110,0.95))'}} />}
        {stopped && <circle cx={dot[0]} cy={dot[1]} r={15 + 80 * (((f - 92) % 26) / 26)} fill="none" stroke="#ffd68a" strokeWidth={3} opacity={0.9 * (1 - ((f - 92) % 26) / 26) * (f < 118 ? 1 : 0)} />}
      </svg>
      <div style={{position: 'absolute', left: 40, top: KL[1] + 26, fontFamily: MONO, fontSize: 46, color: '#d8ffe6', opacity: io(f, 41, 49), transform: `translateX(${(1 - io(f, 41, 53)) * -50}px)`}}>KUALA LUMPUR</div>
      <div style={{position: 'absolute', right: 40, top: end[1] - 90, fontFamily: MONO, fontSize: 46, color: '#d8ffe6', opacity: io(f, 52, 60), transform: `translateX(${(1 - io(f, 52, 64)) * 50}px)`}}>BEIJING</div>
    </AbsoluteFill>);
};

// ---------------------------------------------------------------- clock
const ClockHand: React.FC = () => {
  const f = useCurrentFrame();
  return <div style={{position: 'absolute', left: 265, top: 330, width: 0, height: 0}}>
    <div style={{position: 'absolute', left: -2, top: -150, width: 4, height: 175, background: '#e2263a', transformOrigin: '2px 150px', transform: `rotate(${(f * 360) / 60}deg)`, boxShadow: '0 0 8px rgba(226,38,58,0.7)'}} />
    <div style={{position: 'absolute', left: -9, top: -9, width: 18, height: 18, borderRadius: 9, background: '#e2263a'}} />
  </div>;
};
// ---------------------------------------------------------------- date in split-flaps, on the control-room shot
const DateFlap: React.FC = () => {
  const f = useCurrentFrame(); const txt = '8 MARCH 2014'; const cw = 46, ch = 70, gap = 4, sp = 26;
  const total = txt.split('').reduce((a, c) => a + (c === ' ' ? sp : cw + gap), 0) - gap;
  return (
    <div style={{position: 'absolute', left: (W - total) / 2, top: 96, display: 'flex', filter: 'drop-shadow(0 6px 14px rgba(0,0,0,0.6))'}}>
      {txt.split('').map((c, i) => c === ' ' ? <div key={i} style={{width: sp}} /> : <Cell key={i} target={c} start={i} charset={'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'} flips={2 + (i % 2)} w={cw} h={ch} seed={21 + i * 5} frame={f} gap={gap} />)}
    </div>);
};

// ---------------------------------------------------------------- the digital radar (flat, vector, no bezel)
const CX = 360, CY = 560, R = 300;
const PLAN = [[170, 900], [260, 700], [420, 420], [540, 250]];                         // planned route (straight-ish)
type Mode = 'civil' | 'mil' | 'dead';
const Scope: React.FC<{mode: Mode; f: number; lostAt?: number}> = ({mode, f, lostAt = 9999}) => {
  const c = mode === 'mil' ? {a: '255,176,80', b: '255,214,150', bg0: '#1c1006', bg1: '#0a0603'} : {a: '120,255,176', b: '200,255,225', bg0: '#04140e', bg1: '#02070a'};
  const sweepA = mode === 'dead' ? 200 : (f * 5) % 360;
  const pl = [...Array(41)].map((_, i) => bez(PLAN, i / 40)); const pd = pl.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ');
  // civilian / dead: the target follows the planned route; military: it leaves it and keeps going
  const MIL = [[400, 470], [330, 400], [250, 330], [190, 250]];                       // red track that departs from the route
  const tc = mode === 'mil' ? 0 : clamp01(0.15 + 0.011 * Math.min(f, lostAt));
  const tp = bez(PLAN, tc);
  const mt = io(f, 6, 84), mp = bez([[400, 470], [300, 430], [210, 330], [150, 190]], mt);
  const blip = mode === 'mil' ? mp : tp;
  const alive = mode === 'mil' ? 1 : f < lostAt ? 1 : Math.max(0, 1 - (f - lostAt) / 12);
  const ticks = [...Array(72)].map((_, i) => { const a = (i * 5 * Math.PI) / 180, len = i % 6 === 0 ? 20 : 9; return <line key={i} x1={CX + Math.sin(a) * (R)} y1={CY - Math.cos(a) * R} x2={CX + Math.sin(a) * (R + len)} y2={CY - Math.cos(a) * (R + len)} stroke={`rgba(${c.a},0.55)`} strokeWidth={i % 6 === 0 ? 2.5 : 1.5} />; });
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 44%, ${c.bg0} 0%, ${c.bg1} 75%)`}}>
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        {[...Array(13)].map((_, i) => <line key={'g' + i} x1={0} x2={W} y1={i * 100} y2={i * 100} stroke={`rgba(${c.a},0.06)`} strokeWidth={1} />)}
        {[...Array(8)].map((_, i) => <line key={'v' + i} y1={0} y2={H} x1={i * 100} x2={i * 100} stroke={`rgba(${c.a},0.06)`} strokeWidth={1} />)}
        {[0.25, 0.5, 0.75, 1].map((k) => <circle key={k} cx={CX} cy={CY} r={R * k} fill="none" stroke={`rgba(${c.a},${k === 1 ? 0.7 : 0.28})`} strokeWidth={k === 1 ? 3 : 1.5} />)}
        <line x1={CX - R} x2={CX + R} y1={CY} y2={CY} stroke={`rgba(${c.a},0.28)`} strokeWidth={1.5} /><line y1={CY - R} y2={CY + R} x1={CX} x2={CX} stroke={`rgba(${c.a},0.28)`} strokeWidth={1.5} />
        {ticks}
        <path d={pd} fill="none" stroke="rgba(235,245,240,0.6)" strokeWidth={3} strokeDasharray="4 12" strokeLinecap="round" />
        {mode === 'mil' && <path d={`M ${MIL[0][0]} ${MIL[0][1]} C 300 430, 210 330, 150 190`} fill="none" stroke="#e2263a" strokeWidth={5} strokeLinecap="round" pathLength={1} style={{strokeDasharray: '0.012 0.016', clipPath: 'none'}} strokeDashoffset={0} opacity={io(f, 6, 14)} />}
      </svg>
      <div style={{position: 'absolute', left: CX - R, top: CY - R, width: 2 * R, height: 2 * R, borderRadius: '50%', overflow: 'hidden'}}>
        <div style={{position: 'absolute', inset: 0, background: `conic-gradient(from ${sweepA}deg at 50% 50%, rgba(${c.a},0) 0deg, rgba(${c.a},0) 235deg, rgba(${c.a},0.22) 330deg, rgba(${c.b},0.75) 360deg)`}} />
      </div>
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        {mode === 'mil' && [0, 1, 2, 3, 4, 5, 6].map((i) => { const q = bez([[400, 470], [300, 430], [210, 330], [150, 190]], Math.max(0, mt - i * 0.06)); return <circle key={i} cx={q[0]} cy={q[1]} r={8 - i} fill={`rgba(${c.b},${0.55 - i * 0.07})`} />; })}
        {alive > 0.02 && mode !== 'dead' && <circle cx={blip[0]} cy={blip[1]} r={13} fill={`rgb(${c.b})`} opacity={alive} style={{filter: `drop-shadow(0 0 14px rgba(${c.a},0.95))`}} />}
        {mode === 'dead' && <circle cx={tp[0]} cy={tp[1]} r={13 + 5 * Math.sin(f * 0.25)} fill="none" stroke={`rgba(${c.a},0.7)`} strokeWidth={2.5} strokeDasharray="4 5" />}
      </svg>
      {alive > 0.02 && mode !== 'dead' && <div style={{position: 'absolute', left: blip[0] + 22, top: blip[1] - 56, fontFamily: MONO, fontSize: 36, color: `rgb(${c.b})`, border: `3px solid rgba(${c.b},0.9)`, background: 'rgba(0,0,0,0.5)', padding: '2px 14px', opacity: alive}}>MH370</div>}
    </AbsoluteFill>);
};
const SignalChip: React.FC<{t0: number; lostAt: number}> = ({t0, lostAt}) => {
  const f = useCurrentFrame(); const pop = spring({frame: f - t0, fps: 30, config: {damping: 14, stiffness: 160, mass: 0.7}});
  const bars = [0, 1, 2, 3, 4].map((i) => { const alive = f < lostAt - (4 - i) * 2; const pulse = 0.6 + 0.4 * Math.abs(Math.sin((f - t0) * 0.35 + i)); return alive ? pulse : 0.1; });
  return (
    <div style={{position: 'absolute', left: 36, top: 1010, transform: `scale(${pop})`, transformOrigin: '0 100%', opacity: f >= t0 ? 1 : 0, fontFamily: MONO, color: '#d8ffe6', border: '3px solid #d8ffe6', background: 'rgba(0,25,10,0.75)', padding: '10px 18px'}}>
      <div style={{fontSize: 36, letterSpacing: 2}}>TRANSPONDER</div>
      <div style={{display: 'flex', gap: 8, alignItems: 'flex-end', height: 56, marginTop: 8}}>{bars.map((b, i) => <div key={i} style={{width: 20, height: 12 + i * 10, background: '#9dffc4', opacity: b}} />)}</div>
    </div>);
};
const Label: React.FC<{text: string; color: string; at: number}> = ({text, color, at}) => {
  const f = useCurrentFrame(); const p = io(f, at, at + 10);
  return <div style={{position: 'absolute', left: 36, top: 90, fontFamily: MONO, fontSize: 52, letterSpacing: 3, color, border: `3px solid ${color}`, padding: '4px 22px', background: 'rgba(0,0,0,0.5)', opacity: p, transform: `translateY(${(1 - p) * -18}px)`}}>{text}</div>;
};
const NoData: React.FC<{at: number}> = ({at}) => {
  const f = useCurrentFrame(); if (f < at) return null;
  return <div style={{position: 'absolute', left: 0, width: W, top: 520, textAlign: 'center', fontFamily: MONO, fontSize: 70, color: '#cfe3ee', opacity: Math.floor((f - at) / 8) % 2 ? 0.35 : 0.95, letterSpacing: 6}}>NO DATA</div>;
};
const Ping: React.FC = () => {
  const f = useCurrentFrame(); const k = io(f, 0, 34), r = 20 + 300 * k, a = 0.95 * (1 - lin(f, 0, 38));
  return <div style={{position: 'absolute', left: W / 2 - r, top: H * 0.46 - r, width: 2 * r, height: 2 * r, borderRadius: '50%', border: `${Math.max(1, 5 * (1 - lin(f, 0, 38)))}px solid rgba(190,255,215,${a})`}} />;
};

export const Chunk1C: React.FC = () => {
  const f = useCurrentFrame();
  const BOARD: Portal = {x: sx(L), y: sy(T), w: sx(BW), h: sx(BH) * 1};
  const MON: Portal = {x: sx(412), y: sy(315), w: sx(173), h: sx(122)};               // the radar monitor on the control-room wall
  const CLK: Portal = {x: sx(265) - sx(165), y: sy(330) - sx(165), w: sx(330), h: sx(330), round: true};
  const lastMil = bez([[400, 470], [300, 430], [210, 330], [150, 190]], io(510 - 424, 6, 84));
  const MILP: Portal = {x: lastMil[0] - 70, y: lastMil[1] - 70, w: 140, h: 140, round: true};
  type S = {from: number; tr: Tr; node: React.ReactNode};
  const shots: S[] = [
    {from: 0, tr: {type: 'hard', T: 0}, node: <Plate src="N1-02" s0={1} s1={1.0} dur={45}><Flipboard /></Plate>},
    {from: 45, tr: {type: 'portal', T: 20, portal: BOARD}, node: <DotsRoute />},
    {from: 178, tr: {type: 'fade', T: 14}, node: <Plate src="N1-06" s0={1.0} s1={1.05} dur={50} ox={265} oy={330}><ClockHand /></Plate>},
    {from: 228, tr: {type: 'portal', T: 22, portal: CLK}, node: <AbsoluteFill><Plate src="N2-01" s0={1.0} s1={1.04} dur={66} ox={384} oy={420} /><DateFlap /></AbsoluteFill>},
    {from: 294, tr: {type: 'portal', T: 22, portal: MON}, node: <AbsoluteFill><Scope mode={f >= 332 ? 'dead' : 'civil'} f={f - 294} lostAt={38} /><SignalChip t0={8} lostAt={38} /><NoData at={40} /></AbsoluteFill>},
    {from: 368, tr: {type: 'fade', T: 10}, node: <AbsoluteFill><Scope mode="civil" f={f - 368} lostAt={23} /><Label text="CIVILIAN" color="#d8ffe6" at={3} /></AbsoluteFill>},
    {from: 424, tr: {type: 'sweep', T: 16}, node: <AbsoluteFill><Scope mode="mil" f={f - 424} /><Label text="MILITARY" color="#ffb85a" at={10} /></AbsoluteFill>},
    {from: 510, tr: {type: 'portal', T: 20, portal: MILP}, node: <Plate src="N3-03" s0={1.0} s1={1.04} dur={47}><Route /></Plate>},
    {from: 557, tr: {type: 'hard', T: 0}, node: <AbsoluteFill style={{background: '#000'}}><Ping /></AbsoluteFill>},
  ];
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {shots.map((s, i) => {
        const nxt = shots[i + 1]; const end = nxt ? nxt.from + nxt.tr.T : C1C_FRAMES;
        return <Sequence key={i} from={s.from} durationInFrames={end - s.from}><Shot from={s.from} tr={s.tr} next={nxt ? {from: nxt.from, tr: nxt.tr} : undefined}>{s.node}</Shot></Sequence>;
      })}
      <Caption />
    </AbsoluteFill>
  );
};
