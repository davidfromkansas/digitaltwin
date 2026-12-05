# usage: . l3_eyes/built_shot.sh <tag>   built Kelvin-base MetaHuman ("BuiltMH" at x=150): face open/closed (fov 24), eyes open/half/closed (fov 7) -> export/take6_groom/_bm_<tag>_<f|e>_<blink>.png   (BCAM=0,70,161.2 when the built actor stands in the review spot, scripts/mh_bm_place.py)
R=C:/Users/Administrator/repos/metahuman-twin; G=$R/export/take6_groom
for b in 0 0.5 1.0; do
 if [ $b = 0 ]; then echo '{"tag":"bblink","controls":{}}' > scripts/_groom_pose_args.json; else echo "{\"tag\":\"bblink\",\"controls\":{\"CTRL_expressions.eyeBlinkL\":$b,\"CTRL_expressions.eyeBlinkR\":$b}}" > scripts/_groom_pose_args.json; fi
 python scripts/run_in_editor.py $R/scripts/mh_kd_pose.py >/dev/null 2>&1; sleep 8
 for s in "f 24" "e 12"; do set -- $1 $s; rm -f $G/_bm_$1_$2_$b.png; echo "{\"cam\":[${BCAM:-150,70,167.2}],\"yaw\":-90,\"fov\":$3,\"out\":\"$G/_bm_$1_$2_$b.png\"}" > scripts/_ue_pose_args.json
  for k in 1 2; do python scripts/run_in_editor.py $R/scripts/groom_ue_scene.py >/dev/null; sleep 4; done; set -- $1; done; done
echo '{"tag":"bblink","controls":{}}' > scripts/_groom_pose_args.json; python scripts/run_in_editor.py $R/scripts/mh_kd_pose.py >/dev/null 2>&1; sleep 5
