import React from 'react';
import {AbsoluteFill, Easing, useCurrentFrame, useVideoConfig} from 'remotion';
import type {El, SceneT, Spec} from './types';
import {valueAt} from './motion';

const Element: React.FC<{el: El}> = ({el}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (frame < el.range[0] || frame > el.range[1]) return null;
  const x = valueAt(el, 'x', frame, fps), y = valueAt(el, 'y', frame, fps);
  const s = valueAt(el, 'scale', frame, fps), o = valueAt(el, 'opacity', frame, fps), r = valueAt(el, 'rotation', frame, fps);
  const base: React.CSSProperties = {
    position: 'absolute', left: x, top: y, transform: `translate(-50%, -50%) rotate(${r}deg) scale(${s})`, opacity: Math.max(0, Math.min(1, o)),
  };
  if (el.kind === 'text') {
    return (
      <div style={{...base, color: el.color, fontSize: el.fontSize, fontFamily: el.fontFamily ?? 'sans-serif', fontWeight: el.fontWeight ?? 700, whiteSpace: 'nowrap', lineHeight: 1}}>
        {el.text}
      </div>
    );
  }
  return <div style={{...base, width: el.w, height: el.h, background: el.color, borderRadius: el.kind === 'ellipse' ? '50%' : el.radius ?? 0}} />;
};

const Scene: React.FC<{sc: SceneT; els: El[]}> = ({sc, els}) => {
  const frame = useCurrentFrame();
  if (frame < sc.start || frame > sc.end) return null;
  let opacity = 1;
  const t = sc.transitionIn;
  if (t) {
    const x = Math.min(1, Math.max(0, (frame - (t.fit_start ?? t.start)) / (t.fit_duration ?? Math.max(1, t.end - t.start))));
    opacity = t.bezier ? Easing.bezier(t.bezier[0], t.bezier[1], t.bezier[2], t.bezier[3])(x) : x;
  }
  return (
    <AbsoluteFill style={{background: sc.bg, opacity}}>
      {els.map((e) => <Element key={e.id} el={e} />)}
    </AbsoluteFill>
  );
};

export const StyleDriven: React.FC<Spec> = (spec) => {
  const owner = (e: El) => {
    let k = 0;
    spec.scenes.forEach((s, i) => { if (s.start <= e.range[0]) k = i; });
    return k;
  };
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {spec.scenes.map((sc, i) => <Scene key={sc.id} sc={sc} els={spec.elements.filter((e) => owner(e) === i)} />)}
    </AbsoluteFill>
  );
};
