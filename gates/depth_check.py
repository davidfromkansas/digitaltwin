import bpy, numpy as np, sys
D=sys.argv[-2]; out=sys.argv[-1]
for f in (65,201,429,265,495):
    im=bpy.data.images.load(f"{D}/Depth_Frames/depth_{f:06d}.exr")
    w,h=im.size; a=np.array(im.pixels[:],dtype=np.float32).reshape(h,w,im.channels)[::-1]
    d=a[:,:,0]
    v=d[(d>0)&np.isfinite(d)]
    print("DEPTH",f,(w,h),im.channels,"valid%",round(100*len(v)/d.size,1),"pct",np.percentile(v,[1,5,50,95]).round(2).tolist() if len(v) else None)
    np.save(f"{out}/depth_{f}.npy",d)
