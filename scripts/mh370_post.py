"""Post-production for the MH370 chunk 1 preview: glitch, red hit, desaturation, newsprint texture, 20 fps cadence, placeholder sound."""
import sys, json, subprocess, numpy as np, cv2, soundfile as sf
sys.path.insert(0, ".")
from va import texture

SRC, OUT, FPS = (sys.argv[1] if len(sys.argv) > 1 else "out/chunk1_clean.mp4"), (sys.argv[2] if len(sys.argv) > 2 else "out/chunk1_preview.mp4"), 30
GLITCH_AT, SWEEP_AT, BLACK_AT, FADE_AT = 332, 424, 557, 547
flash = json.load(open("remotion-app/public/kit-spec.json"))["flash"]["tint"]
pk = int(np.argmax(flash)); HIT = flash[pk:]                                # measured decay of the red hit (peak, then ~7 f to zero)
rng_g = np.random.default_rng(7)

def glitch(im, k):
    h, w = im.shape[:2]; out = im.copy(); rng = np.random.default_rng(int(k * 1000) + 5); y = 0
    while y < h:
        sh = int(rng.integers(10, 60))
        if rng.random() < 0.5 * k: out[y:y + sh] = np.roll(out[y:y + sh], int(rng.integers(-14, 15) * k), axis=1)
        y += sh
    s = max(1, int(5 * k)); out[..., 2] = np.roll(out[..., 2], s, axis=1); out[..., 0] = np.roll(out[..., 0], -s, axis=1)
    for _ in range(int(9 * k)):
        bx, by, bw, bh = int(rng.integers(0, w - 130)), int(rng.integers(0, h - 20)), int(rng.integers(20, 120)), int(rng.integers(4, 18))
        out[by:by + bh, bx:bx + bw] = rng.integers(0, 255, (bh, bw, 3))
    return out

def red_hit(im, a):
    f = im.astype(np.float32); red = np.array([26, 10, 255], np.float32) / 255
    f = f * (1 - 0.75 * a + 0.75 * a * red) ; f = f + 0.22 * a * (255 - f) * red
    return np.clip(f, 0, 255).astype(np.uint8)

def desat(im, s):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[..., None].astype(np.float32); return np.clip(g + s * (im.astype(np.float32) - g), 0, 255).astype(np.uint8)

def lift(im):
    f = im.astype(np.float32) / 255.0
    f = np.power(f, 0.80) * 1.10                                   # open the shadows, a little more exposure
    f = (f - 0.5) * 1.12 + 0.5                                     # contrast
    g = f.mean(axis=2, keepdims=True); f = g + (f - g) * 1.15     # saturation
    return np.clip(f * 255, 0, 255).astype(np.uint8)

def sat_factor(f):
    if f < GLITCH_AT: return 1.0
    if f < GLITCH_AT + 7: return 1 - (f - GLITCH_AT) / 7
    if f < SWEEP_AT: return 0.0
    return min(1.0, (f - SWEEP_AT) / 14)

# ---------------------------------------------------------------- placeholder sound
def sound(n_frames, sr=44100):
    y = np.zeros(int(n_frames / FPS * sr) + sr, np.float32); t = lambda a: int(a / FPS * sr)
    def add(at, x): i = t(at); y[i:i + len(x)] += x[: len(y) - i]
    def click(): n = int(0.018 * sr); return (np.random.default_rng(1).normal(0, 1, n) * np.exp(-np.arange(n) / (0.003 * sr)) * 0.35).astype(np.float32)
    def boom(a=0.8, L=0.9): n = int(L * sr); tt = np.arange(n) / sr; return (a * np.sin(2 * np.pi * (46 + 40 * np.exp(-tt * 9)) * tt) * np.exp(-tt * 4.5)).astype(np.float32)
    def ping(f0=1250, a=0.16, L=0.5): n = int(L * sr); tt = np.arange(n) / sr; return (a * np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 7)).astype(np.float32)
    tt = np.arange(len(y)) / sr; y += (0.012 * np.sin(2 * np.pi * 55 * tt) + 0.006 * np.random.default_rng(3).normal(0, 1, len(y))).astype(np.float32)      # room tone / drone
    for i in range(3):
        for k in range(4 + (i % 2)): add(2 + 3 * i + 5 * k, click())                       # flaps: digits
    for i in range(7):
        for k in range(3 + (i % 2)): add(62 + 3 * i + 5 * k, click())                      # flaps: BEIJING
    add(127, boom(0.85))                                                                    # "never"
    for fr in range(302, 332, 30): add(fr, ping())
    add(332, boom(0.9, 1.1))                                                                # "silent"
    add(424, ping(700, 0.12, 0.6))                                                          # military ping (lower)
    add(582, boom(0.5, 0.8))                                                                # "nothing"
    y[t(332): t(332) + int(0.45 * sr)] *= 0.25                                     # duck the bed right after the boom
    y[t(557): t(600)] *= np.linspace(1, 0.15, len(y[t(557): t(600)]))                       # N4 near-silence
    return np.clip(y, -0.98, 0.98), sr

cap = cv2.VideoCapture(SRC); frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(f)
N = len(frames); print("frames", N)
snd, sr = sound(N)
import librosa
vo, _ = librosa.load('inputs/mh370/voice/voice_final_t.wav', sr=sr); n = len(snd); v = np.zeros(n, np.float32); v[:min(n, len(vo))] = vo[:n]
snd = np.clip(snd * 0.55 + v * 0.95, -0.98, 0.98); sf.write("out/chunk1_placeholder_sound.wav", snd, sr)
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "720x1280", "-r", str(FPS), "-i", "-", "-i", "out/chunk1_placeholder_sound.wav",
                      "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", OUT], stdin=subprocess.PIPE)
prev = None
for i, f in enumerate(frames):
    if i % 3 == 1 and prev is not None:        # 20 fps cadence: every frame with f mod 3 = 1 repeats the previous one (measured on the reference)
        p.stdin.write(prev.tobytes()); continue
    im = f
    if GLITCH_AT <= i < GLITCH_AT + 5: im = glitch(im, [1.0, 0.9, 0.7, 0.5, 0.3][i - GLITCH_AT])
    if GLITCH_AT <= i < GLITCH_AT + len(HIT): im = red_hit(im, HIT[i - GLITCH_AT])
    s = sat_factor(i)
    if s < 1: im = desat(im, s)
    if FADE_AT <= i < BLACK_AT: im = (im.astype(np.float32) * (1 - (i - FADE_AT) / (BLACK_AT - FADE_AT))).astype(np.uint8)
    if i < BLACK_AT: im = lift(im)
    if i < BLACK_AT: im = texture.apply_v3(im, "newsprint", frame=i, seed=1)       # screen-fixed dot mesh, grain, specks, lifted blacks, vignette
    prev = im; p.stdin.write(im.tobytes())
    if i % 100 == 0: print("frame", i, flush=True)
p.stdin.close(); p.wait(); print("done", OUT)
