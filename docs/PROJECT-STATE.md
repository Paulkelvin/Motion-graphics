# PROJECT STATE (handoff note: read this first if the chat was cleared)
Repo: github.com/Paulkelvin/Motion-graphics, working branch `claude/video-style-analysis-9d9777` (all work is committed and pushed). Local folders `inputs/` and `out/` are git-ignored: finished videos live in `out/` of the cloud session only; code, notes and small assets are in git.

## The user and how to work with them
- Wants reels/motion graphics and AI-assisted evocative videos; wants the **style studied by measurement**, then rebuilt as something original (never a copy). Wants **quality that matches the study video**, and says so when it does not.
- Preferences learned: replies short and direct when asked; complete copy-paste prompts in chat (never "add this to the header"); do not suggest Nigerian/African topics; do not search Sanity; Flow images are free, only Veo clips cost credits (about 200 credits left; a clip is 20); one voice take, no retakes; never ask for API keys in chat. They watch on a phone: send files as attachments, and check audio plays (send mp3 too if unsure). They dislike: too-fast edits, hard seams, harsh sound accents, vanishing subjects, "AI-default" looks. They like: slow beauty, depth, picture-out-of-picture moves, soft sound with dot ticks (orbit ring).
- Be honest about what is measured vs inferred, and about what cannot be heard or watched.

## Environment limits (cloud container)
- No After Effects. Remotion + three.js (software GL) + Python work. HEVC screen recordings must be decoded with ffmpeg, not OpenCV.
- **YouTube downloads are blocked** (bot check). Do not try mirrors or client-cycling (permission denied). Ask the user to upload an mp4 or a screen recording.
- ElevenLabs key is in `.env` (git-ignored; pay-as-you-go; about 9.6k of 10k characters still free this month, resets about 24 Dec). The user pasted it in chat, so remind them to rotate it when done. Voice used: Lily (`pFZP5JQG7iQjIQuC4Bku`) on `eleven_v4`.
- Software rendering occasionally draws a broken frame: run `scripts/fix_bad_frames.py` and `third_party/video-director/scripts/qa_video.py` on every render.

