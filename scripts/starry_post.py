"""Painterly finish for the Starry ride: soft oil-paint stylization, speed blur on the street, canvas grain, light vignette; then a synthesized soundtrack."""
import sys, subprocess, numpy as np, cv2, soundfile as sf
SRC, OUT = (sys.argv[1] if len(sys.argv) > 1 else "out/starry_clean.mp4"), (sys.argv[2] if len(sys.argv) > 2 else "out/starry_ride.mp4"); FPS = 30
cap = cv2.VideoCapture(SRC); W, H = int(cap.get(3)), int(cap.get(4)); N = int(cap.get(7))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); cx, cy = W / 2, H * 0.52
rad = np.hypot((xx - cx) / (W / 2), (yy - cy) / (H / 2)); vig = (1 - 0.28 * np.clip(rad - 0.45, 0, 1) ** 1.4)[..., None]
rng = np.random.default_rng(3); canvas = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.1)[..., None] * 5.0
def flow_paint(img, steps=5, step=2.0, sigma=5):
    """Smooth along the local edge direction so every surface looks brushed, keep detail by blending back some of the original, lift saturation, add bloom on the lights."""
    f = img.astype(np.float32); g = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255, (0, 0), 1.2)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    jxx, jyy, jxy = [cv2.GaussianBlur(a, (0, 0), sigma) for a in (gx * gx, gy * gy, gx * gy)]
    ang = 0.5 * np.arctan2(2 * jxy, jxx - jyy) + np.pi / 2; dx, dy = np.cos(ang).astype(np.float32), np.sin(ang).astype(np.float32)
    mx, my = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); acc = f.copy(); n = 1
    for s_ in range(1, steps + 1):
        for sg in (-1, 1): acc += cv2.remap(f, mx + sg * s_ * step * dx, my + sg * s_ * step * dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); n += 1
    out = 0.62 * (acc / n) + 0.38 * f
    hsv = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] = np.clip(hsv[..., 1] * 1.08, 0, 255); out = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    lum = out.max(axis=2, keepdims=True); bright = np.clip((lum - 225) / 30, 0, 1) * out; bloom = cv2.GaussianBlur(bright, (0, 0), 12) * 0.5 + cv2.GaussianBlur(bright, (0, 0), 4) * 0.2
    return out + bloom

def speed(t):                                                       # 0 -> 1 as the camera drops into the street and rushes, easing off near the bike
    return float(np.clip((t - 5.6) / 1.2, 0, 1) * (1 - 0.65 * np.clip((t - 8.6) / 1.4, 0, 1)))
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-an", "out/_starry_v.mp4"], stdin=subprocess.PIPE)
for i in range(N):
    ok, im = cap.read(); t = i / FPS
    if not ok: break
    f = flow_paint(im)
    s = speed(t)
    if s > 0.02:                                                    # zoom (speed) blur around the vanishing point, stronger at the edges and on the road
        acc = f.copy(); k = 8
        for j in range(1, k):
            sc = 1 + 0.07 * s * j / k; M = np.float32([[sc, 0, cx * (1 - sc)], [0, sc, cy * (1 - sc)]]); acc += cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        acc /= k; wgt = np.clip(rad * 1.1 - 0.15, 0, 1)[..., None] * (0.55 + 0.45 * (yy > cy)[..., None]); f = f * (1 - wgt) + acc * wgt
    f = f * vig + canvas
    p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
# ---------------------------------------------------------------- sound: warm pad, sparse music-box notes, wind, and a soft wheel/chain tick once the bike is in sight
SR = 44100; n = int(N / FPS * SR); y = np.zeros(n, np.float32); t = np.arange(n) / SR
for f0, a in [(110, 0.07), (165, 0.05), (220, 0.04), (277.2, 0.025)]: y += a * np.sin(2 * np.pi * f0 * t + np.sin(2 * np.pi * 0.1 * t)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.08 * t + f0))
notes = [(0.2, 659), (0.9, 784), (1.6, 880), (2.6, 988), (3.4, 784), (4.3, 659), (5.2, 880), (6.0, 1175), (6.9, 988), (7.8, 784), (8.6, 880), (9.4, 659)]
for at, fr in notes:
    i = int(at * SR); m = int(1.8 * SR); tt = np.arange(m) / SR; env = np.exp(-tt * 2.4) * (1 - np.exp(-tt * 90))
    y[i:i + m] += (0.11 * (np.sin(2 * np.pi * fr * tt) + 0.35 * np.sin(2 * np.pi * 2 * fr * tt) + 0.12 * np.sin(2 * np.pi * 3.01 * fr * tt)) * env)[: n - i]
from scipy.signal import butter, sosfilt
w = sosfilt(butter(2, [200 / (SR / 2), 1400 / (SR / 2)], btype="band", output="sos"), rng.normal(0, 1, n)).astype(np.float32); y += 0.07 * w * (0.4 + 0.6 * np.clip((t - 2.5) / 3, 0, 1))
for k in range(int(7.0 * 3), int(N / FPS * 3.4)):                    # chain ticks from ~7 s
    at = k / 3.4; i = int(at * SR)
    if i + 600 < n: y[i:i + 600] += (rng.normal(0, 1, 600) * np.exp(-np.arange(600) / 90) * 0.035).astype(np.float32) * np.clip((at - 7) / 1.0, 0, 1)
y *= np.clip(t / 0.6, 0, 1) * np.clip((n / SR - t) / 0.8, 0, 1); y = np.tanh(2.0 * y / (np.abs(y).max() + 1e-6)) * 0.55
sf.write("out/starry_sound.wav", np.stack([y, np.roll(y, 20)], 1), SR)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "out/_starry_v.mp4", "-i", "out/starry_sound.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", OUT], check=True)
print("done", OUT)
