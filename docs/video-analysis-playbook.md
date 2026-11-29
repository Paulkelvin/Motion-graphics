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

Tooling not yet installed in this environment (ffmpeg/ffprobe are present): `yt-dlp`, `opencv-python`, `librosa`, `scenedetect`, `faster-whisper` or `whisperx`, `demucs` (optional), `scikit-image`, Node deps for Remotion. Whisper model weights download from Hugging Face, so that host may also need allowlisting.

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

## 9. Study notes and learnings log

Append here as we learn. One line per finding: date, source video, observation, reusable rule.

- (empty)

## 10. Open questions
- Target output: rendered video (Remotion) only, or also an interactive web version (GSAP)?
- Aspect ratio / resolution target (likely 9:16, 1080x1920 for reels).
- Is the voiceover/music to be reused, replaced, or recreated?
