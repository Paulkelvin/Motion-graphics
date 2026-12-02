# Study: "The INSANE Truth About OpenAI" (first 10.5 minutes, from 20 s)
File: 854x480, 30 fps constant, 632.5 s, 18,976 frames, H.264 236 kbps (low), AAC stereo 128 kbps. Studied from 20.0 s to the end of the file (632.5 s).
Raw frame-by-frame notes: `openai-doc-notes-raw.md`. Per-frame numbers: `openai_per_frame_metrics.csv` (all 18,376 frames from 20 s). Transcript: `analysis/oa_whisper.json` (1,250 words with times).

## HOW MUCH I ACTUALLY LOOKED AT (honest)
- **Numbers on every frame**: all 18,376 frames from 20 s to the end went through the metric pass (frame difference, histogram change, luma, saturation, edge density, pan x/y, zoom, residual).
- **Eyes on frames**: I viewed the whole span at **5 fps (every 6th frame, about 3,060 frames)** on labelled contact sheets, and **every single frame** across four signature transitions (shatter -> hex tunnel -> logo, the window pull-back, the wood-door wipe, the chatbot send), which is how I checked the mechanisms. I did **not** eyeball all 18,376 frames one by one: at 3 s of video per sheet row that is about 150 sheets. Anything shorter than 0.2 s that happens between sampled frames (a single-frame flash, a 3-frame glitch) can be missed by eye; those are only covered by the numbers.
- Sound: transcript and pacing measured; I did not run a sound-effects analysis of this file yet (see section 8).

## 1. What it is
A 39-minute YouTube documentary explainer on OpenAI's history, narrated (about 2.0 words/s, 120 wpm, 1,250 words in the first 10.4 min), built as **chapters with a fixed chapter-card ritual** and a **non-stop change of visual treatment** every 2-4 seconds. Mixed media: AI-generated images moved by a 2.5D camera, stock/archival interview clips, kinetic text, UI recreations (chatbot, voice assistant, video player, tweet), 3D logo reveals, and abstract hologram sequences. Palette is **code-coloured by chapter**: intro/Part 3/Part 4 teal-green and blue; Part 1 warm orange/yellow; Part 2 black, white and red.

## 2. Structure and pacing (measured)
| Block | Time | Length | Scene changes | Look | Notes |
|---|---|---|---|---|---|
| Hook + thesis | 0-42 s | 42 s | fast | teal/B&W/blue | thesis narrated over logo reveal, brain hologram; 5.4 s black at 43-48 |
| Chapter card 1 (chatbot) | 48-58 s | 10 s | slow | grey UI | typed prompt, send, "Sam Altman" |
| Part 1 Sam Altman | 60-166 s | 106 s | 0.38/s (40) | warm, bright (luma 90, sat 128) | story told as a "scrapbook": AI images, polaroids, logos |
| Chapter card 2 | 169-179 s | 10 s | | teal 3D title | same hex-tunnel reveal |
| Part 2 Elon Musk | 179-279 s | 100 s | 0.24/s (26) | dark, desaturated (luma 40, sat 31), red alarm | archival clips used as holds (11-16 s each) |
| Chapter card 3 | 279-289 s | 10 s | | | |
| Part 3 The Meeting | 289-395 s | 106 s | 0.47/s (54) | green-teal mist, dinner table AI images | name tags in 3D on the table |
| Chapter card 4 | 395-404 s | 9 s | | | |
| Part 4 Let's Build God | 405-632 s | 227 s | 0.22/s (51) | white/teal, B&W, slower | zoom 2.5 %/s, longest holds; the film **slows** as the idea gets bigger |
- Whole span: **197 scene changes in 612 s = 0.32/s, mean shot 3.1 s, median 2.6 s** (longest 15 s: an archival clip). Only **65 are hard cuts**; the rest are designed transitions or in-shot changes. Hook section is the fastest (0.62/s), Part 4 the slowest (0.22/s).
- **Five black beats of 2-5 s** at the end of every chapter (43-48, 58-60, 166.5-169.6, 177.6-180, 276-279.6, 287.7-290.3, 391-395, 403-405): black = breathing room + the narrator keeps going. Narration has **five long pauses (12-18 s without speech)** at 42.5, 191.9, 350.2, 388.3, 543.8: the picture carries the story alone (graphics-led), 78 s of 624 s.
- Speech: 2.0 words per second (about 120 wpm), very steady; documentary pace, slower than the 2.8 w/s of the short MagnatesMedia piece.

## 3. The chapter ritual (reused 4 times, in this order)
1. Fade to black (2-3 s). 2. **Hexagon aperture tunnel** zooms toward the camera with a bright flash (0.5 s). 3. The **OpenAI knot logo** (3D chrome/teal) spins in with lens flare (1.2 s). 4. A **3D metal title** ("PART 2 / ELON MUSK") builds from the logo with glitch jitter and radiating hairlines (1.6 s), holds with a slow push-out and scanning highlight (5-6 s), fades out. Why: gives the viewer a reset and a rhythm; the logo is the "brand" of the channel; the title is metal-teal to feel "technological"; it is also the pause where the narration can breathe. Cost to build: 3D logo + metallic type (we can approximate with three.js).
Part 1 uses a different card (a chatbot UI), because Part 1 is about a person; the idea changes with the chapter.

