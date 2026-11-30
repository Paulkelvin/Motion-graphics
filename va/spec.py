"""Stage 6: merge everything into style-spec.json, a Remotion render-spec, a human report, and placeholder SFX at measured times."""
import cv2, numpy as np, soundfile as sf
from .common import ROOT, adir, jdump, jload, meta, read_frames, hexcolor
from . import fit


def _bg_color(path, frame):
    for i, f in read_frames(path, 360, frame, frame):
        h, w = f.shape[:2]
        p = [f[:10, :10], f[:10, -10:], f[-10:, :10], f[-10:, -10:]]
        return hexcolor(np.median(np.vstack([x.reshape(-1, 3) for x in p]), axis=0))
    return "#000000"


def _scenes(vid):
    d = adir(vid)
    m = meta(vid)
    cuts = jload(d / "cuts.json")
    tr = jload(d / "transitions.json") if (d / "transitions.json").exists() else []
    diss = []
    for t in tr:
        top = t["technique_ranked"][0] if t["technique_ranked"] else None
        if t["kind"] in ("soft-candidate", "manual") and top and top["technique"].startswith("dissolve") and top["score"] >= 0.5:
            be = (t.get("blend_easing") or [None])[0]
            ws, we = (be["start"], be["end"]) if be else (t["window"][0], t["window"][1])
            diss.append(dict(start=ws, end=we, ease=be))
    starts = [0] + cuts["hard_cuts"] + [x["start"] for x in diss]
    starts = sorted(set(starts))
    scenes = []
    for k, s in enumerate(starts):
        e = (starts[k + 1] - 1) if k + 1 < len(starts) else m["frames"] - 1
        sc = dict(id=k + 1, start=s, end=e)
        dd = next((x for x in diss if x["start"] == s), None)
        if dd:
            sc["transitionIn"] = dict(type="dissolve", start=dd["start"], end=dd["end"])
            if dd["ease"]:
                if dd["ease"]["model"] == "bezier":
                    sc["transitionIn"]["bezier"] = dd["ease"]["bezier"].get("snapped", {}).get("bezier", dd["ease"]["bezier"]["bezier"])
                    sc["transitionIn"]["fit_start"] = dd["ease"]["bezier"]["start_frame"]
                    sc["transitionIn"]["fit_duration"] = dd["ease"]["bezier"]["duration_frames"]
            scenes[-1]["end"] = dd["end"]  # previous scene stays fully visible under the fade
        ref = (s + e) // 2 if "transitionIn" not in sc else min(e, sc["transitionIn"]["end"] + 2)
        sc["bg"] = _bg_color(d / "source.mp4", ref)
        scenes.append(sc)
    return scenes


