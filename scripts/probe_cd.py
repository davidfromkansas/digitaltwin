import unreal
for p in ["/Game/Twin6b/MetaHumanCaptureSourceSync_1_Ingested/MySlate_6-CD"] + [a for a in unreal.EditorAssetLibrary.list_assets("/Game/Twin", recursive=True) if a.endswith("-CD")][:1]:
    cd = unreal.load_asset(p)
    unreal.log(f"[PROBE] {p}")
    ex = cd.get_editor_property("capture_excluded_frames")
    unreal.log(f"[PROBE] excluded n={len(ex)}: {[(e.get_editor_property('start_frame'), e.get_editor_property('end_frame')) for e in ex][:40]}")
    for k in ("image_sequences", "depth_sequences"):
        for s in cd.get_editor_property(k):
            unreal.log(f"[PROBE] {k} {s.get_name()} rate={s.get_editor_property('frame_rate_override')} tc={s.get_editor_property('timecode')} tcrate={s.get_editor_property('timecode_rate')}")
