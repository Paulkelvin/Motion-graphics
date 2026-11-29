"""Stage 4: find where things move (activity map), track curated elements, fit easing, detect stagger."""
import cv2, numpy as np
from .common import adir, jdump, jload, meta, read_frames, hexcolor
from . import fit


# ---------- discovery: where is motion happening? ----------
def activity(vid, grid=(10, 18), thr=1.5, max_w=180):
    d = adir(vid)
    m = meta(vid)
    gx, gy = grid
    prev, E = None, []
    for i, f in read_frames(d / "source.mp4", max_w):
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
        if prev is not None:
            df = np.abs(g - prev)
            h, w = df.shape
            cell = df[: h // gy * gy, : w // gx * gx].reshape(gy, h // gy, gx, w // gx).mean(axis=(1, 3))
            E.append(cell)
        else:
            E.append(np.zeros((gy, gx), np.float32))
        prev = g
    E = np.array(E)  # frames x gy x gx
    tot = (E > thr).sum(axis=0)
    mask = (tot > 0).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    regions = []
    for k in range(1, n):
        cells = lab == k
        series = (E[:, cells] > thr).any(axis=1)
        idx = np.where(series)[0]
        runs, s = [], None
        for fi in range(len(series)):
            if series[fi] and s is None:
                s = fi
            if (not series[fi] or fi == len(series) - 1) and s is not None:
                runs.append([s, fi if series[fi] else fi - 1]); s = None
        x, y, w, h, _a = stats[k]
        regions.append(dict(id=k, bbox_pct=[100 * x / gx, 100 * y / gy, 100 * w / gx, 100 * h / gy],
                            bbox_px=[int(m["width"] * x / gx), int(m["height"] * y / gy), int(m["width"] * w / gx), int(m["height"] * h / gy)],
                            active_runs=runs, first_frame=int(idx.min()) if len(idx) else None))
    energy = E.mean(axis=(1, 2))
    jdump(dict(grid=grid, regions=regions, energy_per_frame=energy), d / "activity.json")
    return regions


# ---------- tracking of curated elements ----------
def _components(mask, join):
    if join > 1:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (join, join))
        j = cv2.dilate(mask, k)
    else:
        j = mask
    n, lab, stats, cent = cv2.connectedComponentsWithStats(j, connectivity=8)
    return n, lab, stats


