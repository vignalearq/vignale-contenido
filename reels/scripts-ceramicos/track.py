import cv2, numpy as np, subprocess, json
from scipy.ndimage import gaussian_filter1d
W,H=1080,1920
orb=cv2.ORB_create(5000); bf=cv2.BFMatcher(cv2.NORM_HAMMING)
def feats(g):
    mask=np.full(g.shape,255,np.uint8)
    dark=(g<150).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(dark)
    big=np.zeros_like(dark)
    for i in range(1,n):
        if st[i,4]>40000: big[lab==i]=1
    big=cv2.dilate(big,np.ones((61,61),np.uint8)); mask[big>0]=0
    return orb.detectAndCompute(g,mask)
def hom(a,b):
    (ka,da),(kb,db)=a,b
    ms=[m for m,n in bf.knnMatch(da,db,k=2) if m.distance<0.75*n.distance]
    if len(ms)<12: return None,0
    s=np.float32([ka[m.queryIdx].pt for m in ms]); d=np.float32([kb[m.trainIdx].pt for m in ms])
    Hm,mk=cv2.findHomography(s,d,cv2.RANSAC,3.0)
    return Hm,(int(mk.sum()) if mk is not None else 0)
raw=subprocess.run(['ffmpeg','-v','error','-ss','20.20','-t','4.30','-i','b/IMG_0600.mp4','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W)
F=[feats(g) for g in fr]
R=feats(cv2.cvtColor(cv2.imread('ref21.png'),cv2.COLOR_BGR2GRAY))
n=len(fr); Hs=[None]*n
for i in range(n):
    Hd,ni=hom(R,F[i])
    if Hd is not None and ni>300: Hs[i]=Hd
# encadenar desde el último bueno
for i in range(1,n):
    if Hs[i] is None or (i>60 and Hs[i-1] is not None and np.abs(Hs[i][:2,2]-Hs[i-1][:2,2]).max()>80):
        Hc,ni=hom(F[i-1],F[i])
        if Hc is not None and Hs[i-1] is not None: Hs[i]=Hc@Hs[i-1]
for i in range(n-2,-1,-1):
    if Hs[i] is None and Hs[i+1] is not None:
        Hc,ni=hom(F[i+1],F[i]); Hs[i]=Hc@Hs[i+1]
C=np.float32([[0,300],[1080,300],[1080,1300],[0,1300]]).reshape(-1,1,2)
pts=np.array([cv2.perspectiveTransform(C,np.array(h)).reshape(-1) for h in Hs])
pts=gaussian_filter1d(pts,2.0,axis=0)
out=[cv2.getPerspectiveTransform(C.reshape(4,2),p.reshape(4,2).astype(np.float32)).tolist() for p in pts]
json.dump(out,open('homs.json','w'))
P=np.float32([[20,405],[880,472]]).reshape(-1,1,2)
for i in range(0,n,8): print(i, cv2.perspectiveTransform(P,np.array(out[i])).reshape(-1).round())
