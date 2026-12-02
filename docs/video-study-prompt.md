# The Video Study Prompt (v2, updated after the MH370 and Lantern Rider work)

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
