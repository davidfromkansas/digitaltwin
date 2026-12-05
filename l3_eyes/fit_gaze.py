"""Per-view gaze for the eye renders. Gaze is a pose of the frame, not part of his identity, so it is fitted per view like the head pose:
the eye nearer the camera is turned so its iris centre projects onto the capture's iris landmark; the far eye (whose landmark is unreliable at a turned head)
looks at the same point, at the camera's distance along that line of sight (was a fixed 26 cm, which crossed the eyes about 13 deg). In near-frontal views
(yaw under 15 deg) each eye is fitted to its own iris landmark. Writes l3_eyes/gaze.json {view: {"pos": dir for the x>0 eye, "neg": dir for the x<0 eye, "off_axis_deg": angle between
the near eye's gaze and the direction to the camera}}. usage: fit_gaze.py"""
import cv2, numpy as np, json, sys
sys.path.insert(0, 'l4_skin'); sys.path.insert(0, 'gates'); import common as cm; from face_metrics import detect_landmarks
VJ = json.load(open('l3_eyes/views.json')); g = np.load('l4_skin/head_uv.npz', allow_pickle=True); V, T, M = g['V'], g['T'], g['M']; E = {}; out = {}
for s, m in (('pos', 3), ('neg', 4)):
    P = V[np.unique(T[M == m])].astype(float); x = np.linalg.lstsq(np.c_[2 * P, np.ones(len(P))], (P ** 2).sum(1), rcond=None)[0]; c = x[:3]; E[s] = (c, np.sqrt(x[3] + c @ c))
for k, v in VJ.items():
    P = detect_landmarks(cv2.imread(f"{cm.D}/video_{int(k):06d}.jpg")); R, t = np.array(v['R']), np.array(v['t']); fx, fy, cx, cy = v['K']; cand = []
    for ci, corn in ((468, (33, 133)), (473, (263, 362))):
        ray = R @ np.array([(P[ci][0] - cx) / fx, (P[ci][1] - cy) / fy, 1.0]); ray /= np.linalg.norm(ray)
        for s, (c, rad) in E.items():   # line of sight through the landmark, intersected with this eyeball's sphere (near hit)
            oc = t - c; b = oc @ ray; disc = b * b - (oc @ oc - rad * rad)
            if disc > 0: cand.append((np.linalg.norm(P[corn[0]] - P[corn[1]]), s, (t + (-b - np.sqrt(disc)) * ray - c) / rad))
    w, s, d = max(cand, key=lambda q: q[0]); c, rad = E[s]; tgt = c + np.linalg.norm(t - c) * d; o = {s: d.tolist()}; s2 = 'neg' if s == 'pos' else 'pos'; d2 = tgt - E[s2][0]; o[s2] = (d2 / np.linalg.norm(d2)).tolist()
    if abs(v.get('yaw', 99)) < 15:      # near-frontal: both iris landmarks are reliable, so each eye is fitted to its own (the hit nearest that eye's projected centre)
        for ci in (468, 473):
            ray = R @ np.array([(P[ci][0] - cx) / fx, (P[ci][1] - cy) / fy, 1.0]); ray /= np.linalg.norm(ray); hit = []
            for s_, (c_, rad_) in E.items():
                oc = t - c_; b_ = oc @ ray; disc = b_ * b_ - (oc @ oc - rad_ * rad_)
                if disc > 0: hit.append((disc, s_, (t + (-b_ - np.sqrt(disc)) * ray - c_) / rad_))
            if hit: _, s_, d_ = max(hit, key=lambda q: q[0]); o[s_] = d_.tolist()
    tc = (t - c) / np.linalg.norm(t - c); o['off_axis_deg'] = round(float(np.degrees(np.arccos(np.clip(d @ tc, -1, 1)))), 1); out[k] = o; print(k, round(v.get('yaw', 0), 1), 'near eye', s, 'gaze off camera axis', o['off_axis_deg'], 'deg')
json.dump(out, open('l3_eyes/gaze.json', 'w'), indent=1)
