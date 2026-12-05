"""M3 Rig Gate (L2): L1 drift check, bone/blendshape counts, blink/smile/jaw-open tests."""
import argparse, json, math, os, subprocess, sys

BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"


def run_blender_side(l1_fbx, rig_fbx, out_dir):
    import bpy
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.abspath(l1_fbx))
    l1_head = [o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.vertices) > 10000][0]
    l1_pts = [l1_head.matrix_world @ v.co for v in l1_head.data.vertices]
    def part_verts(ob, pred):
        ids = set()
        for p in ob.data.polygons:
            m = ob.data.materials[p.material_index]
            if m and pred(m.name.lower()): ids.update(p.vertices)
        return sorted(ids)
    is_skin = lambda n: "head" in n or "skin" in n
    is_eye = lambda n: "eye" in n and not any(k in n for k in ("lash", "shell", "edge", "occl"))
    def eye_centres(ob, pts):
        cs = []
        for i, m in enumerate(ob.data.materials):
            if m and is_eye(m.name.lower()):
                vs = {v for p in ob.data.polygons if p.material_index == i for v in p.vertices}
                if vs: cs.append(sum((pts[v] for v in vs), Vector()) / len(vs))
        return sorted(cs, key=lambda c: c.x)
    l1_skin = [l1_pts[i] for i in part_verts(l1_head, is_skin)]; l1_eyes = eye_centres(l1_head, l1_pts)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    if rig_fbx.lower().endswith(".blend"):
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(rig_fbx))
    else:
        bpy.ops.import_scene.fbx(filepath=os.path.abspath(rig_fbx))

    head = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys and len(o.data.shape_keys.key_blocks) > 100][0]
    arm = head.parent if head.parent and head.parent.type == 'ARMATURE' else [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]

    bone_count = len(arm.data.bones)
    sk_count = len(head.data.shape_keys.key_blocks) - 1  # excluding Basis

    # Drift from L1: nearest-vertex distance on the skin (vertex order differs between exporters), plus eyeball centre shift
    from mathutils import kdtree
    rig_pts = [head.matrix_world @ v.co for v in head.data.vertices]
    rs = part_verts(head, is_skin); kd = kdtree.KDTree(len(rs))
    for k, i in enumerate(rs): kd.insert(rig_pts[i], k)
    kd.balance(); dd = sorted(kd.find(p)[2] * 1000.0 for p in l1_skin)
    q = lambda f: dd[min(len(dd) - 1, int(f * len(dd)))] if dd else -1.0
    mean_drift_mm, max_drift_mm = (sum(dd) / len(dd), dd[-1]) if dd else (-1.0, -1.0)
    rig_eyes = eye_centres(head, rig_pts)
    eye_shift = [round((a - b).length * 1000.0, 2) for a, b in zip(l1_eyes, rig_eyes)] if len(l1_eyes) == len(rig_eyes) == 2 else []
    eb = [arm.matrix_world @ arm.data.bones[n].head_local for n in ("FACIAL_L_Eye", "FACIAL_R_Eye") if n in arm.data.bones]
    eye_pivot = [[round(c * 1000.0, 2) for c in (min(eb, key=lambda b: (b - e).length) - e)] for e in rig_eyes] if eb else []

    # Setup quick clay/textured camera for 4-panel deformation proof
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'; sc.cycles.samples = 16
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'CUDA'; prefs.get_devices()
    for d in prefs.devices: d.use = d.type != 'CPU'
    sc.render.resolution_x, sc.render.resolution_y = 480, 600
    sc.cycles.transparent_max_bounces = 64

    if not sc.camera:
        cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 85
        cam = bpy.data.objects.new("Cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    cam = sc.camera
    cam.location = Vector((0.0, -0.78, 1.595)); cam.rotation_euler = (math.radians(90), 0, 0)
    cam.data.lens = 85

    if not any(o.type == 'LIGHT' for o in bpy.data.objects):
        lt_d = bpy.data.lights.new("L", 'AREA'); lt_d.energy = 90; lt_d.size = 1.0
        lt = bpy.data.objects.new("L", lt_d); sc.collection.objects.link(lt); lt.location = Vector((0.4, -1.0, 1.9))
        lt.rotation_euler = (Vector((0, 0, 1.6)) - lt.location).to_track_quat('-Z', 'Y').to_euler()

    # If FBX-only, set clean visible materials
    if not rig_fbx.lower().endswith(".blend"):
        for m in head.data.materials:
            if not m: continue
            m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            if "hide" in m.name.lower() or "lash" in m.name.lower():
                tr = nt.nodes.new("ShaderNodeBsdfTransparent"); nt.links.new(tr.outputs[0], out.inputs[0])
            else:
                bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
                bs.inputs["Base Color"].default_value = (0.04, 0.02, 0.01, 1) if "eye" in m.name.lower() else (0.72, 0.72, 0.72, 1)
                nt.links.new(bs.outputs[0], out.inputs[0])

    kbs = head.data.shape_keys.key_blocks
    pbs = arm.pose.bones

    def reset_pose():
        for kb in kbs: kb.value = 0.0
        for pb in pbs:
            pb.rotation_mode = 'XYZ'
            pb.rotation_euler = (0.0, 0.0, 0.0)
            pb.location = (0.0, 0.0, 0.0)

    def eval_disp():
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        ev = head.evaluated_get(dg).to_mesh()
        pts = [head.matrix_world @ v.co for v in ev.vertices]
        head.evaluated_get(dg).to_mesh_clear()
        return pts

    reset_pose()
    base_pts = eval_disp()
    # Joint placement: offset of every weighted facial joint from the centroid of the skin it drives (compared to the template's)
    import numpy as np
    A = arm.matrix_world; gname = {g.index: g.name for g in head.vertex_groups}; acc, wsum, top = {}, {}, {}
    for v in head.data.vertices:
        best = (0.0, None)
        for g in v.groups:
            nm = gname[g.group]
            if g.weight > 0:
                acc[nm] = acc.get(nm, Vector()) + g.weight * base_pts[v.index]; wsum[nm] = wsum.get(nm, 0.0) + g.weight
                if g.weight > best[0]: best = (g.weight, nm)
        if best[1]: top[v.index] = best[1]
    joint_off = {nm: [round(c * 1000.0, 3) for c in (A @ arm.data.bones[nm].head_local - acc[nm] / wsum[nm])]
                 for nm in acc if nm.startswith("FACIAL_") and nm in arm.data.bones and wsum[nm] > 1e-6}
    def vset(*keys): return [i for i, nm in top.items() if any(k in nm for k in keys)]
    sets = {"lipU": vset("LipUpper"), "lipL": vset("LipLower"), "lidU_L": vset("L_EyelidUpper"), "lidL_L": vset("L_EyelidLower"),
            "lidU_R": vset("R_EyelidUpper"), "lidL_R": vset("R_EyelidLower")}
    def gap(pts, a, b):
        if not sets[a] or not sets[b]: return -1.0
        P = np.array([pts[i] for i in sets[a]]); Q = np.array([pts[i] for i in sets[b]])
        d = np.sqrt(((P[:, None, :] - Q[None, :, :]) ** 2).sum(-1)).min(1)
        return round(float(np.median(d)) * 1000.0, 2)
    def gaps(pts): return {"lip": gap(pts, "lipU", "lipL"), "lid_L": gap(pts, "lidU_L", "lidL_L"), "lid_R": gap(pts, "lidU_R", "lidL_R")}
    exprs = [
        ("neutral", {}, {}),
        ("blink",
         {"head_lod0_mesh__eye_blink_L": 1.0, "head_lod0_mesh__eye_blink_R": 1.0},
         {b: ("rot", (math.radians(38), 0, 0)) for b in ("FACIAL_L_EyelidUpperA", "FACIAL_L_EyelidUpperB", "FACIAL_R_EyelidUpperA", "FACIAL_R_EyelidUpperB")}),
        ("smile",
         {"head_lod0_mesh__mouth_cornerPull_left": 0.9, "head_lod0_mesh__mouth_cornerPull_right": 0.9,
          "head_lod0_mesh__eye_cheekRaise_L": 0.5, "head_lod0_mesh__eye_cheekRaise_R": 0.5},
         {"FACIAL_L_LipCorner": ("loc", (0.9, 0.7, 0.0)), "FACIAL_R_LipCorner": ("loc", (-0.9, 0.7, 0.0))}),
        ("jaw_open",
         {"head_lod0_mesh__jaw_open": 0.85},
         {"FACIAL_C_Jaw": ("rot", (math.radians(20), 0, 0))}),
    ]

    expr_metrics = {}
    for tag, weights, bones in exprs:
        reset_pose()
        applied = []
        for k, v in weights.items():
            if k in kbs:
                kbs[k].value = v
                applied.append(k)
        for bn, (mode, vals) in bones.items():
            if bn in pbs:
                if mode == "rot":
                    pbs[bn].rotation_euler = vals
                else:
                    pbs[bn].location = vals
                applied.append(bn)
        pts = eval_disp()
        max_mv = max((a - b).length * 1000.0 for a, b in zip(pts, base_pts))
        expr_metrics[tag] = {"controls_applied": applied, "max_disp_mm": round(max_mv, 2), "gaps_mm": gaps(pts)}
        sc.render.filepath = os.path.join(out_dir, f"_m3_{tag}.png")
        bpy.ops.render.render(write_still=True)

    reset_pose()
    metrics = {
        "bone_count": bone_count,
        "blendshape_count": sk_count,
        "mean_drift_mm": round(mean_drift_mm, 3),
        "max_drift_mm": round(max_drift_mm, 3),
        "skin_drift_p50_p95_p99_mm": [round(q(0.5), 3), round(q(0.95), 3), round(q(0.99), 3)],
        "eye_centre_shift_mm": eye_shift, "eye_pivot_offset_mm": eye_pivot,
        "expressions": expr_metrics,
        "joint_offsets_mm": joint_off,
    }
    json.dump(metrics, open(os.path.join(out_dir, "_m3_metrics.json"), "w"), indent=2)


def riglogic_checks(rl, rl_template):
    """Expression checks on the real face rig: Epic RigLogic evaluated on the exported DNA (gates/rl_eval.py), compared
    with the same evaluation of the reference DNA. The reference (--rl-template) is the rig Unreal built from its automatic
    MetaHuman fit of David (export/David_DCC_v4/David/head.dna), NOT a generic stock MetaHuman. Skin deformation on top of the RigLogic joint/blendshape outputs
    is computed locally (linear skinning), not by Unreal's renderer."""
    import numpy as np
    if not rl or not rl_template or not os.path.exists(rl) or not os.path.exists(rl_template):
        return {"expressions_rig_driven": {"pass": False, "note": "no RigLogic evaluation supplied (--rl / --rl-template); single-bone poses are not real expressions"}}
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import rl_measure, rl_liproll
    d = np.load(rl); info = json.loads(str(d["info_json"])) if "info_json" in d.files else None
    m, t = rl_measure.measure(rl), rl_measure.measure(rl_template); c = {}
    tags = ("blink", "jaw_open", "smile", "brows_up", "look_left", "pucker")
    c["expressions_rig_driven"] = {"pass": bool(info is not None and all(not info[k]["missing_controls"] for k in info) and info["neutral"]["joints_moved"] == 0
                                                 and all(info[k]["joints_moved"] > 0 for k in tags) and not any(m[k]["nan"] for k in tags)),
                                   "controls": info, "note": "RigLogic on the exported DNA; skin deformation computed locally, not in Unreal"}
    def near(a, b, rel=0.25): return bool(abs(a - b) <= rel * abs(b))
    rm, tm = m, t
    c["expr_blink_closes_lids"] = {"pass": bool(max(rm["blink"]["lid_gap_L_mm"], rm["blink"]["lid_gap_R_mm"]) <= 0.0 and min(rm["blink"]["lid_gap_L_mm"], rm["blink"]["lid_gap_R_mm"]) >= -2.0),
                                   "lid_gap_mm": [rm["blink"]["lid_gap_L_mm"], rm["blink"]["lid_gap_R_mm"]], "autofit_ref": [tm["blink"]["lid_gap_L_mm"], tm["blink"]["lid_gap_R_mm"]], "limit": "closed, overlap <= 2 mm"}
    c["expr_rest_lips_touch"] = {"pass": bool(-1.0 <= rm["neutral"]["lip_gap_mm"] <= 0.3), "lip_gap_mm": rm["neutral"]["lip_gap_mm"], "autofit_ref": tm["neutral"]["lip_gap_mm"], "limit": "-1.0 .. 0.3 mm"}
    c["expr_jaw_open_range"] = {"pass": near(rm["jaw_open"]["lip_gap_mm"], tm["jaw_open"]["lip_gap_mm"]), "lip_gap_mm": rm["jaw_open"]["lip_gap_mm"], "autofit_ref": tm["jaw_open"]["lip_gap_mm"], "limit": "within 25% of the auto-fit reference"}
    sr, st_ = rm["smile"], tm["smile"]
    c["expr_smile_range"] = {"pass": bool(all(near(a, b) for a, b in zip(sr["mouth_corner_rise_mm"], st_["mouth_corner_rise_mm"])) and near(sr["mouth_width_change_mm"], st_["mouth_width_change_mm"])),
                             "corner_rise_mm": sr["mouth_corner_rise_mm"], "width_change_mm": sr["mouth_width_change_mm"], "autofit_ref": [st_["mouth_corner_rise_mm"], st_["mouth_width_change_mm"]], "limit": "within 25% of the auto-fit reference"}
    c["expr_brows_range"] = {"pass": near(rm["brows_up"]["brow_rise_mm"], tm["brows_up"]["brow_rise_mm"]), "brow_rise_mm": rm["brows_up"]["brow_rise_mm"], "autofit_ref": tm["brows_up"]["brow_rise_mm"], "limit": "within 25% of the auto-fit reference"}
    yr = [rm["look_left"]["eyeLeft_yaw_deg"], rm["look_left"]["eyeRight_yaw_deg"]]; yt = [tm["look_left"]["eyeLeft_yaw_deg"], tm["look_left"]["eyeRight_yaw_deg"]]
    c["expr_look_range"] = {"pass": bool(all(abs(a - b) <= 5.0 for a, b in zip(yr, yt))), "yaw_deg": yr, "autofit_ref": yt, "limit": "within 5 deg of the auto-fit reference"}
    c["expr_pucker_range"] = {"pass": near(rm["pucker"]["mouth_width_change_mm"], tm["pucker"]["mouth_width_change_mm"]), "width_change_mm": rm["pucker"]["mouth_width_change_mm"], "autofit_ref": tm["pucker"]["mouth_width_change_mm"], "limit": "within 25% of the auto-fit reference"}
    RP = ("neutral", "smile", "pucker", "smile_left", "smile_jaw", "jaw_open"); lr, lt = rl_liproll.roll(rl, RP), rl_liproll.roll(rl_template, RP)
    # same upper-lip limits on the poses that share the mouth-opening / corner-pull deformation (one-sided smile, smile + jaw open, jaw open)
    for ps in ("smile_left", "smile_jaw", "jaw_open"):
        c["expr_%s_upper_lip_no_roll" % ps] = {"pass": bool(lr[ps]["groove_p5_mm"] >= -0.05 and lr[ps]["strong_gt_0p15mm"] <= 5), "rig": lr[ps], "autofit_ref": lt[ps],
                                               "limit": "groove_p5 >= -0.05 mm and <= 5 strongly bent vertices (auto-fit reference: %s mm, %d)" % (lt[ps]["groove_p5_mm"], lt[ps]["strong_gt_0p15mm"])}
    c["expr_smile_upper_lip_no_roll"] = {"pass": bool(lr["smile"]["groove_p5_mm"] >= -0.05 and lr["smile"]["strong_gt_0p15mm"] <= 5), "rig": lr["smile"], "autofit_ref": lt["smile"],
                                         "limit": "groove_p5 >= -0.05 mm and <= 5 strongly bent vertices (auto-fit reference: %s mm, %d)" % (lt["smile"]["groove_p5_mm"], lt["smile"]["strong_gt_0p15mm"])}
    return c


def run_host_side(l1_fbx, rig_fbx, out_dir, write_ref=False, rl=None, rl_template=None):
    import cv2, numpy as np

    os.makedirs(out_dir, exist_ok=True)
    cmd = [BLENDER, "-b", "--factory-startup", "-P", os.path.abspath(__file__), "--",
           "--l1-fbx", os.path.abspath(l1_fbx), "--rig", os.path.abspath(rig_fbx), "--out", os.path.abspath(out_dir)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    m = json.load(open(os.path.join(out_dir, "_m3_metrics.json")))
    checks = {
        "no_drift_from_l1": {"pass": bool(0.0 <= m["skin_drift_p50_p95_p99_mm"][0] <= 0.2 and m["skin_drift_p50_p95_p99_mm"][1] <= 1.0), "skin_p50_p95_p99_mm": m["skin_drift_p50_p95_p99_mm"], "max_drift_mm": m["max_drift_mm"]},
        "eyeballs_stay_put_1p5mm": {"pass": bool(len(m["eye_centre_shift_mm"]) == 2 and max(m["eye_centre_shift_mm"]) <= 1.5), "shift_mm": m["eye_centre_shift_mm"]},
        "bone_count_874": {"pass": m["bone_count"] == 874, "actual": m["bone_count"]},
        "blendshape_count_858": {"pass": m["blendshape_count"] >= 858, "actual": m["blendshape_count"]},
        "blink_deforms": {"pass": m["expressions"]["blink"]["max_disp_mm"] >= 3.0, "max_disp_mm": m["expressions"]["blink"]["max_disp_mm"]},
        "smile_deforms": {"pass": m["expressions"]["smile"]["max_disp_mm"] >= 3.0, "max_disp_mm": m["expressions"]["smile"]["max_disp_mm"]},
        "jaw_open_deforms": {"pass": m["expressions"]["jaw_open"]["max_disp_mm"] >= 5.0, "max_disp_mm": m["expressions"]["jaw_open"]["max_disp_mm"]},
    }
    # Joint placement and function vs the template rig (reference written with --write-ref on the unmodified template head)
    ex = m["expressions"]; jo = m.pop("joint_offsets_mm")
    func = {"jaw_lip_opening_mm": round(ex["jaw_open"]["gaps_mm"]["lip"] - ex["neutral"]["gaps_mm"]["lip"], 2),
            "blink_lid_travel_mm": [round(ex["neutral"]["gaps_mm"][k] - ex["blink"]["gaps_mm"][k], 2) for k in ("lid_L", "lid_R")]}
    ref_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "m3_template_ref.json")
    if write_ref:
        json.dump({"joint_offsets_mm": jo, "func": func, "eye_pivot_offset_mm": m["eye_pivot_offset_mm"]}, open(ref_path, "w")); print("wrote", ref_path)
    if os.path.exists(ref_path):
        ref = json.load(open(ref_path)); rj = ref["joint_offsets_mm"]; common = [k for k in jo if k in rj]
        common = [k for k in common if not any(t in k for t in ("Jaw", "Teeth", "Tongue", "Hair", "Sideburn"))]  # joints that sit on the skin they drive
        dev = np.array([np.linalg.norm(np.array(jo[k]) - np.array(rj[k])) for k in common])
        worst = sorted(zip(dev.tolist(), common), reverse=True)[:5]
        checks["surface_joints_under_their_skin"] = {"pass": bool(len(common) >= 500 and np.median(dev) <= 1.0 and np.percentile(dev, 95) <= 3.0 and dev.max() <= 6.0),
                                           "joints": len(common), "median_mm": round(float(np.median(dev)), 2), "p95_mm": round(float(np.percentile(dev, 95)), 2),
                                           "max_mm": round(float(dev.max()), 2), "worst": [[n_, round(d_, 2)] for d_, n_ in worst]}
        ep = [float(np.linalg.norm(np.array(a_) - np.array(b_))) for a_, b_ in zip(m["eye_pivot_offset_mm"], ref.get("eye_pivot_offset_mm", []))]
        checks["eye_pivots_centred_1mm"] = {"pass": bool(len(ep) == 2 and max(ep) <= 1.0), "dev_from_template_offset_mm": [round(e, 2) for e in ep], "offset_mm": m["eye_pivot_offset_mm"]}
        checks.update(riglogic_checks(rl, rl_template))
    else:
        checks["surface_joints_under_their_skin"] = {"pass": False, "error": "m3_template_ref.json missing"}
    overall = all(c["pass"] for c in checks.values())

    panels = []
    for tag in ("neutral", "blink", "smile", "jaw_open"):
        im = cv2.imread(os.path.join(out_dir, f"_m3_{tag}.png"))
        lbl = f"{tag.upper()} ({m['expressions'][tag]['max_disp_mm']}mm)"
        cv2.putText(im, lbl, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 3)
        cv2.putText(im, lbl, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 0, 0), 1)
        panels.append(im)
    strip = np.hstack(panels)
    status = f"M3 {'PASS' if overall else 'FAIL'} | bones={m['bone_count']} shapes={m['blendshape_count']} drift_p95={m['skin_drift_p50_p95_p99_mm'][1]}mm"
    cv2.putText(strip, status, (12, strip.shape[0] - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                (0, 255, 0) if overall else (0, 80, 255), 2)
    cv2.imwrite(os.path.join(out_dir, "m3_rig_tests.jpg"), strip)

    report = {"milestone": "M3_Rig", "layer": "L2", "pass": overall, "checks": checks, "metrics": m}
    json.dump(report, open(os.path.join(out_dir, "m3_report.json"), "w"), indent=2)
    print(json.dumps({"milestone": "M3_Rig", "pass": overall, "failed": [k for k, c in checks.items() if not c["pass"]], "bones": m["bone_count"], "shapes": m["blendshape_count"], "mean_drift_mm": m["mean_drift_mm"]}))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--l1-fbx", required=True)
    ap.add_argument("--rig", required=True)
    ap.add_argument("--out", default="gates/out")
    ap.add_argument("--rl", help="rl_eval.py output for this rig's DNA")
    ap.add_argument("--rl-template", help="rl_eval.py output for the reference DNA: the rig from Unreal's automatic fit of David (export/David_DCC_v4/David/head.dna)")
    ap.add_argument("--write-ref", action="store_true", help="record the template rig's joint offsets and function as the reference")
    args = ap.parse_args(argv)
    try:
        import bpy  # noqa: F401
        run_blender_side(args.l1_fbx, args.rig, args.out)
    except ImportError:
        run_host_side(args.l1_fbx, args.rig, args.out, args.write_ref, args.rl, args.rl_template)


if __name__ == "__main__":
    main()
