"""Hair sub-problem: mark skin vertices whose pixels in the calibrated frames are hair (dark, low-chroma), so the depth
term skips them: the sensor measures the hair surface there, not the scalp. usage: python l1_fit/hairmask.py fit.npz tag"""
import sys, json, cv2, numpy as np, scipy.sparse as sp
D = "TwinProject/Content/Twin6c/MetaHumanCaptureSourceSync_3_Ingested/20261202_MySlate_6/Video_Frames/"
b = np.load("l1_fit/base.npz"); F, FM = b["F"], b["FM"]; Fs = F[FM == 0]; V = np.load(sys.argv[1])["V"]; n = len(V); views = json.load(open("l1_fit/all_views.json"))
fn = np.cross(V[Fs[:, 1]] - V[Fs[:, 0]], V[Fs[:, 2]] - V[Fs[:, 0]]); N = np.zeros((n, 3)); [np.add.at(N, Fs[:, k], fn) for k in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
ZB = V[np.load('l1_fit/lid_targets.npz')['idx'], 2].max() + 0.015; hair = np.zeros(n); seen = np.zeros(n); tiles = []
for fr in (66, 58, 74, 438, 418, 254, 242):
    v = views[str(fr)]; R, t = np.array(v["R"]), np.array(v["t"]); fx, fy, cx, cy = v["K"]; im = cv2.imread(f"{D}video_{fr:06d}.jpg"); H, W = im.shape[:2]
    lab = cv2.cvtColor(cv2.GaussianBlur(im, (7, 7), 0), cv2.COLOR_BGR2LAB).astype(float); Xc = (V - t) @ R; u = np.round(Xc[:, 0] / Xc[:, 2] * fx + cx).astype(int); w = np.round(Xc[:, 1] / Xc[:, 2] * fy + cy).astype(int)
    facing = ((N @ R)[:, 2] < -0.35) & (u >= 0) & (u < W) & (w >= 0) & (w < H); i = np.where(facing)[0]; px = lab[w[i], u[i]]
    cheek = np.median(px[np.abs(V[i, 2] - np.median(V[i, 2])) < 0.02], 0); hp = (px[:, 0] < float(__import__("os").environ.get("HAIRT", 0.6)) * cheek[0]) & (V[i, 2] > ZB)  # dark and above the brows
    hair[i] += hp; seen[i] += 1
    if fr in (66, 438, 254):
        vis = im.copy()
        for k in i[hp]: cv2.circle(vis, (u[k], w[k]), 1, (0, 0, 255), -1)
        tiles.append(cv2.resize(vis, (360, 640)))
m = (hair / np.maximum(seen, 1) > 0.34) & (seen > 0); E = np.vstack([Fs[:, [0, 1]], Fs[:, [1, 2]], Fs[:, [2, 0]]]); A = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)).tocsr(); A = A + A.T
for _ in range(int(__import__("os").environ.get("HAIRD", 3))): m = m | (A @ m > 0)
sys.path.insert(0, "gates"); import face_metrics as fm; from scipy.spatial import cKDTree
bl = np.load(sys.argv[1])["lm_idx"]; br = bl[fm.L_BROW + fm.R_BROW]; m &= cKDTree(V[br[br >= 0]]).query(V)[0] > 0.012  # brows are dark but are real scanned skin
np.save("l1_fit/hair_v.npy", m); cv2.imwrite(f"l1_fit/hairmask_{sys.argv[2]}.jpg", np.hstack(tiles)); print("hair verts", int(m.sum()))
