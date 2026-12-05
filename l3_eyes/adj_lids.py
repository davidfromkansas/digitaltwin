"""Pixel-based correction of the landmark-fitted lid profile. fit_lids.py matches the lids to face landmarks; profile.py measures the dark run through the iris directly in
capture and render pixels, and that still showed the render's opening taller in the middle of the eye. This adds mm offsets (upper lid down, lower lid up) to
lid_profile_fit.json, full over s = 0.3-0.7 and fading to 0 at the corners, and writes lid_profile.json. usage: adj_lids.py <pos_up> <pos_lo> <neg_up> <neg_lo>   (mm, + closes the eye)"""
import json, sys, numpy as np
a = [float(x) for x in sys.argv[1:5]]; P = json.load(open('l3_eyes/lid_profile_fit.json'))
for e, (u, l) in (('pos', a[:2]), ('neg', a[2:])):
    s = np.array(P[e]['s']); w = np.clip(np.minimum(s, 1 - s) / 0.3, 0, 1); P[e]['d'] = (np.array(P[e]['d']) + u * w).tolist(); P[e]['dl'] = (np.array(P[e]['dl']) - l * w).tolist()
json.dump(P, open('l3_eyes/lid_profile.json', 'w')); print('written', a)
