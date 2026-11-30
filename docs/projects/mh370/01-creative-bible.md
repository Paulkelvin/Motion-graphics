# MH370: creative bible

Working title: **"Last Contact"** (change freely).

## 1. The idea in one line
We watch the story through a flight tracker that loses its subject: **everything the audience sees is an instrument that once knew where the plane was**, and the film's grammar is about *signal*: signal sent, signal lost, signal found, signal gone again.

## 2. Three motifs that repeat (so the film feels designed, not assembled)
1. **The dot** (the blip). It starts as a label on a radar, becomes a dot in black, becomes the satellite we dive into, and ends as the empty sweep. One object, one story.
2. **The ping ring** (an expanding circle). A signal going out. N4: it finds nothing. N9: it becomes a ripple on real water (finds something). N13: smaller and fainter, finds nothing again.
3. **"Nothing."** Spoken three times (N4, N7, N8) in the same flat voice, each time followed by silence. The echo is the structure of the film.

## 3. Look
- **Camera language:** low, patient, observational; macro inserts on instruments and paper; shallow depth of field; wide establishing plates with room to move. No handheld shake in the facts, only in the brief human moments.
- **Colour script (act by act):**
  | Act | Beats | Palette | Meaning |
  |---|---|---|---|
  | Hook | N1 | teal-navy night, sodium-amber highlights | ordinary life |
  | Loss | N2-N4 | radar phosphor green and amber on black, **one red frame** | information lost |
  | Clue | N5-N6 | cold blue, starfield | the only thread, calm and vast |
  | Search | N7-N8 | deep blue-black, contour cyan, grid white | effort, emptiness |
  | Proof | N9-N11 | **first warm amber and pale gold** | something real |
  | No answer | N12-N14 | desaturated to near B&W, cool | grief without a face |
  | Close | N15 | radar green on black | the sweep, empty |
  Red is used only for loss (N2 hit, the circled evidence, the stamp). Warm appears only when real proof appears, so warmth means "something is real".
- **Texture stack** (measured on the reference, tuned for this subject):
  | Layer | Reference value | Here |
  |---|---|---|
  | Film grain | sigma 2-8 (flat areas) | sigma ~5 in night scenes; ~3 on the sea scenes; ~2 at the end; **none on N4's black** (silence = emptiness) |
  | Vignette | corners 0.3-0.8 of centre | ~0.5, deeper (0.35) on N12-N14 |
  | Halftone dots | visible on stills | light, only on photographic plates in Act 1 and the proof act; off on instrument graphics |
  | Halation/bloom | on lights and neon | on apron lights, phosphor, satellite panels |
  | Scanlines + phosphor + slight barrel curve | not in reference | **new:** all radar/monitor graphics (CRT feel) |
  | Dust, scratches | specks | sparse; heavier in the proof act (salt, sand) |
  | Paper grain, ink bleed | on cards | all document cards and the stamp |
  | Light leaks | none | **new:** one amber leak at N9 only |
  Cadence: **20 fps** (every third frame repeats, measured on the reference) for N1-N4, **30 fps** after, so the film "wakes up" when the clue appears.

**Measured texture signature of the reference (and reproduced in `va/texture.py`):** a **square halftone dot grid**, pitch **3.65 px on a 720 px frame** (0.5 % of the width; 5.5 px at 1080), rotated about **-13.7 degrees** (peaks at 166 and 75 degrees), amplitude about **6.6 grey levels** (3.3 in dark scenes, 8.5 on faces/warm mid-tones), present on every photographic frame, absent on graphic frames (the end card). **Blacks are lifted and tinted** (darkest 10 % of pixels: R12 G17 B22 in cool scenes, R18 G11 B9 in warm scenes, neutral R20 G20 B20 on the grunge frame), never pure black. Our overlay measures pitch 3.64 px at 166/76 degrees. The texture is added in code on top of clean pictures, so generated images should be clean (no baked-in grain).


### Texture, deeper study of the reference (added after a second, fuller pass)
Measured on ref1:
- **The dot screen is a screen-fixed overlay.** At f410-445 the picture pans ~15 %/s while the dot grid keeps the same phase (99-103 degrees, amplitude ~10); at f720-760 phase 81 degrees, amplitude 8-9. It is present on nearly every photographic frame (amplitude 2-10, strongest on faces and warm mid-tones) and absent on the retro-TV end card and on pure-white flash frames.
- **Large-scale mottle:** in flat areas the texture energy is **3-5 grey levels at 16-64 px**, against ~3 at 1-2 px (fine grain) and under 1 at 4-8 px. That cloudy unevenness is a large part of the "printed/paper" feel.
- **Black grunge frame (f1050-1130):** woven, cloth-like grain (2.9-3.5 grey levels at 8-32 px) with sparse white specks.
- **Lifted, tinted blacks** (see above).
- **Not in the reference:** paper fibres, creases and folds on the photographs. These are **our additions** for a stronger paper look, not copies.
- **Not reliably measured:** dust-speck frequency (my detector also counted halftone dots) and how fast the fine grain changes frame to frame.

