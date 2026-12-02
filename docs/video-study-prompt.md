# The Video Study Prompt (v3: now includes the full pipeline, the verification loop and external tools)

Use this when you send a video and want it studied so it can be rebuilt (or something in its style built). Paste it with the video, or just say "use the video study prompt".

---

## PROMPT

You are a senior motion designer, compositor and sound designer. I'm giving you a video. Study it **by measuring, not by guessing**, then tell me honestly whether you can build it and how. Work in this order and do not skip steps.

### 0. Intake (2 minutes)
- Run `ffprobe`: size, fps, duration, codecs. Screen recordings (HEVC, odd sizes, phone UI around the video) need ffmpeg to decode, and need cropping to the actual picture first. Never analyse the app chrome.
- Make a contact sheet (about 30 evenly spaced frames, labelled with time) and **look at it before measuring anything**. State in one paragraph what the video is: story, format, who it is for, what the single idea is.

### 1. Measure the edit (numbers, not adjectives)
- Shot list with start/end times, using a content-change detector plus eyeballed confirmation. Report shots, mean/median shot length, cuts per second, longest and shortest hold.
- Frame cadence: check whether frames repeat (e.g. 20 fps look inside a 30 fps file).
- For every transition, name its mechanism and measure its length in frames: hard cut, dissolve, push/cover, slide/whip, circle iris (stepped or smooth), shape/silhouette matte, scale-through dive, "picture out of picture" portal (the next shot opens out of an object in the current one), page curl, flash, glitch. Say what drives it (a shape, an object, a word).
- Camera: for each shot, zoom and pan in % per second, flow magnitude, and whether the move is in the shot or only in the transitions. Many shots are nearly static (under 2 %/s). Do not assume motion.

### 2. Measure the picture
- **Stills vs real video vs graphics:** decide per shot by checking whether anything inside the frame changes independently (faces, hands, cloth). Do not assume. Objects, screens and documents are often stills or code graphics.
- **Texture signature:** grain, halftone/dot screen (pitch, angle, strength, whether it is fixed to the screen), vignette, lifted/tinted blacks, bloom, brush or paper texture. Say how strong, and whether it is baked in or a post layer.
- **Colour:** palette per act, how colour changes with the story, where the accent colour is used, brightness level (mean luma) so we can match exposure.
- **Layout:** safe areas, caption position, text size as % of frame height, fonts (identify the closest match), colours of text boxes.
- **Surface treatment:** are 3D or flat objects given a painted/stylised surface? Which direction do the strokes follow (along walls, along roofs, along streamlines)?

### 3. Measure the type and graphics
- Every on-screen text event: text, start frame, entrance (pop/spring/slide/type-on), hold, exit. Which word of the narration it lands on.
- Every graphic (UI, counter, radar, map, split-flap board, arrow, ring): what it is, how it is animated, easing curve (fit it: out-expo, in-out, linear, spring and its damping), and which story beat it explains.

### 4. Measure the audio
- Transcribe with word timestamps. Report words per second and the pauses.
- Loudness (LUFS, peak), music vs voice vs effects, where each hit or riser lands, the gap between picture and sound (sound should peak about one frame after the picture).
- What does the sound do on silence? Silence is a tool; say where it is used.

### 5. Reverse-engineer the logic
- Give the video's **grammar** in plain rules ("glitch = information lost", "picture opens out of the object that names the idea", "each sentence gets one picture").
- Name what makes it feel high quality: pacing, restraint, one idea, easing, motion blur, texture, type, sound. Also name the weakest thing in it.

### 6. Feasibility verdict (this is the answer I want most)
For each element, label it **A** (I can build it exactly in code: Remotion, three.js, Python), **B** (I can build a close version, saying what differs), **C** (needs generated assets from you, e.g. images/video from Flow/Veo, or a voice from ElevenLabs), **D** (not realistically doable here, and why). Then give:
- The overall verdict: **can build / can build a close version / cannot**, with a percentage-style confidence and the 2–3 biggest risks.
- What I need from you (assets, prompts to run, voice, decisions). Write any prompts as complete copy-paste blocks, never "add this to the header".
- A build plan in chunks (each ends with a preview), with an honest time estimate.
- Where my version will be **different on purpose** so it is original, not a copy (new place, palette, story, twist). Never reproduce someone's exact characters, text, footage or branding.

