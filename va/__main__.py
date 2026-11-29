import argparse, json, sys
from . import ingest, cuts, audio, visual, motion, transitions, spec, compare, signals, fonts, fetch
from .common import adir, jload


def main():
    p = argparse.ArgumentParser(prog="va", description=__doc__)
    sp = p.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("ingest"); a.add_argument("src"); a.add_argument("id"); a.add_argument("--fps", type=float)
    a = sp.add_parser("frames"); a.add_argument("id"); a.add_argument("start", type=int); a.add_argument("end", type=int); a.add_argument("--step", type=int, default=1); a.add_argument("--width", type=int, default=360)
    a = sp.add_parser("cuts"); a.add_argument("id")
    a = sp.add_parser("audio"); a.add_argument("id"); a.add_argument("--model", default="small"); a.add_argument("--stems", action="store_true"); a.add_argument("--lang"); a.add_argument("--onset-delta", type=float, default=0.1)
    a = sp.add_parser("sync"); a.add_argument("id")
    a = sp.add_parser("visual"); a.add_argument("id"); a.add_argument("--no-ocr", action="store_true")
    a = sp.add_parser("activity"); a.add_argument("id")
    a = sp.add_parser("track"); a.add_argument("id"); a.add_argument("--elements")
    a = sp.add_parser("transitions"); a.add_argument("id"); a.add_argument("--window", nargs=2, type=int, action="append")
    a = sp.add_parser("spec"); a.add_argument("id"); a.add_argument("--elements")
    a = sp.add_parser("sfx"); a.add_argument("id")
    a = sp.add_parser("compare"); a.add_argument("ref"); a.add_argument("ours"); a.add_argument("--lpips", action="store_true")
    a = sp.add_parser("auto"); a.add_argument("src"); a.add_argument("id"); a.add_argument("--model", default="small"); a.add_argument("--stems", action="store_true"); a.add_argument("--fps", type=float)
    a = sp.add_parser("report"); a.add_argument("id")
    a = sp.add_parser("fetch"); a.add_argument("url"); a.add_argument("name"); a.add_argument("--cookies", help="Netscape cookies.txt you exported yourself (kept in inputs/, git-ignored)")
    a = sp.add_parser("fonts"); a.add_argument("crop"); a.add_argument("text"); a.add_argument("--family", action="append")
    x = p.parse_args()
    c = x.cmd
    if c == "ingest": print(json.dumps(ingest.run(x.src, x.id, x.fps), indent=1))
    elif c == "frames": print(cuts.dump_frames(x.id, x.start, x.end, x.step, x.width))
    elif c == "cuts": print(json.dumps(cuts.run(x.id)["stats"], indent=1)); print("hard cuts:", jload(adir(x.id) / "cuts.json")["hard_cuts"])
    elif c == "audio": r = audio.run(x.id, x.model, x.stems, x.lang, x.onset_delta); print({k: r.get(k) for k in ("loudness", "bpm")}, "onsets:", len(r.get("onsets", [])))
    elif c == "sync": print(json.dumps(audio.sync(x.id), indent=1)[:3000])
    elif c == "visual": visual.run(x.id, ocr=not x.no_ocr); print("ok")
    elif c == "activity": print(json.dumps(motion.activity(x.id), indent=1)[:3000])
    elif c == "track": motion.run(x.id, x.elements); print("ok")
    elif c == "transitions": transitions.run(x.id, windows=x.window); print("ok")
    elif c == "spec": spec.render_spec(x.id, x.elements); print(spec.report(x.id))
    elif c == "sfx": print(spec.synth_sfx(x.id))
    elif c == "report": print(spec.report(x.id))
    elif c == "fetch": print(fetch.run(x.url, x.name, x.cookies))
    elif c == "fonts": print(json.dumps(fonts.identify(x.crop, x.text, families=x.family), indent=1))
    elif c == "compare": r = compare.run(x.ref, x.ours, lp=x.lpips); print(json.dumps([(k["check"], k["pass_"], k["value"], k["note"]) for k in r["checks"]], indent=1)); print("ALL PASS" if r["all_pass"] else "FAILURES")
    elif c == "auto":
        ingest.run(x.src, x.id, x.fps); cuts.run(x.id); audio.run(x.id, x.model, x.stems); audio.sync(x.id)
        visual.run(x.id); motion.activity(x.id); transitions.run(x.id); print(spec.report(x.id))


main()
