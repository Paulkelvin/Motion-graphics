# Provenance
Copied from https://github.com/win4r/video-director (commit 4ea7a14, 2026-12-01), MIT licence (see LICENSE).
Kept: SKILL.md, references/, scripts/. Removed: evals/ (test briefs).
Why: a lean, measured method for directing, building and QA-ing videos written as code. We use it as our build-side gate set; our `va/` pipeline remains the study-side.
Run its checks with:  python3 third_party/video-director/scripts/qa_video.py film.mp4 --out qa/ [--beats timeline.json]
