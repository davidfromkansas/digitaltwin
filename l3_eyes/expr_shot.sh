# usage: . l3_eyes/expr_shot.sh <N>   eyes under combined expressions in the Unreal review scene -> export/take6_groom/_expr<N>.jpg (rows: smile+half blink, smile+squint, brows up+wide, brows down+full blink, look down, look left)
R=C:/Users/Administrator/repos/metahuman-twin; G=$R/export/take6_groom; C=CTRL_expressions; i=0
for p in "\"$C.mouthCornerPullL\":1,\"$C.mouthCornerPullR\":1,\"$C.cheekRaiseL\":1,\"$C.cheekRaiseR\":1,\"$C.eyeBlinkL\":0.5,\"$C.eyeBlinkR\":0.5" \
 "\"$C.mouthCornerPullL\":1,\"$C.mouthCornerPullR\":1,\"$C.cheekRaiseL\":1,\"$C.cheekRaiseR\":1,\"$C.eyeSquintInnerL\":1,\"$C.eyeSquintInnerR\":1" \
 "\"$C.browRaiseInL\":1,\"$C.browRaiseInR\":1,\"$C.browRaiseOuterL\":1,\"$C.browRaiseOuterR\":1,\"$C.eyeWidenL\":1,\"$C.eyeWidenR\":1" \
 "\"$C.browDownL\":1,\"$C.browDownR\":1,\"$C.eyeBlinkL\":1,\"$C.eyeBlinkR\":1" \
 "\"$C.eyeLookDownL\":1,\"$C.eyeLookDownR\":1" \
 "\"$C.eyeLookLeftL\":1,\"$C.eyeLookLeftR\":1"; do i=$((i+1))
 echo "{\"tag\":\"blink\",\"controls\":{$p}}" > scripts/_groom_pose_args.json; python scripts/run_in_editor.py $R/scripts/groom_ue_pose.py >/dev/null 2>&1; sleep 8; rm -f $G/_ex_$i.png
 echo "{\"cam\":[0,70,161.2],\"yaw\":-90,\"fov\":9,\"out\":\"$G/_ex_$i.png\"}" > scripts/_ue_pose_args.json
 for k in 1 2; do python scripts/run_in_editor.py $R/scripts/groom_ue_scene.py >/dev/null; sleep 4; done; done
python -c "
import cv2,numpy as np
G='$G/';r=[cv2.imread(G+'_ex_%d.png'%i)[300:640] for i in range(1,7)];cv2.imwrite(G+'_expr$1.jpg',np.vstack([np.hstack(r[:2]),np.hstack(r[2:4]),np.hstack(r[4:])]))"; sleep 2
echo '{"tag":"blink","controls":{}}' > scripts/_groom_pose_args.json; python scripts/run_in_editor.py $R/scripts/groom_ue_pose.py >/dev/null 2>&1; sleep 6
