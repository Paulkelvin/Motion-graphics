# Technique library (what we know how to build, measured from references, with code pointers)
Each entry: what it is -> how we measured it -> how we build it -> where the code is.

| Technique | Measured in | Build recipe | Code |
|---|---|---|---|
| **Dolly through a window (portal)** | MagnatesMedia demo f330-439: zoom up to 76 %/s, bell-shaped speed (ease-in-out), radial flow rising faster than linear toward the edges (barrel distortion), 4 depth layers, light streak, white-out, bars sweep off | Layers: far view (scale grows slowest), room with a hole (scale S), lattice (scale S^1.14, bars curved by k = 0.2 sin(pi x) during the move), flare streak across, bloom, exposure up, vignette opens. View outside blurs 13 px -> 0 as we approach (rack focus) | `remotion-app/src/starry/WindowPush.tsx` |
| **Pan hidden by a foreground person** | demo f191-289: peak 53 %w/s; two rooms stitched in one wide plate; big soft-focus man crosses and hides the join | Wide plate (or two plates side by side), foreground cut-out with depth-of-field blur moving faster than the background, ease-in-out pan | to build (needs alpha cut-out) |
| **Pass a foreground character to reveal the distance** | demo f478-528: zoom 130 %/s, pan 51 %w/s; same environment on both sides | Foreground character as a separate layer growing and blurring while the camera yaws; far layer already present | to build |
| **Pan across a wide dark plate with in-world text** | demo f60-139 | Wide plate, text layer nearer than the wall so it leaves faster (parallax), subject enters from the edge, exposure rises with the pan | to build (`Chunk1c.tsx` has text/portal parts) |
| **Typed glowing year** | demo f22-80: one digit about every 4-6 f, thin italic sans, warm orange glow, dark halo, anchored to the world | Per-digit opacity stagger + glow + halo; give it a parallax factor | easy; to add |
| **Dark-to-light story arc** | demo luma 2 -> 125, saturation 100 -> 160, vignette corner/centre 0.16 -> 0.4 | Exposure and saturation keyframes through the film | `WindowPush.tsx` (exposure), `mh370_post.py` |
| **Picture out of a picture (portal from an object)** | ref1 and MH370 Chunk 1 | Clip next shot to the object's rect/circle, scale content from the rect size to full screen, scale the old shot up about the object | `remotion-app/src/chunk1/Chunk1c.tsx` (`Shot`, `Portal`) |
| **Split-flap board / date** | ref1 | Flap cells with half-flips, tight gaps, clear row spacing | `Chunk1c.tsx` (`Flipboard`, `DateFlap`) |
| **Digital radar with sweep, lost-signal state** | MH370 | Flat vector scope, conic sweep, blip, red dashed track | `Chunk1c.tsx` (`Scope`) |
| **Painted sky from flow fields** | Lantern Rider, sky loops | LIC of white noise along a vortex field, palette mapping, ring stars, haze at horizon matched to fog | `scripts/make_sky2.py`, `make_sky_portrait.py` |
| **Spirals that turn subtly** | sky reel | Rotate sampling coordinates around each vortex by a few degrees, out of step, with Gaussian falloff, period = clip length | `scripts/sky_reel_finish.py` |
| **Brushed look on 3D** | Starry/Lantern | Directional stroke textures + flow-aligned smoothing + bloom in post | `scripts/starry_post.py`, `remotion-app/public/starry/*.png` |
| **Orbit with struggle** | orbit ring | Speed = f(height) with a hesitation dip before the crest; lap time scaled to an exact divisor of the length so it loops | `scripts/orbit_motion_sound.py` |
| **Soft sound language** | orbit ring, sky | Per-dot ticks, sine pad, one soft swell and breath; no hard transients; loudness -14 to -16 LUFS, peak <= -1 dBTP after encoding | `scripts/orbit_sound_soft.py` |
| **Voice assembly** | MH370 | One take, cut by beat, gaps designed, natural speed (no time-stretch) | `scripts/mh370_voice_assemble.py` |

## Measuring recipes (reuse on the next study)
- Dense strips every 2-5 frames across every move before naming the mechanism; sparse (every 8) across the rest.
- Per-frame optical flow on the content window: zoom (divergence), pan, non-rigid residual (still image vs animated video).
- Radial flow profile (outward speed vs radius) to detect lens distortion and depth layers.
- Track in-world text against the wall to prove parallax.
- Test "scene change vs same environment" by comparing both sides of the change.
- Luma, saturation, vignette (corner/centre) arc; k-means palette per scene; fonts (low confidence).
- Audio: loudness, band energies per 0.1 s (voice vs sub vs air), word times; do not claim sound effects you did not measure.

## Motion log
Full per-move analysis (what / why then / how, parameters, when NOT to use) is in `docs/studies/magnatesmedia-motion-log.md`, with per-frame data in `docs/studies/magnatesmedia_motion6.csv`. Read section 3 (the decision checklist) before placing any camera move.

## From the OpenAI documentary study (see docs/studies/openai-doc-study.md)
Chapter ritual (fade -> hex tunnel -> 3D logo -> metal title), chatbot-UI chapter card, polaroid card drop-in/drift/exit, card-to-fullscreen dive, handwritten labels with drawn arrows, foreground-object wipes (leaves/door/head), window pull-back to a facade, fire-on-money, hologram brain bloom, teal->red colour flip, slot-machine letter flip, tilted-text straighten, grid-of-cards stagger, lower-third tags (3D on a table), ink-stain portrait mask, tweet card + highlight sweep. 28 transitions catalogued with mechanism, why, and build notes.

## Added with Dancing Plague v3/v4
- Ink-bleed transition: CSS mask-image with a per-frame SVG of blots (circles + feTurbulence + feDisplacementMap), a dark layer covers shot A then recedes to reveal B. `InkLayer` in `Dance3.tsx`.
- Scale-through dive: camera accelerates (power 1.7) at the subject, swap at peak, zoom blur peaks at the swap (Python post pass, ~0.7 s window each side).
- Tilt whip: shot A slides up with blur while shot B enters from below (used to look down at feet).
- Window pass-through with alpha-cut plate (no glass layer: painted glass showed fake bars).
- Labels: handwriting reveal by gradient mask (`Ink`), wavy underline for places (`Underline`), curved arrow that tracks a depth-projected target (`Arrow`, `proj`).
- Timeline-driven build: `K4.json` from real word timestamps feeds picture, captions and sound.
- Depth plates: `scripts/make_depth.py` (Depth-Anything-V2-Small, cached locally).
