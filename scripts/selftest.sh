#!/usr/bin/env bash
# Full ground-truth regression: render a clip with KNOWN motion, recover it, rebuild it from the recovered spec, compare.
# Passing means the toolchain, the measurements and the verification loop all work. Takes ~2 minutes.
set -euo pipefail
cd "$(dirname "$0")/.."
. .venv/bin/activate
export PYTHONWARNINGS=ignore
mkdir -p out inputs analysis/gt
python scripts/make_gt_audio.py out/gt_audio.wav
(cd remotion-app && npx remotion render src/index.ts GroundTruth ../out/gt_silent.mp4 >/dev/null)
ffmpeg -y -v error -i out/gt_silent.mp4 -i out/gt_audio.wav -c:v copy -c:a aac -shortest inputs/gt.mp4
cp remotion-app/gt_elements.json analysis/gt/elements.json
python -m va ingest inputs/gt.mp4 gt >/dev/null
cp remotion-app/gt_elements.json analysis/gt/elements.json
python -m va cuts gt >/dev/null && python -m va audio gt --model tiny >/dev/null 2>&1 && python -m va sync gt >/dev/null
python -m va visual gt >/dev/null 2>&1 && python -m va transitions gt >/dev/null && python -m va track gt >/dev/null
echo "== 1. does the analysis recover the known truth? =="
python scripts/calibrate_gt.py
echo "== 2. does a rebuild from the recovered spec match the original? =="
python -m va spec gt >/dev/null && python -m va sfx gt >/dev/null
(cd remotion-app && npx remotion render src/index.ts StyleDriven ../out/rebuild_silent.mp4 --props=../analysis/gt/render-spec.json >/dev/null)
ffmpeg -y -v error -i out/rebuild_silent.mp4 -i analysis/gt/sfx_placeholder.wav -c:v copy -c:a aac -shortest inputs/gt_rebuild.mp4
python -m va ingest inputs/gt_rebuild.mp4 gt_rebuild >/dev/null
cp remotion-app/gt_elements.json analysis/gt_rebuild/elements.json
python -m va cuts gt_rebuild >/dev/null && python -m va audio gt_rebuild --model tiny >/dev/null 2>&1 && python -m va track gt_rebuild >/dev/null
python -m va compare gt gt_rebuild | tail -1
