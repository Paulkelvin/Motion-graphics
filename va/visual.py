"""Stage 3: palette, text (OCR), grain, vignette, letterboxing per shot."""
import cv2, numpy as np
from sklearn.cluster import KMeans
from .common import adir, jdump, jload, meta, read_frames, hexcolor

_ocr = None


def _palette(imgs, k=5):
    px = np.vstack([cv2.resize(i, (64, 64), interpolation=cv2.INTER_AREA).reshape(-1, 3) for i in imgs]).astype(np.float32)
    lab = cv2.cvtColor(px.reshape(-1, 1, 3).astype(np.uint8), cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32)
    km = KMeans(n_clusters=k, n_init=3, random_state=0).fit(lab)
    out = []
    for c in range(k):
        sel = px[km.labels_ == c]
        out.append(dict(hex=hexcolor(np.median(sel, axis=0)), coverage_pct=float(len(sel) / len(px) * 100)))
    return sorted(out, key=lambda x: -x["coverage_pct"])


def _grain(g):
    blur = cv2.GaussianBlur(g, (0, 0), 2)
    res = g.astype(np.float32) - blur.astype(np.float32)
    grad = cv2.Laplacian(blur, cv2.CV_32F)
    flat = np.abs(grad) < 1.0
    return float(res[flat].std()) if flat.sum() > 500 else None


def run(vid, ocr=True, ocr_every=4):
    global _ocr
    d = adir(vid)
    m = meta(vid)
    cj = jload(d / "cuts.json")
    shots = cj.get("scene_shots") or cj["shots"]
    frames = {}
    for i, f in read_frames(d / "source.mp4", 720):
        frames[i] = f
    res = dict(shots=[], global_palette=_palette([frames[i] for i in range(0, m["frames"], max(1, m["frames"] // 40))]))
    if ocr and _ocr is None:
        from rapidocr_onnxruntime import RapidOCR
        _ocr = RapidOCR()
    H, W = next(iter(frames.values())).shape[:2]
    for s in shots:
        idx = list(range(s["start"], s["end"] + 1))
        sample = idx[:: max(1, len(idx) // 12)]
        pal = _palette([frames[i] for i in sample])
        g = cv2.cvtColor(frames[sample[len(sample) // 2]], cv2.COLOR_BGR2GRAY)
        c = g[H // 3: 2 * H // 3, W // 3: 2 * W // 3].mean()
        corners = np.mean([g[:H // 8, :W // 8].mean(), g[:H // 8, -W // 8:].mean(), g[-H // 8:, :W // 8].mean(), g[-H // 8:, -W // 8:].mean()])
        rec = dict(shot=s["id"], start=s["start"], end=s["end"], palette=pal, mean_luma=float(g.mean()),
                   contrast_std=float(g.std()), grain_sigma=_grain(g), vignette_corner_to_centre=float(corners / max(c, 1)))
        if ocr:
            texts = {}
            for i in idx[::ocr_every]:
                r, _ = _ocr(frames[i])
                for box, txt, conf in (r or []):
                    if float(conf) < 0.6:
                        continue
                    xs = [p[0] for p in box]; ys = [p[1] for p in box]
                    t = texts.setdefault(txt, dict(text=txt, first=i, last=i, boxes=[]))
                    t["last"] = i
                    t["boxes"].append([min(xs) / W * 100, min(ys) / H * 100, (max(xs) - min(xs)) / W * 100, (max(ys) - min(ys)) / H * 100])
            rec["text"] = [dict(text=t["text"], first_seen=t["first"], last_seen=t["last"],
                                bbox_pct_median=np.median(np.array(t["boxes"]), axis=0).round(2).tolist(),
                                height_pct_of_frame=float(np.median(np.array(t["boxes"])[:, 3]))) for t in texts.values()]
        res["shots"].append(rec)
    jdump(res, d / "visual.json")
    return res