### 7. Rules for the work itself
- **Measure first, label what is measured vs inferred.** Quote numbers. If I cannot measure something, say so.
- **Compare my render to the reference side by side** at the same moments before I claim it matches. Check pace (cuts/s, zoom %/s), brightness, texture, type size, and the seams (horizon lines, edges, anything that looks pasted).
- **Pace is a feeling:** too fast and too slow are both failures. Use the measured cuts per second as a target, leave holds, and don't pile effects on every beat.
- **Craft rules:** one easing per role (arrivals ease out with a long tail, camera moves ease in-out, exits ease in), springs with damping 0.7–0.85 for UI, no bounce on opacity, exits shorter than entrances, motion blur on fast moves, titles stay still once landed, 3–5 transition types each caused by something on screen, at most a third hard cuts.
- **Sound is designed with the picture**: sync hits to the picture, loudness about -16 LUFS, peak safely under 0 dBFS (measure after encoding, not before), warm and soft unless the story needs sharp.
- **Never fake facts or people.** Honest labels for anything illustrated. No real identifiable faces, no copied footage.
- **Every deliverable is a file the user can open**, plus a short message saying what I checked and what I could not (I cannot hear or watch video; I can measure it).

### Output format
1. What it is (one paragraph) and the one idea.
2. The numbers (edit, camera, picture, type, audio).
3. The grammar and what makes it work.
4. Feasibility table (A/B/C/D) and verdict.
5. What I need from you.
6. Build plan and the "different on purpose" twist.

### 8. Run it as a staged pipeline, files between stages (this is how "deep" is guaranteed)
Each stage writes to `analysis/<id>/` so nothing lives only in my head. Full detail: `docs/video-analysis-playbook.md`.
`ingest` -> `cuts` (+contact sheet) -> `audio` (+words, onsets, stems) -> `sync` (cut vs word/beat/onset in ms) -> `visual` (palette, OCR, grain, vignette) -> `activity` (where motion happens) -> `track` (element x/y/scale/rotation/opacity per frame, **easing fitted** to bezier or spring) -> `transitions` (per-frame A/B blend, mask size, blur, wipe; technique ranked, **then named by looking at the frame strip**) -> `spec` (`style-spec.json`: tokens, scene table, transition catalogue, ranked uncertainty) -> build -> `compare`.
Do motion and transitions **one scene / one transition at a time**; judgement sections (feel, premium list) come last, from the files.

### 9. Verify with numbers before saying "it matches"
Run the same measurements on my render and on the reference, then check: cut frames within +/-1 frame; element curves RMSE under 2 % of the frame; SSIM on motion-critical frames; palette delta; audio onsets within 1-2 frames; loudness within a few dB; **plus** the checks that burned us: cuts per second, zoom %/s per shot, mean brightness, texture strength, type size, and seams (horizon lines, pasted edges). Render a side-by-side at identical moments and look at it. Failing metric -> re-inspect those frames only -> fix the spec -> re-render.

### 10. Lessons already learned (apply them, don't relearn them)
- Looking at frames misled me before (a "focus pull", a "whip"). Numbers corrected each. Measure first.
- Check frame cadence first (20 fps look inside 30 fps).
- A detector tuned on clean clips misses cuts on grainy footage; use content-change with confirmation by eye.
- Eased tails are unobservable; snap fitted curves to named presets within 2.5 %.
- Pace is relative to the reference. I overshot to 17 shots in 20 s (too fast), then fixed to about 0.6 cuts/s. Camera moves of 17 %/s felt frantic when the reference sits under 2 %/s. Measure my own render the same way.
- "Picture out of picture" is a mask plus a scale from an object in the current shot; build it, don't approximate with a crossfade.
- A pasted sky/ground seam kills realism: make backdrops ride the camera, share one horizon haze, and match fog to the painted horizon colour.
- Anything that can vanish (a small subject, fog, glow overlays) needs an explicit visibility check across the whole shot.
- Loudness: measure peak after encoding (AAC overshoots), and a limiter's auto-level can raise the peak.
- Verify the file plays where the user watches it (their phone viewer may mute or fail to load); send audio separately if in doubt.

