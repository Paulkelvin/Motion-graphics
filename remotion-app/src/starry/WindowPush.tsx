import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';

// Demo of the "dolly through a window" move: a dim room, a small window, the view outside soft and out of focus;
// the camera pushes in, the view comes into focus, the lattice bends (barrel distortion) and sweeps past, a flare crosses,
// and we are outside. Pure layers + one camera curve. 16:9 picture centred in a 9:16 frame.
export const WP_FRAMES = 165, WP_W = 720, WP_H = 1280;
const PW = 720, PH = 416, CX = 360, CY = 196;                       // picture window and window centre
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const sine = (x: number) => 0.5 - 0.5 * Math.cos(Math.PI * clamp(x));   // ease in-out
const seed = (n: number) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };

const Lattice: React.FC<{k: number}> = ({k}) => {
  // window opening 240 x 170 around (CX, CY); bars curve outward by k (barrel distortion)
  const x0 = CX - 120, x1 = CX + 120, y0 = CY - 85, y1 = CY + 85, T = 7;
  const bow = (v: number, c: number) => v + k * (v - c) * 0.9;
  const vbars = [x0, CX - 40, CX + 40, x1].map((x) => <path key={x} d={`M ${x} ${y0} Q ${bow(x, CX)} ${CY} ${x} ${y1}`} stroke="#1a1410" strokeWidth={x === x0 || x === x1 ? 14 : T} fill="none" />);
  const hbars = [y0, CY, y1].map((y) => <path key={y} d={`M ${x0} ${y} Q ${CX} ${bow(y, CY)} ${x1} ${y}`} stroke="#1a1410" strokeWidth={y === y0 || y === y1 ? 14 : T} fill="none" />);
  const hi = [x0 + 3, x1 - 3].map((x) => <path key={'h' + x} d={`M ${x} ${y0} Q ${bow(x, CX)} ${CY} ${x} ${y1}`} stroke="#8a5a34" strokeWidth={2} fill="none" opacity={0.7} />);
  return <svg width={PW} height={PH} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>{vbars}{hbars}{hi}</svg>;
};
const Shutter: React.FC<{side: -1 | 1}> = ({side}) => {
  const w = 74, x = side < 0 ? CX - 120 - w - 6 : CX + 120 + 6, y = CY - 92, h = 184;
  return (
    <svg width={PW} height={PH} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
      <rect x={x} y={y} width={w} height={h} fill="#6a4426" stroke="#2a1a0e" strokeWidth={4} />
      {[...Array(15)].map((_, i) => <line key={i} x1={x + 6} x2={x + w - 6} y1={y + 10 + i * 11.6} y2={y + 14 + i * 11.6} stroke={i % 2 ? '#8a5c34' : '#2a1a0e'} strokeWidth={3} />)}
    </svg>
  );
};

