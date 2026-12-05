import bpy, numpy as np, sys, os
D, out, a, b, st = sys.argv[-5], sys.argv[-4], int(sys.argv[-3]), int(sys.argv[-2]), int(sys.argv[-1])
for f in range(a, b, st):
    p = f"{out}/depth_{f}.npy"
    if os.path.exists(p): continue
    im = bpy.data.images.load(f"{D}/Depth_Frames/depth_{f:06d}.exr"); w, h = im.size
    d = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, im.channels)[::-1, :, 0]; np.save(p, d.astype(np.float16)); bpy.data.images.remove(im)
print("DUMPED")
