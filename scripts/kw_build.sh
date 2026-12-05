# kw_build.sh TAG NAME N : fit54<TAG> neutral npz -> DNA -> copy of Kelvin (/Game/TwinPreset/Kelvin_<NAME>) -> Epic rig + textures + build (Built/Kelvin<NAME>) -> spawned as BuiltMH, dressed as David with the current _bms/_bml/_bmi settings, placed, rendered as pass N. Run with ". scripts/kw_build.sh" from Git Bash.
cd /c/Users/Administrator/repos/metahuman-twin; R=C:/Users/Administrator/repos/metahuman-twin; RE="python scripts/run_in_editor.py $R/scripts"; G=export/take6_groom; T=fit54$1; NM=$2; N=$3
q(){ python -c "import json;d=json.load(open('$G/mh_kd_build.json'));print({k:str(v)[:120] for k,v in d.items() if k not in('methods','ch')})"; }
st(){ echo "{\"step\":\"$1\",\"char\":\"/Game/TwinPreset/Kelvin_$NM\",\"name\":\"Kelvin$NM\"}" > scripts/_kdb.json; $RE/mh_kd_build.py >/dev/null; sleep 5; q; }
mkdir -p export/take6_l2/dna_$T; wsl -e bash -lc "cd /mnt/c/Users/Administrator/repos/metahuman-twin && BLINK_SCALE=0.735 python3 gates/rl_eyecorner.py apply export/take6_l2/dna_fit54t/David6_fit54t_Head.dna l3_eyes/dna_${T}_neutral.npz export/take6_l2/dna_$T/David6_${T}_Head.dna" 2>&1 | tail -1
echo "{\"dst\":\"/Game/TwinPreset/Kelvin_$NM\",\"dna\":\"$R/export/take6_l2/dna_$T/David6_${T}_Head.dna\",\"save\":true}" > scripts/_kd.json; $RE/mh_kelvin_david.py | head -1; sleep 5; grep import $G/mh_kelvin_david.json
st rig; sleep 100; st tex; sleep 110; st check; st build
echo "{\"hide\":[],\"bp\":\"/Game/TwinPreset/Built/Kelvin$NM/BP_Kelvin$NM\"}" > scripts/_kds.json; $RE/mh_kd_spawn.py | head -1; sleep 6
for s in bind assign; do echo "{\"step\": \"$s\", \"only\": [\"Hair\", \"Brows\"], \"suffix\": \"_Built$NM\", \"skm\": \"/Game/TwinPreset/Built/Kelvin$NM/Face/SKM_Kelvin_${NM}_FaceMesh\", \"skin\": true, \"hide\": [\"Beard\", \"Mustache\", \"Hair\", \"Eyebrows\"]}" > scripts/_bmd.json; $RE/mh_bm_dress.py | head -1; sleep 8; done
for s in mh_bm_skin mh_bm_lash mh_bm_eyes _mv mh_bm_skin; do $RE/$s.py >/dev/null; sleep 5; done
. scripts/kw_render.sh $N | tail -1; python scripts/kw_sheet.py $N 145; df -h /c | tail -1
