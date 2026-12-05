"""Skin surface map for Unreal, as game skin shaders use (one constant roughness made the lid rims glint like wet plastic).
R = roughness, G = specular, B = how much light scatters under the skin. Base values everywhere; along both lid margins and in the inner-corner pocket the skin goes matte, low-specular and scatters less
(the wet look there belongs to the tear line layer, and strong scatter in the pocket lit it pink).  out: l5_groom/skin_rough.png (groom_ue_skin.py uses it when present)"""
import os, json, numpy as np, cv2
from scipy.spatial import cKDTree
BASE = (0.56, 0.30, 1.0); RIM = (float(os.environ.get("RIM_ROUGH", 0.92)), float(os.environ.get("RIM_SPEC", 0.03)), float(os.environ.get("RIM_SSS", 0.45)))
D0, D1 = float(os.environ.get("RIM_D0", 0.0012)), float(os.environ.get("RIM_D1", 0.0040)); CR = float(os.environ.get("CORNER_R", 0.007)); S = 2048
g = np.load("l4_skin/head_uv.npz", allow_pickle=True); V, T, UV, M = g["V"].astype(float), g["T"], g["UV"], g["M"]
c_ = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]] / 100
Nt = np.load("l3_eyes/dna_fit54t_neutral.npz"); Nu = np.load("l3_eyes/dna_fit54u_neutral.npz"); Pt = c_(Nt["P_head_lod0_mesh"].astype(float)); Pu = c_(Nu["P_head_lod0_mesh"].astype(float))
F = np.where(M == 0)[0]; hv = np.unique(T[F]); dd, ix = cKDTree(Pt).query(V[hv]); X = V.copy(); X[hv] = Pu[ix]      # head points on the fit54u lid shape
E = c_(Nu["P_eyeEdge_lod0_mesh"].astype(float)); d, _ = cKDTree(E).query(X[hv]); ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
w = 1 - ss(d, D0, D1)
for sg in (-1, 1):
    e = E[np.sign(E[:, 0]) == sg]; k = e[np.argmin(np.abs(e[:, 0]))]; w = np.maximum(w, 1 - ss(np.linalg.norm(X[hv] - k, axis=1), CR * 0.5, CR))
W = np.zeros(len(V)); W[hv] = w; img = np.zeros((S, S), np.float32)
for f in F[W[T[F]].max(1) > 0.01]:
    cv2.fillConvexPoly(img, np.round(np.c_[UV[f][:, 0] * S, (1 - UV[f][:, 1]) * S]).astype(np.int32), float(W[T[f]].mean()))
img = cv2.GaussianBlur(img, (0, 0), 1.5)[..., None]; out = (1 - img) * np.array(BASE) + img * np.array(RIM)
SC = float(os.environ.get("SCALP_SSS", 1.0))      # scatter under the scalp shading: full scatter there turned the hair-shadowed hairline skin into a saturated red band
if SC < 1:
    hi = cv2.imread("l5_groom/skin_groom_prehue.png").astype(np.float32).mean(2); ba = cv2.imread("l5_groom/skin_brows.png").astype(np.float32).mean(2)
    sd = cv2.GaussianBlur(np.clip((1 - hi / np.maximum(ba, 1)) * 4, 0, 1), (0, 0), 6); sd = cv2.resize(sd, (S, S)); out[..., 2] *= 1 - (1 - SC) * sd
cv2.imwrite("l5_groom/skin_rough.png", np.clip(out[..., ::-1] * 255, 0, 255).astype(np.uint8))
print(json.dumps(dict(map_resid_mm=round(float(dd.max() * 1000), 3), rim_verts=int((w > 0.5).sum()), px=int((img > 0.5).sum()))))
