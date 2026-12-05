"""M4 Surface Gates (L3 Eyes & Mouth, L4 Skin, L5 Groom).

Each layer can be run independently (--layer L3|L4|L5|all) against a .blend
scene and the frozen Reference Kit.
"""
import argparse, json, math, os, subprocess, sys

BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"


def run_blender_side(blend_path, ref_kit_dir, layer, out_dir):
    import bpy
    from mathutils import Vector

    ref = json.load(open(os.path.join(ref_kit_dir, "ref_kit.json")))
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend_path))

    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'; sc.cycles.samples = 24
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'CUDA'; prefs.get_devices()
    for d in prefs.devices: d.use = d.type != 'CPU'

    trans_bounces = sc.cycles.transparent_max_bounces
    head = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys and len(o.data.shape_keys.key_blocks) > 100][0]
    kbs = head.data.shape_keys.key_blocks
    cam = sc.camera

    info = {
        "transparent_max_bounces": trans_bounces,
        "groom_objects": [],
        "textures": {},
    }
    for o in bpy.data.objects:
        if o.type == 'MESH' and any(k in o.name.lower() for k in ("hair", "brow", "lash")):
            info["groom_objects"].append({
                "name": o.name,
                "verts": len(o.data.vertices),
                "parent": o.parent.name if o.parent else None,
                "parent_bone": o.parent_bone or None,
            })
    for img in bpy.data.images:
        if img.name != "Render Result":
            info["textures"][img.name] = {"size": list(img.size), "packed": img.packed_file is not None}

    layers = ["L3", "L4", "L5"] if layer == "all" else [layer]

    if "L3" in layers:
        # Close-up of eyes (neutral) and mouth (smile/open)
        sc.render.resolution_x, sc.render.resolution_y = 640, 360
        cam.data.lens = 110
        cam.location = Vector((0.0, -0.45, 1.612)); cam.rotation_euler = (math.radians(90), 0, 0)
        sc.render.filepath = os.path.join(out_dir, "_m4_l3_eyes.png")
        bpy.ops.render.render(write_still=True)

        # Smile + slight jaw open to check teeth interior
        for k, v in (("head_lod0_mesh__mouth_cornerPull_left", 0.75), ("head_lod0_mesh__mouth_cornerPull_right", 0.75),
                     ("head_lod0_mesh__jaw_open", 0.35)):
            if k in kbs: kbs[k].value = v
        cam.location = Vector((0.0, -0.45, 1.535))
        sc.render.filepath = os.path.join(out_dir, "_m4_l3_mouth.png")
        bpy.ops.render.render(write_still=True)
        for kb in kbs: kb.value = 0.0

    if "L4" in layers:
        # Calibrated neutral portrait + cheek close-up for skin color & pore detail
        sc.render.resolution_x, sc.render.resolution_y = 600, 750
        cam.data.lens = 85
        cam.location = Vector((0.0, -0.78, 1.595)); cam.rotation_euler = (math.radians(90), 0, 0)
        sc.render.filepath = os.path.join(out_dir, "_m4_l4_portrait.png")
        bpy.ops.render.render(write_still=True)

        sc.render.resolution_x, sc.render.resolution_y = 512, 512
        cam.data.lens = 120
        cam.location = Vector((0.03, -0.36, 1.59))
        sc.render.filepath = os.path.join(out_dir, "_m4_l4_closeup.png")
        bpy.ops.render.render(write_still=True)

    if "L5" in layers:
        # Front + 3/4 silhouette renders for groom check
        sc.render.resolution_x, sc.render.resolution_y = 600, 750
        cam.data.lens = float(ref["camera"]["lens_mm_36"])
        for tag, ang in (("front", 0), ("threeq", 35)):
            a = math.radians(ang)
            cam.location = Vector((0.55 * math.sin(a), -0.55 * math.cos(a) - 0.04, 1.60))
            cam.rotation_euler = (math.radians(90), 0, a)
            sc.render.filepath = os.path.join(out_dir, f"_m4_l5_{tag}.png")
            bpy.ops.render.render(write_still=True)

    json.dump(info, open(os.path.join(out_dir, "_m4_info.json"), "w"), indent=2)


