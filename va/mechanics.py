"""Stage 5b: per-frame mechanics of individual transitions (what each shape/layer/blur/tint does, frame by frame, with fitted easing)."""
import cv2, numpy as np
from .common import adir, jdump, meta, load_range
from . import fit


def _g(f):
    return cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)


_DUP = {}
DEFAULT_VID = "ref1"


def set_vid(v):
    global DEFAULT_VID
    DEFAULT_VID = v


def dup_mask(vid=None, thr=0.35):
    """True where a frame is an exact repeat of the previous one (frame diff ~ 0)."""
    vid = vid or DEFAULT_VID
    if vid not in _DUP:
        import os
        p = adir(vid) / "framediff_360.npy"
        if not p.exists():
            from .common import read_frames
            prev, out = None, []
            for _, f in read_frames(adir(vid) / "source.mp4", 360):
                g = _g(f).astype(np.float32)
                out.append(0.0 if prev is None else float(np.abs(g - prev).mean())); prev = g
            np.save(p, np.array(out))
        _DUP[vid] = np.load(p) < thr
    return _DUP[vid]


def _unique_interp(frames, y, vid=None):
    dm = dup_mask(vid)[np.asarray(frames)]
    keep = ~dm
    keep[0] = True
    if keep.sum() < 4:
        return y
    return np.interp(np.arange(len(y)), np.where(keep)[0], y[keep])


def _fit(frames, values, fps, min_delta_frac=0.04, vid=None):
    """Easing fit for a per-frame series (repeated frames removed, then resampled). Returns segments with absolute frame numbers."""
    y = np.asarray(values, float)
    if len(y) == len(frames) and np.isfinite(y).all():
        y = _unique_interp(frames, y, vid)
    if len(y) < 4 or not np.isfinite(y).all() or np.ptp(y) < 1e-9:
        return []
    segs = fit.analyse(y, fps, min_delta_frac=min_delta_frac)
    off = frames[0]
    for s in segs:
        a_, b_ = s["start"], s["end"]
        seg = y[a_:b_ + 1]
        d_ = s["to_value"] - s["from_value"]
        lm = {}
        for p_ in (0.1, 0.5, 0.9):
            prog = (seg - s["from_value"]) / d_ if abs(d_) > 1e-12 else np.zeros_like(seg)
            hit = np.where(prog >= p_)[0]
            if len(hit):
                k = int(hit[0])
                f = k if k == 0 or prog[k] == prog[k - 1] else (k - 1) + (p_ - prog[k - 1]) / (prog[k] - prog[k - 1])
                lm[f"{int(p_*100)}%"] = round(float(f) + a_ + off, 1)
        s["landmarks_frame"] = lm
        s["start"] += off
        s["end"] += off
        for k in ("bezier", "spring"):
            if k in s:
                s[k]["start_frame"] += off
    return segs


def _norm01(y):
    y = np.asarray(y, float)
    lo, hi = np.nanmin(y), np.nanmax(y)
    return (y - lo) / max(hi - lo, 1e-9)


def _res(name, frames, series, fps, fits=None, notes=None, **extra):
    fits = fits or {k: _fit(frames, v, fps) for k, v in series.items()}
    out = dict(name=name, frames=list(frames), series={k: [float(x) for x in v] for k, v in series.items()}, fits=fits, notes=notes or [])
    try:
        dm = dup_mask()[np.asarray(frames)]
        out["unique_frame_pct"] = float(100 * (1 - dm[1:].mean()))
        out["keyframes"] = {k: [(int(f), round(float(x), 3)) for f, x, d in zip(frames, v, dm) if not d or f == frames[0]] for k, v in series.items()}
    except Exception:
        pass
    out.update(extra)
    return out


