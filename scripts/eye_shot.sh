# usage: . scripts/eye_shot.sh <name>   apply scripts/eye_params.json and shoot one eye close + the face -> export/take6_groom/_es_<name>.jpg
R=C:/Users/Administrator/repos/metahuman-twin; G=$R/export/take6_groom
python scripts/run_in_editor.py $R/scripts/groom_ue_eyes.py > /dev/null
for v in "c -3.2 60 160.6 3.2" "f 0 70 161 14" "c -3.2 60 160.6 3.2" "f 0 70 161 14"; do set -- $v $ES_; rm -f $G/es_$1.png; echo "{\"cam\":[$2,$3,$4],\"yaw\":-90,\"fov\":$5,\"out\":\"$G/es_$1.png\"}" > scripts/_ue_pose_args.json; python scripts/run_in_editor.py $R/scripts/groom_ue_scene.py > /dev/null; for i in $(seq 40); do [ -s $G/es_$1.png ] && break; sleep 1; done; sleep 2; done
