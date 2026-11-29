"""Best-effort font identification: render Google Fonts candidates and compare shape against a cropped text image."""
import re, urllib.request, urllib.parse, hashlib
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from .common import ROOT

CACHE = ROOT / "assets" / "fonts"
CANDIDATES = ["Inter", "Montserrat", "Poppins", "Roboto", "Oswald", "Bebas Neue", "Anton", "Archivo Black", "Space Grotesk", "DM Sans",
              "Playfair Display", "Lora", "Raleway", "Work Sans", "Rubik", "Barlow", "Manrope", "Sora", "Outfit", "Syne", "Unbounded",
              "Lexend", "Plus Jakarta Sans", "Bricolage Grotesque", "Fraunces", "Abril Fatface", "Bungee", "Righteous", "League Spartan", "Urbanist"]
WEIGHTS = [400, 700, 900]


def _fetch(family, weight):
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / f"{family.replace(' ', '')}-{weight}.ttf"
    if p.exists():
        return p
    url = f"https://fonts.googleapis.com/css2?family={urllib.parse.quote(family)}:wght@{weight}"
    css = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/4.0"}), timeout=20).read().decode()
    m = re.search(r"url\((https://[^)]+\.ttf)\)", css)
    if not m:
        raise RuntimeError("no ttf url")
    p.write_bytes(urllib.request.urlopen(m.group(1), timeout=30).read())
    return p


def _norm(img):
    g = img if img.ndim == 2 else cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    g = cv2.GaussianBlur(g, (0, 0), 1)
    t = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    if t.mean() > 127:
        t = 255 - t
    ys, xs = np.where(t > 0)
    if len(xs) == 0:
        return None
    t = t[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return cv2.resize(t, (256, 64), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def identify(crop_path, text, families=None, weights=None, top=8):
    crop = _norm(cv2.imread(str(crop_path)))
    res = []
    for fam in families or CANDIDATES:
        for w in weights or WEIGHTS:
            try:
                ttf = _fetch(fam, w)
                font = ImageFont.truetype(str(ttf), 120)
            except Exception:
                continue
            im = Image.new("L", (1600, 260), 0)
            ImageDraw.Draw(im).text((20, 20), text, font=font, fill=255)
            cand = _norm(np.array(im))
            if cand is None:
                continue
            a, b = cand.ravel() - cand.mean(), crop.ravel() - crop.mean()
            score = float((a * b).sum() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))
            res.append(dict(family=fam, weight=w, score=score))
    return sorted(res, key=lambda r: -r["score"])[:top]
