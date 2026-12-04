# Study 1: "Motion Graphics with Claude Code" starter kit (Damiano Caudullo)

Source: zip, 31 files, 8.6 MB. Treated as untrusted data (extracted to a scratch folder, nothing executed). Read in full: `README.txt`, `prompts.md` (15 prompts + 2 cheat sheets, 18 KB). Inspected: `clip.mp4`, all 9 `sfx/*.wav` (measured), 8 screenshots (3 SaaS at thumbnail, 5 sales at thumbnail), fonts (sizes + licence; woff2 not opened, no brotli).
NOT done: I did not run HyperFrames or any prompt. Claims below about HyperFrames come only from the kit's own text.

## 1. What the kit is
A copy-paste prompt book for one tool, **HyperFrames** (CLI: `npx hyperframes skills|doctor|transcribe|render|snapshot|tts`). It renders HTML/CSS animation to video (easings named like GSAP: `power4.out`, `back.out(2.5)`). Output: mp4, ProRes 4444 `.mov` with alpha, PNG sequence, up to 4K and 120 fps, `--crf`. Mostly flat 2D UI/SaaS/promo graphics. Nothing painterly, nothing 3D-depth, nothing narrative.

## 2. The 15 prompts (what each teaches)
| # | Prompt | Useful idea |
|---|---|---|
| 01 | Setup | Node 22, FFmpeg, whisper-cpp, skills, `doctor`. Already have equivalents. |
| 02 | First render | A complete brief = size, fps, objects, timed events ("counts up over 2 s", "pill pops at 4 s"), font, output path. |
| 03 | 10 moves demo | Vocabulary of moves with parameters (section 3). |
| 04-07 | 4 STYLE blocks | Swappable style tokens appended under any brief (section 4). |
| 08 | Text-only | "Use my exact words", one sentence per screen, middle 80% width, long lines wrap on one screen. |
| 09 | Product video | Structure by seconds: reveal 0-2, three feature moments, end card with one CTA. "Show the product doing the thing, not a sentence." |
| 10 | SaaS promo | Look at every screenshot first, never redraw them, zoom into the part that matters (number, chart, button). |
| 11 | Graphics over my video | Analyse and transcribe first; keep footage untouched; each graphic starts on the exact word; nothing in the first 3 s; keep off face, off bottom third, off left/right 10%. |
| 12 | Fix one spot | Surgical edit: name the spoken line, the change, "keep everything else exactly the same". |
| 13 | Sound effects | Restraint policy (section 6). |
| 14 | Transparent export | ProRes 4444 alpha + PNG sequence for Premiere/After Effects. |
| 15 | Spec ad | The most developed brief (section 7). |
| - | "Change anything" | Six one-line edit commands, each ending "Keep everything else the same and render again". |
| - | Export cheat sheet | 60 fps, 4K, 120 fps, mov, png-sequence, 24 fps, crf 23. |

## 3. Move vocabulary (PROMPT 03), with parameters
1 Rise (fade + up 40 px) · 2 Pop (scale 0.6 to 1, small overshoot) · 3 Count-up (0 to 500) · 4 Checklist tick (3 lines, one after another) · 5 Typewriter · 6 Slide-in (from right) · 7 Blur-in (blurry to sharp) · 8 Punch-in (whole frame zooms 15% fast, then holds) · 9 Reframe (full-screen panel shrinks into a rounded card in the bottom half while a new card appears on top) · 10 Bar fill (0 to 100%).
We lack ready-made: checklist tick, blur-in, reframe, punch-in 15%. We have count-up, typewriter, bar fill.

## 4. Style tokens (copy-ready)
- **Kinetic Type:** Archivo Black, caps, huge; black bg, white text, accent `#c6ff3d` on the key word; `power4.out` 0.25-0.4 s; mix slide / squash-to-full-height / letters split and rejoin; screens exit fast; cuts on the word rhythm.
- **Liquid Glass:** card white ~80%, blur 30 px, thin white border, radius 32 px, soft shadow; light gradient + 2-3 blurred drifting blobs (pale blue, lilac, peach); Inter 700/400, text `#1d1d1f`; accent `#34c759` only for ticks; rise 30 px + scale 0.96 to 1, `power3.out` 0.6 s; nothing bounces.
- **Editorial Grain:** paper `#efe8dc`, animated SVG noise ~12%; Instrument Serif upright + italic mixed; small Inter caps labels, letter-spaced; ink `#1a1a1a`, red `#c2412d`; cut-out paper rectangles rotated 1-3 degrees behind key words, thin rules, page numbers; "unhurried and a bit imperfect", staggered but uneven timing, no bounces.
- **Pop Bold:** Bricolage Grotesque 800; flat `#c6ff3d` `#8a3cff` `#ff4fd8` `#111111`; 4 px black outlines, hard 8 px shadows; spinning stickers; `back.out(2.5)`, squash and stretch.

