#!/usr/bin/env python3
"""Gleichgewicht der Ausrüstung: typische Helden je Klasse auf Stufe 1, 10, 20, 40, früher (sechs Plätze, Stand 6685a77) gegen heute (elf Plätze).
Würfelt wie Beute.Wuerfle und wählt je Platz das beste aus drei Funden. Aufruf: python3 Werkzeuge/beute_waage.py [Läufe]"""
import random, os, subprocess, sys, types
W = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, W)
import daten_beute as B, daten as D
from collections import defaultdict
alt = types.ModuleType('alt'); exec(subprocess.run(['git', '-C', W, 'show', '6685a77:Werkzeuge/daten_beute.py'], capture_output=True, text=True, check=True).stdout, alt.__dict__)
NEU, KLEID = B.daten(), {k['klasse']: k for k in B.kleid()}
ELEMENTE = list(D.ELEMENTE)
GEFAHR = {1: 1, 10: 10, 20: 22, 40: 40}               # Gegenstandsstufe, auf die man in dieser Heldenstufe trifft
MISCHUNG = {1: None, 10: (.25, .55, .17, .03, 0), 20: (.05, .45, .38, .07, .05), 40: (0, .15, .60, .13, .12)}  # was man dann trägt

def basis(k, st):
    w = defaultdict(float)
    for e in k['werte']: w[e['wert']] += e['zahl']
    w['leben'] += (st-1)*13; w['kraft'] += (st-1)*3; w['ruestung'] += (st-1)*1.5; w['krit'] += .05; w['kritSchaden'] += .5; w['regen'] += 1.2+st*.15; return w
def fertig(k, st, stuecke, neu):
    w = basis(k, st)
    for s in stuecke:
        for a, z in s: w[a] += z
    if neu:
        h = KLEID[k['id']]['haupt']
        for a in ('staerke','geschick','geist','wille'): w[a] += w['attribute']
        w[h] += st-1; w['schaden'] += w[h]*.002; w['ruestung'] += w['staerke']*.4; w['krit'] += w['geschick']*.0004; w['widAlle'] += w['wille']*.0004; w['ruestung'] *= 1+w['ruestungP']
    w['leben'] *= 1+w['lebenP']; return w
def zahlen(k, st, w):
    f = k['faehigkeiten']; el = sum(w[x['element']] for x in f)/len(f); g = GEFAHR[st]
    schaden = (11+2.7*(st-1))*(1+w['schaden']+el)*(1+min(1, w['krit'])*w['kritSchaden'])*(1+w['tempo'])
    rest = 1-w['ruestung']/(w['ruestung']+90+12*g); rest *= 1-min(.6, w['widAlle']+(w['widErde']+w['widFeuer']+w['widEis'])/3); rest *= 1-min(.5, w['block'])*.5
    return w['leben'], schaden, w['ruestung'], w['leben']/rest
def zieh(l, g):
    s = [g(x) for x in l]; return random.choices(l, s)[0] if sum(s) > 0 else None

def stueck_alt(k, platz, st, sel):
    if sel == 4: sel = 2
    if sel == 3:
        u = [x for x in alt.UEBERLIEFERT if x[1] == platz]
        if u: return [(e['wert'], e['zahl']*(1+(st-1)*.04)) for e in random.choice(u)[2]]
        sel = 2
    s = [(e['wert'], e['zahl']*(1+(st-1)*.10)) for e in random.choice(alt.GRUND[platz])[1]]
    frei = [z for z in alt.ZUSAETZE if not z[6] or platz in z[6].split(',')]
    for z in random.sample(frei, min(len(frei), (0,2,4)[sel])): s.append((z[0], random.uniform(z[1], z[2])*(1+(st-1)*z[3])))
    return s
def nutzen(k, wert):
    h = KLEID[k['id']]['haupt']; f = [x['element'] for x in k['faehigkeiten']+k.get('weitere', [])]
    if wert == h: return 2.2
    if wert in ('staerke','geschick','geist','wille'): return .35
    if wert in ELEMENTE: n = f.count(wert); return .6+2.4*n/len(f) if n else 0
    if wert in ('brand','gegenBrand'): return float('feuer' in f)
    if wert == 'gegenFrost': return float('eis' in f)
    if wert == 'gegenFessel': return float('eis' in f or 'gewebe' in f)
    return 1
