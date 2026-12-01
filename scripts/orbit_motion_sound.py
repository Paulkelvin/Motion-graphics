"""Orbit ring: 20 s seamless loop (4 laps of 5 s). The ball is fast at the bottom, hesitates on the climb, crawls over the top, then falls away.
Writes remotion-app/public/orbit_path.json (angle per frame) and out/orbit_sound.wav (synthesized, original), then muxes out/orbit_ring_20s.mp4."""
import json, numpy as np, soundfile as sf, subprocess
FPS, SEC, LAPS, SR = 30, 20, 4, 44100
RX, RY = 250.0, 430.0
VMIN, DIP_AT, DIP_W, DIP_D = 0.20, 2 * np.pi - 0.55, 0.38, 0.40
def height(a): return (1 - np.cos(a)) / 2                                   # 0 at the top, 1 at the bottom
def rel_speed(a):
    h = height(a); v = np.sqrt(VMIN ** 2 + (1 - VMIN ** 2) * h)             # energy: slow at the top, fast at the bottom
    am = a % (2 * np.pi); v *= 1 - DIP_D * np.exp(-((am - DIP_AT) / DIP_W) ** 2)   # the hesitation on the way up
    return np.maximum(v, 0.12)
def dsda(a): return np.hypot(RX * np.cos(a), RY * np.sin(a))
# lap time with unit speed scale
aa = np.linspace(0, 2 * np.pi, 20001); T_raw = np.trapezoid(dsda(aa) / rel_speed(aa), aa)
k = T_raw / (SEC / LAPS)                                                   # scale so one lap = 5 s
def dadt(a): return k * rel_speed(a) / dsda(a)
a = np.pi; dt = 1 / (FPS * 40); angs = []; vs = []                         # start at the bottom
for f in range(SEC * FPS):
    angs.append(a); vs.append(k * rel_speed(a))
    for _ in range(40):
        k1 = dadt(a); k2 = dadt(a + k1 * dt / 2); k3 = dadt(a + k2 * dt / 2); k4 = dadt(a + k3 * dt); a += dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6
print("end angle error (should be ~0 mod 2pi):", round((a - np.pi) % (2 * np.pi), 4))
json.dump(dict(angles=[round(float(x), 5) for x in angs]), open("remotion-app/public/orbit_path.json", "w"))
# ---------------------------------------------------------------- sound
rng = np.random.default_rng(5); N = (SEC + 4) * SR; y = np.zeros(N, np.float32); L = SEC * SR
def t_of(f): return f / FPS
A = np.array(angs); H_ = height(A); Vn = np.array(vs) / max(vs)
def env_frames(arr): return np.interp(np.arange(L) / SR * FPS, np.arange(len(arr)), arr)
h = env_frames(H_); v = env_frames(Vn)
asc = env_frames(((A % (2 * np.pi)) > np.pi).astype(float))                  # climbing half
tt = np.arange(L) / SR
# 1) drone: pitch rises as the ball climbs, relaxes on the way down; slow vibrato that tightens near the hesitation
climb = asc * (1 - h)
f0 = 62 + 70 * climb ** 1.4 + 18 * (1 - asc) * (1 - h)
vib = 1 + 0.012 * np.sin(2 * np.pi * (4 + 5 * climb) * tt) * (0.3 + climb)
ph = 2 * np.pi * np.cumsum(f0 * vib) / SR
drone = 0.22 * np.sin(ph) + 0.10 * np.sin(2 * ph) + 0.05 * np.sin(3 * ph + 1)
drone *= 0.55 + 0.45 * (1 - h * 0.6)
y[:L] += drone.astype(np.float32)
# 2) strain: filtered noise that brightens and swells on the climb, peaks in the hesitation
from scipy.signal import butter, sosfilt
noise = rng.normal(0, 1, L).astype(np.float32); strain = np.zeros(L, np.float32)
blocks = 2048
for i in range(0, L, blocks):
    j = min(L, i + blocks); c = 300 + 1400 * climb[i:j].mean() ** 1.2
    sos = butter(2, [max(60, c * 0.7) / (SR / 2), min(8000, c * 1.4) / (SR / 2)], btype="band", output="sos")
    strain[i:j] = sosfilt(sos, noise[i:j])
