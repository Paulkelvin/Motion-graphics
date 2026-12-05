# After Effects-style effects: what to add, how it is built here, status
Status: HAVE = built and used. PART = built but not at the level of the references. NEED = not built.
Sources: my own knowledge of After Effects practice, plus a light web check (School of Motion zoom-transition article, StudioPlugins seamless-transitions guide, Blender command-line docs). The web check was thin; nothing below was verified in After Effects itself.

## The rule that makes things smooth (the part I keep missing)
Smooth = continuity across the hand-off. At every join between two shots or two moves, these must be continuous on BOTH sides, not just position:
- position, scale AND velocity (speed and direction) of the camera/subject;
- acceleration (no kink in the ease curve: use matched in/out slopes, never "stop then start");
- motion-blur length (proportional to speed), brightness, colour, grain;
- the subject's screen position and size at the swap (match cut).
Hide the swap at peak speed under blur. Test: measure the final render's global zoom/pan per frame with optical flow and flag any jump in velocity at a transition. (Not built yet.)

## A. Camera and space
1. Continuous camera-through (exterior, window, interior, subject): PART (2.5D plates; real depth needs 3D geometry, see Blender).
2. Scale-through / infinite zoom (a detail becomes the next scene, matched scale): PART (dive with zoom blur).
3. Match cut / match dissolve (same shape, position or motion direction on both sides): NEED as a system.
4. Whip pan with directional blur: HAVE (CSS blur; should be true directional blur).
5. Zoom (radial) blur: HAVE (post pass).
6. Parallax push / pull with depth: HAVE.
7. Dolly zoom (vertigo effect): NEED.
8. Orbit around a subject (needs real 3D): NEED.
9. Rack focus and depth of field with bokeh: NEED (fake from depth map, or real in Blender).
10. Handheld drift / wiggle: NEED (tiny, keep subtle).
11. Speed ramp / time remap with frame blending: NEED.
12. Crash zoom, roll / spin transition: NEED.
## B. Mattes and shapes
13. Luma / noise / ink matte reveals: HAVE (ink bleed).
14. Shape wipes (iris, lines, stripes, wavy edge): HAVE (partly, user disliked hard circle irises).
15. Object-driven wipe (a foreground thing crosses and hides the cut): HAVE (cloak).
16. Picture out of picture / portal expand: PART.
17. Text-as-mask (picture shows only inside the letters): NEED.
18. Liquid / displacement transition (turbulent warp): NEED.
19. Split panels, tile grids, slide-and-stack: NEED.
20. Shape morph (path to path): NEED.
## C. Light, texture, atmosphere
21. Bloom / glow / halation: HAVE (post). Anamorphic flare streak, lens dirt: NEED.
22. Light leaks, film burn, flash frames: PART.
23. Film grain, vignette, grade, letterbox: HAVE.
24. Particles (dust, embers, snow, petals) and particle dissolve: NEED.
25. Smoke / fog volumes, god rays: PART (Fog layer).
26. Glitch, RGB split, chromatic aberration: NEED (only for glitch themes).
## D. Graphics and type
27. Line draw (trim paths), arrows, callouts, write-on handwriting: HAVE.
28. Labels tracked to the world: HAVE (arrows projected to depth targets).
29. Kinetic type with per-letter animators: PART.
30. Counters, lists/checklists, charts, maps with route lines, HUD: PART.
## E. Motion craft
31. Custom bezier easing, anticipation, overshoot, follow-through, overlapping action, arcs: PART.
32. TRUE motion blur (sample several sub-frames per frame, 180-degree shutter): NEED. We fake it with CSS blur.
33. Expressions-style linking (wiggle, loop, one value drives many): HAVE (code).
## F. Sound-sync
34. Hits on exact frames, risers into cuts, layered whoosh + impact: PART.
## G. 3D with real lights
35. Real 3D scenes with soft shadows, reflections, fog (Blender/Cycles): NEED.
36. Cloner / instanced crowds (Mograph, Blender geometry nodes): NEED.
37. Camera projection (paint our plates onto simple 3D geometry): NEED. Gives real parallax and big camera moves that depth-displacement cannot.

## Blender here (tested)
- `pip install bpy` works in this container (Blender 5.3.0 as a Python module). Nothing to install on the user's computer; I render here and send the mp4.
- Cycles (ray-traced) on CPU works: one 540x960, 32-sample test frame took 10.5 s, correct shadows.
- Eevee (real-time) failed: system lacks libEGL. Not tried to fix.
- Cost estimate (not measured): 1080x1920 with denoising maybe 30-90 s per frame on 4 cores, so full 56 s reel = many hours. Use Blender for 3-6 s hero shots (about 1-3 h each) and Remotion for the rest.
- Blender has no assets by itself: detail depends on models and textures. Our painted plates can be projected onto simple geometry.
