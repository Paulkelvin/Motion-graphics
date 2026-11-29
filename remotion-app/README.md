# remotion-app

- `src/StyleDriven.tsx` renders any `render-spec.json` produced by `python -m va spec <id>` (scenes, dissolves, elements with fitted bezier/spring tracks).
- `src/GroundTruth.tsx` is a clip with KNOWN motion (truth: `groundtruth.json`) used to calibrate the analysis (`scripts/selftest.sh`).
- Render a spec: `npx remotion render src/index.ts StyleDriven out.mp4 --props=../analysis/<id>/render-spec.json`
