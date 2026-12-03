"""Depth maps (Depth-Anything-V2-Small, local cache) for plates: python scripts/make_depth.py P11 P12 ...  reads remotion-app/public/dance/<P>.jpg, writes depth/<P>.png (0-255, near=bright)."""
import sys, numpy as np, cv2
from PIL import Image
from transformers import pipeline
pipe = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf")
for n in sys.argv[1:]:
    im = Image.open(f"remotion-app/public/dance/{n}.jpg").convert("RGB"); d = np.array(pipe(im)["depth"], dtype=np.float32)
    d = (d - d.min()) / (d.max() - d.min() + 1e-9); d = cv2.resize(d, im.size, interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(f"remotion-app/public/dance/depth/{n}.png", (np.clip(d, 0, 1) * 255).astype(np.uint8)); print(n, im.size)
