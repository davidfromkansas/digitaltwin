# usage: CN=<n> . l3_eyes/corner_pass.sh   eye_corners.json -> fit54u DNA -> Unreal fit54u mesh -> export/take6_groom/_corner<n>.jpg
python l3_eyes/eye_corners.py > l3_eyes/_corner_rep.json
wsl -e bash -lc "cd /mnt/c/Users/Administrator/repos/metahuman-twin && python3 gates/rl_eyecorner.py apply export/take6_l2/dna_fit54t/David6_fit54t_Head.dna l3_eyes/dna_fit54u_neutral.npz export/take6_l2/dna_fit54u/David6_fit54u_Head.dna" 2>&1 | tail -1
python scripts/run_in_editor.py C:/Users/Administrator/repos/metahuman-twin/scripts/m3_take6_dna_u.py 2>&1 | grep TWIN6D | tail -1
FIT=fit54u; NOREB=1; . scripts/corner_shot.sh
