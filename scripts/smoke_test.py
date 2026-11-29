"""End-to-end toolchain check on a synthetic clip: probe, cuts, audio onsets, SSIM verification."""
import json, subprocess, sys, tempfile, os
import numpy as np, librosa, cv2
from scenedetect import detect, ContentDetector
from skimage.metrics import structural_similarity as ssim

d = tempfile.mkdtemp()
v = os.path.join(d, "t.mp4")
# 3 hard cuts (colours) + a click every 0.5s
subprocess.run(["ffmpeg","-y","-v","error","-f","lavfi","-i","color=red:s=360x640:d=1:r=30,format=yuv420p",
 "-f","lavfi","-i","color=blue:s=360x640:d=1:r=30,format=yuv420p","-f","lavfi","-i","color=green:s=360x640:d=1:r=30,format=yuv420p",
 "-f","lavfi","-i","sine=f=1000:d=3:sample_rate=44100,volume=0","-filter_complex","[0][1][2]concat=n=3:v=1:a=0[v]",
 "-map","[v]","-map","3:a","-c:v","libx264","-c:a","aac","-shortest",v],check=True)
# clicks
wav = os.path.join(d,"a.wav")
y = np.zeros(44100*3, dtype=np.float32)
for t in np.arange(0.25, 3, 0.5): y[int(t*44100):int(t*44100)+200] = 0.9
import soundfile as sf; sf.write(wav, y, 44100)

probe = json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries","stream=r_frame_rate,width,height,nb_frames","-of","json",v]))
cuts = [(a.get_frames(), b.get_frames()) for a,b in detect(v, ContentDetector(threshold=20))]
on = librosa.onset.onset_detect(y=y, sr=44100, units="time", backtrack=False)
print("fps/size:", probe["streams"][0]["r_frame_rate"], probe["streams"][0]["width"], "x", probe["streams"][0]["height"])
print("cut frames (expect ~30, 60):", [c[1] for c in cuts][:-1] if cuts else cuts)
print("onsets s (expect ~0.25,0.75,...):", [round(float(t),2) for t in on])
c = cv2.VideoCapture(v); ok,f0 = c.read(); c.set(cv2.CAP_PROP_POS_FRAMES, 40); ok,f1 = c.read()
g = lambda f: cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
print("SSIM same frame:", round(ssim(g(f0), g(f0)),3), "| different cut:", round(ssim(g(f0), g(f1)),3))
