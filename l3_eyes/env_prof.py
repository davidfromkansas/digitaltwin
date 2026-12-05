"""front-view envelope depth profile above the lid (cm, relative to eye centre) for a neutral npz; a dip = groove. args: npz"""
import numpy as np, sys
a=np.load('l3_eyes/dna_fit54t_neutral.npz');b=np.load(sys.argv[1]);X=b['P_head_lod0_mesh'].astype(float);F=a['F_head_lod0_mesh']
for nm in ('Left','Right'):
    E=a['P_eye%s_lod0_mesh'%nm];c=(E.min(0)+E.max(0))/2;mx=0
    for off in (-1.6,-1.2,-0.8,-0.4,0,0.4,0.8,1.2,1.6):
        x=c[0]+off;T=X[F];m=(T[:,:,0].min(1)<=x)&(T[:,:,0].max(1)>=x)&(T[:,:,2].max(1)>c[2])&(np.abs(T[:,:,1].mean(1)-c[1])<2.2);ys=np.arange(-0.2,1.6,0.05);z=np.full(len(ys),-9.)
        for t in T[m]:
            pts=[]
            for i in range(3):
                p,q=t[i],t[(i+1)%3]
                if (p[0]-x)*(q[0]-x)<=0 and p[0]!=q[0]: w=(x-p[0])/(q[0]-p[0]);pts.append(p+w*(q-p))
            if len(pts)>=2:
                p,q=pts[0],pts[1];lo,hi=sorted((p[1],q[1]))
                for k,y in enumerate(ys+c[1]):
                    if lo<=y<=hi and hi>lo: z[k]=max(z[k],p[2]+(y-p[1])/(q[1]-p[1])*(q[2]-p[2]))
        zr=z-c[2];v=zr>0.6;d2=np.where(v[2:]&v[1:-1]&v[:-2],zr[2:]+zr[:-2]-2*zr[1:-1],0);mx=max(mx,d2.max())
        print(nm,off,' '.join('  . ' if q<-5 else f"{q:4.2f}" for q in zr), '| max concavity %.3f'%d2.max())
