"""Print/paper texture stack, measured on ref1: square halftone dot screen (pitch 3.65 px at 720 px width, rotated ~ -13.7 deg),
film grain, lifted and tinted blacks."""
import numpy as np, cv2

REF_WIDTH = 720
HALFTONE_PITCH_REF = 3.65
HALFTONE_ANGLE_DEG = -13.7      # measured peaks at 166.3 and 75.3 deg (a square lattice)

def halftone_pattern(h, w, pitch_px=None, angle_deg=HALFTONE_ANGLE_DEG):
    p = pitch_px or HALFTONE_PITCH_REF * w / REF_WIDTH
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    t = np.deg2rad(angle_deg)
    u = (x * np.cos(t) + y * np.sin(t)) / p
    v = (-x * np.sin(t) + y * np.cos(t)) / p
    return 0.5 * (np.cos(2 * np.pi * u) + np.cos(2 * np.pi * v))   # -1..1, square lattice

def apply(img_bgr, halftone_amp=15.0, grain_sigma=4.0, black_lift=(12, 12, 12), seed=0):
    """halftone_amp 15 reproduces the reference's measured ~6.6 grey-level dot amplitude on mid-tones (range 3.3-8.5 by scene; the setting reads ~0.43x on a flat grey);
    grain_sigma in 8-bit grey levels (reference 2-8); black_lift = (B,G,R) floor added to the darks."""
    h, w = img_bgr.shape[:2]
    im = img_bgr.astype(np.float32)
    lift = np.array(black_lift, np.float32)
    im = lift + im * (1 - lift / 255.0)
    pat = halftone_pattern(h, w)[..., None]
    lum = cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] / 255.0
    im = im + halftone_amp * pat * (0.35 + 0.65 * (1 - np.abs(2 * lum - 1)))   # dots read most in the mid-tones
    rng = np.random.default_rng(seed)
    g = rng.normal(0, grain_sigma, (h, w, 1)).astype(np.float32)
    im = im + g
    return np.clip(im, 0, 255).astype(np.uint8)


# ======================================================================================================================
# v2: paper stack. Reference-measured layers (screen-fixed halftone, lifted tinted blacks, fine grain, large-scale mottle,
# sparse specks) + stronger paper layers (fibres, creases, cream tint, edge wear) for a print / archive look.
# ======================================================================================================================
PRESETS = {
    # numbers marked (ref) were measured on ref1
    "reference": dict(halftone=15, grain=4.0, mottle=(0.0, 2.2, 3.4), fibres=0.0, specks=12, scratches=0, creases=0, cream=0.00, edge=0.10, lift=(20, 16, 11), vignette=0.45),
    "paper":     dict(halftone=22, grain=5.0, mottle=(1.6, 4.0, 6.0), fibres=7.0, specks=60, scratches=2, creases=1, cream=0.22, edge=0.30, lift=(24, 20, 14), vignette=0.50),
    "heavy":     dict(halftone=28, grain=6.5, mottle=(2.6, 6.0, 8.5), fibres=11.0, specks=140, scratches=5, creases=2, cream=0.34, edge=0.50, lift=(28, 24, 17), vignette=0.55),
}


