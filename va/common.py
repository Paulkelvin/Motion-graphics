import json, pathlib, subprocess
import cv2
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]


def adir(vid):
    p = ROOT / "analysis" / vid
    p.mkdir(parents=True, exist_ok=True)
    return p


def sh(cmd, check=True):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"{cmd[0]} failed:\n{r.stderr[-1500:]}")
    return r


def jdump(obj, path):
    def default(o):
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        raise TypeError(type(o))
    with open(path, "w") as f:
        json.dump(obj, f, indent=1, default=default)


def jload(path):
    with open(path) as f:
        return json.load(f)


def meta(vid):
    return jload(adir(vid) / "meta.json")


def read_frames(path, max_w=None, start=0, end=None):
    """Yield (index, BGR frame) sequentially; end is inclusive."""
    cap = cv2.VideoCapture(str(path))
    i = 0
    while True:
        ok, f = cap.read()
        if not ok or (end is not None and i > end):
            break
        if i >= start:
            if max_w and f.shape[1] > max_w:
                s = max_w / f.shape[1]
                f = cv2.resize(f, (max_w, int(round(f.shape[0] * s))), interpolation=cv2.INTER_AREA)
            yield i, f
        i += 1
    cap.release()


def load_range(path, start, end, max_w=None):
    return {i: f for i, f in read_frames(path, max_w, start, end)}


def hexcolor(bgr):
    b, g, r = [int(round(float(x))) for x in bgr[:3]]
    return f"#{r:02x}{g:02x}{b:02x}"
