"""Hat jeder gesprochene Text eine Aufnahme, und ist es dieselbe Fassung? Vergleicht Code und Spieldaten mit der Sprechertabelle in docs/12-Ton.md, dem Klangbestand und der Länge der Aufnahmen."""
import re, json, glob, subprocess, os, sys, unicodedata
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')
N = lambda s: re.sub(r'\s+', ' ', re.sub(r'\{[^}]*\}', '#', unicodedata.normalize('NFC', s))).replace('\\"', '"').strip()
def blaetter(x): # alle Texte der Spieldaten, Listen als fortlaufender Text
    if isinstance(x, str): yield N(x)
    elif isinstance(x, (list, dict)):
        for y in (x.values() if isinstance(x, dict) else x): yield from blaetter(y)
doku = {m[1]: N(m[2].split(' | ')[0]) for m in re.finditer(r'^\| `(Stimme [^`]+)` \| (.+?) \|$', open('docs/12-Ton.md').read(), re.M)}
bestand = unicodedata.normalize('NFC', open('Assets/Nachtjahre/Resources/Bestand.asset').read()); bestand = re.sub(r'\\x([0-9A-F]{2})', lambda m: chr(int(m[1], 16)), re.sub(r'\\u([0-9A-Fa-f]{4})', lambda m: chr(int(m[1], 16)), bestand))
klang = set(re.findall(r'name: "?(Stimme [^"\n]+)"?', bestand)); code = {f: unicodedata.normalize('NFC', open(f).read()) for f in glob.glob('Assets/Nachtjahre/Skripte/*.cs')}
daten = json.dumps(json.load(open('Assets/Nachtjahre/Resources/Daten/Spieldaten.json')), ensure_ascii=False); alles = ' '.join(N(t) for s in code.values() for t in re.findall(r'"((?:\\.|[^"\\])*)"', s)) + ' ' + ' '.join(blaetter(json.loads(daten)))
namen = {}
for f, s in code.items():
    for n in re.findall(r'"(Stimme [^"]+)"', s): namen.setdefault(n, os.path.basename(f))
for n in re.findall(r'"(Stimme [^"]+)"', daten): namen.setdefault(n, 'Spieldaten')
fehlt = [f'{n} ({o})' for n, o in sorted(namen.items()) if n not in klang and not n.endswith(' ') and not re.match('Stimme (am|der|des) ', n)]; print(len(namen), 'Namen im Spiel,', len(klang), 'Aufnahmen im Bestand. Ohne Aufnahme:', fehlt or 'keine')
print('Aufnahme, die niemand ruft:', sorted(k for k in klang if k not in namen) or 'keine')
anders = []
for n, t in doku.items():
    if t in alles: continue
    teile = [x for x in re.split(r'(?<=[.!?“]) ', t) if x not in alles]; anders.append((n, teile[:3]))
print(len(doku), 'Sprechertexte in docs/12. Nicht wörtlich im Spiel:', *(anders or ['keine']), sep='\n  '); print('Aufnahme ohne Text in docs/12:', sorted(k for k in klang if k not in doku) or 'keine')
# Länge: Der Sprecher schafft 11 bis 19 Zeichen je Sekunde. Was weit daneben liegt, gehört zu einer anderen Fassung
import wave
quelle = open('Assets/Nachtjahre/Editor/HallenBauer.cs').read(); datei = {unicodedata.normalize('NFC', b): a for a, b in re.findall(r'"(stimme_[^"]+)" => "(Stimme [^"]+)"', quelle)}; schief = []
for n, t in doku.items():
    f = f"Assets/Nachtjahre/Ton/Stimme/{datei.get(n) or 'stimme_' + unicodedata.normalize('NFD', n[7:].lower().replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue')).encode('ascii', 'ignore').decode()}.wav"
    if not os.path.exists(f): schief.append((n, 'Datei nicht gefunden')); continue
    with wave.open(f) as w: d = w.getnframes() / w.getframerate()
    if not 10 <= len(t) / d <= 20: schief.append((n, f'{len(t)} Zeichen in {d:.1f} s'))
print('Länge passt nicht:', *(schief or ['keine']), sep='\n  ')