def _smooth_noise(h, w, scale, rng):
    sh, sw = max(h // scale, 2) + 2, max(w // scale, 2) + 2
    n = rng.normal(0, 1, (sh, sw)).astype(np.float32)
    n = cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
    return n / (n.std() + 1e-6)


def mottle(h, w, amps, seed=1):
    """Cloudy large-scale unevenness (paper/print): amps = grey-level std at (8-16, 16-32, 32-64) px."""
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    for a, s in zip(amps, (12, 24, 48)):
        if a: out += a * _smooth_noise(h, w, s, rng)
    return out


def fibres(h, w, amp, seed=2):
    """Short randomly oriented paper fibres, lighter and darker, static."""
    if not amp: return np.zeros((h, w), np.float32)
    rng = np.random.default_rng(seed)
    c = np.zeros((h, w), np.float32)
    n = int(h * w / 900)
    xs, ys = rng.uniform(0, w, n), rng.uniform(0, h, n); th = rng.uniform(0, np.pi, n); L = rng.uniform(6, 26, n); sgn = rng.choice([-1, 1], n)
    for x, y, t, l, s in zip(xs, ys, th, L, sgn):
        dx, dy = np.cos(t) * l / 2, np.sin(t) * l / 2
        cv2.line(c, (int(x - dx), int(y - dy)), (int(x + dx), int(y + dy)), float(s), 1, cv2.LINE_AA)
    c = cv2.GaussianBlur(c, (0, 0), 0.7)
    return amp * c / (c.std() + 1e-6) * 0.45


def specks_layer(h, w, count, frame=0, seed=3, cadence=2):
    """Dust: white and dark specks, re-randomised every `cadence` frames."""
    rng = np.random.default_rng(seed * 1000 + frame // cadence)
    c = np.zeros((h, w), np.float32)
    n = int(count * h * w / (1080 * 1920))
    for _ in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, h); r = rng.uniform(0.7, 2.3); v = rng.choice([1, 1, 1, -1]) * rng.uniform(35, 90)
        cv2.circle(c, (int(x), int(y)), int(round(r)), float(v), -1, cv2.LINE_AA)
        if rng.random() < 0.15:   # a short hair
            a = rng.uniform(0, np.pi); l = rng.uniform(6, 18); cv2.line(c, (int(x), int(y)), (int(x + np.cos(a) * l), int(y + np.sin(a) * l)), float(v * 0.6), 1, cv2.LINE_AA)
    return cv2.GaussianBlur(c, (0, 0), 0.6)


def scratches_layer(h, w, count, frame=0, seed=4):
    rng = np.random.default_rng(seed * 777 + frame // 2)
    c = np.zeros((h, w), np.float32)
    for _ in range(count):
        x = rng.uniform(0, w); y0 = rng.uniform(0, h * 0.6); l = rng.uniform(h * 0.1, h * 0.5)
        cv2.line(c, (int(x), int(y0)), (int(x + rng.uniform(-6, 6)), int(y0 + l)), float(rng.choice([-1, 1]) * rng.uniform(15, 40)), 1, cv2.LINE_AA)
    return cv2.GaussianBlur(c, (0, 0), 0.5)


def creases_layer(h, w, count, seed=5):
    """Soft fold lines (light on one side, shadow on the other)."""
    if not count: return np.zeros((h, w), np.float32)
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); out = np.zeros((h, w), np.float32)
    for _ in range(count):
        t = rng.uniform(0.25, 1.2) * rng.choice([-1, 1]); cx, cy = rng.uniform(0.2, 0.8) * w, rng.uniform(0.2, 0.8) * h
        d = ((x - cx) * np.sin(t) - (y - cy) * np.cos(t)); wd = rng.uniform(3, 6)
        out += rng.uniform(10, 18) * (-d / wd) * np.exp(-(d / wd) ** 2) * 1.4
    return out


def apply_v2(img_bgr, preset="paper", frame=0, seed=0, **over):
    p = dict(PRESETS[preset]); p.update(over)
    h, w = img_bgr.shape[:2]
    im = img_bgr.astype(np.float32)
    lift = np.array(p["lift"], np.float32); im = lift + im * (1 - lift / 255.0)                    # lifted, tinted blacks (ref)
    if p["cream"]:                                                                                  # warm paper cast, reduces contrast
        paper = np.array([188, 218, 238], np.float32) / 255.0                                       # BGR cream
        im = im * (1 - p["cream"]) + p["cream"] * (im * paper * 1.18 + 14)
    lum = cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    L = np.zeros((h, w), np.float32)
    L += mottle(h, w, p["mottle"], seed + 1)                                                        # cloudy unevenness (ref: 3-5 levels at 16-64 px)
    L += fibres(h, w, p["fibres"], seed + 2)
    L += creases_layer(h, w, p["creases"], seed + 5)
    pat = halftone_pattern(h, w)                                                                    # screen-fixed dot grid (ref)
    L += p["halftone"] * pat * (0.35 + 0.65 * (1 - np.abs(2 * lum - 1)))
    L += np.random.default_rng(seed * 31 + frame).normal(0, p["grain"], (h, w)).astype(np.float32)  # fine grain
    L += specks_layer(h, w, p["specks"], frame, seed + 3) + scratches_layer(h, w, p["scratches"], frame, seed + 4)
    im = im + L[..., None] * (0.55 + 0.45 * lum[..., None] * 1.3)                                    # texture shows less in deep blacks, more in mid/high tones
    if p["edge"]:                                                                                   # worn, darker, slightly warm edges with ragged noise
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        e = np.minimum.reduce([xx, w - 1 - xx, yy, h - 1 - yy]) / (0.06 * w)
        e = np.clip(1 - e + 0.25 * _smooth_noise(h, w, 18, np.random.default_rng(seed + 9)), 0, 1)
        im = im * (1 - p["edge"] * e[..., None] * np.array([0.9, 0.75, 0.55], np.float32))
    r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)) / np.sqrt(2) if p["edge"] else None
    if r is None:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)) / np.sqrt(2)
    im = im * (1 - p["vignette"] * np.clip(r, 0, 1) ** 2)[..., None]
    return np.clip(im, 0, 255).astype(np.uint8)


