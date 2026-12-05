python l3_eyes/xsec2.py l3_eyes/_xsec2.png l3_eyes/dna_fit54t_neutral.npz l3_eyes/dna_fit54u_neutral.npz
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python l3_eyes/clay.py -- l3_eyes/dna_fit54u_neutral.npz C:/Users/Administrator/repos/metahuman-twin/l3_eyes/_clay_u.png 2>&1 | grep -i -E "error" | head -3; python -c "
import cv2,numpy as np
a=cv2.imread('l3_eyes/_xsec2.png')[:, 1290:]; b=cv2.imread('l3_eyes/_clay_u.png'); a=cv2.resize(a,(1000,int(a.shape[0]*1000/a.shape[1]))); cv2.imwrite('l3_eyes/_mem.jpg',np.vstack([a,b]))"
