# usage: . l3_eyes/preset_shot.sh <name>   face and left-eye close-up of the spawned preset MetaHuman (PresetMH at x=150) -> export/mh_presets/<name>_face.png, _eye.png
R=C:/Users/Administrator/repos/metahuman-twin; G=$R/export/mh_presets
for s in "face 150 24" "eye 153 3.2"; do set -- $1 $s; rm -f $G/$1_$2.png
 echo "{\"cam\":[$3,70,167],\"yaw\":-90,\"fov\":$4,\"out\":\"$G/$1_$2.png\"}" > scripts/_ue_pose_args.json
 for k in 1 2; do python scripts/run_in_editor.py $R/scripts/groom_ue_scene.py >/dev/null; sleep 5; done; set -- $1; done
