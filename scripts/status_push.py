"""Publish progress screenshots, gate JSON and notes to the `status-data` branch of the GitHub repo
(read by the status-page session).  Usage: python scripts/status_push.py ["commit message"]"""
import cv2, glob, json, os, re, shutil, subprocess, sys, time
R = "C:/Users/Administrator/repos/metahuman-twin"; D = "C:/Users/Administrator/repos/digitaltwin"
G, L, E = f"{R}/gates/out_take6", f"{R}/l5_groom", f"{R}/export/take6_groom"
# piece -> path with # where the pass number goes, or explicit [(pass, file)]
SRC = {"capture": [(1, f"{G}/m1_ref_kit.jpg")],
       "shape": f"{G}/xv_fit#/C_xview.jpg",
       "rig": [(43, f"{G}/m3_fit43/m3_rig_tests.jpg"), (54, f"{G}/m3_fit54t_ue/m3_rig_tests.jpg")],
       "rig_unreal": [(54, f"{G}/m3_fit54t_ue/m3_unreal_vs_local.jpg")],
       "skin": [(1, f"{R}/l4_skin/_p1_sheet.jpg"), (11, f"{R}/l4_skin/c11_sheet.jpg")],
       "skin_review": [(11, f"{R}/l4_skin/skin_c11_review.jpg"), (12, f"{R}/l4_skin/_ideal_cmp.jpg")],
       "hair_blockout": f"{L}/_block#.jpg", "hair_cards": f"{L}/_cards#.jpg",
       "hair": f"{L}/_groom#.jpg", "hair_close": f"{L}/_groom#_close.jpg", "hair_unreal": f"{E}/_ue_sheet#.jpg",
       "brows": f"{L}/_brow#.jpg", "eyes_painted": f"{R}/l3_eyes/e#_eyes.jpg",
       "eyes_unreal": f"{E}/_eyesys#.jpg", "eyes_gate_sheet": f"{E}/_eyegate#.jpg", "eyes_vs_reference": f"{E}/_eyecmp#.jpg",
       "eye_corners": f"{E}/_corner#.jpg", "eye_blink": f"{E}/_blink#.jpg", "eye_expressions": f"{E}/_expr#.jpg", "eyes_features": [(1, f"{E}/_feat_front.jpg"), (2, f"{E}/_feat_side.jpg")],
       "teeth": f"{E}/_mouth#.jpg"}
def run(*a): return subprocess.run(a, cwd=D, capture_output=True, text=True)
run("git", "fetch", "origin")
if run("git", "checkout", "status-data").returncode: run("git", "checkout", "--orphan", "status-data"); run("git", "rm", "-rf", ".")
run("git", "pull", "--rebase", "origin", "status-data")
os.makedirs(f"{D}/status/img", exist_ok=True); os.makedirs(f"{D}/status/gates", exist_ok=True); idx = []
for piece, src in SRC.items():
    if isinstance(src, str):
        a, b = src.split("#"); src = [(int(f[len(a):len(f) - len(b)]), f) for f in (g.replace("\\", "/") for g in glob.glob(a + "*" + b)) if f[len(a):len(f) - len(b)].isdigit()]
    for n, f in sorted(src):
        if not os.path.exists(f): continue
        o = f"{D}/status/img/{piece}_{n}.jpg"; mt = os.path.getmtime(f)
        idx.append({"piece": piece, "pass": n, "file": f"status/img/{piece}_{n}.jpg", "rendered_utc": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime(mt))})
        if os.path.exists(o) and os.path.getmtime(o) >= mt: continue
        im = cv2.imread(f); s = min(1., 1400 / im.shape[1]); cv2.imwrite(o, cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 82])
for f in [f"{G}/m1_report.json", f"{G}/m2_final_fit54.json", f"{G}/m3_fit54t_ue/m3_report.json", f"{R}/l4_skin/c11_eval.json"] + glob.glob(f"{E}/eyegate*.json"):
    if os.path.exists(f): shutil.copy(f, f"{D}/status/gates/{os.path.basename(f)}")
json.dump(idx, open(f"{D}/status/index.json", "w"), indent=1); shutil.copy(f"{R}/status/notes.md", f"{D}/status/notes.md")
run("git", "add", "status"); c = run("git", "commit", "-m", sys.argv[1] if len(sys.argv) > 1 else "status data update")
p = run("git", "push", "-u", "origin", "status-data"); print(len(idx), "images |", (c.stdout or c.stderr).strip().splitlines()[-1][:120], "|", (p.stderr or p.stdout).strip().splitlines()[-1][:160])