Presets in `va/texture.py` (`apply_v2`): `reference` (matches the measurements), `paper` (stronger: more mottle, fibres, dust, one crease, cream cast, worn edges), `heavy` (strongest). Layers are static where the reference's are (dot grid, fibres, mottle) and re-randomised every 2 frames for dust, to keep the 20 fps feel.


### Texture v3 (replaces v2's cloudy mottle, which looked dirty)
The reference's dot mesh is **crisp and strong even on dark frames**: fundamental amplitude about **7.5 % of local brightness** (range 5.4-10 %), as dark dots at cell centres, rotated -13.7 degrees, pitch 3.65 px at 720 wide, fixed to the screen. Our plates are much darker than the reference's frames (mean brightness about 35 vs 60-120), so the mesh uses a brightness floor to stay visible. Presets in `va/texture.py::apply_v3`: `ref_match` (matches the measurements), `print`, `newsprint` (strongest; closest visual match on dark plates). Cloudy mottle is kept small (1-3 grey levels).

## 4. Motion language: what every move means
We keep the reference's measured moves where they fit and add new ones that belong to *this* story. Each has a reason; if a move has no reason it is cut.

| Move | Where | What it says | Built as |
|---|---|---|---|
| **Split-flap flip** (new) | N1, N14 | ordinary travel; the number becomes physical; the bookend | 3D rotateX flaps, 6-8 f per digit, 3 f stagger, hard stop |
| **Signal-loss glitch** (new) | N2 | information lost (glitch is reserved for loss only) | row slices +/-12 px, RGB split 6 px, block noise, one red frame, drains to B&W in 7 f |
| **Radar-sweep wipe** (new) | N3, N15 | we are looking through the instrument; the beam reveals the next picture | rotating conic-gradient mask, 14 f revolution with phosphor trail |
| **Ping ring** (new motif) | N4, N9, N13 | a signal sent out | expanding stroke, thinning to 0 over 24 f; stepped version from the reference's iris (3-frame holds) |
| **Scale-through dive** (measured) | N5 | the dot becomes the clue (match cut) | zoom 1 -> 14x in 22 f, blur peak on the swap, 8 f release |
| **Globe orbit** (new) | N6 | scale: a huge empty place | orthographic projection, camera orbit 60 degrees in 54 f, ease-out |
| **Document push + red circle** (measured) | N6, N11 | "this is official evidence" | seam 0.95 -> 0.05 in 17 f, fast start; hand-drawn circle 10/50/90 % at +8/+11/+15 f |
| **Contour-line morph** (new) | N7 | the seabed as people actually map it | rings grow outward, 2 f stagger per ring |
| **Sonar grid fill** (new) | N7, N8, N13 | effort and time, then emptiness | squares fill with a rolling sweep, counter eases out over 60 f |
| **Ripple match cut + light leak** (new) | N9 | the ping finally finds something | same circle cross-fades from ring to ripple over 8 f, cool -> amber, 6 f leak |
| **Bloom reveal** (measured) | N10 | the object surfaces out of light | glow grows 12 f, brightness +60 % on the swap frame |
| **Stamp** (new) | N11 | proof lands | scale 1.4 -> 1.0 in 4 f + 2 f shake, ink bleed |
| **Page peel** (measured, simplified) | N12 | something removed from view | curl advances over 10 f onto a blank page |
| **2.5D depth camera** (new, all stills) | everywhere | patient, cinematic movement from stills | depth map -> virtual camera: push-in 4-8 %, orbit 3-6 degrees, rack focus by depth |
| **Counters** (new) | N1, N7, N13 | scale of numbers | mono digits, ease-out over 60 f |

**Easing rules:** entrances ease out (fast start, long tail: the reference's push-ups and slide-ins are strong ease-outs); the only linear things are radar sweeps and counters-as-instruments; holds are 3-frame stepped when something is "mechanical" (rings, flaps).

## 5. Typography
- **Captions:** one word at a time, monospace, white on a small dark rounded box, centred at **y 71 %**, text about **3.2 %** of frame height; words swap on word starts. (The reference's measured caption.)
- **Kinetic type (4 moments):** '239' (flaps), 'NOTHING.' (x3), counters. Heavy condensed face with a light distress texture.
- **Cards and labels:** light geometric sans for dates, mono for data labels. Final fonts are chosen in C5 by rendering candidates against the frames (we have a font matcher).

## 6. Sound language
- Room tone and instrument tones carry the film; music is a low drone that comes and goes.
- **Hits are rare:** a sub-boom on N1 ('never'), N2 ('silent'), N7 ('Nothing.'), a lighter one on N8, nothing else. The reference used 39 low hits in 46 s; we use five in 60 s, so each one counts.
- **Silence is a tool:** N4 is the quietest second; N7 and N8 each end in 0.6-0.7 s of silence.
- Voice about -16 LUFS integrated, music ducked at least 10 dB under the voice.

## 7. What is deliberately not in the film
No cockpit or crew imagery (it would imply a cause nobody knows), no crash, no faces, no theories, no invented times or quotes. Unknowns are stated as unknown.
