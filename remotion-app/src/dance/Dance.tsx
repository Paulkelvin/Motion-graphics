import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, Easing} from 'remotion';
import {loadFont as loadCaveat} from '@remotion/google-fonts/Caveat';
import {loadFont as loadFell} from '@remotion/google-fonts/IMFellDWPica';
import {loadFont as loadCormorant} from '@remotion/google-fonts/CormorantGaramond';
import words from '../../public/dance/words.json';

// THE DANCING PLAGUE OF 1518: vertical reel, 1080x1920, 30 fps. Every move is timed to the narration (public/dance/words.json).
export const DANCE_FPS = 30, DANCE_FRAMES = 1740, DW = 1080, DH = 1920;
export const {fontFamily: HAND} = loadCaveat('normal', {weights: ['600', '700'], subsets: ['latin']});
export const {fontFamily: FELL} = loadFell('normal', {weights: ['400'], subsets: ['latin']});
export const {fontFamily: CORM} = loadCormorant('normal', {weights: ['600', '700'], subsets: ['latin']});

export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const sine = (x: number) => 0.5 - 0.5 * Math.cos(Math.PI * clamp(x));              // ease in-out (camera)
export const out = (x: number) => 1 - Math.pow(1 - clamp(x), 4);                          // ease out (arrivals)
export const seg = (t: number, a: number, b: number) => clamp((t - a) / (b - a));
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const W = (s: string) => (words as [string, number, number][]).find((w) => w[0].replace(/[^\w']/g, '').toLowerCase() === s.toLowerCase());

// ---------------------------------------------------------------- a plate placed on screen: focal point (fx,fy) in plate fractions sits at screen fractions (sx,sy), scale s relative to cover-by-height
type Cam = {s: number; fx: number; fy: number; sx?: number; sy?: number};
const PlateImg: React.FC<{src: string; ar: number; cam: Cam; style?: React.CSSProperties; mask?: string; children?: React.ReactNode}> = ({src, ar, cam, style, mask, children}) => {
  const bw = DH * ar, bh = DH; const sc = Math.max(cam.s, 1.012 * DW / bw, 1.012), w = bw * sc, h = bh * sc;
  const sx0 = cam.sx ?? 0.5, sy0 = cam.sy ?? 0.5;                                // keep the plate covering the whole frame
  const fx = clamp(cam.fx, sx0 * DW / w, 1 - (1 - sx0) * DW / w), fy = clamp(cam.fy, sy0 * DH / h, 1 - (1 - sy0) * DH / h);
  const left = sx0 * DW - fx * w, top = sy0 * DH - fy * h;
  return (
    <div style={{position: 'absolute', left, top, width: w, height: h, ...style}}>
      <Img src={staticFile(`dance/${src}.jpg`)} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', WebkitMaskImage: mask, maskImage: mask, WebkitMaskSize: '100% 100%', maskSize: '100% 100%'}} />
      {children}
    </div>
  );
};
const AR_P = 768 / 1376, AR_W = 1376 / 768;

// ---------------------------------------------------------------- captions (phrase by phrase from the real word times)
const PHRASES = (() => {
  const ws = words as [string, number, number][]; const out_: {text: string; a: number; b: number}[] = []; let cur: [string, number, number][] = [];
  ws.forEach((w, i) => { cur.push(w); const end = /[.?:]$/.test(w[0]) || (/,$/.test(w[0]) && cur.length >= 2) || cur.length >= 6; if (end || i === ws.length - 1) { out_.push({text: cur.map((x) => x[0]).join(' '), a: cur[0][1], b: cur[cur.length - 1][2]}); cur = []; } });
  return out_;
})();
export const Caption: React.FC<{t: number}> = ({t}) => {
  // steady captions: a phrase stays until the next one begins when the gap is short (no blinking); a pause longer than 0.7 s lets it fade
  let idx = -1; for (let i = 0; i < PHRASES.length; i++) if (t >= PHRASES[i].a - 0.05) idx = i;
  if (idx < 0) return null; const p = PHRASES[idx], nx = PHRASES[idx + 1]; const gap = nx ? nx.a - p.b : 9;
  const holdEnd = gap < 0.7 ? nx.a - 0.05 : p.b + 0.45;
  if (t > holdEnd + 0.25) return null;
  const k = out(seg(t, p.a - 0.05, p.a + 0.2)), fade = 1 - seg(t, holdEnd, holdEnd + 0.25);
  return (
    <div style={{position: 'absolute', left: 60, width: DW - 120, top: 1440, textAlign: 'center', fontFamily: CORM, fontWeight: 700, fontSize: 70, lineHeight: 1.08, color: '#fff6e4', opacity: k * fade, transform: `translateY(${(1 - k) * 14}px)`, textShadow: '0 3px 16px rgba(0,0,0,0.9), 0 0 3px rgba(0,0,0,0.8)'}}>{p.text}</div>
  );
};

// ---------------------------------------------------------------- handwriting that is "written": revealed left to right with a soft edge
export const Ink: React.FC<{text: string; x: number; y: number; size: number; rot?: number; t: number; a: number; b: number; color?: string; family?: string; fadeA?: number; fadeB?: number}> = ({text, x, y, size, rot = 0, t, a, b, color = '#fff0cf', family = HAND, fadeA = 1e9, fadeB = 1e9 + 1}) => {
  const k = seg(t, a, b); if (k <= 0) return null; const op = 1 - seg(t, fadeA, fadeB); if (op <= 0.001) return null;
  const rv = k * 112 - 6;                                                       // reveal edge in % of the padded box, so the last letter is always complete
  return <div style={{position: 'absolute', left: x, top: y, fontFamily: family, fontWeight: 700, fontSize: size, color, whiteSpace: 'nowrap', padding: `${size * 0.15}px ${size * 0.45}px ${size * 0.2}px ${size * 0.15}px`, margin: `-${size * 0.15}px 0 0 -${size * 0.15}px`, transform: `rotate(${rot}deg)`, transformOrigin: '0 50%', opacity: op, WebkitMaskImage: `linear-gradient(90deg, #000 ${rv}%, transparent ${rv + 7}%)`, maskImage: `linear-gradient(90deg, #000 ${rv}%, transparent ${rv + 7}%)`, textShadow: '0 0 22px rgba(255,190,90,0.55), 0 4px 14px rgba(0,0,0,0.85)'}}>{text}</div>;
};

// ---------------------------------------------------------------- SHOTS
const Dusk: React.FC<{t: number}> = ({t}) => {                                   // 0-4.9 P1 (wide street), pan right, then dive into the dancer
  const pan = sine(t / 4.6), dive = sine(seg(t, 4.0, 4.9));
  const cam: Cam = {s: lerp(lerp(1.0, 1.25, pan), 9, Math.pow(dive, 2.2)), fx: lerp(lerp(0.28, 0.80, pan), 0.83, dive), fy: 0.52};
  const years = ['1', '5', '1', '8'];
  const px = 0.335, py = 0.27; const sxp = (px - cam.fx) * DH * AR_W * cam.s * 0.3 + DW / 2, syp = DH / 2 + (py - 0.5) * 900;
  return (
    <AbsoluteFill>
      <PlateImg src="P1" ar={AR_W} cam={cam} />
      <div style={{position: 'absolute', left: sxp - 270, top: syp, width: 540, textAlign: 'center', fontFamily: FELL, fontSize: 210, letterSpacing: 18, color: '#ffd9a0', textShadow: '0 0 40px rgba(255,170,70,0.75), 0 6px 22px rgba(0,0,0,0.85)', opacity: 1 - seg(t, 3.3, 3.9)}}>
        {years.map((d, i) => <span key={i} style={{opacity: out(seg(t, 0.55 + i * 0.3, 0.95 + i * 0.3)), display: 'inline-block', transform: `translateY(${(1 - out(seg(t, 0.55 + i * 0.3, 0.95 + i * 0.3))) * 18}px)`}}>{d}</span>)}
      </div>
    </AbsoluteFill>
  );
};
const dancerAt = (a: number, b: number, t: number) => { const pan = sine(seg(t, a - 4.0, a - 0.4)), dive = sine(seg(t, a, b)); const sc = lerp(lerp(1.0, 1.25, pan), 9, Math.pow(dive, 2.2)); const fx = lerp(lerp(0.28, 0.8, pan), 0.83, dive); return {x: DW / 2 + (0.836 - fx) * DH * AR_W * sc, y: DH / 2 + 0.03 * DH * sc}; };
const Dancer: React.FC<{t: number}> = ({t}) => {                                 // 4.1-14.7 P2, iris opens from the dive, slow push, handwritten label
  const open = sine(seg(t, 4.1, 4.95)); const push = sine(seg(t, 4.1, 14.5));
  const cam: Cam = {s: lerp(1.12, 1.42, push), fx: lerp(0.60, 0.5, push), fy: lerp(0.56, 0.5, push)};
  const arrow = seg(t, 11.55, 12.15);
  return (
    <AbsoluteFill style={{clipPath: `circle(${open * 1500}px at ${dancerAt(4.0, 4.9, t).x}px ${dancerAt(4.0, 4.9, t).y}px)`}}>
      <PlateImg src="P2" ar={AR_P} cam={cam} />
      <Ink text="Frau Troffea" x={95} y={420} size={165} rot={-5} t={t} a={10.9} b={11.9} />
      <svg width={DW} height={DH} style={{position: 'absolute', left: 0, top: 0, opacity: 1 - seg(t, 13.5, 14.2)}}>
        <path d="M 520 585 C 600 640 640 700 612 790" fill="none" stroke="#fff0cf" strokeWidth={9} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - arrow} style={{filter: 'drop-shadow(0 0 10px rgba(255,170,70,0.7))'}} />
        <path d="M 586 764 L 612 792 L 640 760" fill="none" stroke="#fff0cf" strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" opacity={seg(t, 12.05, 12.2)} />
      </svg>
    </AbsoluteFill>
  );
};
export const Cloak: React.FC<{t: number; a?: number; b?: number}> = ({t, a = 13.25, b = 15.75}) => {                                  // 13.3-15.9 a hooded foreground figure crosses the lens and hides the cut
  const k = seg(t, a, b); if (k <= 0 || k >= 1) return null; const x = lerp(1900, -2000, sine(k) * 0.5 + k * 0.5);
  return (
    <div style={{position: 'absolute', left: x, top: -80, width: 1700, height: DH + 160, filter: 'blur(18px)'}}>
      <svg width={1700} height={DH + 160} viewBox="0 0 1700 2080"><defs><linearGradient id="cl" x1="0" x2="1"><stop offset="0" stopColor="#050406" stopOpacity="0" /><stop offset="0.12" stopColor="#050406" /><stop offset="0.88" stopColor="#0b090a" /><stop offset="1" stopColor="#0b090a" stopOpacity="0" /></linearGradient></defs>
        <path d="M 120 2080 L 260 1100 C 300 760 380 540 560 440 C 600 330 700 280 810 300 C 940 270 1020 360 1040 470 C 1210 560 1300 790 1360 1130 L 1560 2080 Z" fill="url(#cl)" />
        <path d="M 560 440 C 640 380 760 360 860 390 L 1040 470 L 520 500 Z" fill="#171114" opacity="0.7" /></svg>
    </div>
  );
};
const Crowd: React.FC<{t: number}> = ({t}) => {                                  // 14.3-22.0 P3 pan through the crowd, ink counter
  const k = sine(seg(t, 14.3, 21.8)); const cam: Cam = {s: lerp(1.04, 1.28, k), fx: lerp(0.22, 0.64, k), fy: 0.5};
  const swap = seg(t, 19.55, 19.85);
  return (
    <AbsoluteFill>
      <PlateImg src="P3" ar={AR_W} cam={cam} />
      <Ink text="30+" x={86} y={250} size={230} rot={-4} t={t} a={16.15} b={16.7} />
      {swap > 0 && <div style={{position: 'absolute', left: 0, top: 0, width: 1000, height: 600, background: 'rgba(0,0,0,0)', opacity: 0}} />}
      <div style={{position: 'absolute', left: 0, top: 0}}>
        {t >= 19.6 && <Ink text="100s?" x={86} y={470} size={230} rot={-4} t={t} a={19.6} b={20.3} />}
      </div>
    </AbsoluteFill>
  );
};
export const Panel: React.FC<{t: number}> = ({t}) => {                                  // 21.1-21.95 a dark wooden panel slides across (hides the jump to the council room)
  const inK = seg(t, 21.12, 21.52), outK = seg(t, 21.52, 21.95); if (t < 21.1 || t > 21.97) return null;
  const x = t < 21.52 ? lerp(DW + 40, 0, out(inK)) : lerp(0, -DW - 60, sine(outK));
  return <div style={{position: 'absolute', left: x, top: 0, width: DW + 40, height: DH, background: 'repeating-linear-gradient(0deg, #2a190d 0 7px, #34200f 7px 13px, #22140a 13px 21px)', boxShadow: '0 0 90px rgba(0,0,0,0.9)', filter: 'blur(1.2px)'}} />;
};
const WIN = {fx: 406 / 768, fy: 553 / 1376};
const HOLE = "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 768 1376' preserveAspectRatio='none'><path fill-rule='evenodd' fill='white' d='M0 0H768V1376H0Z M322 362H490V746H322Z'/></svg>\")";
const Window: React.FC<{t: number}> = ({t}) => {                                 // 21.5-27.7 council chamber -> dolly through the window -> the square
  const pre = sine(seg(t, 21.5, 24.3)), dk = sine(seg(t, 24.2, 27.0));
  const S = Math.exp(Math.log(5.8) * dk); const s4 = lerp(1.0, 1.25, pre) * S;
  const bend = 0.07 * Math.sin(Math.PI * clamp((t - 24.5) / 2.2));
  const cam4: Cam = {s: s4, fx: WIN.fx, fy: WIN.fy, sx: 0.5, sy: 0.5};
  const cam5: Cam = {s: lerp(1.0, 1.22, sine(seg(t, 24.2, 28.0))), fx: 0.5, fy: 0.5};
  const blur = 16 * (1 - sine(seg(t, 24.5, 26.6))); const bars = Math.pow(S, 0.16);
  const bx = (v: number, c: number) => v + bend * (v - c) * 1.2;
  return (
    <AbsoluteFill>
      <PlateImg src="P5" ar={AR_P} cam={cam5} style={{filter: `blur(${blur}px) brightness(${lerp(0.85, 1.08, dk)})`}} />
      {S < 5.7 && (
        <PlateImg src="P4" ar={AR_P} cam={cam4} mask={HOLE}>
          <svg viewBox="0 0 768 1376" preserveAspectRatio="none" style={{position: 'absolute', inset: 0, width: '100%', height: '100%', transformOrigin: `${WIN.fx * 100}% ${WIN.fy * 100}%`, transform: `scale(${bars})`, opacity: 1 - seg(S, 4.2, 5.6)}}>
            <path d={`M 406 360 Q ${bx(406, 406)} 553 406 748`} stroke="#2a1a0e" strokeWidth={8} fill="none" opacity="0.9" />
            <path d={`M 322 458 Q 406 ${bx(458, 553)} 490 458`} stroke="#2a1a0e" strokeWidth={7} fill="none" opacity="0.9" />
            <rect x={322} y={362} width={168} height={384} fill="rgba(255,236,190,0.45)" opacity={1 - seg(dk, 0.1, 0.55)} />
          </svg>
        </PlateImg>
      )}
      <div style={{position: 'absolute', left: lerp(-500, 1500, seg(t, 25.1, 25.95)), top: -100, width: 260, height: DH + 200, background: 'linear-gradient(90deg, rgba(255,225,160,0), rgba(255,240,200,0.7), rgba(255,255,255,0.85), rgba(255,240,200,0.7), rgba(255,225,160,0))', transform: 'rotate(16deg)', mixBlendMode: 'screen', opacity: clamp(1 - Math.abs(t - 25.5) / 0.7) * 0.85, filter: 'blur(14px)'}} />
    </AbsoluteFill>
  );
};
const Guild: React.FC<{t: number}> = ({t}) => {                                  // 27.35-30.05 P6 revealed by a stepped iris from the fountain, push in
  const step = Math.min(1, (Math.floor(seg(t, 27.35, 27.95) * 6) + 1) / 6) * (t >= 27.35 ? 1 : 0);
  const cam: Cam = {s: lerp(1.0, 1.2, sine(seg(t, 27.35, 30.1))), fx: 0.5, fy: lerp(0.52, 0.46, sine(seg(t, 27.35, 30.1)))};
  const flick = 0.96 + 0.06 * Math.sin(t * 23) * Math.sin(t * 7.3);
  return (
    <AbsoluteFill style={{clipPath: `circle(${step * 1500}px at ${0.52 * DW}px ${0.42 * DH}px)`}}>
      <PlateImg src="P6" ar={AR_P} cam={cam} style={{filter: `brightness(${flick})`}} />
    </AbsoluteFill>
  );
};
export const beats = (() => { const b: number[] = []; let t = 30.15, iv = 0.8; while (t < 32.9) { b.push(t); iv *= 0.95; t += iv; } return b; })();
export const Shoes: React.FC<{t: number}> = ({t}) => {                                  // 30.0-32.9 P8 hard cut, heartbeat pulse, red grade
  let pulse = 0; for (const b of beats) { const d = t - b; if (d >= 0 && d < 0.35) pulse = Math.max(pulse, Math.exp(-d * 11) * Math.sin(Math.min(1, d / 0.05) * Math.PI / 2)); }
  const cam: Cam = {s: lerp(1.0, 1.1, sine(seg(t, 30.0, 33.0))) * (1 + 0.022 * pulse), fx: 0.5, fy: 0.62};
  return <AbsoluteFill><PlateImg src="P8" ar={AR_P} cam={cam} style={{filter: `brightness(${1 + 0.1 * pulse}) saturate(1.1)`}} /></AbsoluteFill>;
};
export const Parchment: React.FC<{t: number; r0?: number; xa?: number; xb?: number; g0?: number}> = ({t, r0 = 32.5, xa = 33.45, xb = 33.8, g0 = 34.85}) => {                              // 32.5-35.4 P7 made in code; the red X is drawn on "banned"
  if (t < r0 - 0.05 || t > g0 + 0.7) return null;
  const rise = out(seg(t, r0, r0 + 0.65)), gone = sine(seg(t, g0, g0 + 0.6)); const y = (1 - rise) * DH, x = -gone * (DW + 80);
  const x1 = seg(t, xa, xa + 0.4), x2 = seg(t, xb, xb + 0.4); const sealK = 1 + 0.04 * Math.sin(t * 9);
  return (
    <div style={{position: 'absolute', left: x, top: y, width: DW, height: DH, overflow: 'hidden', background: '#2a1a10', boxShadow: '-30px 0 90px rgba(0,0,0,0.8)'}}>
      <svg width={DW} height={DH} viewBox={`0 0 ${DW} ${DH}`}>
        <defs>
          <filter id="paper"><feTurbulence type="fractalNoise" baseFrequency="0.012 0.02" numOctaves="5" seed="7" /><feColorMatrix values="0 0 0 0 0.62  0 0 0 0 0.45  0 0 0 0 0.26  0 0 0 1.1 -0.28" /></filter>
          <filter id="fibre"><feTurbulence type="fractalNoise" baseFrequency="0.9 0.04" numOctaves="2" seed="3" /><feColorMatrix values="0 0 0 0 0.3  0 0 0 0 0.2  0 0 0 0 0.1  0 0 0 0.9 -0.25" /></filter>
          <radialGradient id="burn" cx="50%" cy="48%" r="75%"><stop offset="0.5" stopColor="#c8a56e" /><stop offset="0.82" stopColor="#8e6a3c" /><stop offset="1" stopColor="#2b190b" /></radialGradient>
        </defs>
        <path d="M 70 90 Q 330 40 560 85 T 1010 70 L 1030 1840 Q 800 1885 540 1840 T 60 1860 Z" fill="url(#burn)" />
        <rect width={DW} height={DH} filter="url(#paper)" opacity="0.8" /><rect width={DW} height={DH} filter="url(#fibre)" opacity="0.5" />
        {[...Array(15)].map((_, i) => <path key={i} d={`M ${170 + (i % 3) * 8} ${330 + i * 74} q 90 ${i % 2 ? -14 : 14} 180 0 t 190 ${i % 2 ? 10 : -10} t 170 0`} stroke="#3b2815" strokeWidth={5} fill="none" opacity={0.38} strokeLinecap="round" />)}
        <g transform={`translate(790 1530) scale(${sealK})`}><circle r={92} fill="#8b1a14" /><circle r={92} fill="none" stroke="#4d0b08" strokeWidth={8} /><circle r={60} fill="none" stroke="#b33a2c" strokeWidth={6} /><circle cx={-24} cy={-26} r={22} fill="rgba(255,150,120,0.25)" /></g>
        <path d="M 250 520 C 420 760 600 1060 800 1300" stroke="#a0150e" strokeWidth={46} fill="none" strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - x1} style={{filter: 'drop-shadow(0 6px 10px rgba(0,0,0,0.5))'}} />
        <path d="M 820 500 C 640 800 440 1080 230 1330" stroke="#a0150e" strokeWidth={46} fill="none" strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - x2} style={{filter: 'drop-shadow(0 6px 10px rgba(0,0,0,0.5))'}} />
      </svg>
    </div>
  );
};
const Wagons: React.FC<{t: number}> = ({t}) => {                                 // 34.85-41.5 P9
  const k = sine(seg(t, 34.85, 41.5)); const cam: Cam = {s: lerp(1.05, 1.32, k), fx: lerp(0.62, 0.34, k), fy: lerp(0.58, 0.5, k)};
  return <AbsoluteFill><PlateImg src="P9" ar={AR_P} cam={cam} style={{filter: `brightness(${lerp(0.9, 1.14, seg(t, 39.6, 41.4))}) saturate(${lerp(0.9, 1.1, seg(t, 39.6, 41.4))})`}} /></AbsoluteFill>;
};
export const Fog: React.FC<{t: number; a: number}> = ({t, a}) => (
  <AbsoluteFill style={{opacity: a, mixBlendMode: 'screen'}}>
    {[0, 1, 2, 3].map((i) => <div key={i} style={{position: 'absolute', left: ((t * (14 + i * 6) + i * 330) % 1500) - 400, top: 760 + i * 190, width: 900, height: 340, borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(220,230,235,0.5), rgba(220,230,235,0))', filter: 'blur(40px)'}} />)}
  </AbsoluteFill>
);
const Dawn: React.FC<{t: number}> = ({t}) => {                                   // 41.3-45.7 P10 the empty street, one red shoe
  const cam: Cam = {s: lerp(1.0, 1.12, sine(seg(t, 41.3, 45.9))), fx: 0.4, fy: lerp(0.6, 0.64, sine(seg(t, 41.3, 45.9)))};
  return <AbsoluteFill><PlateImg src="P10" ar={AR_P} cam={cam} style={{filter: `brightness(${lerp(1.06, 0.96, seg(t, 41.3, 42.4))}) contrast(1.06)`}} /><Fog t={t} a={0.34} /></AbsoluteFill>;
};
const Theory: React.FC<{t: number}> = ({t}) => {                                 // 45.6-53.0 P1 again, now the words that explain it; ends in the dive back to the dancer
  const pan = sine(seg(t, 45.6, 52.4)), dive = sine(seg(t, 52.2, 53.05));
  const cam: Cam = {s: lerp(lerp(1.0, 1.2, pan), 9, Math.pow(dive, 2.2)), fx: lerp(lerp(0.42, 0.8, pan), 0.83, dive), fy: 0.52};
  const word = (txt: string, a: number, y: number, x: number) => <div style={{position: 'absolute', left: x, top: y, fontFamily: FELL, fontSize: 150, letterSpacing: 14, color: '#f3e3c4', opacity: out(seg(t, a, a + 0.35)) * (1 - seg(t, 52.0, 52.6)), transform: `translateY(${(1 - out(seg(t, a, a + 0.35))) * 22}px)`, textShadow: '0 0 36px rgba(150,190,220,0.6), 0 6px 22px rgba(0,0,0,0.9)'}}>{txt}</div>;
  return <AbsoluteFill><PlateImg src="P1" ar={AR_W} cam={cam} />{word('FEAR', 47.05, 330, 100)}{word('FAMINE', 47.75, 520, 190)}{word('STRESS', 50.05, 710, 150)}</AbsoluteFill>;
};
const Ending: React.FC<{t: number}> = ({t}) => {                                 // 52.4-57.8 P2 returns, pulls out, drains of colour, fades
  const open = sine(seg(t, 52.4, 53.2)); const k = sine(seg(t, 52.4, 57.6));
  const cam: Cam = {s: lerp(1.42, 1.12, k), fx: 0.5, fy: lerp(0.5, 0.55, k)};
  return <AbsoluteFill style={{clipPath: `circle(${open * 1500}px at 540px 960px)`}}><PlateImg src="P2" ar={AR_P} cam={cam} style={{filter: `saturate(${lerp(1, 0.25, seg(t, 53.0, 57.0))}) brightness(${lerp(1, 0.78, seg(t, 53.0, 57.0))})`}} /></AbsoluteFill>;
};

export const Dance: React.FC = () => {
  const f = useCurrentFrame(); const t = f / DANCE_FPS;
  const redA = t < 29.95 ? 0 : t < 30.6 ? 0.34 * seg(t, 29.95, 30.6) : t < 34.7 ? 0.34 : 0.34 * (1 - seg(t, 34.7, 36.2));
  const flash = t >= 30.0 && t < 30.14 ? 0.55 * (1 - (t - 30.0) / 0.14) : 0;
  const lightLeak = clamp(1 - Math.abs(t - 41.4) / 0.4) * 0.38;
  const fadeOut = seg(t, 56.55, 57.7);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {t < 5.0 && <Dusk t={t} />}
      {t >= 4.1 && t < 14.8 && <Dancer t={t} />}
      {t >= 14.3 && t < 22.1 && <Crowd t={t} />}
      <Cloak t={t} />
      {t >= 21.4 && t < 27.8 && <Window t={t} />}
      <Panel t={t} />
      {t >= 27.3 && t < 30.05 && <Guild t={t} />}
      {t >= 30.0 && t < 33.1 && <Shoes t={t} />}
      <Parchment t={t} />
      {t >= 34.8 && t < 41.6 && <Wagons t={t} />}
      {t >= 41.3 && t < 45.7 && <Dawn t={t} />}
      {t >= 45.6 && t < 53.1 && <Theory t={t} />}
      {t >= 52.4 && <Ending t={t} />}
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 48%, rgba(0,0,0,${0.5 + 0.2 * seg(t, 53, 57)}) 100%)`}} />
      <AbsoluteFill style={{background: 'rgb(185,24,16)', opacity: redA, mixBlendMode: 'soft-light'}} />
      <AbsoluteFill style={{background: 'rgb(150,10,6)', opacity: redA * 0.4, mixBlendMode: 'multiply'}} />
      <AbsoluteFill style={{background: '#fff', opacity: flash}} />
      <AbsoluteFill style={{background: 'rgb(255,226,170)', opacity: lightLeak, mixBlendMode: 'screen'}} />
      <Caption t={t} />
      <AbsoluteFill style={{background: '#000', opacity: fadeOut}} />
    </AbsoluteFill>
  );
};