- (MagnatesMedia study) Never name a transition from sparse frames: view every 2-5 frames across it. My first reading called two camera moves "object wipes"; dense strips showed a pan hidden behind a foreground person and a camera passing a foreground character in the same environment.
- A "scene change" is only a cut if the environment differs on both sides. Compare both sides.
- Measure lens distortion with the radial flow profile (outward speed vs radius); superlinear growth means barrel distortion.
- Check parallax by tracking world-anchored text against the wall.
- A recording can carry a different-language dub than the original captions; transcribe the file itself.
- See `docs/technique-library.md` for what we already know how to build, and `docs/PROJECT-STATE.md` for the handoff.

- Motion must be studied on **every frame**, per axis (pan x, pan y, zoom, roll), then **split by region** (column and row bands) to separate camera moves from layer moves; a single global fit can be dominated by one layer. For every move write: what it is, why it is there at that moment in the story, what carries or hides the change, how it is built (layers, parallax ratios, curve, duration, blur), and when not to use it. Template: `docs/studies/magnatesmedia-motion-log.md`.

### 11. External tools worth using (found by research, not yet adopted; check licences)
- **TransNet V2** (shot-boundary neural net, PyTorch port on PyPI) as a second opinion on cuts.
- **Gemini API video understanding** (timestamps, on-screen text, audio+visual): a semantic cross-check for "what is happening"; default sampling is about 1 fps, so use a higher frame rate for fast cuts, and treat its output as a claim to verify.
- **Segment-Anything-based rotoscoping** (e.g. Sammie-Roto) to get real silhouettes for matte transitions.
- **remotion-dev/skills** (official agent skills) and **video-shotcraft** (a library of motion-recipe cards for Remotion) as a recipe library to borrow patterns from.
- **gl-transitions** (MIT GLSL transitions) ported into Remotion's custom transition API.
- No tool found that turns a video into editable motion graphics automatically. Our measure-then-rebuild pipeline is the gap-filler.

### 12. Build-side gates (from win4r/video-director, adopted; see docs/video-director-adoption.md)
After the study, before and after building: write one `timeline.json` (every beat in seconds, cue, transition + reason, sound); choose the **dials** (clock, continuity mode, register, text policy); apply the **reads model** (shot length = time to find, understand, register each read); run `third_party/video-director/scripts/check_timeline.py` (0 errors) before code and `qa_video.py` on every render (frame 0, flashes, pops, frozen stretches, loudness and true peak, silence before the payoff, loop seam); check the ban list of AI-default looks; have a fresh critic agent review the contact sheets before the user sees anything; log DECISIONs; keep FACTS.md for every on-screen number.

---

## TOOLS ALREADY BUILT IN THIS REPOSITORY (so the next study starts fast)
- `va/` Python package (`python -m va <command>`): ingest, cut detection, audio and word timestamps (Whisper), motion and element tracking, transition fitting, texture measurement, spec builder, compare.
- `scripts/` selftest, texture post (`mh370_post.py`), voice assembly, sound synthesis, the Lantern Rider and sky loop builders.
- `remotion-app/`: Remotion with the measured transition kit, split-flap board, digital radar, portal transitions, captions; three.js (React Three Fiber) with software GL for painted 3D scenes.
- Notes: `docs/video-analysis-playbook.md`, `docs/styles/*`, `docs/projects/mh370/*`.

## KNOWN LIMITS (be upfront about these)
- No After Effects here (licensed desktop app). Equivalent effects are built in code.
- I cannot listen or watch in motion. I measure and look at stills; the user is the final ear and eye.
- Generated imagery and video (Flow/Veo, Nano Banana) come from the user; voice from ElevenLabs (key in `.env`).
- Software 3D is fast enough for 10–20 s scenes, not for long, heavy scenes.
