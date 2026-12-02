# Motion log: every move in the MagnatesMedia-style demo, why it is there, how it is built
Measured on all 625 frame pairs (`magnatesmedia_motion6.csv`: per frame camera pan x, pan y, zoom, roll, residual) + column-band flow, viewed on every-frame sheets. Units: pan/zoom in % of frame per second (30 fps), + zoom = push in, pan x negative = the picture slides left (camera moves right), pan y positive = the picture slides down (camera moves up).

## 0. Three things the motion data corrected (read first)
1. **Global fit can be dominated by one layer.** In the boy pass the fit says "zoom 139 %/s". Column-band flow shows the left half moving -11 to -18 px/frame while the right half (houses, far town) moves 0 to -0.1. So that move is **a foreground layer (the boy) scaling up and sliding left over an almost static background**, not a camera dive. Rule: always split flow by region before calling something a camera move.
2. **The "slow tilt" in the town shot is the sky layer only.** Row-band flow: top (sky) v = -0.6 to -1.1 px/frame, ground rows about 0. Clouds drift upward/forward on their own layer; the town is a locked plate. 
3. **No deliberate roll.** Apparent roll (up to -7.7 deg/s at f406, -5.6 at f234) occurs only inside lens-distorted moves (window lattice, man's shoulder). Treat it as distortion, not a dutch tilt. Vertical motion is also tiny (|pan y| mean 3 %/s): the film is almost entirely sideways + in/out; the one up-drift (+12 %h/s at f374) is the zoom origin sitting above frame centre while we dolly to the window.
Low-light caveat: in the dark opening, flow is measurable only on lit edges, so Move 1 numbers are medium confidence.

## 1. The camera vocabulary this film uses (what, when, why)
| Move | What it looks like | Used at | Why then (story function) | Don't use it when |
|---|---|---|---|---|
| **Slow pull-out + pan right in the dark** | scene slides left, shrinks slightly (zoom -15 %/s mean, pan -8 %w/s) | f45-145 | We are *entering a place we have not seen*; the camera discovers the room, the window and the mother are revealed by the move, not by a cut | The viewer already knows the place |
| **Near-still hold with micro-drift** | 0-6 %/s, light changes only | f146-208 (mother 2.1 s), f293-330 (baby) | The *emotional beat*: the picture is allowed to be read; the line "born" lands here | Anything that must be read must be held; do not move text-bearing frames |
| **Lateral pan hidden by a foreground figure** | whole frame slides left at -43 %w/s peak, a big soft-focus man crosses | f209-292 | **Time/place jump with no cut**: mother's room to baby's room; the foreground body is the "curtain" that hides the stitch | When there is no second environment to travel to |
| **Dolly in through an opening** | zoom ramps to 75 %/s at f375, distortion, light streak, white-out | f331-440 | **Crossing a threshold**: from inside (baby, dark, past) to outside (boys, bright, future); pushes the viewer into the next idea | If the next scene is not behind the object you push into |
| **Rack focus (blur to sharp)** | boys behind the glass are soft at f238-330, sharpen f340-420 | same window | Curiosity then clarity: "who are they?" becomes "the two brothers" at the exact line | A shot with nothing to resolve |
| **Layer pass (foreground character leaves)** | boy's face grows and slides left, background static | f479-530 | **Handoff from people to place**: we stop looking at the boys and see the town they come from; the line moves from "brothers" to "town known for shoe factories" | Never on faces you want the viewer to keep |
| **Locked plate + drifting sky** | ground still, clouds move | f531-625 | The **exhale**: end of the story beat; stillness plus living sky; room for the last words and the tail | If you still need information to arrive |
| **Parallax of in-world text** | "1898" leaves faster than the wall | f60-102 | Text belongs to the world, so it obeys the camera; the year is a *place in time*, not a caption | Not for labels the viewer must finish reading |
| **Exposure ramp** | luma 2 to 125 | whole film | Dark = past/poverty/birth; bright = world opening; light is the plot | |
Pacing law: **the camera accelerates through the film** (peaks 15, 43, 75, 139(layer), then rest) and the **hold lengths shrink then end in a long still**. Moves are 1.7-3.6 s with bell-shaped speed (ease-in-out, peak at 43-61 % of the move); the largest moves always begin on a sentence boundary or a key noun.

## 2. Move by move (frames, numbers, how to rebuild)
**M0 Title poster f0-10.** Static still (10 identical frames), hard cut to film at f10/11. Why: a thumbnail/hook the way YouTube Shorts expect; contrast between colour poster and dark film gives the first "contrast beat". Build: image + code gradient fill + glow; one cut.
**M1 Room reveal f45-145 (3.3 s).** Zoom -15 %/s mean (peak -29 at f111), pan x mean -8 (peak -13.5 at f105), pan y 0. Text "1898" fades in digit by digit f21-50 then leaves left f60-102 at about 2x wall speed. Window brightens f77-90; mother enters from the right edge f97-112. Layers: wall/shelf (far), text (near), mother (in plate). Why: begins at black so the story starts with *a number* (time), then the world assembles around it. Build: wide dark plate; camera scale 1.0 -> 0.9 and x -> -8 %w/s over 3.3 s (cosine ease); text layer parallax factor 1.8; exposure up with the move; mother is part of the plate (no separate layer needed).
**M2 Mother hold f146-208 (2.1 s).** Zoom ~+0.5, pan -6 to -13 (accelerating at the end, anticipating M2). Why: the line "...was born into a poor family" needs a readable, calm picture. Build: slow scale 1.00 -> 1.01, keep dust specks and light breathing.
**M3 Man pan f209-292 (2.8 s).** Pan -26 %w/s mean, peak -43.5 at f243; column-band flow -4 to -6 px/frame across all columns (bg and man move together, man slightly faster); zoom swings +13 then -8; apparent roll -5.6 at f234 from the man's soft, near body. Man enters f214, centred f240, gone f270. Two plates are stitched: mother's room left, baby's room right; the baby plate already contains the boys faintly in the window (seed for M4). Why: "Just 2 years later, his brother was born": the passage of time through a cut-free jump, hidden by a person walking through frame. Build: one 2:1 plate or two plates side by side; foreground cut-out (alpha) at depth 0.6 with defocus blur 10 px, moving 1.15x the plate speed; ease-in-out over 2.8 s; start the move 0.15 s before the narrated word.
**M4 Bed hold f293-330 (1.2 s).** Zoom +1, tiny drift. Why: the baby is the subject of "Adi was born"; the glass shows the unknown boys (suspense).
**M5 Window dolly f331-440 (3.6 s).** Zoom +37 mean, peak +75 at f375 (43 % into the move), flow outward grows from 0.3 px/frame at the centre to 2-5 px at the edge (superlinear = barrel distortion); apparent roll -7.7 at f406; pan y +12 %h/s at f374 (zoom origin above centre). Layer behaviours: shutters open outward f351-360, lattice scales fastest and bends f361-400, stone wall grows on the left f361-410, bars slide off sideways f401-440, boys scale slower than the lattice, sky slowest; blue-cyan flare crosses f360-380; luma peaks 127 at f377; the glass is semi-transparent and the exterior is blurred at first, sharp from f390. Why: the line "It is fair to say the two brothers had a difficult childhood" arrives as we *step out of the nursery into their world*. Light is the cue: it brightens as the childhood begins. Build: see `remotion-app/src/starry/WindowPush.tsx`; parameters: S(t)=exp(ln 9 * ease(t)), lattice scale S^1.14, bar curvature k = 0.2 sin(pi p), exterior blur 13 px -> 0 across the first 55 %, flare at 50 % of the move, exposure +35 %.
**M6 Boys settle f441-478 (1.2 s).** Zoom +12 to +14 %/s constant slow push, pan -2 to -6; left boy turns head f451-478. Why: the boys address us; reading time for "difficult childhood".
**M7 Boy pass f479-530 (1.7 s).** Foreground layer: boy's face scale up, slides left at -11 to -18 px/frame at f504-508 (peak f507), background right half stationary (0 to -0.1 px/frame), clouds fast; global fit (zoom 139, pan -47) is the *layer*, not the camera. Rotation +4 deg/s at f499 (head tilt). Why: moves attention from the people to the town ("in a small town in Germany known for its shoe factories"); the face is the "curtain" that clears to reveal the place. Build: separate cut-out layer for the right boy; scale 1.0 -> 2.6 and x -> -110 % over 30 frames with ease-in; defocus blur growing with scale; background static with +3 %/s push; time-lapse cloud layer.
**M8 Town drift f531-625 (3.1 s).** Plate static, sky layer drifting up/forward (v -0.6 to -1.1 px/frame in the top row only), global zoom +6.6 mean (small), roll -1 deg/s (sky layer rotation of the cloud card). Why: the exhale; the narration ends at 18.86 s, picture keeps living for 2 s of room tone. Build: still plate; clouds as a separate transparent layer translating 0.25 %/s plus slow scale; end on a held poster frame.

## 3. How to decide when to use a move (so we do not use them blindly)
Before putting a move in a film, answer in writing:
1. **What changes for the viewer when it ends?** (place, time, person, knowledge, mood). A move without a change is decoration.
2. **What line is it carrying?** The big move starts at a sentence boundary or a key noun, and the *landing* of the move coincides with the idea.
3. **What hides or carries the change?** A body, a doorway, a window, light, focus. If nothing, use a hold or a cut.
4. **Is it earned?** Speed escalates across the film (small first, biggest last). Do not open with the biggest move.
5. **Is a rest following it?** After every large move: 1-3 s hold or drift.
6. **Depth.** Which layers move at which ratios? Near moves faster, far slower; text near; sky separate; blur grows with nearness.
7. **Direction.** Sideways pans for time/place travel (the film pans right = forward in time); pushing in = *attention and emotion*; pulling out = *discovery*; vertical is nearly absent (use sparingly; it reads as reveal or ascent); roll is unused (it reads as unrest).
8. **Light.** Which move carries the exposure change?
9. **Sound.** This film uses none; our version may add one soft swell per large move, never a hit.

## 4. Recipe table (parameters to copy as defaults, then vary)
| Move | Duration | Peak speed | Curve | Layers | Blur |
|---|---|---|---|---|---|
| Discovery pull-out + pan | 3.3 s | zoom -29, pan -13 | cosine, peak 55 % | 2-3 | none |
| Reading hold | 2 s | under 6 | linear creep 0.5 %/s | plate + dust | none |
| Time-jump pan hidden by a person | 2.8 s | pan -43 | cosine, peak 51 % | plate (wide) + cut-out at 1.15x | cut-out 10 px |
| Threshold dolly | 3.6 s | zoom +75 | cosine, peak 43 % | 4 depth layers + flare | exterior 13 px to 0 |
| Layer pass | 1.7 s | layer 15 px/frame at 360 w | ease-in, peak 61-76 % | cut-out + static plate + sky | grows with scale |
| Exhale | 3 s | under 16 | creep | plate + drifting clouds | none |

## 5. What still cannot be known from the file
How the images were cut into layers (inferred), exact easing function (measured as bell-shaped, not bezier-fitted for the layer moves), any motion blur applied at render (visible only in the man and the boy: soft edges), and why the Japanese dub exists. These affect how we generate assets, not the grammar.
