export type Track = {
  prop: 'x' | 'y' | 'scale' | 'opacity' | 'rotation';
  start: number; end: number; from: number; to: number;
  model: 'bezier' | 'spring';
  bezier?: number[]; fit_start: number; fit_duration?: number;
  zeta?: number; omega?: number;
};
export type El = {
  id: string; kind: 'rect' | 'ellipse' | 'text'; color: string; w: number; h: number; range: [number, number];
  init: Record<string, number>; tracks: Track[]; text?: string; fontFamily?: string; fontSize?: number; fontWeight?: number; radius?: number;
};
export type SceneT = {
  id: number; start: number; end: number; bg: string;
  transitionIn?: {type: 'dissolve'; start: number; end: number; bezier?: number[]; fit_start?: number; fit_duration?: number};
};
export type Spec = {
  meta: {fps: number; width: number; height: number; durationInFrames: number};
  scenes: SceneT[]; elements: El[];
};