# ---------------------------------------------------------------- white silhouette matte (grows from the bottom, then fades into B)
def silhouette(vid, a=139, b=165, max_w=360):
    m = meta(vid)
    fr = load_range(adir(vid) / "source.mp4", a, b, max_w)
    H, W = next(iter(fr.values())).shape[:2]
    frames = sorted(fr)
    comps = {}
    area, top, width = [], [], []
    for i in frames:
        w = (fr[i].min(axis=2) > 225).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(w)
        cand = [k for k in range(1, n) if st[k, 1] + st[k, 3] >= H - 2 and st[k, 4] > 0.004 * H * W]   # touches the bottom edge
        if cand:
            k = max(cand, key=lambda q: st[q, 4])
            mask = lab == k
            comps[i] = mask
            area.append(float(mask.mean())); top.append(1 - st[k, 1] / H)
            yy = int(H * 0.9)
            xs = np.where(mask[yy])[0]
            width.append(float((xs.max() - xs.min()) / W) if len(xs) > 3 else 0.0)
        else:
            comps[i] = np.zeros((H, W), bool); area.append(0.0); top.append(0.0); width.append(0.0)
    k_full = int(np.argmax(area))
    Mi = cv2.erode(comps[frames[k_full]].astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    L = np.array([_g(fr[i])[Mi].mean() for i in frames])
    Lb = float(np.median(L[-3:]))
    alpha = np.clip((L - Lb) / max(255 - Lb, 1), 0, 1)          # opacity of the white fill inside the silhouette
    grow = [i for i, t in zip(frames, area) if t > 0.003]
    grow_end = frames[int(np.argmax(np.array(area) >= 0.97 * max(area)))]
    fade_i = int(np.argmax(alpha < 0.97 * alpha.max())) if (alpha < 0.97 * alpha.max()).any() else None
    ser = dict(silhouette_height_frac=top, silhouette_area_frac=area, silhouette_width_at_90pct=width, white_fill_alpha=alpha)
    fits = {"silhouette_height_frac": _fit([f for f in frames if f <= grow_end], top[:frames.index(grow_end) + 1], m["fps"]),
            "silhouette_area_frac": _fit([f for f in frames if f <= grow_end], area[:frames.index(grow_end) + 1], m["fps"]),
            "white_fill_alpha": _fit([f for f in frames if f >= frames[k_full]], list(alpha[k_full:]), m["fps"])}
    return _res("silhouette matte: grows from bottom, then white fades into the next scene", frames, ser, m["fps"], fits=fits,
                notes=[f"silhouette first visible f{grow[0] if grow else None}; fully grown f{grow_end} (area {max(area):.2f} of frame)",
                       f"white fill starts fading f{frames[fade_i] if fade_i is not None else None}",
                       "growth = largest white blob touching the bottom edge (white text excluded); fade = opacity of the white fill inside that silhouette"])


# ---------------------------------------------------------------- circular reveal from the top (iris / disc)
def _ransac_circle(P, iters=250, tol=2.5, seed=0):
    rng = np.random.default_rng(seed)
    best, bi = None, 0
    for _ in range(iters):
        q = P[rng.choice(len(P), 3, replace=False)]
        A = np.c_[2 * q[:, 0], 2 * q[:, 1], np.ones(3)]
        try:
            sol = np.linalg.solve(A, (q ** 2).sum(axis=1))
        except np.linalg.LinAlgError:
            continue
        cx, cy = sol[0], sol[1]
        r2 = sol[2] + cx ** 2 + cy ** 2
        if r2 <= 0:
            continue
        r = np.sqrt(r2)
        inl = np.abs(np.hypot(P[:, 0] - cx, P[:, 1] - cy) - r) < tol
        if inl.sum() > bi:
            best, bi = (cx, cy, r, inl), int(inl.sum())
    if best is None:
        return None
    cx, cy, r, inl = best
    Q = P[inl]
    A = np.c_[2 * Q[:, 0], 2 * Q[:, 1], np.ones(len(Q))]
    sol, *_ = np.linalg.lstsq(A, (Q ** 2).sum(axis=1), rcond=None)
    cx, cy = sol[0], sol[1]
    return cx, cy, float(np.sqrt(max(sol[2] + cx ** 2 + cy ** 2, 0))), int(inl.sum())


def circle_reveal(vid, a, b, a_ref, thr=28, max_w=360, tag="iris"):
    m = meta(vid)
    fr = load_range(adir(vid) / "source.mp4", min(a, a_ref), b, max_w)
    H, W = fr[a].shape[:2]
    A = cv2.GaussianBlur(fr[a_ref], (0, 0), 2).astype(np.float32)
    frames = list(range(a, b + 1))
    R, CX, CY, edge_c, area = [], [], [], [], []
    for i in frames:
        f = cv2.GaussianBlur(fr[i], (0, 0), 2).astype(np.float32)
        mask = (np.abs(f - A).max(axis=2) > thr)
        mask = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).astype(bool)
        run = np.array([np.argmin(mask[:, x]) if not mask[:, x].all() else H for x in range(W)], float)   # consecutive new pixels from the top
        run[~mask[0, :]] = 0
        area.append(float(mask.mean()))
        edge_c.append(float(np.median(run[int(.35 * W):int(.65 * W)])) / H)
        P = np.array([(x, run[x]) for x in range(0, W, 2) if 3 < run[x] < H - 3], float)
        c = _ransac_circle(P) if len(P) >= 12 else None
        if c and c[3] >= 10:
            R.append(c[2] / W); CX.append(c[0] / W); CY.append(c[1] / H)
        else:
            R.append(np.nan); CX.append(np.nan); CY.append(np.nan)
    nn = lambda v: [None if np.isnan(x) else float(x) for x in v]
    return _res(f"{tag}: circular reveal from the top", frames, dict(new_content_area_frac=area, edge_y_at_centre_frac=edge_c), m["fps"],
                circle_radius_frac_of_width=nn(R), circle_centre_x_frac=nn(CX), circle_centre_y_frac=nn(CY),
                notes=["new content = pixels that differ from the outgoing scene, connected to the top edge; edge = per-column run from the top",
                       "circle fitted to the edge points with RANSAC; where the incoming scene shares pixels with the outgoing one (same person) those columns are skipped"])


