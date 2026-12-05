"""M5 Assembly & Delivery Gate + M6 Likeness Review Pack.

Validates the final .blend (opens cleanly, all textures packed/linked, rig &
blendshapes intact, expression controls drive the mesh) and renders the M6
front / three-quarter / profile review pack beside David's video frames.
"""
import argparse, json, math, os, subprocess, sys

BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"


def run_blender_side(blend_path, ref_kit_dir, out_dir):
    import bpy
    from mathutils import Vector

    ref = json.load(open(os.path.join(ref_kit_dir, "ref_kit.json")))
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend_path))

    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'; sc.cycles.samples = 32
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'CUDA'; prefs.get_devices()
    for d in prefs.devices: d.use = d.type != 'CPU'

    heads = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys and len(o.data.shape_keys.key_blocks) > 100]
    head = heads[0] if heads else None
    arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    bone_counts = sorted([len(a.data.bones) for a in arms], reverse=True)
    sk_count = (len(head.data.shape_keys.key_blocks) - 1) if head else 0

    imgs = [i for i in bpy.data.images if i.name != "Render Result"]
    missing_imgs = [i.name for i in imgs if not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]
    packed_cnt = sum(1 for i in imgs if i.packed_file is not None)

    # Verify expression control actually moves vertices
    expr_moves = False
    if head and "head_lod0_mesh__jaw_open" in head.data.shape_keys.key_blocks:
        kb = head.data.shape_keys.key_blocks["head_lod0_mesh__jaw_open"]
        kb.value = 0.0
        dg = bpy.context.evaluated_depsgraph_get()
        ev0 = head.evaluated_get(dg).to_mesh()
        p0 = [v.co.copy() for v in ev0.vertices]
        head.evaluated_get(dg).to_mesh_clear()
        kb.value = 0.8
        dg = bpy.context.evaluated_depsgraph_get()
        ev1 = head.evaluated_get(dg).to_mesh()
        mv = max((v.co - a).length * 1000.0 for v, a in zip(ev1.vertices, p0))
        head.evaluated_get(dg).to_mesh_clear()
        kb.value = 0.0
        expr_moves = mv > 3.0

    # Render M6 review angles: front (0°), three-quarter (35°), profile (85°)
    sc.render.resolution_x, sc.render.resolution_y = 600, 750
    cam = sc.camera
    cam.data.lens = float(ref["camera"]["lens_mm_36"])
    for tag, ang in (("front", 0), ("threeq", 35), ("profile", 85)):
        a = math.radians(ang)
        cam.location = Vector((0.55 * math.sin(a), -0.55 * math.cos(a) - 0.04, 1.595))
        cam.rotation_euler = (math.radians(90), 0, a)
        sc.render.filepath = os.path.join(out_dir, f"_m5_{tag}.png")
        bpy.ops.render.render(write_still=True)

    info = {
        "blend": os.path.abspath(blend_path),
        "armature_bone_counts": bone_counts,
        "blendshape_count": sk_count,
        "images_total": len(imgs),
        "images_packed": packed_cnt,
        "missing_images": missing_imgs,
        "expression_drives_mesh": expr_moves,
        "transparent_max_bounces": sc.cycles.transparent_max_bounces,
    }
    json.dump(info, open(os.path.join(out_dir, "_m5_info.json"), "w"), indent=2)