## 4. The transition and effect catalogue (what, where, why, how to build)
(Times in seconds. "mech" = the mechanism I verified on every frame.)
| # | Effect | Where | Mechanism (measured) | Why it is used there | Build |
|---|---|---|---|---|---|
| T1 | **Lightning/energy arc flash into a ring that reveals a portrait** | 21.2-23.8 | teal additive arcs sweep, a glowing ring grows from 0.3 to 2x in 0.8 s, portrait fades in inside the ring and loses the teal tint | "OpenAI/AI" = energy; reveals the key person through the brand motif | Canvas/SVG ring + noise lightning + masked portrait |
| T2 | **Torn paper strips wipe** | 24.0-25.0 | white paper-tear strips cross the frame, revealing the next plate; star dust | "overthrow their CEO" tension | PNG alpha strips + translate; displaced edges |
| T3 | **3D object shatter** | 26.8-27.8 | folder stack explodes into debris toward camera, then a bright flash | "abandoning principles" | pre-fractured meshes in three.js or particle layer |
| T4 | **Hex aperture tunnel -> logo** | 27.8-28.4 (every chapter) | tunnel zooms outward 6x in 0.5 s, flash, logo rotates in | brand sting | hexagon rings scaled exponentially + bloom |
| T5 | **Chatbot UI as chapter card** | 48.4-58 | caret types the prompt "Tell me the name of Part 1", cursor travels to the send button, click (button squish), answer appears with a PART 1 tag, fade | on-topic (AI), a literal prompt; feels modern | HTML/CSS in Remotion; easy |
| T6 | **Foreground-object wipe (leaves/branch)** | 64.4 | tree foliage layer sweeps across the lens as the shot changes | hide the cut, keep depth | leaf cut-out with alpha, 0.5 s pass |
| T7 | **Iris bubble from an object** | 66.8-67.4 | circle (lens bubble) opens from the laptop and becomes the next scene's logo disc | match-cut on shape | clipPath circle + scale |
| T8 | **Shape wipe: close-up eye -> next scene** | 82.2-82.6 | the eye region slides left as a mask over the new scene | continuity of the face -> action | mask |
| T9 | **Photo card drop-in / drift / exit** | 88-94, 117-125, 158-163 | polaroid scales from 1.4 -> 1.0 with 8-12 deg rotation, slow drift 1-3 %/s, exits up/down in 0.5 s | "a memory" metaphor; turns a still photo into a camera shot | 2D card layer with parallax shadow |
| T10 | **Card-to-fullscreen "container dive"** | 94-100 | photo card (2005 class) scales up to fill the screen while the photo desaturated->colourised (100-101.6) | zoom into the memory | scale card + crossfade colour |
| T11 | **Handwritten labels with drawn arrows** | 102-108, 120-124 | text drawn along a curve left to right, arrows curve to the person | identify people | SVG stroke-dashoffset + handwriting font |
| T12 | **Light-leak / colour flash dissolve** | 133.0-133.6, 316.8 | pink-purple flash 0.3-0.5 s between plates | softens a jump | additive gradient overlay |
| T13 | **Door/panel slide wipe** | 137.4-138.2 | a wooden panel slides in from the right (8 frames), reveals the hall | physical, "room to room" | rectangle layer with texture |
| T14 | **Window pull-back into the next plate** | 149.4-153.6 | the scene is shown inside a window frame of a brick building: camera pulls OUT 3x in 0.7 s, revealing a facade with a tiling pattern of windows (the scene sits in a window), then tilts up the facade | "container" idea in reverse: the scene becomes a part of a larger one; continues the story on the building | two layers: scene (scale 1 -> 0.25) + tiled facade (scale 0.5 -> 1); camera tilt |
| T15 | **Kinetic text with flying arrow wedges** | 155-158 | "SAM" repeated at an angle, orange arrow wedges slide across | emphasis | text layers rotated, wedge sprites |
| T16 | **Logo-in-circle reveal + glitch title** | 336.2-340.8 | green ring, "2015" appears inside, dissolves with scanline glitch into "OpenAI" | date to name | ring + RGB split + scanlines |
| T17 | **Fire on money** | 341-352 | bills ignite (additive flame sprites), red particles, flash at 345.4, fades into a caption "FOR THE GOOD OF THE WORLD!" | satire of the mission statement | looped flame video/particles |
| T18 | **Brain hologram blooming from black** | 368-374, 309.6 | point cloud then mesh over 1 s, rotating, hands outline traced in | the theme image of AI | three.js points + additive |
| T19 | **Colour flip teal -> pink -> red** | 384.2-391 | hue shift animated over 2 s with red petals; then black | "dangerous" turn | hue-rotate + particles |
| T20 | **Slot-machine character flip** | 493.6-494.6 | tile letters flip "BHJ"->"AGI" | "AGI" emerging | per-letter flip (we built flap cells) |
| T21 | **Tilted text line straightening** | 496-499.4 | line of text swings from tilt to level with 3D perspective | | CSS 3D |
| T22 | **Diagram card slides down into a frame, then a new slate slides up** | 508-516 | vertical slide with overshoot 0.1 | UI feel | translate + ease |
| T23 | **Grid of ghost cards fading in** | 522-531 | many grey cards stagger in 60-80 ms each | "so many capabilities" | stagger |
| T24 | **Silhouette head rises into frame** | 532.6-535.8 | big black head foreground rises while the scene behind pulls back | depth + menace | foreground cut-out |
| T25 | **Play -> pause icon and progress ring over a photo** | 472-476 | UI overlay | media-player metaphor for archive | SVG |
| T26 | **Lower-third name tags** | 477-486, 296-306 | dark label, name types in, slides from the corner; in the Meeting they are 3D, glowing ON the table | identification | |
| T27 | **Ink-stain vignette portrait** | 264.6-270 | black organic mask retreats | portrait reveal | Perlin mask |
| T28 | **Tweet card + highlight sweep** | 623.8-632 | card fades, slight tilt, teal highlight sweeps along a sentence | closing line | |
Rule of thumb from the whole 10 minutes: **no two neighbouring transitions use the same trick**; repeated ones are only the chapter ritual and the hologram brain.

