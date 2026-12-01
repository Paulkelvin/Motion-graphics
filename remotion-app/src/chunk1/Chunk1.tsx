import React from 'react';
import {AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import timing from '../../public/mh370/timing.json';

// Chunk 1 preview (beats N1-N4). Clean render: texture, glitch, red hit, desaturation and 20 fps cadence are applied afterwards (scripts/mh370_post.py).
export const C1_FRAMES = 600;
export const W = 720, H = 1280, PW = 768, PH = 1376, BASE = 0.9375;           // plate space is 768x1376 (the Flow images), scaled to cover 720x1280
export const MONO = '"DejaVu Sans Mono", "Courier New", monospace';
export const eo = Easing.bezier(0.16, 1, 0.3, 1);
export const ease = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: eo});
export const cam = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin)});
export const lin = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

// ---------------------------------------------------------------- plate with a slow camera move; children are drawn in plate coordinates
export const Plate: React.FC<{src: string; s0?: number; s1?: number; dur: number; ox?: number; oy?: number; dx?: number; children?: React.ReactNode}> = ({src, s0 = 1, s1 = 1.06, dur, ox = PW / 2, oy = PH / 2, dx = 0, children}) => {
  const f = useCurrentFrame();
  const s = s0 + (s1 - s0) * cam(f, 0, dur);
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, transformOrigin: `${ox * BASE}px ${oy * BASE - 5}px`, transform: `translateX(${dx * cam(f, 0, dur)}px) scale(${s})`}}>
        <div style={{position: 'absolute', left: 0, top: -5, width: PW, height: PH, transformOrigin: '0 0', transform: `scale(${BASE})`}}>
          <Img src={staticFile(`mh370/${src}.jpg`)} style={{width: PW, height: PH}} />
          {children}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- split-flap board
