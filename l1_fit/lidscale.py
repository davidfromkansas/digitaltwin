"""Rescale eyelid targets about the eye-corner line: the skin boundary loop sits behind the visible lid margin, so the visible
aperture is calibrated in closed loop against l1_fit/aperture.py. usage: python l1_fit/lidscale.py upper_scale lower_scale"""
import sys, numpy as np
l = np.load("l1_fit/lid_targets_prev.npz"); idx, t = l["idx"], l["tgt"].copy(); su, sl = float(sys.argv[1]), float(sys.argv[2])
for i in range(0, len(idx), 52):
    p = t[i:i + 52]; c = (p[np.argmin(p[:, 0]), 2] + p[np.argmax(p[:, 0]), 2]) / 2; d = p[:, 2] - c; p[:, 2] = c + np.where(d > 0, su, sl) * d
np.savez("l1_fit/lid_targets.npz", idx=idx, tgt=t)