def stueck_neu(k, platz, st, sel):
    kl = KLEID[k['id']]
    if sel == 3:
        u = [x for x in NEU['ueberliefert'] if x['platz'] == platz]
        return [(e['wert'], e['zahl']*(1+(st-1)*.04)) for e in random.choice(u)['werte']]
    eigen = random.random() < .75
    def g(x):
        if x['platz'] != platz or x['ab'] > st: return 0
        if platz == 'Waffe': return x['aussehen'] == kl['form']
        if x['aussehen'] in ('platte','leder','tuch'): return (x['aussehen'] == kl['art']) == eigen
        return 1
    s = [(e['wert'], e['zahl']*(1+(st-1)*.10)) for e in zieh(NEU['grund'], g)['werte']]; da = set(); hinten = random.random() < .5
    hoch = max(i for i, x in enumerate(B.STUFEN) if st >= x['ab'])
    for _ in range((0,2,4,0,3)[sel]):
        z = zieh(NEU['zusaetze'], lambda x: x['gewicht']*nutzen(k, x['wert']) if x['hinten'] == hinten and x['wert'] not in da and (not x['plaetze'] or platz in x['plaetze'].split(',')) else 0); hinten = not hinten
        if not z: continue
        da.add(z['wert']); r = random.random(); t = max(0, hoch-(0 if r < .5 else 1 if r < .82 else 2)); s.append((z['wert'], random.uniform(z['von'], z['bis'])*(1+(B.STUFEN[t]['mitte']-1)*z['wachstum'])))
    if random.random() < .3: # ein gefasster Stein
        q = random.choice([x for x in NEU['steine'] if x['guete'] == (1 if st < 14 else 2 if st < 30 else 3)]); s += [(e['wert'], e['zahl']) for e in q['waffe' if platz == 'Waffe' else 'schmuck' if platz in ('Amulett','Ring') else 'ruestung']]
    return s
def held(k, st, neu):
    if st == 1: return fertig(k, st, [[('schaden', .05)] + ([('ruestung', 4)] if neu else [])], neu)
    plaetze = ['Waffe','Helm','Schultern','Rüstung','Handschuhe','Gürtel','Stiefel','Umhang','Amulett','Ring','Ring'] if neu else alt.PLAETZE; an = []
    def wert(l): a = zahlen(k, st, fertig(k, st, l, neu)); return a[1]*a[3]
    for p in plaetze:
        kand = [(stueck_neu if neu else stueck_alt)(k, p, max(1, GEFAHR[st]-random.randint(0, 4)), random.choices(range(5), MISCHUNG[st])[0]) for _ in range(3)]
        an.append(max(kand, key=lambda s: wert(an+[s])))
    return fertig(k, st, an, neu)
if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 150; random.seed(3); print('| Klasse | Stufe | Leben früher → heute | Schaden je Treffer | Rüstung | Schaden × | Zähigkeit × |\n|---|---|---|---|---|---|---|'); ges = defaultdict(list)
    for k in D.KLASSEN:
        for st in (1, 10, 20, 40):
            a, b = ([sum(x)/n for x in zip(*[zahlen(k, st, held(k, st, neu)) for _ in range(n)])] for neu in (False, True)); ges[st].append((b[1]/a[1], b[3]/a[3]))
            print(f"| {k['name']} | {st} | {a[0]:.0f} → {b[0]:.0f} | {a[1]:.0f} → {b[1]:.0f} | {a[2]:.0f} → {b[2]:.0f} | {b[1]/a[1]:.2f} | {b[3]/a[3]:.2f} |".replace('.', ','))
    for st, l in ges.items(): print(f"Mittel Stufe {st}: Schaden × {sum(x for x, _ in l)/len(l):.2f}, Zähigkeit × {sum(y for _, y in l)/len(l):.2f}")
