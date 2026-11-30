import React from 'react';
import {AbsoluteFill, useCurrentFrame, Sequence} from 'remotion';
import spec from '../public/kit-spec.json';

// Replays the per-frame curves MEASURED from the reference (so cadence - 20 fps repeats, 3-frame holds - is reproduced exactly)
// on neutral plates. The kit's own geometry (silhouette shape, circle, card, stroke) is original.
const at = (arr: number[], f: number) => arr[Math.max(0, Math.min(arr.length - 1, f))];
const W = 720, H = 1280;

/** frame -> frame that is actually shown when the clip plays at 20 fps (every third frame repeats the previous) */
export const cadence20 = (f: number) => f - (f % 3 === 1 ? 1 : 0);

const PlateA: React.FC = () => (
  <AbsoluteFill style={{background: 'linear-gradient(160deg,#16243d,#0c1424)'}}>
    <div style={{position: 'absolute', left: 80, top: 160, width: 300, height: 40, background: '#3b5a8a'}} />
    <div style={{position: 'absolute', left: 80, top: 240, width: 460, height: 24, background: '#2c4468'}} />
    <div style={{position: 'absolute', left: 80, top: 300, width: 380, height: 24, background: '#2c4468'}} />
  </AbsoluteFill>
);
const PlateB: React.FC = () => (
  <AbsoluteFill style={{background: 'linear-gradient(20deg,#7a3a1a,#d98a3d)'}}>
    <div style={{position: 'absolute', left: 140, top: 420, width: 440, height: 440, borderRadius: '50%', background: '#2a6f6a'}} />
    <div style={{position: 'absolute', left: 0, top: 900, width: W, height: 120, background: '#3a1d10'}} />
  </AbsoluteFill>
);

// original hooded-figure silhouette (head + hood + shoulders), drawn in a 100x100 box, widest at the bottom
const Hood: React.FC<{fill: string}> = ({fill}) => (
  <svg viewBox="0 0 100 100" preserveAspectRatio="none" style={{width: '100%', height: '100%'}}>
    <path d="M50 0 C66 0 74 14 74 30 C74 44 80 50 92 58 C100 63 100 70 100 78 L100 100 L0 100 L0 78 C0 70 0 63 8 58 C20 50 26 44 26 30 C26 14 34 0 50 0 Z" fill={fill} />
  </svg>
);

const Silhouette: React.FC<{f: number}> = ({f}) => {
  const sp = spec.silhouette; const h = at(sp.height, f); const a = at(sp.fill_alpha, f);
  const grown = h / 0.76;                                   // 1 = fully grown (measured: peaks at 76% of frame height)
  const width = Math.min(1.15 * W * Math.pow(Math.max(grown, 0), 0.7), 1.15 * W);   // measured: area grows ~ size^1.5, so it widens as it rises
  return (
    <AbsoluteFill>
      <PlateA />
      <AbsoluteFill style={{opacity: Math.max(0, 1 - a)}}><PlateB /></AbsoluteFill>
      <div style={{position: 'absolute', left: W / 2 - width / 2, bottom: 0, width, height: H * h, opacity: a}}>
        <Hood fill="#ffffff" />
      </div>
    </AbsoluteFill>
  );
};

const PushUp: React.FC<{f: number}> = ({f}) => {
  const seam = at(spec.pushup.seam, f); // 1 = incoming below the frame, 0 = settled
  const y = seam * H;
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: 0, top: -(1 - seam) * H, width: W, height: H}}><PlateA /></div>
      <div style={{position: 'absolute', left: 0, top: y, width: W, height: H}}><PlateB /></div>
    </AbsoluteFill>
  );
};

/** circular reveal from the top: radius solved so the revealed area matches the measured fraction at every frame */
const areaOfDisc = (cy: number, R: number) => {
  let a = 0; const n = 144;
  for (let i = 0; i < n; i++) {
    const x = ((i + 0.5) / n) * W - W / 2;
    const d = R * R - x * x;
    if (d > 0) a += Math.max(0, Math.min(H, cy + Math.sqrt(d))) / H / n;
  }
  return a;
};
const Iris: React.FC<{f: number}> = ({f}) => {
  const target = at(spec.iris.area, f);
  const cy = -0.35 * H;
  let lo = 0, hi = 4 * H;
  for (let k = 0; k < 40; k++) { const mid = (lo + hi) / 2; if (areaOfDisc(cy, mid) < target) lo = mid; else hi = mid; }
  const R = (lo + hi) / 2;
  return (
    <AbsoluteFill>
      <PlateA />
      <AbsoluteFill style={{clipPath: `circle(${R}px at ${W / 2}px ${cy}px)`}}><PlateB /></AbsoluteFill>
    </AbsoluteFill>
  );
};

const Card: React.FC<{f: number}> = ({f}) => {
  const left = at(spec.card.left, f);
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', inset: 0, background: '#0d0f14'}} />
      <div style={{position: 'absolute', left: left * W, top: H * 0.06, width: W * 0.42, height: H * 0.22, background: '#e9e9e9', border: '4px solid #b00'}} />
    </AbsoluteFill>
  );
};

const Stroke: React.FC<{f: number}> = ({f}) => {
  const p = at(spec.stroke.progress, f);
  const rx = 150, ry = 46, c = Math.PI * (3 * (rx + ry) - Math.sqrt((3 * rx + ry) * (rx + 3 * ry)));
  return (
    <AbsoluteFill style={{background: '#f2f2f2'}}>
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <ellipse cx={W * 0.62} cy={H * 0.5} rx={rx} ry={ry} fill="none" stroke="#d01030" strokeWidth={6} strokeLinecap="round"
          strokeDasharray={c} strokeDashoffset={c * (1 - p)} transform={`rotate(-90 ${W * 0.62} ${H * 0.5})`} />
      </svg>
    </AbsoluteFill>
  );
};

const Flash: React.FC<{f: number}> = ({f}) => {
  const a = at(spec.flash.tint, f);
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', inset: 0, filter: `saturate(${0.1 + 0.9 * a})`}}><PlateB /></div>
      <AbsoluteFill style={{background: '#ff0a1a', opacity: 0.75 * a, mixBlendMode: 'multiply'}} />
      <AbsoluteFill style={{background: '#ff2030', opacity: 0.25 * a}} />
    </AbsoluteFill>
  );
};

const SEG = 56;                 // frames per demo segment
const LEAD = 6;                 // plate shown before the move starts
export const Kit: React.FC = () => {
  const frame = useCurrentFrame();
  const parts: [string, React.FC<{f: number}>][] = [['silhouette', Silhouette], ['pushup', PushUp], ['iris', Iris], ['card', Card], ['stroke', Stroke], ['flash', Flash]];
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {parts.map(([k, C], i) => (
        <Sequence key={k} from={i * SEG} durationInFrames={SEG}>
          <Part C={C} lead={LEAD} start={i * SEG} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
const Part: React.FC<{C: React.FC<{f: number}>; lead: number; start: number}> = ({C, lead}) => {
  const local = useCurrentFrame();
  return <C f={local - lead} />;
};
export const KIT_FRAMES = 6 * SEG;
export const KIT_LEAD = LEAD;
export const KIT_SEG = SEG;
