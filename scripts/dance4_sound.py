"""Sound for 'The Dancing Plague of 1518': Lily's take at natural speed over a designed, soft bed (street air, lute plucks, crowd feet, window whoosh, heartbeat, dawn pad). No hard hits. Output out/dance4_sound.wav (44.1k stereo)."""
import numpy as np, soundfile as sf, librosa, json
K = json.load(open('remotion-app/public/dance/K4.json'))
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; DUR = 56.67; N = int(DUR * SR); rng = np.random.default_rng(18)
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
swap2 = K['taken'] - 0.85; tilt0 = K['chroniclers'] - 0.25; inkA = K['begged'] + 1.2; inkP = K['doctors'] - 0.2; inkB = K['doctors'] + 0.45
pass0 = K['dancing'] - 0.2; pass1 = K['hired'] + 0.2; whip0 = K['hired'] + 0.15; parch = K['soon'] + 0.3; wag0 = K['dancers'] - 0.15
shr0 = K['shrine_end'] - 0.2; dawn = K['over'] - 1.1; endIn = K['sickness_end']; red0 = K['sickness'] - 0.8
air = band(rng.normal(0, 1, N), 90, 700) * 0.9 + band(rng.normal(0, 1, N), 700, 2600) * 0.12
bed += air * 0.055 * env(0, 1.5, DUR - 2.5, DUR - 0.8)
# lute plucks until the trance
notes = {"D3": 146.83, "A3": 220.0, "F3": 174.61, "C4": 261.63, "E4": 329.63, "D4": 293.66, "G3": 196.0}
names = list(notes); at = 1.0; i = 0
while at < K['taken'] - 0.6:
    p = pluck(notes[names[(i * 3) % 7]], 1.9); put(p / (np.abs(p).max() + 1e-9), at, 0.07 * (0.7 + 0.3 * rng.random()), bed); at += 1.5 + 0.5 * rng.random(); i += 1
# crowd feet + murmur grow from 'could not stop' to the trance, then keep as a thin undertone
rate = lambda tt: 1.6 + 5.0 * np.clip((tt - K['stop']) / (swap2 - K['stop']), 0, 1)
tt_ = K['stop'] + 0.3
while tt_ < inkA:
    n = int(0.05 * SR); kk = lowp(rng.normal(0, 1, n) * np.exp(-np.arange(n) / (0.006 * SR)), 1800)
    put(kk, tt_, 0.05 + 0.07 * np.clip((tt_ - K['stop']) / 8, 0, 1), fx); tt_ += (1 / rate(min(tt_, swap2))) * (0.8 + 0.4 * rng.random())
mur = band(rng.normal(0, 1, N), 250, 1500) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 2.3 + 1)) ** 1.5
fx += mur * 0.07 * env(K['thirty'], K['hundreds'], swap2 + 1.5, swap2 + 3.5)
nz = rng.normal(0, 1, N)
def whoosh(a, b, g, lo=250, hi=2200, ex=1.3):
    global fx
    m = 0.5 - 0.5 * np.cos(np.pi * np.clip((t - a) / (b - a), 0, 1)); sp = np.gradient(m) * SR; sp = sp / (sp.max() + 1e-9); fx += band(nz, lo, hi) * sp ** ex * g
whoosh(K['woman'] - 0.5, K['woman'] + 0.3, 0.12)            # first dive
whoosh(K['bodies'] - 2.0, swap2 + 0.1, 0.12)                # crowd -> trance dive
whoosh(tilt0, tilt0 + 0.6, 0.2, 300, 2800)                  # tilt whip down to the feet
# heartbeat from 'feet bled' until the ink
def thump(ln=0.5, f0=70):
    n = int(ln * SR); tx = np.arange(n) / SR; return np.sin(2 * np.pi * (f0 * (0.6 + 0.4 * np.exp(-tx * 12))) * tx) * np.exp(-tx * 9)
tb = K['bled'] - 0.1; iv = 0.8
while tb < inkP:
    put(thump(), tb, 0.55, fx); put(thump(0.4, 55) * 0.6, tb + 0.19, 0.4, fx); iv *= 0.95; tb += iv
