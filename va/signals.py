"""Per-frame signals shared by cut detection, transition analysis and camera-motion estimates."""
import cv2, numpy as np, pandas as pd
from .common import adir, read_frames


def compute(vid, max_w=240, force=False):
    d = adir(vid)
    out = d / "signals.csv"
    if out.exists() and not force:
        return pd.read_csv(out)
    rows, prev, grid = [], None, None
    for i, f in read_frames(d / "source.mp4", max_w):
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1], None, [16, 8], [0, 180, 0, 256])
        hist /= max(float(hist.sum()), 1.0)
        mb, mg, mr = (float(x) for x in f.reshape(-1, 3).mean(axis=0))
        r = dict(frame=i, mean_b=mb, mean_g=mg, mean_r=mr, luma=float(g.mean()), sat=float(hsv[..., 1].mean()),
                 sharp=float(cv2.Laplacian(g, cv2.CV_64F).var()))
        if prev is not None:
            pg, ph = prev
            r["diff"] = float(np.abs(g.astype(np.float32) - pg.astype(np.float32)).mean())
            r["hist"] = float(cv2.compareHist(ph, hist, cv2.HISTCMP_BHATTACHARYYA))
            fl = cv2.calcOpticalFlowFarneback(pg, g, None, 0.5, 2, 15, 2, 5, 1.1, 0)
            if grid is None:
                hh, ww = g.shape
                xs, ys = np.meshgrid(np.arange(ww) - ww / 2, np.arange(hh) - hh / 2)
                grid = (xs, ys, float((xs ** 2 + ys ** 2).sum()), ww)
            xs, ys, den, ww = grid
            r["flow_mag"] = float(np.hypot(fl[..., 0], fl[..., 1]).mean() / ww * 100)  # % of width per frame
            r["flow_dx"] = float(fl[..., 0].mean() / ww * 100)
            r["flow_dy"] = float(fl[..., 1].mean() / ww * 100)
            r["zoom"] = float((fl[..., 0] * xs + fl[..., 1] * ys).sum() / den)  # d(scale)/frame, ~0.02 = 2%/frame
        rows.append(r)
        prev = (g, hist)
    df = pd.DataFrame(rows)
    df.to_csv(out, index=False)
    return df
