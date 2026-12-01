import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import timing from '../../public/mh370/timing.json';
import {W, H, PW, PH, MONO, ease, lin, Plate, Cell, Radar, Route, Tag, Ping, SweepWipe} from './Chunk1';

// Chunk 1, dense cut. One picture per phrase, a measured transition on every change (reference: 0.57 scene changes/s, 1.7 s mean shot),
// and live elements inside the pictures (counters, split-flap date, route arc and dot, signal bars, screen-replaced radar, ping rings).
// Texture, glitch, red hit, desaturation and 20 fps cadence are applied afterwards (scripts/mh370_post.py).
export const C1B_FRAMES = 600;
type TrType = 'hard' | 'push' | 'slide' | 'iris' | 'dive' | 'sweep';
type Tr = {type: TrType; T: number; cx?: number; cy?: number};

const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const bez = (p: number[][], t: number) => {                       // cubic bezier point
  const u = 1 - t; const k = [u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t];
  return [0, 1].map((a) => k[0] * p[0][a] + k[1] * p[1][a] + k[2] * p[2][a] + k[3] * p[3][a]);
};
const ARC = [[70, 330], [210, 120], [520, 70], [650, 230]];          // KUALA LUMPUR -> BEIJING (shared by the runway shot and the map shot)

// ---------------------------------------------------------------- entering / exiting layer effects
const Shot: React.FC<{from: number; next?: {from: number; tr: Tr}; tr: Tr; children: React.ReactNode}> = ({from, next, tr, children}) => {
  const g = useCurrentFrame() + from;                              // global frame
  const f = g - from;
  let transform = '', clipPath: string | undefined, filter = '', mask: string | undefined, opacity = 1;
  // enter
  if (f < tr.T) {
    const p = ease(f, 0, tr.T);
    if (tr.type === 'push') transform += ` translateY(${(1 - p) * H}px)`;
    if (tr.type === 'slide') { transform += ` translateX(${(1 - p) * W}px)`; filter += ` blur(${(1 - p) * 12}px)`; }
    if (tr.type === 'iris') { const steps = Math.ceil(tr.T / 3); const q = Math.min(1, (Math.floor(f / 3) + 1) / steps); clipPath = `circle(${q * Math.hypot(W, H)}px at ${tr.cx ?? W / 2}px ${tr.cy ?? H / 2}px)`; }
    if (tr.type === 'dive') { transform += ` scale(${1 + (1 - p) * 1.4})`; filter += ` blur(${(1 - p) * 18}px)`; opacity = clamp01(f / 3 + 0.35); }
    if (tr.type === 'sweep') { const a = 360 * lin(f, 0, tr.T); mask = `conic-gradient(from 0deg at 50% 50%, #000 0deg, #000 ${a}deg, transparent ${a + 0.01}deg)`; }
  }
  // exit (the next shot covers this one; parallax / dive on the way out)
  if (next && g >= next.from && next.tr.T > 0) {
    const q = clamp01((g - next.from) / next.tr.T);
    if (next.tr.type === 'push') transform += ` translateY(${-0.16 * H * q}px)`;
    if (next.tr.type === 'slide') transform += ` translateX(${-0.32 * W * q}px)`;
    if (next.tr.type === 'dive') { transform += ` scale(${1 + 2.4 * q * q})`; filter += ` blur(${q * 14}px)`; }
  }
  return <AbsoluteFill style={{transform: transform || undefined, clipPath, filter: filter || undefined, opacity, WebkitMaskImage: mask, maskImage: mask}}>{children}</AbsoluteFill>;
};

// ---------------------------------------------------------------- caption (same grammar as before, reads the real word starts)
const Caption: React.FC = () => {
  const frame = useCurrentFrame();
  const all = timing.beats.flatMap((b: any) => b.words);
  let cur: any = null;
  for (let i = 0; i < all.length; i++) { const nxt = all[i + 1]; const endF = nxt && nxt.start - all[i].start < 30 ? nxt.start : all[i].start + 36; if (frame >= all[i].start && frame < endF) cur = all[i]; }
  if (!cur) return null;
  const pop = spring({frame: frame - cur.start, fps: 30, config: {damping: 14, stiffness: 260, mass: 0.5}});
  return (
    <div style={{position: 'absolute', left: 0, width: W, top: H * 0.71, display: 'flex', justifyContent: 'center', transform: `translateY(-50%) scale(${0.86 + 0.14 * pop})`}}>
      <div style={{fontFamily: MONO, fontSize: 41, color: '#fff', background: 'rgba(0,0,0,0.55)', padding: '4px 16px', borderRadius: 8, letterSpacing: 0.5}}>{cur.word}</div>
    </div>
  );
};

