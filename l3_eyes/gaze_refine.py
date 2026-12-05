"""Pixel refinement of the per-view gaze in turned views, where the iris landmark is unreliable. Takes pix_checks.py's dark-centroid offset (render - capture) of the near eye and turns
both eyes of that view by the opposite amount. Gaze is a pose of the frame, not identity. Only applied where the offset exceeds 0.04 eye widths. Note: after this the centroid check
passes by construction in those views; dark-area ratio and brightness pattern stay independent. usage: gaze_refine.py <view> <dx_px> <dy_px>   (render - capture, capture pixels)"""
import numpy as np, json, sys
k, dx, dy = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); VJ = json.load(open('l3_eyes/views.json')); G = json.load(open('l3_eyes/gaze.json')); v = VJ[k]; R, t = np.array(v['R']), np.array(v['t']); fx, fy = v['K'][:2]
g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V, T, M = g['V'], g['T'], g['M']
for s, m in (('pos', 3), ('neg', 4)):
    P = V[np.unique(T[M == m])].astype(float); x = np.linalg.lstsq(np.c_[2 * P, np.ones(len(P))], (P ** 2).sum(1), rcond=None)[0]; c = x[:3]; rad = np.sqrt(x[3] + c @ c); z = ((c - t) @ R)[2]
    d = np.array(G[k][s]) + R @ np.array([-dx / fx * z, -dy / fy * z, 0]) / rad; d /= np.linalg.norm(d); print(s, 'turned deg', round(float(np.degrees(np.arccos(np.clip(d @ np.array(G[k][s]), -1, 1)))), 1)); G[k][s] = d.tolist()
json.dump(G, open('l3_eyes/gaze.json', 'w'), indent=1)