amp = (0.02 + 0.22 * climb ** 1.6) * (1 + 0.5 * np.sin(2 * np.pi * (3 + 6 * climb) * tt) * climb)
y[:L] += (strain * amp).astype(np.float32) * 0.9
# 3) one soft tick per dot passed (120 dots round the ring), louder and denser with speed, sparse at the top
ndots = 120; arc_pos = (A - np.pi) / (2 * np.pi) * ndots                   # fractional dot index at each frame
idx_f = np.floor(np.interp(np.arange(L) / SR * FPS, np.arange(len(arc_pos)), arc_pos)).astype(int)
ticks = np.where(np.diff(idx_f) != 0)[0]
for s in ticks:
    n = int(0.012 * SR); e = np.exp(-np.arange(n) / (0.0018 * SR)); k_ = (rng.normal(0, 1, n) * e).astype(np.float32)
    g = 0.05 + 0.20 * v[s] ** 1.3 * (0.6 + 0.4 * h[s])
    y[s:s + n] += k_ * g
# 4) bottom pass: sub boom + a whoosh that rises into and falls away from the lowest point (the 'impressive' moment)
def boom(at, amp=0.9, ln=1.4):
    n = int(ln * SR); tb = np.arange(n) / SR; return (amp * np.sin(2 * np.pi * (38 + 42 * np.exp(-tb * 7)) * tb) * np.exp(-tb * 3.0)).astype(np.float32)
def whoosh(at, ln=1.6, amp=0.5):
    n = int(ln * SR); w = rng.normal(0, 1, n).astype(np.float32); out = np.zeros(n, np.float32); bs = 1024
    for i in range(0, n, bs):
        j = min(n, i + bs); p = (i + bs / 2) / n; c = 250 + 3200 * np.exp(-((p - 0.5) / 0.22) ** 2)
        sos = butter(2, [c * 0.6 / (SR / 2), min(9000, c * 1.5) / (SR / 2)], btype="band", output="sos"); out[i:j] = sosfilt(sos, w[i:j])
    e = np.sin(np.pi * np.linspace(0, 1, n)) ** 2.0; return amp * out * e / (np.abs(out).max() + 1e-6)
lap_t = SEC / LAPS
for lap in range(LAPS):
    tb = lap * lap_t                                                       # the video starts at the bottom, so each bottom pass is at lap start
    i = int(tb * SR); b = boom(0); y[i:i + len(b)] += b[:N - i] if i + len(b) <= N else b[:N - i]
    w = whoosh(0); i2 = int((tb - 0.8) * SR) % L if tb - 0.8 < 0 else int((tb - 0.8) * SR)
    seg = np.zeros(N, np.float32); seg[:len(w)] = w; y += np.roll(seg, i2)
    # 5) crest: just after the top (half a lap later), a held shimmer swells during the crawl then releases with an airy exhale + one soft bell
    tc = tb + lap_t / 2; i3 = int((tc - 0.7) * SR)
    n = int(1.4 * SR); tb2 = np.arange(n) / SR
    shim = 0.10 * np.sin(2 * np.pi * (520 + 60 * np.sin(2 * np.pi * 5 * tb2)) * tb2) * np.sin(np.pi * np.clip(tb2 / 1.4, 0, 1)) ** 2
    seg = np.zeros(N, np.float32); seg[:n] = shim; y += np.roll(seg, i3)
    ex = whoosh(0, 1.2, 0.25) * np.linspace(1, 0, int(1.2 * SR)) ** 0.7; seg = np.zeros(N, np.float32); seg[:len(ex)] = ex; y += np.roll(seg, int((tc + 0.1) * SR))
    nb = int(1.8 * SR); tb3 = np.arange(nb) / SR; bell = 0.16 * (np.sin(2 * np.pi * 659 * tb3) + 0.4 * np.sin(2 * np.pi * 1318 * tb3)) * np.exp(-tb3 * 2.6)
    seg = np.zeros(N, np.float32); seg[:nb] = bell; y += np.roll(seg, int((tc + 0.15) * SR))
# wrap the tail onto the start so the loop is seamless
tail = y[L:].copy(); y = y[:L]; y[:len(tail)] += tail
y -= y.mean(); y = np.tanh(1.4 * y / (np.abs(y).max() + 1e-6)) * 0.85
st = np.stack([y, np.roll(y, int(0.0004 * SR))], 1)                         # tiny inter-channel delay for width
sf.write("out/orbit_sound.wav", st, SR)
print("sound ok", round(len(y) / SR, 2), "s")
