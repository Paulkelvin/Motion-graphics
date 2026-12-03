import React from 'react';
import {Composition} from 'remotion';
import {GroundTruth} from './GroundTruth';
import {StyleDriven} from './StyleDriven';
import type {Spec} from './types';
import {Kit, KIT_FRAMES} from './Kit';
import {Chunk1, C1_FRAMES} from './chunk1/Chunk1';
import {Chunk1B, C1B_FRAMES} from './chunk1/Chunk1b';
import {Chunk1C, C1C_FRAMES} from './chunk1/Chunk1c';
import {OrbitRing, ORBIT_FRAMES} from './chunk1/OrbitRing';
import {WindowPush, WP_FRAMES, WP_W, WP_H} from './starry/WindowPush';
import {Dance, DANCE_FRAMES, DANCE_FPS, DW, DH} from './dance/Dance';
import {Dance2, DANCE2_FRAMES} from './dance/Dance2';
import {Dance3, DANCE3_FRAMES} from './dance/Dance3';
import {Dance4, DANCE4_FRAMES} from './dance/Dance4';
import {Starry, STARRY_FRAMES, STARRY_FPS, SW, SH} from './starry/Starry';
import {LanternRider, SkyOnly, SKY_FRAMES, LR_FRAMES, LR_FPS, LR_W, LR_H} from './starry/LanternRider';

const empty: Spec = {meta: {fps: 30, width: 1080, height: 1920, durationInFrames: 30}, scenes: [], elements: []};

export const Root: React.FC = () => (
  <>
    <Composition id="GroundTruth" component={GroundTruth} durationInFrames={105} fps={30} width={1080} height={1920} />
    <Composition id="Chunk1" component={Chunk1} durationInFrames={C1_FRAMES} fps={30} width={720} height={1280} />
    <Composition id="Chunk1B" component={Chunk1B} durationInFrames={C1B_FRAMES} fps={30} width={720} height={1280} />
    <Composition id="Chunk1C" component={Chunk1C} durationInFrames={C1C_FRAMES} fps={30} width={720} height={1280} />
    <Composition id="OrbitRing" component={OrbitRing} durationInFrames={ORBIT_FRAMES} fps={30} width={720} height={1280} />
    <Composition id="Starry" component={Starry} durationInFrames={STARRY_FRAMES} fps={STARRY_FPS} width={SW} height={SH} />
    <Composition id="LanternRider" component={LanternRider} durationInFrames={LR_FRAMES} fps={LR_FPS} width={LR_W} height={LR_H} />
    <Composition id="SkyOnly" component={SkyOnly} durationInFrames={SKY_FRAMES} fps={LR_FPS} width={LR_W} height={LR_H} />
    <Composition id="WindowPush" component={WindowPush} durationInFrames={WP_FRAMES} fps={30} width={WP_W} height={WP_H} />
    <Composition id="Dance" component={Dance} durationInFrames={DANCE_FRAMES} fps={DANCE_FPS} width={DW} height={DH} />
    <Composition id="Dance4" component={Dance4} durationInFrames={DANCE4_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="Dance3" component={Dance3} durationInFrames={DANCE3_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="Dance2" component={Dance2} durationInFrames={DANCE2_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="KitDemo" component={Kit} durationInFrames={KIT_FRAMES} fps={30} width={720} height={1280} />
    <Composition id="StyleDriven" component={StyleDriven} durationInFrames={30} fps={30} width={1080} height={1920}
      defaultProps={empty}
      calculateMetadata={({props}) => ({durationInFrames: props.meta.durationInFrames, fps: props.meta.fps, width: props.meta.width, height: props.meta.height})} />
  </>
);