export const WindowPush: React.FC = () => {
  const f = useCurrentFrame(); const t = f / 30;
  const m = sine((t - 1.2) / 2.6);                                  // the dolly: ease-in-out, 1.2 s to 3.8 s
  const lnS = Math.log(9) * m;                                       // up to 9x
  const S = Math.exp(lnS);
  const drift = 1 + 0.05 * sine(t / 1.2);                            // a slow creep before the move
  const sInterior = S * drift, sLattice = Math.exp(lnS * 1.14) * drift;
  const sExt = 1 + 0.42 * m + 0.06 * sine((t - 3.8) / 1.3);          // far view grows slower (parallax)
  const blur = 13 * (1 - sine((t - 1.4) / 1.5));                     // out of focus -> in focus
  const k = 0.20 * Math.sin(Math.PI * clamp((t - 1.5) / 2.3));       // lens barrel only during the move
  const exposure = 0.78 + 0.35 * sine((t - 1.8) / 2.2);              // the world outside is bright
  const flareX = -200 + 1100 * clamp((t - 2.15) / 0.85);             // diagonal light streak crossing
  const interiorFade = 1 - clamp((S - 4.8) / 3);                     // the room leaves the frame
  const bars = clamp((S - 1.0) / 0.1);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <div style={{position: 'absolute', left: 0, top: 432, width: PW, height: PH, overflow: 'hidden', background: '#02050a'}}>
        {/* exterior: far view */}
        <div style={{position: 'absolute', inset: 0, transformOrigin: `${CX}px ${CY}px`, transform: `scale(${sExt})`, filter: `blur(${blur}px) brightness(${exposure}) saturate(1.1)`}}>
          <Img src={staticFile('lr/L_exterior.png')} style={{position: 'absolute', left: -20, top: -30, width: PW + 40, height: PH + 60, objectFit: 'cover'}} />
        </div>
        {/* glass haze: a soft glow over the pane that clears as we approach */}
        <div style={{position: 'absolute', left: CX - 120, top: CY - 85, width: 240, height: 170, transformOrigin: `${CX}px ${CY}px`, transform: `translate(${0}px, 0) scale(1)`, background: 'rgba(210,225,235,0.18)', opacity: 0, pointerEvents: 'none'}} />
        {/* interior wall, sill and bed, with a hole for the window */}
        <div style={{position: 'absolute', inset: 0, transformOrigin: `${CX}px ${CY}px`, transform: `scale(${sInterior})`, opacity: interiorFade}}>
          <svg width={PW} height={PH} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
            <defs>
              <radialGradient id="wall" cx="50%" cy="42%" r="75%"><stop offset="0" stopColor="#1b2128" /><stop offset="0.55" stopColor="#0a0e13" /><stop offset="1" stopColor="#020407" /></radialGradient>
              <linearGradient id="bed" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#8b97a6" /><stop offset="1" stopColor="#1a2230" /></linearGradient>
            </defs>
            <path fillRule="evenodd" fill="url(#wall)" d={`M -3000 -3000 H 3000 V 3000 H -3000 Z M ${CX - 120} ${CY - 85} H ${CX + 120} V ${CY + 85} H ${CX - 120} Z`} />
            <rect x={CX - 138} y={CY + 85} width={276} height={14} fill="#4a3220" />
            <path d={`M ${CX - 260} ${PH + 60} L ${CX - 200} ${CY + 130} Q ${CX} ${CY + 112} ${CX + 200} ${CY + 130} L ${CX + 260} ${PH + 60} Z`} fill="url(#bed)" opacity={0.9} />
            <ellipse cx={CX + 40} cy={CY + 150} rx={52} ry={20} fill="#c9b8a4" opacity={0.85} />
            {[...Array(26)].map((_, i) => <circle key={i} cx={seed(i) * PW} cy={seed(i + 40) * PH} r={0.8 + seed(i + 80) * 1.2} fill="#cfe0ee" opacity={0.25 + 0.4 * seed(i + 120)} />)}
          </svg>
          <Shutter side={-1} /><Shutter side={1} />
        </div>
        {/* lattice: scales faster than the room and bends during the move */}
        <div style={{position: 'absolute', inset: 0, transformOrigin: `${CX}px ${CY}px`, transform: `scale(${sLattice})`, opacity: bars * clamp(1 - (sLattice - 6) / 5)}}><Lattice k={k} /></div>
        {/* flare streak and bloom */}
        <div style={{position: 'absolute', left: flareX, top: -80, width: 150, height: PH + 160, background: 'linear-gradient(90deg, rgba(120,220,255,0), rgba(170,235,255,0.55), rgba(255,255,255,0.8), rgba(170,235,255,0.55), rgba(120,220,255,0))', transform: 'rotate(18deg)', mixBlendMode: 'screen', opacity: clamp(1 - Math.abs(t - 2.6) / 0.9) * 0.9, filter: 'blur(6px)'}} />
        <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at 50% 48%, rgba(255,255,255,${0.22 * Math.sin(Math.PI * clamp((t - 1.8) / 2.0))}), rgba(255,255,255,0) 60%)`, mixBlendMode: 'screen'}} />
        {/* vignette */}
        <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) ${40 + 25 * m}%, rgba(0,0,0,${0.62 - 0.3 * m}) 100%)`}} />
      </div>
    </AbsoluteFill>
  );
};
