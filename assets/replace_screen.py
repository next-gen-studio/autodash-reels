# usage: python3 replace_screen.py SRC.mp4 OUT.mp4 OVERLAY.png T0 T1 [T0 T1 ...]
# Finds the phone screen (blue/purple competitor app or wallpaper) in each frame between T0..T1
# and covers it with OVERLAY (e.g. the Car Widgets: AutoDash App Store page), warped to the screen,
# keeping fingers (skin pixels) on top. Audio is copied. User rule 16 Dec 2026.
import cv2, sys, subprocess, numpy as np
src,out,ovp=sys.argv[1:4]; R=[(float(a),float(b)) for a,b in zip(sys.argv[4::2],sys.argv[5::2])]
ov=cv2.imread(ovp)
cap=cv2.VideoCapture(src); fps=cap.get(5); W,H=int(cap.get(3)),int(cap.get(4))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-i',src,'-map','0:v','-map','1:a?','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-c:a','copy',out],stdin=subprocess.PIPE)
prev=None; n=0; miss=[]
def order(q):
    q=q[np.argsort(q[:,1])]; t=q[:2][np.argsort(q[:2,0])]; b=q[2:][np.argsort(q[2:,0])]
    return np.float32([t[0],t[1],b[1],b[0]])
while True:
    ok,f=cap.read()
    if not ok: break
    t=n/fps; n+=1
    if not any(a<=t<=b for a,b in R): prev=None; p.stdin.write(f.tobytes()); continue
    hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); h,s,v=cv2.split(hsv)
    m=((h>=100)&(h<=165)&(s>35)&(v>45)).astype(np.uint8)
    m[:int(H*0.30)]=0
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))
    c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    c=[x for x in c if cv2.contourArea(x)>W*H*0.02]
    if not c:
        miss.append(round(t,2)); q=prev
    else:
        x=max(c,key=cv2.contourArea); hull=cv2.convexHull(x)
        q=order(cv2.boxPoints(cv2.minAreaRect(hull)).astype(np.float32))
        if prev is not None: q=0.6*q+0.4*prev
    if q is None: p.stdin.write(f.tobytes()); continue
    prev=q
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[ov.shape[1],0],[ov.shape[1],ov.shape[0]],[0,ov.shape[0]]]),q)
    warp=cv2.warpPerspective(ov,M,(W,H))
    a=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(a,q.astype(np.int32),255)
    skin=((h<=25)|(h>=170))&(s>30)&(s<180)&(v>90)
    skin=cv2.morphologyEx(skin.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    # keep only skin blobs that reach outside the screen (real fingers), not orange UI bits
    outside=cv2.erode(255-a,np.ones((15,15),np.uint8))
    k,lab,st,_=cv2.connectedComponentsWithStats(skin)
    hit=np.unique(lab[(outside>0)&(skin>0)])
    keep=np.isin(lab,[i for i in hit if i>0 and st[i,4]>800])
    a[keep]=0
    a=cv2.GaussianBlur(a,(0,0),2).astype(np.float32)[...,None]/255
    f=(f*(1-a)+warp*a).astype(np.uint8)
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print('frames',n,'missed',miss[:40],len(miss))
