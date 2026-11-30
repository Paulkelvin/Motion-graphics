"""Find animations that happen INSIDE a picture (insets, UI on screens, cards, objects appearing) by removing global (camera) motion
from the optical flow and tracking what still moves on its own."""
import cv2, numpy as np
from .common import adir, jdump, meta, read_frames


def find(vid, max_w=180, lag=3, res_thr=0.9, diff_thr=14, min_area=0.0012, max_area=0.42, min_frames=5):
    d = adir(vid)
    m = meta(vid)
    G = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for _, f in read_frames(d / "source.mp4", max_w)]
    n = len(G); H, W = G[0].shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    gy, gx = np.mgrid[4:H - 4:10, 4:W - 4:10]
    pts = np.column_stack([gx.ravel(), gy.ravel()]).astype(np.float32)
    per_frame = []
    for i in range(lag, n):
        fl = cv2.calcOpticalFlowFarneback(G[i - lag], G[i], None, 0.5, 3, 15, 2, 5, 1.1, 0)
        dst = pts + fl[pts[:, 1].astype(int), pts[:, 0].astype(int)]
        A, _ = cv2.estimateAffinePartial2D(pts, dst, method=cv2.RANSAC, ransacReprojThreshold=1.2)
        if A is None:
            per_frame.append([]); continue
        gxm = A[0, 0] * xx + A[0, 1] * yy + A[0, 2] - xx
        gym = A[1, 0] * xx + A[1, 1] * yy + A[1, 2] - yy
        res = np.hypot(fl[..., 0] - gxm, fl[..., 1] - gym)
        diff = np.abs(G[i].astype(np.float32) - G[i - lag].astype(np.float32))
        mask = ((res > res_thr) & (diff > diff_thr)).astype(np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
        k, lab, st, cen = cv2.connectedComponentsWithStats(mask)
        comps = []
        for c in range(1, k):
            x, y, w, h, a = st[c]
            if a / (H * W) < min_area or a / (H * W) > max_area:
                continue
            comps.append(dict(bbox=(x, y, w, h), area=a / (H * W), res=float(res[lab == c].mean())))
        per_frame.append(comps)
    # link components across frames into events
    events, active = [], []
    def iou(a, b):
        ax, ay, aw, ah = a; bx, by, bw, bh = b
        ix = max(0, min(ax + aw, bx + bw) - max(ax, bx)); iy = max(0, min(ay + ah, by + bh) - max(ay, by))
        return ix * iy / max(aw * ah + bw * bh - ix * iy, 1)
    for fi, comps in enumerate(per_frame, start=lag):
        used = set()
        for ev in active:
            best, bi = None, 0.12
            for ci, c in enumerate(comps):
                if ci in used: continue
                o = iou(ev["last_bbox"], c["bbox"])
                if o > bi: best, bi = ci, o
            if best is not None:
                c = comps[best]; used.add(best); ev["end"] = fi; ev["last_bbox"] = c["bbox"]; ev["boxes"].append(c["bbox"]); ev["areas"].append(c["area"]); ev["res"].append(c["res"]); ev["gap"] = 0
            else:
                ev["gap"] += 1
        for ci, c in enumerate(comps):
            if ci not in used:
                active.append(dict(start=fi, end=fi, last_bbox=c["bbox"], boxes=[c["bbox"]], areas=[c["area"]], res=[c["res"]], gap=0))
        for ev in [e for e in active if e["gap"] > 3]:
            events.append(ev); active.remove(ev)
    events += active
    out = []
    for e in events:
        dur = e["end"] - e["start"] + 1
        if dur < min_frames: continue
        bx = np.array(e["boxes"]); x0, y0 = bx[:, 0].min(), bx[:, 1].min(); x1, y1 = (bx[:, 0] + bx[:, 2]).max(), (bx[:, 1] + bx[:, 3]).max()
        out.append(dict(start=e["start"] - lag, end=e["end"], frames=dur, bbox_pct=[100 * x0 / W, 100 * y0 / H, 100 * (x1 - x0) / W, 100 * (y1 - y0) / H],
                        peak_area_pct=100 * max(e["areas"]), mean_residual_px=float(np.mean(e["res"]))))
    out.sort(key=lambda e: e["start"])
    for k, e in enumerate(out, 1): e["id"] = k
    jdump(dict(params=dict(lag=lag, res_thr=res_thr, diff_thr=diff_thr), events=out), d / "nested.json")
    return out
