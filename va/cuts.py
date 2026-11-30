"""Stage 1: hard cuts, soft-transition candidates, shots, contact sheet."""
import cv2, numpy as np
from .common import adir, jdump, jload, meta, read_frames, hexcolor
from . import signals


def detect(sig, abs_thr=10.0, ratio=3.0, hist_thr=0.20):
    d = sig["diff"].fillna(0).to_numpy()
    h = sig["hist"].fillna(0).to_numpy()
    n = len(d)
    cand = []
    for i in range(1, n):
        others = np.r_[d[max(1, i - 6):i], d[i + 1:min(n, i + 7)]]
        base = float(others.max()) if len(others) else 0.0
        if d[i] >= abs_thr and d[i] >= ratio * max(base, 1.0) and h[i] >= hist_thr:
            cand.append(i)
    cuts = []
    for c in cand:  # merge neighbours, keep strongest
        if cuts and c - cuts[-1] <= 2:
            if d[c] > d[cuts[-1]]:
                cuts[-1] = c
        else:
            cuts.append(c)
    return cuts


def soft_candidates(sig, cuts, min_step=3.0, min_len=4, min_total=25.0, min_cos=0.85):
    """Sustained, directionally consistent shift of the frame's mean colour (dissolve / fade / dip). Low confidence:
    transitions.py verifies each candidate by fitting an A/B blend."""
    v = sig[["mean_b", "mean_g", "mean_r"]].to_numpy()
    n = len(v)
    dv = np.vstack([np.zeros(3), np.diff(v, axis=0)])
    mag = np.linalg.norm(dv, axis=1)
    cutset = set(cuts)
    out, i = [], 1
    while i < n:
        if mag[i] >= min_step and i not in cutset:
            j = i
            while j + 1 < n and (j + 1) not in cutset and mag[j + 1] >= min_step and \
                    float(np.dot(dv[j], dv[j + 1]) / (mag[j] * mag[j + 1] + 1e-9)) >= min_cos:
                j += 1
            L = j - i + 1
            total = float(np.linalg.norm(v[j] - v[i - 1]))
            if L >= min_len and total >= min_total:
                out.append(dict(start=i - 1, end=j, mean_colour_shift=total, luma_delta=float(sig["luma"][j] - sig["luma"][i - 1]),
                                confidence="low"))
            i = j + 1
        else:
            i += 1
    return out


def run(vid, **kw):
    d = adir(vid)
    m = meta(vid)
    sig = signals.compute(vid)
    cuts = detect(sig, **kw)
    soft = soft_candidates(sig, cuts)
    bounds = [0] + cuts + [m["frames"]]
    shots = [dict(id=k + 1, start=bounds[k], end=bounds[k + 1] - 1, frames=bounds[k + 1] - bounds[k],
                  seconds=(bounds[k + 1] - bounds[k]) / m["fps"]) for k in range(len(bounds) - 1)]
    lens = np.array([s["frames"] for s in shots])
    res = dict(fps=m["fps"], hard_cuts=cuts, soft_candidates=soft, shots=shots,
               stats=dict(n_shots=len(shots), mean_shot_frames=float(lens.mean()), median_shot_frames=float(np.median(lens)),
                          min=int(lens.min()), max=int(lens.max())))
    res["scene_shots"] = scene_shots(vid)
    jdump(res, d / "cuts.json")
    contact_sheet(vid, res["scene_shots"] if len(res["scene_shots"]) > len(shots) else shots)
    return res


