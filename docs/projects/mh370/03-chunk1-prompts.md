# Chunk 1: image prompts for beats N1-N4 (0-17 s)

Generate in **Google Flow with Nano Banana**. Order matters: **make S0 first**, pick the best one, then attach it as the **style reference image** to every other prompt in this chunk (and all later chunks). That is how we keep one look across about 70 images.

## How to generate
- **Aspect ratio 9:16.** Highest resolution Flow allows; download the original, not a screenshot.
- **4 variants per prompt.** Upload your **best 1, and a second if it is clearly different** and good. Name files `N1-01.png`, `N1-01_b.png` and so on into `inputs/mh370/`.
- **Paste the STYLE HEADER at the start of every prompt** (it is already included below). Do not edit it between shots.
- **No text in images.** All text is drawn in code, so words in the picture would be wrong or fight ours. If a variant has garbled text, regenerate.
- **No people's faces, no airline logos or registration markings** (unmarked white aircraft). Silhouettes and backs are fine.
- Generating more than asked is welcome: extra angles of the same place are gold for parallax and match cuts.

## STYLE HEADER (paste first, every prompt)
> Cinematic documentary still, shot on 35mm film at night, anamorphic lens character, fine organic film grain, soft halation around bright lights, restrained desaturated palette of deep teal-navy shadows with small sodium-amber highlights, shallow depth of field, slight vignette, realistic and quiet, moody, no text, no logos, no watermarks, no recognisable faces, vertical 9:16 frame with the subject in the upper two thirds and calm empty space in the lower third.

---

## S0: style anchor (generate first)
- **Use:** the look reference for everything. I also use it to tune grain, colour and vignette to your real output.
- **Prompt:** [STYLE HEADER] An empty airport apron at night in light rain, a single unmarked white widebody airliner parked in the distance under floodlights, wet tarmac reflecting amber lights, low mist, long lens compression, silent and patient mood.
- **Check:** teal-navy shadows, a few amber lights, visible fine grain, soft glow on lights. If it looks too bright or too colourful, regenerate: **darker and quieter is right**.

---

## N1: "Two hundred thirty-nine people boarded a flight to Beijing. It never landed." (0-4.7 s)
The split-flap board and counter are built in code. These images are the world around them.

### N1-01 | Gate window, plane outside (hero plate)
- **Use:** the shot after the board; slow push-in with parallax (glass reflections, seat backs, plane at three depths). 
- **Prompt:** [STYLE HEADER] View from inside an empty airport gate lounge at night looking out through a large rain-streaked window: in the foreground the dark shapes of empty seat backs and a reflection of ceiling lights on the glass, in the middle distance wet apron with ground equipment, in the far distance an unmarked white widebody airliner under floodlights. Raindrops on the glass in sharp focus, the plane softly out of focus. Teal-navy room, amber apron lights.
- **Variants to ask for:** 4; also one with the plane larger and closer.

### N1-02 | Dark concourse wall (board plate)
- **Use:** the background behind the split-flap board.
- **Prompt:** [STYLE HEADER] A dark empty airport concourse at night, polished floor reflecting a few ceiling lights, a large blank dark wall panel at upper centre where a departure board would hang (leave the panel blank and black, no text), deep perspective, a faint blue glow from somewhere out of frame.

### N1-03 | Boarding pass in a hand (macro)
- **Use:** cutaway insert, rack-focus pull from the pass to the window.
- **Prompt:** [STYLE HEADER] Extreme close-up of a hand holding a paper boarding pass at an airport gate at night, fingers slightly out of focus, the pass printed with abstract unreadable barcode and blank coloured bands (no readable words or names), warm amber light from the side, shallow depth of field, a blurred glowing gate window behind.
- **Note:** hand only, no face.

### N1-04 | Runway lights, takeoff run
- **Use:** quick cutaway before the title; also a **Flow video (Veo) candidate**.
- **Prompt:** [STYLE HEADER] A night runway seen from a low angle, converging rows of white and amber lights streaking toward the horizon, wet surface reflecting them, an unmarked white airliner just lifting off in the distance with its landing lights on, motion blur, mist.
- **Veo (image-to-video) prompt from this still:** "Slow, steady camera pushes forward along the runway as the airliner lifts off and climbs into the dark; lights streak past; light rain; cinematic, 24 fps, no cuts, no text."

### N1-05 | Rain on glass with bokeh (texture + transition plate)
- **Use:** a soft background for the board flips; also a bokeh wipe plate.
- **Prompt:** [STYLE HEADER] Extreme close-up of rain drops running down a window at night, out-of-focus amber and teal airport lights behind forming soft bokeh circles, very shallow depth of field, the drops tack-sharp.

### N1-06 | Wall clock at 1:20
- **Use:** inserted into N2's lead-in (illustration; the time matches the first sources, about 1:20 in the early hours).
- **Prompt:** [STYLE HEADER] A plain round wall clock in a dim airport corridor at night showing 1:20, minute hand sharp, the rest soft, a faint blue light from the left, quiet and still. No numbers legible beyond a simple clean dial.

### N1 tiny details (optional but welcome)
- **N1-07:** [STYLE HEADER] A rolling luggage cart wheel in a shallow puddle on a night apron, ripples spreading, amber light reflected.
- **N1-08:** [STYLE HEADER] Macro of a plain silver airport trolley handle with a bead of rain, background bokeh.
- **N1-09:** [STYLE HEADER] A line of empty gate seats in a dim lounge, receding in perspective, one seat lit by a pool of light.

