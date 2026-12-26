"""Lädt CC0-Assets von Poly Haven nach Assets/Fremd/PolyHaven. Aufruf im Projektordner: python3 Werkzeuge/hole_polyhaven.py"""
import json, os, urllib.request, concurrent.futures as cf
UA = {"User-Agent": "asset-fetch"}; ROOT = "Assets/Fremd/PolyHaven"
MODELLE = {"ceramic_vase_02": "1k", "antique_ceramic_vase_01": "1k", "brass_vase_03": "1k", "boulder_01": "1k", "rock_moss_set_01": "1k", "gothic_statue": "1k"}
STOFFE = ["rock_boulder_dry", "rock_surface", "rock_face_03", "coast_sand_01", "damp_beach_sand", "cliff_side", "weathered_planks", "rough_linen",
          "leafy_grass", "brown_mud_leaves_01", "ganges_river_pebbles", "jolcham_oak_bark_01", "mossy_rock", "fabric_leather_02",
          "cobblestone_floor_04", "marble_01", "burned_ground_01", "rusty_metal_02", "brown_mud_03"]
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120) as r: return r.read()
def save(u, p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p), exist_ok=True); d = get(u); open(p, "wb").write(d)
jobs = []
for m, res in MODELLE.items():
    f = json.loads(get(f"https://api.polyhaven.com/files/{m}"))["fbx"][res]["fbx"]; b = f"{ROOT}/Modelle/{m}"
    jobs.append((f["url"], f"{b}/{os.path.basename(f['url'])}"))
    for rel, i in f.get("include", {}).items():
        assert ".." not in rel and not rel.startswith("/"); jobs.append((i["url"], f"{b}/{rel}"))
for t in STOFFE:
    f = json.loads(get(f"https://api.polyhaven.com/files/{t}"))
    for k in ("Diffuse", "nor_gl", "Rough", "AO"):
        if k in f: u = f[k]["2k"]["jpg"]["url"]; jobs.append((u, f"{ROOT}/Stoffe/{t}/{os.path.basename(u)}"))
with cf.ThreadPoolExecutor(8) as ex: list(ex.map(lambda j: save(*j), jobs))
print(len(jobs), "Dateien")
