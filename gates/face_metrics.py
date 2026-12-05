"""Quantitative 478-landmark face geometry, eyelid, brow, and hair silhouette metrics.

Uses MediaPipe FaceLandmarker to compare any rendered portrait (clay or textured)
against the Reference Kit's front still in an IPD-normalized, eye-aligned frame.
"""
import math, os
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "face_landmarker.task")

# Standard MediaPipe 478-landmark region indices
L_IRIS = [468, 469, 470, 471, 472]
R_IRIS = [473, 474, 475, 476, 477]
L_EYE = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
R_EYE = [263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466]
L_BROW = [46, 53, 52, 65, 55, 70, 63, 105, 66, 107]
R_BROW = [276, 283, 282, 295, 285, 300, 293, 334, 296, 336]
NOSE = [1, 2, 4, 5, 6, 19, 45, 48, 64, 94, 98, 168, 195, 197, 220, 275, 278, 294, 327, 440]
MOUTH = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185, 78, 308, 13, 14]
JAW = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400,
       377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]


def detect_landmarks(bgr):
    """Return (478, 2) pixel coordinates or None if no face detected."""
    opts = mp_vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=MODEL_PATH),
        num_faces=1,
        min_face_detection_confidence=0.3,
        min_face_presence_confidence=0.3,
    )
    with mp_vision.FaceLandmarker.create_from_options(opts) as det:
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        res = det.detect(mp_img)
        if not res.face_landmarks:
            return None
        h, w = bgr.shape[:2]
        return np.array([[lm.x * w, lm.y * h] for lm in res.face_landmarks[0]], dtype=np.float32)


def normalize_landmarks(pts):
    """Align landmarks so left iris = (-0.5, 0) and right iris = (+0.5, 0) (unit = IPD)."""
    l_c = pts[468] if len(pts) > 473 else pts[L_EYE].mean(axis=0)
    r_c = pts[473] if len(pts) > 473 else pts[R_EYE].mean(axis=0)
    mid = 0.5 * (l_c + r_c)
    v = r_c - l_c
    ipd = float(np.linalg.norm(v))
    ang = math.atan2(v[1], v[0])
    c, s = math.cos(-ang) / ipd, math.sin(-ang) / ipd
    R = np.array([[c, -s], [s, c]], dtype=np.float32)
    return (pts - mid) @ R.T, ipd, mid, ang


def face_ratios(norm_pts):
    """Key anatomical proportions in IPD units."""
    # Face width at cheekbones (234 to 454) & jaw width (172 to 397)
    face_w = float(np.linalg.norm(norm_pts[454] - norm_pts[234]))
    jaw_w = float(np.linalg.norm(norm_pts[397] - norm_pts[172]))
    chin_y = float(norm_pts[152][1])
    # Nose length (168 glabella to 2 subnasale) & alar width (48 to 278)
    nose_len = float(norm_pts[2][1] - norm_pts[168][1])
    nose_w = float(np.linalg.norm(norm_pts[278] - norm_pts[48]))
    # Mouth width (61 to 291) & mouth vertical center
    mouth_w = float(np.linalg.norm(norm_pts[291] - norm_pts[61]))
    mouth_y = float(0.5 * (norm_pts[13][1] + norm_pts[14][1]))
    # Eye aspect ratio (opening height / width) averaged across L & R
    l_ear = float(np.linalg.norm(norm_pts[159] - norm_pts[145]) / max(np.linalg.norm(norm_pts[133] - norm_pts[33]), 1e-4))
    r_ear = float(np.linalg.norm(norm_pts[386] - norm_pts[374]) / max(np.linalg.norm(norm_pts[362] - norm_pts[263]), 1e-4))
    ear = 0.5 * (l_ear + r_ear)
    # Brow height above iris center
    brow_h = float(-0.5 * (norm_pts[L_BROW][:, 1].mean() + norm_pts[R_BROW][:, 1].mean()))
    return {
        "face_w": round(face_w, 4),
        "jaw_w": round(jaw_w, 4),
        "chin_y": round(chin_y, 4),
        "nose_len": round(nose_len, 4),
        "nose_w": round(nose_w, 4),
        "mouth_w": round(mouth_w, 4),
        "mouth_y": round(mouth_y, 4),
        "eye_ear": round(ear, 4),
        "brow_h": round(brow_h, 4),
    }


