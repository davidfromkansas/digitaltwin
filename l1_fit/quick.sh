#!/bin/bash
# fit only + integrity sub-checks (no Blender): l1_fit/quick.sh <tag>
T=$1
python l1_fit/fit.py --fused $FITARGS 2>&1 | grep "Error\|Trace\|iter 11" ; python l1_fit/cavity.py l1_fit/fit.npz >/dev/null; cp l1_fit/fit.npz l1_fit/$T.npz
python l1_fit/noseq.py l1_fit/$T.npz; python l1_fit/meshq.py l1_fit/$T.npz | cut -c1-120; python l1_fit/noseview.py l1_fit/$T.npz l1_fit/noseview_$T.jpg
python gates/m2_xview.py --fit l1_fit/$T.npz --out gates/out_take6/xvq 2>&1 | tail -1
