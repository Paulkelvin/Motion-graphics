"""Build remotion-app/public/kit-spec.json from the measured mechanics of ref1 (per-frame series replayed by the kit)."""
import json, sys
sys.path.insert(0, ".")
from va.common import adir
M = json.load(open(adir("ref1") / "mechanics.json"))
def ser(job, name, lo=None, hi=None):
    r = M[job]; fr = r["frames"]; v = r["series"][name]
    sel = [(f, x) for f, x in zip(fr, v) if (lo is None or f >= lo) and (hi is None or f <= hi)]
    return [x for _, x in sel], sel[0][0]
def norm(v):
    lo, hi = min(v), max(v); return [(x - lo) / max(hi - lo, 1e-9) for x in v]
spec = {}
h, r0 = ser("T4_silhouette", "silhouette_height_frac"); a, _ = ser("T4_silhouette", "white_fill_alpha")
ar, _ = ser("T4_silhouette", "silhouette_area_frac")
kfull = max(range(len(ar)), key=lambda i: ar[i])             # growth ends where the white area peaks; before that the fill is solid white
a = [1.0] * kfull + a[kfull:]
h = h[:kfull + 1] + [h[kfull]] * (len(h) - kfull - 1)   # after growth the shape keeps its size while the white fill fades
spec["silhouette"] = dict(ref_start=r0, height=h, fill_alpha=a, cadence="20fps", growth_end_index=kfull)
s, r0 = ser("T8_pushup", "seam_y_frac"); spec["pushup"] = dict(ref_start=r0, seam=s, cadence="20fps")
v, r0 = ser("T12_iris", "new_content_area_frac"); base = v[0]
spec["iris"] = dict(ref_start=r0, area=[max(0.0, x - base) for x in v], baseline_removed=base, cadence="stepped (3-frame holds)")
l, r0 = ser("T7_card", "left_edge_x_frac"); spec["card"] = dict(ref_start=r0, left=l, cadence="20fps")
p, r0 = ser("T21b_circle", "draw_progress"); spec["stroke"] = dict(ref_start=r0, progress=p, cadence="30fps")
t, r0 = ser("T9_flash", "red_tint", 307, 324); spec["flash"] = dict(ref_start=r0, tint=norm(t), cadence="20fps")
spec["window_frames"] = 44
json.dump(spec, open("remotion-app/public/kit-spec.json", "w"))
print({k: (len(v.get("height", v.get("seam", v.get("area", v.get("left", v.get("progress", v.get("tint", [])))))))) for k, v in spec.items() if isinstance(v, dict)})