def contact_sheet(vid, shots, thumb_w=180):
    d = adir(vid)
    want = {}
    for s in shots:
        for tag, fr in (("first", s["start"]), ("mid", (s["start"] + s["end"]) // 2), ("last", s["end"])):
            want.setdefault(fr, []).append((s["id"], tag))
    imgs = {}
    for i, f in read_frames(d / "source.mp4", thumb_w, 0, max(want)):
        if i in want:
            imgs[i] = f
    rows = []
    for s in shots:
        cells = []
        for fr in (s["start"], (s["start"] + s["end"]) // 2, s["end"]):
            c = imgs[fr].copy()
            cv2.putText(c, f"s{s['id']} f{fr}", (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1, cv2.LINE_AA)
            cells.append(c)
        rows.append(np.hstack(cells))
    per = 4
    sheets = []
    for k in range(0, len(rows), per):
        chunk = rows[k:k + per]
        sheets.append(np.hstack(chunk + [np.zeros_like(chunk[0])] * (per - len(chunk))))
    cv2.imwrite(str(d / "contact_sheet.jpg"), np.vstack(sheets), [cv2.IMWRITE_JPEG_QUALITY, 90])


def dump_frames(vid, start, end, step=1, width=360, cols=6):
    """Write a labelled contact strip of frames [start,end] for visual inspection."""
    d = adir(vid)
    cells = []
    for i, f in read_frames(d / "source.mp4", width, start, end):
        if (i - start) % step == 0:
            c = f.copy()
            cv2.putText(c, f"f{i}", (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2, cv2.LINE_AA)
            cells.append(c)
    rows = [np.hstack(cells[k:k + cols] + [np.zeros_like(cells[0])] * (cols - len(cells[k:k + cols])))
            for k in range(0, len(cells), cols)]
    out = d / f"frames_{start}_{end}.jpg"
    cv2.imwrite(str(out), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
    return str(out)


def thumbs(vid, w=28, h=48, force=False):
    """Small colour thumbnails of every frame (cached). Robust to grain, flicker and slow camera moves."""
    d = adir(vid)
    p = d / "thumbs.npy"
    if p.exists() and not force:
        return np.load(p)
    arr = [cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA) for _, f in read_frames(d / "source.mp4")]
    arr = np.array(arr, np.uint8)
    np.save(p, arr)
    return arr


def detect_scenes(vid, k=4, height=14.0, prominence=8.0, min_gap=6):
    """Content-change detector for busy footage (grain, flicker, slow push-ins). far(i) = how different frame i+k is from i-k;
    scene changes are prominent peaks of that signal, refined to the single biggest frame step nearby. Optional
    analysis/<id>/manual_cuts.json {"add":[frames],"remove":[frames]} merges changes confirmed or rejected by eye."""
    from scipy.signal import find_peaks
    T = thumbs(vid).astype(np.float32)
    n = len(T)
    far = np.zeros(n)
    far[k:n - k] = np.abs(T[2 * k:] - T[:n - 2 * k]).mean(axis=(1, 2, 3))
    step = np.zeros(n)
    step[1:] = np.abs(T[1:] - T[:-1]).mean(axis=(1, 2, 3))
    pk, _ = find_peaks(far, height=height, prominence=prominence, distance=min_gap)
    out = []
    for i in pk:
        lo, hi = max(1, i - k), min(n - 1, i + k)
        c = int(lo + np.argmax(step[lo:hi + 1]))
        spread = float(step[c] / max(far[i], 1e-6))
        out.append(dict(frame=c, far=float(far[i]), step=float(step[c]), spread=spread, source="detector"))
    mp = adir(vid) / "manual_cuts.json"
    if mp.exists():
        m = jload(mp)
        out = [o for o in out if not any(abs(o["frame"] - r) <= 3 for r in m.get("remove", []))]
        for f in m.get("add", []):
            if not any(abs(o["frame"] - f) <= 3 for o in out):
                out.append(dict(frame=int(f), far=float(far[min(f, n - 1)]), step=float(step[min(f, n - 1)]), spread=0.0, source="manual"))
    out.sort(key=lambda o: o["frame"])
    merged = []
    for o in out:   # refinement can land two peaks on neighbouring frames: keep the stronger, prefer a manual confirmation
        if merged and o["frame"] - merged[-1]["frame"] < min_gap:
            if o["source"] == "manual" or (merged[-1]["source"] != "manual" and o["far"] > merged[-1]["far"]):
                merged[-1] = o
            continue
        merged.append(o)
    out = merged
    for o in out:
        o["kind"] = "hard cut" if o["spread"] > 0.75 else "gradual (dissolve / zoom / blur / flash)"
    jdump(dict(params=dict(k=k, height=height, prominence=prominence), scene_changes=out), adir(vid) / "scenes.json")
    return out


def scene_shots(vid):
    m = meta(vid)
    ch = [o["frame"] for o in detect_scenes(vid)]
    b = [0] + ch + [m["frames"]]
    return [dict(id=k + 1, start=b[k], end=b[k + 1] - 1, frames=b[k + 1] - b[k], seconds=(b[k + 1] - b[k]) / m["fps"])
            for k in range(len(b) - 1)]
