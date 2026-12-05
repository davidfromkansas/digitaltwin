# apply l3_eyes/dna_fit54u_neutral.npz to the fit54u DNA, rebuild it in Unreal, regenerate lashes, shoot both eyes.  $1 = pass number
R=C:/Users/Administrator/repos/metahuman-twin; G=$R/export/take6_groom
(wsl -e bash -lc "cd /mnt/c/Users/Administrator/repos/metahuman-twin && BLINK_SCALE=${BLINK_SCALE:-0.735} python3 gates/rl_eyecorner.py apply export/take6_l2/dna_fit54t/David6_fit54t_Head.dna l3_eyes/dna_fit54u_neutral.npz export/take6_l2/dna_fit54u/David6_fit54u_Head.dna" 2>&1 | tail -1
python scripts/run_in_editor.py $R/scripts/m3_take6_dna_u.py 2>&1 | grep TWIN6D | tail -1
export LASH_OUT=${LASH_OUT:-0.8} LASH_DROP=${LASH_DROP:-0.0003} LASH_TAPER=${LASH_TAPER:-0.9} LASH_ENDUP=${LASH_ENDUP:-1.4}; . l3_eyes/lash_pass.sh 17 0.42 22 12      # LASH_FWD (roots moved forward) is not used: at 0.6 mm every lash attached to the brow fold and stayed behind in a blink
FIT=fit54u; NOREB=; CN=$1; . scripts/corner_shot.sh
python scripts/run_in_editor.py $R/scripts/groom_ue_lashes.py >/dev/null 2>&1; sleep 4; NOREB=1; . scripts/corner_shot.sh
df -h /c | tail -1) > $G/_cp$1.log 2>&1; cut -c1-200 $G/_cp$1.log | tail -5