# ---------------------------------------------------------------- vertical push: both scenes move up as one strip
def vertical_push(vid, a, b, max_w=180, tag="push-up", min_step=14.0, seed_min=0.75, max_step=0.17):
    """Follow the horizontal seam between the outgoing (above) and incoming (below) scene and measure how each side moves.
    seam_y: 1 = just below the frame, 0 = at the top. dy_above/dy_below: median vertical flow of the scene above / below the seam
    (fraction of frame height per frame, negative = moving up). Equal values = one strip moving as a unit."""
    m = meta(vid)
    fr = load_range(adir(vid) / "source.mp4", a - 1, b, max_w)
    H, W = fr[a].shape[:2]
    frames = list(range(a, b + 1))
    seam, step_mag, dya, dyb = [], [], [], []
    prev_seam = None
    for i in frames:
        im = cv2.GaussianBlur(fr[i], (0, 0), 1.0).astype(np.float32)
        cs = im.cumsum(axis=0)
        k = max(4, H // 24)
        best, bv = None, 0.0
        lo = int(.01 * H); hi = int(.995 * H)
        for r in range(lo + k, hi - k + 1):
            up = (cs[r] - cs[r - k]) / k
            dn = (cs[min(r + k, H - 1)] - cs[r]) / max(min(k, H - 1 - r), 1)
            v = float(np.abs(up - dn).mean())
            if prev_seam is not None and (r > prev_seam + int(.03 * H) or r < prev_seam - int(max_step * H)):   # a push only moves up, at a bounded speed
                continue
            if prev_seam is None and r < seed_min * H:                     # the seam must first enter from the bottom
                continue
            if v > bv:
                best, bv = r, v
        if best is not None and bv >= min_step:
            seam.append(best / H); prev_seam = best
        else:
            seam.append(np.nan)
        step_mag.append(bv)
        g0, g1 = _g(fr[i - 1]), _g(fr[i])
        fl = cv2.calcOpticalFlowFarneback(g0, g1, None, 0.5, 3, 21, 2, 5, 1.1, 0)[..., 1] / H
        if not np.isnan(seam[-1]):
            r = int(seam[-1] * H)
            dya.append(float(np.median(fl[:max(r - int(.05 * H), 3)])) if r > int(.12 * H) else np.nan)
            dyb.append(float(np.median(fl[min(r + int(.05 * H), H - 3):])) if r < int(.88 * H) else np.nan)
        else:
            dya.append(np.nan); dyb.append(np.nan)
    sm = np.array(seam)
    first = int(np.argmax(~np.isnan(sm))) if (~np.isnan(sm)).any() else 0
    filled = sm.copy()
    filled[:first] = 1.0                                 # not entered yet = below the frame
    filled[np.isnan(filled)] = 0.0                       # seam gone = scrolled off the top
    return _res(f"{tag}: seam between outgoing and incoming scene", frames,
                dict(seam_y_frac=filled, seam_strength=step_mag), m["fps"],
                dy_above_frac_per_frame=[None if np.isnan(x) else float(x) for x in dya],
                dy_below_frac_per_frame=[None if np.isnan(x) else float(x) for x in dyb],
                notes=[f"seam first seen f{frames[first]}", "seam_y 1 = below the frame, 0 = settled at the top (value 0 after the seam has left the frame)"])


# ---------------------------------------------------------------- global colour / blur / zoom curves around a transition
def look_curves(vid, a, b, tag="look", max_w=240):
    m = meta(vid)
    sig = __import__("pandas").read_csv(adir(vid) / "signals.csv").set_index("frame")
    fr = load_range(adir(vid) / "source.mp4", a, b, max_w)
    frames = list(range(a, b + 1))
    red, sat, luma, sharp, zoom, flow = [], [], [], [], [], []
    for i in frames:
        f = fr[i].astype(np.float32)
        bgr = f.reshape(-1, 3).mean(axis=0)
        red.append(float(bgr[2] - 0.5 * (bgr[0] + bgr[1])))
        sat.append(float(cv2.cvtColor(fr[i], cv2.COLOR_BGR2HSV)[..., 1].mean()))
        luma.append(float(_g(fr[i]).mean()))
        sharp.append(float(sig.loc[i, "sharp"]))
        zoom.append(float(sig.loc[i, "zoom"]) if sig.loc[i, "zoom"] == sig.loc[i, "zoom"] else 0.0)
        flow.append(float(sig.loc[i, "flow_mag"]) if sig.loc[i, "flow_mag"] == sig.loc[i, "flow_mag"] else 0.0)
    scale = np.cumprod(1 + np.array(zoom))
    return _res(f"{tag}: red tint, saturation, brightness, blur and zoom per frame", frames,
                dict(red_tint=red, saturation=sat, luma=luma, sharpness=sharp, zoom_per_frame=zoom, cumulative_scale=scale, motion_pct_width=flow),
                m["fps"], fits={k: _fit(frames, v, m["fps"]) for k, v in dict(red_tint=red, saturation=sat, sharpness=sharp, cumulative_scale=scale).items()})


# ---------------------------------------------------------------- bright blob (bloom / flash / glow) radius and brightness
def bloom(vid, a, b, region=(0.0, 0.0, 1.0, 0.45), max_w=360):
    m = meta(vid)
    fr = load_range(adir(vid) / "source.mp4", a, b, max_w)
    H, W = fr[a].shape[:2]
    x0, y0, x1, y1 = [int(v) for v in (region[0] * W, region[1] * H, region[2] * W, region[3] * H)]
    frames = list(range(a, b + 1))
    rad, cx, cy, peak, orange = [], [], [], [], []
    for i in frames:
        roi = fr[i][y0:y1, x0:x1].astype(np.int16)
        hsv = cv2.cvtColor(fr[i][y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
        mask = ((hsv[..., 1] > 90) & (hsv[..., 2] > 110) & (hsv[..., 0] < 22)).astype(np.uint8)   # orange glow
        n = mask.sum()
        orange.append(n / mask.size)
        if n > 30:
            ys, xs = np.where(mask)
            cx.append((xs.mean() + x0) / W); cy.append((ys.mean() + y0) / H); rad.append(np.sqrt(n / np.pi) / W)
        else:
            cx.append(np.nan); cy.append(np.nan); rad.append(0.0)
        peak.append(float(_g(fr[i][y0:y1, x0:x1]).max()))
    return _res("bloom: orange glow radius and position per frame", frames,
                dict(glow_radius_frac_of_width=rad, glow_area_frac_of_region=orange, peak_brightness=peak), m["fps"],
                glow_centre_x=[None if np.isnan(v) else float(v) for v in cx], glow_centre_y=[None if np.isnan(v) else float(v) for v in cy])


# ---------------------------------------------------------------- bright rectangle sliding in (card), by left edge
def sliding_card(vid, a, b, region=(0.55, 0.0, 1.0, 0.5), luma_thr=150, max_w=360):
    m = meta(vid)
    fr = load_range(adir(vid) / "source.mp4", a, b, max_w)
    H, W = fr[a].shape[:2]
    x0, y0, x1, y1 = [int(v) for v in (region[0] * W, region[1] * H, region[2] * W, region[3] * H)]
    frames = list(range(a, b + 1))
    left, top, wid, vis = [], [], [], []
    for i in frames:
        g = _g(fr[i])[y0:y1, x0:x1]
        mask = (g > luma_thr).astype(np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(mask)
        if n > 1:
            k = 1 + int(np.argmax(st[1:, 4]))
            x, y, w, h, ar = st[k]
            if ar > 40:
                left.append((x + x0) / W); top.append((y + y0) / H); wid.append(w / W); vis.append(1); continue
        left.append(np.nan); top.append(np.nan); wid.append(0.0); vis.append(0)
    L = np.array(left)
    Lf = np.where(np.isnan(L), np.nanmax(L), L)
    return _res("card: left edge of the bright card per frame", frames, dict(left_edge_x_frac=Lf, visible_width_frac=wid), m["fps"],
                notes=["left edge x: 1.0 = right edge of frame (card still off-screen), decreasing = sliding in; width = visible part"])


# ---------------------------------------------------------------- how much of a red hand-drawn stroke exists (draw-on / trim path)
def stroke_draw(vid, a, b, max_w=360):
    m = meta(vid)
    fr = load_range(adir(vid) / "source.mp4", a, b, max_w)
    frames = list(range(a, b + 1))
    n = []
    for i in frames:
        hsv = cv2.cvtColor(fr[i], cv2.COLOR_BGR2HSV)
        red = (((hsv[..., 0] < 8) | (hsv[..., 0] > 172)) & (hsv[..., 1] > 120) & (hsv[..., 2] > 100))
        n.append(float(red.sum()))
    p = _norm01(n)
    return _res("stroke: drawn length of the red circle (0 = nothing, 1 = closed)", frames, dict(draw_progress=p, red_pixels=n), m["fps"])


# ---------------------------------------------------------------- blend progress of one picture into another over a region (page curl, screen morph)
def region_morph(vid, a, b, b_ref, region=(0.0, 0.1, 1.0, 0.7), max_w=360, tag="morph"):
    m = meta(vid)
    fr = load_range(adir(vid) / "source.mp4", a, max(b, b_ref), max_w)
    H, W = fr[a].shape[:2]
    x0, y0, x1, y1 = [int(v) for v in (region[0] * W, region[1] * H, region[2] * W, region[3] * H)]
    ref = fr[b_ref][y0:y1, x0:x1].astype(np.float32)
    frames = list(range(a, b + 1))
    d = np.array([np.abs(fr[i][y0:y1, x0:x1].astype(np.float32) - ref).mean() for i in frames])
    prog = 1 - d / max(d[0], 1e-6)
    return _res(f"{tag}: how close the region is to the final picture (0 = start, 1 = done)", frames, dict(progress_to_final=np.clip(prog, 0, 1)), m["fps"])


# ---------------------------------------------------------------- horizontal / vertical camera whip across one canvas
def whip(vid, a, b, max_w=360, tag="whip"):
    m = meta(vid)
    fr = load_range(adir(vid) / "source.mp4", a, b, max_w)
    H, W = fr[a].shape[:2]
    frames = list(range(a, b + 1))
    dx, dy, zm = [0.0], [0.0], [0.0]
    for i in frames[1:]:
        p, c = _g(fr[i - 1]), _g(fr[i])
        (sx, sy), resp = cv2.phaseCorrelate(p.astype(np.float32), c.astype(np.float32))
        dx.append(sx / W); dy.append(sy / H)
        fl = cv2.calcOpticalFlowFarneback(p, c, None, 0.5, 2, 21, 2, 5, 1.1, 0)
        xs, ys = np.meshgrid(np.arange(W) - W / 2, np.arange(H) - H / 2)
        zm.append(float((fl[..., 0] * xs + fl[..., 1] * ys).sum() / (xs ** 2 + ys ** 2).sum()))
    sharp = [float(cv2.Laplacian(_g(fr[i]), cv2.CV_64F).var()) for i in frames]
    px, py = np.cumsum(dx), np.cumsum(dy)
    return _res(f"{tag}: camera pan/zoom and blur per frame", frames,
                dict(pan_x_frac_per_frame=dx, pan_y_frac_per_frame=dy, cumulative_pan_x=px, cumulative_pan_y=py,
                     zoom_per_frame=zm, cumulative_scale=np.cumprod(1 + np.array(zm)), sharpness=sharp), m["fps"])


# ---------------------------------------------------------------- object (TV) rising: position of a template taken from its resting frame
def rising_object(vid, a, b, rest, box, max_w=360, tag="rise"):
    """box = (x0,y0,x1,y1) fractions of the object at rest frame `rest`; returns its y offset (fraction of height) per frame."""
    m = meta(vid)
    fr = load_range(adir(vid) / "source.mp4", a, max(b, rest), max_w)
    H, W = fr[a].shape[:2]
    x0, y0, x1, y1 = [int(v) for v in (box[0] * W, box[1] * H, box[2] * W, box[3] * H)]
    tpl = _g(fr[rest])[y0:y1, x0:x1]
    frames = list(range(a, b + 1))
    ys, sc = [], []
    for i in frames:
        g = _g(fr[i])
        best = (-1, 0, 1.0)
        for s in (0.9, 0.95, 1.0, 1.05, 1.1):
            t = cv2.resize(tpl, None, fx=s, fy=s)
            if t.shape[0] > g.shape[0] or t.shape[1] > g.shape[1]:
                continue
            r = cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED)
            _, mv, _, ml = cv2.minMaxLoc(r)
            if mv > best[0]:
                best = (mv, ml[1], s)
        ys.append((best[1] - y0) / H if best[0] > 0.35 else np.nan)
        sc.append(best[2] if best[0] > 0.35 else np.nan)
    y = np.array(ys)
    return _res(f"{tag}: vertical offset of the object vs its resting position", frames, dict(y_offset_frac=np.where(np.isnan(y), np.nanmax(y), y)), m["fps"],
                scale_estimate=[None if np.isnan(v) else float(v) for v in sc],
                notes=["offset 0 = at rest; positive = lower in the frame; frames where the template can't be found hold the last good value"])