def render_spec(vid, elements_path=None):
    d = adir(vid)
    m = meta(vid)
    els_in = jload(elements_path or d / "elements.json")["elements"]
    mot = {e["id"]: e for e in jload(d / "motion.json")["elements"]}
    scenes = _scenes(vid)
    out_els = []
    for el in els_in:
        r = mot[el["id"]]
        tracks, init = [], {}
        for prop, name in (("cx", "x"), ("cy", "y"), ("scale", "scale"), ("opacity", "opacity"), ("rotation", "rotation")):
            p = r["props"][prop]
            if p["static"]:
                init[name] = p["value"]
                continue
            init[name] = p["initial"]
            for sg in p["segments"]:
                tr = dict(prop=name, start=sg["start"], end=sg["end"], to=sg["to_value"], model=sg["model"])
                if sg["model"] == "spring":
                    tr["spring"] = sg["spring"]["remotion"]; tr["fit_start"] = sg["spring"]["start_frame"]
                    tr["zeta"] = sg["spring"]["zeta"]; tr["omega"] = sg["spring"]["omega"]
                else:
                    tr["bezier"] = sg["bezier"].get("snapped", {}).get("bezier", sg["bezier"]["bezier"]); tr["fit_start"] = sg["bezier"]["start_frame"]
                    tr["fit_duration"] = sg["bezier"]["duration_frames"]
                tracks.append(tr)
        # elements that leave the frame: the fit only covers the visible part, so continue at the measured exit speed
        for nt in r.get("notes", []):
            if nt["prop"] in ("cx", "cy"):
                name = "x" if nt["prop"] == "cx" else "y"
                last = max((t for t in tracks if t["prop"] == name), key=lambda t: t["end"], default=None)
                v = nt["exit_speed_per_frame"]
                if last and abs(v) > 1e-6:
                    lim = m["width"] if name == "x" else m["height"]
                    dist = (lim + max(w_, h_) if v > 0 else -max(w_, h_)) - last["to"] if (w_ := r["ref_size"][0]) and (h_ := r["ref_size"][1]) else 0
                    n = max(1, int(np.ceil(abs(dist / v))))
                    tracks.append(dict(prop=name, start=last["end"], end=last["end"] + n, to=last["to"] + v * n, model="bezier",
                                       bezier=[0.0, 0.0, 1.0, 1.0], fit_start=float(last["end"]), fit_duration=float(n), extrapolated=True))
        # from-values chain: each segment starts where the previous one ended
        by = {}
        for tr in sorted(tracks, key=lambda t: t["start"]):
            prev = by.get(tr["prop"], init[tr["prop"]])
            tr["from"] = prev
            by[tr["prop"]] = tr["to"]
        w, h = r["ref_size"]
        rng = list(el["frames"])
        tj = jload(d / "tracks" / f"{el['id']}.json")
        still_there = tj["series"]["opacity"][-1] > 0.5 and tj["series"]["scale"][-1] > 0.5 and rng[1] not in tj["clipped_frames"]
        if still_there:  # tracked window ended while the element was still on screen: hold it until its scene ends
            own = [sc for sc in scenes if sc["start"] <= rng[0]][-1]
            rng[1] = max(rng[1], own["end"])
        e = dict(id=el["id"], kind=el.get("kind", r["kind"]), color=el.get("color", r["color"]), w=w, h=h,
                 range=rng, init=init, tracks=tracks, first_visible=r["first_visible"])
        for k in ("text", "fontFamily", "fontSize", "fontWeight", "radius"):
            if k in el:
                e[k] = el[k]
        if e["kind"] == "text" and "fontSize" not in e:
            e["fontSize"] = round(h / 0.72)
        out_els.append(e)
    spec = dict(meta=dict(fps=m["fps"], width=m["width"], height=m["height"], durationInFrames=m["frames"]), scenes=scenes,
                elements=out_els)
    jdump(spec, d / "render-spec.json")
    return spec


def _render_sfx(onsets, dur, sr):
    y = np.zeros(int(dur * sr) + sr, np.float32)
    for o in onsets:
        i = int(max(o["t_place"], 0) * sr)
        n = int(0.12 * sr)
        t = np.arange(n) / sr
        hi, lo = o.get("high", 0), o.get("low", 0)
        f = 90 if lo > 0.6 else 5000 if hi > 0.6 else 900
        y[i:i + n] += (o["amp"] * np.exp(-t * 40) * np.sin(2 * np.pi * f * t)).astype(np.float32)[: len(y) - i]
    return np.clip(y, -0.98, 0.98)


def synth_sfx(vid, sr=44100, iters=8):
    """Placeholder SFX (NOT the original sound) at the measured onsets, closed-loop calibrated: the synthetic track is run
    through the same onset detector and each hit's time and strength are corrected until they match the reference."""
    import librosa
    from .audio import detect_onsets
    d = adir(vid)
    a = jload(d / "audio.json")
    dur = a["duration"]
    ons = [dict(o, t_place=o["t"], amp=0.5) for o in a.get("onsets", [])]
    report = []
    for it in range(iters):
        y = _render_sfx(ons, dur, sr)
        det = detect_onsets(librosa.resample(y, orig_sr=sr, target_sr=22050), 22050)
        worst = 0.0
        for o in ons:
            m = min(det, key=lambda x: abs(x[0] - o["t"]), default=None)
            if m is None or abs(m[0] - o["t"]) > 0.06:
                o["amp"] = min(0.95, o["amp"] * 1.6)
                worst = 9.0
                continue
            o["t_place"] -= (m[0] - o["t"])
            ratio = o["strength"] / max(m[1], 1e-6)
            o["amp"] = float(np.clip(o["amp"] * ratio ** 0.8, 0.05, 0.95))
            worst = max(worst, abs(ratio - 1), abs(m[0] - o["t"]) * 100)
        report.append(round(worst, 3))
        if worst < 0.1 and len(det) == len(ons):
            break
    sf.write(d / "sfx_placeholder.wav", _render_sfx(ons, dur, sr), sr)
    jdump(dict(iterations=report, onsets=[{k: o[k] for k in ("t", "t_place", "amp")} for o in ons]), d / "sfx_calibration.json")
    return str(d / "sfx_placeholder.wav")