# ======================================================================================================================
# v3: matched to the reference's measured dot mesh. The mesh is MULTIPLICATIVE: peak-to-peak ~9 % of local brightness on warm/bright
# areas (f720 8.8 %, f372 9.3 %, f430 9.6 %) and ~6.5 % on dark cool areas (f84), a near-cosine profile with dark dots at cell centres.
# ======================================================================================================================
V3 = {
    # mesh_frac: dot amplitude as a fraction of local brightness (reference: 0.054-0.10, mean ~0.075); mesh_floor: brightness floor in grey levels so the
    # mesh stays visible on plates darker than the reference's (ours average ~35, the reference's 60-120)
    "ref_match": dict(mesh_frac=0.075, mesh_floor=62, grain=3.2, mottle=(0.0, 1.0, 1.6), lift=(20, 16, 11), vignette=0.40, specks=10, fibres=0.0, cream=0.0),
    "print":     dict(mesh_frac=0.095, mesh_floor=78, grain=3.8, mottle=(0.0, 1.4, 2.4), lift=(24, 19, 13), vignette=0.45, specks=26, fibres=2.2, cream=0.10),
    "newsprint": dict(mesh_frac=0.120, mesh_floor=95, grain=4.4, mottle=(0.0, 1.8, 3.0), lift=(28, 23, 16), vignette=0.48, specks=48, fibres=3.6, cream=0.18),
}


def apply_v3(img_bgr, preset="print", frame=0, seed=0, **over):
    p = dict(V3[preset]); p.update(over)
    h, w = img_bgr.shape[:2]
    im = img_bgr.astype(np.float32)
    lift = np.array(p["lift"], np.float32); im = lift + im * (1 - lift / 255.0)
    if p["cream"]:
        paper = np.array([188, 218, 238], np.float32) / 255.0
        im = im * (1 - p["cream"]) + p["cream"] * (im * paper * 1.18 + 12)
    lum = cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    # multiplicative dot mesh (half peak-to-peak as amplitude), stronger on brighter areas
    pat = halftone_pattern(h, w)                                           # -1..1, rotated square lattice, pitch scales with width
    Lg = lum * 255.0
    amp = p["mesh_frac"] * np.maximum(cv2.GaussianBlur(Lg, (0, 0), 6), p["mesh_floor"])   # grey levels, follows local brightness above the floor
    im = im + (amp * pat)[..., None]
    L = np.zeros((h, w), np.float32)
    L += mottle(h, w, p["mottle"], seed + 1) + fibres(h, w, p["fibres"], seed + 2)
    L += np.random.default_rng(seed * 31 + frame).normal(0, p["grain"], (h, w)).astype(np.float32)
    L += specks_layer(h, w, p["specks"], frame, seed + 3)
    im = im + L[..., None]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)) / np.sqrt(2)
    im = im * (1 - p["vignette"] * np.clip(r, 0, 1) ** 2)[..., None]
    return np.clip(im, 0, 255).astype(np.uint8)
