# Style study: "A teenager hacked Rockstar from a hotel room" (VHS-style retro documentary edit)

Source: reference video `ref1`, 720x1280 (9:16), 30 fps, 1378 frames (45.93 s), H.264 ~1.9 Mbps, AAC audio.
Purpose: capture the **style** (pacing, transitions, camera, type, texture, audio) so it can be reproduced on a different story.
We reproduce style and technique, never their frames, music, voice, characters or logos.

Evidence tags: **MEASURED** (computed by a script, n given), **VISUAL** (read from frames by eye, frame numbers given),
**INFERRED** (reasoned from the above), **UNTESTED** (not yet measured). Frame numbers are 0-based at 30 fps.
Contact sheets: `docs/styles/ref1/` (`contact_sheet.jpg`, `trans_sheet_1..4.jpg` = frames c-6..c+6 around each change).

---

## 1. What this video is (one paragraph)
A 46-second true-crime explainer told as a chain of **AI-generated still images that move** (slow camera push/pull, light
parallax), with a fast narration, word-by-word captions, date title cards, neon/UI overlays, and a grain + halftone "VHS/retro"
finish. Every scene is a new image; the energy comes from **transitions that are themselves designed shapes** (zoom-blur whip,
hooded-silhouette matte, circle iris, vertical push, light bloom, page curl) rather than from camera work inside the shots.
It ends with a retro CRT-TV sign-off card with a green call-to-action pill.

> **Read first:** the transition-level numbers (exact frames, curves, cadence, verified rebuild) are in `ref1-transition-mechanics.md`. Where the two disagree, the mechanics document is the later and more careful one.

## 2. Pacing (MEASURED, n = 27 shots, 26 scene changes)
- 27 shots in 45.93 s: **mean 1.70 s, median 1.53 s**, range 0.27 s to 5.67 s; **0.57 scene changes per second**.
- Rhythm is irregular on purpose: a burst of 0.3-0.8 s shots during the "reveal/escalation" (f141-200), then 1.2-2.5 s holds
  while the voice explains, one long hold of **4.5 s** (f713-846, the Fire TV sequence) and a **5.7 s** end card.
- About **6 of 26** changes are one-frame hard cuts (f75, f360, f713, f953, f1050, f1208; VISUAL, the detector also flags f30, f177, f311 as single-step but those are the start of a blur/flash transition). The other ~20 are **designed transitions of 4-17 frames**.
- Opening hook: the first scene change is at **f30 (1.0 s)**; the whole opening line ("One teenager hacked GTA 6...") is covered by 3 scenes.

- **Frame cadence (MEASURED):** frames 0-545 and 1026-1049 play at **20 fps** (every frame with f mod 3 = 1 repeats the previous one); the rest is true 30 fps. This stepped feel is part of the look.

## 3. Narration and captions
- Voice (MEASURED): 103 words, **2.26 words/s (~136 wpm)**, median 0.36 s word-to-word, 12 pauses > 0.45 s (longest 0.82 s at 4.52 s).
  Language en (p = 1.0). Whisper cannot say whether the voice is synthetic or human; **UNTESTED**.
- **Scene changes follow the words, not the sound effects** (MEASURED, n = 26): 17 of 26 changes land within **+/-150 ms of a word start**;
  only 6 of 26 sit within 100 ms of a low "boom" onset. Rule: *cut on the word that names the new thing*
  (e.g. f546 on "2022", f605 on "fire", f1026 on "Lucia", f1050 on "Days").
- **Word-by-word caption** (MEASURED, 82 samples + VISUAL): starts at f360 and runs to about f996. One word at a time, centred at
  **x 49.9 %, y 71.1 %** of the frame, text height **~3.2 % of frame height (~41 px at 1280)**, **monospace**, white, inside a small dark
  semi-transparent rounded box, no outline. The box resizes to the word. Words are replaced, not typed (hard swap on each word start).
- Before f360 the key phrases are shown as **large kinetic text** instead (VISUAL): "Using only a Hotel TV." builds word by word in the top
  third (f96-132); the name label "Lapsus$ Group" is neon red.
