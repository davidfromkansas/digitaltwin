"""nose cross-sections: cloud (green), base (grey), fit (red). usage: python l1_fit/slices.py fit.npz out.jpg"""
import sys, numpy as np, cv2
f=np.load(sys.argv[1]); V,V0,bl=f["V"],f["V0"],f["lm_idx"]
b=np.load("l1_fit/base.npz"); Fs=b["F"][b["FM"]==0]; Q=np.load("l1_fit/fused_cloud.npy").astype(float); tip=V[bl[1]]
rng=np.random.default_rng(0); w=rng.random((len(Fs)*10,3)); w/=w.sum(1,keepdims=True); T=np.repeat(Fs,10,0); M=(V[T]*w[:,:,None]).sum(1); M0=(V0[T]*w[:,:,None]).sum(1)
S=11000; pan=[]
def sl(ax,val,a,b_,c,title):
    im=np.full((480,480,3),255,np.uint8)
    for P,col in ((Q,(0,160,0)),(M0,(200,200,200)),(M,(0,0,255))):
        p=P[np.abs(P[:,ax]-val)<0.0005]; u=((p[:,a]-c[a])*S+240).astype(int); v=(240-(p[:,b_]-c[b_])*S).astype(int); k=(u>=0)&(u<480)&(v>=0)&(v<480); im[v[k],u[k]]=col
    cv2.putText(im,title,(5,15),0,0.4,(0,0,0),1); pan.append(im)
for dz in (0.010,0.005,0.0,-0.004,-0.008): sl(2,tip[2]+dz,0,1,tip+[0,0.012,0],f"horizontal z=tip{dz*1000:+.0f}mm")
for dx in (0,0.007,-0.007,0.013,-0.013): sl(0,tip[0]+dx,1,2,tip+[0,0.012,-0.004],f"sagittal x=tip{dx*1000:+.0f}mm (right=back)")
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(pan[:5]),np.hstack(pan[5:])]))
