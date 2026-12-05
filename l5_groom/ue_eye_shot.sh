# usage: . l5_groom/ue_eye_shot.sh <tag>   apply scripts/eye_params.json and shoot face + both eyes + one eye -> export/take6_groom/_eyesys<tag>.jpg
R=C:/Users/Administrator/repos/metahuman-twin; G=$R/export/take6_groom
python scripts/run_in_editor.py $R/scripts/groom_ue_eyes.py >/dev/null 2>&1; cat $G/ue_eyes.json; echo
for v in "face 0 140 160 9" "eyes2 0 100 160.6 5" "eye1 -3.2 60 160.6 3.2"; do set -- $v
  echo "{\"cam\":[$2,$3,$4],\"yaw\":-90,\"fov\":$5,\"out\":\"$G/ue_$1.png\"}" > scripts/_ue_pose_args.json; rm -f $G/ue_$1.png
  python scripts/run_in_editor.py $R/scripts/groom_ue_scene.py > /dev/null 2>&1; for i in $(seq 40); do [ -s $G/ue_$1.png ] && break; sleep 1; done; sleep 2
done
python -c "
import cv2,numpy as np
ims=[cv2.imread('export/take6_groom/ue_%s.png'%k)[:, :, :3] for k in ('face','eyes2','eye1')]
cv2.imwrite('export/take6_groom/_eyesys$EYN.jpg',np.hstack([cv2.resize(i,(900,900)) for i in ims]))"
