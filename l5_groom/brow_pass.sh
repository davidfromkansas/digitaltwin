# usage: . l5_groom/brow_pass.sh   current l5_groom/brows_groom.npz -> Alembic -> Unreal /Game/Twin6Groom/David_Brows, bound to the brow skin (same order as l3_eyes/lash_pass.sh)
R=C:/Users/Administrator/repos/metahuman-twin
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python l5_groom/export_abc.py -- $R/l5_groom/brows_groom.npz $R/export/take6_groom/David_Brows.abc > /dev/null 2>&1
python scripts/run_in_editor.py $R/scripts/groom_ue_brows_drop.py > /dev/null 2>&1; sleep 3
python scripts/run_in_editor.py $R/scripts/import_brows_live.py > /dev/null 2>&1; sleep 8
python scripts/run_in_editor.py $R/scripts/groom_ue_brows.py > /dev/null 2>&1; sleep 4
echo '{"step":"create","groom":"David_Brows","actor":"GroomBrows"}' > scripts/_bind_args.json; python scripts/run_in_editor.py $R/scripts/groom_ue_bind_lash.py > /dev/null 2>&1; sleep 15
echo '{"step":"assign","groom":"David_Brows","actor":"GroomBrows"}' > scripts/_bind_args.json; python scripts/run_in_editor.py $R/scripts/groom_ue_bind_lash.py > /dev/null 2>&1; sleep 15
