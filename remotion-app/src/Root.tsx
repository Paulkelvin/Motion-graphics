import React from 'react';
import {Composition} from 'remotion';
import {GroundTruth} from './GroundTruth';
import {StyleDriven} from './StyleDriven';
import type {Spec} from './types';

const empty: Spec = {meta: {fps: 30, width: 1080, height: 1920, durationInFrames: 30}, scenes: [], elements: []};

export const Root: React.FC = () => (
  <>
    <Composition id="GroundTruth" component={GroundTruth} durationInFrames={105} fps={30} width={1080} height={1920} />
    <Composition id="StyleDriven" component={StyleDriven} durationInFrames={30} fps={30} width={1080} height={1920}
      defaultProps={empty}
      calculateMetadata={({props}) => ({durationInFrames: props.meta.durationInFrames, fps: props.meta.fps, width: props.meta.width, height: props.meta.height})} />
  </>
);