- **Date cards** (VISUAL): "February" (f276) -> "February 2022" (f300), "September" -> "September 2022" (f552-600). Light geometric sans, white,
  ~3.5 % of frame height, slightly soft glow, sits slightly above centre of a slowly drifting shot (that shot tilts upward ~10 % of frame width per second, MEASURED f273-310); the second word is added, the card is not replaced.
- **List build** on the sunset scene (f953-1025): six lines ("He / Exposed / GTA / 6's / Female / Lead") appear one under another, ~12 frames apart, thin
  white sans, each synced to its spoken word (VISUAL). On grunge texture (f1056-1110): "DAYS / LATER / POLICE ARRESTED / HIM A9AIN" builds line by line,
  heavy condensed sans with distressed texture, last line has a swapped glyph (A9AIN) (VISUAL).

## 4. Transition catalog (VISUAL frame ranges; measured luma/zoom/sharpness in `analysis`)
Each entry: frames, technique, what makes it feel designed, how to rebuild in Remotion.

| # | Frames | Technique | Notes / how to rebuild |
|---|---|---|---|
| T1 | 29-36 (7 f) | **Scale-through match cut with a red hit**: the camera dives into the lit window of the building and the glow becomes the monitor in the room (see mechanics doc) | out-scene scales up and blurs (sharpness drops from ~300 to ~22, zoom +4.5 %/frame MEASURED), red overlay at ~60 % peak, in-scene starts blurred and settles; rebuild: two layers, `scale` + CSS blur + red `mix-blend` overlay, same bezier on both |
| T2 | 36-44 | **Push-in + pop-up arrow** | camera pushes ~16 %/s (MEASURED f38-74), white arrow pops on the monitor |
| T3 | 75 | **Hard cut** wide room -> POV hands | nearest audio hit is 159 ms after the cut, nearest word start 200 ms before it |
| T4 | 141-158 (~17 f) | **Silhouette matte wipe**: a white hooded-figure shape grows from the bottom edge until it fills the frame, then fades to reveal the next image | figure = mask; solid white while growing (~15 f), then ~6 f cross-fade to the crowd scene. Rebuild: SVG silhouette path scaled from bottom-centre as a `clip-path`/mask, white fill, then opacity fade |
| T5 | 168-176 | **Cross-dissolve + slow push** crowd | soft; subject stays centred |
| T6 | 181-184 | **Ghost silhouette pulse** | translucent white copy of the subject silhouette flashes ~4 f to point at him |
| T7 | 201-207 (7 f) | **Face-card slide-in with red connector lines** | mugshot card enters from top-right, red outline + lines drawn to the subject, mono labels (Name / Group / Age) with a red highlight row |
| T8 | 266-280 (14 f) | **Vertical cover push**: next scene rises from the bottom over the crowd, which only drifts up ~15 % as fast (parallax; MEASURED) | incoming layer translate Y with strong ease-out (seam 0.87 -> 0.05); see mechanics doc for the 10/50/90 % frames |
| T9 | 309-317 | **Red flash / glow burst** into a desaturated laptop shot; f324 colour -> **black and white** | red overlay peaks f311, 4-6 f decay; desaturate = grade change on the layer |
| T10 | 360 | **Hard cut** to a close-up as the first caption word appears | (an earlier note called this a focus pull; the numbers do not support it: sharpness is 208 on the first frame and stays 208-217) |
| T11 | 404-412 (8 f) | **Lateral slide / whip** between two shots of the same man | horizontal translate of both layers with motion blur |
| T12 | 444-450 (6 f) | **Circle iris wipe from the top** reveals the hotel room; red glow ring on the subject | circle radius grows from top-centre (clip-path circle), glow ring is a radial gradient |
| T13 | 498-506 | **Object passes the lens** (officer sweeps across) hides the cut into the door scene | foreground figure moves across with blur |
| T14 | 540-552 (12 f) | **Circle iris wipe** again (beige disc sweeps down over the police shot) into the black TV "September" card | same iris recipe, direction top -> down |
| T15 | 655-667 (12 f) | **Bokeh bloom reveal**: an orange blur blob grows on the black TV and resolves into the "fire tv" logo | radial gradient + blur, then logo fades in sharp; dissolve + defocus |
| T16 | 711-713 | **Tilt / hard cut** to the Fire TV shot, held 4.5 s | the long hold is the breathing space of the video |
| T17 | 889-899 (10 f) | **Page-curl / peel** of the on-screen UI into the "90+ CLIPS" grid | 3D curl of the TV content; rebuild with a CSS 3D rotation + gradient shade, or a simple wipe + shadow |
| T18 | 953 | **Hard cut** to a sunset gradient scene (blurred first frames, text lines then sharpen in) | |
| T19 | 1024-1036 | **Continuous move across a matching object** (car pillar): sunset window view pulls away, the woman enters; a 7 % zoom-out, mild blur (MEASURED) | |
| T20 | 1050 | **Hard cut to black grunge texture** (hits a low boom, 4 ms) | text builds line by line |
| T21 | 1132-1148 (16 f) | **Vertical push-up of a news document** over the text, then slow zoom-in (+12.8 %/s) and a **hand-drawn red circle** around the date | circle is drawn on (stroke trim), ~12 f |
| T22 | 1208 | **Hard cut, white page -> dark amber** (lands on a low boom, -3 ms; the word starts 293 ms later), then the retro TV rises in | the only change where picture and sound hit on the same frame |
| T23 | 1290-1362 | **End card**: TV text types "Learn with Project Files", green pill fills like a loading bar and types "EarnEdits.com" | pill: rounded rect ~32 % of width, #2EE64D-ish green (VISUAL), typewriter ~3 f per char |

