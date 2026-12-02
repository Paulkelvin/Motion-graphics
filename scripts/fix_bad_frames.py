"""Find frames that the software renderer drew badly (tiled / half-drawn) by comparing each frame with the average of its neighbours, re-render just those frames as stills, and write a patched copy.
Usage: python scripts/fix_bad_frames.py rendered.mp4 patched.mp4 CompositionId   (run from the repo root; needs remotion-app)"""
import cv2,numpy as np,subprocess,sys,os
import argparse
ap=argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("out"); ap.add_argument("comp"); args=ap.parse_args()
src=args.src
def frames(path):
    cap=cv2.VideoCapture(path); out=[]
    while True:
        ok,im=cap.read()
        if not ok: break
        out.append(im)
    return out
F=frames(src); W,H=F[0].shape[1],F[0].shape[0]
def ev(F):
    m=[cv2.resize(x,(320,180)).astype(np.float32) for x in F]
    return np.array([0]+[np.abs(m[i]-(m[i-1]+m[i+1])/2).mean() for i in range(1,len(m)-1)]+[0])
for it in range(4):
    m=[cv2.resize(x,(160,90)).astype(np.float32) for x in F]
    bad=[i for i in range(1,len(F)-1) if (lambda d1,d2,d0: d1>3*max(d0,1.0) and d2>3*max(d0,1.0) and d1>4)(np.abs(m[i]-m[i-1]).mean(),np.abs(m[i]-m[i+1]).mean(),np.abs(m[i+1]-m[i-1]).mean())]
    e=ev(F)
    print("iter",it,"suspects",bad)
    if not bad: break
    for i in bad:
        for t in range(3):
            subprocess.run(["npx","remotion","still","src/index.ts",args.comp,f"../out/fix/g_{i}.png",f"--frame={i}","--gl=swangle"],cwd="remotion-app",capture_output=True)
            im=cv2.imread(f"out/fix/g_{i}.png")
            a=cv2.resize(F[i-1],(320,180)).astype(np.float32); b=cv2.resize(F[i+1],(320,180)).astype(np.float32); c=cv2.resize(im,(320,180)).astype(np.float32)
            if np.abs(c-(a+b)/2).mean()<0.5*e[i]: F[i]=im; break
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-crf","10","-preset","fast","-pix_fmt","yuv420p",args.out],stdin=subprocess.PIPE)
for x in F: p.stdin.write(x.tobytes())
p.stdin.close(); p.wait(); print("final max e",round(float(ev(F).max()),2))