// ---------------------------------------------------------------- pieces
const Vid: React.FC<{src: string; start?: number; scale?: [number, number]; dur?: number; filter?: string}> = ({src, start = 0, scale = [1, 1.08], dur = 60, filter}) => {
  const f = useCurrentFrame(); const s = scale[0] + (scale[1] - scale[0]) * ease(f, 0, dur);
  return <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}><OffthreadVideo src={staticFile(`mh370/${src}.mp4`)} startFrom={start} muted style={{width: W, height: H, objectFit: 'cover', transform: `scale(${s})`, filter}} /></AbsoluteFill>;
};
const Flipboard: React.FC = () => {
  const f = useCurrentFrame(); const L = 176, T = 246, BW = 416, BH = 250;
  const row = (text: string, start: number, charset: string, y: number, cw: number, ch: number, seed: number, flips: number) => (
    <div style={{position: 'absolute', left: L + (BW - (cw + 5) * text.length + 5) / 2, top: y, display: 'flex'}}>
      {text.split('').map((c, i) => <Cell key={i} target={c} start={start + i * 2} charset={charset} flips={flips + (i % 2)} w={cw} h={ch} seed={seed + i * 7} frame={f} />)}
    </div>);
  return (<>
    <div style={{position: 'absolute', left: L - 6, top: T - 6, width: BW + 12, height: BH + 12, background: '#050403', border: '3px solid #2a241a', boxShadow: '0 0 40px #000a, 0 0 70px #ffb85a22'}} />
    {row('239', 1, '0123456789', T + 18, 70, 104, 3, 4)}
    {row('BEIJING', 3, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', T + 142, 50, 76, 11, 3)}
  </>);
};
const PassengerCounter: React.FC = () => {
  const f = useCurrentFrame(); const n = Math.round(239 * ease(f, 0, 20));
  return (<>
    <div style={{position: 'absolute', left: 0, top: 0, width: 400, height: 250, background: 'linear-gradient(135deg, rgba(0,0,0,0.78), rgba(0,0,0,0))'}} /><div style={{position: 'absolute', left: 40, top: 70, fontFamily: MONO, color: '#ffd68a', textShadow: '0 0 14px rgba(255,190,90,0.6), 0 2px 6px #000'}}>
      <div style={{fontSize: 22, letterSpacing: 4, opacity: 0.8}}>ON BOARD</div>
      <div style={{fontSize: 86, fontWeight: 700, lineHeight: 1}}>{String(n).padStart(3, '0')}</div>
    </div></>);
};
const ScanLine: React.FC = () => {
  const f = useCurrentFrame(); const y = 300 + 560 * lin(f, 0, 24); const o = f < 24 ? 1 : 0;
  return <div style={{position: 'absolute', left: 150, top: y, width: 380, height: 4, background: '#ff3a3a', boxShadow: '0 0 22px 8px rgba(255,60,60,0.7)', opacity: o, transform: 'rotate(-14deg)'}} />;
};
const RouteArc: React.FC<{dotT: number; frozen?: boolean; fade?: number; frame: number; tagAt?: number; showTags?: boolean; grid?: boolean}> = ({dotT, frozen, fade = 1, frame, tagAt = 0, showTags = true, grid}) => {
  const pts = [...Array(41)].map((_, i) => bez(ARC, i / 40)); const d = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ');
  const draw = clamp01((frame - tagAt) / 26); const dot = bez(ARC, dotT);
  const end = ARC[3];
  return (
    <AbsoluteFill>
      {grid && <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: 0.35}}>{[...Array(12)].map((_, i) => <line key={'h' + i} x1={0} x2={W} y1={i * 110} y2={i * 110} stroke="#5fa88a" strokeWidth={1} />)}{[...Array(8)].map((_, i) => <line key={'v' + i} y1={0} y2={H} x1={i * 100} x2={i * 100} stroke="#5fa88a" strokeWidth={1} />)}</svg>}
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        <path d={d} fill="none" stroke="rgba(235,245,240,0.85)" strokeWidth={4} strokeDasharray="3 11" strokeLinecap="round" pathLength={1} style={{strokeDasharray: '0.006 0.022', clipPath: `inset(0 ${100 - draw * 100}% 0 0)`}} />
        <circle cx={ARC[0][0]} cy={ARC[0][1]} r={9} fill="#d8ffe6" opacity={draw > 0.02 ? 1 : 0} />
        <circle cx={end[0]} cy={end[1]} r={11} fill="none" stroke="#d8ffe6" strokeWidth={3} opacity={draw > 0.98 ? 1 : 0} />
        <circle cx={dot[0]} cy={dot[1]} r={13} fill="#ffd68a" opacity={fade} style={{filter: 'drop-shadow(0 0 12px rgba(255,200,110,0.9))'}} />
        {frozen && <circle cx={dot[0]} cy={dot[1]} r={13 + 60 * lin(frame, 0, 24)} fill="none" stroke="#ffd68a" strokeWidth={3} opacity={0.9 * (1 - lin(frame, 0, 24))} />}
      </svg>
      {showTags && <>
        <div style={{position: 'absolute', left: 40, top: 352, fontFamily: MONO, fontSize: 32, color: '#d8ffe6', background: 'rgba(0,0,0,0.6)', padding: '3px 12px', opacity: lin(frame, tagAt, tagAt + 4), transform: `translateX(${(1 - ease(frame, tagAt, tagAt + 10)) * -60}px)`}}>KUALA LUMPUR</div>
        <div style={{position: 'absolute', left: 470, top: 140, fontFamily: MONO, fontSize: 32, color: '#d8ffe6', background: 'rgba(0,0,0,0.6)', padding: '3px 12px', opacity: lin(frame, tagAt + 13, tagAt + 17), transform: `translateX(${(1 - ease(frame, tagAt + 13, tagAt + 23)) * 60}px)`}}>BEIJING</div>
      </>}
    </AbsoluteFill>);
};
const ClockHand: React.FC = () => {
  const f = useCurrentFrame();
  return <div style={{position: 'absolute', left: 265, top: 330, width: 0, height: 0}}>
    <div style={{position: 'absolute', left: -2, top: -150, width: 4, height: 175, background: '#e2263a', transformOrigin: '2px 150px', transform: `rotate(${(f * 360) / 34}deg)`, boxShadow: '0 0 8px rgba(226,38,58,0.7)'}} />
    <div style={{position: 'absolute', left: -9, top: -9, width: 18, height: 18, borderRadius: 9, background: '#e2263a'}} />
  </div>;
};
const DateFlap: React.FC = () => {
  const f = useCurrentFrame(); const txt = '8 MARCH 2014'; const cw = 44, ch = 66;
  return (
    <div style={{position: 'absolute', left: (W - (cw + 5) * txt.length) / 2, top: 86, display: 'flex', gap: 0, filter: 'drop-shadow(0 6px 14px rgba(0,0,0,0.6))'}}>
      {txt.split('').map((c, i) => c === ' ' ? <div key={i} style={{width: cw / 2}} /> : <Cell key={i} target={c} start={i} charset={'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'} flips={2 + (i % 2)} w={cw} h={ch} seed={21 + i * 5} frame={f} />)}
    </div>);
};
const SignalChip: React.FC<{t0: number; lostAt: number}> = ({t0, lostAt}) => {
  const f = useCurrentFrame(); const pop = spring({frame: f - t0, fps: 30, config: {damping: 12, stiffness: 220, mass: 0.6}});
  const bars = [0, 1, 2, 3, 4].map((i) => { const alive = f < lostAt - (4 - i) * 1.5; const pulse = 0.55 + 0.45 * Math.abs(Math.sin((f - t0) * 0.45 + i)); return alive ? pulse : 0.08; });
  return (
    <div style={{position: 'absolute', left: 40, top: 760, transform: `scale(${pop})`, transformOrigin: '0 100%', opacity: f >= t0 ? 1 : 0, fontFamily: MONO, color: '#d8ffe6', border: '2px solid #d8ffe6', background: 'rgba(0,25,10,0.7)', padding: '8px 14px'}}>
      <div style={{fontSize: 24, letterSpacing: 2}}>TRANSPONDER</div>
      <div style={{display: 'flex', gap: 6, alignItems: 'flex-end', height: 44, marginTop: 6}}>{bars.map((b, i) => <div key={i} style={{width: 14, height: 8 + i * 8, background: '#9dffc4', opacity: b}} />)}</div>
    </div>);
};
const RingPings: React.FC<{x: number; y: number; every: number; color?: string; until?: number}> = ({x, y, every, color = '160,255,200', until = 9999}) => {
  const f = useCurrentFrame(); const k = (f % every) / every; const r = 14 + 150 * k;
  if (f > until) return null;
  return <div style={{position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: '50%', border: `5px solid rgba(${color},${0.95 * (1 - k)})`}} />;
};
const StaticTear: React.FC = () => {
  const f = useCurrentFrame();
  return <>{[0, 1, 2, 3].map((i) => <div key={i} style={{position: 'absolute', left: 0, width: W, height: 3 + (i % 2) * 5, top: ((f * (9 + i * 5) + i * 311) % H), background: 'rgba(200,225,240,0.28)'}} />)}</>;
};
const CivilianScope: React.FC<{lostAt: number}> = ({lostAt}) => {
  const f = useCurrentFrame(); const x0 = 60, y0 = 280, w = 650, h = 353; const cx = x0 + w / 2, cy = y0 + h / 2, R = 150;
  const alive = f < lostAt; const t = alive ? f : lostAt; const bx = cx - 70 + t * 3.1, by = cy + 50 - t * 1.2; const sweep = (f * 8) % 360;
  const k = alive ? 1 : Math.max(0, 1 - (f - lostAt) / 14);
  return (
    <div style={{position: 'absolute', left: x0, top: y0, width: w, height: h, background: '#03120a', overflow: 'hidden', boxShadow: 'inset 0 0 40px #000'}}>
      <div style={{position: 'absolute', left: w / 2 - R, top: h / 2 - R, width: 2 * R, height: 2 * R, borderRadius: '50%', border: '2px solid rgba(140,255,185,0.5)', overflow: 'hidden'}}>
        <div style={{position: 'absolute', inset: 0, background: `conic-gradient(from ${sweep}deg at 50% 50%, rgba(120,255,170,0) 0deg, rgba(120,255,170,0) 250deg, rgba(120,255,170,0.25) 340deg, rgba(190,255,215,0.7) 360deg)`}} />
        {[0.33, 0.66].map((q) => <div key={q} style={{position: 'absolute', left: R * (1 - q), top: R * (1 - q), width: 2 * R * q, height: 2 * R * q, borderRadius: '50%', border: '1.5px solid rgba(140,255,185,0.35)'}} />)}
      </div>
      <div style={{position: 'absolute', left: bx - x0 - 7, top: by - y0 - 7, width: 14, height: 14, borderRadius: 7, background: '#d8ffe6', boxShadow: '0 0 16px 5px rgba(150,255,190,0.8)', opacity: k}} />
      <div style={{position: 'absolute', left: bx - x0 + 14, top: by - y0 - 44, fontFamily: MONO, fontSize: 24, color: '#d8ffe6', border: '2px solid rgba(190,255,215,0.85)', padding: '2px 10px', opacity: k}}>MH370</div>
      <div style={{position: 'absolute', inset: 0, backgroundImage: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.25) 0 2px, transparent 2px 4px)'}} />
    </div>);
};
const AmberReturns: React.FC = () => {
  const f = useCurrentFrame();
  return <>{[0, 1, 2, 3, 4].map((i) => <div key={i} style={{position: 'absolute', left: 190 + i * 100 + ((f * (0.7 + i * 0.2)) % 40), top: 400 + (i % 3) * 90 - f * 0.4, width: 10, height: 10, borderRadius: 5, background: '#ffb85a', boxShadow: '0 0 14px 4px rgba(255,170,70,0.8)', opacity: 0.5 + 0.5 * Math.abs(Math.sin(f * 0.3 + i))}} />)}</>;
};
const BlipDot: React.FC<{frame: number}> = ({frame}) => {
  const p = ease(frame, 0, 36); const x = 395 + 205 * p, y = 760 + 270 * p * p;   // follows the red track
  return <div style={{position: 'absolute', left: x - 9, top: y - 9, width: 18, height: 18, borderRadius: 9, background: '#ff8a8a', boxShadow: '0 0 18px 6px rgba(255,80,80,0.8)', opacity: frame > 14 ? 1 : 0}} />;
};

