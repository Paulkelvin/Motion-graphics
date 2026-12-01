import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import path from '../../public/orbit_path.json';

// A dotted white ring (vertical, reel size) with one small white ball travelling along it. Nothing else.
export const ORBIT_FRAMES = 600;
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
  const ang = (path as any).angles[Math.min(f, ORBIT_FRAMES - 1)];          // from scripts/orbit_motion_sound.py: fast at the bottom, hesitates on the climb, crawls over the top
  const ball = [CX + RX * Math.sin(ang), CY - RY * Math.cos(ang)];
  return (
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, #0f2c36 0%, #071820 60%, #030b10 100%)'}}>
      <svg width={W} height={H}>
        {[...Array(N)].map((_, i) => { const p = at((i / N) * L - L / 4); const d = Math.hypot(p[0] - ball[0], p[1] - ball[1]); const glow = Math.exp(-((d / 38) ** 2)); return <circle key={i} cx={p[0]} cy={p[1]} r={3.6 + 2.2 * glow} fill="#ffffff" opacity={0.85 + 0.15 * glow} />; })}
        <circle cx={ball[0]} cy={ball[1]} r={19} fill="#ffffff" opacity={0.18} />
        <circle cx={ball[0]} cy={ball[1]} r={11} fill="#ffffff" style={{filter: 'drop-shadow(0 0 10px rgba(255,255,255,0.9))'}} />
      </svg>
    </AbsoluteFill>
  );
};
