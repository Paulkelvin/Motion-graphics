# Video Style Analysis Playbook

Goal: take a reference video, extract its motion style as **measured data**, and rebuild it in code (Remotion + GSAP/CSS) with a verified match.

Principle: **measure first, interpret second, verify last.** A model should never guess a number that a tool can measure.

---

## 1. What is measurable vs. what is judgment

| Question | Method | Reliability |
|---|---|---|
| fps, duration, resolution, codec | `ffprobe` | exact |
| Cut times / shot lengths | `ffmpeg` scene filter, PySceneDetect | high |
| Word-level transcript timestamps | Whisper / faster-whisper / WhisperX (forced alignment) | high (word start/end ~±50ms) |
| Audio waveform, loudness over time (LUFS/RMS) | `ffmpeg` `ebur128`/`astats`, librosa | exact |
| Beat / BPM / onsets (hits, whooshes, impacts) | librosa `beat_track`, `onset_detect` | high for music, medium for SFX |
| Frequency content (riser, sub-boom, whoosh) | spectrogram (STFT) | exact data, judgment to label |
| Ducking (music dipping under voice) | RMS envelope of separated stems (demucs) | high |
| Element position/scale/rotation/opacity per frame | OpenCV tracking, template matching, or frame-diff bounding boxes | medium-high, per element |
| Camera motion (pan/zoom/shake) | optical flow (Farneback/RAFT), homography | high |
| Easing curve shape | fit measured value-vs-time to cubic-bezier / spring | high if tracking is clean |
| Motion blur amount | blur metric on moving edges, shutter estimate | medium |
| Palette | k-means on frames, hex + coverage % | high |
| Font identification | OCR for text + visual match; often only "closest match" | low-medium |
| Transition technique (match cut, portal, etc.) | visual inspection of frames around the cut, then confirm with measurements | judgment |
| Mood, emotion, "feel" | judgment | judgment |

A model cannot natively *hear* audio, but it does not need to: transcripts, onsets, spectrograms and envelopes are all computed by tools and handed over as data.

---

## 2. Pipeline (run in this order, each stage writes files to `analysis/<video-id>/`)

### Stage 0 - Acquire
- Local file preferred. Link download via `yt-dlp` (see section 7 for Instagram caveats).
- Normalize: keep the original, plus a constant-fps working copy.
- Output: `source.mp4`, `meta.json` (ffprobe).

### Stage 1 - Structure
- Scene/cut detection -> `cuts.json` (frame numbers, timestamps, shot lengths).
- Contact sheet: one frame per cut + first/last frame of each shot.
- Output: scene list with start/end frames. **This is the index every later stage uses.**

### Stage 2 - Audio
- Extract audio to wav (mono 44.1k) -> `audio.wav`.
- Transcript with word timestamps -> `transcript.json` (`word`, `start`, `end`).
- Loudness envelope, onsets, BPM, beat grid -> `audio.json`.
- Optional: stem separation (demucs) to isolate voice / music / SFX, then per-stem envelopes -> ducking and SFX hit times.
- Spectrogram image per scene for visual reference.
- **Cross-reference output:** `sync.json` = for each cut/major visual event, nearest beat / onset / word and the offset in ms (leads, lands, or follows).

### Stage 3 - Visual style (static)
- Palette per scene, global palette, gradient detection.
- Layout: margins, safe areas, focal point, text box positions.
- Typography: OCR text + positions + sizes (as % of frame height) + candidate fonts.
- Grain / vignette / glow / chromatic aberration presence checks.

### Stage 4 - Motion (the core, one scene at a time)
For each scene:
1. Dump every frame of the scene (native fps).
2. List the animated elements (by eye from the frames).
3. Track each element -> `tracks/<scene>/<element>.json` with per-frame x, y, scale, rotation, opacity.
4. Fit easing per move -> duration (frames), curve (bezier or spring params), overshoot, settle frame.
5. Detect stagger: delay between sibling elements, in frames.
6. Camera: optical-flow summary per scene (direction, speed profile).
Output: `motion/<scene>.json`.

