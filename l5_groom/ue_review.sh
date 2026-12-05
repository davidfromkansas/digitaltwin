# usage: . l5_groom/ue_review.sh <N>   export the current groom, re-import it into the open Unreal editor, shoot four sides -> export/take6_groom/_ue_sheet<N>.jpg
R=C:/Users/Administrator/repos/metahuman-twin; G=$R/export/take6_groom
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python l5_groom/export_abc.py -- $R/l5_groom/hair_groom.npz $G/David_Hair.abc > $G/export_abc.log 2>&1
python scripts/run_in_editor.py $R/scripts/import_groom_live.py > /dev/null; python -c "import json;d=json.load(open('export/take6_groom/import_groom.json'));print(d.get('groups'),d.get('error'))"
for v in "front 0 140 -90" "px 140 0 180" "back 0 -140 90" "nx -140 0 0"; do set -- $v $N_
  echo "{\"cam\":[$2,$3,166],\"yaw\":$4,\"fov\":14,\"out\":\"$G/ue_$1.png\"}" > scripts/_ue_pose_args.json; rm -f $G/ue_$1.png
  python scripts/run_in_editor.py $R/scripts/groom_ue_scene.py > /dev/null; for i in $(seq 40); do [ -s $G/ue_$1.png ] && break; sleep 1; done; sleep 2
done
python -c "
import cv2,numpy as np,sys
cv2.imwrite('export/take6_groom/_ue_sheet$UEN.jpg',np.hstack([cv2.imread('export/take6_groom/ue_%s.png'%k)[:, :, :3] for k in ('front','px','nx','back')]))"
