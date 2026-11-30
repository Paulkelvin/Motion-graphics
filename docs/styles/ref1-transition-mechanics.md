# ref1 transition mechanics: measured frame by frame

Companion to `ref1-retro-documentary-style.md`. Every number here comes from `va/mechanics.py` run on the reference
(`scripts/ref1_mechanics.py`, data in `analysis/ref1/mechanics.json`), after looking at **every frame** of each window
(`analysis/ref1/allframes_*.jpg`). Tags: **MEASURED** = computed on all frames of the window; **VISUAL** = read from the frames;
**UNTESTED** = not measured. Frame numbers are 0-based, 30 fps. "10/50/90 %" = frame at which the move is 10 / 50 / 90 % complete
(more robust than a bezier when the motion is stepped). Easing is fitted only on frames that carry new information.

## 0. Findings that change how to rebuild it

1. **The first third plays at 20 fps.** In frames 0-545 and in 1026-1049 every frame with `f mod 3 = 1` is an exact repeat of the previous frame
   (pattern: new, repeat, new / new, repeat, new ...). 357 of 1378 frames are in such sections, and the repeat always lands on `f mod 3 = 1`.
   Frames 546-1025 and 1050-1377 are true 30 fps. MEASURED (202 repeat events, 0 repeats on the other phases).
   Rebuild: `shown(f) = f - (f % 3 === 1 ? 1 : 0)` in the 20 fps sections (exported as `cadence20` in `remotion-app/src/Kit.tsx`).
2. **Some reveals are stepped, not eased.** The first iris (f443-452) holds 3 frames, jumps, holds 3 frames, jumps: area 0.14, 0.18 | 0.37, 0.39, 0.40 | 0.61 ... (MEASURED).
   A bezier through these points is a poor description; replay the keyframes or use a 3-frame step.
3. **Flashes are instant hits that decay, not fades in.** Red tint jumps in ONE frame (f30: -38 to +97; f311: 6 to 41.5) and decays over 6-8 frames. MEASURED.
4. **Push-ups are covers with parallax, not a single strip.** The incoming scene moves about 6x faster than the outgoing one
   (T8: 0.059 vs 0.010 of frame height per frame; T21: 0.044 vs 0.008). MEASURED.
5. **Two things I first described by eye were wrong** and are corrected here: T10 is *not* a focus pull (sharpness is already 208 on the first frame and stays 208-217),
   and T19 is a gentle 7 % zoom-out joined across a matching object, not a hard whip (sharpness only drops 824 -> 615).

## 1. Per transition