def report(vid):
    d = adir(vid)
    m = meta(vid)
    L = [f"# Analysis report: {vid}", "", f"{m['width']}x{m['height']} @ {m['fps']} fps, {m['frames']} frames ({m['duration']:.2f}s). audio: {m['has_audio']}"]
    for w in m["warnings"]:
        L.append(f"- WARNING: {w}")
    c = jload(d / "cuts.json")
    L += ["", "## Pacing", f"{c['stats']['n_shots']} shots, mean {c['stats']['mean_shot_frames']:.1f} frames, median {c['stats']['median_shot_frames']}, min {c['stats']['min']}, max {c['stats']['max']}",
          "", "| shot | frames | seconds |", "|---|---|---|"]
    L += [f"| {s['id']} | {s['start']}-{s['end']} | {s['seconds']:.2f} |" for s in c["shots"]]
    if c["soft_candidates"]:
        L += ["", "Soft-transition candidates (low confidence, see transitions): " + ", ".join(f"{s['start']}-{s['end']}" for s in c["soft_candidates"])]
    if (d / "audio.json").exists():
        a = jload(d / "audio.json")
        if a.get("has_audio"):
            L += ["", "## Audio", f"loudness {a['loudness']}, BPM {a['bpm']:.1f}, onsets {len(a['onsets'])}, on-grid {a.get('onsets_on_beat_grid_pct')}%"]
            L += [f"- onset t={o['t']:.3f}s (frame {o['frame']:.1f}) {o.get('label_guess')}" for o in a["onsets"][:60]]
            tx = a.get("transcript", {})
            if tx.get("words"):
                L += ["", f"Transcript ({tx['language']}): {tx['text']}"]
    if (d / "sync.json").exists():
        L += ["", "## Audio <-> visual sync"]
        for s in jload(d / "sync.json"):
            if "onset" in s:
                L.append(f"- {s['kind']} @ frame {s['frame']}: nearest onset {s['onset']['delta_ms']:+.0f} ms ({s['onset']['relation']})")
    if (d / "visual.json").exists():
        v = jload(d / "visual.json")
        L += ["", "## Visual", "global palette: " + ", ".join(f"{p['hex']} ({p['coverage_pct']:.0f}%)" for p in v["global_palette"])]
        for s in v["shots"]:
            L.append(f"- shot {s['shot']}: " + ", ".join(p["hex"] for p in s["palette"][:3]) + f"; grain {s['grain_sigma']}; vignette {s['vignette_corner_to_centre']:.2f}")
            for t in s.get("text", []):
                L.append(f"    - text '{t['text']}' frames {t['first_seen']}-{t['last_seen']} bbox% {t['bbox_pct_median']}")
    if (d / "transitions.json").exists():
        L += ["", "## Transitions"]
        for t in jload(d / "transitions.json"):
            top = ", ".join(f"{x['technique']} {x['score']:.2f}" for x in t["technique_ranked"][:3])
            L.append(f"- {t['label']}: {top or 'none'}{'  [NEEDS VISUAL REVIEW]' if t['needs_visual_review'] else ''}  strip: {t['strip']}")
    if (d / "motion.json").exists():
        mo = jload(d / "motion.json")
        L += ["", "## Motion (fitted)"]
        for e in mo["elements"]:
            for prop, p in e["props"].items():
                if p["static"]:
                    continue
                for sg in p["segments"]:
                    desc = f"spring z={sg['spring']['zeta']:.2f} w={sg['spring']['omega']:.1f}" if sg["model"] == "spring" else f"bezier {sg['bezier']['bezier']} ({sg['bezier'].get('named')})"
                    L.append(f"- {e['id']}.{prop}: frames {sg['start']}-{sg['end']} ({sg['frames']}f) {sg['from_value']:.2f}->{sg['to_value']:.2f}, {desc}, overshoot {sg['overshoot_pct']:.1f}%, {sg['speed_profile']}{' [PARTIAL: leaves frame]' if sg.get('partial') else ''}, rmse {sg['rmse_progress']:.3f}")
        for s in mo["stagger"]:
            L.append(f"- STAGGER {s['prop']}: {s['elements']} starts {s['start_frames']} median step {s['median_step']} consistent={s['consistent']}")
    (d / "report.md").write_text("\n".join(L))
    return str(d / "report.md")
