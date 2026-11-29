"""Stage 0: probe, normalise to constant fps, extract audio."""
import json, shutil, cv2
from .common import adir, sh, jdump


def _fr(s):
    n, d = s.split("/")
    return float(n) / float(d) if float(d) else 0.0


def run(src, vid, fps=None):
    d = adir(vid)
    for stale in ("signals.csv", "cuts.json", "audio.json", "sync.json", "visual.json", "activity.json", "transitions.json",
                  "motion.json", "motion_events.json", "audio_env_db.npy", "contact_sheet.jpg", "report.md"):
        (d / stale).unlink(missing_ok=True)   # derived data must never outlive a re-ingest
    p = json.loads(sh(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", src]).stdout)
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    has_audio = any(s["codec_type"] == "audio" for s in p["streams"])
    r, avg = _fr(v["r_frame_rate"]), _fr(v["avg_frame_rate"])
    vfr = abs(r - avg) > 0.01 * max(r, 1)
    target = fps or (round(avg) if abs(avg - round(avg)) < 0.05 else round(avg, 3))
    out = d / "source.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", src, "-vf", f"fps={target}", "-c:v", "libx264", "-crf", "10",
           "-preset", "medium", "-pix_fmt", "yuv420p"]
    cmd += ["-c:a", "aac", "-b:a", "192k"] if has_audio else ["-an"]
    sh(cmd + [str(out)])
    if has_audio:
        sh(["ffmpeg", "-y", "-v", "error", "-i", str(out), "-vn", "-ac", "1", "-ar", "44100", str(d / "audio.wav")])
    cap = cv2.VideoCapture(str(out))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()
    warn = []
    if vfr:
        warn.append(f"variable frame rate (r={r:.3f}, avg={avg:.3f}); resampled to {target} fps - sub-frame timing is approximate")
    if min(w, h) < 720:
        warn.append("low resolution source: fine detail, font ID and sub-pixel values will be noisy")
    br = int(p["format"].get("bit_rate", 0) or 0)
    if br and br < 2_500_000:
        warn.append(f"low bitrate ({br//1000} kbps): compression artefacts will affect tracking and SSIM")
    meta = dict(id=vid, source=src, fps=target, width=w, height=h, frames=n, duration=n / target, has_audio=has_audio,
                original=dict(r_frame_rate=r, avg_frame_rate=avg, codec=v.get("codec_name"), bitrate=br), vfr=vfr, warnings=warn)
    jdump(meta, d / "meta.json")
    return meta
