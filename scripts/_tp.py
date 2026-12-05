import unreal, json
o={}
for n in ("T_DavidWM2Xc","T_DavidCM2Xc","T_DavidWM2Zd","T_DavidCM2Zd"):
    a=unreal.load_asset("/Game/Twin6Groom/"+n); o[n]=[str(a.get_editor_property("compression_settings")), a.get_editor_property("srgb")]
json.dump(o,open("C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/_tp.json","w"))
