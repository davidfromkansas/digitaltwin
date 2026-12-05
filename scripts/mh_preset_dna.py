"""Export a MetaHuman character's head DNA to disk (read-only on the character). args scripts/_pdna.json {"char": "/MetaHumanCharacter/Optional/Presets/Kelvin", "out": "export/mh_presets/dna/Kelvin"} -> export/take6_groom/mh_preset_dna.json"""
import unreal, json, os
R = "C:/Users/Administrator/repos/metahuman-twin"; out = {}
try:
    A = json.load(open(f"{R}/scripts/_pdna.json")); ch = unreal.load_asset(A["char"]); p = unreal.MetaHumanDNAExportParams(); d = f"{R}/{A['out']}"; os.makedirs(d, exist_ok=True)
    p.set_editor_property("dna_head", True); p.set_editor_property("dna_body", False); p.set_editor_property("external_path", d)
    unreal.MetaHumanCharacterExportBlueprintLibrary.export_dna(ch, p); out["files"] = os.listdir(d)
except Exception as e: out["err"] = repr(e)
json.dump(out, open(f"{R}/export/take6_groom/mh_preset_dna.json", "w"))