## 5. Camera/motion in this video (summary; per-frame numbers in the CSV)
- Mean |zoom| by chapter (%/s): intro 12.0, Part 1 10.7, Part 2 4.5, Part 3 6.3, Part 4 2.5; mean |pan| 1.6, 4.5, 1.0, 1.9, 0.7 %w/s. The film **starts fastest and slows down**, ending in near-stillness (Part 4 is hold-heavy with text/diagram motion instead of camera).
- AI-image shots get a slow **push-in (4-12 %/s)** often with a foreground layer passing (leaves, door, head) and a vignette; interview clips are held with no camera move (<2 %/s).
- Zero vertical camera moves except tilt-ups on the building (153-155) and the head rising (532-535); no roll.
- The edit alternates **graphics beats (3-8 s) and real footage holds (8-16 s)** so the viewer can listen while the picture rests.

## 6. Sound (partial)
Narration dominates; no per-effect sound analysis done yet (the file is 128 kbps AAC). Transcript-based observations: pauses of 12-18 s with no speech are covered by the picture only; music bed beneath. A full sound analysis (whoosh/hits at the transitions) would need earshot or a stem separation run: not yet done.

## 7. Why it works (the grammar to copy)
1. **Chapter ritual** every 100-240 s resets attention.
2. **Visual metaphor per sentence**: every line has its own picture (a parachutist for "parachute him", fire for burned money, a brain for AI).
3. **Variety with rules**: 28 distinct transitions in 10 minutes, but a stable palette per chapter and the same type styles (two fonts: heavy sans titles, handwritten for labels) keep it coherent.
4. **Real footage as proof**, graphics as story: archival clips (Fox, Vanity Fair, podcast) are used straight with burned-in subtitles; everything else is generated or built.
5. **Colour as story**: warm = person/early; black/white/red = conflict; teal/green = the OpenAI brand/technology; grey/white = abstraction and AGI.
6. **Slowing down as stakes rise** (zoom 12 -> 2.5 %/s).
7. **Silence gaps**: 5 black beats and long narration-free stretches.

## 8. Can we build something like this? (A exact / B close / C needs assets / D not realistic)
| Element | Grade | Notes |
|---|---|---|
| Chapter ritual (hex tunnel, 3D logo, metal title) | B | three.js + bloom; we need our own logo/mark (never theirs) |
| Chatbot UI card, voice-assistant pill, tweet card, play/pause overlay, lower-thirds | A | Remotion/HTML |
| Handwritten labels with arrows, kinetic text, character flip | A | SVG/CSS; we already have flap cells |
| Photo/polaroid cards, card-to-fullscreen dive, window pull-back | A-B | needs plates; we have the portal/window code |
| Foreground-wipe (leaves, door, head) | B | cut-outs with alpha (from our images) |
| Torn paper, shatter, fire on money, ink-stain, light leaks | B | particles/textures; fire and shatter look weaker than the original |
| Hologram brain, hands, glass sphere | B-C | 3D asset (we can generate in code / point clouds) |
| AI plates (portraits, rooms, silhouettes, mist) | C | from you (Flow), written as complete prompts |
| Archival interview clips | D | their footage; we would use our own interviews or none |
| Narration | C | ElevenLabs; 2.0 w/s |
| Sound | B | our synthesized hits + soft beds; earshot could improve |
**Verdict: a close version of the visual language is buildable in modules; 10 minutes is a large job.** A realistic target is a **60-120 s chapter** in this style (one chapter ritual + 8-12 beats). Biggest risks: consistency of AI plates, 3D logo/title quality, particle effects, and total build time.