def track_element(vid, el, max_w=540, thr=14):
    d = adir(vid)
    m = meta(vid)
    W, H = m["width"], m["height"]
    s = min(1.0, max_w / W)
    a, b = el["frames"]
    roi = [v * s for v in el["roi"]]
    frames = {i: f for i, f in read_frames(d / "source.mp4", max_w, 0, b)}
    bg = frames[el.get("bgFrame", a)].astype(np.int16)
    join = max(1, int(0.25 * min(roi[2], roi[3]))) if el.get("kind") == "text" else 1
    prev_box, rows, speed, prev_c = None, [], 0.0, None
    for i in range(a, b + 1):
        f = frames[i]
        diff = np.abs(f.astype(np.int16) - bg).max(axis=2)
        rx, ry, rw, rh = prev_box if prev_box else tuple(roi)
        pad = (max(0.35 * max(rw, rh), 16) + 1.5 * speed) if prev_box else max(0.15 * max(rw, rh), 8)
        win = (rx - pad, ry - pad, rx + rw + pad, ry + rh + pad)
        x0, y0, x1, y1 = [int(max(0, v)) for v in win]
        region = diff[y0:max(y1, y0 + 1), x0:max(x1, x0 + 1)]
        dmax = float(np.percentile(region, 99.5)) if region.size else 0.0
        if dmax < thr * 0.6:                       # nothing above the noise floor near the element
            rows.append(dict(frame=i, visible=False)); continue
        t_i = max(6.0, 0.3 * dmax)                 # relative threshold: a half-faded element keeps its full shape
        mask = cv2.morphologyEx((diff > t_i).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        n, lab, stats = _components(mask, join)
        best, bs = None, 0
        for k in range(1, n):
            x, y, w, h, area = stats[k]
            if x + w < win[0] or x > win[2] or y + h < win[1] or y > win[3] or area < 3:
                continue
            ix = max(0, min(x + w, rx + rw) - max(x, rx)); iy = max(0, min(y + h, ry + rh) - max(y, ry))
            score = ix * iy + 1.0 / (1 + np.hypot(x + w / 2 - rx - rw / 2, y + h / 2 - ry - rh / 2))
            if score > bs:
                best, bs = k, score
        if best is None:
            rows.append(dict(frame=i, visible=False))
            continue
        comp = ((lab == best) & (mask > 0)) if join > 1 else (lab == best)
        ys, xs = np.where(comp)
        if len(xs) < 3:
            rows.append(dict(frame=i, visible=False))
            continue
        (cx, cy), (w1, h1), _ang = cv2.minAreaRect(np.column_stack([xs, ys]).astype(np.float32))
        mo = cv2.moments(comp.astype(np.uint8), binaryImage=True)
        m00 = max(mo["m00"], 1e-6)
        u20, u02, u11 = mo["mu20"] / m00, mo["mu02"] / m00, mo["mu11"] / m00
        tmp = np.sqrt(((u20 - u02) / 2) ** 2 + u11 ** 2)
        l1, l2 = (u20 + u02) / 2 + tmp, (u20 + u02) / 2 - tmp
        elong = float(l1 / max(l2, 1e-6))
        theta = 0.5 * np.arctan2(2 * u11, u20 - u02)
        rows.append(dict(frame=i, visible=True, cx=cx / s, cy=cy / s, w=max(w1, h1) / s, h=min(w1, h1) / s, elong=elong, theta=theta,
                         contrast=float(np.percentile(diff[comp], 90)), color=hexcolor(f[comp].mean(axis=0)),
                         bbox=(int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1))))
        prev_box = rows[-1]["bbox"]
        c_now = (cx, cy)
        speed = float(np.hypot(c_now[0] - prev_c[0], c_now[1] - prev_c[1])) if prev_c else 0.0
        prev_c = c_now
        rows[-1]["clipped"] = bool(xs.min() <= 1 or ys.min() <= 1 or xs.max() >= f.shape[1] - 2 or ys.max() >= f.shape[0] - 2)
    vis = [r for r in rows if r["visible"]]
    if not vis:
        raise RuntimeError(f"element {el['id']}: never found (check roi/bgFrame)")
    unclipped = [r for r in vis if not r["clipped"]] or vis
    sizes = np.array([r["w"] * r["h"] for r in unclipped])
    cnt = [(np.abs(sizes - v) < 0.03 * v).sum() for v in sizes]
    modal = sizes[int(np.argmax(cnt))]
    rest = np.where(np.abs(sizes - modal) < 0.03 * modal)[0]
    ref_w = float(np.median([unclipped[k]["w"] for k in rest])); ref_h = float(np.median([unclipped[k]["h"] for k in rest]))
    cmax = max(r["contrast"] for r in vis) or 1.0
    can_rot = float(np.median([r["elong"] for r in vis])) > 1.4
    th = np.unwrap(np.array([r["theta"] for r in vis]) * 2) / 2 if can_rot else np.zeros(len(vis))
    thmap = {r["frame"]: float(np.rad2deg(th[k])) for k, r in enumerate(vis)}
    base = next((r for r in vis if abs(r["w"] * r["h"] - modal) < 0.05 * modal), vis[0])
    th0 = thmap[base["frame"]]
    series = dict(cx=[], cy=[], scale=[], opacity=[], rotation=[])
    last = (vis[0]["cx"], vis[0]["cy"], 0.0)
    fb = vis[0]["bbox"]
    first_scale = float(np.mean([vis[0]["w"] / ref_w, vis[0]["h"] / max(ref_h, 1e-6)]))
    pre_scale = first_scale if first_scale > 0.6 else 0.0   # appeared by fading, not by growing
    seen = False
    for r in rows:
        if r["visible"]:
            seen = True
            last = (r["cx"], r["cy"], thmap[r["frame"]] - th0)
            series["cx"].append(r["cx"]); series["cy"].append(r["cy"])
            series["scale"].append(float(np.mean([r["w"] / ref_w, r["h"] / max(ref_h, 1e-6)])))
            series["opacity"].append(min(1.0, r["contrast"] / cmax))
            series["rotation"].append(last[2])
        else:
            fi = r["frame"]
            if seen:  # vanished after being seen (exit): hold position, scale/opacity 0
                series["scale"].append(0.0); series["opacity"].append(0.0)
            else:     # not yet detected: measure real contrast inside the first-seen box so fades stay continuous
                x0, y0, w0, h0 = fb
                dd = np.abs(frames[fi].astype(np.int16) - bg).max(axis=2)[y0:y0 + h0, x0:x0 + w0]
                series["scale"].append(pre_scale); series["opacity"].append(min(1.0, float(np.percentile(dd, 90)) / cmax))
            series["cx"].append(last[0]); series["cy"].append(last[1]); series["rotation"].append(last[2])
    out = dict(id=el["id"], kind=el.get("kind", "rect"), start_frame=a, end_frame=b, ref_size=[ref_w, ref_h],
               color=unclipped[rest[-1]]["color"], first_visible=vis[0]["frame"], rotation_measurable=can_rot, clipped_frames=[r['frame'] for r in vis if r['clipped']], series=series)
    (d / "tracks").mkdir(exist_ok=True)
    jdump(out, d / "tracks" / f"{el['id']}.json")
    return out


