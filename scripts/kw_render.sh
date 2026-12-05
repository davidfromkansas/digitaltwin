# kw_render.sh N : open / half / full blink, eye and face framing, of the level's BuiltMH -> export/take6_groom/_bm_N_{e,f}_{0,05,10}.png
cd /c/Users/Administrator/repos/metahuman-twin; RE="python scripts/run_in_editor.py C:/Users/Administrator/repos/metahuman-twin/scripts"; D=C:/Users/Administrator/repos/metahuman-twin/export/take6_groom; N=$1
for b in 0 0.5 1.0; do t=${b/./}; if [ $b = 0 ]; then C='{}'; else C="{\"CTRL_expressions.eyeBlinkL\":$b,\"CTRL_expressions.eyeBlinkR\":$b}"; fi; echo "{\"tag\":\"wblink$t\",\"controls\":$C}" > scripts/_groom_pose_args.json; $RE/mh_kd_pose.py | head -1; sleep 5
for v in "e 70 161.2" "f 150 160"; do set -- $v; echo "{\"cam\":[0,$2,$3],\"yaw\":-90,\"fov\":12,\"out\":\"$D/_bm_${N}_$1_$t.png\"}" > scripts/_ue_pose_args.json; $RE/groom_ue_scene.py | head -1; sleep 8; done; done
echo '{"tag":"wblink0","controls":{}}' > scripts/_groom_pose_args.json; $RE/mh_kd_pose.py | head -1
