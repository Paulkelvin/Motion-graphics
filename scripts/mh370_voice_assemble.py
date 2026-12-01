"""Cut the one ElevenLabs take into beats and re-join with chosen gaps (tight, but with deliberate holds). Writes voice_final.wav + words_final.json (seconds + frames)."""
import json, numpy as np, librosa, soundfile as sf
D = "inputs/mh370/voice/"; SR = 44100
y, _ = librosa.load(D + "voice_take1.mp3", sr=SR)
W = [w for w in json.load(open(D + "words_take1.json")) if not (w[0].startswith("[") or w[0].endswith("]"))]
# beat -> number of spoken words (script order)
counts = dict(N1=12, N2=13, N3=13, N4=2, N5=10, N6=10, N7=15, N8=10, N9=6, N10=12, N11=3, N12=6, N13=10, N14=8)
gaps = dict(N1=0.40, N2=0.40, N3=0.55, N4=0.80, N5=0.45, N6=0.45, N7=0.45, N8=0.40, N9=0.45, N10=0.40, N11=0.40, N12=0.40, N13=0.55, N14=0)
assert sum(counts.values()) == len(W), (sum(counts.values()), len(W))
out = np.zeros(0, np.float32); words = []; i = 0; fade = int(0.006 * SR)
for b, n in counts.items():
    ws = W[i:i + n]; nxt = W[i + n][1] if i + n < len(W) else len(y) / SR
    a = max(0.0, ws[0][1] - 0.06); z = min(ws[-1][2] + 0.18, nxt - 0.04)
    seg = y[int(a * SR):int(z * SR)].copy(); seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    off = len(out) / SR
    for w, s, e in ws: words.append(dict(beat=b, word=w, start=round(off + s - a, 3), end=round(off + e - a, 3)))
    out = np.concatenate([out, seg, np.zeros(int(gaps[b] * SR), np.float32)]); i += n
sf.write(D + "voice_final.wav", out, SR); json.dump(words, open(D + "words_final.json", "w"), indent=1)
bs = {}
for w in words: bs.setdefault(w["beat"], []).append(w)
print("total", round(len(out) / SR, 2), "s")
for b, ws in bs.items(): print(b, ws[0]["start"], "-", ws[-1]["end"], " ".join(w["word"] for w in ws))
# tempo: Lily is slow for a 60 s film; 1.10x with pitch preserved brings the cut to ~62 s (the planned length)
import subprocess; T = 1.10
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", D + "voice_final.wav", "-filter:a", f"atempo={T}", D + "voice_final_t.wav"], check=True)
for w in words: w["start"] = round(w["start"] / T, 3); w["end"] = round(w["end"] / T, 3)
for w in words: w["f"] = round(w["start"] * 30)
json.dump(words, open(D + "words_final_t.json", "w"), indent=1)
print("tempo total", round(len(out) / SR / T, 2))
