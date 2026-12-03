"""Sound for 'The Dancing Plague of 1518': Lily's take at natural speed over a designed, soft bed (street air, lute plucks, crowd feet, window whoosh, heartbeat, dawn pad). No hard hits. Output out/dance3_sound.wav (44.1k stereo)."""
import numpy as np, soundfile as sf, librosa, json
K = json.load(open('remotion-app/public/dance/K.json'))
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; DUR = 55.0; N = int(DUR * SR); rng = np.random.default_rng(18)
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
cut = K['made'] - 0.1; parch = K['soon'] + 0.35; dawn = K['over'] + 0.4; wag0 = K['dancers'] - 0.1
pass0 = K['dance_it_out'] - 0.35; pass1 = K['council'] + 0.6; whip0 = K['guildhalls_end'] - 0.1; endIn = K['sickness_end'] + 0.05
# 1) air bed, very soft
air = band(rng.normal(0, 1, N), 90, 700) * 0.9 + band(rng.normal(0, 1, N), 700, 2600) * 0.12
bed += air * 0.055 * env(0, 1.5, 53.5, 54.8)
# 2) lute plucks until the turn, slower after the dawn
notes = {"D3": 146.83, "A3": 220.0, "F3": 174.61, "C4": 261.63, "E4": 329.63, "D4": 293.66, "G3": 196.0}
names = list(notes); at = 1.0; i = 0
while at < cut - 0.3:
    p = pluck(notes[names[(i * 3) % 7]], 1.9); put(p / (np.abs(p).max() + 1e-9), at, 0.07 * (0.7 + 0.3 * rng.random()), bed); at += 1.5 + 0.5 * rng.random(); i += 1
# 3) crowd feet and murmur growing from "thirty" to the turn
rate = lambda tt: 1.6 + 5.0 * np.clip((tt - K['stop']) / (cut - K['stop']), 0, 1)
tt_ = K['stop'] + 0.4
while tt_ < cut - 0.1:
    n = int(0.05 * SR); kk = lowp(rng.normal(0, 1, n) * np.exp(-np.arange(n) / (0.006 * SR)), 1800)
    put(kk, tt_, 0.05 + 0.07 * np.clip((tt_ - K['stop']) / 14, 0, 1), fx); tt_ += (1 / rate(tt_)) * (0.8 + 0.4 * rng.random())
mur = band(rng.normal(0, 1, N), 250, 1500) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 2.3 + 1)) ** 1.5
fx += mur * 0.07 * env(K['thirty'], K['doctors'], cut - 1.0, cut)
# 4) ink-bleed swell (crowd to council room) and window pass-through whoosh
ink_a, ink_b = K['hundreds_end'] - 0.35, K['doctors'] - 0.45
fx += band(rng.normal(0, 1, N), 80, 500) * 0.10 * np.sin(np.pi * np.clip((t - ink_a) / (ink_b - ink_a), 0, 1)) ** 1.5
m = 0.5 - 0.5 * np.cos(np.pi * np.clip((t - pass0) / (pass1 - pass0), 0, 1)); sp = np.gradient(m) * SR; sp = sp / (sp.max() + 1e-9)
nz = rng.normal(0, 1, N); fx += (band(nz, 300, 1800) * sp ** 1.2 * 0.5 + band(nz, 1800, 6000) * sp ** 2.0 * 0.12) * 0.55
fx += (np.sin(2 * np.pi * 98 * t) + 0.5 * np.sin(2 * np.pi * 147 * t)) * 0.03 * np.sin(np.pi * np.clip((t - pass0) / 3.4, 0, 1)) ** 2
# whip into the guildhall
mw = 0.5 - 0.5 * np.cos(np.pi * np.clip((t - whip0) / 0.55, 0, 1)); s3 = np.gradient(mw) * SR; s3 = s3 / (s3.max() + 1e-9); fx += band(nz, 350, 3200) * s3 ** 1.4 * 0.2
# 5) the turn: heartbeat on the same beat times as the picture
def thump(ln=0.5, f0=70):
    n = int(ln * SR); tx = np.arange(n) / SR; return np.sin(2 * np.pi * (f0 * (0.6 + 0.4 * np.exp(-tx * 12))) * tx) * np.exp(-tx * 9)
