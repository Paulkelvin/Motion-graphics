"""Easing recovery: detect motion segments in a 1-D series and fit cubic-bezier and damped-spring models."""
import numpy as np
from scipy.optimize import least_squares

PRESETS = {
    "linear": (0.25, 0.25, 0.75, 0.75), "ease": (0.25, 0.1, 0.25, 1.0), "ease-in": (0.42, 0, 1, 1), "ease-out": (0, 0, 0.58, 1),
    "ease-in-out": (0.42, 0, 0.58, 1), "easeOutExpo": (0.16, 1, 0.3, 1), "easeInExpo": (0.7, 0, 0.84, 0),
    "easeOutCubic": (0.33, 1, 0.68, 1), "easeInOutCubic": (0.65, 0, 0.35, 1), "easeOutBack": (0.34, 1.56, 0.64, 1),
    "easeInOutQuart": (0.76, 0, 0.24, 1), "easeOutQuart": (0.25, 1, 0.5, 1),
}
_T = np.linspace(0, 1, 1501)


def bezier(p, x):
    x1, y1, x2, y2 = p
    bx = 3 * (1 - _T) ** 2 * _T * x1 + 3 * (1 - _T) * _T ** 2 * x2 + _T ** 3
    by = 3 * (1 - _T) ** 2 * _T * y1 + 3 * (1 - _T) * _T ** 2 * y2 + _T ** 3
    return np.interp(np.clip(x, 0, 1), bx, by)


def _monotone_penalty(p):
    x1, _, x2, _ = p
    t = np.linspace(0, 1, 41)
    dx = (1 - t) ** 2 * x1 + 2 * (1 - t) * t * (x2 - x1) + t ** 2 * (1 - x2)
    return float(max(0.0, -dx.min()))


def spring(t, zeta, omega):
    """Unit step response of a damped oscillator, t in seconds (>=0)."""
    t = np.maximum(t, 0)
    if zeta < 1:
        wd = omega * np.sqrt(1 - zeta ** 2)
        return 1 - np.exp(-zeta * omega * t) * (np.cos(wd * t) + zeta * omega / wd * np.sin(wd * t))
    z = max(zeta, 1.0001)
    s = omega * np.sqrt(z ** 2 - 1)
    r1, r2 = -omega * z + s, -omega * z - s
    return 1 - (r2 * np.exp(r1 * t) - r1 * np.exp(r2 * t)) / (r2 - r1)


def segments(y, rel_thr=0.012, min_len=2, gap=2):
    y = np.asarray(y, float)
    R = float(np.nanmax(y) - np.nanmin(y))
    if R < 1e-9:
        return []
    v = np.abs(np.gradient(y))
    mov = v > rel_thr * R * 0.5
    segs, i, n = [], 0, len(y)
    while i < n:
        if mov[i]:
            j = i
            while j + 1 < n and (mov[j + 1] or (j + 1 + gap < n and mov[j + 1:j + 2 + gap].any())):
                j += 1
            if j - i + 1 >= min_len:
                segs.append((max(i - 1, 0), min(j + 1, n - 1)))
            i = j + 1
        else:
            i += 1
    # merge overlaps
    out = []
    for s in segs:
        if out and s[0] <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], s[1]))
        else:
            out.append(s)
    return out


