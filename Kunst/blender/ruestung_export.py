"""Gibt die Ausrüstung als FBX aus: Assets/Nachtjahre/Ruestung/Modelle.
blender -b --factory-startup -P ruestung_export.py -- m|w|klassen|waffen|verzeichnis [platz ...]
  R_<m|w>_<platz>_<form>.fbx  vier Netze <platz>_<form>_<pracht>
  G_<m|w>.fbx                 leib, schuh, haut_voll, haut_ohne
  K_<Klasse>.fbx              kleid, haar_offen, haar_helm, haar_umhang, haar_umhang_helm; mit Beiwerk auch beiwerk, beiwerk_voll, schulter, kopf, mit eigenem Gesicht haut_voll, haut_ohne, augen; ärmellos leib, haut_arme, haut_arme_ohne
  W_<waffe>_<pracht>.fbx      je ein Netz, dieselben Achsen wie die alten Waffen in Figuren/"""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ruestung_waffen import *; from ruestung_kopf import eigen
AUS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'Assets/Nachtjahre/Ruestung/Modelle/')
VERZ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ruestung/verzeichnis.json')
def raus(pfad, obs):
    bpy.ops.object.select_all(action='DESELECT'); st = bpy.data.materials.get('Pracht') or bpy.data.materials.new('Pracht')
    for o in obs:
        o.select_set(True)
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(st); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))
    bpy.ops.export_scene.fbx(filepath=AUS + pfad, use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', use_tspace=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, colors_type='LINEAR')
    print('FBX', pfad, [(o.name, dreiecke(o)) for o in obs if o.type == 'MESH'])
def leeren(): bpy.ops.wm.read_factory_settings(use_empty=True)
def ohne_farben(o): [o.data.color_attributes.remove(a) for a in list(o.data.color_attributes)]
def koerper(w):
    leeren(); s = Schneider(w); s.arm.name = 'Elb'; return s
def teile(k, plaetze):
    s = koerper(k == 'w')
    for pl, (_, formen) in PLAETZE.items():
        if plaetze and pl not in plaetze: continue
        for f in formen: O = [stueck(s, pl, f, p) for p in (1, 2, 3, 4)]; raus(f'R_{k}_{pl}_{f}.fbx', [s.arm] + O); [bpy.data.objects.remove(o) for o in O]
    for n, f in (('faeden', s.faeden), ('handreife', s.handreife), ('koecher', s.koecher_)):
        if plaetze and 'waffe' not in plaetze: continue
        O = []
        for p in (1, 2, 3, 4): s.neu(p); f(); O.append(fertig(s, f'waffe_{n}_{p}'))
        raus(f'R_{k}_waffe_{n}.fbx', [s.arm] + O); [bpy.data.objects.remove(o) for o in O]
    if not plaetze or 'grund' in plaetze:
        s.neu(); s.g_leib(); a = fertig(s, 'leib'); s.neu(); s.g_schuh(); b = fertig(s, 'schuh'); O = [s.arm, a, b]
        O += haeute(s); raus(f'G_{k}.fbx', O)
def haeute(s, arme=False):
    """Kopf und Hals mit und ohne Hände; arme: dazu dieselben zwei mit bloßen Armen"""
    body = s.body; ganz = body.data.copy(); O = []
    for n, ohne, a in (('haut_voll', False, False), ('haut_ohne', True, False), ('haut_arme', False, True), ('haut_arme_ohne', True, True))[:4 if arme else 2]: body.data = ganz.copy(); haut_teil(s, ohne, a); o = body.copy(); o.data = body.data; o.name = n; ohne_farben(o); bpy.context.scene.collection.objects.link(o); O.append(o)
    return O
def klasse(n):
    g = GRUND[n]; O = []; s = koerper(g['weib']); eigen(s, n); s.neu(); s.g_kleid(n); O.append(fertig(s, 'kleid')); haar = s.hair.data
    for um in (False, True):
        for helm in (False, True):
            s.hair.data = haar.copy()
            if helm: s.haar_schnitt(lambda p: p.z > s.rim_(math.atan2(p.x, -(p.y - s.cy))) + .004)
            haar_lang(s, g['haar'], um, helm, .085 if g['waffe'] == 'bogen' else 0, g.get('zopf', 0)); o = s.hair.copy(); o.data = s.hair.data; o.name = 'haar' + ('_umhang' if um else '_offen') + ('_helm' if helm else ''); ohne_farben(o); bpy.context.scene.collection.objects.link(o); O.append(o)
    s.hair.data = haar; O += beiwerkteile(s, n); nackt = bool(g.get('aermellos'))
    if nackt: s.neu(); s.g_frei(); O.append(fertig(s, 'leib'))
    if g.get('gesicht'): O += haeute(s, nackt); s.eyes.name = 'augen'; ohne_farben(s.eyes); O.append(s.eyes)
    raus(f'K_{n}.fbx', [s.arm] + O)
def verzeichnis():
    d = dict(klassen=[dict(name=n, koerper='w' if g['weib'] else 'm', stil=g['stil'], umhang=g['umhang'], zweit=list(g['zweit']), leder=list(g['leder']), waffe=g['waffe'], beiwerk=bool(g.get('beiwerk')), schulter=hasattr(Schneider, 'bs_' + g.get('beiwerk', '?')), kopf=hasattr(Schneider, 'bk_' + g.get('beiwerk', '?')), gesicht=bool(g.get('gesicht')), arme=bool(g.get('aermellos')), schein=list(g.get('schein', (1, 1, 1)))) for n, g in GRUND.items()], familien=[dict(name=n, haltung=h, beigabe=b or '') for n, (_, h, b) in FAMILIEN.items()])
    json.dump(d, open(VERZ, 'w'), indent=1); print('Verzeichnis', len(d['klassen']), len(d['familien']))
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(AUS, exist_ok=True); t = time.time()
    if A[0] in 'mw': teile(A[0], A[1:])
    elif A[0] == 'klassen': [klasse(n) for n in (A[1:] or GRUND)]
    elif A[0] == 'verzeichnis': verzeichnis()
    else:
        for n in [f for f, x in FAMILIEN.items() if x[0]] + ['schild']:
            if A[1:] and n not in A[1:]: continue
            for p in (1, 2, 3, 4): leeren(); raus(f'W_{n}_{p}.fbx', [waffe(n, p)])
    print('FERTIG %.0f s' % (time.time() - t))
