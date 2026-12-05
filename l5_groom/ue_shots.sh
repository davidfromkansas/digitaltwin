R=C:/Users/Administrator/repos/metahuman-twin; G=$R/export/take6_groom
for v in "face 0 100 -90" "front 0 140 -90" "px 140 0 180" "back 0 -140 90" "nx -140 0 0"; do set -- $v $N_
  echo "{\"cam\":[$2,$3,166],\"yaw\":$4,\"fov\":$([ $1 = face ] && echo 12 || echo 14),\"out\":\"$G/ue_$1.png\"}" > scripts/_ue_pose_args.json; rm -f $G/ue_$1.png
  python scripts/run_in_editor.py $R/scripts/groom_ue_scene.py > /dev/null; for i in $(seq 40); do [ -s $G/ue_$1.png ] && break; sleep 1; done; sleep 2
done
python -c "
import cv2,numpy as np,sys
cv2.imwrite('export/take6_groom/_ue_sheet$UEN.jpg',np.hstack([cv2.imread('export/take6_groom/ue_%s.png'%k)[:, :, :3] for k in ('front','px','nx','back')]))"