### Stage 5 - Transitions (one at a time)
For each cut/transition, **only** this question set (from the original prompt's 5/5B):
- technique name(s), start / cut / end frame
- the anchor (shared shape, color, center, direction)
- A vs B table every 2 frames: scale, position, opacity, mask size, blur
- matte/mask layer and type
- what hides the cut
- build recipe in code (and the simplest alternative)
Output: `transitions/<n>.json` + notes.

### Stage 6 - Synthesize the style spec
Merge everything into `style-spec.json` (see section 4) and a human-readable `style-spec.md`:
- global tokens (easings, durations, stagger, palette, type scale, margins)
- scene table (frame range, content, motion refs, audio refs)
- transition catalog
- rules and "intentional imperfections"
- priority ranking: which 20% of motion carries 80% of the feel
- uncertainty report (ranked) with exactly which frames/audio to re-inspect

### Stage 7 - Build
Remotion project driven by `style-spec.json` (section 3).

### Stage 8 - Verify (section 5)
Compare render vs reference, iterate until thresholds pass.

---

## 3. Code layer: Remotion + GSAP, and why code closes the gaps

Code does not guess; it makes the spec executable and testable. That is what bridges the weak spots in a prose-only analysis.

- **Remotion** = deterministic frame-by-frame renderer in React. Every frame is a pure function of `frame`, so we can render *exactly* frame N of our version and compare it to frame N of the reference. This is what makes verification possible.
- **Easing as data:** `interpolate(frame, [start,end], [from,to], {easing: Easing.bezier(x1,y1,x2,y2)})`, and `spring({frame, fps, config:{damping,stiffness,mass}})` for overshoot/settle. Fitted values come straight from Stage 4.
- **Stagger helper:** `delay = i * staggerFrames` from the spec.
- **GSAP:** useful for timeline sequencing, text splitting (per char/word/line), `CustomEase` for fitted curves, SVG path morph/draw-on, motion paths. Can be driven frame-accurately inside Remotion by seeking a paused timeline to `frame / fps`. Best fit when the target is the web (landing page, interactive) rather than a rendered video.
- **Transitions:** Remotion `@remotion/transitions` (slide, wipe, flip, fade, custom presentations), plus custom masks via SVG `clipPath` / CSS `mask`, scale-through via a shared scale controller, portal reveals via animated `clip-path`.
- **Audio sync:** feed `transcript.json` and `audio.json` in as props. Animation triggers use `onsetFrame = Math.round(t * fps)`, so hits land on the measured frames, not on guessed ones.
- **Effects:** grain/noise/displacement via SVG filters or canvas/WebGL; glow, chromatic aberration, light leaks as layers.
- **Limits of code:** heavy 3D, fluid/particle sims, and plugin-specific looks (Trapcode, Element 3D) are better approximated or rendered in Blender/AE and composited. We flag these in the uncertainty report instead of faking them.

Decision: **code-first (Remotion), GSAP where its text/SVG tooling is better.** After Effects steps are documented only when an effect cannot be done cleanly in code.

---

## 4. `style-spec.json` shape

```json
{
  "meta": { "fps": 30, "width": 1080, "height": 1920, "durationFrames": 0 },
  "tokens": {
    "easings": { "enter": [0.16, 1, 0.3, 1], "exit": [0.7, 0, 0.84, 0] },
    "springs": { "pop": { "damping": 12, "stiffness": 180, "mass": 0.8 } },
    "durations": { "enter": 14, "exit": 8, "hold": 24 },
    "stagger": { "letters": 2, "lines": 5 },
    "palette": { "bg": "#000000", "accent": "#000000" },
    "type": { "family": "closest-match", "sizePctOfHeight": 0 },
    "margins": { "sidePct": 0, "topPct": 0 }
  },
  "audio": { "bpm": 0, "beatFrames": [], "onsets": [], "words": [] },
  "scenes": [
    { "id": 1, "startFrame": 0, "endFrame": 0, "elements": [], "audioRefs": [] }
  ],
  "transitions": [
    { "from": 1, "to": 2, "technique": "", "startFrame": 0, "cutFrame": 0, "endFrame": 0, "anchor": "" }
  ],
  "uncertainty": []
}
```

---

## 5. Closing the verification gap

Without this, "looks right" is just opinion. Verification is automated and has numbers.

1. **Same pipeline on both videos.** Run Stages 1-4 on the reference and on our render. Same tools, same metrics.
2. **Frame-aligned comparison.** Because Remotion is deterministic, render frame N and compare to reference frame N:
   - SSIM / PSNR per frame (structural similarity)
   - perceptual diff (e.g. LPIPS or simple downscaled pixel diff) for style-level similarity
   - a diff heatmap image for any frame that scores below threshold
3. **Motion-curve comparison.** Overlay reference track vs ours per element: position/scale vs frame. Metric = RMSE in px (or %) and max deviation, plus peak-timing error in frames.
4. **Timing comparison.** Cut frames: exact match required (0-1 frame error). Audio onsets vs animation triggers: within 1-2 frames.
5. **Audio comparison.** Beat grid and onset times match; loudness envelope within a few dB; ducking behavior reproduced.
6. **Side-by-side + difference video** rendered for human review, with a scrubbable diff.
7. **Pass criteria (starting defaults, tune per project):**
   - cut frames: 100% within +/-1 frame
   - tracked element curves: RMSE < 2% of frame dimension, peak timing within 1 frame
   - mean SSIM > 0.85 on motion-critical frames (lower is expected if footage/assets differ; use structure-only masks for those)
   - palette delta (CIEDE2000) < 5 on dominant colors
8. **Loop:** failing metric -> targeted re-inspection of exactly those frames -> adjust spec -> re-render -> re-measure. The spec file is the single source of truth, never hand-edited code.
9. **Blind human check:** a short A/B clip pair with random order. If the person can't reliably tell which is the reference on motion feel, we're done.

---

## 6. Chunking strategy: the answer to "too much in one pass"

Do **both**, along two axes:

- **By analysis type (horizontal):** structure -> audio -> static visuals -> motion -> transitions -> synthesis. Each stage is mostly automated and produces files, so later stages read data, not memory.
- **By video segment (vertical):** within motion and transitions, go scene by scene (and transition by transition). Never ask for scene 4's easing and the whole video's emotional arc in the same pass.

Rules of thumb:
- Anything measurable is a **script**, not a prompt.
- Anything that needs eyes (technique identification, "how is this built") gets **a small set of frames + the measured data for that segment only**.
- The global/judgment sections (emotion, premium-feel list, design system, uncertainty) come **last**, from the files, not from re-watching.
- Each stage ends by writing to disk, so long videos don't hit context limits.

---

## 7. Getting the video (Instagram links)

- Preferred: **drop the file into the repo** (`inputs/`). Most reliable, full quality.
- Link route: `yt-dlp <url>`. Caveats:
  - yt-dlp is not installed here yet; it can be pip-installed.
  - Outbound access in this cloud sandbox goes through a proxy with a host allowlist. Instagram/CDN hosts (instagram.com, cdninstagram.com, fbcdn.net) may be blocked and would need an allowlist change, which you would have to approve.
  - Instagram often requires login/cookies for reels, which I should not ask you to paste into chat. A saved download from your side avoids this.
  - Only download content you have the right to study. We reproduce the **style** (timing, easing, structure), not their assets, footage, music or characters.
- So: send the link and I'll try, but expect that uploading the file is the dependable path.

Tooling status: see section 11. Result of probing Instagram from this sandbox: the site is reachable, but yt-dlp gets an "empty media response" without login cookies. So **upload the file**.

---

## 8. Where the original prompt is lacking, and the fix

| Gap in the prompt | Fix |
|---|---|
| Asks a model to *see* every frame and *hear* audio | Tools measure; the model interprets measured data |
| Single giant pass, 15 sections | Staged pipeline, files between stages (sections 2, 6) |
| Per-frame keyframe tables from eyeballing | Tracked per-frame data + curve fitting |
| BPM / SFX frames / ducking guessed | librosa onsets, stems, envelopes, forced-aligned transcript |
| AE-centric output | `style-spec.json` + Remotion/GSAP code; AE notes only where needed |
| No verification | Section 5: same metrics on reference and render, thresholds, loop |
| No reuse notion | Spec tokens are reusable across projects; separate "this video" from "this style" |
| No priority | Rank motion by contribution to feel; rebuild the top 20% first |
| No originality guard | Recreate style, not assets |
| Uncertainty only at the end | Each stage records its own uncertainty into the spec |

Keep from the prompt as-is: frame-rule honesty, section 5 (linked animations), section 5B (emerges-from-another taxonomy, used in Stage 5), master timeline table, "10 things that make it premium", ranked uncertainty report.

---

## 11. What is built, and how well it works (measured, not assumed)

Everything below is in the repo and re-checked by `scripts/selftest.sh` (about 2 minutes). The self-test renders a clip with
**known** cuts, easings, springs, stagger, rotation, dissolve and audio hits (`remotion-app/groundtruth.json`), recovers them with
the pipeline, rebuilds the clip from the recovered spec, and compares rebuild vs original.

### Commands (`python -m va <cmd>`, data lands in `analysis/<id>/`)

| command | stage | output |
|---|---|---|
| `fetch <url> <name> [--cookies f]` | 0 | `inputs/<name>.mp4` (yt-dlp) |
| `ingest <file> <id> [--fps]` | 0 | constant-fps `source.mp4`, `audio.wav`, `meta.json` (VFR / low-res / low-bitrate warnings) |
| `cuts <id>` | 1 | `cuts.json` (hard cuts, soft-transition candidates, shots, pacing stats), `contact_sheet.jpg` |
| `frames <id> <a> <b> [--step]` | any | labelled frame strip for looking at a range |
| `audio <id> [--model small] [--stems]` | 2 | loudness, onsets (+feature labels), BPM, beat grid, word-level transcript, stems/ducking |
| `sync <id>` | 2 | each cut / motion start vs nearest onset, beat, word (lead / lands / follows, in ms) |
| `visual <id>` | 3 | palette per shot, OCR text + boxes + size, grain, vignette |
| `activity <id>` | 4 | where motion happens (regions + active frame ranges): use it to choose what to track |
| `track <id>` | 4 | tracks the elements you list in `analysis/<id>/elements.json`, fits easing, finds stagger |
| `transitions <id> [--window a b]` | 5 | per-frame A/B blend alpha, wipe/shift/zoom/blur metrics, ranked technique, frame strip |
| `spec <id>` | 6 | `render-spec.json` + `report.md` |
| `sfx <id>` | 6 | placeholder SFX at measured times, closed-loop calibrated (not the original sound) |
| `compare <ref> <ours>` | 8 | SSIM, cut/onset/curve checks, side-by-side + difference video, worst frames |
| `fonts <crop.png> "TEXT"` | 3 | ranked Google Fonts candidates |

`elements.json` format: `{"elements":[{"id":"title","kind":"text|rect|ellipse","roi":[x,y,w,h],"frames":[a,b],"bgFrame":n,"text":"..."}]}`.
`roi` = where the element is first visible (full-res pixels), `bgFrame` = a frame where it is not on screen yet.

### Ground-truth results

| what | truth | recovered |
|---|---|---|
| hard cut | frame 45 | 45 |
| dissolve | frames 65-75, linear | 65-75, identified as linear blend |
| audio hits | 8 hits | 8 found, max error 0.45 frame; cut lands on its hit within 9 ms |
| `sq` move, bezier(.16,1,.3,1) | 200->880 | 201->878, curve error 0.3% of range |
| spring, damping 12 / stiffness 180 / mass .8 | zeta 0.50, omega 15.0 | zeta 0.49, omega 15.2 (x3 elements) |
| spring, damping 14 / stiffness 300 | zeta 0.404, omega 17.3 | zeta 0.411, omega 17.4 |
| rotation 0->45 deg, bezier(.65,0,.35,1) | frames 80-95 | 0->45.0, curve error 0.3% |
| text y 1440->1400, ease-in-out | | 1439->1401, curve error 3.2% |
| stagger | 3 frames | 3 frames, consistent |
| word timestamps (synthetic speech) | 15 words | 15/15 correct, language detected |
| font ID (Poppins 700, blurred) | Poppins 700 | rank 1 (0.98 vs 0.80 runner-up) |
| rebuild vs original | | SSIM 0.993 mean / 0.986 p5, cuts exact, audio 8/8 at 0 ms, tracks within 5% |

### Known limits (found by testing, so they are real)

1. **Ease tails are unobservable.** An exponential ease-out is within 1 px of its end long before it "ends", so the fit returns an
   equivalent curve (e.g. `[0.195,0.846,0.38,0.974]` for a true `[0.16,1,0.3,1]`) with a shorter duration. Visually identical;
   snap to a named preset only when within 2.5% (the tool does this and records `snapped`).
2. **Elements that leave the frame cannot be fully fitted.** They are flagged `partial` and continued at their exit speed.
   Treat as approximate and check by eye.
3. **Fade-ins need the adaptive mask.** Handled, but very low-contrast elements on busy backgrounds can still fail; check tracks visually.
4. **Tracking needs a clean `bgFrame` and a sensible `roi`.** It is a curated, semi-automatic tracker, not magic object discovery.
   `activity` + the contact strips tell you what to list.
5. **Stem-based ducking is approximate.** Measured 5.9 dB where truth was 9.9 dB on synthetic tones (stem leakage). Trust direction and rough size.
6. **Soft-transition detection is a candidate list.** It found the dissolve with no false positives here, but animated full-screen
   colour changes can fake one. `transitions` verifies each by fitting an A/B blend, and flags `NEEDS VISUAL REVIEW` when unsure.
7. **Technique naming for complex transitions (match cut, portal, zoom-through, morph) is evidence, not a verdict.** The tool measures
   blend, shift, zoom, blur, wipe fraction; a person (or I, looking at the strip) decides the technique.
8. **Placeholder SFX are not the original sound.** They match timing and strength, nothing else. Source or license real sounds.
9. **Not yet tested on real footage**: photographic video, camera shake, motion blur, heavy compression, real music. Expect to tune
   thresholds on the first real video, then add it to the calibration set.

### Environment notes
- ffmpeg, OpenCV, librosa, PySceneDetect, faster-whisper, demucs (CPU torch), LPIPS, rapidocr, yt-dlp, Remotion 4 (Playwright Chromium) all work.
- Found and fixed: faster-whisper's own decoder breaks on the installed PyAV (we pass decoded audio instead); stale cache after re-ingest.
- Network policy for this environment is unrestricted, yet apt mirrors hung and github raw / w3schools returned 403 to curl (cause unconfirmed, possibly the sites themselves). Hugging Face works but rate-limits (429) on bursts; retry with a pause.
- The container is ephemeral: `scripts/setup.sh` rebuilds the toolchain, `scripts/selftest.sh` proves it. Saving setup.sh as the environment's setup script needs the newer Claude app or claude.ai on a computer (the mobile app could not show the approval).
- Instagram: site reachable, but yt-dlp needs a logged-in cookies file for reels. Upload the file, or export `cookies.txt` yourself.
- No GPU, no Blender, no After Effects. Remotion licensing: free for individuals/small teams, paid above that. Do not reuse the reference's music, footage or assets.

## 9. Study notes and learnings log

Append here as we learn. One line per finding: date, source video, observation, reusable rule.

- 2026-11 (ref1, real footage): a threshold detector tuned on clean test clips missed ~20 of 26 scene changes on grainy footage; use content-change over +/-4 frames with peak prominence, then confirm by eye (`manual_cuts.json`).
- 2026-11 (ref1): **check frame cadence first.** Parts of a 30 fps file can be 20 fps (every third frame repeated) or stepped in 3-frame holds; fits and rebuilds must respect it. Repeats were all on f mod 3 = 1.
- 2026-11 (ref1): automatic technique labels are not reliable on real footage (21 of 26 flagged for review); name techniques from every-frame strips, then measure the mechanism (mask area, seam position, tint, blur) and verify by replaying it in a kit.
- 2026-11 (ref1): looking at frames misled me three times (a "focus pull", a "whip", "one strip"); the numbers corrected each. Measure before writing a claim down.
- 2026-11 (ref1): Laplacian sharpness, optical-flow zoom and phase-correlation pan are unreliable under heavy blur/occlusion; use area, edge position and colour statistics instead.
- 2026-11: verification pattern that works: replay measured per-frame series on neutral plates, re-measure with the same code, compare series (8/8 within 8% RMSE). Run `scripts/selftest.sh` (17/17) and `scripts/verify_kit.py` after any change to `va/`.
- 2026-11: ground-truth clip (Remotion) used to calibrate: spring zeta/omega and bezier curves are recoverable to within a few %; fade-ins must not be read as scale pops; tails of ease-outs are unobservable.
- 2026-12 (MH370 / Lantern Rider): too-fast edit (17 shots in 20 s, 17 %/s zooms) was a measurable failure; compare cuts/s and zoom %/s of my render to the reference. Seams between a painted sky and 3D ground need a shared horizon haze and a backdrop that rides the camera. Portal transitions (mask + scale from an object) are the study video's signature move; a crossfade is not a substitute.

## 10. Open questions
- Target output: rendered video (Remotion) only, or also an interactive web version (GSAP)?
- Aspect ratio / resolution target (likely 9:16, 1080x1920 for reels).
- Is the voiceover/music to be reused, replaced, or recreated?


## Pointer
The updated, reusable study prompt lives in `docs/video-study-prompt.md`.