**Rule of thumb the video follows (INFERRED, 23 listed transitions):** about one in four are plain hard cuts; the rest are *shape-driven* (silhouette, iris,
page-curl, bloom) or *motion-driven* (whip, push-up, slide). Transitions are 4-16 frames, never longer than ~0.55 s. The same iris recipe appears twice
and the vertical push-up twice, so the transitions work as a small **reusable kit** rather than 20 one-offs.


## 4b. In-screen animations ("something happening inside something") - read from frames, NOT yet measured numerically
The reference repeatedly puts animated interfaces on a monitor or TV that sits inside the photograph (screen replacement). Frame ranges are +/-3 f.
| # | Frames | What happens on the screen |
|---|---|---|
| S1 | 80-146 | Rockstar-style loading screen: logo blurs in (f80-86), a red progress bar fills with a percentage readout, a code-text panel sits on the left, a diagonal glass sheen sweeps across the screen (~f98) |
| S2 | 756-804 | The same loading screen again, brighter, bar reaching ~95 % |
| S3 | 804-812 | A new page folds/unrolls in from the right edge and replaces the screen |
| S4 | 812-892 | Forum page: green avatar tile, lines of text, highlighted links; mostly still with a slight settle |
| S5 | 889-899 | Page peel to a dark screen (measured as T17b) |
| S6 | 900-916 | A grid of thumbnails pops in, tile by tile (staggered) |
| S7 | 916-948 | The grid blurs, a number appears ("9"), then "90+ CLIPS" pops in with scale/blur while the TV shrinks as the camera pulls back |
| S8 | 1218-1235 | A retro TV shows the previous scene on its screen (picture in picture); a cursor clicks at f1235 |
How to build: draw the interface in HTML/CSS (bars, counters, grids, text), warp it onto the monitor with a 4-corner perspective transform (matrix3d), then add the glass look (glow, reflection, moire, sheen sweep). Folds/peels are approximated with CSS 3D folds or a shader.

## 5. Camera and depth (MEASURED per shot, zoom/pan as % per second; + = push-in)
- Many shots are **almost static** (|zoom| < 2 %/s, flow < 0.3 %/frame): 9 of 22 measured shots (shots under 1 s were skipped). The motion is in the transitions.
- Deliberate moves: push-in +16 %/s (f38-74), **document zoom-in +12.8 %/s (f1132-1207)**, slow drift down -5 to -10 %w/s on f273-310 and f324-409,
  pull-outs -12 %/s (f410-499), -17 %/s (f953-1025) and the fast whip -62 %/s (f1026-1049).
- Depth: faked with **blurred edges / tilt-shift look** and vignette; no true 3D camera. Subject stays near centre; text sits in lower third (y ~71 %).
- Images are 9:16 AI stills with extreme shallow depth of field. **UNTESTED:** whether there is parallax between layers (needs layer tracking).

