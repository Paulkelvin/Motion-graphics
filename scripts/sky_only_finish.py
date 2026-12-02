"""Finish the 10 s sky-and-sea picture: the same brushed-paint finish as the full piece, then a calm original soundtrack (sea swell, soft pad, glass notes with a long tail, a little wind)."""
import subprocess, numpy as np, cv2, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SRC, FPS = "out/sky_clean.mp4", 30
cap = cv2.VideoCapture(SRC); W, H = int(cap.get(3)), int(cap.get(4)); N = int(cap.get(7)); rng = np.random.default_rng(4)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); rad = np.hypot((xx - W / 2) / (W / 2), (yy - H * 0.52) / (H / 2)); vig = (1 - 0.28 * np.clip(rad - 0.45, 0, 1) ** 1.4)[..., None]
canvas = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.1)[..., None] * 5.0
def flow_paint(img, steps=5, step=2.0, sigma=5):
    f = img.astype(np.float32); g = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255, (0, 0), 1.2)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3); jxx, jyy, jxy = [cv2.GaussianBlur(a, (0, 0), sigma) for a in (gx * gx, gy * gy, gx * gy)]
    ang = 0.5 * np.arctan2(2 * jxy, jxx - jyy) + np.pi / 2; dx, dy = np.cos(ang).astype(np.float32), np.sin(ang).astype(np.float32)
    mx, my = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); acc = f.copy(); n = 1
    for s_ in range(1, steps + 1):
        for sg in (-1, 1): acc += cv2.remap(f, mx + sg * s_ * step * dx, my + sg * s_ * step * dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); n += 1
    out = 0.62 * (acc / n) + 0.38 * f; hsv = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] = np.clip(hsv[..., 1] * 1.08, 0, 255)
    out = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32); lum = out.max(axis=2, keepdims=True); bright = np.clip((lum - 225) / 30, 0, 1) * out
    return out + cv2.GaussianBlur(bright, (0, 0), 12) * 0.5 + cv2.GaussianBlur(bright, (0, 0), 4) * 0.2
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-an", "out/_sky_v.mp4"], stdin=subprocess.PIPE)
for i in range(N):
    ok, im = cap.read()
    if not ok: break
    p.stdin.write(np.clip(flow_paint(im) * vig + canvas, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
# ---------------------------------------------------------------- sound, 10 s
SR = 44100; n = N * SR // FPS; t = np.arange(n) / SR; y = np.zeros(n, np.float32)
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
st = np.stack([y, np.roll(y, 26) * 0.97], 1); sf.write("out/sky_sound.wav", st, SR)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "out/_sky_v.mp4", "-i", "out/sky_sound.wav", "-af", "volume=-1.5dB", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", "out/sky_10s.mp4"], check=True)
print("done")
