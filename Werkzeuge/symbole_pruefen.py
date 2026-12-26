#!/usr/bin/env python3
"""Meldet, welche verlangten Symbole fehlen oder falsch sind. Aufruf: symbole_pruefen.py [Ordner mit den neuesten Daten]
Fähigkeiten, Gaben und Pfade kommen aus daten_koennen.py, Überliefertes aus daten_beute.py; sonst wird überall in den Nachbarkopien gesucht."""
import importlib.util, pathlib, struct, sys
H = pathlib.Path(__file__).resolve().parent.parent; O = H / 'Assets/Nachtjahre/Resources/Symbole'
sys.dont_write_bytecode = True
def lade(name, *merkmal):
    gut = []
    orte = [pathlib.Path(a) for a in sys.argv[1:]] + [H, H.parent / 'koennen', H.parent / 'beute', pathlib.Path.home() / 'Projekte/Miam-Nachtjahre']
    for o in orte:
        d = o / 'Werkzeuge' / (name + '.py')
        if not d.exists(): continue
        sys.path.insert(0, str(d.parent)); s = importlib.util.spec_from_file_location('m_' + name, d); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); sys.path.pop(0)
        if all(hasattr(m, x) for x in merkmal): gut.append((len(getattr(m, merkmal[0])), -len(gut), d, m))
    if gut: _, _, d, m = max(gut, key=lambda g: g[:2]); print('Daten:', d); return m  # die Kopie mit den meisten Einträgen
    sys.exit(f'{name}.py mit {merkmal} nicht gefunden')
k = lade('daten_koennen', 'GABEN', 'NEU', 'PFADE'); b = lade('daten_beute', 'UEBERLIEFERT'); slug = sys.modules['daten_werk'].slug if 'daten_werk' in sys.modules else b.slug
soll = set()
soll |= {'Koennen/' + f for f in k.ALT} | {'Koennen/' + f['id'] for l in k.NEU.values() for f in l} | {'Koennen/' + f['id'] for kl in k.KLASSEN for f in kl['faehigkeiten'] + kl.get('weitere', [])}
soll |= {f'Koennen/{kl}_g_{g}' for kl, l in k.GABEN.items() for g in l}
for kl, p in k.PFADE.items(): p = list(p); soll |= {f'Koennen/{kl}_p_{x}' for x in p} | {f'Koennen/{kl}_m_{x}_{y}' for i, x in enumerate(p) for y in p[i + 1:]}
ELE = 'erde feuer eis sturm licht dunkel gewebe'.split()
soll |= {f'Sterne/{e}{g}' for e in ELE for g in ('', '_gross')} | {'Sterne/mitte', 'Sterne/ende'} | {f'Steine/stein_{e}_{i}' for e in ELE for i in (1, 2, 3)}
soll |= {f'Stuecke/amulett_{f}_{i}' for f in ('glut', 'stern', 'feder', 'phiole') for i in (1, 2, 3, 4)} | {f'Stuecke/ring_{f}_{i}' for f in ('silber', 'kiel', 'faden', 'stein') for i in (1, 2, 3, 4)}
soll |= {'Zeichen/' + n for n in 'glut schmiede rucksack koennen sterne schloss flasche rolle weg haerten zusaetze fassungen maechte'.split()} | {'Zeichen/leer_' + n for n in 'waffe ruestung helm handschuhe amulett ring schultern guertel stiefel umhang'.split()}
ue = {'Stuecke/u_' + slug(u[0] if isinstance(u, (tuple, list)) else u['name']) for u in b.UEBERLIEFERT}; soll |= ue
da = {str(p.relative_to(O))[:-4]: p for p in O.rglob('*.png')}; fehlt = sorted(soll - set(da)); falsch = [n for n, p in da.items() if struct.unpack('>II', p.read_bytes()[16:24]) != (256, 256)]
print(f'verlangt {len(soll)}, da {len(da)}, {sum(p.stat().st_size for p in da.values()) / 1e6:.1f} MB'); [print('fehlt ', n) for n in fehlt]; [print('nicht 256×256 ', n) for n in falsch]; [print('übrig ', n) for n in sorted(set(da) - soll) if not n.startswith('Stuecke/')]
[print('unbekanntes Überliefertes ', n) for n in sorted(da) if n.startswith('Stuecke/u_') and n not in ue]
print('vollständig' if not fehlt and not falsch else 'UNVOLLSTÄNDIG'); sys.exit(bool(fehlt or falsch))
