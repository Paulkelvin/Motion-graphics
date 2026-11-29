"""Stage 8: verification. Same measurements on reference and rebuild, frame-aligned, with pass/fail thresholds."""
import json, shutil
import cv2, numpy as np
from skimage.metrics import structural_similarity as ssim
from .common import ROOT, adir, jdump, jload, meta, read_frames, sh
from . import cuts as cutmod

DEFAULTS = dict(cut_frames_within=1, ssim_mean_min=0.85, ssim_p5_min=0.6, track_rmse_pct_max=2.0, track_peak_frames_max=1,
                onset_ms_max=40, palette_dE_max=5.0)


def _match_events(a, b):
    out = []
    for x in a:
        if b:
            y = min(b, key=lambda v: abs(v - x))
            out.append((x, y, y - x))
        else:
            out.append((x, None, None))
    return out


def frame_scores(ref, ours, width=256, lp=False):
    sc, lpips_scores = [], []
    net = None
    if lp:
        import lpips, torch
        net = lpips.LPIPS(net="alex", verbose=False)
    for (i, a), (_, b) in zip(read_frames(ref, width), read_frames(ours, width)):
        if a.shape != b.shape:
            b = cv2.resize(b, (a.shape[1], a.shape[0]))
        ga, gb = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
        sc.append(dict(frame=i, ssim=float(ssim(ga, gb)), mad=float(np.abs(a.astype(float) - b.astype(float)).mean())))
        if net is not None:
            import torch
            t = lambda x: torch.from_numpy(cv2.cvtColor(x, cv2.COLOR_BGR2RGB)).permute(2, 0, 1)[None].float() / 127.5 - 1
            with torch.no_grad():
                sc[-1]["lpips"] = float(net(t(a), t(b)))
    return sc


def side_by_side(ref, ours, out_dir, meta_ref):
    w, h = meta_ref["width"], meta_ref["height"]
    sh(["ffmpeg", "-y", "-v", "error", "-i", str(ref), "-i", str(ours), "-filter_complex",
        f"[1:v]scale={w}:{h}[b];[0:v][b]hstack=inputs=2[o]", "-map", "[o]", "-c:v", "libx264", "-crf", "20", str(out_dir / "side_by_side.mp4")])
    sh(["ffmpeg", "-y", "-v", "error", "-i", str(ref), "-i", str(ours), "-filter_complex",
        f"[1:v]scale={w}:{h}[b];[0:v][b]blend=all_mode=difference,eq=contrast=4[o]", "-map", "[o]", "-c:v", "libx264", "-crf", "20",
        str(out_dir / "difference.mp4")])


