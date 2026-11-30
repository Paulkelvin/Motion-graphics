"""Run the SAME mechanics measurements on the kit render and compare with the reference series, window by window."""
import sys, json, numpy as np
sys.path.insert(0, ".")
from va import mechanics as M
from va.common import adir
R = json.load(open(adir("ref1") / "mechanics.json"))
SEG, LEAD = 56, 6
M.set_vid("kit")
def k0(i, ref_start): return i * SEG + LEAD         # kit frame where the replayed move starts
def run(job, i, ref_start, fn, series, n):
    s0 = k0(i, ref_start)
    out = fn(s0, n)
    ref = np.array(R[job]["series"][series], float)[:n]
    got = np.array(out["series"][series], float)[:n]
    return ref, got, out
rows = []
def cmp(name, ref, got, scale=None, note=""):
    k = min(len(ref), len(got)); ref, got = ref[:k], got[:k]
    rng = float(np.ptp(ref)) if scale is None else scale
    rmse = float(np.sqrt(np.mean((ref - got) ** 2)) / max(rng, 1e-9) * 100)
    mx = float(np.max(np.abs(ref - got)) / max(rng, 1e-9) * 100)
    ok = rmse < 8
    rows.append((name, rmse, mx, ok, note))
    print(f"{'PASS' if ok else 'FAIL'}  {name:<46} rmse {rmse:5.1f}% of range   max {mx:5.1f}%  {note}")
sp = json.load(open("remotion-app/public/kit-spec.json"))
# 1 silhouette: growth phase compared on height AND area (shape realism); fade compared separately (depends on the plates)
s0 = k0(0, 0); n = len(sp["silhouette"]["height"]); kf = sp["silhouette"]["growth_end_index"]
o = M.silhouette("kit", s0, s0 + n - 1)
g = lambda R_, k: np.array(R_["series"][k])
cmp("silhouette height, growth phase", g(R["T4_silhouette"], "silhouette_height_frac")[:kf + 1], g(o, "silhouette_height_frac")[:kf + 1])
cmp("silhouette AREA, growth phase (shape realism)", g(R["T4_silhouette"], "silhouette_area_frac")[:kf + 1], g(o, "silhouette_area_frac")[:kf + 1], note="same height -> same area means the hood proportions match")
a_ref = g(R["T4_silhouette"], "white_fill_alpha")[:n]
cmp("silhouette white-fill fade (after growth)", a_ref[kf:], g(o, "white_fill_alpha")[kf:], note="plate-dependent; looser expectation")
# 2 push-up
s0 = k0(1, 0); n = len(sp["pushup"]["seam"])
o = M.vertical_push("kit", s0, s0 + n - 1, tag="kit push-up")
cmp("push-up seam", np.array(R["T8_pushup"]["series"]["seam_y_frac"])[:n], np.array(o["series"]["seam_y_frac"]))
# 3 iris
s0 = k0(2, 0); n = len(sp["iris"]["area"])
o = M.circle_reveal("kit", s0, s0 + n - 1, s0 - 2, tag="kit iris")
refi = np.array(R["T12_iris"]["series"]["new_content_area_frac"])[:n]
cmp("iris revealed area (ref baseline removed)", refi - refi[0], np.array(o["series"]["new_content_area_frac"]), note="ref has a 0.14 baseline from the subject moving")
# 4 card
s0 = k0(3, 0); n = len(sp["card"]["left"])
o = M.sliding_card("kit", s0, s0 + n - 1)
cmp("card left edge", np.array(R["T7_card"]["series"]["left_edge_x_frac"])[:n], np.array(o["series"]["left_edge_x_frac"]))
# 5 stroke
s0 = k0(4, 0); n = len(sp["stroke"]["progress"])
o = M.stroke_draw("kit", s0, s0 + n - 1)
cmp("stroke draw progress", np.array(R["T21b_circle"]["series"]["draw_progress"])[:n], np.array(o["series"]["draw_progress"]))
# 6 flash
s0 = k0(5, 0); n = len(sp["flash"]["tint"])
o = M.look_curves("kit", s0, s0 + n - 1, "kit flash")
rt = np.array(R["T9_flash"]["series"]["red_tint"]); ref = rt[1:1 + n] if len(rt) > n else rt[:n]
got = np.array(o["series"]["red_tint"])[:n]
cmp("red-tint decay (normalised)", (ref - ref.min()) / np.ptp(ref), (got - got.min()) / max(np.ptp(got), 1e-9))
print(f"\n{sum(r[3] for r in rows)}/{len(rows)} within 8% RMSE of the reference series")
json.dump([dict(name=r[0], rmse_pct=r[1], max_pct=r[2], ok=r[3]) for r in rows], open("analysis/kit_verify.json", "w"), indent=1)