def compare_faces(ref_bgr, rend_bgr):
    """Compare rendered face to reference photo; return per-region NME (% IPD) & ratio errors (%)."""
    ref_pts = detect_landmarks(ref_bgr)
    rend_pts = detect_landmarks(rend_bgr)
    if ref_pts is None or rend_pts is None:
        return {"detected": False, "ref_ok": ref_pts is not None, "rend_ok": rend_pts is not None}

    rn, _, _, _ = normalize_landmarks(ref_pts)
    qn, _, _, _ = normalize_landmarks(rend_pts)

    def nme_pct(idxs):
        return round(float(np.linalg.norm(rn[idxs] - qn[idxs], axis=1).mean()) * 100.0, 2)

    rr = face_ratios(rn)
    qr = face_ratios(qn)

    def rel_err_pct(k):
        return round(abs(qr[k] - rr[k]) / max(abs(rr[k]), 1e-4) * 100.0, 2)

    return {
        "detected": True,
        "nme_pct": {
            "overall": nme_pct(list(range(468))),
            "eyes": nme_pct(L_EYE + R_EYE),
            "brows": nme_pct(L_BROW + R_BROW),
            "nose": nme_pct(NOSE),
            "mouth": nme_pct(MOUTH),
            "jaw_contour": nme_pct(JAW),
        },
        "ratio_err_pct": {k: rel_err_pct(k) for k in rr},
        "ref_ratios": rr,
        "rend_ratios": qr,
    }


def compare_faces_calibrated(ref_bgr, rend_bgr, unit_px):
    """Same-camera comparison: the render went through the calibrated capture camera, so landmarks are compared in raw
    pixels with no re-alignment (a mislocated iris in the render cannot shift the whole face). NME in % of unit_px
    (the frontal inter-iris distance in pixels), so thresholds match compare_faces."""
    ref_pts = detect_landmarks(ref_bgr); rend_pts = detect_landmarks(rend_bgr)
    if ref_pts is None or rend_pts is None:
        return {"detected": False, "ref_ok": ref_pts is not None, "rend_ok": rend_pts is not None}
    d = np.linalg.norm(ref_pts - rend_pts, axis=1) / unit_px * 100.0
    regs = {"overall": list(range(468)), "eyes": L_EYE + R_EYE, "brows": L_BROW + R_BROW, "nose": NOSE, "mouth": MOUTH, "jaw_contour": JAW}
    return {"detected": True, "nme_pct": {k: round(float(d[v].mean()), 2) for k, v in regs.items()}}


def hair_silhouette_iou(ref_bgr, rend_bgr):
    """Compute upper-head dark-hair mask IoU in an eye-aligned canonical canvas."""
    ref_pts = detect_landmarks(ref_bgr)
    rend_pts = detect_landmarks(rend_bgr)
    if ref_pts is None or rend_pts is None:
        return 0.0

    def canonical_hair_mask(bgr, pts):
        l_c, r_c = pts[468], pts[473]
        mid = 0.5 * (l_c + r_c)
        v = r_c - l_c
        ipd = float(np.linalg.norm(v))
        ang = math.atan2(v[1], v[0])
        # Map IPD -> 100 px, eye midpoint -> (200, 260) on a 400x400 canvas
        s = 100.0 / ipd
        c, si = s * math.cos(-ang), s * math.sin(-ang)
        M = np.array([[c, -si, 200.0 - (c * mid[0] - si * mid[1])],
                      [si,  c, 260.0 - (si * mid[0] + c * mid[1])]], dtype=np.float32)
        warped = cv2.warpAffine(bgr, M, (400, 400), borderValue=(200, 200, 200))
        hsv = cv2.cvtColor(warped, cv2.COLOR_BGR2HSV)
        # Upper head ROI above brows (y < 215, x in [60, 340]); hair = low V and not studio grey bg
        roi = np.zeros((400, 400), dtype=bool)
        roi[20:215, 60:340] = True
        dark = (hsv[:, :, 2] < 78) & roi
        return dark

    m1 = canonical_hair_mask(ref_bgr, ref_pts)
    m2 = canonical_hair_mask(rend_bgr, rend_pts)
    inter = float(np.logical_and(m1, m2).sum())
    union = float(np.logical_or(m1, m2).sum())
    return round(inter / max(union, 1.0), 3)