## Projects and status
1. **MH370 "Last Contact"** (60 s portfolio film): plan, bible, script, Chunk 1 prompts and Chunk 2 prompts in `docs/projects/mh370/`. Chunk 1 (N1-N4, 20 s) is built as `out/chunk1_final.mp4` (Remotion `Chunk1C`, `remotion-app/src/chunk1/Chunk1c.tsx`, post `scripts/mh370_post.py`, voice `scripts/mh370_voice_assemble.py`; passes qa_video at -14.7 LUFS / -1.2 dBTP). Voice-over: one Lily take at natural pace, 68 s (`inputs/mh370/voice/`, words in `words_final_t.json`). **Pending:** the user generates Chunk 2 images from `04-chunk2-prompts.md`; Chunk 3 prompts not written; beats N5-N15 not built; final sound design/mix; update word timings if the voice changes.
2. **Orbit ring** (dotted vertical ring, ball that struggles over the top, soft ticks): `out/orbit_ring_25s.mp4` (and 20 s), scripts `orbit_motion_sound.py`, `orbit_sound_soft.py`, comp `OrbitRing`. Loops seamlessly. The user liked the tick sound and disliked harsh boom/groan/bell accents.
3. **The Lantern Rider** (original painted coastal night, lighthouse, lantern twist; replaced the Starry Night recreation): `out/lantern_rider_final.mp4`, comp `LanternRider`, post `scripts/starry_post.py`, sky art `scripts/make_sky2.py`. The older `out/starry_ride.mp4` still has ~9 broken frames (superseded).
4. **Sky loops**: 10 s landscape `out/sky_10s.mp4`; reel size with turning spirals `out/sky_reel_10s.mp4` (`scripts/make_sky_portrait.py`, `sky_reel_finish.py`).
5. **Study of the MagnatesMedia-style demo** (the user's reference for "documentary animation"): `docs/studies/magnatesmedia-demo-study.md` (frame-by-frame, with corrections), the earlier reference study in `docs/styles/ref1-*`.
6. **Window push-through demo** (`WindowPush.tsx`, `out/window_push_demo.mp4`): the user confirmed this is the kind of move they want.
7. **The Dancing Plague of 1518** (reel, 1080x1920, 30 fps): current version v4, `out/dance4_final.mp4` (56.7 s). Comp `Dance4` (`remotion-app/src/dance/Dance4.tsx`, uses helpers from `Dance.tsx`, `Dance2.tsx`, `Dance3.tsx`). Plates P1-P6, P8-P14 in `remotion-app/public/dance/` with depth maps (`scripts/make_depth.py`). Pipeline: voice `scripts/dance_voice.py` (inputs/dance/voice3, git-ignored) -> timeline `scripts/dance_timeline4.py` (K4.json drives picture AND sound) -> render `npx remotion render Dance4 ... --gl=swangle --concurrency=1` (4 workers draw tiled frames) -> `scripts/fix_bad_frames.py` -> `scripts/dance4_post.py` (zoom blur, bloom, grain, sound master) with `scripts/dance4_sound.py` -> `qa_video.py`. Story rule learned: the film must make the viewer feel the dancing was compulsive, not chosen. Rotate the ElevenLabs key.
8. **Studies**: starter kit (`docs/studies/starter-kit-study.md`; HyperFrames prompt book, not our stack). After Effects-style effects list and the Blender test: `docs/ae-effects-playbook.md`. Still to study (one at a time, user prompts each): "Motion Graphics with Claude Code" PDF, "The Claude Code Bible" PDF, "Claude Code Bible Starter Kit" zip.

## Standing lessons for future graphics (the user asked to keep these)
- **Smooth = continuity across every hand-off**: position, scale, speed, ease slope, motion-blur length, brightness, grain must match on both sides; swap at peak speed under blur. Build an optical-flow check for velocity jumps (not built yet).
- **Never hard seams, harsh sound accents, vanishing subjects, edits that are too fast, retakes.** The user likes slow beauty, depth, picture-out-of-picture, soft sound, handwritten labels with arrows pointing at real things (project them to the depth target, never guess).
- **Transitions must be very nice**: use effects from the studied references or After Effects-style variations. Missing and wanted: true motion blur (sub-frame sampling), match cuts, true directional whip blur, speed ramps, rack focus, particles, text-as-mask, liquid warp, camera projection onto real 3D geometry (Blender, see playbook).
- **Story first**: read the whole film as one spoken piece; every line needs its own picture; labels point at the right object (a place gets an underline, not an arrow to a person); no drawn bars or ruler-straight props on painted plates.
- **Safe zones** (from the starter kit): text inside the middle 80% of width; captions in the bottom third; Instagram: words 170-1330 px from the top, right edge clear; no graphics in the first 3 s over footage.
- **Mix target**: voice at least 12 LU over music+effects, master -14 LUFS, true peak under -1 dB (not yet measured on our reels).
- **Blender works headless here** (`pip install bpy`, Cycles CPU only; Eevee needs libEGL). Use for 3-6 s hero shots only.
- Flow images are free (user generates from our prompts; I cannot make painted plates); only Veo clips cost credits. Avoid Nigerian/African topics and Sanity searches.
- Pilot next (awaiting the user's go): 5 s facade-to-window-to-room-to-subject camera move in Blender with projected plates.

## Open decisions / next
- The user will send **another video to study deeply**; then ask "can you build it?". Use `docs/video-study-prompt.md` (v3) and `docs/technique-library.md`.
- Pick a topic for the documentary-animation rebuild (propose three; no copying the demo's Dassler story); then wide plates + cut-outs prompts, voice take, build with the technique library, QA.
- Adopted tools: `third_party/video-director` (MIT) scripts and references; see `docs/video-director-adoption.md`.
