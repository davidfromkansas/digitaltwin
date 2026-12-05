import unreal, os
os.makedirs("C:/Users/Administrator/repos/metahuman-twin/export/diag", exist_ok=True)
c = unreal.load_asset("/Game/Twin/David")
st = c.get_editor_property('synthesized_face_textures')
out = "C:/Users/Administrator/repos/metahuman-twin/export/diag"
for k, t in st.items():
    if t is None: unreal.log(f"[TWIN] {k}: None"); continue
    unreal.log(f"[TWIN] {k}: {t.blueprint_get_size_x()}x{t.blueprint_get_size_y()}")
    if k in (unreal.FaceTextureType.BASECOLOR,):
        unreal.RenderingLibrary.export_texture2d(None, t, out, f"synth_{k}.png")
