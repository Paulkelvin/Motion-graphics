# Full study: "How to edit like MagnatesMedia in After Effects" (Vane Motion), 21 s demo
File studied: screen recording, 720x1280, 30 fps, 20.87 s, H.264 590 kbps (low bitrate, so texture numbers are approximate). Public numbers: 63,368 views, 1,896 likes (3.0 %), published 2026-01-30.

## 1. What it is, in one sentence
A **documentary animation** in a "continuous camera" grammar: five painted/AI-image scenes joined by three camera or object transitions (no ordinary cuts), narrated one sentence per scene, getting brighter and more saturated as the story moves from a dark room to a sunlit town.

## 2. Measured numbers
**Format.** 9:16 canvas, picture is a **16:9-ish window (720x416, rows 432-847) letterboxed in the middle**; the bars are pure black with no text (values under 25). True 30 fps (only the title card repeats frames: 29 duplicates of 625, all in static holds).
**Structure (frames at 30 fps):**
| time | what | note |
|---|---|---|
| 0.00-0.33 s (f0-10) | full-height **title poster** | one hard cut at f10/11 into the film |
| 0.37-3.2 s | black, then year **"1898"** types on, room light rises | luma 2 -> 18 |
| 3.2-7.0 s | mother holding a baby by a window, slow camera | hold about 3.8 s |
| 7.0-8.9 s | **foreground-object wipe**: a man's back and shoulder cross the lens left to right and reveal the next scene | pan up to 47 %w/s; luma 49 -> 69 |
| 8.9-10.5 s | baby asleep on a bed under a shuttered window (two boys faintly visible through the glass) | |
| 10.5-14.3 s | **push through the window**: dolly in, accelerating to 66 %/s zoom at 12.5 s; panes and shutters sweep past, glass is semi-transparent over the exterior; white-out peak (luma 127) | the portal move |
| 14.3-16.3 s | two boys looking into camera in a half-timbered street, slow push-in 11 -> 26 %/s | |
| 16.3-17.4 s | **second foreground wipe**: the right boy's head sweeps left across the lens (zoom up to 88 %/s, pan -39 %w/s) revealing a wide shot of the town, factory chimney and clock tower | |
| 17.4-20.9 s | wide town, slow push 5-10 %/s with a slow tilt (-2 to -4 %h/s), clouds drifting | 3.5 s end hold |
Scene changes: 3 transitions in 20.5 s = **0.15 per second** (the earlier reference was 0.57). Holds are 2-4 s. No cut is a plain cut after the title card.
**Camera (measured by optical flow, + = push in):** pull/pan on the year scene (-5 to -19 %/s), near-static holds (0-6 %/s), two violent moves at the transitions (66 and 88 %/s), a slow settle (5-10 %/s). Non-rigid residual in holds is only 0.15-0.4 px: the pictures are **still images moved by a camera**, not animated video (the residual rises to 0.6-1.1 only inside the two wipes, where a cut-out foreground layer moves independently).
**Light and colour arc (mean luma / saturation):** interior 2-18 (sat 166 on near-black) -> 40 -> 49-69 -> 125 at the window white-out -> 82-92 outdoors (sat 160). Vignette is heavy indoors (corner/centre 0.16-0.4) and lighter outside (0.38-0.44). Grain is very low (clean digital images with soft bloom on window light). Palette: warm amber-teal dim interior, then saturated cobalt-blue sky with white clouds, brick red/orange, cool grey clothes.
**Text:** (a) title poster: condensed bold sans, white-to-pink/blue gradient, a torn-paper vertical white divider, left half cold blue rim light, right half warm red, two logos at the bottom; (b) **"1898"**: thin italic sans, warm orange with soft glow and dark halo, **types on digit by digit** (one digit about every 4-6 frames starting f22, matching the spoken year at 1.1 s), anchored in the scene so it slides out left as the camera pans right (gone by f84). No other on-screen text.
**Audio:** narration only plus a very faint bed: integrated **-21.9 LUFS** (quiet), true peak -4.2 dBTP, loudness range 2.8 LU, music bed at about 112 BPM barely audible, **no measurable whooshes or hits at the transitions** (band analysis shows only voice, sub-hum and sibilance). Speech runs 1.1-18.9 s; the English text is 51 words, about 2.8 words/s; the recording I studied carries a Japanese auto-dub of the same script, which fits the same picture timing. Silence: about 0.5 s at the start and about 2 s of room tone at the end.
**Sync of picture to story:** "In 1898" lands on the typed year; "his brother Adolf was born" lands on the first wipe into the baby-on-bed scene; "the two brothers" lands as the two boys appear after the window push; "a small town in Germany known for its shoe factories" lands on the town reveal. One sentence, one picture.

