# usage: . l3_eyes/preset_all.sh name1 name2 ...   each preset MetaHuman in turn: spawn its preview beside our head, shoot its face -> export/mh_presets/<name>_face.png. Comparison only.
R=C:/Users/Administrator/repos/metahuman-twin; G=$R/export/mh_presets
for n in "$@"; do
 python scripts/run_in_editor.py $R/scripts/mh_preset_clean.py >/dev/null 2>&1; sleep 4
 echo "{\"name\":\"$n\"}" > scripts/_preset_args.json; python scripts/run_in_editor.py $R/scripts/mh_preset_spawn.py >/dev/null 2>&1; sleep 30
 rm -f $G/${n}_face.png; echo "{\"cam\":[150,70,167],\"yaw\":-90,\"fov\":24,\"out\":\"$G/${n}_face.png\"}" > scripts/_ue_pose_args.json
 for k in 1 2; do python scripts/run_in_editor.py $R/scripts/groom_ue_scene.py >/dev/null; sleep 5; done; echo $n $(python -c "import json;print(json.load(open('export/take6_groom/mh_preset.json')).get('err'))") $(ls $G/${n}_face.png 2>&1 | tail -c 20)
done
