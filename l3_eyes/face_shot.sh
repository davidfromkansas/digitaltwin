# usage: . l3_eyes/face_shot.sh <tag>   open and full-blink renders at face distance -> export/take6_groom/_fd_<tag>_<0|1.0>.png
R=C:/Users/Administrator/repos/metahuman-twin; G=$R/export/take6_groom
for b in 0 1.0; do
 if [ $b = 0 ]; then echo '{"tag":"blink","controls":{}}' > scripts/_groom_pose_args.json; else echo "{\"tag\":\"blink\",\"controls\":{\"CTRL_expressions.eyeBlinkL\":$b,\"CTRL_expressions.eyeBlinkR\":$b}}" > scripts/_groom_pose_args.json; fi
 python scripts/run_in_editor.py $R/scripts/groom_ue_pose.py >/dev/null 2>&1; sleep 8; rm -f $G/_fd_$1_$b.png
 echo "{\"cam\":[0,70,160.6],\"yaw\":-90,\"fov\":24,\"out\":\"$G/_fd_$1_$b.png\"}" > scripts/_ue_pose_args.json
 for k in 1 2; do python scripts/run_in_editor.py $R/scripts/groom_ue_scene.py >/dev/null; sleep 4; done; done
echo '{"tag":"blink","controls":{}}' > scripts/_groom_pose_args.json; python scripts/run_in_editor.py $R/scripts/groom_ue_pose.py >/dev/null 2>&1; sleep 6
