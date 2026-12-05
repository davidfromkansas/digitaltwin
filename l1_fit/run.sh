#!/bin/bash
# usage: l1_fit/run.sh <tag>   -> fit, apply, M2 gate
set -e; T=$1
python l1_fit/fit.py --fused $FITARGS 2>&1 | grep -v "^W0\|^I0\|INFO\|WARNING"
python l1_fit/cavity.py l1_fit/fit.npz
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python l1_fit/apply_fit.py -- "$PWD/export/fbx_v4/David_Head.fbx" "$PWD/l1_fit/fit.npz" "$PWD/export/take6_l1/David6_${T}_Head.fbx" 2>&1 | grep "APPLIED" || true
mkdir -p gates/out_take6/m2_$T
python gates/m2_shape_gate.py --fbx export/take6_l1/David6_${T}_Head.fbx --ref-kit gates/ref_kit_take6 --out gates/out_take6/m2_$T --views l1_fit/all_views.json --view-frames 66,438,254 --frames-dir TwinProject/Content/Twin6c/MetaHumanCaptureSourceSync_3_Ingested/20261202_MySlate_6/Video_Frames 2>&1 | tail -1
python -c "
import json;r=json.load(open('gates/out_take6/m2_$T/m2_report.json'));print(r['landmarks'].get('nme_pct'),r['landmarks'].get('ratio_err_pct'));[print(k,v.get('nme_pct')) for k,v in r.get('side_landmarks',{}).items()]"
mkdir -p l1_fit/views_$T; "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python l1_fit/render_views.py -- "$PWD/export/take6_l1/David6_${T}_Head.fbx" "$PWD/l1_fit/views.json" "$PWD/l1_fit/views_$T" >/dev/null 2>&1
python l1_fit/overlay.py $T; python l1_fit/heatmap.py l1_fit/fit.npz $T 2>&1 | tail -1
cp l1_fit/fit.npz l1_fit/$T.npz; python gates/m2_xview.py --fit l1_fit/fit.npz --fbx export/take6_l1/David6_${T}_Head.fbx --out gates/out_take6/xv_$T --clay gates/out_take6/m2_$T --tag $T 2>&1 | tail -1 | cut -c1-1500
python l1_fit/meshq.py l1_fit/fit.npz
python l1_fit/nosecrop.py $T >/dev/null 2>&1
python gates/m2_final.py $T
