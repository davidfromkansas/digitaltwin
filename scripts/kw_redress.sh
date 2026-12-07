# kw_redress.sh : reapply David's skin, lash and eye settings to BuiltMH (anything that re-runs the actor's construction, e.g. moving it, the light script or a texture import, resets them to Kelvin's stock materials) and print the maps now on the face. Run with ". scripts/kw_redress.sh"
R=C:/Users/Administrator/repos/metahuman-twin; for s in mh_bm_skin mh_bm_lash _lm2 mh_bm_eyes; do python scripts/run_in_editor.py $R/scripts/$s.py >/dev/null; sleep 5; done
python scripts/run_in_editor.py $R/scripts/_sec.py >/dev/null; sleep 2      # lid shadow layer mesh shown/hidden as scripts/_sec.json says (hidden since pass 162)
python scripts/run_in_editor.py $R/scripts/_sk3.py >/dev/null; sleep 2; python -c "
import json;d=json.load(open('export/take6_groom/_sk3.json'));print({k.split('_')[0]:[v.get(n) for n in ('Basecolor Baked','Iris Basecolor Baked','Sclera Basecolor Baked') if v.get(n)] for k,v in d.items() if k.startswith(('head_shader','eyeLeft','eyeRight'))})"
