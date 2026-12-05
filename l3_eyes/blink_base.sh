# neutral with the lids part-closed by the rig's own blink (joints + skin weights), then the corner edits on top.  $1 = blink amount
cd /c/Users/Administrator/repos/metahuman-twin
[ -n "$NOPOSE" ] || wsl -e bash -lc "cd /mnt/c/Users/Administrator/repos/metahuman-twin && python3 gates/rl_pose.py export/take6_l2/dna_fit54t/David6_fit54t_Head.dna l3_eyes/_pose_base.npz CTRL_expressions.eyeBlinkL=$1 CTRL_expressions.eyeBlinkR=$1 2>&1 | tail -1"
python -c "
import numpy as np
d=dict(np.load('l3_eyes/dna_fit54t_neutral.npz')); p=np.load('l3_eyes/_pose_base.npz')
for k in p.files:
    if k in d: d[k]=p[k]
np.savez_compressed('l3_eyes/_blinkbase_raw.npz',**d)"
python l3_eyes/hood_follow.py l3_eyes/dna_fit54t_neutral.npz l3_eyes/_blinkbase_raw.npz l3_eyes/dna_fit54t_blinkbase.npz
python l3_eyes/eye_corners.py l3_eyes/dna_fit54t_blinkbase.npz l3_eyes/dna_fit54u_neutral.npz > l3_eyes/_corner_rep.json
