"""Per-frame metrics for EVERY frame of a video from a start frame: content change, histogram change, luma/sat, global motion (pan x/y, zoom), residual, edge density. Writes <out>.npz and <out>.csv"""
import sys, cv2, numpy as np, pandas as pd, time
src, out, start = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 0
cap = cv2.VideoCapture(src); N = int(cap.get(7)); cap.set(1, start)
W, H = 214, 120; ys, xs = np.mgrid[0:H, 0:W].astype(np.float32); X = (xs - W / 2).ravel(); Y = (ys - H / 2).ravel(); n = X.size
A = np.zeros((2 * n, 4), np.float32); A[:n, 0] = 1; A[:n, 2] = X; A[:n, 3] = -Y; A[n:, 1] = 1; A[n:, 2] = Y; A[n:, 3] = X
sel = slice(None, None, 4); pinv = np.linalg.pinv(np.vstack([A[:n][sel], A[n:][sel]]))
prev = None; prevc = None; prevh = None; rows = []; t0 = time.time(); f = start
while True:
    ok, im = cap.read()
    if not ok: break
    c = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA); g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY); hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
    h = cv2.calcHist([hsv], [0, 1], None, [16, 8], [0, 180, 0, 256]); h = h / h.sum()
    r = dict(f=f, t=f / 30, luma=float(g.mean()), sat=float(hsv[..., 1].mean()), edge=float((np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1))).mean()))
    if prev is not None:
        r["diff"] = float(np.abs(g.astype(np.float32) - prev.astype(np.float32)).mean())
        r["hist"] = float(0.5 * np.abs(h - prevh).sum())
        fl = cv2.calcOpticalFlowFarneback(prev, g, None, 0.5, 3, 15, 3, 5, 1.2, 0); u = fl[..., 0].ravel(); v = fl[..., 1].ravel()
        a, b, s, ro = pinv @ np.concatenate([u[sel], v[sel]]); mu = A @ np.array([a, b, s, ro], np.float32)
        r.update(panx=float(a) / W * 3000, pany=float(b) / H * 3000, zoom=float(s) * 3000, resid=float(np.hypot(u - mu[:n], v - mu[n:]).mean()))
    else: r.update(diff=0, hist=0, panx=0, pany=0, zoom=0, resid=0)
    rows.append(r); prev = g; prevh = h; f += 1
    if (f - start) % 3000 == 0: print(f, round(time.time() - t0), "s", flush=True)
df = pd.DataFrame(rows); df.to_csv(out + ".csv", index=False, float_format="%.4f"); print("frames", len(df), "from", start, "to", f - 1)
