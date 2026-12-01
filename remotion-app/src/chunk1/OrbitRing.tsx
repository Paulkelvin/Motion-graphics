import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';

// A dotted white ring (vertical, reel size) with one small white ball travelling along it. Nothing else.
export const ORBIT_FRAMES = 180;
const W = 720, H = 1280, CX = W / 2, CY = H / 2, RX = 250, RY = 430;
const pt = (a: number) => [CX + RX * Math.cos(a), CY + RY * Math.sin(a)];
export const OrbitRing: React.FC = () => {
  const f = useCurrentFrame();
  const N = 120;
  // dots spaced evenly by arc length
  const samples = [...Array(2001)].map((_, i) => { const a = (i / 2000) * Math.PI * 2; return {a, p: pt(a)}; });
  const cum = [0]; for (let i = 1; i < samples.length; i++) cum.push(cum[i - 1] + Math.hypot(samples[i].p[0] - samples[i - 1].p[0], samples[i].p[1] - samples[i - 1].p[1]));
  const L = cum[cum.length - 1];
  const at = (s: number) => { s = ((s % L) + L) % L; let lo = 0, hi = cum.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (cum[m] <= s) lo = m; else hi = m; } return samples[lo].p; };
  const ball = at((f / ORBIT_FRAMES) * L - L / 4);                 // one lap per loop, starting at the top
  return (
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, #0f2c36 0%, #071820 60%, #030b10 100%)'}}>
      <svg width={W} height={H}>
        {[...Array(N)].map((_, i) => { const p = at((i / N) * L - L / 4); return <circle key={i} cx={p[0]} cy={p[1]} r={3.6} fill="#ffffff" opacity={0.92} />; })}
        <circle cx={ball[0]} cy={ball[1]} r={19} fill="#ffffff" opacity={0.18} />
        <circle cx={ball[0]} cy={ball[1]} r={11} fill="#ffffff" style={{filter: 'drop-shadow(0 0 10px rgba(255,255,255,0.9))'}} />
      </svg>
    </AbsoluteFill>
  );
};
