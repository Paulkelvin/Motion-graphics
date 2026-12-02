# What we adopt from win4r/video-director (and what we don't)

Source: https://github.com/win4r/video-director (MIT, commit 4ea7a14). Copied into `third_party/video-director/` (SKILL, references, scripts). It is a **build-side** harness for videos written as code (Remotion, three.js, HTML). It does **not** study reference videos; our `va/` pipeline does that. The two fit together: **va studies, video-director builds and checks.**

## Its core finding
"The prompt is 10 %, the harness is 90 %": plan in numbers, prove the look on stills, build as a pure function of time, design sound on the same clock, **measure the delivered file**, and have someone other than the builder judge it. METHODOLOGY.md distils eight public repos; the same workflow appears in all of them.

## Adopt now (actions)
| # | What | Where it lives | How we use it |
|---|---|---|---|
| 1 | **qa_video.py** on every render | `third_party/video-director/scripts/qa_video.py` | Run after each render. First test on our own Chunk 1 immediately found a real defect: true peak **+1.2 dBTP** (limit -1) and loudness -15.8 LUFS. We had missed it. |
| 2 | **check_timeline.py** before building | same folder | Plan every project in one `timeline.json` (beats in seconds, cue, transition + reason, sound, hook, terms). Gate: 0 errors before code. |
| 3 | **Templates** (TREATMENT, timeline, FACTS, delivery report, fix card, shot spec, style spec, parallel build brief, critic brief) | `references/briefs.md` | Use for every new piece. FACTS.md = every on-screen number traced to a source (matches our MH370 facts table). |
| 4 | **Dials** chosen per film before the treatment: clock (music grid / voice / reads), continuity mode (one shape / journey / morph chain / cut on beat / chaptered), register (clean / handmade / editorial / kinetic), text policy | SKILL.md | Fixes our habit of defaulting to one look. Lantern Rider = handmade register, journey continuity, no-text. MH370 = editorial, voice clock. |
| 5 | **Craft numbers** | `references/craft.md` | Hold times (max(1.5 s, 1.0 + 0.3 x words)), easing by role (entrance bezier(.16,1,.3,1), exit ~half, state moves (.65,0,.35,1)), springs by register, stagger values, type floors (hook >= 84 px, CTA >= 48 px at 1080 short side, contrast >= 7:1), safe areas, transition budget (0.45-0.6 s, <= 3 morphs under 30 s), camera rules. |
| 6 | **Reads model** | SKILL principle 4 | Shot length = time for the viewer to find, understand and register each read. Explains why our fast edit felt wrong: no reads, just motion. |
| 7 | **Banned defaults list (AI tells)** | `references/quality.md` section 3 | Check each film against it (glows, crossfades, everything fading in, corner chrome, one-speed pacing, sound on every motion). We used glows and bloom in the sky loop; note it. |
| 8 | **Independent critic** | quality.md section 4 | Spawn a fresh subagent with the contact sheets + brief + rubric; it defaults to reject and must restate the film's message from frames alone. Use before showing the user. |
| 9 | **Decision log** | SKILL "Interaction mode" | In autonomous work log `DECISION: ... because ...` and list them at delivery so any can be overturned in one reply. |
| 10 | **Revision scope diff** | quality.md fix card | When fixing, frames outside the fix must be pixel-identical (diff before encoding). |
| 11 | **Determinism test** | craft.md section 12 | Render a few frames forward and in reverse and diff. Remotion is pure by frame; three.js scenes need seeded randomness and no clocks. |
| 12 | **Subframe motion blur** | craft.md section 12 | N subframes per frame, shutter 0.5; adaptive N (1 / 4 / ceil(px/5)). Use `@remotion/motion-blur` for fast moves; never blur readable text. |
| 13 | **Beat-grid fitting** (music-led work) | sound.md section 2 | Fit t = t0 + i x T to onsets by least squares, test half/double tempo, residual about 15 ms or better. |
| 14 | **Loudness and silence gates** | sound.md sections 5-7 | -14 LUFS +/-1, true peak <= -1 dBTP on the delivered file, real silence before the payoff, loudest moment on the payoff. |
| 15 | **Loop seam check** | qa_video `--loop` | For the ring and sky loops: last-to-first difference vs median step, and velocity into frame 0. |
| 16 | **Hook rule with a waiver** | SKILL principle 1 | Hook legible by 3 s with the sound off. Evocative pieces (Two Doors, Lantern Rider, MH370 black open) may waive it, but record `hookWaiver` and why. |

## Known limits of the repo (so we use it right)
- It is a skill for a coding agent, not a study tool and not a generator. No video-to-code.
- Written primarily for one model family; its eval numbers come from one run per configuration and the authors call them directional.
- It deliberately ships no shot library; do not expect recipes to copy.
- It assumes you cannot watch or hear, like us: its answer is measurement plus contact sheets, which is our approach too.

## Further repos named in its METHODOLOGY.md (candidates to read next)
yihui-dev/awesome-opus5-5-videos (703 prompts), tuzhechen2005/opus-video-skills (the reads model, painted animation), whaleyxbt/claude-motion (numbers as defaults, procedural sound), howseen-ai/claude-motion-design (HTML seek(t), signal-level QA), AbubakrChan/product-launch-motion, lemomo-ai/lemo-opuscar (benchmark first, three structures), Vincentwei1021/video-shotcraft (rules as case law, beat-grid fitting, independent review), cth9191/animate (format grammar measured from 16 films).

## Follow-ups for our own projects
- Re-export the MH370 Chunk 1 mix so the peak is under -1 dBTP (qa_video flagged +1.2).
- Add a `timeline.json` to each new project and run check_timeline.py before building.
- Add qa_video.py to the end of every render script.
