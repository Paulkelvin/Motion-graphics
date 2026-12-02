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

## Open decisions / next
- The user will send **another video to study deeply**; then ask "can you build it?". Use `docs/video-study-prompt.md` (v3) and `docs/technique-library.md`.
- Pick a topic for the documentary-animation rebuild (propose three; no copying the demo's Dassler story); then wide plates + cut-outs prompts, voice take, build with the technique library, QA.
- Adopted tools: `third_party/video-director` (MIT) scripts and references; see `docs/video-director-adoption.md`.