export const Chunk1B: React.FC = () => {
  const f = useCurrentFrame();
  type S = {from: number; tr: Tr; node: React.ReactNode};
  const shots: S[] = [
    {from: 0, tr: {type: 'hard', T: 0}, node: <Plate src="N1-02" s0={1} s1={1.34} dur={50} ox={384} oy={370}><Flipboard /></Plate>},
    {from: 44, tr: {type: 'push', T: 8}, node: <AbsoluteFill><div style={{position: 'absolute', inset: 0, filter: 'brightness(0.5) saturate(0.65) hue-rotate(-8deg)'}}><Plate src="N1-03" s0={1.05} s1={1.2} dur={30} ox={330} oy={520} /></div><PassengerCounter /><Sequence from={2}><ScanLine /></Sequence></AbsoluteFill>},
    {from: 70, tr: {type: 'slide', T: 7}, node: <AbsoluteFill><Vid src="N1-04_veo" scale={[1, 1.08]} dur={60} /><RouteArc dotT={0.62 * lin(f - 70, 10, 57)} frame={f - 70} tagAt={10} /></AbsoluteFill>},
    {from: 127, tr: {type: 'hard', T: 0}, node: <AbsoluteFill style={{background: '#02080a'}}><RouteArc grid frame={f - 127 + 57} tagAt={0} dotT={0.62 + 0.1 * ease(f - 127, 0, 9)} fade={f - 127 < 19 ? 1 : Math.max(0, 1 - (f - 127 - 19) / 10) * (Math.floor((f - 127) / 3) % 2 ? 1 : 0.35)} /><svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}><circle cx={ARC[0][0]} cy={ARC[0][1]} r={9} fill="#d8ffe6" /></svg><FrozenRing t={f - 127} /></AbsoluteFill>},
    {from: 168, tr: {type: 'iris', T: 10, cx: 360, cy: 560}, node: <Vid src="N1-01_veo" start={14} scale={[1, 1.1]} dur={40} />},
    {from: 194, tr: {type: 'dive', T: 10}, node: <Plate src="N1-06" s0={1.0} s1={1.55} dur={36} ox={265} oy={330}><ClockHand /></Plate>},
    {from: 228, tr: {type: 'push', T: 9}, node: <AbsoluteFill><Plate src="N2-01" s0={1.0} s1={1.12} dur={40} ox={384} oy={420} /><DateFlap /></AbsoluteFill>},
    {from: 264, tr: {type: 'slide', T: 7}, node: <FocusPull />},
    {from: 294, tr: {type: 'iris', T: 12, cx: 330, cy: 760}, node: <AbsoluteFill><Plate src="N2-02" s0={1.0} s1={1.08} dur={44}><Radar frame={f - 294} lost={38} /></Plate><SignalChip t0={10} lostAt={38} /><RingPings x={330} y={760} every={13} until={38} /></AbsoluteFill>},
    {from: 332, tr: {type: 'hard', T: 0}, node: <AbsoluteFill><Plate src="N2-04" s0={1.0} s1={1.05} dur={20}><div style={{position: 'absolute', left: 150, top: 330, fontFamily: MONO, fontSize: 40, color: '#cfe3ee', opacity: 0.9}}>NO DATA{Math.floor((f - 332) / 5) % 2 ? '_' : ''}</div></Plate><StaticTear /></AbsoluteFill>},
    {from: 352, tr: {type: 'hard', T: 0}, node: <AbsoluteFill><Plate src="N2-05" s0={1.05} s1={1.35} dur={16} ox={384} oy={680} /><div style={{position: 'absolute', left: 384 * 0.9375 - 130, top: 683 * 0.9375 - 130, width: 260, height: 260, borderRadius: '50%', background: 'radial-gradient(circle, rgba(255,40,40,0.65), rgba(255,40,40,0) 70%)', mixBlendMode: 'screen', opacity: Math.max(0.05, 1 - (f - 352) / 14) * (Math.floor((f - 352) / 2) % 2 ? 0.6 : 1)}} /></AbsoluteFill>},
    {from: 368, tr: {type: 'push', T: 9}, node: <AbsoluteFill><Plate src="C1" s0={1.0} s1={1.55} dur={50} ox={385} oy={457}><div style={{position: 'absolute', left: 0, top: 0, width: PW, height: PH, transform: 'none'}}><CivilianScopeInPlate lostAt={23} /></div></Plate><Tag x={36} y={96} text="CIVILIAN" at={3} /></AbsoluteFill>},
    {from: 424, tr: {type: 'sweep', T: 14}, node: <AbsoluteFill><Plate src="N3-02" s0={1.0} s1={1.1} dur={30}><AmberReturns /></Plate><Tag x={36} y={96} text="MILITARY" color="#ffb85a" at={10} /></AbsoluteFill>},
    {from: 451, tr: {type: 'slide', T: 6}, node: <Vid src="N3-01_veo" start={10} scale={[1.0, 1.12]} dur={28} />},
    {from: 475, tr: {type: 'dive', T: 9}, node: <AbsoluteFill><Plate src="N3-04" s0={1.0} s1={1.35} dur={26} ox={512} oy={363} /><RingPings x={500} y={318} every={9} color="226,38,58" /></AbsoluteFill>},
    {from: 501, tr: {type: 'push', T: 8}, node: <Plate src="N3-03" s0={1.0} s1={1.1} dur={56}><Route /><BlipDot frame={f - 501} /></Plate>},
    {from: 557, tr: {type: 'hard', T: 0}, node: <AbsoluteFill style={{background: '#000'}}><Ping /></AbsoluteFill>},
  ];
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {shots.map((s, i) => {
        const nxt = shots[i + 1]; const end = nxt ? nxt.from + nxt.tr.T : C1B_FRAMES;
        return <Sequence key={i} from={s.from} durationInFrames={end - s.from}><Shot from={s.from} tr={s.tr} next={nxt ? {from: nxt.from, tr: nxt.tr} : undefined}>{s.node}</Shot></Sequence>;
      })}
      <FlashHits />
      <Caption />
    </AbsoluteFill>
  );
};

