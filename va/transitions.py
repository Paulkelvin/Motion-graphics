"""Stage 5: quantify every transition. Per-frame A/B blend, wipe boundary, push shift, zoom, blur, luma - and rank techniques."""
import cv2, numpy as np
from .common import adir, jdump, jload, meta, load_range
from . import signals, cuts as cutmod, fit


def _gray(f):
    return cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)


def analyse_window(vid, s, e, a_idx=None, b_idx=None, max_w=360, label=""):
    d = adir(vid)
    m = meta(vid)
    lo, hi = max(0, s - 3), min(m["frames"] - 1, e + 3)
    fr = load_range(d / "source.mp4", lo, hi, max_w)
    ai = lo if a_idx is None else a_idx
    bi = hi if b_idx is None else b_idx
    A, B = fr[ai].astype(np.float32), fr[bi].astype(np.float32)
    AB = A - B
    den = float((AB ** 2).sum()) + 1e-6
    gA, gB = _gray(fr[ai]), _gray(fr[bi])
    H, W = gA.shape
    sig = signals.compute(vid).set_index("frame")
    rows = []
    for i in range(lo, hi + 1):
        f = fr[i].astype(np.float32)
        alpha = float(np.clip(((f - B) * AB).sum() / den, -0.2, 1.2))
        recon = alpha * A + (1 - alpha) * B
        resid = float(np.sqrt(((f - recon) ** 2).mean()))
        mA = (np.abs(f - A).max(axis=2) < 14)
        mB = (np.abs(f - B).max(axis=2) < 14)
        both = float((mA | mB).mean())
        bx = float(np.where(mB.any(axis=0))[0].mean() / W) if mB.any() else None
        by = float(np.where(mB.any(axis=1))[0].mean() / H) if mB.any() else None
        g = _gray(fr[i])
        (shx, shy), resp = cv2.phaseCorrelate(gA, g)
        sg = sig.loc[i] if i in sig.index else None
        rows.append(dict(frame=i, alpha_A=alpha, blend_resid=resid, matchA=float(mA.mean()), matchB=float(mB.mean()),
                         matchA_or_B=both, shift_x_pct=float(shx / W * 100), shift_y_pct=float(shy / H * 100), shift_resp=float(resp),
                         luma=float(g.mean()), sharp=float(sg["sharp"]) if sg is not None else None,
                         flow_mag=float(sg["flow_mag"]) if sg is not None and sg["flow_mag"] == sg["flow_mag"] else None,
                         zoom=float(sg["zoom"]) if sg is not None and sg["zoom"] == sg["zoom"] else None))
    core = [r for r in rows if s <= r["frame"] <= e] or rows
    alpha = np.array([r["alpha_A"] for r in rows])
    luma = np.array([r["luma"] for r in rows])
    lumaA, lumaB = float(gA.mean()), float(gB.mean())
    sharp = np.array([r["sharp"] or 0 for r in rows])
    scores = {}
    mid = [r for r in core if 0.15 < r["alpha_A"] < 0.85]
    scores["hard cut"] = 1.0 if (e - s) <= 1 and not mid else 0.0
    if len(mid) >= 2:
        scores["dissolve / cross-fade"] = float(np.clip(1 - np.mean([r["blend_resid"] for r in mid]) / 25, 0, 1))
    dip = float(min(luma.min() - min(lumaA, lumaB), 0)); flash = float(max(luma.max() - max(lumaA, lumaB), 0))
    if dip < -25:
        scores["dip to black / dark"] = float(min(1, -dip / 80))
    if flash > 25:
        scores["flash / bloom / light leak"] = float(min(1, flash / 80))
    wipe_frames = [r for r in core if r["matchA_or_B"] > 0.9 and 0.05 < r["matchB"] < 0.95]
    if len(wipe_frames) >= 2:
        scores["wipe / hard-edged reveal"] = float(min(1, len(wipe_frames) / max(len(core), 1)))
    shifts = [abs(r["shift_x_pct"]) + abs(r["shift_y_pct"]) for r in core]
    if shifts and max(shifts) > 15 and np.mean([r["shift_resp"] for r in core]) > 0.05:
        scores["slide / push"] = float(min(1, max(shifts) / 60))
    zs = [abs(r["zoom"] or 0) for r in core]
    if zs and max(zs) > 0.03:
        scores["zoom-through / scale"] = float(min(1, max(zs) / 0.12))
    sh0 = np.median(sharp[:3]) if len(sharp) >= 3 else sharp.max()
    if sh0 > 0 and sharp.min() < 0.5 * sh0 and max([r["flow_mag"] or 0 for r in core] + [0]) > 2:
        scores["whip / motion-blur smear"] = float(min(1, (1 - sharp.min() / sh0)))
    # a blend or a hard cut already explains the frames: don't let shift/wipe/zoom detectors fire on flat colour fields
    explained = max(scores.get("hard cut", 0), scores.get("dissolve / cross-fade", 0))
    for k in ("slide / push", "wipe / hard-edged reveal", "zoom-through / scale", "whip / motion-blur smear"):
        if k in scores:
            scores[k] *= (1 - explained)
    scores = {k: v for k, v in scores.items() if v > 0.05}
    ranked = sorted(scores.items(), key=lambda kv: -kv[1])
    res = dict(label=label, window=[s, e], A_frame=ai, B_frame=bi, technique_ranked=[dict(technique=k, score=v) for k, v in ranked],
               needs_visual_review=bool(not ranked or ranked[0][1] < 0.6), per_frame=rows)
    # fit easing to blend alpha when it behaves like a dissolve
    if len(mid) >= 3:
        y = 1 - np.array([r["alpha_A"] for r in rows])
        segs = fit.analyse(y, m["fps"])
        for sg in segs:
            sg["start"] += lo; sg["end"] += lo
            for k in ("bezier", "spring"):
                if k in sg:
                    sg[k]["start_frame"] += lo
        res["blend_easing"] = segs
    return res