## 5. Safe zones and layout numbers worth keeping
- Footage + graphics: off the face, bottom third reserved for captions, left/right 10% clear, nothing in the first 3 s.
- Text-only: all text inside the middle 80% of width.
- 9:16 for Instagram (PROMPT 15): every word 170-1330 px from the top (of 1920), right edge clear for the buttons.
- Every text block whole and readable for at least 0.7 s; no half-typed words.

## 6. Sound policy and the 9 SFX (measured)
Policy (PROMPT 13): tick on each list item, counter sound while a number rolls, chime on the last card; **no sound on slides or exits, no whooshes**; effects quiet under the voice.
Measured (48 kHz): chime 0.95 s, peak -10 dB, centroid 1.4 kHz · counter 1.05 s, -10 dB, 3.5 kHz · fill 1.40 s, -12 dB, 2.9 kHz · pop 0.17 s, -8.6 dB, 2.1 kHz, 4 ms attack · snap 0.16 s, -14 dB · star 0.07 s, -24 dB (very quiet) · success 0.75 s, -11 dB · switch 0.14 s, -7 dB · tick 0.09 s, -16.8 dB. All synthesised ("made in code"), the same method we use. UI-flavoured: fine for product/graphic videos, wrong for our dark painted pieces.

## 7. PROMPT 15 (spec ad) rules we can generalise
Match the medium (flat mascot gets a flat parallax world; a 3D object gets real 3D; never move a flat cut-out through a 3D world) · the star **acts, never slides** (real poses cut on the beat, squash/stretch) · facts first in `FACTS.md` (6 true details) · one continuous shot · nothing passes through anything, nothing floats (contact shadow on the exact frame, correct front/behind layering) · every visible move has a sound peaking on its exact frame · **mix: voice at least 12 LU above music+effects, master -14 LUFS, true peak under -1 dB, measured on the render** · check: a frame every 0.25 s through every move, side view for 3D, every place full-size "like a poster" · 9:16 as "same files with a switch, not a crop" · old-TV power-off, comment-keyword end card.
Caution: it tells the agent to pull a real brand's files and recreate its screen pixel-perfect. That is third-party IP; we will not copy that part (our standing rule: original work only).

## 8. Practice assets
- `clip.mp4`: 1080x1920, 24 fps, 18.04 s, AAC 32 kHz stereo, one static shot of an AI-generated man (the kit says so), head in the upper third, soft light from the left. Whisper (small): "Three things doubled my sales this year. [4.0] Better photos, faster replies, and real reviews. [12.4] That's it. Sales went from 40 a week to over 90." Audio -19 LUFS, peak -3 dBFS, LRA 5 LU.
- `sales1-5.png` (1170x540 each): the same screen with the count 41, 52, 64, 78, 93 and the highlighted bar moving right: a ready flip-through for "Sales went from 40 to over 90".
- `saas/` 3 made-up app screens (Tally dashboard, integrations, profit). Fake data.
- Fonts: Inter 400/700, Space Grotesk 500/700, Archivo Black, Instrument Serif (+italic), Bricolage Grotesque 800, JetBrains Mono. SIL OFL 1.1, free for commercial use, Latin subset only (no accents beyond Latin; fine for English/French/German).

## 9. What is useful for us (ranked)
1. **Brief discipline:** every request = format, timed beats, file path, and "keep everything else the same" for edits. Matches how we iterate; adopt the six "change anything" patterns.
2. **Safe-zone constants** (middle 80%, bottom third, 170-1330 px, right edge) as shared constants in `Dance.tsx`/`Caption`. Our captions currently sit by feel.
3. **Measurable mix target:** voice at least 12 LU over music+effects. We have not measured this on our reels: do it.
4. **Editorial Grain** recipe for our label system: rotated paper cut-outs behind handwritten words, staggered uneven timing. Fits the user's "handwritten labels" taste and their dislike of mechanical timing.
5. **Move vocabulary gaps** (checklist tick, blur-in, reframe, punch-in) as a Remotion kit if we do any explainer/UI piece.
6. **Transparent export** (alpha) for After Effects hand-off: Remotion can render ProRes 4444 / PNG sequence (verify flags before promising).
7. **Contact-sheet QA every 0.25 s through moves** and "view full-size like a poster": adopt for each new transition.
8. **Process:** transcribe first, then graphics start on exact words: we already do this via the shared timeline (K.json); the kit confirms it.

## 10. What is NOT useful / limits
- HyperFrames is a different engine from our Remotion + three.js; its prompts only work inside it.
- Flat 2D/SaaS look. No cinematic transitions (it offers slide, punch-in, reframe only), no depth camera, no matte/ink/dive. It does not solve our "finesse" problem on transitions.
- SFX policy "no whooshes" is for UI videos; our painted pieces need soft whooshes, but the "quiet, peaks on the exact frame" part is right.
- The author's claim that every prompt was run and checked is unverified.