## 6. Colour, texture and finish
- Global palette (MEASURED, 40 sampled frames, k-means): near-black #181614 (40 %), warm brown #3f3232 (26 %), skin/amber #a97b61 (16 %), steel blue #415780 (10 %), off-white #d8cacb (8 %).
- **Colour changes with the story** (MEASURED per shot): opening cool navy/teal (#243456, #213854), middle section crushed blacks with red accent,
  then **warm amber/brown** for the hotel and Fire TV (#bc9375, #1a110e), a saturated purple/orange **sunset** insert (#3542a8, #ea9f6d), a monochrome grunge block,
  white document, and a warm amber end card (#1f150d, #8a4d1f). Accent colours: **neon red** for danger/labels, **green** for UI/CTA.
- **Texture** (MEASURED grain sigma 2-8 in flat areas; 0 in clean footage; VISUAL halftone): visible **halftone dot screen + film grain + dust specks** over everything,
  strongest on the sunset (8.0) and warm hotel shots (5-7), weakest on the end card (1.7) and document (2.6).
- **Vignette** (MEASURED corner/centre brightness 0.3-0.8 on most shots = strong dark corners).
- Glow/bloom on neon text and on the ghost silhouette, slight chromatic/VHS softness on text (VISUAL, **UNTESTED** numerically).

## 7. Audio (MEASURED)
- Integrated loudness **-17.7 LUFS**, true peak **-0.1 dBTP** (hot), loudness range 2.3 LU = very even.
- Music bed under the voice, ducked roughly **15 dB** while the voice is active (stem estimate; this method under-reads on synthetic tests, so treat as ">= ~10 dB").
- 179 onsets: 39 low "boom" hits (0.85 per s), 11 high ticks, 129 mid. **Tempo detection is not reliable here** (143.6 BPM, only 21 % of onsets on a grid) because the voice dominates; do not copy this BPM.
- Boom hits are placed at section starts (e.g. 0.37-1.24 s opening, f1050 and f1208), not on every cut.

## 8. Rebuild kit for another video (recipe)
1. Script first; split into **beats of 1-3 s**, one image per beat. Mark the **word that names the new thing** and cut on its start (+/-150 ms).
2. Generate/choose 9:16 stills with strong subject, shallow depth of field. Keep the same lighting family per section (cool -> warm -> mono -> warm).
3. Build 6 reusable transitions: zoom-blur whip (red), silhouette/shape matte, circle iris, vertical push-up, bokeh bloom, page curl. Use hard cuts for 1 in 5.
4. Captions: one word at a time, mono font, dark rounded box, centred at y 71 %, 3.2 % text height. Kinetic big text for the 3-4 key lines.
5. Overlays: face/ID card with red connector lines, neon label with glow, hand-drawn circle (stroke trim), arrow pop.
6. Finish: halftone dots + grain (sigma ~5) + vignette (corners ~0.5) + gentle bloom on lights. Add dust specks.
7. Sound: voice at about -17.7 LUFS integrated, bed ducked >= 10 dB, a low boom on 3-4 chosen hits (opening, a reveal, the end), not on every cut.
8. Sign-off card: retro TV, typed title, green CTA pill that fills like a progress bar then types the URL.

## 9. Not yet measured (next, if you want exactness)
- **Easing curves and durations of each element** (T1 blur ramp, T4 silhouette growth, T7 card slide, T12/T14 iris radius, T21 circle draw): needs per-element tracking
  with `va track`; currently only frame ranges are read by eye (+/-1-2 frames).
- Exact fonts: caption font looks like a mono (JetBrains/IBM Plex Mono family), headline like a condensed grotesque with a distress texture. `va fonts` can rank candidates from a crop.
- Whether the voice is synthetic and what music it is (cannot be answered by these tools).
- Numeric halftone dot pitch and grain pattern (shape of the overlay), VHS tracking/chromatic offsets.

## 10. Tool and data notes
- Cuts were found with the new content-change detector (`va cuts`, `scenes.json`) plus two I confirmed by eye (f168, f324, in `manual_cuts.json`); the first detector missed ~20 changes on this busy footage, which is why it was replaced.
- Technique names for transitions are read from the frames; the automatic classifier flagged 21 of 26 windows "needs visual review", as expected for real footage.
