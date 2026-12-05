"""cross-sections (y up, z forward) of the head mesh through the upper lid at several x offsets. args: out.png npz..."""
import sys, numpy as np, cv2
T = np.load('l3_eyes/dna_fit54t_neutral.npz'); F = T['F_head_lod0_mesh']; E = T['P_eyeLeft_lod0_mesh']; c = (E.min(0) + E.max(0)) / 2
offs = [-1.2, -0.6, 0, 0.6, 1.2]; S = 260; im = np.full((S * 2, S * len(offs) * (len(sys.argv) - 2), 3), 255, np.uint8)
for j, f in enumerate(sys.argv[2:]):
    X = np.load(f)['P_head_lod0_mesh'].astype(float); tri = X[F[:, :3]] if F.shape[1] >= 3 else None
    near = (np.abs(tri[:, :, 1] - c[1]).min(1) < 2.5) & (np.abs(tri[:, :, 0] - c[0]).min(1) < 2) & (tri[:, :, 2].max(1) > c[2] - 0.5); tri = tri[near]
    for i, o in enumerate(offs):
        x0 = c[0] + o; ox = (j * len(offs) + i) * S
        for t in tri:
            d = t[:, 0] - x0; pts = []
            for a, b in ((0, 1), (1, 2), (2, 0)):
                if d[a] * d[b] < 0: w = d[a] / (d[a] - d[b]); pts.append(t[a] + w * (t[b] - t[a]))
            if len(pts) == 2:
                q = [(int(ox + (p[2] - c[2] - 0.6) * S / 1.3), int(S * 2 - (p[1] - c[1] + 0.6) * S / 1.3)) for p in pts]; cv2.line(im, q[0], q[1], (0, 0, 0), 1, cv2.LINE_AA)
        cv2.putText(im, f"{'tu'[j]} x{o:+.1f}", (ox + 5, 15), 0, .45, (0, 0, 200), 1); cv2.line(im, (ox, 0), (ox, S * 2), (200, 200, 200), 1)
cv2.imwrite(sys.argv[1], im)