def _fit_one(frames, u, fps):
    """u: progress normalised so start=0, rest=1. Returns best bezier and spring fits."""
    f0, f1 = frames[0], frames[-1]
    D0 = max(f1 - f0, 1.0)
    best_b = None
    starts = list(PRESETS.values())
    for p0 in starts:
        x0 = [*p0, f0 - 0.2, D0 + 0.5]
        lo = [0, -1, 0, -1, f0 - 2.5, 1]
        hi = [1, 3, 1, 3, f0 + 1.5, D0 * 2 + 4]
        try:
            r = least_squares(lambda q: np.r_[bezier(q[:4], (frames - q[4]) / q[5]) - u, 20 * _monotone_penalty(q[:4])],
                              x0, bounds=(lo, hi))
        except Exception:
            continue
        rm = float(np.sqrt(np.mean(r.fun[:-1] ** 2)))
        if best_b is None or rm < best_b["rmse"]:
            best_b = dict(rmse=rm, bezier=[round(float(v), 3) for v in r.x[:4]], start_frame=float(r.x[4]), duration_frames=float(r.x[5]))
    if best_b:  # snap to a named preset when it is the same curve to within 2.5% of the move
        xs = np.linspace(0, 1, 101)
        errs = {n: float(np.abs(bezier(p, xs) - bezier(best_b["bezier"], xs)).max()) for n, p in PRESETS.items()}
        n, e = min(errs.items(), key=lambda kv: kv[1])
        if e < 0.025:
            best_b["snapped"] = dict(name=n, bezier=list(PRESETS[n]), max_diff=e)
    best_s = None
    for z0 in (0.3, 0.6, 0.9, 1.5):
        for w0 in (8, 20, 40):
            x0 = [z0, w0, f0 - 0.2]
            try:
                r = least_squares(lambda q: spring((frames - q[2]) / fps, q[0], q[1]) - u, x0,
                                  bounds=([0.05, 1, f0 - 3], [4, 200, f0 + 2]))
            except Exception:
                continue
            rm = float(np.sqrt(np.mean(r.fun ** 2)))
            if best_s is None or rm < best_s["rmse"]:
                z, w = float(r.x[0]), float(r.x[1])
                best_s = dict(rmse=rm, zeta=z, omega=w, start_frame=float(r.x[2]),
                              remotion=dict(mass=1.0, stiffness=round(w * w, 2), damping=round(2 * z * w, 2)))
    return best_b, best_s


def name_bezier(p, tol=0.06):
    best = min(PRESETS.items(), key=lambda kv: np.abs(np.array(kv[1]) - np.array(p)).max())
    return best[0] if np.abs(np.array(best[1]) - np.array(p)).max() < tol else None


def analyse(y, fps, offset=0, min_delta_frac=0.0, **kw):
    """Return list of motion segments with fitted easing for series y (one value per frame)."""
    y = np.asarray(y, float)
    out = []
    for a, b in segments(y, **kw):
        # settle value: median of the last frames of the segment's tail
        tail = y[b:min(len(y), b + 4)]
        y1 = float(np.median(tail)) if len(tail) else float(y[b])
        y0 = float(y[a])
        delta = y1 - y0
        if abs(delta) < max(1e-9, min_delta_frac * float(np.nanmax(y) - np.nanmin(y))):
            continue
        frames = np.arange(a, b + 1, dtype=float)
        u = (y[a:b + 1] - y0) / delta
        sign = 1.0 if delta > 0 else -1.0
        overshoot = float(max(0.0, np.nanmax(u) - 1.0)) * 100
        fb, fs = _fit_one(frames, u, fps)
        use_spring = fs is not None and overshoot > 3 and (fb is None or fs["rmse"] <= fb["rmse"] * 1.3 + 0.002)
        seg = dict(start=int(a), end=int(b), frames=int(b - a), from_value=y0, to_value=y1, delta=delta, overshoot_pct=overshoot,
                   peak_velocity_at_pct=float(np.argmax(np.abs(np.diff(y[a:b + 1]))) / max(b - a - 1, 1) * 100))
        pv = seg["peak_velocity_at_pct"]
        seg["speed_profile"] = "decelerating (ease-out)" if pv < 35 else "accelerating (ease-in)" if pv > 65 else "ease-in-out / constant"
        seg["model"] = "spring" if use_spring else "bezier"
        if fb:
            seg["bezier"] = dict(fb, named=name_bezier(fb["bezier"]))
        if fs:
            seg["spring"] = fs
        seg["rmse_progress"] = (fs if use_spring else fb)["rmse"] if (fs or fb) else None
        out.append(seg)
    return out
