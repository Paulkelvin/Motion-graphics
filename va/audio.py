"""Stage 2: loudness, onsets, beats, word-level transcript, optional stems, audio<->visual sync."""
import re, subprocess, sys
import numpy as np, librosa
from .common import adir, jdump, jload, meta, sh


def _lufs(wav):
    r = sh(["ffmpeg", "-nostats", "-i", str(wav), "-filter_complex", "ebur128=peak=true", "-f", "null", "-"], check=False)
    t = r.stderr[r.stderr.rfind("Summary:"):]
    g = lambda pat: (float(m.group(1)) if (m := re.search(pat, t)) else None)
    return dict(integrated_lufs=g(r"I:\s+(-?[\d.]+) LUFS"), lra=g(r"LRA:\s+(-?[\d.]+) LU"), true_peak_dbtp=g(r"Peak:\s+(-?[\d.]+) dBFS"))


def _env_db(y, sr, fps, n_frames):
    hop = 256
    rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=hop)[0]
    t = np.arange(len(rms)) * hop / sr
    db = 20 * np.log10(np.maximum(rms, 1e-6))
    tv = (np.arange(n_frames) + 0.5) / fps
    return np.interp(tv, t, db)


def _onset_features(y, sr, t):
    i0 = int(t * sr)
    seg = y[i0:i0 + int(0.12 * sr)]
    if len(seg) < 256:
        return {}
    S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    f = np.fft.rfftfreq(len(seg), 1 / sr)
    tot = S.sum() + 1e-12
    low, mid, high = S[f < 200].sum() / tot, S[(f >= 200) & (f < 2000)].sum() / tot, S[f >= 2000].sum() / tot
    cent = float((f * S).sum() / tot)
    pre = np.abs(y[max(0, i0 - int(0.1 * sr)):i0]).mean() + 1e-9
    peak = float(np.abs(seg).max())
    label = "low impact/boom" if low > 0.6 else "high click/tick/hat" if high > 0.6 else "mid hit/pluck/voice onset"
    return dict(low=float(low), mid=float(mid), high=float(high), centroid_hz=cent, peak=peak,
                rise_db=float(20 * np.log10(peak / pre)), label_guess=label)


def detect_onsets(y, sr, delta=0.1, hop=256):
    oenv = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    fr = librosa.onset.onset_detect(onset_envelope=oenv, sr=sr, hop_length=hop, delta=delta, backtrack=False)
    return [(float(t), float(oenv[f])) for t, f in zip(librosa.frames_to_time(fr, sr=sr, hop_length=hop), fr)]