def run_host_side(blend_path, ref_kit_dir, out_dir):
    import cv2, numpy as np

    os.makedirs(out_dir, exist_ok=True)
    cmd = [BLENDER, "-b", "-P", os.path.abspath(__file__), "--",
           "--blend", os.path.abspath(blend_path), "--ref-kit", os.path.abspath(ref_kit_dir), "--out", os.path.abspath(out_dir)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    info = json.load(open(os.path.join(out_dir, "_m5_info.json")))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import face_metrics as fm
    ref_front = cv2.imread(os.path.join(ref_kit_dir, "front.png"))
    rf = cv2.imread(os.path.join(out_dir, "_m5_front.png"))
    lm = fm.compare_faces(ref_front, rf)
    nme = lm.get("nme_pct", {})
    rerr = lm.get("ratio_err_pct", {})
    hair_iou = fm.hair_silhouette_iou(ref_front, rf)
    likeness_ok = (lm.get("detected", False) and nme.get("overall", 99) <= 5.0 and nme.get("nose", 99) <= 7.0
                   and nme.get("jaw_contour", 99) <= 6.5 and rerr.get("face_w", 99) <= 5.0
                   and rerr.get("eye_ear", 99) <= 8.0 and hair_iou >= 0.70)

    checks = {
        "head_rig_874_bones": {"pass": 874 in info["armature_bone_counts"], "counts": info["armature_bone_counts"]},
        "blendshapes_858": {"pass": info["blendshape_count"] >= 858, "actual": info["blendshape_count"]},
        "all_textures_linked": {"pass": len(info["missing_images"]) == 0 and info["images_total"] >= 8,
                                "total": info["images_total"], "packed": info["images_packed"], "missing": info["missing_images"]},
        "expression_controls_drive_face": {"pass": info["expression_drives_mesh"]},
        "groom_transparency_bounces": {"pass": info["transparent_max_bounces"] >= 64, "bounces": info["transparent_max_bounces"]},
        "likeness_precheck": {"pass": likeness_ok, "overall_nme_pct": nme.get("overall"), "nose_nme_pct": nme.get("nose"),
                              "jaw_nme_pct": nme.get("jaw_contour"), "face_w_err_pct": rerr.get("face_w"),
                              "eye_ear_err_pct": rerr.get("eye_ear"), "hair_iou": hair_iou},
    }
    overall = all(c["pass"] for c in checks.values())

    # Assemble M6 Likeness Review Pack: Video Front | Render Front | Render 3/4 | Video 3/4 | Render Profile
    h = 700
    def rsh(im, lbl):
        r = cv2.resize(im, (int(im.shape[1] * h / im.shape[0]), h))
        cv2.putText(r, lbl, (12, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 3)
        cv2.putText(r, lbl, (12, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 0, 0), 1)
        return r

    vf = ref_front[240:1040, 60:660]
    v3 = cv2.imread(os.path.join(ref_kit_dir, "left30.png"))[240:1040, 60:660]
    r3 = cv2.imread(os.path.join(out_dir, "_m5_threeq.png"))
    rp = cv2.imread(os.path.join(out_dir, "_m5_profile.png"))
    pack = np.hstack([rsh(vf, "VIDEO FRONT"), rsh(rf, "RENDER FRONT"),
                      rsh(r3, "RENDER 3/4"), rsh(v3, "VIDEO 3/4"), rsh(rp, "RENDER PROFILE")])
    status = f"M5 {'PASS' if overall else 'FAIL'} | NME={nme.get('overall')}% nose={nme.get('nose')}% jaw={nme.get('jaw_contour')}% EAR_err={rerr.get('eye_ear')}% hair_IoU={hair_iou}"
    cv2.putText(pack, status, (12, h - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.62,
                (0, 255, 0) if overall else (0, 80, 255), 2)
    cv2.imwrite(os.path.join(out_dir, "m6_review_pack.jpg"), pack)

    report = {"milestone": "M5_Assembly", "pass": overall, "checks": checks, "info": info, "landmarks": lm,
              "review_pack": os.path.abspath(os.path.join(out_dir, "m6_review_pack.jpg"))}
    json.dump(report, open(os.path.join(out_dir, "m5_report.json"), "w"), indent=2)
    print(json.dumps({"milestone": "M5_Assembly", "pass": overall, "checks": {k: v["pass"] for k, v in checks.items()}}))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--blend", required=True)
    ap.add_argument("--ref-kit", default="gates/ref_kit")
    ap.add_argument("--out", default="gates/out")
    args = ap.parse_args(argv)
    try:
        import bpy  # noqa: F401
        run_blender_side(args.blend, args.ref_kit, args.out)
    except ImportError:
        run_host_side(args.blend, args.ref_kit, args.out)


if __name__ == "__main__":
    main()
