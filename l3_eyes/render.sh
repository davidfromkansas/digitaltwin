# usage: source l3_eyes/render.sh <eye_tex.png> <outdir> [ao] [views.json]   (skin texture c11, gaze fitted per view, lashes on, lid shadow by occlusion "distance_mm,power")
R=C:/Users/Administrator/repos/metahuman-twin
export LOOK=${LOOK:-408} GAZE=$R/l3_eyes/gaze.json LASH_TEX=$R/l3_eyes/David_Eyelashes.png LASH_V=${LASH_V:-$R/l3_eyes/lash_V.npz} EYE_TEX=$R/$1 RES=2 EYE_AO=${3:-5,1.5}
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python l4_skin/render_tex.py -- $R/export/take6_l1/David6_fit54_Head.fbx $R/${4:-l3_eyes/views.json} $R/${SKIN:-l4_skin/c11_color.png} $R/$2 > l3_eyes/_render.log 2>&1
grep -c Saved l3_eyes/_render.log; grep "Error\|Traceback" -A6 l3_eyes/_render.log | grep -v HIP | head -12
