"""Portrait (reel) painted night sky + sea as a seamless 24-phase loop: the brush strokes slowly flow along their own streamlines, so the spirals move subtly."""
import cv2, numpy as np, time
W, H, NPH = 1080, 1920, 24; HOR = 0.60; rng = np.random.default_rng(21); t0 = time.time()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u, v = xx / W, yy / H; AS = W / H
def vortex(cx, cy, s, r):
    dx, dy = (u - cx) * AS, (v - cy); d2 = dx * dx + dy * dy + 1e-4; k = s * np.exp(-d2 / r); d = np.sqrt(d2)
    return -dy * k / d, dx * k / d * AS * 0 + dx * k / d
fx = np.zeros_like(u); fy = np.zeros_like(u)
for (cx, cy, s, r) in [(0.32, 0.13, 1.0, 0.020), (0.72, 0.27, -0.9, 0.018), (0.30, 0.41, 0.8, 0.016), (0.80, 0.50, -0.6, 0.012), (0.55, 0.34, 0.5, 0.010)]:
    a, b = vortex(cx, cy, s, r); fx += a; fy += b
nz = cv2.GaussianBlur(rng.normal(0, 1, (H // 8, W // 8)).astype(np.float32), (0, 0), 6); nz = cv2.resize(nz, (W, H)); gy, gx = np.gradient(cv2.GaussianBlur(nz, (0, 0), 3))
fx += 5 * gy + 0.3; fy += -5 * gx
sea = v > HOR; fx = np.where(sea, 1.0 + 0.8 * gy, fx); fy = np.where(sea, 0.05 * np.sin(u * 30), fy)
mag = np.sqrt(fx ** 2 + fy ** 2) + 1e-6; fx, fy = fx / mag, fy / mag
noise = rng.random((H, W)).astype(np.float32)
# long brush strokes: box-filtered line integral convolution of white noise along the field
tex = noise.copy(); accL = tex.copy(); n = 1; fw = (xx.copy(), yy.copy()); bw = (xx.copy(), yy.copy())
for s in range(1, 30):
    for sg, pos in ((1, fw), (-1, bw)):
        qx, qy = pos; ix = np.clip(qx, 0, W - 1).astype(np.int32); iy = np.clip(qy, 0, H - 1).astype(np.int32)
        nx = qx + sg * 1.7 * fx[iy, ix]; ny = qy + sg * 1.7 * fy[iy, ix]; pos[0][...] = nx; pos[1][...] = ny
        accL += cv2.remap(tex, nx.astype(np.float32), ny.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); n += 1
accL /= n; accL = (accL - accL.min()) / (accL.max() - accL.min()); acc = np.clip((accL - 0.5) * 3.4 + 0.5, 0, 1)[None]; NPH = 1
print("LIC done", round(time.time() - t0, 1), "s")
def lerpc(stops, t):
    t = np.clip(t, 0, 1) * (len(stops) - 1); i = np.clip(np.floor(t).astype(int), 0, len(stops) - 2); f = (t - i)[..., None]; S = np.array(stops, np.float32)
    return S[i] * (1 - f) + S[i + 1] * f
sky_stops = [(0.02, 0.03, 0.12), (0.03, 0.09, 0.26), (0.04, 0.22, 0.38), (0.08, 0.42, 0.46), (0.30, 0.68, 0.58)]
HAZE = np.array([0.55, 0.30, 0.24], np.float32)
vort = np.zeros_like(u)
for (cx, cy, r) in [(0.32, 0.13, 0.020), (0.72, 0.27, 0.018), (0.30, 0.41, 0.016), (0.80, 0.50, 0.012)]: vort += np.exp(-((((u - cx) * AS) ** 2 + (v - cy) ** 2)) / (r * 2.2))
glow = np.exp(-((v - HOR) / 0.085) ** 2)[..., None]; sea_t = np.clip((v - HOR) / (1 - HOR), 0, 1)
mx0, my0, mr = 0.56, 0.52, 0.040; dm = np.sqrt(((u - mx0) * AS) ** 2 + (v - my0) ** 2)
disk = (1 / (1 + np.exp(np.clip((dm - mr) / 0.0025, -50, 50))))[..., None]; mhalo = (np.exp(-(dm / (mr * 3.0)) ** 2) * 0.30)[..., None]
STARS = [(0.80, 0.07, 0.030, (1.0, 0.72, 0.30)), (0.17, 0.24, 0.022, (1.0, 0.55, 0.45)), (0.55, 0.18, 0.028, (1.0, 0.78, 0.35)), (0.88, 0.38, 0.020, (1.0, 0.62, 0.40)), (0.10, 0.50, 0.018, (1.0, 0.80, 0.50)), (0.47, 0.05, 0.020, (1.0, 0.6, 0.4))]
for k in range(NPH):
    L = acc[k]
    S = np.clip(0.14 + 0.5 * vort + 0.42 * (L - 0.5) + 0.12 * (v / HOR), 0, 1); col = lerpc(sky_stops, S) * (0.75 + 0.5 * L[..., None])
    col = col * (1 - 0.55 * glow) + HAZE * 0.55 * glow * (0.8 + 0.35 * L[..., None])
    for (sx, sy, rad, c) in STARS:
        d = np.sqrt(((u - sx) * AS) ** 2 + (v - sy) ** 2); core = np.exp(-(d / (rad * 0.35)) ** 2)[..., None]; ring = (np.exp(-((d - rad) / (rad * 0.28)) ** 2) * 0.7)[..., None]; halo = (np.exp(-(d / (rad * 2.4)) ** 2) * 0.30)[..., None]
        col = col + np.array(c, np.float32) * (core * 1.2 + ring + halo) * (0.8 + 0.4 * L[..., None])
    col = col * (1 - disk) + np.array([1.0, 0.88, 0.58], np.float32) * (disk * (0.85 + 0.2 * L[..., None])) + np.array([1.0, 0.75, 0.40], np.float32) * mhalo
    path = (np.exp(-((u - mx0) / (0.012 + 0.10 * sea_t)) ** 2) * (v > HOR) * (0.35 + 0.7 * L))[..., None]
    sea_col = lerpc([tuple(HAZE * 0.9), (0.06, 0.20, 0.28), (0.03, 0.10, 0.20), (0.02, 0.06, 0.14)], sea_t ** 0.55) * (0.7 + 0.6 * L[..., None])
    col = np.where(sea[..., None], sea_col + np.array([1.0, 0.72, 0.32], np.float32) * path * 0.55, col)
    bgr = (np.clip(col, 0, 1)[..., ::-1] * 255).astype(np.uint8); bgr = cv2.addWeighted(bgr, 0.85, cv2.GaussianBlur(bgr, (0, 0), 1.2), 0.15, 0)
    cv2.imwrite("inputs/starry/skyp.png", bgr)
    if k == 0: cv2.imwrite("analysis/starry/skyp_preview.jpg", cv2.resize(bgr, (540, 960)))
print("frames ok", round(time.time() - t0, 1), "s")
