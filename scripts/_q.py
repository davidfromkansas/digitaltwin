import unreal, json
o={}
for p in ("/Game/TwinPreset/Built/KelvinLidZa/Face/Textures/T_Face_Basecolor_Animated_CM1","/Game/Twin6Groom/T_DavidCM2Zd","/Game/Twin6Groom/T_DavidWM1Ze"):
    a=unreal.load_asset(p); o[p]=[bool(a.get_editor_property("srgb")),str(a.get_editor_property("compression_settings"))]
json.dump(o,open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/_q.json","w"))
