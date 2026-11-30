import sys, json, numpy as np
sys.path.insert(0, ".")
from va import mechanics as M
from va.common import adir, jdump
V = "ref1"
JOBS = {
 "T1_whip":        lambda: M.look_curves(V, 26, 38, "T1 zoom-blur whip"),
 "T4_silhouette":  lambda: M.silhouette(V, 139, 165),
 "T6_ghost_look":  lambda: M.look_curves(V, 176, 188, "T6 ghost pulse"),
 "T7_card":        lambda: M.sliding_card(V, 196, 212),
 "T8_pushup":      lambda: M.vertical_push(V, 264, 284, tag="T8 push-up"),
 "T9_flash":       lambda: M.look_curves(V, 306, 326, "T9 red flash to B&W"),
 "T10_focus":      lambda: M.look_curves(V, 358, 370, "T10 focus pull"),
 "T11_slide":      lambda: M.whip(V, 400, 416, tag="T11 lateral slide"),
 "T12_iris":       lambda: M.circle_reveal(V, 443, 452, 441, tag="T12 iris"),
 "T14_iris2":      lambda: M.circle_reveal(V, 540, 552, 538, tag="T14 iris2"),
 "T15_bloom":      lambda: M.bloom(V, 652, 670, region=(0.0, 0.0, 1.0, 0.45)),
 "T17_screen":     lambda: M.region_morph(V, 743, 756, 760, region=(0.0, 0.25, 1.0, 0.62), tag="T17 screen morph"),
 "T17b_curl":      lambda: M.region_morph(V, 886, 902, 904, region=(0.0, 0.25, 1.0, 0.62), tag="T17b page curl"),
 "T19_whip":       lambda: M.whip(V, 1024, 1036, tag="T19 whip pan"),
 "T21_pushdoc":    lambda: M.vertical_push(V, 1128, 1146, tag="T21 doc push-up"),
 "T21b_circle":    lambda: M.stroke_draw(V, 1164, 1192),
 "T22_tvrise":     lambda: M.vertical_push(V, 1208, 1242, tag="T22 TV top edge rising", min_step=10.0, seed_min=0.7),
}
only = sys.argv[1:] or list(JOBS)
out = {}
for k in only:
    try:
        r = JOBS[k](); out[k] = r
    except Exception as e:
        out[k] = dict(error=repr(e)); print(k, "ERROR", repr(e)); continue
    print(f"\n== {k}: {r['name']}  frames {r['frames'][0]}-{r['frames'][-1]}")
    for s, segs in r["fits"].items():
        for sg in segs:
            mod = sg["spring"] if sg["model"] == "spring" else sg["bezier"]
            desc = f"spring z={mod['zeta']:.2f} w={mod['omega']:.1f}" if sg["model"] == "spring" else f"bezier {sg['bezier'].get('snapped',{}).get('bezier', sg['bezier']['bezier'])} {sg['bezier'].get('snapped',{}).get('name','')}"
            print(f"   {s:<28} f{sg['start']}-{sg['end']} ({sg['frames']}f) {sg['from_value']:.3f}->{sg['to_value']:.3f}  {desc}  rmse {sg['rmse_progress']:.3f}  10/50/90%: {sg.get('landmarks_frame')}")
dst = adir(V) / "mechanics.json"
old = json.load(open(dst)) if dst.exists() else {}
old.update(out); jdump(old, dst)
