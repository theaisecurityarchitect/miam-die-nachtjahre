"""Liest /tmp/boss.tsv (Bossprobe) und zeigt je Klasse und je Halle: Siege, Dauer, tiefstes Leben, Flaschen."""
import sys, csv, statistics as st
from collections import defaultdict
z=[r for r in csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else '/tmp/boss.tsv'),delimiter='\t') if r.get('ergebnis')]
def zeile(n,l):
    s=[r for r in l if r['ergebnis']=='sieg']; d=[float(r['dauer']) for r in s]
    return f"{n:16} Siege {len(s):3}/{len(l):<3} {100*len(s)/len(l):4.0f} %  Dauer {st.median(d) if d else 0:4.0f}s  tiefstes Leben {st.mean(float(r['tiefstes']) for r in l):3.0f} %  Flaschen {st.mean(float(r['flaschen']) for r in l):.1f}" + (f"  Kraft Ø {st.mean(float(r['kraft']) for r in l):3.0f} %, tiefst {st.mean(float(r['kraftTief']) for r in l):3.0f} %, zu wenig {st.mean(float(r['leer']) for r in l):3.0f} % der Zeit" if l[0].get('kraft') else '')
for k in ('nacht','klasse','halle'):
    g=defaultdict(list)
    for r in z: g[r[k]].append(r)
    print(); [print(zeile(n,l)) for n,l in (sorted(g.items(),key=lambda x:int(x[0])) if k!='klasse' else sorted(g.items(),key=lambda x:(-sum(r['ergebnis']=='sieg' for r in x[1])/len(x[1]),st.mean(float(r['dauer']) for r in x[1]))))]
print('\nVerloren:'); [print(r['klasse'],'Halle',r['halle'],r['ergebnis'],'nach',r['dauer']+'s, Boss noch',r['rest']+' %',r['pfade'],r['haus'],'Nacht',r['nacht']) for r in z if r['ergebnis']!='sieg']
