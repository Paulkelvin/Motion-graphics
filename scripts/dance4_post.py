import cv2,numpy as np,subprocess
src,out="out/dance4_fix.mp4","out/dance4_final.mp4"
cap=cv2.VideoCapture(src);W,H=1080,1920
fl="format=gbrp,split[a][b];[b]curves=all='0/0 0.6/0.6 1/1',gblur=sigma=30[g];[a][g]blend=all_mode=screen:all_opacity=0.18,noise=alls=2,format=yuv420p"
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-i","out/dance4_sound.wav","-vf",fl,"-c:v","libx264","-crf","21","-maxrate","11M","-bufsize","22M","-c:a","aac","-b:a","192k","-af","acompressor=threshold=-26dB:ratio=2.5:attack=20:release=300:makeup=2,volume=5dB,alimiter=limit=0.83:level=disabled","-shortest",out],stdin=subprocess.PIPE)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);cx,cy=W*0.5,H*0.47
i=0
while True:
    ok,im=cap.read()
    if not ok:break
    t=i/30
    k=max(max(0,1-abs(t-4.28)/0.7),max(0,1-abs(t-19.55)/0.7))**1.5
    if k>0.01:
        acc=np.zeros_like(im,np.float32);n=10
        for j in range(n):
            s=1+0.09*k*j/(n-1)
            M=cv2.getRotationMatrix2D((cx,cy),0,s);acc+=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        im=(acc/n).astype(np.uint8)
    p.stdin.write(im.tobytes());i+=1
p.stdin.close();p.wait();print(i)