## 3. The grammar (rules that make it work)
1. One idea, one story: a short biography told by a single camera that never cuts.
2. Every change of scene is carried by something in the world: a person crossing the lens, or the camera pushing through an opening (window) into the next place.
3. Light tells the story: the film starts in the dark and is allowed to brighten; saturation rises with hope.
4. Text is rare and belongs to the world (a year, in-scene, glowing).
5. Sound is the voice. Nothing competes with it.
6. Slow holds, two fast moves. Contrast between 0-6 %/s and 66-88 %/s is what makes the transitions feel big.
7. The vertical frame is used as a cinema screen: a 16:9 picture centred, which keeps the film looking filmic on a phone and leaves room for captions or a title.

## 4. How it was most likely made (inference, flagged as such)
AI-generated image plates (a painterly-realistic look), separated into layers (foreground person, subject cut-outs, window frame/glass), moved by a **3D camera with parallax** in After Effects, with animated exposure for the dark-to-light reveals, a keyframed typewriter title, a poster made as a still. The channel sells an After Effects project and a course, which supports this.

## 5. Feasibility for us (A = exact in code, B = close version, C = needs assets from you, D = not realistic)
| element | grade | how |
|---|---|---|
| Vertical canvas with 16:9 window | A | Remotion layout |
| Typed, glowing in-scene year | A | code (digit stagger, glow, parallax with the camera) |
| Dark-to-light exposure reveal, vignette, bloom, grade | A | code + our post |
| Slow camera moves on stills with parallax | B | layered plates (cut-outs) or a depth map in three.js |
| Foreground-person wipe | B-C | needs a foreground cut-out image with alpha (generated plate + background removal) |
| Push through a window into the next scene | B | window plate with a masked glass area over the exterior plate; scale about the window centre, panes sweep off; we already built portal dives |
| Title poster with split two-tone portrait | B-C | generated portrait + code colour split and torn divider |
| Narration | C | ElevenLabs (key in .env; enough characters) |
| Sound bed | A | synthesized soft bed; match -16 LUFS or the film's quiet -22 |
| Image plates | C | 6-8 images from Flow, written as complete prompts |
| Character animation (blinks, breathing) | not needed | the source has none; the camera does the work |
**Verdict: can build a close version, high confidence (about 85 %).** No video model needed, so 0 video credits. Risks: clean layer cut-outs for the wipes; keeping parallax believable on AI plates; matching the painterly look.

## 6. How we would recreate something like it (and not copy it)
Different subject, plates and story; same grammar. Plan:
1. You pick a topic (a short biography or an origin story, 15-25 s), or I propose three.
2. I write the script (about 50 words), the beat sheet with the three carried transitions, a `timeline.json`, and every Flow prompt as a complete copy-paste block (5 scene plates, 1 foreground cut-out plate, 1 window-through plate pair, 1 title portrait).
3. You generate the images (free) and upload the best.
4. I generate the voice (one take), extract the cut-outs, build the three transitions, the typed year, the exposure arc and the grade in Remotion/three.js, add a quiet sound bed.
5. Checks: `qa_video.py`, a critic pass, a side-by-side against this study's numbers (cuts per second, zoom %/s per segment, luma arc), then you review.
Time: about the same as one of the earlier chunks; one preview, then a fix round.