def run(vid, windows=None, use_soft=True, use_scenes=True):
    d = adir(vid)
    c = jload(d / "cuts.json")
    out = []
    sp = d / "scenes.json"
    if sp.exists() and use_scenes:   # busy footage: analyse a window around every detected scene change
        m = meta(vid)
        for o in jload(sp)["scene_changes"]:
            f = o["frame"]
            if o["kind"].startswith("hard"):   # one-frame jump: compare the frame before with the frame after, nothing else
                r = analyse_window(vid, f - 1, f, a_idx=f - 1, b_idx=f, label=f"hard-cut@{f}")
            else:
                a, b = max(0, f - 8), min(m["frames"] - 1, f + 8)
                r = analyse_window(vid, f - 5, f + 5, a_idx=a, b_idx=b, label=f"scene@{f}")
            r["kind"] = "scene-change"; r["detector_kind"] = o["kind"]; r["frame"] = f
            out.append(r)
        c = dict(c, hard_cuts=[])
    for k, cf in enumerate(c["hard_cuts"]):
        out.append(analyse_window(vid, cf - 1, cf, a_idx=cf - 1, b_idx=cf, label=f"hard-cut@{cf}"))
        out[-1]["kind"] = "hard"
    if use_soft:
        for sc in c["soft_candidates"]:
            r = analyse_window(vid, sc["start"] + 1, sc["end"], a_idx=max(0, sc["start"]), b_idx=sc["end"] + 0,
                               label=f"soft@{sc['start']}-{sc['end']}")
            r["kind"] = "soft-candidate"
            out.append(r)
    for w in windows or []:
        r = analyse_window(vid, w[0], w[1], label=f"manual@{w[0]}-{w[1]}")
        r["kind"] = "manual"
        out.append(r)
    for r in out:  # write a strip for the eyes
        s, e = r["window"]
        r["strip"] = cutmod.dump_frames(vid, max(0, s - 3), e + 3, step=1 if e - s < 12 else 2, width=240, cols=8)
    jdump(out, d / "transitions.json")
    return out
