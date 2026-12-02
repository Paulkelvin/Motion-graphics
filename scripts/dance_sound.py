"""Sound for 'The Dancing Plague of 1518': Lily's take at natural speed over a designed, soft bed (street air, lute plucks, crowd feet, window whoosh, heartbeat, dawn pad). No hard hits. Output out/dance_sound.wav (44.1k stereo)."""
import numpy as np, soundfile as sf, librosa, json
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; DUR = 57.8; N = int(DUR * SR); rng = np.random.default_rng(18)
t = np.arange(N) / SR
def band(x, lo, hi, o=2): return sosfilt(butter(o, [lo / (SR / 2), hi / (SR / 2)], btype="band", output="sos"), x)
def lowp(x, c, o=2): return sosfilt(butter(o, c / (SR / 2), btype="low", output="sos"), x)
def env(a, b, c=0.0, d=0.0):          # fade in a->b, out c->d
    e = np.clip((t - a) / max(b - a, 1e-6), 0, 1)
    if d > c: e = e * (1 - np.clip((t - c) / (d - c), 0, 1))
    return e
def put(sig, at, g=1.0, y=None):
    i = int(at * SR); y[i:i + len(sig)] += g * sig[: len(y) - i]
def pluck(freq, ln=1.8, bright=0.5):   # Karplus-Strong, lute-like
    n = int(ln * SR); d = int(SR / freq); buf = (rng.uniform(-1, 1, d) * np.linspace(1, 0.3, d)).astype(np.float64); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % d]; buf[i % d] = bright * 0.5 * (buf[i % d] + buf[(i + 1) % d]) + (1 - bright) * 0.5 * buf[i % d] if False else 0.5 * (buf[i % d] + buf[(i + 1) % d]) * 0.996
    return out * np.exp(-np.arange(n) / (ln * SR * 0.55))
bed = np.zeros(N); fx = np.zeros(N)
# 1) air: soft low street bed through the whole film, a little brighter at dawn
air = band(rng.normal(0, 1, N), 90, 700) * 0.9 + band(rng.normal(0, 1, N), 700, 2600) * 0.12
bed += air * 0.055 * env(0, 1.5, 55.5, 57.5)
# 2) lute plucks (D dorian), sparse, 0-29.8; slower and lower in the last section
notes = {"D3": 146.83, "A3": 220.0, "F3": 174.61, "C4": 261.63, "E4": 329.63, "D4": 293.66, "G3": 196.0}
seq = [(1.0, "D4"), (2.9, "A3"), (4.6, "F3"), (6.3, "D4"), (8.2, "E4"), (9.9, "A3"), (11.6, "D4"), (13.3, "C4"), (15.0, "D4"), (16.4, "F3"), (17.8, "A3"), (19.1, "D4"), (20.2, "E4"), (21.4, "G3"), (22.9, "A3"), (24.0, "D4"), (25.1, "F3"), (26.0, "A3"), (27.0, "D4"), (27.9, "E4"), (28.7, "D4"), (29.4, "A3")]
for at, n in seq:
    p = pluck(notes[n], 1.9); put(p / (np.abs(p).max() + 1e-9), at, 0.07 * (0.7 + 0.3 * rng.random()), bed)
# 3) crowd: feet ticks and murmur that grow with the dancers (13-30), feet are soft clicks like the ring ticks
rate = lambda tt: 1.6 + 5.0 * np.clip((tt - 13) / 15.5, 0, 1)
tt_ = 13.5
while tt_ < 29.9:
    n = int(0.05 * SR); k = (rng.normal(0, 1, n) * np.exp(-np.arange(n) / (0.006 * SR))); k = lowp(k, 1800)
    put(k, tt_, 0.05 + 0.07 * np.clip((tt_ - 13) / 15, 0, 1), fx); tt_ += (1 / rate(tt_)) * (0.8 + 0.4 * rng.random())
mur = band(rng.normal(0, 1, N), 250, 1500) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 2.3 + 1)) ** 1.5
fx += mur * 0.07 * env(15, 24, 28.5, 30.0)
# 4) window dolly whoosh 24.2-27.0 follows the camera speed, plus a warm swell
m = 0.5 - 0.5 * np.cos(np.pi * np.clip((t - 24.2) / 2.8, 0, 1)); sp = np.gradient(m) * SR; sp = sp / (sp.max() + 1e-9)
nz = rng.normal(0, 1, N); fx += (band(nz, 300, 1800) * sp ** 1.2 * 0.5 + band(nz, 1800, 6000) * sp ** 2.0 * 0.12) * 0.55
fx += (np.sin(2 * np.pi * 98 * t) + 0.5 * np.sin(2 * np.pi * 147 * t)) * 0.03 * np.sin(np.pi * np.clip((t - 24.0) / 3.6, 0, 1)) ** 2
# 5) 30.0: everything drops; a low soft swell and the heartbeat (same beat times as the picture)
b_ = []; tb = 30.15; iv = 0.8
while tb < 32.9: b_.append(tb); iv *= 0.95; tb += iv
def thump(ln=0.5, f0=70):
    n = int(ln * SR); tx = np.arange(n) / SR; return np.sin(2 * np.pi * (f0 * (0.6 + 0.4 * np.exp(-tx * 12))) * tx) * np.exp(-tx * 9)
