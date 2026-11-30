# MH370 portfolio film: build plan

**Deliverable:** a 60-second vertical (9:16, 1080x1920, 30 fps) documentary short about the disappearance of Malaysia Airlines Flight 370, in the visual grammar of the reference study plus new techniques chosen for this story. Portfolio project, so craft and reasoning matter more than a call to action.

Files in this folder: `00-plan.md` (this), `01-creative-bible.md` (look, texture, motion language, why), `02-script-60s.md` (15 beat cards, generated), `03-chunk1-prompts.md` (images for beats N1-N4).

## 1. Who does what
| You | Me |
|---|---|
| Generate images in Google Flow (Nano Banana) from the prompts I write; upload the best ones named by shot ID | Write prompts, lay out motion per shot, build everything else in code |
| Give the ElevenLabs key through the secure credential form when we reach the voice chunk (never paste it in chat) | Generate the voice-over (Eleven v4), get word timestamps, re-time every cut to the real words |
| Approve each chunk's preview | Build graphics (radar, globe, grids, counters, split-flap board, cards), textures, transitions, captions, sound-design stand-ins, mix; measure and verify |

## 2. Chunks (each one ends with a preview you approve)
| Chunk | Content | Output |
|---|---|---|
| C0 | Script, creative bible, plan (**done, this turn**) | these four documents |
| C1 | Beats N1-N4: hook, transponder, radar, "Then, nothing." Prompts for ~17 images | preview clip of N1-N4 (0-17 s) |
| C2 | Beats N5-N8: satellite, globe arc, seabed search x2 | preview N5-N8 |
| C3 | Beats N9-N15: ripple, debris, confirmation, report, new searches, bookend, end card | preview N9-N15 |
| C4 | Voice-over: audition voices, generate every line (v4), choose takes, word timestamps, re-time the script | final `voice.wav` + `timing.json`. Can run **in parallel** with image generation. |
| C5 | Assembly: whole timeline, captions, kinetic type, textures, transitions, cadence | full silent cut |
| C6 | Sound design and mix: room tones, pings, booms, risers, music bed, ducking, loudness | final audio |
| C7 | Verify and polish: cut frames vs word starts, loudness, frame checks, side-by-side review; export | final MP4 (+ a ProRes master if you want one) |

**Loop per chunk:** I give prompts -> you generate 4 variants per prompt -> you upload your pick(s) as `inputs/mh370/<shot id>.png` (for example `N1-01.png`; variants as `N1-01_b.png`) -> I build the motion and render a low-res preview -> you review -> we fix -> lock.

## 3. How I will build it (tools)
- **Renderer:** Remotion (React, frame-exact, deterministic) with the measured transition kit from the study as the base. Final render at 1080x1920, 30 fps, H.264; masters at higher bitrate.
- **Motion from stills (strong movement):** 2.5D camera moves. I estimate a depth map per image (a depth model, tested in C1; fallback: you generate separate foreground/background plates) and move a virtual camera through it: push-ins, orbits, parallax, rack-focus (blur by depth), light flicker, rain and dust particles. For the 3-4 most important shots I also give you **image-to-video prompts for Flow (Veo)** so real motion can replace the 2.5D version if it looks better.
- **Graphics built in code (so they can animate precisely):** radar scope and sweep, flight-tracker labels, split-flap board, globe (orthographic projection on canvas, no WebGL needed), arcs, sonar grid, bathymetric contour lines, counters, cards, stamps, date cards, report pages, ping rings.
- **Texture stack (all procedural, so identical across shots):** film grain, halftone, scanlines, vignette, halation/bloom, dust and scratches, paper grain, light leaks, lens dirt. Strength values come from the measured reference and are tuned per act (see bible).
- **Voice:** ElevenLabs **Eleven v4** (`eleven_v4`). No whisper-type tags (`[whispers]`, `[whispering]`, `[hushed]`, `[quietly]`, `[softly]`, `[barely audible]`). Delivery steered with descriptive tags such as `[measured]`, `[Quiet, measured narration]`, `[Low, steady voice, restrained urgency]`, `[pause]`/`[long pause]` and punctuation; SSML break tags are not supported on v4. Docs say expressive tags work best when the voice already sounds that way, so we audition 3-4 calm voices first.
- **Sound design:** our own synthesized pings, booms, risers and drones plus a low music bed (all original), mixed to about -16 LUFS integrated, true peak below -1 dBTP, music ducked at least 10 dB under the voice. Optional: you can add licensed sounds on top.
- **Verification (same method as the study, 8/8 passing):** re-measure our render with the same code and compare with the plan: cut frames within +/-150 ms of the word they name, transition curves vs the measured ones, loudness, no frame drops, 20/30 fps cadence where planned.

## 4. Fact and "unknowns" policy
- **Verified facts** (see the table at the end of `02-script-60s.md`) are stated plainly.
- **Documented but disputed details** (exact radar minutes, release dates) are not stated; the script says "in the early hours".
- **Truly unknown things** (what happened aboard, where the wreck is) are never filled in. We use the honest form: "pointed to an arc", "could not determine".
- **Illustrative imagery** (anything not photographed: the aircraft in flight, the search ships, the seabed, the debris on the water) gets a small **ILLUSTRATION** tag at the start of the scene. That is standard documentary practice and keeps the film honest while we have full freedom with images.
- A time like "afternoon" is not needed here: we do know the transponder went silent in the **early hours** of 8 March, so we use that. Where a detail is genuinely unknown we say so instead of guessing.
- **Image scope:** unlimited volume and tiny details are welcome (we generate as many as help). Two lines I will not cross, for accuracy and dignity rather than taste: no image of a real, identifiable person (victims, crew, officials), and no depiction of the plane's final moments, since nobody knows them. Everything else is fair game.

## 5. Risks and how we handle them
| Risk | Plan |
|---|---|
| Depth model or WebGL not available in the sandbox | procedural 2.5D from layered plates; globe via canvas projection (no WebGL) |
| Nano Banana styling drifts between shots | generate **S0** first and attach it as the style reference to every later prompt; same style header on every prompt; I check consistency on a contact sheet |
| Text rendering in generated images | prompts ask for no text; all text is drawn in code |
| Eleven v4 reads a tag aloud or varies between takes | generate several takes per line, pick the best; keep tags minimal; Whisper-check each take for stray tag words |
| Frame budget for a 60 s film | build per chunk, cache renders, low-res previews first |

## 6. What I need from you now
1. Say yes to the **concept and the 15-beat script** (or tell me what to change).
2. Start **Chunk 1 images** in Flow (see `03-chunk1-prompts.md`); generate **S0 first**.
3. When you are ready for the voice, I will open a **secure credential form** for the ElevenLabs key (host `api.elevenlabs.io`). Please do not paste the key into chat.

## 7. Decisions (latest)
- **Texture preset: `newsprint`** (`va/texture.py::apply_v3`), the dot mesh matched to the reference, added in code on top of clean images.
- **Stills vs video:** in the reference, shots with people are real video (faces change expression and heads turn, checked frame by frame); objects, documents, screens and graphics are stills/graphics animated After Effects-style. **Our film has no faces**, so we use **stills + 2.5D camera + code graphics** for almost everything. Flow image-to-video is optional, for at most 3-5 shots where life matters (takeoff, shoreline, water).
- **All image prompts are written self-contained** (the style sentence is inside every prompt), brighter and softer than the first batch, with no baked grain.
