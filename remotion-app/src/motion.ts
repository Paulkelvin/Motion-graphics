import {Easing} from 'remotion';
import type {El, Track} from './types';

/** Unit step response of a damped oscillator (matches va/fit.py spring()). t in seconds. */
export const springAnalytic = (t: number, zeta: number, omega: number): number => {
  t = Math.max(t, 0);
  if (zeta < 1) {
    const wd = omega * Math.sqrt(1 - zeta * zeta);
    return 1 - Math.exp(-zeta * omega * t) * (Math.cos(wd * t) + ((zeta * omega) / wd) * Math.sin(wd * t));
  }
  const z = Math.max(zeta, 1.0001);
  const s = omega * Math.sqrt(z * z - 1);
  const r1 = -omega * z + s, r2 = -omega * z - s;
  return 1 - (r2 * Math.exp(r1 * t) - r1 * Math.exp(r2 * t)) / (r2 - r1);
};

const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));

export const progress = (t: Track, frame: number, fps: number): number => {
  if (t.model === 'spring') return springAnalytic((frame - t.fit_start) / fps, t.zeta!, t.omega!);
  const x = clamp((frame - t.fit_start) / (t.fit_duration || 1), 0, 1);
  const [a, b, c, d] = t.bezier!;
  return Easing.bezier(a, b, c, d)(x);
};

/** Value of one property at a frame: initial value, then each fitted segment in order. */
export const valueAt = (el: El, prop: Track['prop'], frame: number, fps: number): number => {
  let v = el.init[prop] ?? (prop === 'scale' || prop === 'opacity' ? 1 : 0);
  const trs = el.tracks.filter((t) => t.prop === prop).sort((a, b) => a.start - b.start);
  for (const t of trs) {
    if (frame < Math.min(t.start, t.fit_start)) break;
    if (frame >= t.end) { v = t.to; continue; }
    v = t.from + (t.to - t.from) * progress(t, frame, fps);
    break;
  }
  return v;
};
