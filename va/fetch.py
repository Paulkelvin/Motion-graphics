"""Download a reference video by link with yt-dlp. Instagram generally needs a logged-in cookies file you export yourself."""
import sys, subprocess, pathlib
from .common import ROOT


def run(url, name, cookies=None):
    out = ROOT / "inputs"
    out.mkdir(exist_ok=True)
    cmd = [sys.executable, "-m", "yt_dlp", "-f", "bv*+ba/b", "--merge-output-format", "mp4", "--no-playlist",
           "-o", str(out / f"{name}.%(ext)s"), url]
    if cookies:
        cmd[3:3] = ["--cookies", cookies]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        hint = ""
        if "instagram" in url and ("empty media response" in r.stderr or "login" in r.stderr.lower()):
            hint = ("\nInstagram needs a logged-in session. Export cookies.txt from your browser yourself (do NOT paste it in chat), "
                    "save it as inputs/cookies.txt and re-run with --cookies inputs/cookies.txt. Or simply upload the video file.")
        if "403" in r.stderr or "proxy" in r.stderr.lower():
            hint += "\nThe sandbox network allowlist may be blocking this host; upload the file instead."
        raise SystemExit(r.stderr[-800:] + hint)
    return str(out / f"{name}.mp4")
