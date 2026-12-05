# usage: . l3_eyes/lash_mh_pass.sh <length scale> <N>   our lash strands carried onto MetaHuman's groom source head (l5_groom/lash_to_groomhead.py), lengthened x scale from the root, imported as David_LashesMH,
# bound through the stock head and put on GroomLashes; then open/half/full blink -> export/take6_groom/_blink<N>.jpg
R=C:/Users/Administrator/repos/metahuman-twin
LASH_LEN=$1 LASH_DROOP=${LASH_DROOP:-0} python l5_groom/lash_to_groomhead.py | tail -1      # LASH_DROOP degrees: turn strands downward
python -c "
import numpy as np
g=np.load('l5_groom/lash_groom_mh.npz');S=g['STR'].astype(float);S=S[:,:1]+1*(S-S[:,:1]);np.savez('l5_groom/_lash_mh_scaled.npz',STR=S.astype(np.float32),RAD=g['RAD']);print('median length mm',np.median(np.linalg.norm(np.diff(S,axis=1),axis=2).sum(1))*1000)"
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python l5_groom/export_abc.py -- $R/l5_groom/_lash_mh_scaled.npz $R/export/take6_groom/David_LashesMH.abc > /dev/null 2>&1
python scripts/run_in_editor.py $R/scripts/groom_ue_lashes_drop.py > /dev/null 2>&1; sleep 3
python scripts/run_in_editor.py $R/scripts/import_lashes_mh.py >/dev/null 2>&1; sleep 10
python scripts/run_in_editor.py $R/scripts/groom_ue_lashes.py > /dev/null 2>&1; sleep 4
echo '{"step":"create","groom":"/Game/Twin6Groom/David_LashesMH","name":"DavidLashMH"}' > scripts/_stock_groom.json; python scripts/run_in_editor.py $R/scripts/mh_stock_groom.py >/dev/null 2>&1; sleep 25
echo '{"step":"assign","groom":"/Game/Twin6Groom/David_LashesMH","name":"DavidLashMH"}' > scripts/_stock_groom.json; python scripts/run_in_editor.py $R/scripts/mh_stock_groom.py >/dev/null 2>&1; sleep 12
python -c "
import json;d=json.load(open('export/take6_groom/mh_stock_groom.json'));print(d)" | cut -c1-300
. l3_eyes/blink_shot.sh $2