fx += (np.sin(2 * np.pi * 55 * t) * 0.8 + np.sin(2 * np.pi * 82 * t) * 0.3) * 0.05 * np.sin(np.pi * np.clip((t - K['bled'] + 0.4) / (inkP - K['bled'] + 0.4), 0, 1)) ** 1.2
# ink swell, window pass-through, whip to the guildhall
fx += band(rng.normal(0, 1, N), 80, 500) * 0.10 * np.sin(np.pi * np.clip((t - inkA) / (inkB - inkA), 0, 1)) ** 1.5
m = 0.5 - 0.5 * np.cos(np.pi * np.clip((t - pass0) / (pass1 - pass0), 0, 1)); sp = np.gradient(m) * SR; sp = sp / (sp.max() + 1e-9)
fx += (band(nz, 300, 1800) * sp ** 1.2 * 0.5 + band(nz, 1800, 6000) * sp ** 2.0 * 0.12) * 0.55
whoosh(whip0, whip0 + 0.55, 0.2, 350, 3200, 1.4)
def swish(ln, lo, hi, g):
    n = int(ln * SR); w = band(rng.normal(0, 1, n), lo, hi) * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5; return w / (np.abs(w).max() + 1e-9) * g
put(swish(0.8, 400, 2800, 0.16), parch, 1, fx); put(swish(0.45, 700, 3500, 0.12), K['banned'] - 0.1, 1, fx); put(swish(0.45, 700, 3500, 0.12), K['banned'] + 0.25, 1, fx); put(swish(0.7, 300, 2000, 0.13), wag0, 1, fx)
# wagons creak, shrine hush (low reverb-like pad + a single soft bell), dawn pad
tc = wag0 + 0.3
while tc < shr0:
    n = int(0.09 * SR); c = band(rng.normal(0, 1, n), 180, 900) * np.exp(-np.arange(n) / (0.02 * SR)); put(c, tc, 0.10, fx); tc += 0.85 + 0.2 * rng.random()
fx += band(rng.normal(0, 1, N), 150, 800) * 0.05 * env(wag0, wag0 + 1.5, shr0 - 0.5, shr0 + 1.0)
def pad(freqs, g, a, b, c, d):
    s = np.zeros(N)
    for f_ in freqs: s += np.sin(2 * np.pi * f_ * t + np.sin(2 * np.pi * 0.17 * t + f_)) / len(freqs)
    return s * g * env(a, b, c, d)
bed += pad([110.0, 164.81, 261.63], 0.05, shr0, shr0 + 1.2, dawn + 0.3, dawn + 1.2)
bed += pad([146.83, 220.0, 293.66, 369.99], 0.07, dawn - 0.2, dawn + 1.8, DUR - 2.3, DUR - 0.8)
bed += pad([110.0, 164.81, 220.0], 0.05, K['theory'], K['theory'] + 2, DUR - 3.0, DUR - 1.2)
for a_ in (dawn + 0.9, dawn + 1.6, dawn + 2.7):
    n = int(0.22 * SR); tx = np.arange(n) / SR; ch = np.sin(2 * np.pi * (2800 + 900 * np.sin(2 * np.pi * 11 * tx) + 500 * tx / 0.22) * tx) * np.sin(np.pi * tx / 0.22) ** 2; put(ch, a_, 0.012, fx)
for a_, fr in ((K['fear'], 146.83), (K['famine'], 130.81), (K['stress'], 110.0)):
    p = pluck(fr, 2.2, 0.4); put(p / (np.abs(p).max() + 1e-9), a_ - 0.1, 0.12, bed)
fx += band(rng.normal(0, 1, N), 60, 400) * 0.09 * np.sin(np.pi * np.clip((t - red0) / (endIn - red0 + 0.8), 0, 1)) ** 1.3
p = pluck(293.66, 3.8, 0.4); put(p / (np.abs(p).max() + 1e-9), endIn + 0.5, 0.10, bed)
v, _ = librosa.load("inputs/dance/voice3/take.mp3", sr=SR, mono=True); voice = np.zeros(N); voice[: len(v)] = v[:N]
venv = np.sqrt(np.clip(lowp(voice ** 2, 6), 0, None)); venv = venv / (venv.max() + 1e-9); duck = 1 - 0.55 * np.clip(venv * 3.2, 0, 1)
print("max voice", np.abs(voice).max(), "bed", np.abs(bed).max(), "fx", np.abs(fx).max())
mix = voice * 1.0 + (bed * 0.8 + fx * 0.8) * duck
fade = np.clip((DUR - t) / 0.9, 0, 1) * np.clip(t / 0.15, 0, 1)
mix *= fade; mix = np.clip(mix, -0.99, 0.99)
st = np.stack([mix, np.roll(mix, 14)], 1); sf.write("out/dance4_sound.wav", st, SR); print("ok", DUR)
