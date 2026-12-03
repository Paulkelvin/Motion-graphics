"""Make the narration with ElevenLabs eleven_v4 (voice Lily) with word timestamps. Usage: python scripts/dance_voice.py inputs/dance/voice3  (reads script_tagged.txt; writes take.mp3, align.json, words.json). Key from .env (never printed)."""
import sys, json, base64, re, requests, os
d = sys.argv[1]; key = [l.split("=", 1)[1].strip() for l in open(".env") if l.startswith("ELEVENLABS_API_KEY=")][0]
txt = open(f"{d}/script_tagged.txt").read().strip()
r = requests.post("https://api.elevenlabs.io/v1/text-to-speech/pFZP5JQG7iQjIQuC4Bku/with-timestamps", headers={"xi-api-key": key}, json={"text": txt, "model_id": "eleven_v4", "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}, timeout=300)
r.raise_for_status(); j = r.json(); open(f"{d}/take.mp3", "wb").write(base64.b64decode(j["audio_base64"]))
a = j["alignment"]; json.dump(a, open(f"{d}/align.json", "w"))
ch, st, en = a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]
words, cur, s0, e0, inb = [], "", 0, 0, False
for c, s, e in zip(ch, st, en):
    if c == "[": inb = True
    if inb:
        if c == "]": inb = False
        continue
    if c.isspace():
        if cur: words.append([cur, s0, e0]); cur = ""
    else:
        if not cur: s0 = s
        cur += c; e0 = e
if cur: words.append([cur, s0, e0])
json.dump(words, open(f"{d}/words.json", "w")); print(len(words), "words, ends", words[-1][2])