def run(ref_id, ours_id, thresholds=None, lp=False, videos=True):
    th = dict(DEFAULTS, **(thresholds or {}))
    R, O = adir(ref_id), adir(ours_id)
    mr, mo = meta(ref_id), meta(ours_id)
    out = adir(f"compare_{ref_id}_vs_{ours_id}")
    rep = dict(thresholds=th, checks=[])
    chk = lambda name, ok, val, note="": rep["checks"].append(dict(check=name, pass_=bool(ok), value=val, note=note))
    chk("same fps", abs(mr["fps"] - mo["fps"]) < 0.01, [mr["fps"], mo["fps"]])
    chk("same frame count", mr["frames"] == mo["frames"], [mr["frames"], mo["frames"]], "frame alignment assumes equal length")
    n = min(mr["frames"], mo["frames"])
    sc = frame_scores(R / "source.mp4", O / "source.mp4", lp=lp)
    s = np.array([x["ssim"] for x in sc])
    rep["ssim"] = dict(mean=float(s.mean()), p5=float(np.percentile(s, 5)), min=float(s.min()),
                       worst_frames=[sc[i]["frame"] for i in np.argsort(s)[:10]])
    chk("SSIM mean", s.mean() >= th["ssim_mean_min"], round(float(s.mean()), 4))
    chk("SSIM p5", np.percentile(s, 5) >= th["ssim_p5_min"], round(float(np.percentile(s, 5)), 4))
    if lp:
        rep["lpips_mean"] = float(np.mean([x["lpips"] for x in sc]))
    jdump(sc, out / "frame_scores.json")
    # cuts
    cr, co = jload(R / "cuts.json")["hard_cuts"], jload(O / "cuts.json")["hard_cuts"]
    mc = _match_events(cr, co)
    worst = max([abs(x[2]) for x in mc if x[2] is not None] + [0 if len(cr) == len(co) else 999])
    chk("cut frames", worst <= th["cut_frames_within"] and len(cr) == len(co), dict(ref=cr, ours=co), f"max error {worst} frames")
    # audio onsets
    if (R / "audio.json").exists() and (O / "audio.json").exists():
        ar, ao = jload(R / "audio.json"), jload(O / "audio.json")
        if ar.get("onsets") is not None and ao.get("onsets") is not None:
            tr_, to_ = [o["t"] for o in ar["onsets"]], [o["t"] for o in ao["onsets"]]
            mm = _match_events(tr_, to_)
            err = [abs(x[2]) * 1000 for x in mm if x[2] is not None]
            chk("audio onsets", bool(err) and max(err) <= th["onset_ms_max"] and len(tr_) == len(to_), dict(ref=len(tr_), ours=len(to_)),
                f"max error {max(err) if err else None:.0f} ms" if err else "")
        la, lb = ar.get("loudness", {}).get("integrated_lufs"), ao.get("loudness", {}).get("integrated_lufs")
        if la is not None and lb is not None:
            rep["loudness_diff_lu"] = lb - la
    # element tracks (same ROIs in both)
    mp_r, mp_o = R / "motion.json", O / "motion.json"
    if mp_r.exists() and mp_o.exists() and (R / "tracks").exists() and (O / "tracks").exists():
        rows = []
        for tf in sorted((R / "tracks").glob("*.json")):
            to = O / "tracks" / tf.name
            if not to.exists():
                continue
            a, b = jload(tf), jload(to)
            for prop, rng in (("cx", mr["width"]), ("cy", mr["height"]), ("scale", 1.0), ("opacity", 1.0)):
                ya, yb = np.array(a["series"][prop]), np.array(b["series"][prop])
                k = min(len(ya), len(yb))
                cl = [f - a["start_frame"] for f in a.get("clipped_frames", []) + b.get("clipped_frames", [])]
                if cl:  # element touches/leaves the frame: not comparable from that frame on
                    k = max(2, min(k, min(cl)))
                rmse = float(np.sqrt(np.mean((ya[:k] - yb[:k]) ** 2)) / rng * 100)
                rows.append(dict(element=a["id"], prop=prop, rmse_pct=rmse))
        rep["tracks"] = rows
        bad = [r for r in rows if r["rmse_pct"] > th["track_rmse_pct_max"] * (50 if r["prop"] in ("scale", "opacity") else 1)]
        chk("element tracks", not bad, f"{len(rows)} series, worst {max([r['rmse_pct'] for r in rows] + [0]):.2f}%", "scale/opacity limits are loose (x50)")
    jdump(rep, out / "report.json")
    if videos:
        side_by_side(R / "source.mp4", O / "source.mp4", out, mr)
        w = rep["ssim"]["worst_frames"][:6]
        cells = []
        a = {i: f for i, f in read_frames(R / "source.mp4", 240) if i in w}
        b = {i: f for i, f in read_frames(O / "source.mp4", 240) if i in w}
        for i in sorted(w):
            fb = cv2.resize(b[i], (a[i].shape[1], a[i].shape[0]))
            cells.append(np.vstack([a[i], fb]))
        cv2.imwrite(str(out / "worst_frames_ref_over_ours.jpg"), np.hstack(cells))
    md = ["# Verification report", "", f"reference `{ref_id}` vs rebuild `{ours_id}`", "", "| check | result | value | note |", "|---|---|---|---|"]
    for c in rep["checks"]:
        md.append(f"| {c['check']} | {'PASS' if c['pass_'] else 'FAIL'} | {c['value']} | {c['note']} |")
    md += ["", f"SSIM mean {rep['ssim']['mean']:.4f}, p5 {rep['ssim']['p5']:.4f}, worst frames {rep['ssim']['worst_frames']}"]
    (out / "report.md").write_text("\n".join(md))
    rep["all_pass"] = all(c["pass_"] for c in rep["checks"])
    jdump(rep, out / "report.json")
    return rep