| # | Frames | What it is (VISUAL) | Measured mechanics | Cadence |
|---|---|---|---|---|
| T1 | 28-38 | **Scale-through match cut with red hit.** The camera dives into a lit orange window of the building (f33-35, window at frame centre); the glow becomes the monitor in the hotel room at f36. Red tint, vertical streaks and blur hide the swap. | red tint (mean R - mean(G,B)): -38 (f29), **+97 (f30)**, 97 (31), 72.7 (32), 27 (33-34), -24 (35), -52 (36). Sharpness 22 (f30-31) -> 31 (32) -> 50 (33-34) -> 75 (35) -> 121 (36-37) -> 168 (38). Saturation 200 at f30 -> 104 at f33. | 20 fps |
| T2 | 36-44 | Push-in on the room, white arrow pops on the monitor f40-44 | zoom +16 %/s over f38-74 | 20 fps |
| T4 | 139-165 | **Silhouette matte.** A white hooded figure rises from the bottom edge; it is the same hooded man who is in the next scene. Then the white fills out to a normal picture of him while the old scene fades behind (crowd scene starts zoomed in and pulls back, VISUAL). | height 0.24 (f141) -> 0.76 (f155); 10/50/90 % at **f140.3 / 142.7 / 149.0** (fast start, decelerating). Area 0.10 -> 0.52 of the frame (area grows ~size^1.5, width ~size^0.7, fully wide by f147). White fill stays solid until f155, then fades: 90/50/10 % at **f156.3 / 158.6 / 161.9** (about 6 frames). | 20 fps |
| T6 | 178-186 | **Ghost pulse.** A translucent white copy of the subject silhouette flashes on him (f180-181). | luma 23.9 -> 31.2 for 2 frames, back to 24 | 20 fps |
| T7 | 196-212 | **Face card slides in from the right edge** with red connector lines already attached to the subject. | card left edge 0.96 W (f196) -> 0.62 W (f212); 10/50/90 % at **f196.6 / 200.3 / 208.0** (decelerating, ease-out) | 20 fps |
| T8 | 264-284 | **Vertical cover push.** The bar scene rises from the bottom over the crowd; outgoing drifts up slowly. | seam y 0.87 (f266) -> 0.05 (f279), gone f281; 10/50/90 % at **f265.6 / 270.1 / 276.2**; bezier ~ (0.71, 0.99, 0.30, 0.71) = strong ease-out. Outgoing layer drift 0.010/frame vs seam 0.059/frame. | 20 fps |
| T9 | 306-326 | **Red hit into black-and-white.** NVIDIA UI window pops at the bottom (f307-310), then a one-frame red hit; the picture is B&W by f318. | red tint 6 (f310) -> **41.5 (f311)** -> 37.7 -> 30.5 -> 19.7 -> 7.4 (f317) -> 0 (f318). Saturation 185 (f311) -> 55 (f317) -> 19 (f318). Sharpness 10 (f311) -> 49 (315) -> 149 (318) -> 320 (f320): blur releases over 9 frames. | 20 fps |
| T10 | 360 | Hard cut to a close-up, first caption word on the same frame. **Not a focus pull** (sharpness 208 at f360, 217 at f366). | luma 41 -> 53 at the cut | 20 fps |
| T11 | 402-414 | **Pillar passes the lens** (a stone pillar crosses the frame f404-408) and hides the cut between two shots. | camera pan unreliable under occlusion (phase correlation ~ -0.04 of width total); pillar edge VISUAL only | 30 fps |
| T12 | 441-452 | **Top-down circular reveal, stepped, with a match on the body.** The same man's body continues; the hotel room appears inside a disc that grows from the top centre. | new-content area 0.14 (f443), 0.18 (444); then **0.37 (445), 0.39, 0.40**; then **0.61 (448), 0.62, 0.64** ... 0.69 (451). Three keyframes with 3-frame holds. | stepped |
| T13 | 498-506 | **Object passes the lens**: an officer crosses the foreground f500-503 and the door scene is behind him. | VISUAL | 20 fps |
| T14 | 538-554 | **Second top-down circular reveal** (a big beige disc descends; its bottom arc sweeps down f540-546; the wall/TV scene is inside). | new-content area 0.12 (f540-542), 0.34 (543-545), 0.47 (546-548), 0.53 (549), 0.57 (550), 0.60 (551), 0.69 (552): 3-frame holds, then per-frame | 20 fps then 30 fps |
| T15 | 652-670 | **Bokeh bloom reveal.** An orange blur blob sits on the black TV (the stick's LED), grows and shifts to the centre, "fire tv" resolves inside it f664-669. | glow area 0.40 -> 0.17 (f662) -> 0.24; peak brightness 168-195, jumping to **232 at f667** when the logo appears | 30 fps (78 % unique) |
| T17 | 743-756 | **Page peel** from the left reveals the Rockstar screen over the Fire TV logo. | progress to final picture 0.08 (f745) -> 0.50 (f756); 10/50/90 % at f744.3 / 750.0 / 754.3 | 20 fps |
| T17b | 886-902 | **Page curl** of the forum UI from the bottom-left diagonal, revealing the clip grid. | progress 0.05 (f889) -> 0.51 (f896) -> 0.74 (f902); 10 frames for the first half | 30 fps |
| T19 | 1024-1036 | **Continuous move across matching object**: the sunset seen through a car window pulls away and the woman enters; the car pillar is the anchor. | cumulative scale 1.00 -> 0.93 (a 7 % zoom-out); sharpness 824 -> 615 (f1028) -> 760 | 20 fps |
| T21 | 1128-1146 | **Document cover push** over the "DAYS LATER" text, then the document keeps scrolling and zooms. | seam y 0.95 (f1128) -> 0.05 (f1145); 10/50/90 % at **f1129.5 / 1132.5 / 1139.1**; bezier ~ (0.24, 0.26, 0.16, 0.77): very fast start, long tail. Outgoing drift 0.008/frame vs seam 0.044/frame. | 30 fps |
| T21b | 1170-1190 | **Hand-drawn red circle** drawn around the date. | stroke progress is an S-curve: 0.01 (f1173), 0.11 (1178), 0.30 (1180), 0.65 (1182), 0.89 (1185), 1.00 (1189). 10/50/90 % at **f1177.7 / 1180.9 / 1184.7**: the stroke is drawn in about 7 frames after a slow lead-in. | 30 fps |
| T22 | 1208-1236 | **Object-as-container rise.** Cut on a bass hit (-3 ms), the retro TV rises from the bottom; its screen shows the previous scene ("Hacked GTA VI" room) and a cursor clicks at f1235. | TV top edge y 0.86 (f1210) -> 0.57 (f1218) -> 0.50 (f1222) -> 0.44 (f1233); 10/50/90 % at f1208.3 / 1212.3 / 1223.8 (long ease-out) | 30 fps |

## 2. Layering and anchors (VISUAL, to be copied)
- **T1 anchor:** the lit window is centred in both A (end) and B (start); blur + red hide the swap; cut frame is the red peak (f30-31), B first sharp at f36.
- **T4 anchor:** shape continuity. A's white figure = B's hooded man; the white is the *same* silhouette that then turns into the photo. Layer order: B at the bottom, A above, white silhouette on top; the silhouette fades from white to B inside itself while A fades out around it.
- **T8 / T21:** B slides over A (B above), A keeps drifting upward ~15 % as fast as B. The face card (A) leaves with A.
- **T12 / T14:** B lives inside a growing circle whose centre is above the top edge; the subject's body (same person, same shirt) is shared by A and B so the disc seems to "reveal the room around him".
- **T22:** A's last picture is also the picture on the TV screen in B; the cut is hidden by the rise.

## 3. How well can this be rebuilt? (verification, MEASURED)
`scripts/make_kit_spec.py` turns the measured per-frame curves into `remotion-app/public/kit-spec.json`; `remotion-app/src/Kit.tsx` replays them on neutral
plates (original graphics, no reference footage). `scripts/verify_kit.py` runs the same measurements on the kit render and compares them with the reference:

| piece | RMSE vs reference (of the series range) |
|---|---|
| silhouette height (growth) | 0.0 % |
| silhouette area (shape realism, same height) | 4.9 % (max 6.6 %) |
| silhouette white-fill fade | 4.8 % |
| push-up seam | 0.2 % |
| circular reveal area | 0.4 % |
| card slide | 1.7 % |
| red stroke draw-on | 0.5 % |
| red-tint hit and decay | 3.8 % |

8 of 8 within 8 %. What this proves: the measurements capture the motion well enough to recreate it, including the 20 fps cadence and the stepped iris.
What it does **not** prove: the look of the images (AI plates, grain, halftone) or that a viewer cannot tell the difference. The kit uses placeholder plates and a simple hood.

## 4. Not done / limits
- **Not measured numerically:** T2 arrow pop, T11 pillar edge, T13 foreground figure, T15 text emergence, the crowd scene's pull-back after T4 (scale from head size), caption pop, date-card float, the iris circle radius (the circle fit failed where the subject is shared; area is reported instead).
- **T1 zoom** and **T19 pan** come from optical flow, which is unreliable under heavy blur; treat as approximate.
- **Page peels (T17, T17b)** are reported as progress to the final picture, not as a 3D curl; rebuilding the curl needs a hand-built 3D layer.
- Fitted beziers are descriptive; for stepped sections prefer the replayed keyframes.
