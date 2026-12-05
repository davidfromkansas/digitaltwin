# usage: . l3_eyes/lash_pass.sh <NU> <len> <radius_um> <droop>   strand lashes on the fit54u lid -> Alembic -> Unreal /Game/Twin6Groom/David_Lashes
R=C:/Users/Administrator/repos/metahuman-twin
LASH_NEUTRAL=l3_eyes/dna_fit54u_neutral.npz python l5_groom/lash_groom.py $1 0 $2 0.3 $3 $4
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python l5_groom/export_abc.py -- $R/l5_groom/lash_groom.npz $R/export/take6_groom/David_Lashes.abc > /dev/null 2>&1
python scripts/run_in_editor.py $R/scripts/groom_ue_lashes_drop.py > /dev/null 2>&1; sleep 3
python scripts/run_in_editor.py $R/scripts/import_lashes_live.py > /dev/null 2>&1; sleep 8
python scripts/run_in_editor.py $R/scripts/groom_ue_lashes.py > /dev/null 2>&1; sleep 4
# lashes follow the lid: binding made by the engine's own GroomLibrary call (builds it), saved, then set on the component in a separate run. (A binding made with the asset factory was never built and crashed the editor when a component asked for it.)
echo '{"step":"create"}' > scripts/_bind_args.json; python scripts/run_in_editor.py $R/scripts/groom_ue_bind_lash.py > /dev/null 2>&1; sleep 10
echo '{"step":"assign"}' > scripts/_bind_args.json; python scripts/run_in_editor.py $R/scripts/groom_ue_bind_lash.py > /dev/null 2>&1; sleep 10
