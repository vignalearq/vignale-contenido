import cv2, numpy as np, json, subprocess
from scipy.ndimage import gaussian_filter1d
Hs=[np.array(h) for h in json.load(open('homs.json'))]
raw=subprocess.run(['ffmpeg','-v','error','-ss','20.20','-t','4.30','-i','b/IMG_0600.mp4','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,1920,1080)
ref=cv2.imread('ref21.png',0); tpl=ref[412:532,800:960]
def T(dx,dy): return np.array([[1,0,dx],[0,1,dy],[0,0,1.]])
D=np.zeros((len(fr),2)); Q=np.zeros(len(fr))
for it in range(3):
    for i,g in enumerate(fr):
        H=Hs[i]@T(*D[i])
        inv=cv2.warpPerspective(g,np.linalg.inv(H),(1080,1920))
        m=100; win=inv[412-m:532+m,800-m:960+m]
        r=cv2.matchTemplate(win,tpl,cv2.TM_CCOEFF_NORMED); _,mv,_,ml=cv2.minMaxLoc(r)
        if mv>0.8: D[i]+= [ml[0]-m, ml[1]-m]
        Q[i]=mv
    print(it, np.round(D[::8,0]),np.round(Q[::8],2))
# frames with poor match: hold
good=Q>0.8
idx=np.arange(len(fr))
for k in (0,1): D[:,k]=np.interp(idx,idx[good],D[good,k])
D=gaussian_filter1d(D,1.5,axis=0)
out=[(Hs[i]@T(*D[i])).tolist() for i in range(len(fr))]
json.dump(out,open('homs3.json','w'))
