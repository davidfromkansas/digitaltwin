"""Close-up of both eyes, capture left / render right, same pixel box. usage: zoom.py <render_dir> <view> <out.jpg>"""
import cv2, numpy as np, sys
sys.path.insert(0,'l4_skin'); sys.path.insert(0,'gates'); import common as cm; from face_metrics import detect_landmarks
k=int(sys.argv[2]); cap=cv2.imread(f"{cm.D}/video_{k:06d}.jpg"); P=detect_landmarks(cap); r=cv2.imread(f'{sys.argv[1]}/view_{k}.png'); out=[]
for a,b in ((33,133),(362,263)):
    c=P[[a,b]].mean(0); w=abs(P[a,0]-P[b,0])*0.8; x0,x1,y0,y1=[int(v) for v in (c[0]-w,c[0]+w,c[1]-w*0.6,c[1]+w*0.6)]
    out.append(np.hstack([cv2.resize(cap[y0:y1,x0:x1],(640,480),interpolation=cv2.INTER_CUBIC), cv2.resize(r[2*y0:2*y1,2*x0:2*x1],(640,480),interpolation=cv2.INTER_AREA)]))
cv2.imwrite(sys.argv[3],np.vstack(out))
