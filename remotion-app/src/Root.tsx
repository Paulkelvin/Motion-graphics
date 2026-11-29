import {Composition, useCurrentFrame, interpolate, Easing, AbsoluteFill} from 'remotion';
const Smoke = () => {
  const f = useCurrentFrame();
  const x = interpolate(f, [0, 30], [0, 800], {easing: Easing.bezier(0.16, 1, 0.3, 1), extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{background: '#111'}}><div style={{position:'absolute',left:x,top:400,width:100,height:100,background:'#ff4d2e'}}/></AbsoluteFill>;
};
export const Root = () => <Composition id="Smoke" component={Smoke} durationInFrames={30} fps={30} width={1080} height={1920} />;
