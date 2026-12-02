"""Reel-size (1080x1920) 10 s loop: the painted sky and sea, with the spirals slowly turning, the sea shimmering and the lights breathing. Then a calm original soundtrack."""
import subprocess, numpy as np, cv2, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
FPS, N = 30, 300; rng = np.random.default_rng(4)
img = cv2.imread("inputs/starry/skyp.png"); H, W = img.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VORT = [(0.32, 0.13, 1.0), (0.72, 0.27, -1.0), (0.30, 0.41, 0.9), (0.80, 0.50, -0.8), (0.55, 0.34, 0.7)]      # centre, direction
HOR = 0.60; seam = np.clip((yy / H - HOR) / 0.02, 0, 1)
rad = np.hypot((xx - W / 2) / (W / 2), (yy - H * 0.5) / (H / 2)); vig = (1 - 0.30 * np.clip(rad - 0.5, 0, 1) ** 1.4)[..., None]
canvas = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.1)[..., None] * 4.5
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-an", "out/_skyreel_v.mp4"], stdin=subprocess.PIPE)
for i in range(N):
    t = i / FPS; ph = 2 * np.pi * t / 10.0                                  # one full cycle per 10 s, so the clip loops
    mx, my = xx.copy(), yy.copy()
    for k, (cx, cy, d) in enumerate(VORT):                                   # each spiral turns a few degrees back and forth, out of step with its neighbours
        cxp, cyp = cx * W, cy * H; dx, dy = xx - cxp, yy - cyp; w = np.exp(-((np.hypot(dx, dy) / (0.17 * H)) ** 2))
        th = d * 0.075 * np.sin(ph + k * 1.3) * w; c, s = np.cos(th), np.sin(th)
        mx += (dx * c - dy * s - dx) * 1.0; my += (dx * s + dy * c - dy) * 1.0
    mx += 3.5 * np.sin(yy * 0.045 + 2 * ph) * seam; my += 1.6 * np.sin(xx * 0.03 - 2 * ph) * seam                # the sea shimmers
    z = 1 + 0.012 * (1 - np.cos(ph)) / 2; mx = (mx - W / 2) / z + W / 2; my = (my - H / 2) / z + H / 2               # a very slow breath of zoom
    fr = cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    lum = fr.max(axis=2, keepdims=True); bright = np.clip((lum - 215) / 40, 0, 1) * fr; g = 0.62 + 0.22 * np.sin(2 * ph + 0.6)      # stars and moon breathe
    fr = fr + cv2.GaussianBlur(bright, (0, 0), 16) * 0.55 * g + cv2.GaussianBlur(bright, (0, 0), 5) * 0.22 * g
    p.stdin.write(np.clip(fr * vig + canvas, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
# ---------------------------------------------------------------- sound, 10 s
SR = 44100; n = 10 * SR; t = np.arange(n) / SR; y = np.zeros(n, np.float32)
def band(x, lo, hi): return sosfilt(butter(2, [lo / (SR / 2), hi / (SR / 2)], btype="band", output="sos"), x).astype(np.float32)
# sea: slow swells of filtered noise (about 7 s apart), a darker undertone and a light hiss on the crest
nz = rng.normal(0, 1, n).astype(np.float32); swell = 0.55 + 0.45 * np.sin(2 * np.pi * (t / 7.2) - 1.0) ** 2; swell2 = 0.5 + 0.5 * np.sin(2 * np.pi * (t / 4.6) + 0.7)
y += band(nz, 60, 380) * 0.55 * swell + band(nz, 700, 2600) * 0.10 * swell ** 2 * swell2
# pad: D - A - E - B drones, slowly breathing, with a faint shimmer a fifth above
for f0, a, ph in [(73.4, 0.10, 0.0), (110.0, 0.07, 1.3), (164.8, 0.045, 2.1), (246.9, 0.03, 0.4), (293.7, 0.018, 3.0)]:
    y += a * np.sin(2 * np.pi * f0 * t + 0.4 * np.sin(2 * np.pi * 0.11 * t + ph)) * (0.65 + 0.35 * np.sin(2 * np.pi * (0.07 + 0.01 * ph) * t + ph))
# glass notes (D major pentatonic) that arrive slowly, long soft tails through a synthetic hall
def hall(): m = int(3.2 * SR); h = rng.normal(0, 1, m) * np.exp(-np.arange(m) / (0.9 * SR)); return (h / np.abs(h).sum() * 6).astype(np.float32)
dry = np.zeros(n, np.float32)
for at, fr, g in [(0.9, 587, 0.9), (2.7, 740, 0.7), (4.2, 880, 0.8), (5.6, 659, 0.6), (7.1, 740, 0.8), (8.3, 1175, 0.45)]:
    i = int(at * SR); m = int(2.4 * SR); tt = np.arange(m) / SR; env = np.exp(-tt * 2.1) * (1 - np.exp(-tt * 60))
    dry[i:i + m] += (0.11 * g * (np.sin(2 * np.pi * fr * tt) + 0.3 * np.sin(2 * np.pi * 2.01 * fr * tt) + 0.1 * np.sin(2 * np.pi * 3.97 * fr * tt)) * env)[: n - i]
y += fftconvolve(dry, hall())[:n] * 0.9 + dry * 0.35
# wind: very light, drifting
y += band(rng.normal(0, 1, n).astype(np.float32), 250, 900) * 0.05 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 9 + 2))
y *= np.clip(t / 1.0, 0, 1) * np.clip((n / SR - t) / 1.2, 0, 1); y = y / (np.abs(y).max() + 1e-6) * 0.7
st = np.stack([y, np.roll(y, 26) * 0.97], 1); sf.write("out/skyreel_sound.wav", st, SR)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "out/_skyreel_v.mp4", "-i", "out/skyreel_sound.wav", "-af", "volume=-1.5dB", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", "out/sky_reel_10s.mp4"], check=True)
print("done")
