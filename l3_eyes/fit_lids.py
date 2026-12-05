"""Fits the lid profiles to the capture's lid landmarks: make_lids.py -> lid_contour.py -> add the remaining error to the upper-lid drop d(s) and the lower-lid shift dl(s), 5 rounds.
Writes l3_eyes/lid_profile.json. usage: fit_lids.py [make_lids args]"""
import json, subprocess, sys, numpy as np
S = np.linspace(0.1, 0.9, 9); P = {e: dict(s=S.tolist(), d=[0.0] * 9, dl=[0.0] * 9) for e in ('pos', 'neg')}; A = sys.argv[1:] or ['1.0', '13', '80']
for it in range(6):
    json.dump(P, open('l3_eyes/lid_profile.json', 'w')); subprocess.run([sys.executable, 'l3_eyes/make_lids.py'] + A, check=True, capture_output=True)
    subprocess.run([sys.executable, 'l3_eyes/lid_contour.py', 'l3_eyes/V_lids.npy', 'l3_eyes/lc_fit'], check=True, capture_output=True); r = json.load(open('l3_eyes/lc_fit.json')); print(it, r['summary']['worst_mid_err_mm'], {e: (r[e]['upper']['err_mm'], r[e]['lower']['err_mm']) for e in P}, flush=True)
    if it < 5:
        for e in P:
            P[e]['d'] = np.clip(np.array(P[e]['d']) + 0.7 * np.interp(S, r[e]['upper']['s'], r[e]['upper']['err_mm']), 0, 4.5).tolist(); P[e]['dl'] = np.clip(np.array(P[e]['dl']) + 0.7 * np.interp(S, r[e]['lower']['s'], r[e]['lower']['err_mm']), -2, 2).tolist()
