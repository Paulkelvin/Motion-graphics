"""Orbit ring sound, soft version: keep the per-dot ticks; replace the harsh drone, groan, boom, whoosh and bell with a warm sine pad,
one gentle low swell at the bottom and one soft breath over the top. No sharp transients except the ticks."""
import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR, FPS, SEC, LAPS = 44100, 30, 25, 5
A = np.array(json.load(open("remotion-app/public/orbit_path.json"))["angles"]); L = SEC * SR; N = (SEC + 4) * SR
rng = np.random.default_rng(5); y = np.zeros(N, np.float32)
fr = lambda arr: np.interp(np.arange(L) / SR * FPS, np.arange(len(arr)), arr)
h = fr((1 - np.cos(A)) / 2); sp = np.abs(np.gradient(A)) * FPS; v = fr(sp / sp.max()); asc = fr(((A % (2 * np.pi)) > np.pi).astype(float)); tt = np.arange(L) / SR
_ = rng.normal(0, 1, L)                                                  # keep the random stream identical so the ticks sound exactly as before
# per-dot ticks (unchanged): a soft click for each of the 120 dots passed, denser and louder with speed
idx = np.floor(np.interp(np.arange(L) / SR * FPS, np.arange(len(A)), (A - np.pi) / (2 * np.pi) * 120)).astype(int)
for s in np.where(np.diff(idx) != 0)[0]:
    n = int(0.012 * SR); e = np.exp(-np.arange(n) / (0.0018 * SR)); k_ = (rng.normal(0, 1, n) * e).astype(np.float32)
    y[s:s + n] += k_ * (0.05 + 0.20 * v[s] ** 1.3 * (0.6 + 0.4 * h[s]))
# warm pad: pure sines, pitch eases up gently on the climb, never any buzz
climb = asc * (1 - h); f0 = 58 + 22 * climb ** 1.2
ph = 2 * np.pi * np.cumsum(f0) / SR; pad = 0.09 * np.sin(ph) + 0.035 * np.sin(2 * ph + 0.5)
y[:L] += (pad * (0.7 + 0.3 * (1 - h))).astype(np.float32)
def lp(x, c): return sosfilt(butter(2, c / (SR / 2), btype="low", output="sos"), x).astype(np.float32)
def swell(at, ln, amp, tone, cutoff, seed):
    n = int(ln * SR); t = np.arange(n) / SR; e = np.sin(np.pi * t / ln) ** 2.5
    nz = lp(np.random.default_rng(seed).normal(0, 1, n).astype(np.float32), cutoff); nz /= np.abs(nz).max()
    sig = (0.7 * np.sin(2 * np.pi * tone * t) + 0.5 * nz) * e * amp
    i = int(at * SR) - n // 2; seg = np.zeros(N, np.float32)
    if i < 0: seg[:n + i] = sig[-i:]; seg = np.roll(seg, 0); seg[-(-i):] += 0
    else: seg[i:i + n] = sig[:N - i]
    return seg, i
t_ = np.arange(len(A)) / FPS; ph_lap = (A - np.pi) / (2 * np.pi)
bottoms = [0.0] + [t_[np.argmax(ph_lap >= k)] for k in range(1, LAPS)]; crests = [t_[np.argmax(ph_lap >= k + 0.5)] for k in range(LAPS)]
for b in bottoms:                                                       # soft low swell as the ball sweeps through the bottom
    seg, i = swell(b, 1.8, 0.16, 68, 320, int(b * 10) + 1)
    if i < 0:                                                           # wrap the part before 0 onto the end of the loop
        n = int(1.8 * SR); t = np.arange(n) / SR; e = np.sin(np.pi * t / 1.8) ** 2.5; nz = lp(np.random.default_rng(1).normal(0, 1, n).astype(np.float32), 320); nz /= np.abs(nz).max()
        sig = (0.7 * np.sin(2 * np.pi * 68 * t) + 0.5 * nz) * e * 0.16; k = -i; y[:n - k] += sig[k:]; y[L - k:L] += sig[:k]
    else: y += seg
for c in crests:                                                        # one soft breath over the top, then nothing
    seg, i = swell(c + 0.1, 2.0, 0.07, 392, 1100, int(c * 10) + 7); y += seg * 0.8
tail = y[L:].copy(); y = y[:L]; y[:len(tail)] += tail
y -= y.mean(); y = y / np.abs(y).max() * 0.82
sf.write("out/orbit_sound_soft.wav", np.stack([y, np.roll(y, 18)], 1), SR); print("ok", len(y) / SR)
