# usage: . l3_eyes/blink_shot.sh <N>   open / half / full blink of the Unreal review scene -> export/take6_groom/_blink<N>.jpg (leaves the pose at full blink; reset with the empty-controls pose)
R=C:/Users/Administrator/repos/metahuman-twin; G=$R/export/take6_groom
for b in 0 0.5 1.0; do
 if [ $b = 0 ]; then echo '{"tag":"blink","controls":{}}' > scripts/_groom_pose_args.json; else echo "{\"tag\":\"blink\",\"controls\":{\"CTRL_expressions.eyeBlinkL\":$b,\"CTRL_expressions.eyeBlinkR\":$b}}" > scripts/_groom_pose_args.json; fi
 python scripts/run_in_editor.py $R/scripts/groom_ue_pose.py >/dev/null 2>&1; sleep 8; rm -f $G/_bk_$b.png
 echo "{\"cam\":[0,70,160.6],\"yaw\":-90,\"fov\":7,\"out\":\"$G/_bk_$b.png\"}" > scripts/_ue_pose_args.json
 for k in 1 2; do python scripts/run_in_editor.py $R/scripts/groom_ue_scene.py >/dev/null; sleep 4; done; done
python -c "
import cv2,numpy as np
G='$G/';cv2.imwrite(G+'_blink$1.jpg',np.vstack([cv2.imread(G+'_bk_%s.png'%b)[330:670] for b in ('0','0.5','1.0')]))"; sleep 2
echo '{"tag":"blink","controls":{}}' > scripts/_groom_pose_args.json; python scripts/run_in_editor.py $R/scripts/groom_ue_pose.py >/dev/null 2>&1; sleep 6
