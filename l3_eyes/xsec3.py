import sys, numpy as np, cv2
T = np.load('l3_eyes/dna_fit54t_neutral.npz'); F = T['F_head_lod0_mesh']; E = T['P_eyeLeft_lod0_mesh']; c = (E.min(0) + E.max(0)) / 2; X = T['P_head_lod0_mesh'].astype(float)
D = [np.load(f'l3_eyes/_mem_dbg_{i}.npz') for i in (0, 1)]; D = D[1]
S = 700; offs = [0.7, 1.1, 1.5]; im = np.full((S, S * 3, 3), 255, np.uint8); U = np.load('l3_eyes/dna_fit54u_neutral.npz')['P_head_lod0_mesh'].astype(float); triu = U[F[:, :3]]; triu = triu[(np.abs(triu[:, :, 1] - c[1]).min(1) < 2.5) & (np.abs(triu[:, :, 0] - c[0]).min(1) < 2)]; tri = X[F[:, :3]]; tri = tri[(np.abs(tri[:, :, 1] - c[1]).min(1) < 2.5) & (np.abs(tri[:, :, 0] - c[0]).min(1) < 2)]
pr = lambda p, ox: (int(ox + (p[2] - c[2] - 0.7) * S / 0.6), int(S - (p[1] - c[1] - 0.1) * S / 0.6))
for i, o in enumerate(offs):
    x0 = c[0] + o
    for t in tri:
        d = t[:, 0] - x0; pts = [t[a] + d[a] / (d[a] - d[b]) * (t[b] - t[a]) for a, b in ((0, 1), (1, 2), (2, 0)) if d[a] * d[b] < 0]
        if len(pts) == 2: cv2.line(im, pr(pts[0], i * S), pr(pts[1], i * S), (0, 0, 0), 1, cv2.LINE_AA)
    for t in triu:
        d = t[:, 0] - x0; pts = [t[a] + d[a] / (d[a] - d[b]) * (t[b] - t[a]) for a, b in ((0, 1), (1, 2), (2, 0)) if d[a] * d[b] < 0]
        if len(pts) == 2: cv2.line(im, pr(pts[0], i * S), pr(pts[1], i * S), (200, 120, 0), 1, cv2.LINE_AA)
    for v in np.where(np.abs(X[:, 0] - x0) < 0.09)[0]:
        col = (0, 0, 255) if D['pk'][v] and D['hidn'][v] else (0, 160, 255) if D['pk'][v] and D['deep'][v] else (0, 200, 0) if D['pk'][v] else (255, 0, 0) if D['deep'][v] else (255, 0, 255) if D['inner'][v] else (160, 160, 160)
        q = pr(X[v], i * S)
        if i * S <= q[0] < (i + 1) * S: cv2.circle(im, q, 4, col, -1)
    ylv = np.interp(o, (X[:, 0] - c[0])[np.argsort(X[:, 0])], D['yl'][np.argsort(X[:, 0])]); 
cv2.imwrite('l3_eyes/_xsec3.png', im)
