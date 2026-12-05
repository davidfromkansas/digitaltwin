# usage: . l5_groom/ue_rebuild.sh   rebuild the unsaved Unreal review scene (head, hair, brows, materials, light) after an editor restart. Do NOT save the level: save_map on the Untitled world-partition level crashed the editor.
R=C:/Users/Administrator/repos/metahuman-twin; G=$R/export/take6_groom
echo "{\"setup\":1,\"mesh\":\"/Game/Twin6L2/Export_${FIT:-fit54t}/David6_${FIT:-fit54t}_Head\",\"groom\":\"/Game/Twin6Groom/David_Hair\",\"cam\":[0,140,166],\"yaw\":-90,\"fov\":14,\"out\":\"$G/ue_front.png\"}" > scripts/_ue_pose_args.json
for s in groom_ue_scene groom_ue_mat groom_ue_brows groom_ue_skin groom_ue_light; do python scripts/run_in_editor.py $R/scripts/$s.py >/dev/null 2>&1; sleep 2; done