def run_host_side(blend_path, ref_kit_dir, layer, out_dir):
    import cv2, numpy as np

    os.makedirs(out_dir, exist_ok=True)
    cmd = [BLENDER, "-b", "-P", os.path.abspath(__file__), "--",
           "--blend", os.path.abspath(blend_path), "--ref-kit", os.path.abspath(ref_kit_dir),
           "--layer", layer, "--out", os.path.abspath(out_dir)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    ref = json.load(open(os.path.join(ref_kit_dir, "ref_kit.json")))
    info = json.load(open(os.path.join(out_dir, "_m4_info.json")))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import face_metrics as fm
    ref_front = cv2.imread(os.path.join(ref_kit_dir, "front.png"))
    layers = ["L3", "L4", "L5"] if layer == "all" else [layer]
    results = {}

    if "L3" in layers:
        eyes = cv2.imread(os.path.join(out_dir, "_m4_l3_eyes.png"))
        mouth = cv2.imread(os.path.join(out_dir, "_m4_l3_mouth.png"))
        band = eyes[110:250, 120:520]
        gray = cv2.cvtColor(band, cv2.COLOR_BGR2GRAY)
        iris_px = band[gray <= np.percentile(gray, 4)]
        iris_lab = cv2.cvtColor(iris_px.reshape(-1, 1, 3), cv2.COLOR_BGR2LAB).reshape(-1, 3).mean(axis=0)
        ref_iris = np.array(ref["summary_lab"]["iris"])
        iris_de = float(np.linalg.norm(iris_lab - ref_iris))
        port_path = os.path.join(out_dir, "_m4_l4_portrait.png")
        lm = fm.compare_faces(ref_front, cv2.imread(port_path)) if os.path.exists(port_path) else {}
        ear_err = lm.get("ratio_err_pct", {}).get("eye_ear", 99.0)
        eyes_nme = lm.get("nme_pct", {}).get("eyes", 99.0)
        l3_pass = (iris_de <= 15.0) and (ear_err <= 8.0) and (eyes_nme <= 3.5)
        comp = np.vstack([eyes, mouth])
        cv2.putText(comp, f"L3 Eyes/Mouth {'PASS' if l3_pass else 'FAIL'} | iris dE={iris_de:.1f} EAR_err={ear_err:.1f}% eyes_NME={eyes_nme:.1f}%",
                    (12, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0) if l3_pass else (0, 80, 255), 2)
        cv2.imwrite(os.path.join(out_dir, "m4_l3_eyes_mouth.jpg"), comp)
        results["L3_Eyes_Mouth"] = {"pass": l3_pass, "iris_delta_e": round(iris_de, 1),
                                    "eye_ear_err_pct": ear_err, "eyes_nme_pct": eyes_nme,
                                    "image": os.path.abspath(os.path.join(out_dir, "m4_l3_eyes_mouth.jpg"))}

    if "L4" in layers:
        port = cv2.imread(os.path.join(out_dir, "_m4_l4_portrait.png"))
        close = cv2.imread(os.path.join(out_dir, "_m4_l4_closeup.png"))
        h, w = port.shape[:2]
        patches = [port[int(h*0.30):int(h*0.36), int(w*0.44):int(w*0.56)],
                   port[int(h*0.52):int(h*0.58), int(w*0.33):int(w*0.41)],
                   port[int(h*0.52):int(h*0.58), int(w*0.59):int(w*0.67)]]
        rend_lab = np.mean([cv2.cvtColor(p, cv2.COLOR_BGR2LAB).reshape(-1, 3).mean(axis=0) for p in patches], axis=0)
        ref_skin = np.array(ref["summary_lab"]["skin"])
        skin_de = float(np.linalg.norm(rend_lab - ref_skin))
        lap_var = float(cv2.Laplacian(cv2.cvtColor(close, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var())
        l4_pass = (skin_de <= 10.0) and (lap_var >= 15.0)
        close_r = cv2.resize(close, (int(close.shape[1] * h / close.shape[0]), h))
        comp = np.hstack([port, close_r])
        cv2.putText(comp, f"L4 Skin {'PASS' if l4_pass else 'FAIL'} | skin dE={skin_de:.1f} (<=10) detail={lap_var:.1f}",
                    (12, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 0) if l4_pass else (0, 80, 255), 2)
        cv2.imwrite(os.path.join(out_dir, "m4_l4_skin.jpg"), comp)
        results["L4_Skin"] = {"pass": l4_pass, "skin_delta_e": round(skin_de, 1), "detail_lap_var": round(lap_var, 1),
                              "image": os.path.abspath(os.path.join(out_dir, "m4_l4_skin.jpg"))}

    if "L5" in layers:
        g_front = cv2.imread(os.path.join(out_dir, "_m4_l5_front.png"))
        g_3q = cv2.imread(os.path.join(out_dir, "_m4_l5_threeq.png"))
        ph_f = ref_front[240:1040, 60:660]
        ph_r = cv2.imread(os.path.join(ref_kit_dir, "left30.png"))[240:1040, 60:660]
        h = 650
        def rsh(im): return cv2.resize(im, (int(im.shape[1] * h / im.shape[0]), h))
        comp = np.hstack([rsh(ph_f), rsh(g_front), rsh(g_3q), rsh(ph_r)])
        has_hair = any("hair" in g["name"].lower() for g in info["groom_objects"])
        has_brow = any("brow" in g["name"].lower() for g in info["groom_objects"])
        bounces_ok = info["transparent_max_bounces"] >= 64
        parented_ok = all(g["parent_bone"] == "head" for g in info["groom_objects"])
        hair_iou = fm.hair_silhouette_iou(ref_front, g_front)
        lm_g = fm.compare_faces(ref_front, g_front)
        brow_nme = lm_g.get("nme_pct", {}).get("brows", 99.0)
        l5_pass = has_hair and has_brow and bounces_ok and parented_ok and (hair_iou >= 0.70) and (brow_nme <= 5.0)
        cv2.putText(comp, f"L5 Groom {'PASS' if l5_pass else 'FAIL'} | hair_IoU={hair_iou:.2f} (>=0.70) brow_NME={brow_nme:.1f}% bounces={info['transparent_max_bounces']}",
                    (12, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 0) if l5_pass else (0, 80, 255), 2)
        cv2.imwrite(os.path.join(out_dir, "m4_l5_groom.jpg"), comp)
        results["L5_Groom"] = {"pass": l5_pass, "has_hair": has_hair, "has_brow": has_brow,
                               "transparent_max_bounces": info["transparent_max_bounces"], "parented_to_head": parented_ok,
                               "hair_silhouette_iou": hair_iou, "brow_nme_pct": brow_nme,
                               "image": os.path.abspath(os.path.join(out_dir, "m4_l5_groom.jpg"))}

    overall = all(r["pass"] for r in results.values())
    report = {"milestone": "M4_Surface", "pass": overall, "layers": results}
    json.dump(report, open(os.path.join(out_dir, "m4_report.json"), "w"), indent=2)
    print(json.dumps({"milestone": "M4_Surface", "pass": overall, "layers": {k: v["pass"] for k, v in results.items()}}))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--blend", required=True)
    ap.add_argument("--ref-kit", default="gates/ref_kit")
    ap.add_argument("--layer", choices=["L3", "L4", "L5", "all"], default="all")
    ap.add_argument("--out", default="gates/out")
    args = ap.parse_args(argv)
    try:
        import bpy  # noqa: F401
        run_blender_side(args.blend, args.ref_kit, args.layer, args.out)
    except ImportError:
        run_host_side(args.blend, args.ref_kit, args.layer, args.out)


if __name__ == "__main__":
    main()
