"""After the rig's part-blink the lid plate slides out from under the brow fold and shows as a crease. Carry the fold and the skin above it down with the lid
(each point ends up moved by w(height above the lid margin) x the margin's own blink movement at that x), so the lid stays hooded and smooth to the brow.
args: neutral.npz posed.npz out.npz"""
import sys, json, numpy as np
N = np.load(sys.argv[1]); d = dict(np.load(sys.argv[2])); P = json.load(open("l3_eyes/eye_corners.json"))
h0, h1 = P.get("hood_h0", 0.3), P.get("hood_h1", 1.6); k = P.get("hood_k", 1.0)
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
X0 = N["P_head_lod0_mesh"].astype(float); X1 = d["P_head_lod0_mesh"].astype(float); rep = {}
for eye in ("eyeLeft", "eyeRight"):
    E = N[f"P_{eye}_lod0_mesh"]; c = (E.min(0) + E.max(0)) / 2; D = X1 - X0
    up = (np.abs(X0[:, 0] - c[0]) < 2.6) & (X0[:, 1] > c[1]) & (X0[:, 1] < c[1] + 1.6) & (X0[:, 2] > c[2])
    xs = np.linspace(-2.4, 2.4, 49); M = np.zeros((len(xs), 3)); ym = np.zeros(len(xs))
    for i, x in enumerate(xs):
        s = np.where(up & (np.abs(X0[:, 0] - c[0] - x) < 0.12))[0]
        if len(s): j = s[np.argmax(-D[s, 1])]; M[i] = D[j]; ym[i] = X0[j, 1]
        else: ym[i] = c[1]
    ker = np.exp(-0.5 * (np.arange(-4, 5) / 1.5) ** 2); ker /= ker.sum()
    M = np.stack([np.convolve(np.pad(M[:, a], 4, mode="edge"), ker, "valid") for a in range(3)], 1); ym = np.convolve(np.pad(ym, 4, mode="edge"), ker, "valid")
    Ex = None
    for key in ["P_head_lod0_mesh"] + [k_ for k_ in d if k_.startswith("P_head_lod") and k_ != "P_head_lod0_mesh"]:
        A = N[key].astype(float); B = d[key].astype(float); x = A[:, 0] - c[0]
        r = (np.abs(x) < 2.6) & (A[:, 2] > c[2])
        m = np.stack([np.interp(x, xs, M[:, a]) for a in range(3)], 1); h = A[:, 1] - np.interp(x, xs, ym)
        xf = 1 - ss(np.abs(x), P.get("hood_x0", 1.9), P.get("hood_x1", 2.5))
        w = k * (1 - ss(h, h0, h1)) * ss(h, -0.02, 0.05) * r * xf; own = np.clip(-(B - A)[:, 1] / np.maximum(-m[:, 1], 1e-6), 0, 1)
        f = np.clip(w - own, 0, 1); B += f[:, None] * m; hood = (own < 0.5) & (w > 0) & (h > 0.02)
        if Ex is None:      # how far the fold can still come down at each x: its lowest point stops hood_clear above the (lowered) lid margin, so the lid plate is covered but lash roots are not buried
            Ex = np.zeros(len(xs))
            for i, xb in enumerate(xs):
                q = hood & (np.abs(x - xb) < 0.12)
                if q.any(): Ex[i] = np.clip(B[q, 1].min() - (ym[i] + M[i, 1] + P.get("hood_clear", 0.035)), 0, P.get("hood_extra", 0.2))
            Ex = np.convolve(np.pad(Ex, 4, mode="edge"), ker, "valid")
        e = np.interp(x, xs, Ex) * (1 - ss(h, P.get("hood_e0", 0.3), P.get("hood_e1", 1.8))) * (1 - ss(own, 0.4, 0.8)) * (w > 0) * xf
        B[:, 1] -= e; B[:, 2] += P.get("hood_fwd", 0.35) * e; d[key] = B.astype(np.float32)
        if key == "P_head_lod0_mesh": rep[eye] = dict(fold_drop_mm=[round(float(v) * 10, 2) for v in Ex[::8]], margin_drop_mm=round(float(-M[:, 1].min()) * 10, 2), carried=int((f > 0.02).sum()), extra_mm_max=round(float((f * np.linalg.norm(m, axis=1)).max()) * 10, 2))
np.savez_compressed(sys.argv[3], **d); print(json.dumps(rep))