PROPS = {"cx": ("x", 1.0), "cy": ("y", 1.0), "scale": ("scale", 1.0), "opacity": ("opacity", 1.0), "rotation": ("rotation", 1.0)}


def run(vid, elements_path=None, **kw):
    d = adir(vid)
    m = meta(vid)
    spec = jload(elements_path or d / "elements.json")
    res, events = [], []
    for el in spec["elements"]:
        tr = track_element(vid, el, **kw)
        rec = dict(id=el["id"], kind=tr["kind"], ref_size=tr["ref_size"], color=tr["color"], first_visible=tr["first_visible"], props={})
        for prop, arr in tr["series"].items():
            y = np.array(arr, float)
            rng = {"cx": m["width"], "cy": m["height"], "scale": 1.0, "opacity": 1.0, "rotation": 90.0}[prop]
            clipped = [f - tr["start_frame"] for f in tr["clipped_frames"] if f > tr["first_visible"]]
            note = None
            if clipped:  # element leaves the frame: the rest of the curve is unobservable
                y = y[:min(clipped)]
                note = f"truncated at frame {tr['start_frame'] + min(clipped)}: element touches/leaves the frame edge; fit is a partial curve"
            if np.ptp(y) < (0.004 if prop in ("cx", "cy") else 0.05 if prop in ("scale", "opacity") else 0.03) * rng:
                rec["props"][prop] = dict(static=True, value=float(np.median(y)))
                continue
            segs = fit.analyse(y, m["fps"], min_delta_frac=0.05)
            if note and len(y) > 3:
                v = np.diff(y)
                rec.setdefault("notes", []).append(dict(prop=prop, note=note, exit_speed_per_frame=float(v[-1])))
                segs = [dict(sg, partial=True) for sg in segs]
            for sg in segs:
                off = tr["start_frame"]
                sg["start"] += off; sg["end"] += off
                for k in ("bezier", "spring"):
                    if k in sg:
                        sg[k]["start_frame"] += off
                events.append(dict(kind="motion-start", element=el["id"], prop=prop, frame=sg["start"]))
            rec["props"][prop] = dict(static=False, initial=float(y[0]), segments=segs)
        res.append(rec)
    # stagger: elements doing the same kind of move with starts close together (<= 8 frames apart)
    stag = []
    for prop in PROPS:
        grp = sorted(((r["id"], r["props"][prop]["segments"][0]) for r in res
                      if not r["props"].get(prop, {"static": True})["static"] and r["props"][prop]["segments"]),
                     key=lambda g: g[1]["start"])
        run = []
        for g in grp + [None]:
            if g is not None and (not run or g[1]["start"] - run[-1][1]["start"] <= 8):
                run.append(g); continue
            if len(run) >= 3:
                starts = [x[1]["start"] for x in run]
                steps = np.diff(starts)
                stag.append(dict(prop=prop, elements=[x[0] for x in run], start_frames=starts, steps=steps.tolist(),
                                 median_step=float(np.median(steps)), consistent=bool(np.ptp(steps) <= 1)))
            run = [g] if g is not None else []
    out = dict(elements=res, stagger=stag)
    jdump(out, d / "motion.json")
    jdump(events, d / "motion_events.json")
    return out
