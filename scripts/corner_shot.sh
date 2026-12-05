# usage: . scripts/corner_shot.sh <N>   rebuild the review scene on $FIT, apply the eye layers, shoot both eyes close -> export/take6_groom/_corner<N>.jpg (his right eye | his left eye, over both)
R=C:/Users/Administrator/repos/metahuman-twin
# the rebuild respawns the head, which drops the lash strands' attachment to the lid (blink 69 and 72 showed lashes left behind), so they are respawned and re-attached
[ -n "$NOREB" ] || { . l5_groom/ue_rebuild.sh >/dev/null 2>&1; python scripts/run_in_editor.py $R/scripts/groom_ue_lashes.py >/dev/null 2>&1; sleep 4; echo '{"step":"assign"}' > scripts/_bind_args.json; python scripts/run_in_editor.py $R/scripts/groom_ue_bind_lash.py >/dev/null 2>&1; sleep 8; echo '{"step":"assign","groom":"David_Brows","actor":"GroomBrows"}' > scripts/_bind_args.json; python scripts/run_in_editor.py $R/scripts/groom_ue_bind_lash.py >/dev/null 2>&1; sleep 8; }
G=$R/export/take6_groom; python scripts/run_in_editor.py $R/scripts/groom_ue_eyes.py >/dev/null 2>&1
for v in "k_both 0 70 160.6 7" "k_L 3.0 60 160.7 4.6" "k_R -3.2 60 160.8 4.6"; do set -- $v; rm -f $G/$1.png
  echo "{\"cam\":[$2,$3,$4],\"yaw\":-90,\"fov\":$5,\"out\":\"$G/$1.png\"}" > scripts/_ue_pose_args.json
  for k in 1 2; do python scripts/run_in_editor.py $R/scripts/groom_ue_scene.py >/dev/null; sleep 4; done; done
python -c "
import cv2,numpy as np
G='$G/';a=cv2.imread(G+'k_both.png');t=np.hstack([cv2.imread(G+'k_R.png')[200:700],cv2.imread(G+'k_L.png')[200:700]])
cv2.imwrite(G+'_corner$CN.jpg',np.vstack([t,cv2.resize(a[300:700],(2000,800))]))"