export const rnd = (seed: number) => { let x = seed * 9301 + 49297; return () => { x = (x * 9301 + 49297) % 233280; return x / 233280; }; };
export const Cell: React.FC<{target: string; start: number; charset: string; flips: number; w: number; h: number; seed: number; frame: number; gap?: number}> = ({target, start, charset, flips, w, h, seed, frame, gap = 5}) => {
  const R = rnd(seed), seq = [' ']; for (let i = 0; i < flips - 1; i++) seq.push(charset[Math.floor(R() * charset.length)]); seq.push(target);
  const FL = 5, t = frame - start, i = Math.max(0, Math.min(flips - 1, Math.floor(t / FL))), p = t < 0 ? 0 : t >= flips * FL ? 1 : (t % FL) / FL;
  const done = t >= flips * FL, prev = t < 0 ? ' ' : seq[i], next = t < 0 ? ' ' : done ? target : seq[i + 1];
  const half = (c: string, top: boolean) => (<div style={{position: 'absolute', left: 0, top: top ? 0 : h / 2, width: w, height: h / 2, overflow: 'hidden'}}><div style={{position: 'absolute', left: 0, top: top ? 0 : -h / 2, width: w, height: h, lineHeight: `${h}px`, textAlign: 'center', fontSize: h * 0.78, fontFamily: MONO, fontWeight: 700, color: '#ffd68a'}}>{c}</div></div>);
  const flap = (c: string, top: boolean, rot: number) => (<div style={{position: 'absolute', left: 0, top: top ? 0 : h / 2, width: w, height: h / 2, background: '#17140f', transformOrigin: top ? '50% 100%' : '50% 0%', transform: `rotateX(${rot}deg)`, backfaceVisibility: 'hidden', boxShadow: 'inset 0 0 6px #000'}}>{half(c, top)}</div>);
  const moving = !done && t >= 0;
  return (
    <div style={{position: 'relative', width: w, height: h, perspective: 420, marginRight: gap}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: w, height: h / 2, background: '#17140f'}}>{half(moving ? next : done ? target : ' ', true)}</div>
      <div style={{position: 'absolute', left: 0, top: h / 2, width: w, height: h / 2, background: '#120f0b'}}>{half(moving ? prev : done ? target : ' ', false)}</div>
      {moving && p < 0.5 && flap(prev, true, -90 * (p / 0.5))}
      {moving && p >= 0.5 && flap(next, false, 90 - 90 * ((p - 0.5) / 0.5))}
      <div style={{position: 'absolute', left: 0, top: h / 2 - 1, width: w, height: 2, background: '#000'}} />
    </div>
  );
};
const Board: React.FC<{frame: number}> = ({frame}) => {
  const L = 176, T = 246, BW = 416, BH = 250;
  const row = (text: string, start: number, charset: string, y: number, cw: number, ch: number, seed: number, flips0: number) => (
    <div style={{position: 'absolute', left: L + (BW - (cw + 5) * text.length + 5) / 2, top: y, display: 'flex'}}>
      {text.split('').map((c, i) => <Cell key={i} target={c} start={start + i * 3} charset={charset} flips={flips0 + (i % 2)} w={cw} h={ch} seed={seed + i * 7} frame={frame} />)}
    </div>);
  return (
    <>
      <div style={{position: 'absolute', left: L - 6, top: T - 6, width: BW + 12, height: BH + 12, background: '#050403', border: '3px solid #2a241a', boxShadow: '0 0 40px #000a, 0 0 70px #ffb85a22'}} />
      {row('239', 2, '0123456789', T + 18, 70, 104, 3, 4)}
      {row('BEIJING', 69, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', T + 142, 50, 76, 11, 3)}
    </>
  );
};

// ---------------------------------------------------------------- radar overlay on the N2-02 glass (ellipse in plate coordinates)
export const Radar: React.FC<{frame: number; lost: number}> = ({frame, lost}) => {
  const cx = 385, cy = 540, rx = 215, ry = 300;
  const sweep = ((frame * 6) % 360);
  const alive = frame < lost;
  const bx = cx - 110 + (alive ? frame * 1.6 : lost * 1.6), by = cy + 120 - (alive ? frame * 2.2 : lost * 2.2);
  const afterglow = alive ? 1 : Math.max(0, 1 - (frame - lost) / 24);
  return (
    <div style={{position: 'absolute', left: cx - rx, top: cy - ry, width: rx * 2, height: ry * 2, transform: 'rotate(-8deg)', borderRadius: '50%', overflow: 'hidden', mixBlendMode: 'screen'}}>
      <div style={{position: 'absolute', inset: 0, background: `conic-gradient(from ${sweep}deg at 50% 50%, rgba(120,255,170,0) 0deg, rgba(120,255,170,0.0) 200deg, rgba(120,255,170,0.20) 340deg, rgba(170,255,205,0.55) 360deg)`}} />
      {[0.33, 0.66, 0.97].map((k) => <div key={k} style={{position: 'absolute', left: rx * (1 - k), top: ry * (1 - k), width: rx * 2 * k, height: ry * 2 * k, borderRadius: '50%', border: '1.5px solid rgba(140,255,185,0.38)'}} />)}
      <div style={{position: 'absolute', left: rx - 0.5, top: 0, width: 1, height: ry * 2, background: 'rgba(140,255,185,0.28)'}} />
      <div style={{position: 'absolute', left: 0, top: ry - 0.5, width: rx * 2, height: 1, background: 'rgba(140,255,185,0.28)'}} />
      {[...Array(6)].map((_, i) => <div key={i} style={{position: 'absolute', left: bx - cx + rx - 14 * i * 0.6 - 3, top: by - cy + ry + 20 * i * 0.6 - 3, width: 6, height: 6, borderRadius: 3, background: `rgba(190,255,215,${0.5 - i * 0.07})`, opacity: afterglow}} />)}
      <div style={{position: 'absolute', left: bx - cx + rx - 7, top: by - cy + ry - 7, width: 14, height: 14, borderRadius: 7, background: '#d8ffe6', boxShadow: '0 0 18px 6px rgba(150,255,190,0.8)', opacity: afterglow}} />
      <div style={{position: 'absolute', left: bx - cx + rx + 14, top: by - cy + ry - 52, fontFamily: MONO, fontSize: 26, color: '#d8ffe6', border: '2px solid rgba(190,255,215,0.85)', padding: '3px 12px', background: 'rgba(0,30,12,0.55)', opacity: alive ? 1 : 0}}>MH370</div>
    </div>
  );
};

// ---------------------------------------------------------------- captions (word by word, mono, dark rounded box, centred at y 71 %)
const Caption: React.FC<{frame: number}> = ({frame}) => {
  const all = timing.beats.flatMap((b: any) => b.words.map((w: any, i: number) => ({...w, last: i === b.words.length - 1})));
  let cur: any = null;
  for (let i = 0; i < all.length; i++) { const nxt = all[i + 1]; const endF = nxt && nxt.start - all[i].start < 30 ? nxt.start : all[i].start + 36; if (frame >= all[i].start && frame < endF) cur = all[i]; }
  if (!cur) return null;
  const txt = cur.word.replace(/[.,]$/, (m: string) => m);
  return (
    <div style={{position: 'absolute', left: 0, width: W, top: H * 0.71, display: 'flex', justifyContent: 'center', transform: 'translateY(-50%)'}}>
      <div style={{fontFamily: MONO, fontSize: 41, color: '#fff', background: 'rgba(0,0,0,0.55)', padding: '4px 16px', borderRadius: 8, letterSpacing: 0.5}}>{txt}</div>
    </div>
  );
};

// ---------------------------------------------------------------- radar-sweep wipe: the beam reveals the next picture
export const SweepWipe: React.FC<{dur: number; top: React.ReactNode}> = ({dur, top}) => {
  const f = useCurrentFrame(); const a = 360 * lin(f, 0, dur);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{WebkitMaskImage: `conic-gradient(from 0deg at 50% 50%, #000 0deg, #000 ${a}deg, transparent ${a + 0.01}deg)`, maskImage: `conic-gradient(from 0deg at 50% 50%, #000 0deg, #000 ${a}deg, transparent ${a + 0.01}deg)`}}>{top}</AbsoluteFill>
      <AbsoluteFill style={{background: `conic-gradient(from 0deg at 50% 50%, transparent 0deg, transparent ${Math.max(a - 3, 0)}deg, rgba(190,255,215,0.85) ${a}deg, transparent ${a + 0.4}deg)`, mixBlendMode: 'screen', opacity: f < dur ? 1 : 0}} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- route overlay on the paper chart
export const Route: React.FC = () => {
  const f = useCurrentFrame();
  const planned = lin(f, 0, 14), red = ease(f, 18, 40), p = (t: number) => `${t}`;
  const pathP = 'M 90 1060 C 260 900, 420 700, 690 330', pathR = 'M 395 760 C 470 760, 520 860, 600 1030';
  return (
    <svg width={PW} height={PH} style={{position: 'absolute', left: 0, top: 0}}>
      <path d={pathP} fill="none" stroke="rgba(240,235,220,0.8)" strokeWidth={5} strokeDasharray="14 12" pathLength={1} strokeDashoffset={1 - planned} style={{strokeDasharray: '0.02 0.016'}} opacity={planned} />
      <path d={pathR} fill="none" stroke="#e2263a" strokeWidth={7} strokeLinecap="round" pathLength={1} strokeDasharray="0.012 0.02" strokeDashoffset={0} style={{clipPath: `inset(0 0 ${100 - red * 100}% 0)`}} />
      <circle cx={395} cy={760} r={11} fill="#e2263a" opacity={red > 0.02 ? 1 : 0} />
      <g opacity={ease(f, 30, 40)}><rect x={470} y={560} width={210} height={40} fill="rgba(10,10,8,0.7)" stroke="#e2263a" strokeWidth={2} /><text x={485} y={588} fill="#ff8a8a" fontFamily={MONO} fontSize={26}>MILITARY</text></g>
    </svg>
  );
};

export const Tag: React.FC<{x: number; y: number; text: string; color?: string; at?: number}> = ({x, y, text, color = '#d8ffe6', at = 0}) => {
  const f = useCurrentFrame();
  return <div style={{position: 'absolute', left: x, top: y, fontFamily: MONO, fontSize: 46, color, border: `3px solid ${color}`, padding: '4px 20px', background: 'rgba(0,0,0,0.55)', opacity: lin(f, at, at + 5)}}>{text}</div>;
};

export const DateCard: React.FC = () => {
  const f = useCurrentFrame();
  return <div style={{position: 'absolute', left: 0, width: W, top: H * 0.09, textAlign: 'center', fontFamily: '"DejaVu Sans", Arial, sans-serif', fontWeight: 300, fontSize: 40, letterSpacing: 5, color: '#f3efe6', textShadow: '0 0 16px rgba(255,230,190,0.5)', opacity: lin(f, 0, 6)}}>8 MARCH 2014</div>;
};

export const Ping: React.FC = () => {
  const f = useCurrentFrame(); const k = ease(f, 0, 30), r = 20 + 300 * k, a = 0.95 * (1 - lin(f, 0, 34));
  return <div style={{position: 'absolute', left: W / 2 - r, top: H * 0.46 - r, width: 2 * r, height: 2 * r, borderRadius: '50%', border: `${Math.max(1, 5 * (1 - lin(f, 0, 34)))}px solid rgba(190,255,215,${a})`}} />;
};

export const Chunk1: React.FC = () => {
  const f = useCurrentFrame();
  const S = (from: number, to: number, node: React.ReactNode) => (<Sequence from={from} durationInFrames={to - from}>{node}</Sequence>);
  const boardFrame = f;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {/* N1 */}
      {S(0, 127, <Plate src="N1-02" s0={1} s1={1.28} dur={124} ox={384} oy={370}><Board frame={boardFrame} /></Plate>)}
      {S(127, 194, <AbsoluteFill><OffthreadVideo src={staticFile('mh370/N1-01_veo.mp4')} muted style={{width: W, height: H, objectFit: 'cover'}} /></AbsoluteFill>)}
      {/* N2 */}
      {S(194, 294, <Plate src="N2-01" s0={1} s1={1.10} dur={100} ox={384} oy={420} />)}
      {S(228, 294, <DateCard />)}
      {S(294, 368, <Plate src="N2-02" s0={1.0} s1={1.06} dur={74}><Radar frame={f - 294} lost={38} /></Plate>)}
      {/* N3 */}
      {S(368, 436, <Plate src="N2-04" s0={1.0} s1={1.05} dur={68}><div style={{position: 'absolute', left: 150, top: 330, fontFamily: MONO, fontSize: 40, color: '#cfe3ee', opacity: 0.9}}>NO DATA</div></Plate>)}
      {S(368, 436, <Tag x={36} y={96} text="CIVILIAN" at={4} />)}
      {S(424, 462, <SweepWipe dur={14} top={<Plate src="N3-02" s0={1} s1={1.06} dur={38} />} />)}
      {S(424, 462, <Tag x={36} y={96} text="MILITARY" color="#ffb85a" at={14} />)}
      {S(462, 557, <Plate src="N3-03" s0={1} s1={1.05} dur={95}><Route /></Plate>)}
      {/* N4 */}
      {S(557, 600, <AbsoluteFill style={{background: '#000'}}><Ping /></AbsoluteFill>)}
      <Caption frame={f} />
    </AbsoluteFill>
  );
};