---

## N2: "In the early hours of March eighth, twenty fourteen, its transponder went silent." (5.2-10.3 s)
The radar graphics are drawn in code; the photographs give them a world to sit in.

### N2-01 | Air traffic control room, wide
- **Use:** the opening wide of N2; slow push toward the monitors.
- **Prompt:** [STYLE HEADER] A dim air traffic control room at night seen from behind and above: rows of empty chairs, large monitors glowing blue-green with abstract data, only two small dark silhouettes of controllers far away, reflections on glass, deep teal shadows, sodium-amber desk lamps. No readable text on any screen.

### N2-02 | CRT radar screen, macro (plate for our radar UI)
- **Use:** I composite the radar scope, sweep and blip over this glass, so it needs a **clean, mostly empty round screen**.
- **Prompt:** [STYLE HEADER] Close-up of an old round green phosphor radar screen in a dark room, the screen almost empty except for faint concentric rings and a soft glow, glass reflections of a dim room visible on top, shallow depth of field, the bezel and knobs softly out of focus, vertical composition centred on the screen.
- **Variants:** also ask for one slightly more tilted and one with stronger reflections (for the glitch).

### N2-03 | Operator hand on a console
- **Use:** insert; also match-cut anchor.
- **Prompt:** [STYLE HEADER] Extreme close-up of an anonymous hand resting on a dark control console with small illuminated buttons and a trackball, amber and green indicator lights reflecting on the skin, everything else deeply out of focus, no face.

### N2-04 | A dead screen
- **Use:** the moment after the glitch; also a transition plate.
- **Prompt:** [STYLE HEADER] A monitor in a dark room showing only soft static noise and a faint reflection of a ceiling lamp, bluish-grey glow, vertical lines of interference at the edges, mood of signal lost.

### N2 tiny details (optional)
- **N2-05:** [STYLE HEADER] A single small red indicator lamp on a dark panel, going dim, shallow depth of field.
- **N2-06:** [STYLE HEADER] Dust floating in a beam of light from a monitor in a dark room.

---

## N3: "Civilian radar lost it. Military radar kept tracking something, far off its route." (10.6-15.8 s)

### N3-01 | Radar installation at night
- **Use:** establishing shot; **Veo candidate** for the rotating antenna.
- **Prompt:** [STYLE HEADER] A large rotating radar antenna on a ridge at night against a cloudy sky, red aircraft warning lights glowing, a low concrete building below with one lit window, wide shot, silence, a hint of mist.
- **Veo prompt:** "The large radar antenna rotates slowly and steadily; clouds drift behind it; the red warning light blinks; the camera creeps in a few percent; no cuts."

### N3-02 | Military operations room (amber)
- **Use:** contrast with the civilian green room.
- **Prompt:** [STYLE HEADER] A dim operations room lit in amber, large monitors on the wall glowing orange with abstract tracks (no readable text), two silhouettes of operators with headsets seen from behind, a map table at the edge of the frame, rich amber haze.

### N3-03 | Paper chart top-down
- **Use:** plotting inserts; the red track continues in code.
- **Prompt:** [STYLE HEADER] Top-down view of an aviation paper chart on a table at night, a pencil, brass dividers and a steel ruler lying across it, a few push pins, thin printed coastlines and dotted printed routes (no readable words), warm lamp light from the upper left, soft vignette.

### N3-04 | Chart macro with dotted route
- **Use:** shallow-focus macro the red line leaves.
- **Prompt:** [STYLE HEADER] Macro of a paper chart with a dotted printed route line running across the frame, a pin head in focus, the rest softly blurred, fine paper fibre texture, warm lamp light.

### N3 tiny details (optional)
- **N3-05:** [STYLE HEADER] A pencil tip and a faint graphite line on paper, macro.
- **N3-06:** [STYLE HEADER] Headphones hanging on a hook in a dim control room, rim-lit in amber.

---

## N4: "Then, nothing." (16.1-17.2 s)
Pure black and a ping ring. **No images needed.**

---

## What I do with these (so you know what each is for)
| Shot | Move I build |
|---|---|
| N1-01 | depth parallax push-in 6 %, rain drops sharper than the plane (rack focus) |
| N1-02 | static plate; the split-flap board is built on top |
| N1-03 | 2.5D rack focus from the pass to the window |
| N1-04 | 2.5D forward push; replaced by your Veo clip if it looks better |
| N2-01 | slow push toward the monitors with flicker |
| N2-02 | radar UI, sweep and blip composited on the glass with CRT scanlines |
| N2-03/04 | cutaways; the dead screen takes the glitch |
| N3-01..04 | amber/green contrast, sweep-wipe transitions, red track draw-on |

## Checklist before you upload
- [ ] S0 chosen and used as the reference for all others
- [ ] Nothing has readable text, logos or faces
- [ ] The grain, teal-navy and amber look is consistent across shots
- [ ] Files named exactly `N1-01.png` ... and placed in `inputs/mh370/` (just upload them here in chat; I will place them)
- [ ] Tell me which Veo clips (N1-04, N3-01) you generated, if any
