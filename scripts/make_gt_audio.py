"""Synthetic hit track for the ground-truth clip (hit frames listed in remotion-app/groundtruth.json)."""
import json, sys, numpy as np, soundfile as sf
gt = json.load(open("remotion-app/groundtruth.json"))
fps, sr, n = 30, 44100, 105
y = np.zeros(int(n / fps * sr), np.float32)
kinds = {6: 90, 10: 5000, 13: 5000, 16: 5000, 45: 70, 47: 900, 52: 6000, 80: 900}
for fr in gt["audio_hits_frames"]:
    i, L = int(fr / fps * sr), int(0.15 * sr)
    t = np.arange(L) / sr
    y[i:i + L] += 0.8 * np.exp(-t * 35) * np.sin(2 * np.pi * kinds[fr] * t)
sf.write(sys.argv[1], y, sr)
