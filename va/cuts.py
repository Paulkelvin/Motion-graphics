"""Stage 1: hard cuts, soft-transition candidates, shots, contact sheet."""
import cv2, numpy as np
from .common import adir, jdump, meta, read_frames, hexcolor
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
    jdump(res, d / "cuts.json")
    contact_sheet(vid, shots)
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
