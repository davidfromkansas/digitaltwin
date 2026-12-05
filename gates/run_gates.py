"""Master runner for the MetaHuman Digital Twin layered quality gates (M1-M5)."""
import argparse, json, os, subprocess, sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--take", default="takes/20261202_MySlate_1")
    ap.add_argument("--front", type=int, default=36)
    ap.add_argument("--left", type=int, default=150)
    ap.add_argument("--right", type=int, default=300)
    ap.add_argument("--neutral-verified", choices=["auto", "pass", "fail"], default="auto")
    ap.add_argument("--l1-fbx", default="export/fbx_v4/David_Head.fbx")
    ap.add_argument("--rig", default="export/David_MetaHuman.blend")
    ap.add_argument("--blend", default="export/David_MetaHuman.blend")
    ap.add_argument("--ref-kit", default="gates/ref_kit")
    ap.add_argument("--out", default="gates/out")
    ap.add_argument("--milestones", default="M1,M2,M3,M4,M5")
    args = ap.parse_args()

    want = [m.strip().upper() for m in args.milestones.split(",") if m.strip()]
    here = os.path.dirname(os.path.abspath(__file__))

    cmds = {
        "M1": [sys.executable, os.path.join(here, "m1_capture_gate.py"),
               "--take", args.take, "--front", str(args.front), "--left", str(args.left),
               "--right", str(args.right), "--neutral-verified", args.neutral_verified,
               "--ref-kit", args.ref_kit, "--out", args.out],
        "M2": [sys.executable, os.path.join(here, "m2_shape_gate.py"),
               "--fbx", args.l1_fbx, "--ref-kit", args.ref_kit, "--out", args.out],
        "M3": [sys.executable, os.path.join(here, "m3_rig_gate.py"),
               "--l1-fbx", args.l1_fbx, "--rig", args.rig, "--out", args.out],
        "M4": [sys.executable, os.path.join(here, "m4_surface_gates.py"),
               "--blend", args.blend, "--ref-kit", args.ref_kit, "--layer", "all", "--out", args.out],
        "M5": [sys.executable, os.path.join(here, "m5_assembly_gate.py"),
               "--blend", args.blend, "--ref-kit", args.ref_kit, "--out", args.out],
    }

    summary = {}
    for m in want:
        print(f"=== Running {m} ===", flush=True)
        subprocess.run(cmds[m], check=True)
        rfile = os.path.join(args.out, f"{m.lower()}_report.json")
        if os.path.exists(rfile):
            rep = json.load(open(rfile))
            summary[m] = {"pass": rep["pass"], "report": os.path.abspath(rfile)}

    json.dump(summary, open(os.path.join(args.out, "summary.json"), "w"), indent=2)
    print("\n=== GATE SUMMARY ===")
    for m, s in summary.items():
        print(f"  {m}: {'PASS' if s['pass'] else 'FAIL'}")


if __name__ == "__main__":
    main()