const FocusPull: React.FC = () => {
  const f = useCurrentFrame(); const b = 9 * (1 - ease(f, 0, 14));
  return <AbsoluteFill style={{filter: `blur(${b}px)`}}><Plate src="N2-03" s0={1.12} s1={1.0} dur={30} ox={300} oy={500} /></AbsoluteFill>;
};
const FrozenRing: React.FC<{t: number}> = ({t}) => {
  if (t < 9) return null; const d = bez(ARC, 0.72); const k = ((t - 9) % 22) / 22; const r = 14 + 90 * k;
  return <div style={{position: 'absolute', left: d[0] - r, top: d[1] - r, width: 2 * r, height: 2 * r, borderRadius: '50%', border: `3px solid rgba(255,214,138,${0.9 * (1 - k)})`}} />;
};
// the C1 plate is 768x1376 in plate space; the blank screen is x 60-710, y 280-633
const CivilianScopeInPlate: React.FC<{lostAt: number}> = ({lostAt}) => <div style={{position: 'absolute', left: 0, top: 0, width: PW, height: PH}}><CivilianScope lostAt={lostAt} /></div>;
const FlashHits: React.FC = () => {
  const f = useCurrentFrame();
  const hits: [number, string][] = [[127, '255,255,255'], [352, '255,255,255'], [451, '255,230,200']];
  let a = 0, col = '255,255,255';
  for (const [at, c] of hits) { const d = f - at; if (d >= 0 && d < 4) { a = Math.max(a, 0.7 * (1 - d / 4)); col = c; } }
  return a > 0 ? <AbsoluteFill style={{background: `rgba(${col},${a})`}} /> : null;
};