def run(vid, whisper_model="small", stems=False, language=None, onset_delta=0.1):
    d = adir(vid)
    m = meta(vid)
    wav = d / "audio.wav"
    if not wav.exists():
        jdump(dict(has_audio=False), d / "audio.json")
        return {}
    y, sr = librosa.load(wav, sr=22050, mono=True)
    fps, nf = m["fps"], m["frames"]
    silent = float(np.abs(y).max()) < 1e-3
    out = dict(has_audio=True, silent=silent, sr=sr, duration=len(y) / sr, loudness=_lufs(wav))
    env = _env_db(y, sr, fps, nf)
    np.save(d / "audio_env_db.npy", env)
    hop = 256
    oenv = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    on_fr = librosa.onset.onset_detect(onset_envelope=oenv, sr=sr, hop_length=hop, delta=onset_delta, backtrack=False)
    on_t = librosa.frames_to_time(on_fr, sr=sr, hop_length=hop)
    onsets = []
    for t, fr in zip(on_t, on_fr):
        o = dict(t=float(t), frame=float(t * fps), strength=float(oenv[fr]))
        o.update(_onset_features(y, sr, float(t)))
        onsets.append(o)
    tempo, beats = librosa.beat.beat_track(onset_envelope=oenv, sr=sr, hop_length=hop)
    bt = librosa.frames_to_time(beats, sr=sr, hop_length=hop)
    out.update(onsets=onsets, bpm=float(np.atleast_1d(tempo)[0]), beats=[dict(t=float(t), frame=float(t * fps)) for t in bt])
    if len(bt) > 3 and onsets:  # does the audio actually sit on a grid?
        step = float(np.median(np.diff(bt)))
        res = [abs(((o["t"] - bt[0]) / step + .5) % 1 - .5) * step for o in onsets]
        out["onsets_on_beat_grid_pct"] = float(np.mean(np.array(res) < 0.04) * 100)
    if not silent:
        try:
            from faster_whisper import WhisperModel
            wm = WhisperModel(whisper_model, device="cpu", compute_type="int8")
            y16, _ = librosa.load(wav, sr=16000, mono=True)   # decode ourselves: faster-whisper's PyAV decoder breaks on newer PyAV
            segs, info = wm.transcribe(y16, word_timestamps=True, vad_filter=True, language=language)
            words = [dict(word=w.word.strip(), start=w.start, end=w.end, start_frame=w.start * fps, end_frame=w.end * fps,
                          prob=w.probability) for s in segs for w in (s.words or [])]
            out["transcript"] = dict(model=whisper_model, language=info.language, language_prob=info.language_probability, words=words,
                                     text=" ".join(w["word"] for w in words))
        except Exception as e:  # keep the pipeline alive; report instead of hiding
            out["transcript"] = dict(error=str(e))
    if stems and not silent:
        out["stems"] = _stems(vid, wav, fps, nf)
    jdump(out, d / "audio.json")
    return out


def _stems(vid, wav, fps, nf):
    d = adir(vid)
    sh([sys.executable, "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs", "--device", "cpu", "-o", str(d / "stems"), str(wav)])
    base = d / "stems" / "htdemucs" / "audio"
    v, sr = librosa.load(base / "vocals.wav", sr=22050, mono=True)
    mu, _ = librosa.load(base / "no_vocals.wav", sr=22050, mono=True)
    ev, em = _env_db(v, sr, fps, nf), _env_db(mu, sr, fps, nf)
    np.save(d / "stem_vocals_db.npy", ev); np.save(d / "stem_music_db.npy", em)
    active = ev > (ev.max() - 30)
    res = dict(voice_frames_pct=float(active.mean() * 100))
    if active.any() and (~active).any():
        # un-ducked reference = loudest music level seen while the voice is silent; ducked = typical level under the voice
        res["music_db_voice_active_median"] = float(np.median(em[active]))
        res["music_db_voice_inactive_p95"] = float(np.percentile(em[~active], 95))
        res["ducking_db"] = res["music_db_voice_inactive_p95"] - res["music_db_voice_active_median"]
    return res


def sync(vid, tol_frames=1.0):
    """For each cut and each given visual event, nearest onset / beat / word start and the lead/lag."""
    d = adir(vid)
    a = jload(d / "audio.json")
    fps = meta(vid)["fps"]
    cuts = jload(d / "cuts.json")["hard_cuts"]
    ev = [dict(kind="cut", frame=c) for c in cuts]
    mp = d / "motion_events.json"
    if mp.exists():
        ev += jload(mp)
    def nearest(items, key, f):
        if not items:
            return None
        it = min(items, key=lambda x: abs(x[key] - f))
        return it
    words = a.get("transcript", {}).get("words", [])
    res = []
    for e in ev:
        r = dict(e)
        for name, items, key in (("onset", a.get("onsets", []), "frame"), ("beat", a.get("beats", []), "frame"), ("word", words, "start_frame")):
            n = nearest(items, key, e["frame"])
            if n is not None:
                dfr = n[key] - e["frame"]  # + = audio after visual
                rel = "lands" if abs(dfr) <= tol_frames else ("visual leads" if dfr > 0 else "visual follows")
                r[name] = dict(t=n.get("t", n.get("start")), delta_frames=float(dfr), delta_ms=float(dfr / fps * 1000), relation=rel)
        res.append(r)
    jdump(res, d / "sync.json")
    return res
