"""Compare everything the pipeline recovered from the ground-truth clip against remotion-app/groundtruth.json."""
import json, sys
import numpy as np
sys.path.insert(0, ".")
from va import fit
from va.common import adir, jload

d = adir("gt")
mot = {e["id"]: e for e in jload(d / "motion.json")["elements"]}
results = []
def check(name, ok, detail): results.append((name, ok, detail)); print(("PASS " if ok else "FAIL ") + name + "  " + detail)

def seg(el, prop, i=0): return mot[el]["props"][prop]["segments"][i]
def model_curve(sg, frames):
    if sg["model"] == "spring":
        s = sg["spring"]; p = fit.spring((frames - s["start_frame"]) / 30, s["zeta"], s["omega"])
    else:
        b = sg["bezier"]; p = fit.bezier(b["bezier"], (frames - b["start_frame"]) / b["duration_frames"])
    return sg["from_value"] + (sg["to_value"] - sg["from_value"]) * p
bz = lambda p, f, s, e: fit.bezier(p, (f - s) / (e - s))

# cuts + soft transitions
c = jload(d / "cuts.json")
check("hard cut at 45", c["hard_cuts"] == [45], str(c["hard_cuts"]))
check("dissolve window 65-75", [(x["start"], x["end"]) for x in c["soft_candidates"]] == [(65, 75)], str(c["soft_candidates"]))
tr = jload(d / "transitions.json")
def top_at(lo, hi):
    return [t["technique_ranked"][0]["technique"] for t in tr if t["technique_ranked"] and t["window"][0] <= hi and t["window"][1] >= lo]
check("classifier: hard cut at 45", "hard cut" in top_at(45, 45), str(top_at(45, 45)))
check("classifier: dissolve 65-75", any(x.startswith("dissolve") for x in top_at(65, 75)), str(top_at(65, 75)))

# audio hits
a = jload(d / "audio.json")
truth_hits = [6, 10, 13, 16, 45, 47, 52, 80]
got = [o["frame"] for o in a["onsets"]]
err = [min(abs(g - t) for g in got) for t in truth_hits]
check("audio hits (8) within 0.6 frame", len(got) == 8 and max(err) < 0.6, f"max err {max(err):.2f} frames")
sync = jload(d / "sync.json")
check("cut lands on audio hit (<=1 frame)", sync[0].get("onset", {}).get("relation") == "lands", str(sync[0].get("onset")))

# motion curves, error as % of the move's range, evaluated over the true move
f = np.arange(6, 25.0); sg = seg("sq", "cx")
e = np.abs(model_curve(sg, f) - (200 + 680 * bz((0.16, 1, 0.3, 1), f, 6, 24))).max() / 680 * 100
check("sq.cx bezier(.16,1,.3,1) curve error < 3% of range", e < 3, f"{e:.2f}% ; fitted {sg['bezier']['bezier']}")
f = np.arange(12, 25.0); sg = seg("txt", "cy")
e = np.abs(model_curve(sg, f) - (1400 + 40 * (1 - bz((0.42, 0, 0.58, 1), f, 12, 24)))).max() / 40 * 100
check("txt.cy ease-in-out curve error < 6% of range", e < 6, f"{e:.2f}% ; {sg['from_value']:.0f}->{sg['to_value']:.0f}")
sg = seg("txt", "opacity"); f = np.arange(12, 25.0)
e = np.abs(model_curve(sg, f) - bz((0.42, 0, 0.58, 1), f, 12, 24)).max() * 100
check("txt.opacity curve error < 6%", e < 6, f"{e:.2f}%")
sg = seg("bar", "rotation"); f = np.arange(80, 96.0)
e = np.abs(model_curve(sg, f) - 45 * bz((0.65, 0, 0.35, 1), f, 80, 95)).max() / 45 * 100
check("bar.rotation 0->45 curve error < 6%", e < 6, f"{e:.2f}% ; {sg['from_value']:.1f}->{sg['to_value']:.1f}")
for el, (z, w) in {"c1": (0.5, 15.0), "c2": (0.5, 15.0), "c3": (0.5, 15.0), "w1": (0.404, 17.32)}.items():
    sg = seg(el, "scale")
    ok = sg["model"] == "spring" and abs(sg["spring"]["zeta"] - z) < 0.05 and abs(sg["spring"]["omega"] - w) / w < 0.08
    check(f"{el}.scale spring zeta={z} omega={w}", ok, f"{sg['model']} z={sg.get('spring', {}).get('zeta', 0):.3f} w={sg.get('spring', {}).get('omega', 0):.2f}")
st = jload(d / "motion.json")["stagger"]
ok = any(s["prop"] == "scale" and s["elements"] == ["c1", "c2", "c3"] and s["median_step"] == 3 for s in st)
check("stagger c1-c3 step 3 frames", ok, str([(s["prop"], s["elements"], s["median_step"]) for s in st]))
sg = seg("sl", "cx")
check("off-frame slide flagged partial (no fake fit)", bool(sg.get("partial")), str(sg.get("partial")))
v = jload(d / "visual.json")
txt = [t["text"] for s in v["shots"] for t in s.get("text", [])]
check("OCR reads HELLO", "HELLO" in txt, str(txt))
print(f"\n{sum(r[1] for r in results)}/{len(results)} passed")
sys.exit(0 if all(r[1] for r in results) else 1)