for k, tb in enumerate(b_):
    th = thump(); put(th, tb, 0.55, fx); put(thump(0.4, 55) * 0.6, tb + 0.19, 0.4, fx)
fx += (np.sin(2 * np.pi * 55 * t) * 0.8 + np.sin(2 * np.pi * 82 * t) * 0.3) * 0.05 * np.sin(np.pi * np.clip((t - 29.9) / 5.0, 0, 1)) ** 1.5
# 6) paper slide + two brush strokes for the red X + a soft seal press
def swish(ln, lo, hi, g):
    n = int(ln * SR); w = band(rng.normal(0, 1, n), lo, hi) * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5; return w / (np.abs(w).max() + 1e-9) * g
put(swish(0.8, 400, 2800, 0.16), 32.5, 1, fx); put(swish(0.45, 700, 3500, 0.12), 33.45, 1, fx); put(swish(0.45, 700, 3500, 0.12), 33.8, 1, fx); put(swish(0.7, 300, 2000, 0.13), 34.85, 1, fx)
# 7) wagons: slow creak ticks and wind (35-41.4), then dawn pad (40.0 on)
tc = 35.2
while tc < 41.2:
    n = int(0.09 * SR); c = band(rng.normal(0, 1, n), 180, 900) * np.exp(-np.arange(n) / (0.02 * SR)); put(c, tc, 0.10, fx); tc += 0.85 + 0.2 * rng.random()
fx += band(rng.normal(0, 1, N), 150, 800) * 0.05 * env(34.5, 36.5, 41.0, 43.5)
def pad(freqs, g, a, b, c, d):
    s = np.zeros(N)
    for f_ in freqs: s += np.sin(2 * np.pi * f_ * t + np.sin(2 * np.pi * 0.17 * t + f_)) / len(freqs)
    return s * g * env(a, b, c, d)
bed += pad([146.83, 220.0, 293.66, 369.99], 0.07, 40.0, 42.5, 53.2, 56.6)         # D major, warm
bed += pad([110.0, 164.81, 220.0], 0.05, 45.4, 47.5, 53.0, 56.0)
# 8) dawn birds (very soft), words FEAR / FAMINE / STRESS soft taps, final note
for at in (42.4, 43.1, 44.2):
    n = int(0.22 * SR); tx = np.arange(n) / SR; ch = np.sin(2 * np.pi * (2800 + 900 * np.sin(2 * np.pi * 11 * tx) + 500 * tx / 0.22) * tx) * np.sin(np.pi * tx / 0.22) ** 2; put(ch, at, 0.012, fx)
for at, fr in ((47.05, 146.83), (47.75, 130.81), (50.05, 110.0)):
    p = pluck(fr, 2.2, 0.4); put(p / (np.abs(p).max() + 1e-9), at, 0.12, bed)
p = pluck(293.66, 3.8, 0.4); put(p / (np.abs(p).max() + 1e-9), 53.0, 0.10, bed)
# 9) the dive back to the dancer (52.2-53.05) soft whoosh; opening dive 4.0-4.9 too
for a, b in ((4.0, 4.9), (52.2, 53.05)):
    mm = 0.5 - 0.5 * np.cos(np.pi * np.clip((t - a) / (b - a), 0, 1)); s2 = np.gradient(mm) * SR; s2 = s2 / (s2.max() + 1e-9); fx += band(nz, 250, 2200) * s2 ** 1.3 * 0.12
# 9b) the sideways whip from the square into the guildhall (27.15-27.65)
mw = 0.5 - 0.5 * np.cos(np.pi * np.clip((t - 27.15) / 0.5, 0, 1)); s3 = np.gradient(mw) * SR; s3 = s3 / (s3.max() + 1e-9); fx += band(nz, 350, 3200) * s3 ** 1.4 * 0.2
# voice
v, _ = librosa.load("inputs/dance/voice/take1.mp3", sr=SR, mono=True); voice = np.zeros(N); voice[: len(v)] = v[:N]
venv = np.sqrt(np.clip(lowp(voice ** 2, 6), 0, None)); venv = venv / (venv.max() + 1e-9); duck = 1 - 0.55 * np.clip(venv * 3.2, 0, 1)
print("max voice",np.abs(voice).max(),"bed",np.abs(bed).max(),"fx",np.abs(fx).max(),"duck",duck.min(),duck.max())
mix = voice * 1.0 + (bed * 0.8 + fx * 0.8) * duck
fade = np.clip((DUR - t) / 0.7, 0, 1) * np.clip(t / 0.15, 0, 1)
mix *= fade; mix = np.clip(mix, -0.99, 0.99)
st = np.stack([mix, np.roll(mix, 14)], 1); sf.write("out/dance_sound.wav", st, SR); print("ok", DUR)
