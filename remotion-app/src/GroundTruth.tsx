import React from 'react';
import {AbsoluteFill, Easing, interpolate, spring, useCurrentFrame} from 'remotion';

// Hand-authored clip with KNOWN parameters. Truth table: ../groundtruth.json
const FPS = 30;
const bz = (a: number, b: number, c: number, d: number, f: number, s: number, e: number) =>
  Easing.bezier(a, b, c, d)(Math.min(1, Math.max(0, (f - s) / (e - s))));
const lin = (f: number, s: number, e: number) => Math.min(1, Math.max(0, (f - s) / (e - s)));
const box = (cx: number, cy: number, w: number, h: number, extra: React.CSSProperties): React.CSSProperties => ({
  position: 'absolute', left: cx, top: cy, width: w, height: h, ...extra,
});

export const GroundTruth: React.FC = () => {
  const f = useCurrentFrame();
  const sc = (start: number, cfg: object) => spring({frame: f - start, fps: FPS, config: cfg});
  // Scene A (0-44)
  const sqX = 200 + 680 * bz(0.16, 1, 0.3, 1, f, 6, 24);
  const sqO = lin(f, 4, 10);
  const circ = [[300, 10, '#ffd23f'], [540, 13, '#3bceac'], [780, 16, '#0ead69']] as const;
  const tp = bz(0.42, 0, 0.58, 1, f, 12, 24);
  // Scene B (45-74)
  const wS = sc(47, {damping: 14, stiffness: 300, mass: 1});
  const slX = 540 + 860 * bz(0.7, 0, 0.84, 0, f, 52, 62);
  const slO = lin(f, 46, 49);
  // Scene C (65-104) dissolves in over frames 65-75
  const cOp = lin(f, 65, 75);
  const rot = 45 * bz(0.65, 0, 0.35, 1, f, 80, 95);
  const barO = lin(f, 78, 80);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {f <= 44 && (
        <AbsoluteFill style={{background: '#101018'}}>
          <div style={box(sqX, 600, 160, 160, {background: '#ff4d2e', opacity: sqO, transform: 'translate(-50%,-50%)'})} />
          {circ.map(([x, s, c]) => (
            <div key={x} style={box(x, 1000, 120, 120, {background: c, borderRadius: '50%', transform: `translate(-50%,-50%) scale(${sc(s, {damping: 12, stiffness: 180, mass: 0.8})})`})} />
          ))}
          <div style={{position: 'absolute', left: 540, top: 1400 + 40 * (1 - tp), transform: 'translate(-50%,-50%)', color: '#fff', fontSize: 140, fontWeight: 700, fontFamily: 'sans-serif', lineHeight: 1, whiteSpace: 'nowrap', opacity: tp}}>HELLO</div>
        </AbsoluteFill>
      )}
      {f >= 45 && f <= 74 && (
        <AbsoluteFill style={{background: '#2e5cff'}}>
          <div style={box(540, 700, 300, 300, {background: '#ffffff', borderRadius: '50%', transform: `translate(-50%,-50%) scale(${wS})`})} />
          <div style={box(slX, 1300, 200, 120, {background: '#ffffff', opacity: slO, transform: 'translate(-50%,-50%)'})} />
        </AbsoluteFill>
      )}
      {f >= 65 && (
        <AbsoluteFill style={{background: '#0b0b12', opacity: cOp}}>
          <div style={box(540, 960, 300, 120, {background: '#3bceac', opacity: barO, transform: `translate(-50%,-50%) rotate(${rot}deg)`})} />
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