tb = cut + 0.1; iv = 0.8
while tb < parch + 0.5:
    put(thump(), tb, 0.55, fx); put(thump(0.4, 55) * 0.6, tb + 0.19, 0.4, fx); iv *= 0.95; tb += iv
fx += (np.sin(2 * np.pi * 55 * t) * 0.8 + np.sin(2 * np.pi * 82 * t) * 0.3) * 0.05 * np.sin(np.pi * np.clip((t - cut) / 5.0, 0, 1)) ** 1.5
# 6) parchment slide, two brush strokes, leaving
def swish(ln, lo, hi, g):
    n = int(ln * SR); w = band(rng.normal(0, 1, n), lo, hi) * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5; return w / (np.abs(w).max() + 1e-9) * g
put(swish(0.8, 400, 2800, 0.16), parch, 1, fx); put(swish(0.45, 700, 3500, 0.12), K['banned'] - 0.1, 1, fx); put(swish(0.45, 700, 3500, 0.12), K['banned'] + 0.25, 1, fx); put(swish(0.7, 300, 2000, 0.13), wag0, 1, fx)
# 7) wagons creak, then the dawn pad
tc = wag0 + 0.3
while tc < dawn:
    n = int(0.09 * SR); c = band(rng.normal(0, 1, n), 180, 900) * np.exp(-np.arange(n) / (0.02 * SR)); put(c, tc, 0.10, fx); tc += 0.85 + 0.2 * rng.random()
fx += band(rng.normal(0, 1, N), 150, 800) * 0.05 * env(wag0, wag0 + 2, dawn - 1, dawn + 2)
def pad(freqs, g, a, b, c, d):
    s = np.zeros(N)
    for f_ in freqs: s += np.sin(2 * np.pi * f_ * t + np.sin(2 * np.pi * 0.17 * t + f_)) / len(freqs)
    return s * g * env(a, b, c, d)
bed += pad([146.83, 220.0, 293.66, 369.99], 0.07, dawn - 0.5, dawn + 2.0, 53.0, 54.8)
bed += pad([110.0, 164.81, 220.0], 0.05, K['theory'], K['theory'] + 2, 52.5, 54.6)
for a_ in (dawn + 0.3, dawn + 1.0, dawn + 2.1):
    n = int(0.22 * SR); tx = np.arange(n) / SR; ch = np.sin(2 * np.pi * (2800 + 900 * np.sin(2 * np.pi * 11 * tx) + 500 * tx / 0.22) * tx) * np.sin(np.pi * tx / 0.22) ** 2; put(ch, a_, 0.012, fx)
# 8) soft taps on FEAR / FAMINE / STRESS, red bleed swell, soft last note (no dive, no whoosh)
for a_, fr in ((K['fear'], 146.83), (K['famine'], 130.81), (K['stress'], 110.0)):
    p = pluck(fr, 2.2, 0.4); put(p / (np.abs(p).max() + 1e-9), a_ - 0.1, 0.12, bed)
fx += band(rng.normal(0, 1, N), 60, 400) * 0.09 * np.sin(np.pi * np.clip((t - K['spread']) / (endIn - K['spread'] + 0.8), 0, 1)) ** 1.3
p = pluck(293.66, 3.8, 0.4); put(p / (np.abs(p).max() + 1e-9), endIn + 0.6, 0.10, bed)
# voice
v, _ = librosa.load("inputs/dance/voice2/take.mp3", sr=SR, mono=True); voice = np.zeros(N); voice[: len(v)] = v[:N]
venv = np.sqrt(np.clip(lowp(voice ** 2, 6), 0, None)); venv = venv / (venv.max() + 1e-9); duck = 1 - 0.55 * np.clip(venv * 3.2, 0, 1)
print("max voice", np.abs(voice).max(), "bed", np.abs(bed).max(), "fx", np.abs(fx).max())
mix = voice * 1.0 + (bed * 0.8 + fx * 0.8) * duck
fade = np.clip((DUR - t) / 0.9, 0, 1) * np.clip(t / 0.15, 0, 1)
mix *= fade; mix = np.clip(mix, -0.99, 0.99)
st = np.stack([mix, np.roll(mix, 14)], 1); sf.write("out/dance3_sound.wav", st, SR); print("ok", DUR)
