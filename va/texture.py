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
