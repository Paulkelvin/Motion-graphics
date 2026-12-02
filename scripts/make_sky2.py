"""Original painted night sky + sea (not any existing painting): flow-field brush strokes, indigo/teal/emerald with amber accents and a low moon; sky and sea share one horizon haze."""
import cv2, numpy as np
W, H = 2400, 1350; rng = np.random.default_rng(21)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u, v = xx / W, yy / H; HOR = 0.64
def vortex(cx, cy, s, r):
    dx, dy = u - cx, (v - cy) * 0.56; d2 = dx * dx + dy * dy + 1e-4; k = s * np.exp(-d2 / r)
    return -dy * k / np.sqrt(d2) * 0.56, dx * k / np.sqrt(d2)
fx = np.zeros_like(u); fy = np.zeros_like(u)
for (cx, cy, s, r) in [(0.28, 0.24, 1.0, 0.05), (0.60, 0.17, -0.8, 0.045), (0.82, 0.36, 0.9, 0.04), (0.10, 0.44, -0.7, 0.03), (0.46, 0.42, 0.6, 0.035)]:
    a, b = vortex(cx, cy, s, r); fx += a; fy += b
nz = cv2.GaussianBlur(rng.normal(0, 1, (H // 8, W // 8)).astype(np.float32), (0, 0), 6); nz = cv2.resize(nz, (W, H)); gy, gx = np.gradient(cv2.GaussianBlur(nz, (0, 0), 3))
fx += 6 * gy + 0.35; fy += -6 * gx
sea = v > HOR; fx = np.where(sea, 1.0 + 0.2 * gy * 6, fx); fy = np.where(sea, 0.04 * np.sin(u * 40), fy)
mag = np.sqrt(fx ** 2 + fy ** 2) + 1e-6; fx, fy = fx / mag, fy / mag
tex = rng.random((H, W)).astype(np.float32); acc = tex.copy(); n = 1; mx, my, px, py = xx.copy(), yy.copy(), xx.copy(), yy.copy()
for s in range(1, 28):
    for sg in (1, -1):
        qx, qy = (mx, my) if sg == 1 else (px, py); ix = np.clip(qx, 0, W - 1).astype(np.int32); iy = np.clip(qy, 0, H - 1).astype(np.int32)
        nx = qx + sg * 1.6 * fx[iy, ix]; ny = qy + sg * 1.6 * fy[iy, ix]
        if sg == 1: mx, my = nx, ny
        else: px, py = nx, ny
        acc += cv2.remap(tex, nx.astype(np.float32), ny.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); n += 1
L = acc / n; L = (L - L.min()) / (L.max() - L.min()); L = np.clip((L - 0.5) * 3.4 + 0.5, 0, 1)
def lerpc(stops, t):
    t = np.clip(t, 0, 1) * (len(stops) - 1); i = np.clip(np.floor(t).astype(int), 0, len(stops) - 2); f = (t - i)[..., None]; S = np.array(stops, np.float32)
    return S[i] * (1 - f) + S[i + 1] * f
sky_stops = [(0.02, 0.03, 0.12), (0.03, 0.09, 0.26), (0.04, 0.22, 0.38), (0.08, 0.42, 0.46), (0.30, 0.68, 0.58)]
vort = np.zeros_like(u)
for (cx, cy, s, r) in [(0.28, 0.24, 1, 0.05), (0.60, 0.17, 1, 0.045), (0.82, 0.36, 1, 0.04)]: vort += np.exp(-(((u - cx) ** 2 + ((v - cy) * 0.56) ** 2)) / (r * 2.2))
S = np.clip(0.14 + 0.5 * vort + 0.42 * (L - 0.5) + 0.12 * (v / HOR), 0, 1)
col = lerpc(sky_stops, S) * (0.75 + 0.5 * L[..., None])
glow = np.exp(-((v - HOR) / 0.12) ** 2)[..., None]                       # one warm haze across the horizon; the 3D fog uses the same colour
HAZE = np.array([0.55, 0.30, 0.24], np.float32)
col = col * (1 - 0.55 * glow) + HAZE * 0.55 * glow * (0.8 + 0.35 * L[..., None])
for (sx, sy, rad, c) in [(0.14, 0.12, 0.030, (1.0, 0.72, 0.30)), (0.40, 0.10, 0.022, (1.0, 0.55, 0.45)), (0.73, 0.07, 0.028, (1.0, 0.78, 0.35)), (0.92, 0.19, 0.020, (1.0, 0.62, 0.40)), (0.52, 0.30, 0.018, (1.0, 0.80, 0.50)), (0.05, 0.34, 0.017, (1.0, 0.6, 0.4))]:
    d = np.sqrt((u - sx) ** 2 + ((v - sy) * 0.56) ** 2); core = np.exp(-(d / (rad * 0.35)) ** 2)[..., None]; ring = (np.exp(-((d - rad) / (rad * 0.28)) ** 2) * 0.7)[..., None]; halo = (np.exp(-(d / (rad * 2.4)) ** 2) * 0.30)[..., None]
    col = col + np.array(c, np.float32) * (core * 1.2 + ring + halo) * (0.8 + 0.4 * L[..., None])
mx0, my0, mr = 0.66, 0.52, 0.045; d = np.sqrt((u - mx0) ** 2 + ((v - my0) * 0.56) ** 2)
disk = (1 / (1 + np.exp(np.clip((d - mr) / 0.003, -50, 50))))[..., None]; halo = (np.exp(-(d / (mr * 3.0)) ** 2) * 0.32)[..., None]
col = col * (1 - disk) + np.array([1.0, 0.88, 0.58], np.float32) * (disk * (0.85 + 0.2 * L[..., None])) + np.array([1.0, 0.75, 0.40], np.float32) * halo
sea_t = np.clip((v - HOR) / (1 - HOR), 0, 1)
path = (np.exp(-((u - mx0) / (0.012 + 0.08 * sea_t)) ** 2) * (v > HOR) * (0.35 + 0.7 * L))[..., None]
sea_col = lerpc([tuple(HAZE * 0.9), (0.06, 0.20, 0.28), (0.03, 0.10, 0.20), (0.02, 0.06, 0.14)], sea_t ** 0.55) * (0.7 + 0.6 * L[..., None])
col = np.where(sea[..., None], sea_col + np.array([1.0, 0.72, 0.32], np.float32) * path * 0.55, col)
img = np.clip(col, 0, 1); bgr = (img[..., ::-1] * 255).astype(np.uint8); bgr = cv2.addWeighted(bgr, 0.82, cv2.GaussianBlur(bgr, (0, 0), 1.3), 0.18, 0)
cv2.imwrite("remotion-app/public/starry/sky2.jpg", bgr, [cv2.IMWRITE_JPEG_QUALITY, 93]); cv2.imwrite("analysis/starry/sky2_preview.jpg", cv2.resize(bgr, (1200, 675)))
print("haze colour (sRGB):", (np.clip(HAZE, 0, 1) ** (1 / 2.2) * 255).astype(int).tolist())
