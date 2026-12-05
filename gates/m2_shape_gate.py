"""M2 Shape Gate (L1): eye mirror symmetry (<= 2mm) + 3-angle landmark overlay."""
import argparse, json, math, os, subprocess, sys

BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"


def run_blender_side(fbx_path, ref_kit_dir, out_dir, calib=None):
    import bpy
    from mathutils import Vector

    ref = json.load(open(os.path.join(ref_kit_dir, "ref_kit.json")))
    lens_mm = float(ref["camera"]["lens_mm_36"])
    w_res = int(ref["camera"]["width"])
    h_res = int(ref["camera"]["height"])

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.abspath(fbx_path))
    head = [o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.vertices) > 10000][0]
    me = head.data; mw = head.matrix_world

    # Measure eyeball centroids (material slots containing 'eye' and not 'lash')
    eye_mats = [i for i, m in enumerate(me.materials) if m and "eye" in m.name.lower() and "lash" not in m.name.lower()]
    if len(eye_mats) < 2:
        eye_mats = [3, 4]
    eye_c = []
    for mi in eye_mats[:2]:
        vs = set()
        for p in me.polygons:
            if p.material_index == mi:
                vs.update(p.vertices)
        ws = [mw @ me.vertices[i].co for i in vs]
        eye_c.append(sum(ws, Vector()) / max(len(ws), 1))

    # Sort left (-X) and right (+X)
    e_neg, e_pos = (eye_c[0], eye_c[1]) if eye_c[0].x < eye_c[1].x else (eye_c[1], eye_c[0])
    dx_sym_mm = abs(e_pos.x + e_neg.x) * 1000.0
    dy_mm = abs(e_pos.y - e_neg.y) * 1000.0
    dz_mm = abs(e_pos.z - e_neg.z) * 1000.0
    ipd_mm = (e_pos.x - e_neg.x) * 1000.0
    mid = (e_neg + e_pos) * 0.5

    # Clean clay materials
    for m in me.materials:
        if not m: continue
        m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        if "hide" in m.name.lower() or "lash" in m.name.lower():
            tr = nt.nodes.new("ShaderNodeBsdfTransparent"); nt.links.new(tr.outputs[0], out.inputs[0])
        else:
            bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
            is_eye = "eye" in m.name.lower()
            bs.inputs["Base Color"].default_value = (0.04, 0.02, 0.01, 1) if is_eye else ((0.72, 0.6, 0.52, 1) if calib else (0.72, 0.72, 0.72, 1))
            bs.inputs["Roughness"].default_value = 0.2 if is_eye else 0.6
            nt.links.new(bs.outputs[0], out.inputs[0])

    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'; sc.cycles.samples = 16
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'CUDA'; prefs.get_devices()
    for d in prefs.devices: d.use = d.type != 'CPU'
    sc.render.resolution_x, sc.render.resolution_y = w_res, h_res
    sc.render.film_transparent = True

    cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = lens_mm; cam_d.sensor_fit = 'HORIZONTAL'; cam_d.sensor_width = 36.0
    cam = bpy.data.objects.new("Cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    lt_d = bpy.data.lights.new("L", 'AREA'); lt_d.energy = 70; lt_d.size = 0.9
    lt = bpy.data.objects.new("L", lt_d); sc.collection.objects.link(lt); lt.location = Vector((0.3, -0.8, 1.85))
    lt.rotation_euler = (Vector((0, 0, 1.6)) - lt.location).to_track_quat('-Z', 'Y').to_euler()

    # Render front (0°), left30 (-30°: camera to viewer's right so head looks left), right30 (+30°)
    # match capture perspective: eye-plane distance of the reference camera (+6 cm pivot offset)
    dist = float(ref["camera"].get("face_dist_m", 0.46)) + 0.06
    pivot = Vector((mid.x, mid.y + 0.06, mid.z - 0.015))
    if calib:
        # Calibrated mode: render through the capture camera of each (held-out) reference frame.
        import numpy as np
        from mathutils import Matrix
        for tag, v in calib.items():
            R = np.array(v["R"]); t = np.array(v["t"]); fx, fy, cx, cy = v["K"]
            M = np.eye(4); M[:3, :3] = R @ np.diag([1, -1, -1]); M[:3, 3] = t
            cam.matrix_world = Matrix(M.tolist()); cam_d.lens = fx / w_res * 36.0; cam_d.clip_start = 0.01
            cam_d.shift_x = -(cx - w_res / 2) / w_res; cam_d.shift_y = (cy - h_res / 2) / w_res
            L = M.copy(); L[:3, 3] = t + M[:3, :3] @ np.array([0.12, 0.2, 0.05]); lt.matrix_world = Matrix(L.tolist()); lt_d.energy = 12; lt_d.size = 0.4
            sc.render.filepath = os.path.join(out_dir, f"_m2_clay_{tag}.png")
            bpy.ops.render.render(write_still=True)
    for tag, ang in (() if calib else (("front", 0), ("left30", -30), ("right30", 30))):
        a = math.radians(ang)
        cam.location = Vector((pivot.x + dist * math.sin(a), pivot.y - dist * math.cos(a), pivot.z))
        cam.rotation_euler = (math.radians(90), 0, a)
        sc.render.filepath = os.path.join(out_dir, f"_m2_clay_{tag}.png")
        bpy.ops.render.render(write_still=True)

    metrics = {
        "eye_neg_m": [round(e_neg.x, 4), round(e_neg.y, 4), round(e_neg.z, 4)],
        "eye_pos_m": [round(e_pos.x, 4), round(e_pos.y, 4), round(e_pos.z, 4)],
        "dx_sym_mm": round(dx_sym_mm, 2),
        "dy_mm": round(dy_mm, 2),
        "dz_mm": round(dz_mm, 2),
        "ipd_mm": round(ipd_mm, 2),
        "verts": len(me.vertices),
    }
    json.dump(metrics, open(os.path.join(out_dir, "_m2_metrics.json"), "w"), indent=2)


def run_host_side(fbx_path, ref_kit_dir, out_dir, views=None, view_frames=None, frames_dir=None):
    import cv2, numpy as np

    os.makedirs(out_dir, exist_ok=True)
    cmd = [BLENDER, "-b", "--factory-startup", "-P", os.path.abspath(__file__), "--",
           "--fbx", os.path.abspath(fbx_path), "--ref-kit", os.path.abspath(ref_kit_dir), "--out", os.path.abspath(out_dir)]
    calib = None
    if views:
        allv = json.load(open(views)); fr = [int(x) for x in view_frames.split(",")]
        calib = {tag: dict(allv[str(f)], frame=f) for tag, f in zip(("front", "left30", "right30"), fr)}
        json.dump(calib, open(os.path.join(out_dir, "_m2_calib.json"), "w"))
        cmd += ["--calib", os.path.abspath(os.path.join(out_dir, "_m2_calib.json"))]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    ref = json.load(open(os.path.join(ref_kit_dir, "ref_kit.json")))
    m = json.load(open(os.path.join(out_dir, "_m2_metrics.json")))

    # Build 3-angle 50/50 overlay strip
    panels = []
    # Front: exact eye-to-eye similarity transform
    def photo(tag):
        if calib:
            return cv2.imread(os.path.join(frames_dir, f"video_{calib[tag]['frame']:06d}.jpg"))
        return cv2.imread(os.path.join(ref_kit_dir, f"{tag}.png"))
    photo_f = photo("front")
    clay_f = cv2.imread(os.path.join(out_dir, "_m2_clay_front.png"), cv2.IMREAD_UNCHANGED)
    rgb, alpha = clay_f[:, :, :3], clay_f[:, :, 3]
    dark = (alpha > 128) & (rgb.mean(axis=2) < 40)
    ys, xs = np.where(dark)
    cx = xs.mean()
    src = np.float32([[xs[xs < cx].mean(), ys[xs < cx].mean()], [xs[xs > cx].mean(), ys[xs > cx].mean()]])
    dst = np.float32([ref["front_eyes"]["left"], ref["front_eyes"]["right"]])
    v1, v2 = src[1] - src[0], dst[1] - dst[0]
    scale = float(np.linalg.norm(v2) / max(np.linalg.norm(v1), 1.0))
    ang = float(np.arctan2(v2[1], v2[0]) - np.arctan2(v1[1], v1[0]))
    c, s = scale * math.cos(ang), scale * math.sin(ang)
    M_front = np.array([[c, -s, dst[0][0] - (c * src[0][0] - s * src[0][1])],
                        [s,  c, dst[0][1] - (s * src[0][0] + c * src[0][1])]], dtype=np.float32)
    if calib:
        M_front = np.float32([[1, 0, 0], [0, 1, 0]])  # calibrated cameras: render is already pixel-registered

    for tag in ("left30", "front", "right30"):
        ph = photo(tag)
        cl = cv2.imread(os.path.join(out_dir, f"_m2_clay_{tag}.png"), cv2.IMREAD_UNCHANGED)
        warped = cv2.warpAffine(cl, M_front, (ph.shape[1], ph.shape[0]))
        wa = (warped[:, :, 3:4].astype(np.float32) / 255.0) * 0.50
        ov = (ph * (1.0 - wa) + warped[:, :, :3] * wa).astype(np.uint8)
        crop = ov[250:1030, 80:640]
        crop = cv2.resize(crop, (450, 626))
        cv2.putText(crop, tag.upper(), (12, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 3)
        cv2.putText(crop, tag.upper(), (12, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 1)
        panels.append(crop)

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import face_metrics as fm
    def on_white(im):
        a = im[:, :, 3:4].astype(np.float32) / 255.0
        return (im[:, :, :3] * a + 235 * (1 - a)).astype(np.uint8)
    fm_res = fm.compare_faces(photo_f, on_white(clay_f) if calib else clay_f[:, :, :3])
    side_res = {}
    if calib:
        for tag in ("left30", "right30"):
            side_res[tag] = fm.compare_faces(photo(tag), on_white(cv2.imread(os.path.join(out_dir, f"_m2_clay_{tag}.png"), cv2.IMREAD_UNCHANGED)))

    eye_sym_pass = (m["dx_sym_mm"] <= 2.0) and (m["dy_mm"] <= 2.0) and (m["dz_mm"] <= 2.0)
    ipd_pass = 55.0 <= m["ipd_mm"] <= 78.0
    lm_ok = fm_res.get("detected", False)
    nme = fm_res.get("nme_pct", {})
    rerr = fm_res.get("ratio_err_pct", {})
    face_width_pass = lm_ok and rerr.get("face_w", 99) <= 5.0 and nme.get("jaw_contour", 99) <= 7.0
    nose_pass = lm_ok and rerr.get("nose_len", 99) <= 7.0 and nme.get("nose", 99) <= 7.5
    mouth_pass = lm_ok and rerr.get("mouth_w", 99) <= 7.0 and nme.get("mouth", 99) <= 6.5
    eye_shape_pass = lm_ok and nme.get("eyes", 99) <= 4.0 and rerr.get("eye_ear", 99) <= 8.0
    overall = eye_sym_pass and ipd_pass and face_width_pass and nose_pass and mouth_pass and eye_shape_pass

    out_img = np.hstack(panels)
    lbl = (f"M2 {'PASS' if overall else 'FAIL'} | eye_asym={m['dx_sym_mm']}mm "
           f"face_w={rerr.get('face_w', -1)}% nose={rerr.get('nose_len', -1)}% mouth={nme.get('mouth', -1)}% eyes={nme.get('eyes', -1)}%")
    cv2.putText(out_img, lbl, (12, out_img.shape[0] - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.58,
                (0, 255, 0) if overall else (0, 80, 255), 2)
    cv2.imwrite(os.path.join(out_dir, "m2_overlay_3angles.jpg"), out_img)

    report = {
        "milestone": "M2_Shape",
        "layer": "L1",
        "pass": overall,
        "checks": {
            "eye_mirror_within_2mm": {"pass": eye_sym_pass, "dx_sym_mm": m["dx_sym_mm"], "dy_mm": m["dy_mm"], "dz_mm": m["dz_mm"]},
            "ipd_sanity_55_78mm": {"pass": ipd_pass, "ipd_mm": m["ipd_mm"]},
            "face_width_and_jaw": {"pass": face_width_pass, "face_w_err_pct": rerr.get("face_w"), "jaw_nme_pct": nme.get("jaw_contour")},
            "nose_proportions": {"pass": nose_pass, "nose_len_err_pct": rerr.get("nose_len"), "nose_nme_pct": nme.get("nose")},
            "mouth_proportions": {"pass": mouth_pass, "mouth_w_err_pct": rerr.get("mouth_w"), "mouth_nme_pct": nme.get("mouth")},
            "eye_contour_match": {"pass": eye_shape_pass, "eyes_nme_pct": nme.get("eyes"), "eye_ear_err_pct": rerr.get("eye_ear")},
            "three_angle_overlay_generated": {"pass": True, "image": os.path.abspath(os.path.join(out_dir, "m2_overlay_3angles.jpg"))},
        },
        "metrics": m,
        "landmarks": fm_res,
        "side_landmarks": side_res,
        "calibrated_views": {k: v["frame"] for k, v in calib.items()} if calib else None,
    }
    json.dump(report, open(os.path.join(out_dir, "m2_report.json"), "w"), indent=2)
    print(json.dumps({"milestone": "M2_Shape", "pass": overall, "checks": {k: v["pass"] for k, v in report["checks"].items()}}))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--fbx", required=True)
    ap.add_argument("--ref-kit", default="gates/ref_kit")
    ap.add_argument("--out", default="gates/out")
    ap.add_argument("--views", default=None, help="all_views.json with calibrated capture-camera poses (mesh frame)")
    ap.add_argument("--view-frames", default=None, help="front,left30,right30 frame numbers (held-out frames)")
    ap.add_argument("--frames-dir", default=None)
    ap.add_argument("--calib", default=None)
    args = ap.parse_args(argv)
    try:
        import bpy  # noqa: F401
        run_blender_side(args.fbx, args.ref_kit, args.out, json.load(open(args.calib)) if args.calib else None)
    except ImportError:
        run_host_side(args.fbx, args.ref_kit, args.out, args.views, args.view_frames, args.frames_dir)


if __name__ == "__main__":
    main()
