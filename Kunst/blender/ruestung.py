"""Ausrüstung in Teilen: jedes Stück einzeln, für beide Elbenkörper, in vier Prachtstufen.
Alle Teile hängen am selben Skelett. Statt eigener Bilder trägt jede Fläche ihren Werkstoff (Feld im Bogen von
ruestung_stoffe.py), Musterkoordinaten, Randabstand, Verdeckung und Leuchtstärke in den Ecken.

Abstände von der Haut (Meter), damit alles mit allem zusammenpasst:
Leib .007 | Kleid .014 | Rüstung .020-.036 | Gürtel .042 | Stiefel .012, Schienen .034 | Umhang .056 | Haar .072"""
from figuren import *
PLATTE, LBLATT, SBLATT, SEGEL, LICHT = 17, 18, 19, 20, 21
FELD = {DUNKEL: 0, STOFF: 1, STOFF2: 2, SILBER: 3, GOLD: 4, LEDER: 5, HOLZ: 6, KETTE: 7, KRISTALL: 8, FEDER: 9, FELL: 10, PLATTE: 11, LBLATT: 12, SBLATT: 13, SEGEL: 14, LICHT: 15, SEIL: 6, EISEN: 3, KNOCHEN: 6, SACK: 14}
KACHEL = [9, 6, 6, 4, 10, 6, 4, 9, 14, 1, 5, 1, 1, 1, 3.4, 1] # Kacheln je Meter, 1 = Muster füllt das Teil genau
# Leuchtstärke je Werkstoff und Pracht: (Fläche, Adern und Rand)
GLUT = {STOFF: ((0, 0), (0, 0), (0, .30), (0, .85)), STOFF2: ((0, 0), (0, 0), (0, .22), (0, .7)), SEGEL: ((0, 0), (0, 0), (0, .35), (0, .9)), KRISTALL: ((0, 0), (0, .25), (.30, .6), (.5, .7)),
        PLATTE: ((0, 0), (0, .12), (0, .45), (0, .85)), LBLATT: ((0, 0), (0, .06), (0, .38), (0, .75)), SBLATT: ((0, 0), (0, .06), (0, .45), (0, .95)), SILBER: ((0, 0), (0, .10), (0, .22), (0, .6)), LICHT: ((0, 0), (.3, 0), (.7, 0), (1, 0)), FEDER: ((0, 0), (0, 0), (0, .25), (0, .85))}
ZIERBLATT = {SILBER: PLATTE, LEDER: LBLATT, STOFF2: SBLATT}

# Klassen: Körper, Haarlänge, Farben (linear: Zweitstoff, Leder, Haar) und Grundkleid. Eine neue Klasse braucht nur eine Zeile hier
# und eine Waffenfamilie in ruestung_waffen.py. Hemd: (Stoff, Ärmel, Weite, Ausschnitt, Abstand); Rock: (Stoff, Saumhöhe, Weite, offen, Spalt, Falten, Abstand)
# Dazu kommt auf Wunsch das Zeichen der Klasse: beiwerk='name' ruft b_name (über Kleid und Rüstung), bs_name (Schulter) und bk_name (Kopf);
# schein = Licht ihrer Lampen und Steine (linear). Danach: Eintrag in Figurenbau.cs, HAUS in ruestung_schau.py, Export 'klassen', 'waffen', 'verzeichnis'.
GRUND = {
    'Krieger': dict(stil='platte', umhang='segel', weib=False, haar=.14, frisur='wacht', zweit=(.62, .66, .72), leder=(.10, .062, .045), haarfarbe=(.085, .062, .050), haut=(.80, .60, .47), waffe='speer', links='schild', beiwerk='wacht', schein=(.40, .72, 1.), zier=1,
        gesicht=dict(kiefer=.14, kinnbreit=.18, kinn=(-.005, -.003), wange=.0015, nasebreit=.10, nase=(.002, -.003), hoecker=.0060, auge=-.07, schraeg=-.05, wulst=.0035, brauehoch=-.0015, zorn=.0045, brauegerade=0.45, brauen=(1.20, .0, 1.04), mundbreit=.06, mundwinkel=-.0012, ohr=.02, ohrhoch=.02, ohrhinten=.08),
        kleid=[('hemd', KETTE, .66, 0, -.012, .014), ('rock', STOFF2, .52, .060, .05, .26, 11, .012), ('schienen', LEDER), ('bund', LEDER)]),
    'Klinge': dict(stil='leder', umhang='segel', weib=True, haar=0, frisur='knoten', zweit=(.30, .29, .30), leder=(.085, .050, .040), haarfarbe=(.36, .105, .035), haut=(1., .84, .76), waffe='schwert', beiwerk='fackel', schein=(1., .46, .10), zier=1,
        gesicht=dict(kiefer=-.06, kinnbreit=-.06, kinn=(-.003, .003), wange=.0025, nasebreit=.02, nase=(-.003, .004), auge=.05, schraeg=.12, zorn=.001, brauehoch=.001, brauegerade=0.55, brauen=(.95, .0010, .98), mundbreit=.06, mundwinkel=.0022, lippen=.001, ohr=.06, ohrhoch=.20),
        kleid=[('hemd', STOFF2, .97, 0, -.006, .010), ('hemd', STOFF, .22, 0, .050, .017), ('rock', STOFF, .66, .06, .30, .40, 9, .016), ('stulpen', LEDER), ('schienen', LEDER), ('bund', LEDER)]),
    'Bogenschuetze': dict(stil='leder', umhang='feder', weib=False, haar=0, frisur='lauf', zweit=(.33, .34, .32), leder=(.17, .095, .050), haarfarbe=(.070, .040, .026), haut=(.60, .425, .325), waffe='bogen', beiwerk='grenz', kopf=True, schein=(.45, 1., .55), zier=1,
        gesicht=dict(kiefer=-.08, kinnbreit=-.08, kinn=(-.003, -.002), wange=.0045, nasebreit=.14, nase=(.004, -.002), hoecker=.0020, auge=-.04, schraeg=.08, wulst=.001, brauehoch=-.001, zorn=.004, brauegerade=0.5, brauen=(.98, .001, 1.), mundbreit=-.02, ohr=.12, ohrhoch=.06, ohrhinten=.18),
        kleid=[('hemd', STOFF2, .97, 0, -.006, .010), ('hemd', STOFF, .46, 0, .04, .017), ('rock', STOFF, .58, .05, .14, .36, 9, .016), ('schienen', LEDER), ('binden', LEDER), ('bund', LEDER)]),
    'Magier': dict(stil='tuch', umhang='pelz', weib=False, haar=.40, frisur='glatt', zweit=(.24, .28, .48), leder=(.075, .060, .085), haarfarbe=(.66, .69, .75), haut=(.86, .70, .54), waffe='kristallstab', beiwerk='adern', schein=(.42, .74, 1.), zier=2,
        gesicht=dict(kiefer=-.14, kinnbreit=-.16, kinn=(-.001, -.006), wange=.0040, nasebreit=-.10, nase=(.002, .001), hoecker=.0010, auge=.02, schraeg=.10, zorn=.0055, brauehoch=.002, brauegerade=1., brauen=(.70, .001, 1.04), mundbreit=-.06, ohr=.14, ohrhoch=.10, ohrhinten=.10),
        kleid=[('hemd', STOFF2, .97, .10, -.006, .010), ('hemd', STOFF, .84, .85, .03, .020), ('rock', STOFF2, .055, .08, 0, 0, 13, .010), ('rock', STOFF, .06, .11, .10, .22, 13, .020), ('bund', STOFF2), ('steh', STOFF2, .080)]),
    'Priesterin': dict(stil='tuch', umhang='feder', weib=True, haar=0, frisur='turm', zweit=(.80, .72, .56), leder=(.22, .14, .080), haarfarbe=(.030, .024, .024), haut=(.40, .265, .200), waffe='sternstab', beiwerk='glut', kopf=True, schein=(1., .60, .20), zier=2,
        gesicht=dict(kiefer=.02, kinnbreit=-.04, kinn=(-.001, -.002), wange=.0040, nasebreit=.34, nase=(.001, .0), auge=.02, schraeg=.08, zorn=.0055, brauehoch=.0025, brauegerade=0.9, brauen=(.85, .0026, 1.02), mundbreit=.08, lippen=.0045, mundwinkel=.0012, ohr=.10, ohrhoch=.22),
        kleid=[('hemd', STOFF, .84, .9, .03, .018), ('rock', STOFF2, .05, .08, 0, 0, 13, .010), ('rock', STOFF, .07, .11, .10, .30, 13, .020), ('bund', STOFF2)]),
    'Heilerin': dict(stil='tuch', umhang='segel', weib=True, haar=.34, zopf=1.30, frisur='garn', zweit=(.70, .68, .58), leder=(.18, .11, .065), haarfarbe=(.21, .105, .050), haut=(1., .86, .75), waffe='faeden', beiwerk='garn', kopf=True, schein=(.40, 1., .62), zier=1,
        gesicht=dict(kiefer=.12, kinnbreit=.08, kinn=(.001, .001), wange=.0015, nasebreit=.10, nase=(-.001, .001), auge=.04, schraeg=-.08, zorn=.0080, brauehoch=.002, brauegerade=1.5, brauen=(.80, .0018, .94), mundbreit=.06, mundwinkel=.0025, lippen=.0015, ohr=-.06, ohrhinten=.18, ohrhoch=-.02),
        kleid=[('hemd', STOFF2, .72, .20, 0, .011), ('hemd', STOFF, .36, .30, .04, .018), ('rock', STOFF, .09, .10, 0, 0, 13, .014), ('bund', LEDER)]),
    'Nachtelbpriesterin': dict(stil='tuch', umhang='feder', weib=True, haar=0, frisur='schnitt', zweit=(.10, .010, .035), leder=(.050, .040, .060), haarfarbe=(1., 1., 1.), haut=(.115, .14, .26), waffe='spinnenstab', beiwerk='netz', schein=(.70, .30, 1.), zier=2,
        gesicht=dict(kiefer=-.10, kinnbreit=-.12, kinn=(-.002, -.005), wange=.0050, nasebreit=-.06, nase=(.002, -.001), hoecker=.0015, auge=.06, schraeg=.18, zorn=.002, brauehoch=.001, brauegerade=0.5, brauen=(.75, .0020, 1.06), mundbreit=-.02, lippen=.0025, mundwinkel=-.0010, ohr=.30, ohrhoch=.16, ohrhinten=.14),
        kleid=[('hemd', STOFF, .97, .22, .0, .012), ('rock', STOFF2, .05, .08, 0, 0, 13, .010), ('rock', STOFF, .06, .10, .20, .42, 11, .020), ('bund', STOFF2), ('steh', STOFF, .100)]),
    'Nachtschuldner': dict(stil='tuch', umhang='segel', weib=False, haar=.34, zweit=(.026, .021, .044), leder=(.095, .020, .026), frisur='alt', haarfarbe=(.34, .33, .36), haut=(.80, .78, .70),
        gesicht=dict(kiefer=-.12, kinnbreit=-.10, kinn=(-.004, -.006), wange=.0045, nasebreit=-.10, nase=(.004, -.006), hoecker=.0055, auge=-.12, schraeg=-.06, wulst=.004, brauehoch=.001, zorn=.004, brauen=(1.25, .0015, 1.06), mundbreit=-.04, mundwinkel=-.0025, ohr=.16, ohrhoch=.04, ohrhinten=.12),
        waffe='schuldbuch', beiwerk='nacht', schein=(1., .62, .25), zier=1, kleid=[('hemd', STOFF2, .92, .35, -.012, .018), ('rock', STOFF, .06, .05, 0, 0, 17, .010), ('rock', STOFF2, .045, .085, .06, .16, 17, .021), ('bund', LEDER), ('steh', STOFF2, .115), ('spangen',)]),
    'Waldrufer': dict(stil='tuch', umhang='pelz', weib=True, haar=.34, frisur='locken', zweit=(.075, .125, .045), leder=(.13, .075, .038), haarfarbe=(.17, .070, .034), haut=(.50, .345, .265),
        gesicht=dict(kiefer=.10, kinnbreit=.10, kinn=(-.001, .002), wange=.0035, nasebreit=.34, nase=(.003, .001), auge=.03, schraeg=.10, zorn=.0045, brauehoch=.0005, brauegerade=.3, brauen=(1.15, .0012, 1.), mundbreit=.12, lippen=.0035, mundwinkel=.0015, ohr=.12, ohrhoch=.18),
        waffe='krummstab', beiwerk='wald', kopf=True, schein=(.40, 1., .45), zier=1, kleid=[('hemd', STOFF2, .55, .25, .05, .016), ('rock', STOFF, .52, .08, .10, .35, 9, .014), ('rock', LEDER, .62, .06, .45, .40, 9, .026), ('bund', LEDER), ('kragen', LEDER, 11, .085)]),
    'Nebelrufer': dict(stil='leder', umhang='segel', weib=True, haar=0, frisur='bob', zweit=(.27, .33, .36), leder=(.034, .037, .046), haarfarbe=(.30, .36, .40), haut=(.80, .90, 1.),
        gesicht=dict(kiefer=-.10, kinnbreit=-.14, kinn=(.001, -.003), wange=.0030, nasebreit=-.10, nase=(-.002, -.002), hoecker=.002, auge=.10, schraeg=-.08, zorn=.0075, brauehoch=.003, brauegerade=.7, brauen=(.55, .0005, .92), mundbreit=-.10, mundwinkel=-.0015, ohr=-.04, ohrhinten=.30, ohrhoch=-.08),
        waffe='bootshaken', beiwerk='nebel', schein=(.22, .56, 1.), zier=1, kleid=[('hemd', KETTE, .30, 0, -.012, .012), ('rock', STOFF, .46, .025, .10, .30, 9, .006), ('hemd', LEDER, .88, .28, .055, .021), ('rock', LEDER, .15, .12, .16, .38, 9, .030), ('steh', LEDER, .095)]),
    'Schwurhueter': dict(stil='platte', umhang='pelz', weib=False, haar=0, frisur='kraus', zweit=(.80, .74, .60), leder=(.20, .125, .070), haarfarbe=(.035, .028, .026), haut=(.36, .235, .175),
        gesicht=dict(kiefer=.10, kinnbreit=.16, kinn=(.003, -.004), wange=.002, nasebreit=.42, nase=(.003, .002), auge=.02, schraeg=.0, zorn=.005, brauehoch=.0015, brauen=(1.05, .001, .98), mundbreit=.12, lippen=.0045, mundwinkel=.001, ohr=.02, ohrhoch=.06),
        waffe='streitkolben', beiwerk='schwur', schein=(1., .58, .22), zier=1, kleid=[('hemd', KETTE, .52, .15, -.012, .017), ('rock', STOFF, .34, .08, .05, .30, 11, .014)]),
    # Welle 2, mit eigenem Gesicht (ruestung_kopf.py). gesicht: Maße als Anteil oder in Metern, brauen = (Stärke, Bogen, Länge); frisur ruft fr_<name>; haar=0: nichts fällt über den Nacken
    'Tuerschatten': dict(stil='leder', umhang='segel', weib=False, haar=0, frisur='kurz', zweit=(.30, .285, .26), leder=(.040, .034, .036), haarfarbe=(.055, .036, .026), haut=(.90, .84, .80), waffe='dolche', beiwerk='tuer', schein=(.62, .72, 1.), zier=1,
        gesicht=dict(kiefer=-.10, kinnbreit=-.16, kinn=(-.002, -.007), wange=.0035, nasebreit=-.18, nase=(.007, .001), hoecker=.0025, auge=-.06, schraeg=.10, brauehoch=-.001, zorn=.002, brauen=(.62, -.001, .94), mundbreit=-.10, ohr=.10, ohrhinten=.35, ohrhoch=-.12),
        kleid=[('hemd', STOFF, .96, 0, -.006, .010), ('rock', STOFF, .60, .035, .06, .26, 9, .006), ('hemd', LEDER, .30, 0, .045, .017), ('rock', LEDER, .70, .05, .16, .34, 9, .018), ('wickel', LEDER), ('bund', STOFF2), ('binden', STOFF2)]),
    'Winteraxt': dict(stil='platte', umhang='pelz', weib=False, haar=.30, zopf=1.5, frisur='zopf', zweit=(.50, .46, .39), leder=(.125, .068, .038), haarfarbe=(.66, .60, .54), haut=(1., .95, .95), waffe='grossaxt', beiwerk='winter', schein=(.45, .80, 1.), zier=1,
        gesicht=dict(kiefer=.15, kinnbreit=.20, kinn=(-.003, -.003), wange=.0015, nasebreit=.26, nase=(.003, -.002), hoecker=.0045, auge=-.10, schraeg=-.10, wulst=.003, brauehoch=-.002, zorn=.0015, augenweit=.001, brauen=(1.12, .0, 1.), mundbreit=.08, ohr=-.14, ohrhoch=.10, kerbe=(.121, .06, 1.7135)),
        kleid=[('hemd', STOFF2, .98, 0, 0, .012), ('hemd', STOFF, .46, .30, .02, .020), ('rock', STOFF, .47, .085, .04, .20, 9, .018), ('bund', LEDER), ('binden', LEDER)]),
    # Welle 3. aermellos: eigener leib ohne Ärmel und Haut bis zur Schulter, solange keine Rüstung angelegt ist
    'Breschenschmied': dict(stil='platte', umhang='segel', weib=False, haar=0, frisur='buerste', zweit=(.34, .30, .25), leder=(.17, .078, .036), haarfarbe=(.25, .22, .20), haut=(.86, .66, .54), waffe='schmiedehammer', beiwerk='bresche', kopf=True, schein=(1., .42, .10), zier=1,
        gesicht=dict(kiefer=.20, kinnbreit=.24, kinn=(-.003, -.005), wange=.001, nasebreit=.30, nase=(.001, -.003), hoecker=.0035, auge=-.12, schraeg=-.04, wulst=.0045, brauehoch=-.0015, zorn=.0035, augenweit=.001, brauen=(1.35, .0, 1.02), mundbreit=.12, mundwinkel=.0012, ohr=-.10, ohrhoch=.02),
        kleid=[('hemd', STOFF2, .40, 0, .03, .020), ('rock', STOFF, .56, .045, .06, .24, 9, .010), ('stulpen', LEDER), ('bund', LEDER)]),
    'Drachenwacht': dict(stil='platte', umhang='segel', weib=True, haar=.42, zopf=1.10, frisur='krone', zweit=(.085, .070, .072), leder=(.040, .036, .041), haarfarbe=(.115, .036, .022), haut=(.72, .54, .45), waffe='lanze', beiwerk='drachen', schein=(1., .36, .08), zier=1,
        gesicht=dict(kiefer=-.04, kinnbreit=-.08, kinn=(-.002, -.005), wange=.0040, nasebreit=.02, nase=(.004, -.001), hoecker=.0030, auge=-.02, schraeg=.16, zorn=.0025, brauehoch=.001, brauen=(.85, .0015, 1.05), mundbreit=.02, lippen=.002, ohr=.20, ohrhoch=.26, ohrhinten=.10),
        kleid=[('hemd', STOFF, .98, 0, -.006, .010), ('rock', STOFF, .10, .10, .22, .42, 11, .012), ('hemd', LEDER, .34, 0, .040, .018), ('rock', LEDER, .60, .055, .30, .30, 7, .024), ('bund', LEDER)]),
    'Segelhand': dict(stil='leder', umhang='segel', weib=False, haar=0, frisur='wind', aermellos=True, zweit=(.74, .68, .56), leder=(.105, .060, .036), haarfarbe=(.92, .80, .58), haut=(1., .79, .65), waffe='handreife', beiwerk='segel', schein=(.35, .85, 1.), zier=1,
        gesicht=dict(kiefer=-.02, kinnbreit=.04, kinn=(.002, .002), wange=.002, nasebreit=.06, nase=(-.002, .004), hoecker=-.001, auge=.08, schraeg=.04, zorn=.0065, brauehoch=.002, brauen=(.90, .002, .90), mundbreit=.16, mundwinkel=.0034, ohr=-.02, ohrhoch=.16, ohrhinten=.10),
        kleid=[('pluder', STOFF), ('hemd', STOFF2, .10, 0, .055, .020), ('rock', STOFF2, .78, .035, .34, .30, 7, .016), ('schienen', LEDER), ('bund', STOFF)]),
    'Grundhorcher': dict(stil='tuch', umhang='pelz', weib=True, haar=.24, zopf=1.55, frisur='zotteln', zweit=(.36, .165, .070), leder=(.185, .125, .070), haarfarbe=(.56, .54, .50), haut=(.62, .44, .34), waffe='trommelstab', beiwerk='grund', schein=(1., .46, .14), zier=1,
        gesicht=dict(kiefer=.08, kinnbreit=.02, kinn=(-.004, .002), wange=.0045, nasebreit=.38, nase=(.003, -.004), hoecker=.002, auge=-.06, schraeg=-.12, zorn=.0065, brauehoch=.0025, brauen=(1.05, .002, .95), mundbreit=.12, mundwinkel=.002, ohr=.08, ohrhinten=.22, ohrhoch=-.14),
        kleid=[('hemd', STOFF2, .97, .10, 0, .010), ('rock', STOFF2, .10, .06, 0, 0, 13, .010), ('hemd', STOFF, .72, .80, .03, .020), ('rock', STOFF, .24, .115, .10, .30, 11, .024), ('flicken',), ('bund', LEDER)]),
    'Liedtraeger': dict(stil='leder', umhang='segel', weib=True, haar=.36, frisur='wellen', zweit=(.135, .20, .27), leder=(.21, .115, .055), haarfarbe=(.050, .040, .048), haut=(.88, .76, .68), waffe='harfe', beiwerk='lied', schein=(.30, .85, .95), zier=1,
        gesicht=dict(kiefer=.06, kinnbreit=.05, kinn=(0, .003), wange=.002, nasebreit=.10, nase=(.006, .003), auge=.05, schraeg=.02, zorn=.0065, brauehoch=.0015, brauegerade=.55, brauen=(.72, .0026, .96), mundbreit=.10, mundwinkel=.0028, lippen=.002, ohrhoch=.10, ohr=.05),
        kleid=[('hemd', STOFF, .98, 0, .012, .010), ('stepp', LEDER), ('vorschoss', STOFF, .62, 1.25), ('mantel', STOFF2, .72, .55, .022, .055), ('rock', STOFF2, .17, .13, .42, .34, 11, .027), ('bund', LEDER)]),
}
class Stoffteil(Teil):
    """merkt sich zusätzlich, wie stark eine Ecke im Wind geht"""
    def __init__(s): super().__init__(); s.wind = lambda p: 0.; s.we = []
    def add(s, verts, faces, mat, uvs, weights, flat=False, haut=False, innen=False):
        verts = [Vector(p) for p in verts]; s.we += [s.wind(p) for p in verts]; super().add(verts, faces, mat, uvs, weights, flat, haut, innen)

def glocke_(d, r): return math.exp(-(d / r) ** 2)
def bogenlinie(*P, n=12):
    """Weiche Kurve durch die Punkte (Catmull-Rom)"""
    P = [Vector(p) for p in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; r = []
    for i in range(1, len(Q) - 2):
        for k in range(n): t = k / n; a, b, c, d = Q[i - 1:i + 3]; r.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return r + [P[-1]]

class Gemeinsam:
    p = 1; sparsam = False # Beiwerk spart an dünnen Seilen
    def neu(s, p=1): s.teil = Stoffteil(); s.lagen = []; s.huelle = []; s.p = p; return s
    @property
    def rand(s): return SILBER if s.p == 1 else GOLD
    def cord(s, pts, r, mat, weight, closed=False, seg=5, flat=1.):
        """Dünne Schnüre kommen mit drei Seiten aus"""
        d = r(.5) if callable(r) else r; super().cord(pts, r, mat, weight, closed, min(seg, 3 if d < .0034 else 4 if d < .0072 and s.sparsam else seg), flat)
    def wehen(s, f): s.teil.wind = f or (lambda p: 0.)
    def platte(s, f, nu, nv, w, mat=SILBER, B=.1, L=.18, rim=0, dick=.004, rr=.0034, zier=None, grat=None, aus=None):
        """Platte mit umgelegter Kante. Ab Pracht 3 trägt sie die geätzte Ranke, davor einen Mittelgrat. aus: Schauseite, sonst weg vom Körper."""
        rim = s.rand if rim == 0 else rim; zier = s.p >= 3 if zier is None else zier; m = ZIERBLATT.get(mat, mat) if zier else mat; su, sv = (B, L) if m == mat else (1, max(1, round(L / B / 1.7)))
        P = [[Vector(f(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]; mitte = P[nv // 2][nu // 2]
        g = (P[nv // 2][nu // 2 + 1] - P[nv // 2][max(0, nu // 2 - 1)]).cross(P[nv // 2 + 1][nu // 2] - P[max(0, nv // 2 - 1)][nu // 2]); a = aus or (s.all.find_nearest(mitte)[1] if s.arm else Vector((0, -1, 0))); vz = 1 if g.dot(a) >= 0 else -1
        def nrm(i, j): u0, u1, v0, v1 = max(0, i - 1), min(nu, i + 1), max(0, j - 1), min(nv, j + 1); n = (P[j][u1] - P[j][u0]).cross(P[v1][i] - P[v0][i]); return n.normalized() * vz if n.length > 1e-10 else None
        N = [[nrm(i, j) for i in range(nu + 1)] for j in range(nv + 1)]
        for j in range(nv + 1):
            for i in range(nu + 1): N[j][i] = N[j][i] or N[max(0, j - 1)][nu // 2] or N[min(nv, j + 1)][nu // 2] or a
        idx = lambda i, j: j * (nu + 1) + i; F = [[idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)] for j in range(nv) for i in range(nu)]
        s.teil.add([q for r in P for q in r], F if vz > 0 else [q[::-1] for q in F], m, [(i / nu * su, j / nv * sv, min(min(i, nu - i) / nu * B, min(j, nv - j) / nv * L)) for j in range(nv + 1) for i in range(nu + 1)], [w(q) for r in P for q in r])
        if rim:
            K = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]; Z = []
            for i, j in K:
                q = P[j][i]
                if Z and (q - Z[-1][0]).length < 1e-4: continue
                Z.append((q, N[j][i], P[clamp(j, 1, nv - 1) if nv > 1 else j][clamp(i, 1, nu - 1) if nu > 1 else i]))
            if (Z[0][0] - Z[-1][0]).length < 1e-4: Z.pop()
            V, UV, W, l, k = [], [], [], 0, len(Z)
            for i, (q, n, ei) in enumerate(Z):
                t = (Z[(i + 1) % k][0] - Z[i - 1][0]); o = t.cross(n); o = o.normalized() if o.length > 1e-9 else Vector(); o = -o if o.dot(q - ei) < 0 else o; ww = w(q); l += (q - Z[i - 1][0]).length if i else 0
                V += [q - o * rr * 1.5 + n * rr * .1, q + n * rr * .95 - o * rr * .2, q + o * rr * .7 - n * max(rr * .5, dick)]; UV += [(l, 0, .1), (l, .004, .1), (l, .009, .1)]; W += [ww] * 3
            F = [[i * 3 + a_, i * 3 + a_ + 1, (i + 1) % k * 3 + a_ + 1, (i + 1) % k * 3 + a_] for i in range(k) for a_ in (0, 1)]; ab = len(s.teil.f); s.teil.add(V, F, rim, UV, W)
            t = sum((V[q[1]] - V[q[0]]).cross(V[q[2]] - V[q[0]]).dot(Z[q[0] // 3][1]) for q in F)
            if t < 0:
                for q in range(ab, len(s.teil.f)): s.teil.f[q].reverse(); s.teil.uv[q].reverse()
        if (not zier if grat is None else grat) and rim: # Mittelgrat: ein flaches Dach
            V, UV, W = [], [], []
            for j in range(nv + 1): c, n = Vector(f(.5, j / nv)), N[j][nu // 2]; q = (P[j][min(nu, nu // 2 + 1)] - P[j][max(0, nu // 2 - 1)]); q = q.normalized() if q.length > 1e-6 else Vector(); r = rr * (1.0 - .8 * j / nv); V += [c - q * r, c + n * r * 1.1, c + q * r]; UV += [(j / nv * L, k * .003, .1) for k in range(3)]; W += [w(c)] * 3
            F = [[j * 3 + k, j * 3 + k + 1, j * 3 + k + 4, j * 3 + k + 3] for j in range(nv) for k in (0, 1)]; ab = len(s.teil.f); s.teil.add(V, F, rim, UV, W); s.teil.richten(ab, lambda x: N[nv // 2][nu // 2])
    def blattklinge(s, c, d, n, L, b, w, mat=SILBER, krumm=0., rr=.0022, nv=7, zier=None, dick=.0025, wurzel=.18, rim=0):
        """Freistehendes Blatt von c in Richtung d, Schauseite n, Spitze um krumm nach n gebogen"""
        d = d.normalized(); q = d.cross(n).normalized(); n = q.cross(d).normalized()
        s.platte(lambda u, v: c + d * v * L + q * (u - .5) * 2 * b * leaf(lerp(wurzel, 1, v), .42) + n * (krumm * v * v + b * .26 * (1 - abs(u - .5) * 2)), 2, nv, w, mat, b * 2, L, rim, dick, rr, zier, False, aus=n)
    def edelstein(s, c, n, r, w, hoch=1.35, mat=KRISTALL):
        """Geschliffener Stein in Fassung: flacher Kranz, Tafel und Spitze"""
        n = n.normalized(); up = Vector((0, 0, 1)); up = (up - n * up.dot(n)); up = up.normalized() if up.length > .2 else Vector((0, 1, 0)); q = up.cross(n); P = lambda a, g, h: c + (q * sin(a) + up * cos(a) * hoch) * r * g + n * h * r
        V = [P(k * pi / 4, 1, 0) for k in range(8)] + [P(k * pi / 4 + pi / 8, .62, .55) for k in range(8)] + [c + n * r * .72]
        ab = len(s.teil.f); s.teil.add(V, [[k, (k + 1) % 8, 8 + k] for k in range(8)] + [[8 + k, (k + 1) % 8, 8 + (k + 1) % 8] for k in range(8)] + [[16, 8 + k, 8 + (k + 1) % 8] for k in range(8)], mat, [(k * .011, (k * 7 % 5) * .013, .1) for k in range(17)], [w(c)] * 17, True); s.teil.richten(ab, lambda x: n)
        s.cord([P(k * pi / 5, 1.06, .02) for k in range(10)], r * .18, s.rand if mat == KRISTALL else mat, w, True, 3)
    PAPIER = (.31, .52) # glatter Fleck im Federfeld: Papier und Wachs
    def papier(s, P, n, w=lambda p: {'w': 1}):
        """Glattes helles Blatt aus Punktreihen P, Schauseite n"""
        k = len(P[0]); V = [q for r in P for q in r]; ab = len(s.teil.f); s.teil.add(V, [[j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i] for j in range(len(P) - 1) for i in range(k - 1)], FEDER, [(s.PAPIER[0] + .0002 * i, s.PAPIER[1] + .0002 * j, .1) for j in range(len(P)) for i in range(k)], [w(q) for q in V]); s.teil.richten(ab, lambda q: n)
    def kette(s, pts, ab=.0205, r=.0085, d=.0022, mat=0, w=lambda p: {'w': 1}, ecken=8):
        """Kettenglieder in gleichem Abstand entlang pts, gibt ihre Mitten zurück"""
        P, l = [pts[0]], 0
        for a, b in zip(pts, pts[1:]):
            l += (b - a).length
            if l >= ab: P.append(b); l = 0
        for i, q in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(0, i - 1)]).normalized(); n = t.orthogonal().normalized(); n = t.cross(n) if i % 2 else n; W = w(q); s.cord([q + (t * cos(a) * 1.45 + n * sin(a)) * r for a in [j / ecken * 2 * pi for j in range(ecken)]], d, s.rand if mat == 0 else mat, lambda p, W=W: W, True, 4)
        return P
    def laterne(s, o, g=1., W=None, tief=.035):
        """Schiffslampe mit Glas zwischen vier Stäben, hängt an o"""
        W = W or s.W; c = o - Vector((0, 0, (tief + .085) * g)); s.cord([o + Vector((sin(a) * .010 * g, 0, -.008 * g + cos(a) * .010 * g)) for a in [i / 8 * 2 * pi for i in range(8)]], .0024 * g, s.rand, W, True, 4); s.cord([o - Vector((0, 0, .015 * g)), c + Vector((0, 0, .066 * g))], .0026 * g, s.rand, W)
        dreh = lambda P, m, n=10: s.grid(lambda u, v: (lambda i, t: c + Vector((sin(u * 2 * pi), -cos(u * 2 * pi), 0)) * lerp(P[i][0], P[i + 1][0], t) * g + Vector((0, 0, lerp(P[i][1], P[i + 1][1], t) * g)))(min(len(P) - 2, int(v * (len(P) - 1))), v * (len(P) - 1) - min(len(P) - 2, int(v * (len(P) - 1)))), n, len(P) - 1, m, W, closed=True, su=.2, sv=.08)
        dreh([(.004, .070), (.014, .060), (.022, .048), (.040, .040), (.041, .033), (.030, .032)], SILBER); dreh([(.028, .033), (.034, .010), (.034, -.012), (.027, -.034)], KRISTALL, 8); dreh([(.028, -.033), (.038, -.036), (.037, -.045), (.018, -.056), (.003, -.068)], SILBER)
        s.grid(lambda u, v: c + Vector((sin(u * 2 * pi), -cos(u * 2 * pi), 0)) * .015 * g * sin(clamp(.1 + v * .9) * pi) ** .8 + Vector((0, 0, lerp(-.024, .030, v) * g)), 6, 5, LICHT, W, closed=True)
        for k in range(4 if s.p < 3 else 6): a = (k + .5) / (4 if s.p < 3 else 6) * 2 * pi; e = Vector((sin(a), -cos(a), 0)); s.cord([c + e * r * g + Vector((0, 0, z * g)) for r, z in ((.032, .036), (.0385, .010), (.0385, -.012), (.031, -.038))], .0024 * g, s.rand, W, seg=4)
        if s.p >= 3:
            for k in range(6): a = k / 6 * 2 * pi; e = Vector((sin(a), -cos(a), 0)); s.blattklinge(c + e * .030 * g + Vector((0, 0, .043 * g)), e + Vector((0, 0, .35)), Vector((0, 0, 1)), .030 * g, .009 * g, W, GOLD, .010, .0012, 4, zier=False)
    def kerze(s, o, h, r, W, an=None):
        """Kerze auf flachem Teller, ab Pracht 2 brennt sie"""
        an = s.p > 1 if an is None else an
        fw = lambda u, v: o + Vector((sin(u * 2 * pi), -cos(u * 2 * pi), 0)) * r * (1.18 - .22 * v + .10 * sin(u * 6 * pi) * (1 - v)) * (1 if v < .99 else .55) + Vector((0, 0, h * min(1, v / .9) - (.004 if v > .99 else 0))); V = [[fw(i / 8, v) for i in range(9)] for v in (0, .45, .9, 1)]
        ab = len(s.teil.f); s.teil.add([q for z in V for q in z], [[j * 9 + i, j * 9 + i + 1, j * 9 + i + 10, j * 9 + i + 9] for j in range(3) for i in range(8)] + [[27 + i for i in range(8)]], FEDER, [(s.PAPIER[0], s.PAPIER[1] + .0003 * i, .1) for i in range(36)], [W(o)] * 36); s.teil.richten(ab, lambda q: Vector((q.x - o.x, q.y - o.y, .3 * (q.z - o.z - h * .5))))
        s.cord([o + Vector((0, 0, h - .002)), o + Vector((0, 0, h + .010))], .0014, DUNKEL, W)
        if an: s.grid(lambda u, v: o + Vector((sin(u * 2 * pi) * r * .52 * sin(clamp(.08 + v * .92) * pi) ** .8 * (1.25 - .6 * v), -cos(u * 2 * pi) * r * .52 * sin(clamp(.08 + v * .92) * pi) ** .8 * (1.25 - .6 * v), h + .004 + v * r * 2.7)), 7, 6, LICHT, W, closed=True)
        s.grid(lambda u, v: o + Vector((sin(u * 2 * pi) * r * (1.9 - .9 * v), -cos(u * 2 * pi) * r * (1.9 - .9 * v), .006 - .012 * v)), 10, 2, s.rand, W, closed=True) # Teller
    def muschel(s, c, n, up, r, w, mat=SILBER):
        """Kammmuschel: gerippter Fächer mit Schloss oben"""
        n = n.normalized(); up = (up - n * up.dot(n)).normalized(); q = up.cross(n); m = 6 if getattr(s, 'voll', False) and r < .018 else 10; V, UV = [c + up * r * .72 + n * r * .16], [(0, 0, .1)]
        for j in (1, 2):
            for i in range(m + 1): a = lerp(-1.18, 1.18, i / m); l = r * 1.62 * j / 2 * (1 + (.05 if i % 2 == 0 and j == 2 else 0)) * (1 - .06 * abs(a)); V.append(c + up * r * .72 - up * cos(a) * l + q * sin(a) * l + n * r * ((.46 if j == 1 else .12) + (.05 if i % 2 == 0 else -.04) * j / 2)); UV.append((i * .02, j * .02, .1))
        F = [[0, 1 + i, 2 + i] for i in range(m)] + [[1 + i, 2 + m + i, 3 + m + i, 2 + i] for i in range(m)]; P = [(s.PAPIER[0] + .0002 * x, s.PAPIER[1] + .0002 * y, .1) for x, y, _ in UV]; ab = len(s.teil.f); s.teil.add(V, F, FEDER if mat is None else mat, P if mat is None else UV, [w(c)] * len(V)); s.teil.richten(ab, lambda p: n)
        s.cord([c + up * r * .74 + q * x * r + n * r * .10 for x in (-.34, .34)], r * .13, s.rand, w, seg=4)
    def schnecke(s, c, d, L, w):
        """Spitze Turmschnecke entlang d"""
        q = d.orthogonal().normalized(); b = d.cross(q); ab = len(s.teil.f); s.grid(lambda u, v: c + d * L * v + (q * cos(u * 2 * pi) + b * sin(u * 2 * pi)) * L * .19 * (1 - v) ** .85 * (1 + .16 * abs(sin(v * 5 * pi + u * pi))) * smooth(-.05, .12, v), 8, 9, FEDER, w, closed=True, su=.0004, sv=.0004)
        for f in range(ab, len(s.teil.f)): s.teil.uv[f] = [(s.PAPIER[0] + x[0], s.PAPIER[1] + x[1], .1) for x in s.teil.uv[f]]

def bm_f(f, s, V): return f[0] - (len(s.teil.v) - len(V))
class Schneider(Gemeinsam, Figur):
    def __init__(s, weib):
        super().__init__(weib); hv = [s.bv[i] for i in range(len(s.bv)) if s.dom[i] == 'Head']; s.zt = max(p.z for p in hv); br = [p for p in hv if p.z > s.zt - .10 and abs(p.x) < .1]
        s.rx = max(abs(p.x) for p in br) + .016; y0, y1 = min(p.y for p in br) - .014, max(p.y for p in br) + .016; s.cy, s.ry = (y0 + y1) / 2, (y1 - y0) / 2; s.zb = s.zt - .088; s.neu()
    def skin_layer(s, test, off, it, mat, cut=(), subdiv=0, flare=None, rim=GOLD, rim_r=.004, relax=.6):
        """Wie in schmiede.py, aber: der Halsschnitt trifft nur den Rumpf, der Randabstand wird zu den Kanten gemessen und die Musternaht ist sauber"""
        bm = bmesh.new(); used = {i for f in s.bf if all(test(i) for i in f) for i in f}; mp = {i: bm.verts.new(s.bv[i]) for i in used}; ux = s.B['upperarm_l'].x
        for f in s.bf:
            if all(i in used for i in f):
                try: bm.faces.new([mp[i] for i in f])
                except ValueError: pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        for co, no in cut:
            V = [v for v in bm.verts if abs(v.co.x) < ux + .03] if no.z > .5 else list(bm.verts); S = set(V); bmesh.ops.bisect_plane(bm, geom=V + [e for e in bm.edges if all(v in S for v in e.verts)] + [f for f in bm.faces if all(v in S for v in f.verts)], plane_co=co, plane_no=no, clear_outer=True)
        bm.normal_update()
        for v in bm.verts: v.co += v.normal * off
        for _ in range(it):
            new = {}
            for v in bm.verts:
                nb = [e.other_vert(v).co for e in v.link_edges if e.is_boundary or not v.is_boundary]; new[v] = v.co.lerp(sum(nb, Vector()) / len(nb), relax * (.5 if v.is_boundary else 1)) if nb else v.co
            for v, c in new.items(): v.co = c
        for v in bm.verts: # nie unter Haut oder untere Lagen
            loc, n, _, d = s.all.find_nearest(v.co)
            if loc is not None and (v.co - loc).dot(n) < off * .8: v.co = loc + n * off * .8
            for lage in s.lagen:
                loc, n, _, d = lage.find_nearest(v.co, .05)
                if loc is not None and (v.co - loc).dot(n) < .006: v.co = loc + n * .006
        if flare:
            for v in bm.verts: v.co = flare(v.co.copy())
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.verts.index_update(); bm.verts.ensure_lookup_table(); V = [v.co.copy() for v in bm.verts]; K = [(e.verts[0].co.copy(), e.verts[1].co.copy()) for e in bm.edges if e.is_boundary]
        A = np.array([a for a, _ in K]) if K else None; D = np.array([b - a for a, b in K]) if K else None; DD = (D * D).sum(1) + 1e-12 if K else None
        def ab(q):
            if A is None: return 1
            q = np.array(q) - A; h = np.clip((q * D).sum(1) / DD, 0, 1); return float(np.sqrt(((q - D * h[:, None]) ** 2).sum(1).min()))
        am = lambda q: abs(q.x) > ux + .02; U = [(math.atan2(q.z - 1.43, q.y - .05) * .07958, abs(q.x), ab(q)) if am(q) else (math.atan2(q.x, -q.y) * .15915, q.z, ab(q)) for q in V]; ab0 = len(s.teil.f); s.teil.add(V, [[v.index for v in f.verts] for f in bm.faces], mat, U, [s.weights(q) for q in V], haut=True)
        for k in range(ab0, len(s.teil.uv)): # Flächen über der Naht: beide Seiten auf denselben Umlauf
            q = s.teil.uv[k]; um = 2 * pi * (.07958 if am(V[bm_f(s.teil.f[k], s, V)]) else .15915); hi = max(x[0] for x in q)
            if hi - min(x[0] for x in q) > um * .5: s.teil.uv[k] = [(x[0] + um, *x[1:]) if x[0] < hi - um * .5 else x for x in q]
        if rim:
            todo = {e for e in bm.edges if e.is_boundary}
            while todo:
                e = todo.pop(); ch = [e.verts[0], e.verts[1]]
                while True:
                    nx = next((q for q in ch[-1].link_edges if q in todo), None)
                    if not nx: break
                    todo.discard(nx); ch.append(nx.other_vert(ch[-1]))
                if len(ch) > 5: s.cord([v.co.copy() for v in ch], rim_r, rim, s.weights, ch[0] is ch[-1])
        F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); tr = BVHTree.FromPolygons(V, F); s.lagen.append(tr); return tr
    KOPF = staticmethod(lambda p: {'Head': 1})
    BRUST = staticmethod(lambda p: {'spine_03': 1})
    def R(s, a, z): # äußerste Hülle bei Winkel a und Höhe z
        h, _ = s.radius(s.torso, max(z, s.B['thigh_l'].z - .02), a); return max([h.xy.length if h is not None else .13] + [f(a, z) for f in s.huelle])
    def stufe(s, *w): return w[s.p - 1]

    # ================= Grundkleid =================
    def skirt_w(s, p):
        """Welle 2: Der Rock folgt den Beinen schon an der Hüfte, sonst stößt der Schenkel beim Laufen durch"""
        if not hasattr(s, 'eigenhaar') or getattr(s, 'voll', False): return super().skirt_w(p)
        z = p.z; hip = s.B['thigh_l'].z; knee = s.B['calf_l'].z; leg = smooth(hip + .075, hip - .13, z) * .97; calf = smooth(knee + .12, knee - .12, z) * .84; b = lerp(.060, .085, smooth(hip - .10, hip - .40, z)); l = smooth(-b, b, p.x)
        w = {'pelvis': 1 - leg, 'thigh_l': leg * l * (1 - calf), 'thigh_r': leg * (1 - l) * (1 - calf), 'calf_l': leg * l * calf, 'calf_r': leg * (1 - l) * calf}; return {k: x for k, x in w.items() if x > .01}
    def gesaess(s):
        """Hinten unter dem Rock liegt die Hose tiefer, sonst stößt sie im Lauf durch das Tuch"""
        hip = s.B['thigh_l'].z; t = s.teil
        for i, q in enumerate(t.v): k = smooth(-.03, .04, q.y) * smooth(hip - .42, hip - .20, q.z) * (1 - smooth(s.taille - .055, s.taille - .005, q.z)); t.v[i] = Vector((q.x * (1 - .10 * k), q.y - .034 * k, q.z))
    def g_leib(s): s.hose(DUNKEL); s.gesaess(); s.oberteil(STOFF, .008, 1., rim=None, it=4)
    def g_frei(s): s.hose(DUNKEL); s.gesaess(); s.oberteil(STOFF, .008, .06, rim=None, it=4)
    def g_schuh(s): s.stiefel(.10, LEDER, None)
    def saumwind(s, k=.35): z = s.taille - .12; s.wehen(lambda p: k * smooth(z, z - .55, p.z))
    def g_kleid(s, art):
        """Das Kleid, das bleibt, wenn keine Rüstung angelegt ist. Beschrieben in GRUND, Zeile für Zeile von innen nach außen."""
        k = GRUND[art]; nk = s.B['neck_01'].z; s.p = k.get('zier', 1); s.saumwind(); r = s.rand if s.p > 1 else LEDER
        for was, *a in k['kleid']:
            if was == 'hemd': m, aermel, weit, ab, off = a; s.oberteil(m, off, aermel, flare=weit, rim=r if ab else None, it=7, collar=nk - ab)
            elif was == 'rock': m, saum, weite, offen, spalt, falten, off = a; s.rock(m, saum, weite, off, offen=offen, spalt=spalt, falten=falten, rim=r, nu=72, nv=max(8, int(15 * (1.1 - saum))), tiefe=.026 if saum < .3 else .022)
            elif was == 'bund': s.guertel(off=.030, breite=.030, mat=a[0], schliesse=False)
            elif was == 'riemen': s.riemen(1, off=.026)
            elif was == 'kragen': s.kragen(a[0], a[1], a[2], LEDER, 1)
            elif was == 'steh': s.stehkragen(a[1], a[0])
            elif was == 'spangen': s.spangen()
            else: getattr(s, 'k_' + was)(*a)

    # ================= Rüstung =================
    def ruestung(s, form): getattr(s, 'r_' + form)()
    def r_platte(s):
        p = s.p; nk = s.B['neck_01'].z; ax = s.B['upperarm_l'].x; chest = s.B['spine_03'].z; g = s.rand
        s.saumwind(.4); s.rock(STOFF, s.stufe(.60, .50, .44, .40), .085, .014, offen=.05, spalt=.35, falten=13, saat=2, rim=None if p == 1 else g, nu=66, nv=12); s.wehen(None)
        core = lambda i: s.dom[i].startswith(('pelvis', 'spine', 'clavicle', 'neck', 'upperarm', 'thigh')) and abs(s.bv[i].x) < ax + .06
        cuts = [(Vector((0, 0, s.taille - .05)), Vector((0, 0, -1))), (Vector((0, .03, nk - .02)), Vector((0, -.5, 1)).normalized())] + [(Vector((sd * (ax - .012), 0, s.B['upperarm_l'].z)), Vector((sd, 0, .12)).normalized()) for sd in (1, -1)]
        t = s.skin_layer(core, .020, 14, KETTE, cuts, rim=LEDER if p == 1 else g, rim_r=.0045)
        if p >= 2: s.schuppen(t, chest + .030, s.taille + .02, s.stufe(0, 5, 6, 6), 22, groesse=s.stufe(0, .080, .072, .072))
        for vorn in (1, 0):
            def f(u, v):
                x = (u - .5) * 2; a = x * lerp(.62, 1.30, smooth(0, .45, v)) * lerp(1, .84, smooth(.7, 1, v)); a = a if vorn else pi - a
                tipz = .055 * math.exp(-(x * 2.6) ** 2) + .028 * math.exp(-((abs(x) - .62) * 6) ** 2) + (.05 if p == 1 else 0)
                z = lerp(nk - .055 - .022 * (1 - abs(x)) * vorn, chest + .01 - tipz, v); h, _ = s.radius(t, z, a); d = Vector((sin(a), -cos(a), 0)); h = h if h is not None else Vector((0, 0, z)) + d * .15
                return h + d * (.012 + .013 * math.exp(-(x * 7) ** 2) * smooth(0, .3, v))
            s.platte(f, 18, 11, lambda q: s.weights(q, ('spine', 'clavicle')), SILBER, .32, .24, zier=p >= 3, grat=False, rr=.0045)
        def haut(z, a, off): h, _ = s.radius(t, z, a); d = Vector((sin(a), -cos(a), 0)); return (h if h is not None else Vector((0, 0, z)) + d * .15) + d * off
        w = lambda q: s.weights(q, ('spine', 'clavicle'))
        if p >= 2: # geschichtete Brustblätter, die zur Mitte hin aufsteigen
            for k in range(s.stufe(0, 2, 3, 3)):
                for sd in (1, -1):
                    def b(u, v): z = lerp(chest + .105 - .040 * k, chest + .030 - .045 * k + .055 * v, v) + (.5 - u) * .050 * leaf(lerp(.12, 1, v), .4) * 1.6; return haut(z, sd * lerp(.10, 1.05 - .08 * k, v), .026 + .003 * (2 - k) + .006 * (1 - abs(u - .5) * 2))
                    s.platte(b if sd > 0 else lambda u, v: b(1 - u, v), 4, 9, w, SILBER, .05, .17, rr=.0028, zier=False)
        if p >= 3:
            h = haut(chest + .055, 0, .036); s.stern(h, Vector((1, 0, 0)), Vector((0, 0, 1)), s.stufe(0, 0, .070, .085), s.BRUST, GOLD, 8, .010); s.edelstein(h + Vector((0, -.010, 0)), Vector((0, -1, .1)), .016, s.BRUST)
            for k in range(3): s.blattklinge(haut(chest + .07 - k * .07, pi, .018), Vector((0, .55, -1)), Vector((0, 1, .55)), .085, .024, w, SILBER, .012, zier=False) # Rückgratblätter
        if p == 4: # Lichtadern und Steine auf den Brustblättern
            for sd in (1, -1):
                s.edelstein(haut(chest + .078, sd * .62, .034), haut(chest + .078, sd * .62, 1) - haut(chest + .078, sd * .62, 0), .010, w)
                s.cord([haut(lerp(nk - .075, s.taille + .035, i / 22), sd * (.16 + .30 * sin(i / 22 * pi) ** 1.4), .036 - .012 * i / 22) for i in range(23)], lambda t: .0030 * (1.15 - .8 * t), LICHT, w, seg=4)
        s.halsberge(s.stufe(.050, .064, .074, .086), s.stufe(0, 0, .010, .022)); s.schossblaetter(SILBER, s.stufe(1, 2, 2, 3))
    def halsberge(s, hoch, auf, mat=SILBER):
        nk = s.B['neck_01']; e = .9 if s.weib else 1.
        def g(u, v): # über Hemd und Halsansatz
            q = h(u, v)
            for _ in range(3):
                l, n, _, _ = s.all.find_nearest(q); d = (q - l).dot(n)
                if d < .021: q = q + n * (.021 - d)
            return q
        def h(u, v): a = u * 2 * pi; vorn = max(0, cos(a)); r = lerp(.100, .074 + auf, v ** .6) * e; return Vector((sin(a) * r, nk.y - .012 - cos(a) * r * 1.02, nk.z - .038 + v * hoch - .022 * (1 - v) * vorn - (.012 + auf) * v * vorn + auf * 1.2 * v * max(0, -cos(a))))
        s.grid(g, 28, 4, mat, lambda p: {'neck_01': .4, 'spine_03': .6}, closed=True, su=.5, sv=.1, rim=s.rand, rim_r=.0042, rim_sides='nv')
    def schossblaetter(s, mat, lagen, L0=.235, L1=.36):
        """Hüftblätter in Lagen, vorn und hinten offen für den Schritt"""
        z = s.taille - .012; hz = s.B['thigh_l'].z
        for k in reversed(range(lagen)):
            wo = [[(.50, .30), (1.05, .33), (1.62, .33), (2.2, .32), (2.78, .26)], [(.24, .24), (.78, .31), (1.33, .33), (1.9, .33), (2.5, .31)], [(.95, .30), (1.55, .30), (2.15, .30)]][k]
            for a0, half in wo:
                for sd in (1, -1):
                    L = (L0, L1, L1 + .10)[k]
                    def f(u, v):
                        x = (u - .5) * 2 * sd; a = sd * (a0 + x * sd * half * leaf(lerp(.22, 1, v), .4)); zz = z - v * L; h, _ = s.radius(s.torso, max(zz, hz - .02), a); d = Vector((sin(a), -cos(a), 0)); r = h.xy.length if h is not None else .16; e = 1 / math.sqrt((sin(a) / .185) ** 2 + (cos(a) / .135) ** 2); r = max(r, e * smooth(0, .4, v))
                        q = d * (r + .036 - .008 * k + v * (.07 + .012 * (1 - k)) + .010 * (1 - abs(x))); q.z = zz; return q
                    s.platte(f, 5, 7, s.skirt_w, mat, .13, L, dick=.003, rr=.0030)
    def r_leder(s):
        p = s.p; nk = s.B['neck_01'].z; ax = s.B['upperarm_l'].x; chest = s.B['spine_03'].z; g = LEDER if p == 1 else s.rand; w = lambda q: s.weights(q, ('spine', 'clavicle'))
        s.saumwind(.45); s.rock(STOFF, s.stufe(.68, .62, .56, .52), .075, .014, offen=.12, spalt=.48, falten=11, saat=6, rim=g, nu=62, nv=10)
        if p >= 3: s.rock(STOFF2, .74, .055, .022, offen=.5, spalt=.5, falten=9, saat=4, rim=g, nu=50, nv=7)
        s.wehen(None)
        core = lambda i: s.dom[i].startswith(('pelvis', 'spine', 'clavicle', 'neck', 'upperarm', 'thigh')) and abs(s.bv[i].x) < ax + .06
        t = s.skin_layer(core, .020, 12, LEDER, [(Vector((0, 0, s.taille - .05)), Vector((0, 0, -1))), (Vector((0, .03, nk - .045)), Vector((0, -.7, 1)).normalized())] + [(Vector((sd * (ax - .004), 0, s.B['upperarm_l'].z)), Vector((sd, 0, .10)).normalized()) for sd in (1, -1)], rim=g, rim_r=.0045)
        def haut(z, a, off): h, _ = s.radius(t, z, a); d = Vector((sin(a), -cos(a), 0)); return (h if h is not None else Vector((0, 0, z)) + d * .15) + d * off
        # Schnürung vorn: zwei Leisten und gekreuzte Riemen
        for sd in (1, -1): s.cord([haut(lerp(chest + .09, s.taille + .03, i / 12), sd * .13, .003) for i in range(13)], .0055, LEDER, w, flat=.6)
        for k in range(6):
            for sd in (1, -1): z = lerp(chest + .07, s.taille + .05, k / 5); s.cord([haut(z, -sd * .13, .005), haut(z - .012, 0, .007), haut(z - .026, sd * .13, .005)], .0024, STOFF2 if p > 1 else LEDER, w, seg=4)
        # Seitenbahnen aus Lederblättern, nach hinten steigend
        for k in range(s.stufe(3, 4, 5, 5)):
            for sd in (1, -1):
                def b(u, v): vv = lerp(.0, 1, v); z = lerp(s.taille + .045 + .052 * k, s.taille + .10 + .052 * k, vv) + (.5 - u) * .092 * leaf(lerp(.15, 1, v), .4); return haut(z, sd * lerp(.24, 2.55, vv), .008 + .0030 * (k % 5) + .005 * (1 - abs(u - .5) * 2))
                s.platte(b if sd > 0 else lambda u, v: b(1 - u, v), 4, 13, w, LEDER, .08, .42, LEDER if p == 1 else None if k % 2 and p < 4 else g, .003, .0026, zier=False, grat=False)
        for vorn in (1, 0): # Brustblätter
            for sd in (1, -1):
                def c(u, v): a = sd * (.20 + (u - .5) * .74 * leaf(lerp(.25, 1, 1 - v), .5) + .30 * v); a = a if vorn else pi - a; return haut(lerp(chest - .055, nk - .075, v), a, .014 + .009 * (1 - abs(u - .5) * 2))
                s.platte(c if (sd > 0) == bool(vorn) else lambda u, v: c(1 - u, v), 6, 9, w, SILBER if p >= 3 and vorn else LEDER, .11, .19, g, .003, .0030, zier=p >= 2)
        if p >= 2: s.riemen(1, off=.036) if p == 2 else None
        if p >= 3:
            h = haut(chest + .02, 0, .020); s.stern(h, Vector((1, 0, 0)), Vector((0, 0, 1)), .044, s.BRUST, GOLD, 8, .007); s.edelstein(h + Vector((0, -.006, 0)), Vector((0, -1, 0)), .012, s.BRUST)
        if p == 4:
            for sd in (1, -1):
                for k in range(3): c = haut(chest - .04 - .045 * k, sd * (.95 + .1 * k), .024); s.edelstein(c, c - Vector((0, 0, c.z)), .0085, w); 
                s.cord([haut(lerp(chest + .10, s.taille + .03, i / 20), sd * (.52 + .55 * sin(i / 20 * pi)), .027) for i in range(21)], lambda t: .0028 * (1.1 - .7 * t), LICHT, w, seg=4)
        s.schossblaetter(LEDER, s.stufe(1, 1, 2, 2), .20, .32)
        if p >= 3: s.kragenblatt(SILBER if p == 4 else LEDER, .075 + .02 * (p - 3))
    def kragenblatt(s, mat, hoch):
        """Aufgestellter Kragen aus Blättern hinter dem Hals"""
        nk = s.B['neck_01']
        for k in range(7):
            o = (k - 3) / 3; a = pi + o * 1.35; d = Vector((sin(a), -cos(a), 0)); c = Vector((0, nk.y - .012, nk.z - .022)) + Vector((d.x * .090, d.y * .086, 0)); s.blattklinge(c, Vector((d.x * .42, d.y * .42, 1)), -d, hoch * (1 - .38 * abs(o)), .021, lambda q: {'neck_01': .3, 'spine_03': .7}, mat, -.012, zier=s.p == 4)
    def r_tuch(s):
        p = s.p; nk = s.B['neck_01'].z; chest = s.B['spine_03'].z; g = LEDER if p == 1 else s.rand; w = lambda q: s.weights(q, ('spine', 'clavicle'))
        s.saumwind(.5); saum = s.stufe(.10, .06, .04, .035)
        s.oberteil(STOFF2, .012, 1., rim=None, it=5); s.rock(STOFF2, saum + .01, .085, .012, falten=15, tiefe=.024, saat=5, rim=None if p < 3 else g, nu=60, nv=11)
        s.teil.wind = lambda q: .35 * smooth(s.B['lowerarm_l'].x + .05, s.B['hand_l'].x, abs(q.x)) if abs(q.x) > .30 else 0
        t = s.oberteil(STOFF, .022, s.stufe(.70, .86, .93, .97), flare=s.stufe(.55, 1.0, 1.35, 1.6), it=9, collar=nk - s.stufe(.03, .04, .05, .05), rim=g)
        s.saumwind(.5); mantel = s.rock(STOFF, saum, .115, .024, offen=s.stufe(.05, .16, .22, .24), spalt=s.stufe(.16, .32, .38, .42), falten=13, tiefe=.032, saat=7, rim=g, nu=72, nv=13); s.wehen(None)
        R = lambda a, z, off: Vector((sin(a), -cos(a), 0)) * (s.R(a, z) + off) + Vector((0, 0, z))
        def haut(z, a, off): h, _ = s.radius(t, z, a); d = Vector((sin(a), -cos(a), 0)); return (h if h is not None else Vector((0, 0, z)) + d * .14) + d * off
        if p >= 2: # Stola: zwei bestickte Bahnen von der Schulter bis über die Knie
            s.saumwind(.5); ende = s.stufe(0, .62, .46, .36); hz = s.taille - .02
            for sd in (1, -1):
                def st(u, v):
                    z = lerp(nk - .052, ende, v); x = sd * (lerp(.062, .040, smooth(0, .25, v)) + .10 * smooth(.35, 1, v)) + (u - .5) * lerp(.050, .085, v); z -= .05 * smooth(.88, 1, v) * (1 - abs(u - .5) * 2)
                    h = s.torso.ray_cast(Vector((x, -.7, max(z, hz))), Vector((0, 1, 0)))[0]; y = h.y - .034 if h is not None else -.15
                    if z < hz + .03: a = math.atan2(x, .17); rr = s.R(a, min(z, hz)) + .004; y = lerp(y, -math.sqrt(max(rr * rr - x * x, .001)), smooth(hz + .03, hz - .05, z))
                    return Vector((x, y, z))
                s.platte(st, 4, 18, lambda q: s.weights(q, ('spine', 'clavicle')) if q.z > s.taille else s.skirt_w(q), STOFF2, .07, .75, g, .003, .0028, zier=p >= 3, grat=False)
            s.wehen(None)
        if p >= 3: # Brustgeschmeide
            for k, (dz, tief) in enumerate(((.02, .05), (.045, .10))[:p - 2]): s.cord([haut(nk - .07 - dz - tief * cos(a * 1.1), a, .016) for a in [(i / 24 - .5) * 1.7 for i in range(25)]], .0028, GOLD, w, seg=4)
            h = haut(nk - .15, 0, .016); s.stern(h, Vector((1, 0, 0)), Vector((0, 0, 1)), .040, s.BRUST, GOLD, 8, .007); s.edelstein(h + Vector((0, -.005, 0)), Vector((0, -1, 0)), .014, s.BRUST, 1.5)
        if p == 4:
            s.saumwind(.6)
            s.saumblatt(lambda u, v: Vector((0, 0, -.055 * max(0, v - .86) / .04)) + Vector(mantel(u, v)) + Vector((mantel(u, v).x, mantel(u, v).y, 0)).normalized() * .010, s.skirt_w, 17, .84, .15, STOFF2)
            s.wehen(None)
            for sd in (1, -1): s.cord([haut(lerp(nk - .09, s.taille + .03, i / 20), sd * (.45 + .45 * sin(i / 20 * pi)), .006) for i in range(21)], lambda t: .0026 * (1.1 - .7 * t), LICHT, w, seg=4)

    # ================= Schultern =================
    def schultern(s, form): getattr(s, 'sch_' + form)()
    def schale(s, lagen, mat, g=1., r_=0., spitz=.03, nu=9, nv=8, tief=1.):
        """Übereinander liegende Schulterblätter; r_ hebt sie weiter ab"""
        for sd, b in ((1, 'l'), (-1, 'r')):
            j = s.B['upperarm_' + b]; r0 = .088 if not s.weib else .072
            for k in reversed(range(lagen)):
                L = (.215 - .02 * k) * g; W = (1.05 - .1 * k) * tief; r = (r0 + .034 - .008 * k) * g + r_
                def f(u, v):
                    x = (u - .5) * 2; wd = leaf(clamp(lerp(.16, 1, v)), .4); ph = x * 1.35 * W * wd; along = -.065 + .035 * k + v * L; lift = .012 + .014 * (1 - k / 3) + .02 * sin(v * pi) - .035 * (1 - v) ** 2; fl = spitz * v ** 3
                    return Vector((sd * (abs(j.x) + along), j.y - .01 + sin(ph) * (r + lift), j.z + cos(ph) * (r + lift + fl) - .012 - .05 * max(0, v - .55)))
                s.platte(f if sd > 0 else (lambda u, v, f=f: f(1 - u, v)), nu, nv, s.schulter_w(b), mat, .18, .2, dick=.005, rr=.0042)
    def schulter_w(s, b): return lambda p: {'upperarm_' + b: .55, 'clavicle_' + b: .45}
    def sch_platte(s):
        p = s.p; s.schale(s.stufe(1, 2, 3, 3), SILBER, s.stufe(.86, .95, 1.02, 1.08))
        for sd, b in ((1, 'l'), (-1, 'r')):
            j = s.B['upperarm_' + b]; r = (.088 if not s.weib else .072) + .05; w = s.schulter_w(b)
            for k in range(s.stufe(0, 0, 3, 5)): # aufsteigende Schwingen, hinten am höchsten
                L = s.stufe(0, 0, .13, .19) * (1 - .13 * abs(k - 1.6)); a = lerp(-.55, .75, k / s.stufe(1, 1, 2, 4)); c = Vector((j.x + sd * (.012 + .006 * k), j.y - .01 + sin(a) * r * .92, j.z + cos(a) * r * .98))
                s.blattklinge(c, Vector((sd * .62, .30 + sin(a) * .8, 1.05)), Vector((sd * 1, -.2, -.35)), L, .021, w, SILBER, -.022, zier=False, wurzel=.3)
            if p >= 3: c = Vector((j.x + sd * .03, j.y - .012 - r * .60, j.z + r * .92)); s.edelstein(c, Vector((sd * .25, -.75, .7)), s.stufe(0, 0, .013, .018), w)
            if p >= 2: s.cord([Vector((j.x - sd * .035, j.y - .01 + sin(a) * (r + .002), j.z + cos(a) * (r + .002) - .012)) for a in [lerp(-1.1, 1.1, i / 14) for i in range(15)]], .0055, GOLD, w, seg=5)
    def sch_leder(s):
        p = s.p; s.schale(s.stufe(1, 2, 3, 3), LEDER, s.stufe(.76, .82, .88, .92), spitz=.012, tief=.95)
        for sd, b in ((1, 'l'), (-1, 'r')):
            j = s.B['upperarm_' + b]; r = (.088 if not s.weib else .072) + .034; w = s.schulter_w(b)
            if p >= 2: # Riemen um den Oberarm
                c = j + Vector((sd * .115, 0, 0)); s.cord([(lambda h, d: (h if h is not None else c + d * .05) + d * .010)(s.seite[b].ray_cast(c + Vector((0, sin(a), cos(a))) * .15, -Vector((0, sin(a), cos(a))))[0], Vector((0, sin(a), cos(a)))) for a in [i / 18 * 2 * pi for i in range(18)]], .009, LEDER, lambda q, b=b: {'upperarm_' + b: 1}, True, 5, .4)
            for k in range(s.stufe(0, 2, 4, 6)): # Federn unter dem Blatt, nach hinten außen
                a = lerp(-.2, 1.25, k / max(1, s.stufe(1, 1, 3, 5))); c = Vector((j.x + sd * .055, j.y - .01 + sin(a) * r * .95, j.z + cos(a) * r * .95)); s.feder(c, Vector((sd * .95, .35 + .5 * sin(a), .10 - .55 * sin(a))), Vector((sd * .2, sin(a), cos(a))), s.stufe(0, .11, .14, .18), .017, w)
            if p >= 3:
                c = Vector((j.x - sd * .015, j.y - .02, j.z + r + .030)); s.blattklinge(c, Vector((sd, 0, .06)), Vector((0, -.1, 1)), .13, .032, w, SILBER, -.030, zier=True); s.edelstein(c + Vector((sd * .015, -.004, .010)), Vector((sd * .1, -.4, 1)), .011, w)
            if p == 4:
                for sg in (1, -1): s.blattklinge(Vector((j.x + sd * .0, j.y - .015 + sg * .045, j.z + r * .92)), Vector((sd, sg * .55, .30)), Vector((0, sg * .5, 1)), .14, .018, w, SILBER, .02, zier=False)
    def feder(s, c, d, n, L, b, w, mat=FEDER, krumm=.02, nv=5):
        """Eine Feder: gewölbt, mit Kiel; Muster füllt sie genau"""
        d = d.normalized(); q = d.cross(n).normalized(); n = q.cross(d); f = lambda u, v: c + d * v * L + q * (u - .5) * 2 * b * (sin(clamp(.18 + v * .9) * pi) ** .55 if v < .9 else (1 - v) / .1 * .72) + n * (krumm * v * v + b * .28 * (1 - abs(u - .5) * 2))
        s.grid(f, 2, nv, mat, w, su=1, sv=1, edge=lambda u, v: .1)
    def sch_tuch(s):
        p = s.p; s.saumwind(.0)
        if p == 1: s.kragen(STOFF2, 9, .085, LEDER, 1)
        elif p == 2: s.kragen(STOFF2, 11, .12, GOLD, 2)
        else:
            s.kragen(STOFF2, 13, s.stufe(0, 0, .14, .165), GOLD, 2); s.stehkragen(s.stufe(0, 0, .11, .10))
            for sd, b in ((1, 'l'), (-1, 'r')):
                j = s.B['upperarm_' + b]; c = Vector((j.x * .72, j.y - .070, j.z + (.052 if s.weib else .060))); s.edelstein(c, Vector((sd * .15, -1, .7)), .013, lambda q: s.weights(q, ('spine', 'clavicle')))
        if p == 4: # Strahlenkranz hinter dem Kopf
            nk = s.B['neck_01']; w = lambda q: {'neck_01': .25, 'spine_03': .75}
            for k in range(9): o = (k - 4) / 4; a = o * 1.15; c = Vector((sin(a) * .112, nk.y + .078 - .055 * abs(o) ** 1.6, nk.z + .035 + .012 * cos(a))); s.blattklinge(c, Vector((sin(a) * 1.15, .34, cos(a) * 1.1 + .1)), Vector((0, -1, .3)), .155 * (1 - .28 * abs(o)), .0165, w, SILBER, -.014, zier=False, wurzel=.3)
    def kragen(s, mat, n, L, rim, lagen):
        rumpf = BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(not s.dom[i].startswith(('Head', 'neck')) for i in f)]); nk = s.B['neck_01']
        for lage in reversed(range(lagen)):
            for k in range(n):
                a0 = (k + .5 * lage) / n * 2 * pi
                def f(u, v):
                    x = (u - .5) * 2; r = .064 + v * (L + .055 * lage); a = a0 + x * (pi / n) * 1.25 * leaf(lerp(.24, 1, v), .4); px, py = sin(a) * r * (1.12 if s.weib else 1.22), nk.y - .015 - cos(a) * r * .95
                    h = rumpf.ray_cast(Vector((px, py, nk.z + .12)), Vector((0, 0, -1)))[0]; z = h.z if h is not None else -1; return Vector((px, py, max(z, nk.z - .012 - max(0, r - .075)) + .056 - .010 * lage + .007 * (1 - abs(x)) + .010 * v))
                s.platte(f, 4, 5, lambda q: s.weights(q, ('spine', 'clavicle', 'upperarm')), mat, .06, .16, rim, .003, .0026, zier=s.p >= 2 and lage == 0, aus=Vector((sin(a0), -cos(a0), 1.2)))
    def stehkragen(s, hoch, mat=STOFF2):
        nk = s.B['neck_01']
        def g(u, v): x = (u - .5) * 2; a = pi + x * 1.9; r = .076 + .05 * v ** 1.3; return Vector((sin(a) * r, nk.y - .012 - cos(a) * r, nk.z - .012 + v * hoch * (1 - .75 * abs(x) ** 2.2)))
        s.grid(g, 16, 4, mat, lambda p: {'neck_01': .3, 'spine_03': .7}, thick=.004, su=.4, sv=hoch, rim=s.rand, rim_r=.0035)

    # ================= Helm =================
    def rim_(s, a):
        """Unterkante aller Helme: Stirnbogen, Ohr frei, Nacken tief. Danach wird auch das Haar geschnitten."""
        a = abs((a + pi) % (2 * pi) - pi); return s.zb - .020 * math.exp(-(a * 6) ** 2) + .010 * math.exp(-((a - .5) * 4) ** 2) + .012 * math.exp(-((a - 1.62) * 3.5) ** 2) - .115 * smooth(2.05, 2.7, a)
    def haube(s, a, t, hoch, g=0., neig=.075, bauch=1.75):
        z0 = s.rim_(a); top = s.zt + hoch; z = lerp(z0, top, t ** .95 if t > 0 else t); k = clamp((z - s.zb) / (top - s.zb)); r = (1 - k ** bauch) ** .62 if k < 1 else 0; fl = .02 * smooth(s.zb - .02, s.zb - .12, z)
        return Vector((sin(a) * (s.rx * r + fl + g), s.cy - cos(a) * (s.ry * r + fl + g) + neig * k ** 2.2, z))
    def helm_(s, form): getattr(s, 'h_' + form)()
    def h_platte(s):
        p = s.p; w = s.KOPF; H = s.stufe(.050, .105, .150, .175); sh = lambda a, t, g=0.: s.haube(a, t, H, g); g_ = s.rand
        s.grid(lambda u, v: sh(u * 2 * pi, v), 36, 12, SILBER, w, closed=True, su=.6, sv=.3, rim=g_, rim_r=.0045, rim_sides='v'); s.grid(lambda u, v: sh((1 - u) * 2 * pi, v * .97, -.005), 20, 5, DUNKEL, w, closed=True)
        for k in range(s.stufe(1, 5, 7, 7)): # Kamm und Rippen aus Blättern vom Rand zur Spitze
            a = 0 if p == 1 else (k / s.stufe(1, 5, 7, 7)) * 2 * pi; b = .30 if k == 0 else .20; s.platte(lambda u, v: sh(a + (u - .5) * 2 * b * leaf(lerp(.10, 1, v), .35), lerp(.02 if k == 0 else .16, .70 if k == 0 else .92, v), .005 + .008 * (1 - abs(u - .5) * 2)), 4, 8, w, GOLD if k == 0 and p >= 2 else SILBER, .06, .2, g_, .002, .0024, zier=False)
        if p >= 2:
            for ph in (0, pi): s.cord([sh(i / 72 * 2 * pi, .10 + .035 * sin(i / 72 * 2 * pi * 9 + ph), .004) for i in range(72)], .0026, GOLD, w, True, 4)
        for sd in (1, -1):
            def ch(u, v): x = (u - .5) * 2; a = sd * (1.12 + x * .23 * leaf(lerp(.22, 1, v), .4) - .22 * v * v); z = lerp(s.zb + .012, s.zb - s.stufe(.095, .125, .150, .160), v); r = lerp(1.0, .80, v ** 1.3); return Vector((sin(a) * s.rx * r * 1.05, s.cy - cos(a) * s.ry * r * lerp(1.04, 1.02, v), z))
            s.platte(ch if sd > 0 else lambda u, v: ch(1 - u, v), 5, 8, w, SILBER, .06, .16, dick=.003, rr=.003)
            n = s.stufe(0, 2, 5, 7); st0 = Vector((sd * (s.rx + .004), s.cy - .012, s.zb + .040))
            for k in range(n): # Schwingen über den Ohren
                t = k / max(1, n - 1); el = lerp(.25, s.stufe(1, .7, 1.12, 1.25), t); L = lerp(.17, .27, sin(t * pi * .8 + .3)) * s.stufe(1, .72, 1, 1.22); c = st0 + Vector((0, .010 * k, .012 * k)); d = Vector((sd * s.stufe(.1, .06, .12, .24), cos(el), sin(el)))
                s.blattklinge(c, d, Vector((sd, 0, 0)), L, .023, w, SILBER, .020, .0022, 8, zier=False)
            if p >= 2: s.stern(Vector((sd * (s.rx + .024), s.cy - .012, s.zb + .046)), Vector((0, sd, 0)), Vector((0, 0, 1)), .026, w, GOLD, 8, .006)
            if p >= 3: s.edelstein(Vector((sd * (s.rx + .030), s.cy - .012, s.zb + .046)), Vector((sd, 0, 0)), .009, w)
        if p >= 3: s.edelstein(sh(0, .20, .012), Vector((0, -1, .25)), s.stufe(0, 0, .011, .015), w, 1.6)
        tip = sh(0, .985)
        if p == 3: s.schweif(tip, 7, .44)
        if p == 4: # Kamm aus Lichtblättern über dem Scheitel
            for k in range(6): t = k / 5; c = sh(0 if t < .5 else pi, .62 + .5 * t if t < .5 else 1.18 - .5 * t, .004); s.blattklinge(c, Vector((0, .35 + t * .9, 1.15 - .5 * t)), Vector((1, 0, 0)), .12 + .10 * sin(t * pi), .018, w, SILBER, 0, .0022, 7, zier=False)
            s.schweif(tip, 9, .52)
        s.cord([tip + Vector((0, .0, -.012)), tip + Vector((0, .006, .010)), tip + Vector((0, .014, .024))], lambda t: .011 - .005 * t, g_, w, seg=7)
    def schweif(s, tip, n, L):
        s.wehen(lambda q: .8 * smooth(0, .4, (q - tip).length))
        for k in range(n):
            o = (k - (n - 1) / 2) / ((n - 1) / 2); s.grid(lambda u, v: tip + Vector((o * .032 * v + (u - .5) * .040 * leaf(lerp(.25, 1, v), .4), .02 + .012 * (1 - (2 * u - 1) ** 2) * leaf(lerp(.25, 1, v), .4) + .16 * sin(v * 1.9) + .02 * abs(o), .055 * sin(v * 2.2) - L * v ** 2.1 + .01 * o)), 4, 14, FELL, lambda q: {'Head': 1} if q.z > s.zb - .1 else {'Head': .5, 'spine_03': .5}, su=.12, sv=.5, edge=lambda u, v: .1)
        s.wehen(None)
    def h_leder(s):
        p = s.p; w = s.KOPF; sh = lambda a, t, g=0.: s.haube(a, t, .030, g, .02, 2.3); g_ = LEDER if p == 1 else s.rand
        s.grid(lambda u, v: sh(u * 2 * pi, v), 32, 10, LEDER, w, closed=True, su=.6, sv=.25, rim=g_, rim_r=.0048, rim_sides='v'); s.grid(lambda u, v: sh((1 - u) * 2 * pi, v * .97, -.004), 18, 4, DUNKEL, w, closed=True)
        for k in range(8): a = k / 8 * 2 * pi; s.platte(lambda u, v: sh(a + (u - .5) * 2 * .42 * leaf(lerp(.35, 1, v), .4), lerp(.10, .97, v), .004 + .005 * (1 - abs(u - .5) * 2)), 4, 7, w, LEDER, .07, .16, LEDER if p < 3 else None if k % 2 else g_, .002, .0024, zier=p >= 2, grat=False)
        if p >= 2: # Stirnband aus Silberblättern
            for sd in (1, -1):
                for k in range(3): a0 = .06 + .30 * k; q = lambda u, v: sh(sd * (a0 + v * .36), .13 + (u - .5) * .20 * leaf(lerp(.1, 1, v), .4) + .02 * k, .010 + .004 * (1 - abs(u - .5) * 2)); s.platte(q if sd > 0 else lambda u, v: q(1 - u, v), 4, 6, w, SILBER, .03, .05, g_, .002, .0018, zier=False, grat=False)
        for sd in (1, -1):
            for k in range(s.stufe(0, 2, 3, 4)): c = Vector((sd * (s.rx + .006), s.cy + .008 + .012 * k, s.zb + .036 + .006 * k)); s.feder(c, Vector((sd * .10, 1, .75 - .30 * k)), Vector((sd, 0, 0)), s.stufe(0, .13, .17, .20) * (1 - .10 * k), .017, w, krumm=.018, nv=7)
            if p >= 3: s.edelstein(Vector((sd * (s.rx + .014), s.cy + .004, s.zb + .040)), Vector((sd, -.1, 0)), .011, w)
            if p == 4: # Silbergeäst mit leuchtenden Knospen
                a = Vector((sd * (s.rx - .012), s.cy - .030, s.zb + .078)); st = bogenlinie(a, a + Vector((sd * .035, .018, .055)), a + Vector((sd * .075, .060, .105)), a + Vector((sd * .080, .110, .175)), n=7); s.cord(st, lambda t: .0072 * (1.1 - .85 * t), SILBER, w, seg=6)
                for i, dr, L in ((6, (.9, -.5, .7), .07), (11, (.2, -.6, 1), .085), (15, (1, .2, .55), .065)):
                    d = Vector((sd * dr[0], dr[1], dr[2])).normalized(); e = st[i] + d * L; s.cord([st[i], st[i] + d * L * .5 + Vector((0, 0, .004)), e], lambda t: .0045 * (1.1 - .8 * t), SILBER, w, seg=5); s.blattklinge(e - d * .012, d + Vector((0, 0, .3)), Vector((0, -1, .2)), .035, .008, w, LICHT, 0, rim=None, nv=5, zier=False)
                s.blattklinge(st[-1] - Vector((0, 0, .01)), Vector((0, .3, 1)), Vector((sd, 0, 0)), .045, .009, w, LICHT, 0, rim=None, nv=5, zier=False)
        if p >= 3: s.platte(lambda u, v: sh((u - .5) * .50 * leaf(lerp(.12, 1, v), .4), lerp(-.02, .62, v), .012 + .010 * (1 - abs(u - .5) * 2)), 5, 9, w, SILBER, .05, .13, g_, .002, .0024); s.edelstein(sh(0, .10, .020), Vector((0, -1, .2)), .010, w, 1.5)
    def kopfumriss(s, z, cy):
        """Abstand von der Kopfachse bis über Stirn und Haar, je Winkel, geglättet; Ohren zählen nicht"""
        me = s.hair.data; haar = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [list(q.vertices) for q in me.polygons]); n = 48; r = []
        for k in range(n):
            a = k / n * 2 * pi; d = Vector((sin(a), -cos(a), 0)); b = []
            for dz in (-.012, 0, .012):
                o = Vector((0, cy, z + dz + .012 * (1 - cos(a))))
                for q, gr in ((haar, .16), (s.all, .115)):
                    h = q.ray_cast(o + d * gr, -d, gr)[0]; b.append((h - o).length if h is not None else .06)
            r.append(max(b))
        for _ in range(3): r = [max(r[k], (r[k - 1] + r[(k + 1) % n]) / 2) for k in range(n)]
        for _ in range(2): r = [(r[k - 1] + 2 * r[k] + r[(k + 1) % n]) / 4 for k in range(n)]
        return lambda a: (lambda x: lerp(r[int(x) % n], r[(int(x) + 1) % n], x % 1))((a / 2 / pi * n) % n) + .004
    def h_tuch(s):
        p = s.p; w = s.KOPF; hv = [s.bv[i] for i in range(len(s.bv)) if s.dom[i] == 'Head']; z = s.zt - .062; br = [q for q in hv if abs(q.z - z) < .02 and abs(q.x) < .1]; rx = max(abs(q.x) for q in br) + .010; y0, y1 = min(q.y for q in br) - .007, max(q.y for q in br) + .024; cy, ry = (y0 + y1) / 2, (y1 - y0) / 2; umr = s.kopfumriss(z, cy)
        P = lambda a, dz, g=0.: Vector((sin(a) * (umr(a) + g), cy - cos(a) * (umr(a) + g), z + dz + .012 * (1 - cos(a))))
        if p <= 2: # gewickeltes Stirnband mit fallenden Enden
            s.grid(lambda u, v: P(u * 2 * pi, (v - .5) * .030 + .003 * sin(u * 12 * pi), .004 * sin(v * pi)), 40, 3, STOFF if p == 1 else STOFF2, w, closed=True, su=.55, sv=.03, rim=LEDER if p == 1 else GOLD, rim_r=.002, rim_sides='nv')
            s.wehen(lambda q: .5 * smooth(z, z - .25, q.z))
            for sd in (1, -1): s.grid(lambda u, v: P(pi + sd * .10, 0, .010) + Vector((sd * .045 * v + (u - .5) * .026, .020 * sin(v * 3), -.26 * v)), 2, 8, STOFF if p == 1 else STOFF2, lambda q: {'Head': 1} if q.z > z - .12 else {'Head': .5, 'spine_03': .5}, thick=.002, su=.05, sv=.26)
            s.wehen(None)
        if p >= 2:
            for ph in (0, pi): s.cord([P(a, .006 * sin(a * 8 + ph), .005) for a in [i / 72 * 2 * pi for i in range(72)]], .0022, SILBER, w, True, 4)
            for sd in (1, -1):
                for k in range(3): a0 = .12 + .20 * k; q = lambda u, v: P(sd * (a0 + v * .26), (u - .5) * .022 * leaf(v) + (.012 + .008 * k) * v, .008); s.platte(q if sd > 0 else lambda u, v: q(1 - u, v), 2, 5, w, SILBER, .02, .05, SILBER, .002, .0015, zier=False, grat=False)
            s.edelstein(P(0, .004, .013), Vector((0, -1, .1)), s.stufe(0, .009, .012, .014), w, 1.6)
        n = s.stufe(0, 0, 9, 13) # Blätterkrone
        for k in range(n):
            o = (k - (n - 1) / 2) / ((n - 1) / 2); a = o * s.stufe(0, 0, 1.7, 2.3); d = Vector((sin(a), -cos(a), 0)); L = s.stufe(0, 0, .085, .115) * (1 - .52 * abs(o) ** 1.1) * (1 if k % 2 == 0 else .72); s.blattklinge(P(a, .004, .008), Vector((d.x * .30, d.y * .30, 1)), d, L, .0125, w, GOLD if k % 2 else SILBER, .010, .0018, 6, zier=False)
        if p >= 3:
            for sd in (1, -1): s.cord([P(sd * lerp(1.25, 1.75, t), -.004 - .055 * sin(t * pi), .008) for t in [i / 8 for i in range(9)]], .0018, GOLD, w, seg=4); s.edelstein(P(sd * 1.5, -.062, .008), Vector((sd, -.2, 0)), .006, w, 1.8)
        if p == 4: # Lichtreif: schmaler Ring aus Strahlen hinter dem Scheitel
            c = Vector((0, cy + ry + .040, s.zt - .062)); s.cord([c + Vector((sin(a) * .128, .012 * cos(a), cos(a) * .128)) for a in [lerp(-2.2, 2.2, i / 40) for i in range(41)]], lambda t: .0016 + .0030 * sin(t * pi), LICHT, w, seg=5)
            for k in range(11): a = lerp(-1.75, 1.75, k / 10); d = Vector((sin(a), .1, cos(a))); s.blattklinge(c + d * .131, d, Vector((0, -1, 0)), .062 if k % 2 == 0 else .038, .0070, w, GOLD, 0, .0014, 5, zier=False)
            for sd in (1, -1): s.cord(bogenlinie(P(sd * 2.4, .010, .004), P(sd * 2.6, .030, .020), c + Vector((sin(sd * 2.2) * .128, 0, cos(2.2) * .128)), n=5), .0026, SILBER, w, seg=5)

    # ================= Handschuhe =================
    FINGER = ('index', 'middle', 'ring', 'pinky', 'thumb')
    def handhaut(s, mat, off, finger=True):
        s.skin_layer(lambda i: s.dom[i].startswith('hand') or (s.dom[i].startswith(s.FINGER) and (finger or '_01_' in s.dom[i])) or (s.dom[i].startswith('lowerarm') and abs(s.bv[i].x) > s.B['hand_l'].x - .05), off, 1, mat, rim=None, relax=.25)
    def handschuhe(s, form): getattr(s, 'ha_' + form)()
    def unterarm(s, sd, b):
        e, h = s.B['lowerarm_' + b], s.B['hand_' + b]; x0, x1 = abs(e.x) + .035, abs(h.x) - .012; merk = {}
        def ring(t, ph, off):
            k = (round(t, 3), round(ph, 3))
            if k not in merk:
                x = lerp(x0, x1, t); c = Vector((sd * x, lerp(e.y, h.y, (x - abs(e.x)) / (abs(h.x) - abs(e.x))), e.z)); d = Vector((0, sin(ph), cos(ph))); hit = s.seite[b].ray_cast(c + d * .16, -d)[0]; merk[k] = (hit if hit is not None and (hit - c).length < .09 else c + d * .035, d)
            q, d = merk[k]; return q + d * off
        return ring, (lambda p: {'lowerarm_' + b: 1}), x0, x1
    def handblatt(s, sd, b, mat, L, br, w):
        """Blatt auf dem Handrücken, von der Stulpe zu den Knöcheln"""
        h, m = s.B['hand_' + b], s.B['middle_01_' + b]
        def f(u, v): x = sd * lerp(abs(h.x) - .012, lerp(abs(h.x), abs(m.x), L), v); y = lerp(h.y, m.y, v) + (u - .5) * 2 * br * leaf(lerp(.30, 1, v), .45); q = s.seite[b].ray_cast(Vector((x, y, h.z + .1)), Vector((0, 0, -1)))[0]; return Vector((x, y, (q.z if q is not None else h.z) + .010 + .004 * (1 - abs(u - .5) * 2)))
        s.platte(f if sd < 0 else lambda u, v: f(1 - u, v), 4, 7, w, mat, br * 2, .09, dick=.0025, rr=.0022, zier=False)
        return f(.5, .35)
    def ha_platte(s):
        p = s.p; s.handhaut(LEDER, .0045)
        for sd, b in ((1, 'l'), (-1, 'r')):
            ring, w, x0, x1 = s.unterarm(sd, b); o = lambda f: f if sd > 0 else (lambda u, v: f(1 - u, v)); wh = lambda q, b=b: {'hand_' + b: 1}
            s.grid(lambda u, v: ring(v, (u if sd > 0 else 1 - u) * 2 * pi, .012 + .004 * cos(v * pi) ** 2), 18, 5, LEDER, w, closed=True, su=.3, sv=.2, rim=s.rand, rim_r=.0035)
            def aussen(u, v): x = (u - .5) * 2; vv = lerp(-.38 if p > 1 else -.05, .97, v); q = ring(max(vv, 0), x * 1.25 * leaf(clamp(lerp(.05, .8, v)), .5) * sd, .019 + .006 * (1 - abs(x))); d = min(vv, 0) * (x1 - x0); q.x += sd * d; q.z -= .10 * d; return q
            s.platte(o(aussen) if sd > 0 else lambda u, v: aussen(1 - u, v), 8, 9, w, SILBER, .12, .24, dick=.003, rr=.003)
            c = s.handblatt(sd, b, SILBER, .95, .034, wh)
            if p >= 2:
                for k in range(2): s.platte(o(lambda u, v: ring(lerp(.74 + .13 * k, .92 + .13 * k, v) if k == 0 else lerp(.86, .99, v), sd * (u - .5) * 2.6 * lerp(1, .8, v), .028 - .004 * k + .004 * sin(v * pi))), 8, 3, w, SILBER, .1, .05, dick=.003, rr=.0028, zier=False, grat=False)
                for f in s.FINGER[:4]: # Knöchelblätter
                    a, e = s.B[f + '_01_' + b], s.B[f + '_02_' + b]; d = e - a; top = lambda q: (lambda h: h.z if h is not None else q.z + .008)(s.seite[b].ray_cast(Vector((q.x, q.y, q.z + .05)), Vector((0, 0, -1)))[0]); c0 = a - d * .15; c0.z = top(a) + .005; s.blattklinge(c0, d, Vector((0, 0, 1)), d.length * 1.05, .0078, lambda q, f=f, b=b: {f + '_01_' + b: 1}, SILBER, 0, .0014, 4, zier=False, dick=.002, wurzel=.35)
            for k in range(s.stufe(0, 0, 3, 5)): # Finnen am Unterarm, zum Ellbogen gestellt
                t = lerp(.70, .02, k / s.stufe(1, 1, 2, 4)); c = ring(max(t, 0), .35, .024); s.blattklinge(c, Vector((-sd * 1, .55, .42)), Vector((0, -.6, 1)), s.stufe(0, 0, .085, .125) * (.72 + .12 * k), .015, w, SILBER, .012, .0020, 6, zier=False, wurzel=.3)
            if p >= 3: s.edelstein(ring(.55, 0, .030), Vector((0, 0, 1)), s.stufe(0, 0, .011, .014), w)
            if p == 4: s.edelstein(c + Vector((0, 0, .003)), Vector((0, 0, 1)), .009, wh)
    def ha_leder(s):
        p = s.p; s.handhaut(LEDER, .0045)
        for sd, b in ((1, 'l'), (-1, 'r')):
            ring, w, x0, x1 = s.unterarm(sd, b); wh = lambda q, b=b: {'hand_' + b: 1}
            s.grid(lambda u, v: ring(lerp(s.stufe(.35, .2, .05, .0), 1, v), (u if sd > 0 else 1 - u) * 2 * pi, .012 + .006 * (1 - v) ** 3), 18, 6, LEDER, w, closed=True, su=.3, sv=.2, rim=LEDER if p == 1 else s.rand, rim_r=.0036)
            for k in range(4): z0 = lerp(.45, .92, k / 3); s.cord([ring(z0 + .03 * sin(i * pi), i / 12 * 2 * pi, .015) for i in range(12)], .0042, LEDER if p < 3 or k % 2 else STOFF2, w, True, 5, .55)
            if p >= 2:
                for k in range(s.stufe(0, 1, 3, 3)): # Lederblätter, geschuppt
                    q = lambda u, v: ring(clamp(lerp(.72 - .26 * k, .16 - .20 * k, v), 0, 1), sd * (.1 + (u - .5) * 2.1 * leaf(lerp(.25, 1, v), .4)), .020 - .003 * k + .005 * (1 - abs(u - .5) * 2)) + Vector((sd * min(0, lerp(.72 - .26 * k, .16 - .20 * k, v)) * (x1 - x0), 0, .02 * v * v)); s.platte(q if sd < 0 else lambda u, v: q(1 - u, v), 6, 7, w, LEDER if k or p < 3 else SILBER, .10, .12, dick=.003, rr=.0026)
            if p >= 3: c = s.handblatt(sd, b, SILBER, .75, .024, wh); s.edelstein(ring(.66, sd * .1, .027), Vector((0, 0, 1)), .010, w)
            for k in range(s.stufe(0, 0, 2, 4)): s.feder(ring(.10, .5 + .35 * k, .016), Vector((-sd, .45 + .2 * k, .25 - .3 * k)), Vector((0, .5, 1)), s.stufe(0, 0, .11, .15), .014, w)
            if p == 4: s.cord([ring(i / 24, sd * (.9 + 5.5 * i / 24), .0195) for i in range(25)], .0026, LICHT, w, seg=4)
    def ha_tuch(s):
        p = s.p; s.handhaut(STOFF2, .0040, False)
        for sd, b in ((1, 'l'), (-1, 'r')):
            ring, w, x0, x1 = s.unterarm(sd, b); wh = lambda q, b=b: {'hand_' + b: 1}; t0 = s.stufe(.62, .70, .78, .80)
            s.grid(lambda u, v: ring(lerp(t0, 1.0, v), (u if sd > 0 else 1 - u) * 2 * pi, .007 + .003 * (1 - v) ** 2), 18, 5, STOFF2, w, closed=True, su=.24, sv=.12, rim=LEDER if p == 1 else GOLD, rim_r=.0030)
            for k in range(s.stufe(2, 2, 3, 4)): s.cord([ring(lerp(.98, .74, k / 3) + .012 * sin(a * 3 + k), a, .0145) for a in [i / 16 * 2 * pi for i in range(16)]], .0026 if p > 1 else .0034, LEDER if p == 1 else GOLD if k % 2 else SILBER, w, True, 4)
            if p >= 2:
                for k in range(s.stufe(0, 3, 5, 5)): a = k / s.stufe(1, 3, 5, 5) * 2 * pi; d = Vector((0, sin(a), cos(a))); s.blattklinge(ring(.88, a, .016), Vector((-sd, d.y * .04, d.z * .04)), d, .040 + .008 * p, .011, w, SILBER if k % 2 else GOLD, .006, .0016, 5, zier=False)
            if p >= 3: # Handkette mit Stein
                h, m = s.B['hand_' + b], s.B['middle_01_' + b]; top = lambda x, y: Vector((x, y, (lambda q: q.z if q is not None else h.z + .015)(s.seite[b].ray_cast(Vector((x, y, h.z + .1)), Vector((0, 0, -1)))[0]) + .007)); mi = top(lerp(h.x, m.x, .55), lerp(h.y, m.y, .55)); s.edelstein(mi, Vector((0, 0, 1)), .010, wh, 1.2)
                for f, y in (('index', 0), ('middle', 0), ('ring', 0)): q = s.B[f + '_01_' + b]; s.cord([mi, top((mi.x + q.x) / 2, (mi.y + q.y) / 2), top(q.x + sd * .004, q.y)], .0016, GOLD, wh, seg=4)
                s.cord([mi, top((mi.x + h.x) / 2, (mi.y + h.y) / 2), ring(.97, 0, .014)], .0018, GOLD, wh, seg=4); s.edelstein(ring(.80, 0, .022), Vector((0, 0, 1)), .011, w)
            if p == 4: s.cord([ring(lerp(1.0, t0, i / 24), sd * i / 24 * 8, .0165) for i in range(25)], .0024, LICHT, w, seg=4)

    # ================= Gürtel =================
    def guertelring(s, z, breite, mat, off, senk=.022, rim=0, nv=3):
        def f(u, v): a = u * 2 * pi; zz = z + (v - .5) * breite - senk * math.exp(-min(a, 2 * pi - a) ** 2 * 6); h, _ = s.radius(s.torso, zz, a); d = Vector((sin(a), -cos(a), 0)); return (h if h is not None else Vector((0, 0, zz)) + d * .14) + d * (off + .003 * sin(v * pi))
        s.grid(f, 48, nv, mat, s.HUEFT, closed=True, su=1., sv=breite, rim=s.rand if rim == 0 else rim, rim_r=.0034)
        def innen(u, v): q = f(1 - u, v); d = Vector((q.x, q.y, 0)).normalized(); return q - d * .010
        s.grid(innen, 32, 1, DUNKEL, s.HUEFT, closed=True); return f
    HUEFT = staticmethod(lambda p: {'spine_01': .5, 'pelvis': .5})
    def haengend(s, a, z, L, b, mat, off=.052, wind=.6, w=None, spitz=True, zier=None):
        """Herabhängende Bahn über dem Rock"""
        s.wehen(lambda q: wind * smooth(z, z - .5, q.z)); d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); hz = s.B['thigh_l'].z
        def f(u, v):
            zz = z - v * L - (b * .9 * (1 - abs(u - .5) * 2) * smooth(.8, 1, v) if spitz else 0); h, _ = s.radius(s.torso, max(zz, hz - .02), a); r = max(h.xy.length if h is not None else .14, 1 / math.sqrt((sin(a) / .185) ** 2 + (cos(a) / .135) ** 2) * smooth(z, z - .16, zz)); return d * (r + off + .085 * smooth(0, .36, z - zz) + .16 * max(0, z - zz - .36)) + q * (u - .5) * 2 * b * lerp(.75, 1.05, v) + Vector((0, 0, zz)) + d * .006 * sin(u * pi)
        s.platte(f, 4, max(6, int(L / .05)), w or s.skirt_w, mat, b * 2, L, s.rand if s.p > 1 else LEDER, .0025, .0026, zier=s.p >= 3 if zier is None else zier, grat=False); s.wehen(None)
    def schnalle(s, c, g=1., stein=.012):
        w = s.HUEFT; vorn = Vector((0, -1, 0))
        for sd in (1, -1): s.blattklinge(c + Vector((sd * .006, 0, 0)), Vector((sd, .10, .18)), vorn, .062 * g, .017 * g, w, GOLD, -.004, .0020, 6, zier=False)
        s.blattklinge(c + Vector((0, -.002, .014)), Vector((0, .05, -1)), vorn, .105 * g, .019 * g, w, GOLD, 0, .0020, 7, zier=False)
        if s.p >= 2: s.edelstein(c + Vector((0, -.010, 0)), vorn, stein * g, w)
    def guertel_(s, form): getattr(s, 'gu_' + form)()
    def gu_platte(s):
        p = s.p; z = s.taille + .005; f = s.guertelring(z, s.stufe(.045, .055, .062, .066), LEDER, .039); vorn = Vector(f(0, .5)) + Vector((0, -.008, 0))
        n = s.stufe(0, 6, 8, 10)
        for k in range(1, n): # Silberglieder
            u = k / n; c = Vector(f(u, .5)); d = Vector((c.x, c.y, 0)).normalized(); t = Vector((0, 0, 1)).cross(d); s.platte(lambda x, v: c + d * (.006 + .004 * sin(x * pi)) + Vector((0, 0, (v - .5) * .058)) + t * (x - .5) * .060 * leaf(lerp(.18, .92, v), .5), 4, 5, s.HUEFT, SILBER, .06, .058, dick=.002, rr=.0020, zier=False, grat=p < 3)
            if p >= 3 and k % 2 == 0: s.edelstein(c + d * .012, d, .0075, s.HUEFT)
        s.schnalle(vorn, s.stufe(.85, 1.05, 1.25, 1.45), .012)
        for a in ((.62,), (.62, 1.05), (.55, 1.0), (.55, 1.0, 1.5))[p - 1]:
            for sd in (1, -1): s.haengend(sd * a, z - .02, s.stufe(.11, .15, .19, .22), .036, SILBER, .058, 0)
        if p >= 3: s.haengend(0, z - .06, s.stufe(0, 0, .42, .52), .050, STOFF2, .058)
    def gu_leder(s):
        p = s.p; z = s.taille + .004; f = s.guertelring(z, .036, LEDER, .039, rim=LEDER if p < 2 else 0); s.schnalle(Vector(f(0, .5)) + Vector((0, -.007, 0)), s.stufe(.60, .75, .85, 1.0), .010); w = s.skirt_w
        def schraeg(u, v, k=1): a = u * 2 * pi; zz = z - .035 - .045 * (.5 + .5 * sin(a - k * .5)) + (v - .5) * .026; h, _ = s.radius(s.torso, zz, a); d = Vector((sin(a), -cos(a), 0)); return (h if h is not None else Vector((0, 0, zz)) + d * .15) + d * (.052 + .002 * sin(v * pi))
        for k in ((1,), (1,), (1, -1), (1, -1))[p - 1]: s.grid(lambda u, v: schraeg(u, v, k), 40, 2, LEDER, w, closed=True, su=1, sv=.03, rim=None if p == 1 else s.rand, rim_r=.0024)
        for a, g in ((1.35, 1), (-1.55, 1.15), (2.2, .85))[:s.stufe(1, 2, 3, 3)]: # Taschen
            c = Vector(schraeg((a / 2 / pi) % 1, .2)); d = Vector((sin(a), -cos(a), 0)); t = Vector((0, 0, 1)).cross(d); B, H = .034 * g, .060 * g
            s.grid(lambda u, v: c + d * (.004 + .030 * g * sin(u * pi) ** .5 * sin(clamp(v * .9 + .08) * pi) ** .5) + t * (u - .5) * 2 * B * (1 + .12 * sin(v * 3)) + Vector((0, 0, -v * H)), 6, 5, LEDER, w, su=.08, sv=.08, rim=LEDER, rim_r=.0026)
            s.platte(lambda u, v: c + d * (.012 + .028 * g * sin(clamp(u * .8 + .1) * pi) * smooth(-.1, .5, v)) + t * (u - .5) * 2 * B * 1.08 * leaf(lerp(.45, 1, v), .5) + Vector((0, 0, .008 - v * H * .72)), 6, 4, w, LEDER, .06, .05, dick=.0025, rr=.0022, zier=False, grat=False)
            if p >= 2: s.edelstein(c + d * (.043 * g) + Vector((0, 0, -H * .56)), d, .006, w, 1)
        if p >= 3:
            for k in range(s.stufe(0, 0, 3, 5)): a = -.70 - .16 * k; s.feder(Vector(schraeg((a / 2 / pi) % 1, .3)) + Vector((sin(a), -cos(a), 0)) * .008, Vector((sin(a) * .35, -cos(a) * .35, -1)), Vector((sin(a), -cos(a), 0)), .20 + .03 * (k % 2), .018, w, nv=6)
        if p == 4: s.cord([Vector(schraeg(i / 48, .5)) + Vector((sin(i / 48 * 2 * pi), -cos(i / 48 * 2 * pi), 0)) * .006 for i in range(48)], .0026, LICHT, w, True, 4); s.haengend(.78, z - .06, .34, .040, SILBER, .062, .2)
    def gu_tuch(s):
        p = s.p; z = s.taille + .008; m = STOFF2
        def f(u, v): a = u * 2 * pi; zz = z + (v - .5) * .085 - .020 * math.exp(-min(a, 2 * pi - a) ** 2 * 5); h, _ = s.radius(s.torso, zz, a); d = Vector((sin(a), -cos(a), 0)); return (h if h is not None else Vector((0, 0, zz)) + d * .14) + d * (.040 + .010 * sin(v * pi) ** .7 + .0035 * sin(v * 21 + a * 2))
        s.grid(f, 40, 7, m, s.HUEFT, closed=True, su=1, sv=.085, rim=LEDER if p == 1 else GOLD, rim_r=.0028); s.grid(lambda u, v: Vector(f(1 - u, v)) * 1 - Vector((sin((1 - u) * 2 * pi), -cos((1 - u) * 2 * pi), 0)) * .012, 24, 1, DUNKEL, s.HUEFT, closed=True)
        if p <= 2: # Knoten an der Seite
            a = .75; c = Vector(f(a / 2 / pi, .5)); d = Vector((sin(a), -cos(a), 0)); s.stein(c + d * .010, .021, s.HUEFT, m)
            for da, L in ((-.05, .34), (.13, .26)): s.haengend(a + da, z - .02, L + .10 * p, .026, m, .056, .7, zier=False)
        else:
            s.schnalle(Vector(f(0, .5)) + Vector((0, -.006, 0)), s.stufe(1, 1, 1.05, 1.3), .013); s.haengend(0, z - .06, s.stufe(0, 0, .58, .70), .062, m, .058)
            for ph in (0, pi): s.cord([Vector(f(i / 60, .5 + .26 * sin(i / 60 * 2 * pi * 7 + ph))) + Vector((sin(i / 60 * 2 * pi), -cos(i / 60 * 2 * pi), 0)) * .004 for i in range(60)], .0026, GOLD, s.HUEFT, True, 4)
            for sd in (1, -1):
                for k in range(p - 2): s.cord([Vector((sin(a), -cos(a), 0)) * (s.R(a, z - .06) + .062 + .02 * sin(t * pi)) + Vector((0, 0, z - .05 - (.09 + .05 * k) * sin(t * pi))) for t in [i / 14 for i in range(15)] for a in [sd * lerp(.25, 1.7, t)]], .0026, GOLD if k else SILBER, s.skirt_w, seg=4)
                a = sd * .95; d = Vector((sin(a), -cos(a), 0)); s.edelstein(d * (s.R(a, z - .15) + .080) + Vector((0, 0, z - .148)), d, .011, s.skirt_w, 1.7)
        if p == 4: s.cord([Vector(f(i / 48, .5)) + Vector((sin(i / 48 * 2 * pi), -cos(i / 48 * 2 * pi), 0)) * .003 for i in range(48)], .0030, LICHT, s.HUEFT, True, 4)

    # ================= Stiefel =================
    def bein(s, b):
        merk = {}; sb = [q for i, q in enumerate(s.bv) if s.dom[i] in ('calf_' + b, 'thigh_' + b, 'foot_' + b)]
        def mitte(z):
            k = round(z, 2)
            if k not in merk:
                w = .02; P = []
                while len(P) < 14: w += .01; P = [q for q in sb if abs(q.z - k) < w]
                merk[k] = Vector(((min(q.x for q in P) + max(q.x for q in P)) / 2, (min(q.y for q in P) + max(q.y for q in P)) / 2, z))
            m = merk[k].copy(); m.z = z; return m
        def ring(z, a, off): c = mitte(z); d = Vector((sin(a), -cos(a), 0)); hit = s.seite[b].ray_cast(c + d * .2, -d)[0]; return (hit if hit is not None and (hit - c).length < .14 else c + d * .06) + d * off
        return ring
    def stiefel_(s, form): getattr(s, 'st_' + form)()
    def stiefel(s, hoch=.30, mat=LEDER, rim=GOLD):
        """Schaft aus der Haut, Fuß als schmale Spitze, leicht gehoben; sparsamer als in der Schmiede"""
        z = s.B['foot_l'].z + hoch; s.skin_layer(lambda i: s.dom[i].startswith(('foot', 'calf')), .011, 6, mat, [(Vector((0, 0, z)), Vector((0, .25, 1)).normalized()), (Vector((0, 0, .062)), Vector((0, 0, -1)))], rim=rim)
        for sd, b in ((1, 'l'), (-1, 'r')):
            bl = s.B['ball_' + b]; vs = [p for i, p in enumerate(s.bv) if s.dom[i] in ('foot_' + b, 'ball_' + b)]; y1 = max(p.y for p in vs) + .010; y0 = min(p.y for p in vs) - .030; cx = sum(p.x for p in vs) / len(vs)
            w = lambda p, b=b: {'foot_' + b: 1} if p.y > bl.y + .01 else {'foot_' + b: .5, 'ball_' + b: .5} if p.y > bl.y - .01 else {'ball_' + b: 1}
            def f(u, v):
                t = v; y = lerp(y1, y0, t); a = u * 2 * pi; near = [p for p in vs if abs(p.y - y) < .018]; c = sum(p.x for p in near) / len(near) if near else cx; hw = max([abs(p.x - c) for p in near] + [0]) + .010; top = min(max([p.z for p in near] + [.02]) + .010, .105)
                e = math.sqrt(max(0, 1 - (1 - min(1, t / .13)) ** 2)) * (1 - smooth(.70, 1, t)) ** .8 if t < 1 else 0; hw = min(hw, .056) * e; top = lerp(.030, lerp(top, .045, smooth(.55, .9, t)), max(e, .001) ** .5); z0 = .001 + .022 * smooth(.84, 1, t)
                c = lerp(c, bl.x, smooth(.6, 1, t)); x = -sin(a); h = -cos(a); return Vector((c + x * hw * (1 if h < .2 else 1 - .25 * (h - .2)), y, lerp(z0, max(top, z0 + .004), (h * .5 + .5) ** (1.25 if h > 0 else 1.6))))
            s.grid(f, 14, 15, mat, w, closed=True, su=.2, sv=.28); s.cord([(lambda p: Vector((p.x, p.y, .010 + .020 * smooth(.84, 1, v))))(f(u, v)) for u, v in [(.30, i / 18) for i in range(1, 18)] + [(.70, i / 18) for i in range(17, 0, -1)]], .005, DUNKEL, w, True, 4)
    def st_platte(s):
        p = s.p; s.stiefel(.36, LEDER, None)
        for sd, b in ((1, 'l'), (-1, 'r')):
            kn, ft, bl = s.B['calf_' + b], s.B['foot_' + b], s.B['ball_' + b]; ring = s.bein(b); w = lambda q, b=b: {'calf_' + b: 1}; wk = lambda q, b=b: {'calf_' + b: .6, 'thigh_' + b: .4}
            s.platte(lambda u, v: ring(lerp(kn.z - .045, ft.z + .055, v), (u - .5) * 2 * 1.6 * (1 - .25 * v), .028 + .008 * (1 - abs(u - .5) * 2)), 11, 10, w, SILBER, .22, .36, rr=.004)
            s.platte(lambda u, v: ring(lerp(kn.z + s.stufe(.07, .115, .125, .14), kn.z - .10, v), (u - .5) * 2 * leaf(lerp(.12, .9, v), .5), .038 + .016 * sin(v * pi) * (1 - abs(u - .5))), 7, 8, wk, SILBER, .13, .22, rr=.0035, zier=p >= 3)
            wf = lambda q, b=b: {'foot_' + b: 1}
            for k in range(s.stufe(1, 2, 3, 3)): # Fußblätter
                def fu(u, v): y = lerp(ft.y - .012 - .030 * k, bl.y - .030 - .010 * k + .012 * k, v) if k < 2 else lerp(bl.y - .005, bl.y - .062, v); x = bl.x + (u - .5) * 2 * .050 * leaf(lerp(.45, 1, v), .5); q = s.seite[b].ray_cast(Vector((x, y, .20)), Vector((0, 0, -1)))[0]; return Vector((x, y, (q.z if q is not None else .03) + .019 - .003 * k + .006 * (1 - abs(u - .5) * 2)))
                s.platte(lambda u, v: fu(1 - u, v), 5, 5, wf if k < 2 else (lambda q, b=b: {'ball_' + b: 1}), SILBER, .09, .09, dick=.0025, rr=.0024, zier=False)
            for k in range(s.stufe(0, 0, 2, 3)): # Flügel an der Außenseite, nach hinten
                z = lerp(kn.z - .02, kn.z - .15, k / 2); c = ring(z, sd * 1.75, .030); s.blattklinge(c, Vector((sd * .30, 1, .62)), Vector((sd, -.2, 0)), s.stufe(0, 0, .11, .155) * (1 - .16 * k), .018, w, SILBER, .012, .0020, 6, zier=False, wurzel=.3)
            if p >= 3: s.edelstein(ring(kn.z + .012, 0, .058), Vector((0, -1, .1)), s.stufe(0, 0, .012, .015), wk)
            if p == 4: s.cord([ring(lerp(kn.z - .075, ft.z + .08, i / 12), 0, .040) for i in range(13)], lambda t: .0032 * (1.1 - .6 * t), LICHT, w, seg=4)
    def st_leder(s):
        p = s.p; hoch = s.stufe(.28, .36, .42, .44); s.stiefel(hoch, LEDER, LEDER if p == 1 else s.rand)
        for sd, b in ((1, 'l'), (-1, 'r')):
            kn, ft = s.B['calf_' + b], s.B['foot_' + b]; ring = s.bein(b); w = lambda q, b=b: s.weights(q, ('calf', 'thigh')) if q.z > kn.z - .05 else {'calf_' + b: 1}; top = min(ft.z + hoch, kn.z - .015)
            s.grid(lambda u, v: ring(top - v * .075, u * 2 * pi, .018 + .018 * sin(v * 2.4) * .8), 20, 4, LEDER, w, closed=True, su=.35, sv=.08, rim=LEDER if p == 1 else s.rand, rim_r=.0032) # Stulpe
            for k in range(s.stufe(2, 3, 4, 4)): z = lerp(ft.z + .06, top - .10, k / s.stufe(1, 2, 3, 3)); s.cord([ring(z + .012 * sin(a), a, .015) for a in [i / 16 * 2 * pi for i in range(16)]], .0055, LEDER if p < 3 else STOFF2 if k % 2 else LEDER, w, True, 5, .5)
            for k in range(s.stufe(0, 2, 3, 3)): # Blätter das Schienbein hinab
                zt = top - .02 - .10 * k; s.platte(lambda u, v: ring(zt - v * .17, (u - .5) * 2 * .95 * leaf(lerp(.25, 1, v), .4), .022 - .002 * k + .006 * (1 - abs(u - .5) * 2)), 6, 6, w, SILBER if p >= 3 and k == 0 else LEDER, .11, .17, dick=.003, rr=.0026)
            if p >= 3: s.edelstein(ring(top - .06, 0, .032), Vector((0, -1, 0)), .010, w)
            for k in range(s.stufe(0, 0, 2, 4)): s.feder(ring(top - .02, sd * (1.35 + .34 * k), .026), Vector((sd * .30, .75, .55 - .28 * k)), Vector((sd, .2, 0)), s.stufe(0, 0, .12, .16), .015, w)
            if p == 4: s.cord([ring(lerp(ft.z + .05, top - .085, i / 30), i / 30 * 12, .017) for i in range(31)], .0026, LICHT, w, seg=4)
    def st_tuch(s):
        p = s.p; hoch = s.stufe(.13, .20, .26, .30); s.stiefel(hoch, LEDER if p < 3 else STOFF2, LEDER if p == 1 else s.rand)
        for sd, b in ((1, 'l'), (-1, 'r')):
            ft, bl = s.B['foot_' + b], s.B['ball_' + b]; ring = s.bein(b); w = lambda q, b=b: {'calf_' + b: 1}; wf = lambda q, b=b: {'foot_' + b: 1}
            for k in range(s.stufe(3, 3, 2, 2)): z = lerp(ft.z + .045, ft.z + hoch - .03, k / s.stufe(2, 2, 1, 1)); s.cord([ring(z + .010 * sin(a * 2 + k), a, .014) for a in [i / 16 * 2 * pi for i in range(16)]], .0042, STOFF2 if p < 3 else GOLD, w, True, 5, .6)
            if p >= 2:
                for k in range(5): a = (k - 2) * .62; z = ft.z + hoch - .012; d = Vector((sin(a), -cos(a), 0)); s.blattklinge(ring(z, a, .014), Vector((d.x * .12, d.y * .12, -1)), d, .070 + .012 * p, .018, w, STOFF2 if k % 2 else SILBER, .006, .0018, 5, zier=False)
            if p >= 3: # Spange über dem Spann
                c = Vector((bl.x, lerp(ft.y, bl.y, .45), 0)); q = s.seite[b].ray_cast(Vector((c.x, c.y, .2)), Vector((0, 0, -1)))[0]; c.z = (q.z if q is not None else .06) + .018; s.stern(c, Vector((1, 0, 0)), Vector((0, .75, .66)), .030, wf, GOLD, 8, .005); s.edelstein(c + Vector((0, -.003, .005)), Vector((0, -.66, .75)), .010, wf)
            if p == 4:
                for sg in (1, -1): s.blattklinge(ring(ft.z + .035, sg * 1.75 + (0 if sg > 0 else 0), .016), Vector((sg * .35, 1, .75)), Vector((sg, -.2, 0)), .12, .015, w, SILBER, .012, .0018, 6, zier=False)

    # ================= Umhang =================
    def panzerhuelle(s):
        """Alle Rüstungen und Gürtel dieses Körpers als ein Baum: darüber muss der Umhang liegen"""
        if not hasattr(s, '_ph'):
            alt, p = s.teil, s.p; V, F = [], []
            for pl, fo, q in [(a, b, c) for a in ('ruestung', 'guertel') for b in ('platte', 'leder', 'tuch') for c in (1, 4)]:
                s.neu(q); getattr(s, PLAETZE[pl][0])(fo); n = len(V); V += s.teil.v; F += [[i + n for i in f] for f in s.teil.f]
            s._ph = BVHTree.FromPolygons(V, F); s.neu(p); s.teil = alt
        return s._ph
    def umhanghuelle(s):
        if not hasattr(s, '_uh'):
            alt, p = s.teil, s.p; V, F = [], []
            for fo in ('segel', 'feder', 'pelz'): s.neu(3); getattr(s, 'u_' + fo)(); n = len(V); V += s.teil.v; F += [[i + n for i in f] for f in s.teil.f]
            s._uh = BVHTree.FromPolygons(V, F); s.neu(p); s.teil = alt
        return s._uh
    def huelle_alle(s):
        """Der Umhang muss über jede Rüstung passen: Hülle des weitesten Rocks, nach oben schmal"""
        hz = s.B['thigh_l'].z; oben = s.taille
        def h(a, z):
            if z > oben: return 0
            q, _ = s.radius(s.torso, max(z, hz - .03), a); r = q.xy.length if q is not None else .14; e = 1 / math.sqrt((sin(a) / .19) ** 2 + (cos(a) / .135) ** 2); r = lerp(r, max(r, e), smooth(oben, hz - .08, z)); return r + .062 + .098 * smooth(oben, oben - .45, z) + .03 * smooth(.6, .1, z)
        return h
    def flaeche(s, laenge, breite, saat=3, auf=.056, falten=1.):
        ph_ = s.panzerhuelle(); nk = s.B['neck_01']; sh = s.B['upperarm_l'].x; rnd = random.Random(saat); ph = [rnd.uniform(0, 6) for _ in range(4)]; top = nk.z + .005; hul = s.huelle_alle(); merk = {}
        def f(u, v):
            key = (round(u, 4), round(v, 4))
            if key in merk: return merk[key].copy()
            x = (u - .5) * 2; ang = x * lerp(1.80, 1.05, smooth(.0, .17, v)); w = lerp(.105, (sh + .015) * breite, smooth(0, .16, v)) + .16 * v * breite; px = sin(ang) * w; z = top - v ** 1.25 * laenge - .035 * abs(x) ** 2 * (1 - v); y = .035 + cos(ang) * (lerp(.075, .165, smooth(.02, .2, v)) + .05 * v)
            k = smooth(.08, .9, v) * falten; fo = sin(x * 10 + ph[0] + sin(x * 3 + ph[1]) + v * .7); y += .028 * k * fo; px += .012 * k * cos(x * 10 + ph[2]); p = Vector((px, y, z))
            if z < s.taille + .03:
                a = math.atan2(p.x, -p.y); R = hul(a, min(z, s.taille)) + .010 + .012 * fo * k; c = p.xy.length; q = smooth(s.taille + .03, s.taille - .06, z)
                if c < R: e = lerp(c, R, q) / c; p.x *= e; p.y *= e
            if v < .5:
                l, n, _, _ = s.all.find_nearest(p)
                if l is not None and (p - l).dot(n) < auf: p = p + n * (auf - (p - l).dot(n)) * (1 - smooth(.35, .5, v))
            l, n, _, _ = s.all.find_nearest(p); d = n if v < .30 else Vector((p.x, p.y - .02, 0)).normalized() # nirgends unter der Rüstung
            h = ph_.ray_cast(p + d * .26, -d, .36)[0]
            if h is not None:
                t = (h - p).dot(d) + lerp(.010, .020, smooth(.05, .3, v))
                if t > 0: p = p + d * t
            merk[key] = p; return p.copy()
        def w(p):
            k = smooth(top - .25, top - .75, p.z); a = dict(s.weights(p, ('spine', 'clavicle'))) if k < 1 else {}; m = 1 - smooth(.07, .17, abs(p.x)); mv = sum(a[n] * m for n in a if n.startswith('clavicle')); a = {n: x * (1 - m) if n.startswith('clavicle') else x for n, x in a.items()}; a['spine_03'] = a.get('spine_03', 0) + mv; o = {n: x * (1 - k) for n, x in a.items()}; o['pelvis'] = o.get('pelvis', 0) + k * .6; l = smooth(-.14, .14, p.x); o['thigh_l'] = k * .4 * l; o['thigh_r'] = k * .4 * (1 - l); return {n: x for n, x in sorted(o.items(), key=lambda q: -q[1])[:4] if x > .01}
        s.wehen(lambda p: smooth(top - .22, top - laenge, p.z)); s.auf = auf; return f, w
    def schliessen(s, f, g):
        """Spangen auf den Schlüsselbeinen, mit Kettchen"""
        pts = []; s.wehen(None); w = s.BRUST
        for sd in (0, 1):
            l, n, _, _ = s.all.find_nearest(Vector(f(sd, .03))); c = l + n * (s.auf + .004); s.stern(c + n * .006, Vector((1, 0, 0)), Vector((0, 0, 1)), g, w, s.rand); pts.append(c)
            if s.p >= 2: s.edelstein(c + n * .012, n, g * .30, w)
        for z in range(1 if s.p < 3 else 2):
            m = []
            for t in range(15):
                q = pts[0].lerp(pts[1], t / 14); q.z -= (.035 + .03 * z) * sin(t / 14 * pi); h = s.torso.ray_cast(Vector((q.x, -.6, q.z)), Vector((0, 1, 0)))[0]; m.append(Vector((q.x, h.y - .038, q.z)) if h is not None else q)
            s.cord(m, .0028, s.rand, w, seg=4)
    def ruecken(s, f, u, v): # Punkt und Außenrichtung auf dem Umhang
        q = Vector(f(u, v)); n = (Vector(f(u + .02, v)) - Vector(f(u - .02, v))).cross(Vector(f(u, v + .02)) - Vector(f(u, v - .02))).normalized(); return q, n if n.dot(Vector((q.x, q.y - .02, 0))) > 0 else -n
    def umhang_(s, form): getattr(s, 'u_' + form)()
    def saumblatt(s, f, w, n, v0, L, mat, zier=True):
        for k in range(n):
            u = (k + .5) / n; c, nn = s.ruecken(f, u, v0); d = Vector(f(u, min(1, v0 + .04))) - c; breit = (Vector(f(min(1, u + .5 / n), v0)) - Vector(f(max(0, u - .5 / n), v0))).length * .56; s.blattklinge(c + nn * .006, d, nn, L * (1 if k % 2 == 0 else .74), breit, w, mat, .012, .0022, 6, zier=zier, wurzel=.35)
    def u_segel(s):
        p = s.p; L = s.stufe(.86, 1.06, 1.18, 1.22); f, w = s.flaeche(L, s.stufe(.92, .98, 1.03, 1.06)); g = LEDER if p == 1 else s.rand
        s.grid(f, 36, 20, SEGEL if p > 1 else STOFF, w, thick=.005, su=1.1, sv=L, rim=g, rim_r=.004)
        if p >= 3: # großer Stern auf dem Rücken, flach wie gestickt
            r = s.stufe(0, 0, .15, .19); m = GOLD; sw = w(s.ruecken(f, .5, .33)[0]); fw = lambda q: sw # der Stern bleibt steif
            for k in range(8):
                a = k * pi / 4; l = r * (1 if k % 2 == 0 else .58); c, n = s.ruecken(f, .5, .33); e1 = Vector((1, 0, 0)); e2 = (Vector(f(.5, .29)) - Vector(f(.5, .37))).normalized()
                def tief(q): # auf den Stoff legen
                    h = s.tuch.ray_cast(q + Vector((0, .3, 0)), Vector((0, -1, 0)))[0]; return (h if h is not None else q) + Vector((0, .008, 0))
                if not k: c0 = c; P = [[Vector(f(i / 36, j / 20)) for i in range(37)] for j in range(21)]; s.tuch = BVHTree.FromPolygons([q for r_ in P for q in r_], [[j * 37 + i, j * 37 + i + 1, j * 37 + i + 38, j * 37 + i + 37] for j in range(20) for i in range(36)])
                d = e1 * sin(a) + e2 * cos(a); q = e1 * cos(a) - e2 * sin(a); s.grid(lambda u, v: tief(c + d * (v * l) + q * (u - .5) * 2 * r * .105 * leaf(lerp(.0, 1, v), .24)) + Vector((0, .007 * (1 - abs(u - .5) * 2) * (1 - .6 * v), 0)), 2, 9, m, fw, su=.04, sv=l, edge=lambda u, v: .1)
                if p == 4 and k % 2 == 0: s.cord([tief(c + d * l * (.16 + .74 * i / 8)) + Vector((0, .0065 - .003 * i / 8, 0)) for i in range(9)], lambda t: .0024 * (1.1 - .8 * t), LICHT, fw, seg=4)
            s.cord([tief(c + (e1 * sin(a) + e2 * cos(a)) * r * .74) for a in [i / 40 * 2 * pi for i in range(40)]], .0030, GOLD, fw, True, 4); s.edelstein(c + Vector((0, .016, 0)), Vector((0, 1, 0)), r * .12, fw, 1.)
        if p == 4: s.saumblatt(f, w, 13, .90, .20, STOFF2)
        s.schliessen(f, s.stufe(.022, .030, .034, .040))
    def u_feder(s):
        p = s.p; L = s.stufe(.70, .88, 1.02, 1.10); f, w = s.flaeche(L, s.stufe(.94, .98, 1.02, 1.05), 5, falten=.55); s.grid(f, 26, 14, DUNKEL, w, thick=.004, su=1.1, sv=L)
        reihen = s.stufe(7, 9, 11, 12); n = s.stufe(9, 11, 12, 13)
        for r in reversed(range(reihen)):
            v0 = lerp(.05, s.stufe(.88, .87, .86, .84), (r / (reihen - 1)) ** .85)
            for k in range(n + r % 2):
                u = clamp((k + (.5 if r % 2 == 0 else 0)) / n, .02, .98); c, nn = s.ruecken(f, clamp(u, .03, .97), v0); d = Vector(f(u, min(1, v0 + .05))) - Vector(f(u, v0)); gr = lerp(.105, s.stufe(.19, .20, .22, .25), r / (reihen - 1)); s.feder(c + nn * (.006 + .004 * (k % 2)), d + nn * d.length * .10, nn, gr, lerp(.030, .042, r / reihen) * 11 / n, w, krumm=.012, nv=4)
        if p >= 2: s.cord([Vector(f(i / 24, .035)) + s.ruecken(f, clamp(i / 24, .03, .97), .035)[1] * .014 for i in range(25)], .008, GOLD, w, seg=6)
        if p >= 3:
            for k in range(7): c, nn = s.ruecken(f, lerp(.08, .92, k / 6), .06); d = Vector(f(.5, .2)) - Vector(f(.5, .06)); s.blattklinge(c + nn * .018, d + Vector(((k - 3) * .02, 0, 0)), nn, .15 if p == 3 else .19, .026, w, SILBER, .006, .0024, 7, zier=True); s.edelstein(c + nn * .026, nn, .009, w)
        if p == 4:
            for k in range(6): u = lerp(.10, .90, k / 5); s.cord([(lambda q: q[0] + q[1] * .030)(s.ruecken(f, clamp(u + .02 * sin(i * .8), .03, .97), lerp(.24, .90, i / 16))) for i in range(17)], lambda t: .0030 * (1.1 - .8 * t), LICHT, w, seg=4)
        s.schliessen(f, s.stufe(.022, .030, .034, .040))
    def u_pelz(s):
        p = s.p; L = s.stufe(.80, .98, 1.10, 1.16); f, w = s.flaeche(L, s.stufe(1.0, 1.05, 1.10, 1.14), 9, falten=.8); g = LEDER if p == 1 else s.rand
        s.grid(f, 28, 14, LEDER if p == 1 else STOFF, w, thick=.007, su=1.1, sv=L, rim=None, rim_r=.004)
        def zotte(g_, nu, nv, Lz, saat, dicke=.012):
            rnd = random.Random(saat)
            s.grid(g_, nu, nv, FELL, w, su=.9, sv=.2, edge=lambda u, v: .1)
            for j in range(nv + 1):
                for i in range(nu):
                    u, v = clamp((i + rnd.random()) / nu, .01, .99), clamp((j + rnd.random() * .8) / (nv + 1), 0, .98); q = Vector(g_(u, v)); e = Vector(g_(u, min(1, v + .06))) - Vector(g_(u, max(0, v - .06))); t = Vector(g_(min(1, u + .02), v)) - Vector(g_(max(0, u - .02), v)); n = t.cross(e).normalized(); n = n if n.dot(q - Vector((0, .03, q.z))) > 0 else -n; e = e.normalized(); t = e.cross(n); b = Lz * rnd.uniform(.10, .17); l = Lz * rnd.uniform(.7, 1.25); sw = t * rnd.uniform(-.35, .35) * b; W = w(q)
                    ab = len(s.teil.f); s.teil.add([q - t * b, q + t * b, q + e * l * .5 + n * l * .34 + t * b * .7 + sw, q + e * l * .5 + n * l * .34 - t * b * .7 + sw, q + e * l + n * l * .16 + sw * 2], [[0, 1, 2, 3], [3, 2, 4]], FELL, [(0, 0, .1), (.03, 0, .1), (.03, .04, .1), (0, .04, .1), (.015, .08, .1)], [W] * 5); s.teil.richten(ab, lambda c, n=n: n)
        B = s.stufe(.16, .20, .23, .25); zotte(lambda u, v: (lambda q: q[0] + q[1] * (.010 + .022 * sin(v * pi)))(s.ruecken(f, lerp(.13, .87, u), lerp(.05, B, v))), 38, s.stufe(5, 6, 7, 7), .058, 3) # Kragen
        if p >= 2: zotte(lambda u, v: (lambda q: q[0] + q[1] * (.006 + .012 * sin(v * pi)))(s.ruecken(f, clamp(u, .02, .98), lerp(.90, .985, v))), 34, 2, .055, 5) # Saum
        if p >= 3: # Silberspangen und Ranken unter dem Fell
            for k in range(5): u = lerp(.14, .86, k / 4); c, nn = s.ruecken(f, u, B + .06); d = Vector(f(u, .6)) - Vector(f(u, .4)); s.blattklinge(c + nn * .008, d, nn, .24 if k % 2 == 0 else .17, .030, w, SILBER, .004, .0024, 8, zier=True); s.edelstein(c + nn * .018, nn, .011, w)
        if p == 4:
            for k in range(4): u = lerp(.25, .75, k / 3); s.cord([(lambda q: q[0] + q[1] * .006)(s.ruecken(f, u + .035 * sin(i / 24 * 9 + k), lerp(B + .12, .88, i / 24))) for i in range(25)], lambda t: .0034 * (1.1 - .7 * t), LICHT, w, seg=4)
        s.schliessen(f, s.stufe(.024, .032, .038, .044))

    # ================= Waffen am Leib =================
    def koecher_(s):
        p = s.p; ab = len(s.teil.f); s.koecher()
        w = s.BRUST; o = Vector((.02, s.B['spine_03'].y + .175, s.B['spine_03'].z - .16)); d = Vector((-.36, .02, 1)).normalized(); q = d.cross(Vector((0, 1, 0))).normalized(); n = q.cross(d); P = lambda a, h, r: o + d * h + (q * cos(a) * 1.15 + n * sin(a) * .85) * r
        if p >= 3:
            for k in range(4): a = k * pi / 2 + pi / 4; e = q * cos(a) + n * sin(a); s.blattklinge(P(a, .43, .058), d + e * .35, e, .085 if p == 3 else .12, .018, w, SILBER, .015, .0018, 6, zier=False)
            s.edelstein(P(pi / 2, .26, .062), n, .015, w)
        if p == 4: s.cord([P(i / 30 * 9, i / 30 * .42 + .02, .046 + .014 * i / 30) for i in range(31)], .0028, LICHT, w, seg=4)
    def faeden(s):
        """Der Fadenheilerin Waffe: Spindelreife an beiden Händen, dazwischen leuchtende Fäden um die Finger"""
        p = s.p
        for sd, b in ((1, 'l'), (-1, 'r')):
            h, m = s.B['hand_' + b], s.B['middle_01_' + b]; w = lambda q, b=b: {'hand_' + b: 1}; c = h.lerp(m, .45); ax = Vector((sd, 0, 0)); R = s.stufe(.060, .066, .072, .078)
            K = lambda a, r=R, x=0.: c + ax * x + Vector((0, sin(a) * r * 1.05, cos(a) * r * .82))
            s.cord([K(i / 32 * 2 * pi) for i in range(32)], .0050 if p > 1 else .0042, HOLZ if p == 1 else SILBER, w, True, 6)
            if p >= 2:
                for ph in (0, pi): s.cord([K(i / 48 * 2 * pi, R + .004 * cos(i / 48 * 14 * pi + ph), .006 * sin(i / 48 * 14 * pi + ph)) for i in range(48)], .0017, GOLD, w, True, 4)
            for k in range(s.stufe(1, 2, 3, 5)): # Spindeln stehen vom Reif ab
                a = (0, -.75, .75, -1.45, 1.45)[k]; e = Vector((0, sin(a), cos(a))); o = K(a, R + .006); LL = s.stufe(.085, .095, .11, .135) * (1 if k == 0 else .74)
                s.cord([o + e * LL * t for t in (0, .12, .3, .5, .7, .88, 1)], lambda t: s.stufe(.007, .0075, .008, .0085) * (.35 + 1.0 * sin(clamp(t) * pi) ** 1.5), HOLZ if p == 1 else SILBER, w, seg=7)
                s.cord([o + e * LL * (.30 + .40 * i / 26) + (ax * cos(i * 1.25) + ax.cross(e) * sin(i * 1.25)) * (.0085 + .003 * sin(i / 26 * pi)) for i in range(27)], .0019, LICHT if p > 1 else STOFF2, w, seg=4)
                if p >= 3: s.edelstein(o + e * (LL + .006), ax, .007, w, 1.7)
            for i, f in enumerate(s.FINGER[:4]): # Fäden vom Reif zu den Fingern
                q = s.B[f + '_02_' + b]; t0 = (i - 1.5) * .5; up = Vector((0, 0, .014)); s.cord(bogenlinie(K(t0), (K(t0) + q) / 2 + Vector((0, 0, .018)), q + up, n=5), .0013 + .0002 * p, LICHT if p > 1 else STOFF2, w, seg=4); s.cord([q + Vector((0, cos(a), sin(a))) * .0105 for a in [j / 8 * 2 * pi for j in range(8)]], .0018, s.rand, lambda x, f=f, b=b: {f + '_01_' + b: .5, f + '_02_' + b: .5}, True, 4)
            if p == 4:
                for k in range(5): a = lerp(-1.9, 1.9, k / 4); e = Vector((0, sin(a), cos(a))); s.blattklinge(K(a, R + .004, -sd * .0), e * .7 - ax * 1.0, e, .085, .012, w, GOLD, .014, .0015, 6, zier=False)

    def handreife(s):
        """Der Segelhand Waffe: geteertes Tau um beide Hände, mit jeder Stufe mehr Metall und Wind darin"""
        p = s.p
        for sd, b in ((1, 'l'), (-1, 'r')):
            h, m = s.B['hand_' + b], s.B['middle_01_' + b]; ax = Vector((sd, 0, 0)); wh = lambda q, b=b: {'hand_' + b: 1}; wu = lambda q, b=b, h=h: (lambda t: {'hand_' + b: t, 'lowerarm_' + b: 1 - t})(smooth(-.030, .012, (q.x - h.x) * sd))
            merk = {}
            def K(t, a, ab): # t: 0 Handgelenk, 1 Knöchel
                c = h.lerp(m, t); d = Vector((0, sin(a), cos(a))); k = (round(t, 2), round(a % (2 * pi), 2))
                if k not in merk: q = s.seite[b].ray_cast(c + d * .10, -d)[0]; merk[k] = min(.052, (q - c).length) if q is not None else .026
                return c + d * (merk[k] + ab)
            um = s.stufe(5, 6, 6, 7); N = um * 15; L = [K(lerp(-.42, .92, i / N), i / 15 * 2 * pi, .0095 + .0015 * sin(i * .9)) for i in range(N + 1)]
            for _ in range(2): L = [L[0]] + [Vector((q.x, (a.y + 2 * q.y + c.y) / 4, (a.z + 2 * q.z + c.z) / 4)) for a, q, c in zip(L, L[1:], L[2:])] + [L[-1]]
            s.cord(L, .0074, SEIL, wu, seg=5); s.cord([K(lerp(-.30, .85, t), lerp(-.9, .9, t), .0175) for t in [i / 12 for i in range(13)]], .0070, SEIL, wu, seg=5); s.cord([K(lerp(-.30, .85, t), lerp(.9, -.9, t), .0185) for t in [i / 12 for i in range(13)]], .0070, SEIL, wu, seg=5) # kreuzweise über den Handrücken
            s.wehen(lambda q: clamp((h.z - .03 - q.z) / .10)); e = K(-.42, pi, .010)
            for k, l in enumerate((.13, .09) if p < 3 else (.17, .13, .09)): s.cord(bogenlinie(e, e + Vector((-sd * .02 * k, .012 * (k - 1), -l * .5)), e + Vector((-sd * .034 * k, .020 * (k - 1), -l)), n=4), .0052, SEIL, lambda q, b=b: {'lowerarm_' + b: 1}, seg=5); s.stein(e + Vector((-sd * .034 * k, .020 * (k - 1), -l)), .0095, lambda q, b=b: {'lowerarm_' + b: 1}, SEIL if p == 1 else s.rand)
            s.wehen(None)
            if p >= 2: # Reif am Gelenk und ein Schlagreif über den Knöcheln
                for t, r in ((-.52, .0175), (-.40, .0175)) if p > 2 else ((-.48, .0175),): s.cord([K(t, a, r) for a in [i / 20 * 2 * pi for i in range(20)]], .0052, SILBER, wu, True, 5)
                s.platte(lambda u, v: K(lerp(1.06, .58, v), (u - .5) * 2.5, .0185 + .010 * sin(u * pi) + .007 * sin(v * pi)), 9, 3, wh, SILBER, .09, .03, s.rand, .004, .0026, zier=p >= 3, grat=False, aus=Vector((0, 0, 1)))
                for k in range(4): s.stein(K(.92, lerp(-.80, .80, k / 3), .034), .0098 if p < 4 else .0115, wh, SILBER if p < 3 else KRISTALL)
            if p >= 3: # Blätter, die im Schlag nach hinten stehen wie ein geblähtes Segel
                for k in range(s.stufe(0, 0, 3, 5)): a = (0, -.70, .70, -1.30, 1.30)[k]; e = Vector((0, sin(a), cos(a))); s.blattklinge(K(.10, a, .018), -ax * 1. + e * .52, e, s.stufe(0, 0, .105, .150) * (1 - .10 * k), .0165, wu, SILBER if k % 2 == 0 else GOLD, -.014, .0018, 6, zier=False)
                s.edelstein(K(.30, 0, .030), Vector((0, 0, 1)), s.stufe(0, 0, .0115, .0145), wh)
            if p == 4:
                s.cord([q + (q - h.lerp(m, .3)) * .10 for q in L[8:-8]], .0024, LICHT, wu, seg=4)
                for k in range(3): c = h.lerp(m, .4); s.cord([c + ax * (.02 * (k - 1)) + Vector((0, sin(a), cos(a))) * (.078 + .010 * k) for a in [lerp(-1.1, 1.1, i / 14) + 2.1 * k for i in range(15)]], lambda t: .0004 + .0026 * sin(t * pi), LICHT, wh, seg=4)

    # ================= Beiwerk: das Zeichen der Klasse =================
    # Bleibt sichtbar, auch über voller Rüstung. b_<name>(voll): voll liegt über der Rüstung des eigenen Stils und bleibt vorn,
    # damit der Umhang frei fällt. bs_<name>: Schulterstück, solange keine Schultern angelegt sind. bk_<name>: auf dem Kopf, ohne Helm.
    def aussen(s, voll):
        """Hülle unter dem Beiwerk: aussen(a, z, ab) = Punkt mit Abstand ab, davon die Richtung"""
        alt, p = s.teil, s.p; V, F = list(s.bv), [list(f) for f in s.bf if all(s.dom[i].startswith(('pelvis', 'spine', 'thigh')) for i in f)]; st = GRUND[s.art]['stil']
        for q in ((1, 4) if voll else (0,)):
            for t in ('ruestung', 'guertel') if voll else ('kleid',):
                if voll: s.neu(q); getattr(s, PLAETZE[t][0])(st)
                else: s.neu(); s.g_leib(); s.g_kleid(s.art)
                n = len(V); V += s.teil.v; F += [[i + n for i in f] for f, v in zip(s.teil.f, [0] * len(s.teil.f))]
        s.hu = BVHTree.FromPolygons(V, F); s.hv, s.hf = V, F; s.neu(p); s.teil = alt; merk = {}
        def roh(a, z):
            k = (round(a, 3), round(z, 3))
            if k not in merk: d = Vector((sin(a), -cos(a), 0)); h = s.hu.ray_cast(Vector((0, 0, z)) + d * .42, -d)[0]; merk[k] = h.xy.length if h is not None else .14
            return merk[k]
        def f(a, z, ab=.01):
            d = Vector((sin(a), -cos(a), 0)); r = max(roh(a + x, z + y) for x, y in ((0, 0), (.07, 0), (-.07, 0), (0, .02), (0, -.02))); return d * (r + ab) + Vector((0, 0, z))
        return f
    def bahn(s, x0, b, z0, z1, mat, ab=.010, nu=6, nv=26, seite=-1, rim=0, spitz=.0, wind=.5, rim_r=.0036, zier=False, oben=1.):
        """Stoffbahn, die von z0 bis z1 über alles darunter fällt wie ein Tuch über eine Stuhllehne; oben verschmälert sie am Ansatz"""
        S = []; weite = lambda v: lerp(1, 1.12, v) if oben == 1 else lerp(oben, 1.12, smooth(0, .42, v))
        for i in range(nu + 1):
            y = []
            for j in range(nv + 1):
                z = lerp(z0, z1, j / nv); x = x0 + (i / nu - .5) * 2 * b * min(1, weite(j / nv)); h = [s.hu.ray_cast(Vector((x + dx, seite * .5, z)), Vector((0, -seite, 0)))[0] for dx in (-.012, 0, .012)]; h = [abs(q.y) for q in h if q is not None and q.y * seite > 0]; y.append(max(h) + ab if h else (y[-1] if y else .10))
            for j in range(1, nv + 1): y[j] = max(y[j], y[j - 1] - .30 * (z0 - z1) / nv)
            S.append(y)
        for _ in range(4): S = [[max(S[i][j], (S[max(0, i - 1)][j] + S[min(nu, i + 1)][j] + S[i][max(0, j - 1)] + S[i][min(nv, j + 1)]) / 4) for j in range(nv + 1)] for i in range(nu + 1)]
        s.wehen(lambda q: wind * smooth(s.taille - .08, s.taille - .55, q.z)); fall = lambda i, j: S[i][j] + (.016 if b > .1 else .004) * smooth(s.taille - .10, s.taille - .30, lerp(z0, z1, j / nv)) + .008 * sin(i / nu * 7 + x0 * 40) * smooth(.45, 1, j / nv)
        def f(u, v): i, j = round(u * nu), round(v * nv); return Vector((x0 + (u - .5) * 2 * b * weite(v), seite * fall(i, j), lerp(z0, z1, v) - spitz * (1 - abs(u - .5) * 2) * smooth(.9, 1, v)))
        w = lambda q: s.skirt_w(q) if q.z < s.taille - .02 else s.weights(q, ('spine', 'clavicle')); s.platte(f, nu, nv, w, mat, 2 * b, z0 - z1, s.rand if rim == 0 else rim, .003, rim_r, zier=zier, grat=False, aus=Vector((0, seite, 0))); s.wehen(None); return f, w
    def beiwerk(s, art, voll): s.art = art; s.voll = voll; s.p = 3; g = s.aussen(voll); getattr(s, 'b_' + GRUND[art]['beiwerk'])(g, voll)
    def spangen(s):
        """Mattsilberne Spangen, die das Gewand vorn schließen"""
        w = lambda q: s.weights(q, ('spine', 'clavicle')); baum = s.lagen[-1]
        for k in range(5):
            z = lerp(s.B['neck_01'].z - .075, s.taille + .07, k / 4); h = baum.ray_cast(Vector((0, -.6, z)), Vector((0, 1, 0)))[0]
            if h is None: continue
            for sd in (1, -1): s.blattklinge(h + Vector((sd * .004, -.006, 0)), Vector((sd, .16, .10)), Vector((0, -1, 0)), .058 - .004 * k, .0115, w, SILBER, -.004, .0018, 5, zier=False)
            s.stein(h + Vector((0, -.010, 0)), .0075, w, SILBER)
    # ---- Nachtschuldner: Kette, zweites Buch, Schuldscheine, Kerzenbund
    def b_nacht(s, g, voll):
        z = s.taille - .015; w = s.skirt_w; h = lambda q: s.HUEFT(q) if q.z > s.taille - .05 else s.skirt_w(q)
        for a0, a1, t in ((.10, 1.25, .085), (.45, 1.30, .165), (-.10, -1.15, .10)): s.kette([g(lerp(a0, a1, i / 60), z - t * sin(i / 60 * pi), .012) for i in range(61)], .0215, .0090, .0024, SILBER, h, 6)
        a = .72; d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); o = g(a, z - .20, .030); B, H, T = .052, .150, .017 # das volle Buch vom letzten Jahr
        s.kette([g(a, z, .014).lerp(o + Vector((0, 0, .004)), i / 20) for i in range(21)], .0205, .0085, .0024, SILBER, h, 6); wb = w(o - Vector((0, 0, H * .3))); wf = lambda p: wb; P = lambda x, y, zz: o + q * x + d * y + Vector((0, 0, zz - H))
        for y in (T, -T): s.platte(lambda u, v: P((u - .5) * 2 * B, y, v * H), 4, 6, wf, LEDER, 2 * B, H, GOLD if y > 0 else None, .003, .0028, zier=y > 0, grat=False, aus=d * (1 if y > 0 else -1))
        for x in (1, -1): s.papier([[P(x * B * .94, y, zz * H) for y in (-T, T)] for zz in (.03, .97)], q * x, wf)
        for zz in (.03, .97): s.papier([[P(x * B * .94, y, zz * H) for x in (-1, 1)] for y in (-T, T)], Vector((0, 0, 1 if zz > .5 else -1)), wf)
        for x in (1, -1): s.cord([P(x * B * 1.03, y, .5 * H) for y in (-T * 1.2, T * 1.2)] , .0050, GOLD, wf)
        for a, L, br in ((.30, .24, .024), (-.34, .30, .026), (-.52, .19, .020)) if not voll else ((-.42, .25, .024), (-.62, .19, .020)): # Schuldscheine mit Siegel
            d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); R0 = [g(a, z - .02 - L * j / 7, .016) for j in range(8)]
            for j in range(1, 8): r = max(R0[j].xy.length, R0[j - 1].xy.length - .008); R0[j] = d * r + Vector((0, 0, R0[j].z))
            s.wehen(lambda p: .5 * smooth(z - .03, z - .35, p.z)); s.papier([[R0[j] + q * x * br + d * (.004 * sin(j * 1.3)) for x in (-1, 0, 1)] for j in range(8)], d, w)
            for j in range(1, 6): e = .3 + .5 * ((j * 7) % 5) / 5; ab = len(s.teil.f); m = R0[j].lerp(R0[j + 1], .3) + d * (.0035 + .004 * sin(j * 1.3)); V = [m + q * x * br + Vector((0, 0, y)) for y in (-.0020, .0020) for x in (-.75, e)]; s.teil.add(V, [[0, 1, 3, 2]], DUNKEL, [(.01 * k, 0, .1) for k in range(4)], [w(p) for p in V]); s.teil.richten(ab, lambda p: d)
            s.wehen(None); e = R0[-1] + d * .006 + Vector((0, 0, .022)); s.grid(lambda u, v: e + (q * cos(u * 2 * pi) + Vector((0, 0, sin(u * 2 * pi)))) * (.0145 * (1 - v ** 2) * (1 + .10 * sin(u * 10 * pi))) + d * .006 * v, 10, 3, LEDER, w, closed=True)
        a = -.98; d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); o = g(a, z - .02, .020) # gezogene Kerzen, noch am Docht zusammengebunden
        for x, L, y in ((-.020, .150, 0), (.004, .175, .010), (.026, .140, 0), (-.006, .125, .022)):
            c = o + q * x + d * y - Vector((0, 0, .050)); c = c + d * max(0, (g(a, c.z - L * .7, .012) - c).dot(d)); s.cord([o, c], .0014, SEIL, w); K = [c - Vector((0, 0, L * t)) for t in (0, .06, .5, .94, 1)]
            V = [k_ + (q * cos(b) + d * sin(b)) * r_ for k_, r_ in zip(K, (.003, .0085, .0100, .0108, .006)) for b in [i / 7 * 2 * pi for i in range(8)]]; ab = len(s.teil.f); s.teil.add(V, [[j * 8 + i, j * 8 + i + 1, j * 8 + i + 9, j * 8 + i + 8] for j in range(4) for i in range(7)] + [[32 + i for i in range(7)]], FEDER, [(s.PAPIER[0], s.PAPIER[1] + .0003 * i, .1) for i in range(40)], [w(p) for p in V]); s.teil.richten(ab, lambda p, c=c: Vector((p.x - c.x, p.y - c.y, 0)) + Vector((0, 0, -.01)))
        s.stein(o + d * .006, .016, w, SEIL)
    def bs_nacht(s):
        """Schiffsplanken auf der linken Schulter, darauf drei Kerzen, die schon lange brennen"""
        j = s.B['upperarm_l']; w = lambda q: {'clavicle_l': .8, 'upperarm_l': .2}; r = .088 + .034; O = Vector((j.x - .026, j.y - .012, j.z)); P = lambda k, u, v, h=0.: O + Vector((lerp(-.055, .030, k / 2) + .046 * v + .004 * k, sin((u - .5) * 2.7) * (r + h) * (1 - .05 * k), cos((u - .5) * 2.7) * (r + h) * (1 - .10 * k) - .030 * k * v - .006 * k))
        for k in reversed(range(3)):
            f = lambda u, v, k=k: P(k, u, v, .004 + .005 * (2 - k)); s.grid(f, 10, 2, HOLZ, w, thick=.010, su=.34, sv=.05, edge=lambda u, v: .1)
            for u in (.10, .90): c = P(k, u, .5, .012 + .005 * (2 - k)); s.stein(c, .0055, w, SILBER)
        for u, v, h in ((.50, .55, .062), (.36, .40, .042), (.64, .50, .034)): s.kerze(P(0, u, v, .018), h, .0135, w)
        s.cord([P(1, u / 10, .5, .020) for u in range(11)], .0050, SEIL, w, seg=6)
    # ---- Waldrufer: Pelze, Laub, Federn; auf dem Kopf ein Geweih
    def b_wald(s, g, voll):
        z = s.taille - .005; w = s.skirt_w; rnd = random.Random(4)
        for a0, a1, L, n in ((.78, 1.42, .34, 9), (-.72, -1.40, .27, 9)) if voll else ((.72, 2.95, .34, 20), (-.72, -2.80, .27, 18)): # Pelze an den Hüften
            merk = {}
            def f(u, v, a0=a0, a1=a1, L=L):
                a = lerp(a0, a1, u); zz = z - v * L * (1 - .22 * abs(u - .45)); k = round(u, 3); p = g(a, zz, .008 + .020 * v); merk.setdefault(k, 0); r = max(p.xy.length, merk[k] - .012); merk[k] = r if abs(v * 6 - round(v * 6)) < 1e-6 else merk[k]; d = Vector((sin(a), -cos(a), 0)); return d * r + Vector((0, 0, zz))
            s.wehen(lambda q: .25 * smooth(z, z - .4, q.z)); s.fell(f, n, 6, w, .062, 5, 1); s.wehen(None)
        for i in range(17 if voll else 30): # Laubgirlande am Gürtel
            a = lerp(-1.35, 1.35, i / 16) if voll else i / 30 * 2 * pi; d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); c = g(a, z + .006 * (i % 2) - .008, .014); s.blattklinge(c, q * rnd.uniform(-.5, .5) + Vector((0, 0, -1)) + d * .25, d, rnd.uniform(.060, .085), rnd.uniform(.014, .019), s.HUEFT, STOFF2 if i % 3 else LEDER, .010, .0013, 5, zier=False, rim=None)
        s.cord([g(a, z + .004 + .004 * sin(a * 14), .014) for a in ([lerp(-1.4, 1.4, i / 40) for i in range(41)] if voll else [i / 60 * 2 * pi for i in range(60)])], .0060, HOLZ, s.HUEFT, not voll, 6)
        for a, L in ((.42, .23), (.56, .17), (-.50, .21)): # Federn und Holzperlen an Schnüren
            d = Vector((sin(a), -cos(a), 0)); P = [g(a, z - .02 - L * t, .016) for t in (0, .33, .66, 1)]
            for i in range(1, 4): P[i] = d * max(P[i].xy.length, P[i - 1].xy.length - .01) + Vector((0, 0, P[i].z))
            s.cord(P, .0022, LEDER, w); s.stein(P[1] + d * .002, .0085, w, HOLZ); s.stein(P[2] + d * .002, .0065, w, KRISTALL); [s.feder(P[3] + d * .003 * (k + 1), Vector((.28 * (k - .5), 0, -1)) + d * .05, d, .115 - .02 * k, .017, w, nv=5) for k in (0, 1)]
    def bs_wald(s):
        """Eine Schulter aus gewachsenem Holz: Wurzeln greifen über den Arm, oben treibt es aus"""
        t = s.teil; s.schale(3, HOLZ, 1.02); behalte = [k for k, f in enumerate(t.f) if all(t.v[i].x < 0 for i in f)] # nur rechts
        for n in ('f', 'm', 'uv', 'smooth', 'haut', 'innen'):
            if len(getattr(t, n)) > max(behalte): setattr(t, n, [getattr(t, n)[k] for k in behalte])
        j = s.B['upperarm_r']; w = s.schulter_w('r'); baum = BVHTree.FromPolygons(t.v, t.f); O = Vector((j.x - .01, j.y - .01, j.z - .02))
        def P(a, b, ab=.004): # Punkt auf der Schale: a um den Arm, b nach außen
            d = Vector((-sin(b), sin(a) * cos(b), cos(a) * cos(b))); h = baum.ray_cast(O + d * .4, -d)[0]; return (h if h is not None else O + d * .13) + d * ab, d
        for a0, a1, b0, b1 in ((-1.0, .2, -.25, .85), (.9, .1, -.25, .95), (-.35, -.9, -.2, .6), (.35, 1.1, -.1, .7)): s.cord([P(lerp(a0, a1, i / 12) + .12 * sin(i * .8), lerp(b0, b1, i / 12), .006)[0] for i in range(13)], lambda t: .0075 * (1.1 - .75 * t), HOLZ, w, seg=6) # Wurzeln
        for a, b, L in ((.30, -.05, .13), (-.15, -.10, .17), (-.55, -.02, .12)): # es treibt wieder aus
            c, d = P(a, b, -.004); e = bogenlinie(c, c + d * L * .5 + Vector((0, 0, L * .1)), c + d * L * .7 + Vector((-.02, .01, L * .55)), n=5); s.cord(e, lambda t: .0070 * (1.1 - .85 * t), HOLZ, w, seg=6)
            for i, sd in ((4, 1), (7, -1), (10, 1)): s.blattklinge(e[i], Vector((-.3 + .8 * sd, -.2, .7)), Vector((-.2, -1, .3)), .066, .018, w, STOFF2, .008, .0012, 5, zier=False, rim=None)
    def bk_wald(s):
        hv = [s.bv[i] for i in range(len(s.bv)) if s.dom[i] == 'Head']; z = s.zt - .058; br = [q for q in hv if abs(q.z - z) < .02 and abs(q.x) < .1]; y0, y1 = min(q.y for q in br) - .007, max(q.y for q in br) + .024; cy = (y0 + y1) / 2; umr = s.kopfumriss(z, cy); w = s.KOPF; P = lambda a, dz=0., h=0.: Vector((sin(a) * (umr(a) + h), cy - cos(a) * (umr(a) + h), z + dz + .012 * (1 - cos(a))))
        for ph in (0, 2.1, 4.2): s.cord([P(a, .008 * sin(a * 7 + ph) + .010, .009 + .004 * cos(a * 7 + ph)) for a in [i / 42 * 2 * pi for i in range(42)]], .0046, HOLZ, w, True, 4) # Reif aus Weidenruten
        for sd in (1, -1):
            c = P(sd * .95, .016, .008); L = [Vector((sd * x, y, zz)) + c for x, y, zz in ((0, 0, -.01), (.030, .012, .045), (.092, .050, .105), (.135, .085, .195), (.118, .098, .300), (.070, .088, .375))]; H = bogenlinie(*L, n=6); s.cord(H, lambda t: .0135 * (1.12 - .85 * t ** 1.3) * (1 + .06 * sin(t * 50)), KNOCHEN, w, seg=6)
            for i, d, l in ((4, (.25, -1.0, .75), .095), (11, (.55, -.75, .95), .120), (17, (.60, -.55, .90), .130), (22, (.75, -.10, .75), .105)): e = Vector((sd * d[0], d[1], d[2])).normalized() * l; s.cord(bogenlinie(H[i], H[i] + e * .55 + Vector((0, 0, -.010)), H[i] + e + Vector((0, 0, .022)), n=3), lambda t: .0088 * (1.1 - .88 * t), KNOCHEN, w, seg=5)
            for k in range(6): a = sd * (.55 + .20 * k); s.blattklinge(P(a, .012, .012), Vector((sin(a) * .5 + sd * .2 * (-1) ** k, .55, .42 + .25 * (k % 2))), Vector((sin(a), -cos(a), .4)), .058, .0145, w, STOFF2 if k % 3 else LEDER, .008, .0012, 5, zier=False, rim=None)
            for k, a in enumerate((1.75, 1.95)): s.feder(P(sd * a, -.004, .012), Vector((sd * .20, .35, -1)), Vector((sd, .1, .2)), .135 - .03 * k, .016, lambda q: {'Head': 1}, krumm=.01, nv=5)
        s.edelstein(P(0, .010, .018), Vector((0, -1, .1)), .0105, w, 1.5)
    # ---- Nebelrufer: Lampe, Tau, Glasschwimmer
    def b_nebel(s, g, voll):
        z = s.taille - .010; w = s.skirt_w; h = lambda q: s.HUEFT(q) if q.z > s.taille - .05 else s.skirt_w(q)
        for k in range(1 if voll else 3): s.cord([g(a, z + .012 - .013 * k + .004 * sin(a * 3 + k), .013) for a in ([lerp(-1.4, 1.4, i / 36) for i in range(37)] if voll else [i / 56 * 2 * pi for i in range(56)])], .0068, SEIL, s.HUEFT, not voll, 6) # Tau als Gürtel
        P = [] # und eins quer über die Brust
        x0, z0, x1, z1 = .112 if s.weib else .136, s.B['neck_01'].z - .055, -.118 if s.weib else -.135, z + .02
        for i in range(23):
            t = i / 22; q = Vector((lerp(x0, x1, t), -.6, lerp(z0, z1, t))); y = s.hu.ray_cast(q, Vector((0, 1, 0)))[0]; P.append(Vector((q.x, (y.y if y is not None else -.10) - .012, q.z)))
        def oben(y): h = s.hu.ray_cast(Vector((x0, y, z0 + .30)), Vector((0, 0, -1)))[0]; return Vector((x0, y, (h.z if h is not None else z0) + .011))
        O = [q for q in (oben(y) for y in ((.055, .025, -.005, -.035, -.060) if voll else (.095, .070, .040, .010, -.020, -.045, -.065))) if q.z > z0 - .03]; P = O + [q for q in P if q.z < O[-1].z - .012]
        for _ in range(8): P = [P[0]] + [Vector((b.x, min(b.y, (a.y + c.y) / 2), b.z)) for a, b, c in zip(P, P[1:], P[2:])] + [P[-1]]
        for ph in (0, 2.1, 4.2): s.cord([q + Vector((.0060 * cos(i * 1.1 + ph), .0045 * sin(i * 1.1 + ph), .0060 * cos(i * 1.1 + ph))) for i, q in enumerate(P)], .0062, SEIL, lambda q: s.weights(q, ('spine', 'clavicle')), seg=5)
        if not voll: # hinten zur Schulter hinauf
            R = []
            for i in range(25): t = i / 24; q = Vector((lerp(x1, x0, t), .6, lerp(z1, z0 + .035, t))); y = s.hu.ray_cast(q, Vector((0, -1, 0)))[0]; R.append(Vector((q.x, (y.y if y is not None else .12) + .012, q.z)))
            R.append(P[0]); s.cord(R, .0105, SEIL, lambda q: s.weights(q, ('spine', 'clavicle')), seg=7)
        a = .66; d = Vector((sin(a), -cos(a), 0)); o = g(a, z - .02, .020); u_ = max(0, max((g(a, o.z - t, .055) - o).dot(d) for t in (.10, .16, .22))); o2 = o + d * u_ + Vector((0, 0, -.018)); s.cord(bogenlinie(g(a, z + .01, .010), o + d * u_ * .6 + Vector((0, 0, .012)), o2, n=4), .0050, SILBER, h, seg=6); W = w(o2 - Vector((0, 0, .12))); s.laterne(o2, 1.12, lambda q: W) # die Lampe, an der sie sich zurückfinden
        a = -1.02; d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); o = g(a, z - .015, .024) # aufgeschossenes Tau
        ab = max(0, max((g(a + x, o.z - t, .014) - o).dot(d) for t in (.06, .12, .18, .24) for x in (-.2, 0, .2)))
        for k in range(4 if voll else 5): b = .056 - .004 * abs(k - 2); s.cord([o + d * (ab + .009 * (k - 1)) + q * (sin(t) * b + .004 * k - .008) + Vector((0, 0, -.115 - .006 * k + cos(t) * (.105 + .005 * (k % 2)))) for t in [i / 16 * 1.54 * pi for i in range(16)]], .0070, SEIL, w, True, 6)
        for k in range(4): s.cord([o + d * (ab + .010) + Vector((0, 0, -.050 - .011 * k)) + q * cos(t) * .020 + d * sin(t) * .030 + q * .030 for t in [i / 12 * 2 * pi for i in range(12)]], .0058, SEIL, w, True, 5)
        for a, L in ((-.30, .15), (-.44, .21), (.26, .17)): # Glasschwimmer im Netz
            d = Vector((sin(a), -cos(a), 0)); c0 = g(a, z - .01, .014); c = g(a, z - L, .034); c = d * max(c.xy.length, c0.xy.length) + Vector((0, 0, c.z)); s.cord([c0, c + Vector((0, 0, .024))], .0022, SEIL, w); s.grid(lambda u, v: c + Vector((sin(u * 2 * pi) * sin(v * pi), -cos(u * 2 * pi) * sin(v * pi), -cos(v * pi))) * .021, 9, 6, KRISTALL, w, closed=True)
            for k in range(3): b = k * pi / 3; s.cord([c + (Vector((cos(b), sin(b), 0)) * sin(t) + Vector((0, 0, cos(t)))) * .0225 for t in [i / 11 * 2 * pi for i in range(11)]], .0018, SEIL, w, True, 4)
    # ---- Schwurhüter: Wappenrock, Tau statt Schwertgurt, der warme Stein
    def b_schwur(s, g, voll):
        nk = s.B['neck_01'].z; z = s.taille - .005; w = s.skirt_w; h = lambda q: s.HUEFT(q) if q.z > s.taille - .05 else s.skirt_w(q)
        def zeichen(o, r, W, n=Vector((0, -1, 0))): # der Stein am Strand, darüber das Feuer
            X, Z = Vector((1, 0, 0)), Vector((0, 0, 1)); s.cord([o + (X * sin(a) + Z * cos(a)) * r for a in [i / 32 * 2 * pi for i in range(32)]], r * .055, GOLD, W, True, 4); s.cord([o + (X * sin(a) + Z * cos(a)) * r * .86 for a in [i / 32 * 2 * pi for i in range(32)]], r * .022, GOLD, W, True, 3)
            for x, L, b in ((0, .86, .16), (.24, .62, .13), (-.24, .62, .13), (.46, .40, .10), (-.46, .40, .10)): s.blattklinge(o + X * x * r * .5 - Z * r * .12 + n * .002, X * x * .75 + Z, n, r * L, r * b, W, GOLD, 0, .0014, 5, zier=False)
            s.platte(lambda u, v: o + n * (.004 + .010 * sin(u * pi) * sin(v * pi)) + X * (u - .5) * 1.10 * r * sin(clamp(.12 + v * .80) * pi) ** .5 - Z * r * (.16 + v * .38), 6, 4, W, SILBER, .06, .04, GOLD, .002, .0016, zier=False, grat=False, aus=n)
        if voll: # über der Platte nur eine Stola, damit der Harnisch zu sehen bleibt
            for sd in (1, -1):
                f, W = s.bahn(sd * .098, .031, nk - .035, s.taille - .56, STOFF2, .009, 4, 26, rim=GOLD, spitz=.035, rim_r=.0030); q = Vector(f(.5, .925)); wq = W(q); zeichen(q + Vector((0, -.007, 0)), .024, lambda p: wq); s.cord([Vector(f(u / 4, .965 - 0.)) + Vector((0, -.004, 0)) for u in range(5)], .0028, GOLD, W)
        else:
            f, W = s.bahn(0, .128, nk - .052, .40, STOFF2, .011, 10, 26, rim=STOFF, spitz=.05, rim_r=.0050); q = Vector(f(.5, .20)); wv = W(q); zeichen(q + Vector((0, -.012, 0)), .068, lambda p: wv)
            f, W = s.bahn(0, .128, nk - .024, .40, STOFF2, .011, 10, 26, seite=1, rim=STOFF, spitz=.05, rim_r=.0050); q = Vector(f(.5, .22)); wh = W(q); zeichen(q + Vector((0, .012, 0)), .060, lambda p: wh, Vector((0, 1, 0)))
            for sd in (1, -1): # Schulterstege
                V = [Vector()]
                for i in range(12): # von vorn nach hinten über die Schulter; Strahlen, die daran vorbeigehen, zählen nicht
                    c = s.hu.ray_cast(Vector((sd * .079, lerp(-.075, .125, i / 11), nk + .30)), Vector((0, 0, -1)))[0]
                    if c is not None and c.z > nk - .045: V.append(c + Vector((0, 0, .010)))
                V.append(Vector())
                V[0] = Vector(s.hu.ray_cast(Vector((sd * .079, -.6, nk - .062)), Vector((0, 1, 0)))[0]) + Vector((0, -.012, 0)); V[-1] = Vector(s.hu.ray_cast(Vector((sd * .079, .6, nk - .030)), Vector((0, -1, 0)))[0]) + Vector((0, .012, 0))
                n = len(V) - 1; s.platte(lambda u, v: V[round(v * n)] + Vector(((u - .5) * .098, 0, (.5 - u) * sd * .030 - .010 * (1 - abs(2 * v - 1)))), 4, n, lambda q: s.weights(q, ('spine', 'clavicle')), STOFF2, .06, .30, STOFF, .003, .0040, zier=False, grat=False, aus=Vector((0, 0, 1)))
            F = s.teil; tr = BVHTree.FromPolygons(F.v, F.f); alt = g # der Gürtel liegt auch über dem Wappenrock
            def g(a, zz, ab=.01): p = alt(a, zz, ab); d = Vector((sin(a), -cos(a), 0)); t = tr.ray_cast(Vector((0, 0, zz)) + d * .45, -d)[0]; return d * max(p.xy.length, t.xy.length + ab if t is not None and t.dot(d) > 0 else 0) + Vector((0, 0, zz))
            for k in range(3): s.cord([g(a, z + .014 - .014 * k + .003 * sin(a * 3 + k), .009) for a in [i / 60 * 2 * pi for i in range(60)]], .0074, SEIL, s.HUEFT, True, 6)
            c = g(0, z, .020); [s.cord([c + Vector((cos(t) * .022, -.004 * k, sin(t) * .017)) for t in [i / 12 * 2 * pi for i in range(12)]], .0068, SEIL, s.HUEFT, True, 6) for k in (0, 1)]
            for sd, L in ((1, .20), (-1, .25)): Q = [c + Vector((sd * (.010 + .022 * t), 0, -L * t)) for t in (0, .3, .6, 1)]; Q = [Vector((p.x, min(p.y, g(0, p.z, .014).y), p.z)) for p in Q]; s.cord(Q, .0066, SEIL, w, seg=6); s.stein(Q[-1], .0105, w, SEIL)
        a = .72 if not voll else .80; d = Vector((sin(a), -cos(a), 0)); c0 = g(a, z - .005, .012); c = g(a, z - .125, .046); c = d * max(c.xy.length, c0.xy.length + .02) + Vector((0, 0, c.z)) # ein Stück vom Stein, im Tauwerk getragen
        s.cord([c0, c + Vector((0, 0, .042))], .0052, SEIL, w, seg=6); W = w(c); wf = lambda p: W; s.grid(lambda u, v: c + Vector((sin(u * 2 * pi) * sin(v * pi) * (1 + .10 * sin(u * 9)), -cos(u * 2 * pi) * sin(v * pi) * (1 + .08 * cos(u * 13)), -cos(v * pi) * 1.05)) * .036, 10, 7, KRISTALL, wf, closed=True)
        for k in range(4): b = k * pi / 4; s.cord([c + (Vector((cos(b), sin(b), 0)) * sin(t) + Vector((0, 0, cos(t) * 1.05))) * .040 for t in [i / 16 * 2 * pi for i in range(16)]], .0030, SEIL, wf, True, 4)
        s.cord([c + Vector((cos(t), sin(t), 0)) * .041 for t in [i / 16 * 2 * pi for i in range(16)]], .0030, SEIL, wf, True, 4)
        a = -.86; d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); c = g(a, z - .060, .036); W = s.HUEFT(c); wf = lambda p: W # Verbandsrolle
        s.grid(lambda u, v: c + q * (v - .5) * .110 + (d * cos(u * 2 * pi) + Vector((0, 0, sin(u * 2 * pi)))) * (.030 + .0016 * (int(v * 12) % 2)) * (1 if .02 < v < .98 else .35), 14, 10, STOFF2, wf, closed=True, su=.18, sv=.11)
        for x in (-.030, .030): s.cord([c + q * x + (d * cos(t) + Vector((0, 0, sin(t)))) * .034 for t in [i / 14 * 2 * pi for i in range(14)]], .0042, LEDER, wf, True, 5); s.cord([c + q * x + Vector((0, 0, .032)), g(a, z + .004, .012) + q * x], .0040, LEDER, wf)
    def bs_schwur(s):
        """Schlichte breite Schultern: zwei helle Schalen je Seite"""
        s.p = 2; s.schale(2, SILBER, 1.0); s.p = 3
    # ================= Grundkleid, zweite Welle =================
    def treffer(s, o, d, baeume=None):
        """Äußerster Treffer eines Strahls von o in Richtung d auf Körper und Lagen"""
        r = None
        for b in baeume or [s.all] + s.lagen:
            h = b.ray_cast(o, d)[0]
            if h is not None and (r is None or (h - o).dot(d) < (r - o).dot(d)): r = h
        return r
    def k_binden(s, mat):
        """Gewickelte Bänder um Unterarme und Schienbeine: nichts klappert"""
        for sd, b in ((1, 'l'), (-1, 'r')):
            e, h = s.B['lowerarm_' + b], s.B['hand_' + b]; kn, ft = s.B['calf_' + b], s.B['foot_' + b]
            for A, Z, um, br, gr, wo, T in ((e.lerp(h, .30), e.lerp(h, .97), 5.2, .034, .13, s.weights, None), (kn.lerp(ft, .16), kn.lerp(ft, .84), 5.6, .054, .18, s.weights, [s.seite[b]])):
                ax = (Z - A).normalized(); q = ax.orthogonal().normalized(); r = ax.cross(q); n = int(um * 11)
                def f(u, v):
                    t = v * um * 2 * pi * sd; o = A.lerp(Z, v) + ax * (u - .5) * br; d = q * cos(t) + r * sin(t); p = s.treffer(o + d * gr, -d, T); p = p if p is not None and (p - o).dot(d) > .02 else o + d * .045
                    return p + d * ((.0035 if T is None else .0155) + .0045 * u + .002 * sin(v * 37))
                s.grid(f, 2, n, mat, wo, su=br, sv=um * .28, edge=lambda u, v: .1 if .1 < u < .9 else .0)
    def k_stepp(s, mat):
        """Steppnähte in Rauten auf der zuletzt gelegten Lage"""
        t = s.lagen[-1]; w = lambda q: s.weights(q, ('spine', 'clavicle')); z0, z1 = s.B['neck_01'].z - .035, s.taille + .015
        for sg in (1, -1):
            for k in range(-9, 10):
                P = []
                for i in range(29):
                    z = lerp(z0, z1, i / 28); a = k * .21 + sg * (z0 - z) * 3.1
                    if abs(a) > 1.35: continue
                    d = Vector((sin(a), -cos(a), 0)); h = t.ray_cast(Vector((0, .02, z)) + d * .5, -d)[0]
                    if h is not None and h.xy.length > .05: P.append(h + d * .0010)
                if len(P) > 3: s.cord(P, .0019, mat, w, seg=3)
    def k_wickel(s, mat):
        """Übergeschlagene Brustbahn statt Schnallen, mit einem Band an der Hüfte geknotet"""
        w = lambda q: s.weights(q, ('spine', 'clavicle')); z0, z1 = s.B['neck_01'].z - .052, s.taille - .010; T = [s.lagen[-1]]
        def f(u, v, ab=.006):
            z = lerp(z0, z1, v); x = lerp(lerp(.082, -.100, smooth(-.1, 1, v)), lerp(.118, .162, v), 1 - u) * (-1); q = s.treffer(Vector((x, -.5, z)), Vector((0, 1, 0)), T); return Vector((x, (q.y if q is not None else .02) - ab - .003 * sin(u * pi), z))
        s.platte(f, 9, 14, w, mat, .2, .36, STOFF2, .003, .0040, zier=False, grat=False, aus=Vector((0, -1, 0)))
        c = Vector(f(.96, .93, .016)); [s.stein(c + Vector((x, 0, z)), .011, s.HUEFT, STOFF2) for x, z in ((0, 0), (.012, -.008))]
        for x, L in ((.006, .20), (-.016, .15)): s.wehen(lambda q: .5 * smooth(z1, z1 - .3, q.z)); s.grid(lambda u, v: Vector((c.x + x + (u - .5) * .020 - .02 * v, c.y - .012 - .045 * v, c.z - L * v)), 2, 7, STOFF2, s.skirt_w, thick=.002, su=.04, sv=L); s.wehen(None)
    def k_vorschoss(s, mat, saum, halb):
        """Schoß des Wamses: nur vorn und an den Seiten, dahinter liegt der Mantel"""
        z0 = s.taille + .010; hz = s.B['thigh_l'].z
        def f(u, v):
            a = lerp(-halb, halb, u); z = lerp(z0, saum, v); h, _ = s.radius(s.torso, max(z, hz - .03), a); r = h.xy.length if h is not None else .14; e = 1 / math.sqrt((sin(a) / .19) ** 2 + (cos(a) / .135) ** 2); r = lerp(r, max(r, e), smooth(z0 - .01, hz - .08, z)) + .008 + .050 * v * (1 - .75 * smooth(.45, 1, abs(a) / halb)) + .007 * sin(a * 9) * v * (1 - smooth(.5, .9, abs(a) / halb)); return Vector((sin(a) * r, -cos(a) * r, z))
        s.grid(f, 26, 9, mat, s.skirt_w, su=.8, sv=z0 - saum, rim=LEDER, rim_r=.0036, rim_sides='nab')
    def k_mantel(s, mat, aermel, weit, off, spalt):
        """Offener Mantel: vorn frei, mit umgelegtem Kragen aus Hausstoff"""
        ux = s.B['upperarm_l'].x; nk = s.B['neck_01']; end = lerp(ux, s.B['hand_l'].x, aermel); ex = s.B['lowerarm_l'].x; low = s.taille - .014
        br = lambda z: lerp(spalt, .052, smooth(s.taille, nk.z - .02, z)); ok = lambda i: s.dom[i].startswith(('pelvis', 'spine', 'clavicle', 'upperarm', 'lowerarm', 'hand', 'neck', 'thigh')) and s.bv[i].z > low - .08 and not (s.bv[i].y < .015 and abs(s.bv[i].x) < br(s.bv[i].z))
        def fl(p):
            if weit and abs(p.x) > ex: k = smooth(ex, end, abs(p.x)) ** 1.5; q = Vector((p.x, s.B['lowerarm_l'].y, s.B['lowerarm_l'].z)); d = p - q; d.z *= 1 + weit * k * (1.6 if d.z < 0 else .3); d.y *= 1 + weit * k * .5; return q + d
            return p
        cuts = [(Vector((0, 0, low)), Vector((0, 0, -1))), (Vector((end, 0, 0)), Vector((1, 0, 0))), (Vector((-end, 0, 0)), Vector((-1, 0, 0))), (Vector((0, .03, nk.z - .012)), Vector((0, -.45, 1)).normalized())]; s.skin_layer(ok, off, 7, mat, cuts, flare=fl, rim=LEDER, rim_r=.0034); w = lambda q: s.weights(q, ('spine', 'clavicle', 'neck')); T = [s.all] + s.lagen
        for sd in (1, -1): # Revers: legt sich über die offene Kante, oben breit
            def f(u, v):
                z = lerp(nk.z - .010, s.taille + .020, v); x = br(z) - .012 + u * (.058 * leaf(lerp(.35, .97, v), .30) + .004); q = s.treffer(Vector((sd * x, -.5, z)), Vector((0, 1, 0)), T); return Vector((sd * x, (q.y if q is not None and q.y < .08 else .02) - .009 - .004 * sin(u * pi), z))
            s.platte(f, 4, 15, w, STOFF, .06, .34, LEDER, .003, .0030, zier=False, grat=False, aus=Vector((0, -1, .1)))
        def g(u, v): x = (u - .5) * 2; a = pi + x * 1.75; r = lerp(.070, .112, v ** .8); h = .040 * sin(min(1, v * 1.5) * pi / 2) - .058 * smooth(.35, 1, v); return Vector((sin(a) * r, nk.y - .012 - cos(a) * r, nk.z - .008 + h * (1 - .35 * x * x)))
        s.grid(g, 22, 6, STOFF, lambda p: {'neck_01': .3, 'spine_03': .7}, thick=.004, su=.4, sv=.09, rim=LEDER, rim_r=.0030)
    # ================= Grundkleid, dritte Welle =================
    def k_stulpen(s, mat):
        """Schwere Stulpen gegen die Funken, zum Ellbogen hin offen"""
        for sd, b in ((1, 'l'), (-1, 'r')):
            ring, w, _, _ = s.unterarm(sd, b); s.grid(lambda u, v: ring(lerp(1.0, .02, v), u * 2 * pi, .010 + .034 * v ** 1.6 + .0025 * sin(u * 6 * pi) * v), 16, 6, mat, w, closed=True, su=.3, sv=.2, rim=STOFF2, rim_r=.0045)
            for t in (.80, .45): s.cord([ring(t, a, .016 + .034 * (1 - t) ** 1.6) for a in [i / 16 * 2 * pi for i in range(16)]], .0055, DUNKEL, w, True, 5, .6); s.stein(ring(t, .1, .024 + .034 * (1 - t) ** 1.6), .0085, w, SILBER)
    def k_pluder(s, mat):
        """Weite Hose aus Segeltuch, unter dem Knie gebunden"""
        zt, zu = s.B['thigh_l'].z - .02, s.B['foot_l'].z + .235; s.wehen(lambda q: .12 * sin(clamp((zt - q.z) / (zt - zu)) * pi))
        for sd, b in ((1, 'l'), (-1, 'r')):
            ring = s.bein(b)
            def f(u, v):
                a = u * 2 * pi; z = lerp(zt, zu, v); aus = .30 + .70 * smooth(-.6, .5, sin(a) * sd); q = ring(z, a, .014 + (.058 * sin(clamp(v ** 1.55 * 1.04) * pi) + .010 * sin(a * 7 + v * 3) * sin(v * pi)) * aus); q.x = max(q.x * sd, .004) * sd; return q
            s.grid(f, 26, 13, mat, lambda q, b=b: s.weights(q, ('thigh_' + b, 'calf_' + b, 'pelvis')), closed=True, su=.7, sv=.6)
            for k in range(3): s.cord([ring(zu + .010 + .009 * k, a, .020) for a in [i / 18 * 2 * pi for i in range(18)]], .0050, SEIL, lambda q, b=b: {'calf_' + b: 1}, True, 5)
        s.wehen(None)
    def k_schienen(s, mat):
        """Leichte Beinschienen: ein Lederblatt je Schienbein"""
        for sd, b in ((1, 'l'), (-1, 'r')):
            ring = s.bein(b); w = lambda q, b=b: {'calf_' + b: 1}; z1, z0 = s.B['foot_' + b].z + .055, s.B['foot_' + b].z + .275; s.platte(lambda u, v: ring(lerp(z0, z1, v), (u - .5) * 2.1 * leaf(lerp(.30, .92, v), .35), .026 + .006 * sin(v * pi)), 6, 8, w, mat, .10, .22, STOFF2, .004, .0036, zier=False, aus=Vector((0, -1, 0)))
            for z in (z1 + .035, z1 + .085): s.cord([ring(z, a, .024) for a in [i / 16 * 2 * pi for i in range(16)]], .0040, SEIL, w, True, 4)
    def flicken_(s, baum, P, mat, r=0., w=None, n=3, nn=None):
        """Aufgenähter Flicken um den Punkt (a, z): Größe (b, h), gedreht um r, mit groben Stichen"""
        a0, z0, b, h = P; w = w or (lambda q: s.skirt_w(q) if q.z < s.taille - .02 else s.weights(q, ('spine', 'clavicle')))
        def p(x, y, ab):
            q = Vector((x * cos(r) - y * sin(r), x * sin(r) + y * cos(r))); z = z0 + q.y; a = a0 + q.x / .16; d = Vector((sin(a), -cos(a), 0)); t = baum.ray_cast(Vector((0, .01, z)) + d * .6, -d)[0]; return (t if t is not None else Vector((0, .01, z)) + d * .15) + d * ab
        s.grid(lambda u, v: p((u - .5) * b, (.5 - v) * h, .0045), n, n, mat, w, su=b, sv=h, edge=lambda u, v: .1)
        R = [(-.5 + k / 4, .5) for k in range(4)] + [(.5, .5 - k / 4) for k in range(4)] + [(.5 - k / 4, -.5) for k in range(4)] + [(-.5, -.5 + k / 4) for k in range(4)]
        for x, y in R: s.cord([p(x * b * k, y * h * k, .0065) for k in (.84, 1.14)], .0019, SEIL, w, seg=3)
    def k_flicken(s):
        """Flicken aus zwei Völkern: Leinen und Leder der Goblins, gewebtes Tuch der Elben"""
        T = BVHTree.FromPolygons(s.teil.v, s.teil.f); z = s.taille
        for a, dz, b, h, m, r in ((.62, -.22, .085, .100, LEDER, .15), (-.55, -.38, .100, .080, STOFF2, -.2), (1.35, -.42, .110, .120, SEGEL, .1), (-1.20, -.20, .090, .110, LEDER, -.1), (2.35, -.30, .120, .110, STOFF2, .2), (-2.4, -.45, .110, .130, LEDER, .1), (3.05, -.16, .100, .085, SEGEL, -.15), (-1.9, -.10, .080, .075, STOFF2, .2), (.95, -.60, .080, .070, STOFF2, .35)): s.flicken_(T, (a, z + dz, b, h), m, r)
    # ================= Beiwerk, dritte Welle =================
    def band(s, P, b, mat, rim=None, w=None, dick=.004):
        """Riemen rund um den Rumpf, flach auf der Hülle"""
        n = len(P) - 1; w = w or (lambda q: s.weights(q, ('spine', 'clavicle'))); N, O = [], []
        for i in range(n + 1): t = (P[min(n, i + 1)] - P[max(0, i - 1)]).normalized(); h = s.hu.find_nearest(P[i])[0]; m = (P[i] - h); m = m.normalized() if m.length > 1e-4 else Vector((0, -1, 0)); O.append(m); N.append(t.cross(m).normalized())
        for _ in range(2): N = [N[0]] + [(a + b_ * 2 + c).normalized() for a, b_, c in zip(N, N[1:], N[2:])] + [N[-1]]
        V = [P[i] + N[i] * x * b for i in range(n + 1) for x in (-.5, 0, .5)]; l = [0]
        for a, c in zip(P, P[1:]): l.append(l[-1] + (a - c).length)
        for sg, h in ((1, 0), ): ab = len(s.teil.f); s.teil.add([v + O[i // 3] * (.0015 if i % 3 == 1 else 0) for i, v in enumerate(V)], [[i * 3 + k, i * 3 + k + 1, i * 3 + k + 4, i * 3 + k + 3] for i in range(n) for k in (0, 1)], mat, [(l[i] , x * b, (.5 - abs(x - .5)) * b) for i in range(n + 1) for x in (0, .5, 1)], [w(v) for v in V]); s.teil.richten(ab, lambda q: q - s.hu.find_nearest(q)[0])
        if rim is not None: [s.cord([V[i * 3 + k] for i in range(n + 1)], .0026, rim, w, seg=3) for k in (0, 2)]
        return N
    def rundum(s, x0, z0, x1, z1, ab):
        """Von der Hüfte hinten über die Schulter bei x0 nach vorn zur Hüfte bei x1"""
        V = s.quer(x0, z0, x1, z1, ab); H = []
        for i in range(17): t = i / 16; q = Vector((lerp(x1, x0, t), .6, lerp(z1, z0 + .030, t))); y = s.hu.ray_cast(q, Vector((0, -1, 0)))[0]; H.append(Vector((q.x, (y.y if y is not None else .12) + ab, q.z)))
        for _ in range(4): H = [H[0]] + [Vector((b.x, max(b.y, (a.y + c.y) / 2), b.z)) for a, b, c in zip(H, H[1:], H[2:])] + [H[-1]]
        return H + V
    def stirnband(s, z, h, mat, ab=.010, w=None, neig=.012):
        """Band um den Kopf; gibt P(a, dz, ab) auf dem Haar zurück"""
        hv = [s.bv[i] for i in range(len(s.bv)) if s.dom[i] == 'Head']; br = [q for q in hv if abs(q.z - z) < .02 and abs(q.x) < .1]; cy = (min(q.y for q in br) + max(q.y for q in br)) / 2 + .006; me = s.hair.data; B = [BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [list(q.vertices) for q in me.polygons]), BVHTree.FromPolygons(s.bv, [q for q in s.bf if all(s.dom[i] == 'Head' and abs(s.bv[i].x) < .086 for i in q)])]; n = 40; R = []
        for i in range(n): a = i / n * 2 * pi; d = Vector((sin(a), -cos(a), 0)); H = [b.ray_cast(Vector((0, cy, z + dz + neig * (1 - cos(a)))) + d * .25, -d)[0] for b in B for dz in (-h * .4, 0, h * .4)]; R.append(max([(q.xy - Vector((0, cy))).length for q in H if q is not None] + [.075]))
        for _ in range(4): R = [max(R[i] - .002, (R[i - 1] + 2 * R[i] + R[(i + 1) % n]) / 4) for i in range(n)]
        def P(a, dz=0., x=0.): t = (a / 2 / pi * n) % n; i = int(t) % n; r = lerp(R[i], R[(i + 1) % n], t - int(t)); return Vector((sin(a) * (r + x), cy - cos(a) * (r + x), z + dz + neig * (1 - cos(a))))
        if h: s.grid(lambda u, v: P(u * 2 * pi, (.5 - v) * h, ab * (.35 + .65 * sin(clamp(.1 + v * .8) * pi)) + .0015 * sin(u * 34 + v * 5)), 40, 4, mat, w or s.KOPF, closed=True, su=.6, sv=h)
        return P
    # ---- Breschenschmied: Schurz über halbem Harnisch, Zange, Punzen, Nägel
    def b_bresche(s, g, voll):
        z = s.taille - .012; w = s.skirt_w; h = lambda q: s.HUEFT(q) if q.z > s.taille - .05 else s.skirt_w(q); nk = s.B['neck_01'].z; wb = lambda q: s.weights(q, ('spine', 'clavicle')); X, Z = Vector((1, 0, 0)), Vector((0, 0, 1)); vor = Vector((0, -1, 0)); rim = GOLD if voll else STOFF2
        if not voll: # halber Harnisch aus Torblech, nur die Seite, die in der Bresche stand
            for k in range(3):
                e = 1.75 if k else 1.02; z0, z1 = lerp(nk - .085, z + .030, k / 3) + .012, lerp(nk - .085, z + .030, (k + 1) / 3) - .012; s.platte(lambda u, v: g(lerp(-.22 + .05 * k, e, u), lerp(z0, z1, v) - .010 * cos((u - .5) * 3), .014 + .004 * (2 - k) + .005 * v), 11, 4, wb, SILBER, .30, z0 - z1, SILBER, .004, .0036, zier=False, grat=False)
                for u in (.08, .36, .66, .94): s.stein(g(lerp(-.22 + .05 * k, e, u), z1 + .014 - .010 * cos((u - .5) * 3), .028), .0062, wb, SILBER)
        ab = .034 if not voll else .016; f, W = s.bahn(0, .088 if not voll else .070, nk - .105, z - .010, LEDER, ab, 6, 16, rim=rim, rim_r=.0046); F, W2 = s.bahn(0, .165, z + .008, .43, LEDER, .022 if not voll else .026, 10, 22, rim=rim, rim_r=.0052, spitz=-.02, wind=.25)
        for sd in (1, -1): P = s.quer(sd * .078, nk - .055, sd * .072, nk - .125, ab * .75, 8); s.gurt(P, .024, LEDER, None); q = Vector(f(.5 + sd * .42, .05)); s.cord([q + vor * .006 + (X * cos(a) + Z * sin(a)) * .013 for a in [i / 12 * 2 * pi for i in range(12)]], .0032, s.rand, wb, True, 4)
        for u, v, r in ((.30, .42, .011), (.36, .47, .006), (.72, .60, .013), (.66, .66, .007), (.22, .74, .008), (.55, .82, .010)): c = Vector(F(u, v)) + vor * .003; wc = W2(c); s.grid(lambda x, y: c + (X * sin(x * 2 * pi) + Z * cos(x * 2 * pi)) * r * max(.05, y) * (1 + .22 * sin(x * 14 + u * 9)) + vor * .0008, 9, 2, DUNKEL, lambda q, wc=wc: wc, closed=True) # Brandlöcher
        for k in range(4 if not voll else 3): # Punzen in Schlaufen am Bund
            c = Vector(F(.60 + .085 * k, .075)) + vor * .010; wc = h(c); wf = lambda q, wc=wc: wc; L = .105 - .012 * (k % 2); s.cord([c + Z * .030, c - Z * L * .55, c - Z * L], lambda t: .0075 * (1 - .55 * smooth(.4, 1, t)), SILBER, wf, seg=6); s.cord([c + Z * .026, c + Z * .036], .0098, SILBER, wf, seg=6); s.cord([c + (X * cos(a) * 1.1 - vor * sin(a)) * .0105 - Z * .012 for a in [i / 8 * 2 * pi for i in range(8)]], .0036, LEDER if k % 2 else s.rand, wf, True, 4)
        a = -.86; d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); o = g(a, z - .010, .016); c = g(a, z - .16, .030); c = d * max(c.xy.length, o.xy.length + .010, g(a, z - .28, .02).xy.length) + Vector((0, 0, c.z)); W1 = w(c); wf = lambda p: W1 # die Zange
        s.cord([o, o + d * .012 - Z * .02], .006, LEDER, h); s.cord([o + d * .012 - Z * .028 + (q * cos(t) + Z * sin(t)) * .020 for t in [i / 12 * 2 * pi for i in range(12)]], .0040, s.rand, wf, True, 4)
        for sd in (1, -1): s.cord(bogenlinie(o + d * .014 - Z * .030 + q * sd * .016, c + q * sd * .024 + Z * .055, c - q * sd * .002, c - q * sd * .026 - Z * .045, c - q * sd * .012 - Z * .098, n=4), lambda t: .0066 * (1 + .35 * smooth(.55, .75, t)), SILBER, wf, seg=5)
        s.stein(c + d * .010, .0105, wf, s.rand); a = .98 # Nägel am Ring: aus alten neue gemacht
        d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); o = g(a, z - .012, .014); c = g(a, z - .060, .024); c = d * max(c.xy.length, o.xy.length + .008) + Vector((0, 0, c.z)); W3 = w(c); wg = lambda p: W3; s.cord([o, c + Z * .024], .0030, LEDER, h); s.cord([c + (q * cos(t) + Z * sin(t)) * .026 for t in [i / 14 * 2 * pi for i in range(14)]], .0032, s.rand, wg, True, 4)
        for k in range(5 if not voll else 4): r = q * sin(-.6 + .3 * k) - Z * cos(-.6 + .3 * k); p0 = c + r * .024 + d * (.004 + .003 * (k % 2)); L = .085 + .012 * (k % 3); s.cord([p0, p0 + r * L], lambda t: .0048 * (1 - .85 * t), SILBER, wg, seg=4); s.stein(p0, .0085, wg, SILBER)
        if voll: # das Stück Flusstor, das er trägt: links über der Schulter und als Gitter auf dem Rücken
            t, p0 = s.teil, s.p; s.neu(p0); s.p = 1; s.schale(3, DUNKEL, 1.34, .030, spitz=.05, nu=7, nv=5); s.einseitig(1); s.p = p0; T = BVHTree.FromPolygons(s.teil.v, s.teil.f); j = s.B['upperarm_l']; wl = s.schulter_w('l'); O = Vector((j.x, j.y - .01, j.z - .02))
            for x in (.05, .30, .62):
                for a_ in (-.80, 0, .80):
                    d_ = Vector((x, sin(a_), cos(a_))).normalized(); q_ = T.ray_cast(O + d_ * .5, -d_)[0]
                    if q_ is not None and (q_ - O).length < .32: s.stein(q_, .0125, wl, GOLD)
            for x in (.18, .46): L = [(lambda d_, q_: (q_ if q_ is not None else O + d_ * .2) + d_ * .008)(d_, T.ray_cast(O + d_ * .5, -d_)[0]) for d_ in [Vector((x, sin(a_), cos(a_))).normalized() for a_ in [lerp(-1.05, 1.05, i / 8) for i in range(9)]]]; s.cord(L, .0105, SILBER, wl, seg=5, flat=.6)
            k_ = s.teil; s.teil = t; m = len(t.v); t.v += k_.v; t.w += k_.w; t.we += k_.we; t.f += [[i + m for i in x] for x in k_.f]; [getattr(t, n).extend(getattr(k_, n)) for n in ('m', 'uv', 'smooth', 'haut', 'innen')]
            y = max(s.rucken(x, zz, True, .020).y for x in (-.12, 0, .12) for zz in (nk - .08, nk - .20, nk - .32)); G = lambda x, zz: Vector((x, y + .10 * (nk - .06 - zz), zz))
            for x in (-.13, -.045, .045, .13): s.cord([G(x, nk + .02), G(x, nk - .36)], .0115, DUNKEL, s.BRUST, seg=5); s.blattklinge(G(x, nk + .015), Z, Vector((0, 1, 0)), .060, .017, s.BRUST, DUNKEL, 0, .002, 3, zier=False, rim=None)
            for zz in (nk - .035, nk - .165, nk - .30): s.cord([G(-.165, zz) + Vector((0, .010, 0)), G(.165, zz) + Vector((0, .010, 0))], .0120, DUNKEL, s.BRUST, seg=5, flat=.7); [s.stein(G(x, zz) + Vector((0, .020, 0)), .0120, s.BRUST, GOLD) for x in (-.13, .13)]
    def bs_bresche(s):
        """Links drei genietete Schalen aus dem Eisen des Flusstors, rechts nur Leder"""
        s.p = 1; s.schale(3, SILBER, 1.22, .008); s.einseitig(1); ab = len(s.teil.f); s.schale(1, LEDER, .92); s.einseitig(-1, ab); s.p = 3; j = s.B['upperarm_l']; w = s.schulter_w('l'); T = BVHTree.FromPolygons(s.teil.v, s.teil.f)
        for x in (-.02, .045, .105):
            for a in (-.95, -.45, .05, .55, 1.05):
                d = Vector((.12, sin(a), cos(a))).normalized(); q = T.ray_cast(Vector((j.x + x, j.y - .01, j.z - .02)) + d * .4, -d)[0]
                if q is not None and (q - Vector((j.x + x, j.y, j.z))).length < .2: s.stein(q, .0085, w, SILBER)
        d = Vector((.10, -.45, 1)).normalized(); o = Vector((j.x + .02, j.y - .01, j.z)); L = [] # der Riegel, mit dem das Tor verkeilt war
        for i in range(9): e = Vector((.10, sin(lerp(-1.15, 1.15, i / 8)), cos(lerp(-1.15, 1.15, i / 8)))).normalized(); q = T.ray_cast(o + e * .4, -e)[0]; L.append((q if q is not None else o + e * .15) + e * .006)
        s.cord(L, .0105, HOLZ, w, seg=6)
    def bk_bresche(s):
        P = s.stirnband(s.zt - .072, .030, STOFF2, .006); w = s.KOPF; vor = Vector((0, -1, .1)); c = P(pi, 0, .010); s.stein(c, .014, w, STOFF2); s.wehen(lambda q: .4 * smooth(c.z, c.z - .12, q.z))
        for x, L in ((.018, .11), (-.016, .15)): s.grid(lambda u, v: c + Vector((x * (.5 + 1.4 * v) + (u - .5) * .026, .004 + .018 * v, -L * v)), 2, 5, STOFF2, w, thick=.002, su=.03, sv=L)
        s.wehen(None)
    # ---- Drachenwacht: dunkle Platten mit Glut in den Fugen, ein versengter Saum
    def versengt(s, f, W, n=9, tief=.22, jede=2):
        """Der untere Rand einer Bahn: verkohlt, ausgefranst, an den Zacken glimmt es noch"""
        rnd = random.Random(9); Zk = [rnd.uniform(.0, 1.) for _ in range(n + 1)]
        for sg in (1, ):
            def r(u, v): i = min(n - 1, int(u * n)); z = 1 - tief * (.55 + .45 * lerp(Zk[i], Zk[i + 1], u * n - i)); q = Vector(f(u, lerp(z, 1.0, v))); k = Vector((q.x, q.y, 0)).normalized(); return q + k * .0035 + Vector((0, 0, -.030 * v * Zk[round(u * n)]))
            s.grid(r, n, 3, DUNKEL, W, su=.2, sv=.1, edge=lambda u, v: .1); s.cord([r(i / n, 0) + Vector((0, 0, .001)) for i in range(n + 1)], .0028, LICHT, W, seg=4)
            for i in range(0, n + 1, jede): q = r(i / n, .55); s.stein(q, .0040, W, LICHT)
    def b_drachen(s, g, voll):
        z = s.taille - .012; w = s.skirt_w; nk = s.B['neck_01'].z; wb = lambda q: s.weights(q, ('spine', 'clavicle')); h = lambda q: s.HUEFT(q) if q.z > s.taille - .05 else s.skirt_w(q)
        zz = lambda a, k, t: lerp(nk - .072, z + .030, (k + t) / n) - .030 * cos(a * 1.1) * (.4 + .6 * (k + t) / n)
        n = 5
        for mitte, breit in (((0, 1.30), (pi, 1.15)) if not voll else ((0, .62),)): # breite Bleche rund um den Rumpf, dazwischen Glut
            for k in range(n if not voll else 3):
                br = breit if k or voll else .98 if mitte == 0 else .66 # oben schmaler, sonst legt sich das Blech auf die Arme
                s.platte(lambda u, v: g(mitte + (u - .5) * 2 * br * (1 - .06 * k), zz((u - .5) * 2 * br, k, .06 + .84 * v), .016 + .007 * v), 12 if not voll else 7, 3 if not voll else 2, wb, DUNKEL, .30, .06, LEDER if not voll else GOLD, .004, .0028, zier=False, grat=False)
                s.cord([g(mitte + (i / 16 - .5) * 2 * br * .95, zz((i / 16 - .5) * 2 * br, k, .985), .0125) for i in range(17)], .0042, LICHT, wb, seg=4)
        for sd in (1, -1): # Schoßbleche an den Hüften
            for k in range(3 if not voll else 1):
                a0 = sd * (.62 + .36 * k); L = .235 - .025 * k; s.platte(lambda u, v: g(a0 + (u - .5) * .40 * leaf(lerp(.34, 1, v), .4) * sd, z - .006 - v * L, .016 + .012 * v + .004 * k), 4, 7, w, DUNKEL, .07, L, LEDER if not voll else GOLD, .004, .0028, zier=False); s.cord([g(a0, z - .025 - t * L * .68, .030 + .012 * t) for t in [i / 6 for i in range(7)]], lambda t: .0034 * (1.15 - t), LICHT, w, seg=4)
        if not voll:
            f, W = s.bahn(-.010, .178, nk - .030, .20, STOFF2, .026, 9, 26, seite=1, rim=LEDER, rim_r=.0030, wind=.8, oben=.60); s.versengt(f, W, 11, .20); c = Vector((.0, -.02, 0))
            for sd in (1, -1): q = Vector(f(.5 + sd * .47, .02)); s.cord(bogenlinie(q, *[Vector((sd * .118, y, (lambda t: (t.z if t is not None else nk) + .012)(s.hu.ray_cast(Vector((sd * .118, y, nk + .3)), Vector((0, 0, -1)))[0]))) for y in (.06, .015, -.03)], g(sd * .82, nk - .085, .022), n=3), .0070, LEDER, wb, seg=5); s.edelstein(g(sd * .80, nk - .085, .030), Vector((sd * .6, -1, .1)), .013, wb, 1.2)
        for x, zu in (((-.060, .30),) if not voll else ((-.105, .34),)): f, W = s.bahn(x, .034, z + .004, zu, STOFF2, .018 if voll else .024, 3, 12 if voll else 18, rim=GOLD if voll else LEDER, rim_r=.0026, wind=.8); s.versengt(f, W, 5, .30)
        c = g(0, z + .004, .030); s.edelstein(c, Vector((0, -1, .05)), .020, s.HUEFT, 1.0) # Glut in dunkler Fassung, kein Drachenzeichen
        for k in range(8): a = k * pi / 4 + .39; e = Vector((sin(a), 0, cos(a))); s.blattklinge(c + e * .018 + Vector((0, .004, 0)), e, Vector((0, -1, 0)), .030 if k % 2 else .042, .0075, s.HUEFT, DUNKEL if k % 2 else s.rand, .0, .0014, 4, zier=False, rim=None)
        if voll: # versengter Mantel über beiden Schultern, der Rand glimmt noch
            f, a1 = s.schulterkragen(True, False, .262); wk = s.mantel_w; s.wehen(lambda q: .30 * smooth(.10, .26, abs(q.x))); s.grid(f, 24, 5, DUNKEL, wk, su=1., sv=.22, edge=lambda u, v: .1); s.versengt(f, wk, 15, .22, 4); s.wehen(None)
            for sd in (1, -1):
                for k in range(3): u0 = .5 + sd * (.17 + .13 * k); s.cord([Vector(f(u0 + .012 * sin(i * 1.9 + k), lerp(.18, .80, i / 6))) + Vector((0, 0, .006)) for i in range(7)], lambda t: .0040 * (1.1 - .8 * abs(t - .4)), LICHT, wk, seg=4)
    def bs_drachen(s):
        """Schmale hohe Schulterbleche, nach hinten gestrichen"""
        s.p = 1; s.schale(4, DUNKEL, .92, .004, spitz=.045, nv=7); s.p = 3
        for sd, b in ((1, 'l'), (-1, 'r')):
            j = s.B['upperarm_' + b]; w = s.schulter_w(b); r0 = .072 if s.weib else .088
            for k in range(3): r = r0 + .042 - .008 * k; x = abs(j.x) - .010 + .035 * k + .055; s.cord([Vector((sd * x, j.y - .01 + sin(a) * r, j.z + cos(a) * r - .008)) for a in [lerp(-1.05, 1.05, i / 12) for i in range(13)]], .0040, LICHT, w, seg=4)
    # ---- Segelhand: Gurtwerk, aufgeschossenes Tau, Wimpel
    def b_segel(s, g, voll):
        z = s.taille - .010; w = s.skirt_w; h = lambda q: s.HUEFT(q) if q.z > s.taille - .05 else s.skirt_w(q); nk = s.B['neck_01'].z; wb = lambda q: s.weights(q, ('spine', 'clavicle')); Z = Vector((0, 0, 1)); X = Vector((1, 0, 0)); ab = .010
        if not voll:
            for sd in (1, -1): P = s.rundum(sd * .098, nk - .055, -sd * .130, z + .030, ab + .003 * (sd > 0)); s.band(P, .034, LEDER, STOFF2)
            q0 = s.hu.ray_cast(Vector((0, -.6, lerp(nk - .055, z + .030, .43))), Vector((0, 1, 0)))[0]; m = Vector((0, q0.y - .020, q0.z)) # der Ring, an dem man ihn aus dem Wasser zieht
            s.cord([m + (X * cos(a) + Z * sin(a)) * .030 for a in [i / 18 * 2 * pi for i in range(18)]], .0062, SILBER, s.BRUST, True, 6)
            for a in (.7, 2.44, 3.85, 5.57): e = X * cos(a) + Z * sin(a); s.cord([m + e * .022 + Vector((0, -.004, 0)), m + e * .046 + Vector((0, .004, 0))], .0105, LEDER, s.BRUST, seg=6, flat=.6)
        P = s.quer(-.110, nk - .055, .135, z + .030, .016 if not voll else .012); [s.cord([q + Vector((.0058 * cos(i * 1.15 + ph), .0042 * sin(i * 1.15 + ph), .0058 * cos(i * 1.15 + ph))) for i, q in enumerate(P)], .0060, SEIL, wb, seg=5) for ph in ((0, 2.1, 4.2) if voll else ())]
        a = -1.05; d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); o = g(a, z - .012, .024); u0 = max(0, max((g(a + x, o.z - t, .016) - o).dot(d) for t in (.06, .12, .18) for x in (-.2, 0, .2))) # dreihundert Ellen, der Rest davon
        for k in range(5 if not voll else 4): b = .062 - .004 * abs(k - 2); s.cord([o + d * (u0 + .010 * (k - 1)) + q * (sin(t) * b + .004 * k - .008) + Vector((0, 0, -.092 - .006 * k + cos(t) * (.080 + .005 * (k % 2)))) for t in [i / 22 * 2 * pi for i in range(22)]], .0078, SEIL, w, True, 6)
        for k in range(3): s.cord([o + d * (u0 + .012) + Vector((0, 0, -.034 - .013 * k)) + q * cos(t) * .022 + d * sin(t) * .034 + q * .030 for t in [i / 12 * 2 * pi for i in range(12)]], .0062, SEIL, w, True, 5)
        c = g(.62, z + .002, .020); s.stein(c, .017, s.HUEFT, STOFF); s.wehen(lambda p: .9 * smooth(z - .02, z - .42, p.z)) # Schärpe, seitlich geknotet
        for x, L in ((.0, .40), (.10, .31)):
            R0 = [g(.62 + x, z - L * j / 8, .020 + .006 * (x > 0)) for j in range(9)]
            for j in range(1, 9): r = max(R0[j].xy.length, R0[j - 1].xy.length - .006); R0[j] = Vector((sin(.62 + x), -cos(.62 + x), 0)) * r + Vector((0, 0, R0[j].z))
            t_ = Vector((cos(.62), sin(.62), 0)); s.grid(lambda u, v: R0[round(v * 8)] + t_ * ((u - .5) * lerp(.030, .066, v) + .02 * v) + Vector((sin(.62), -cos(.62), 0)) * .006 * sin(u * 6 + v * 5) + Vector((0, 0, -.030 * v * (1 - abs(u - .5) * 2))), 4, 8, STOFF, w, thick=.0015, su=.06, sv=L)
        for k, (a, L, m) in enumerate(((1.02, .165, STOFF2), (1.24, .215, STOFF), (1.46, .150, STOFF2))): # Signalwimpel, jeder heißt etwas
            d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); o = g(a, z - .012, .016); e = max(0, (g(a, z - .15, .016) - o).dot(d)); s.grid(lambda u, v: o + q * (u - .5) * .090 * (1 - v * .96) + d * (e * v + .012 * sin(v * 5 + k)) - Z * L * v, 3, 6, m, w, thick=.0015, su=.09, sv=L); s.cord([o + q * x * .046 for x in (-1, 0, 1)], .0034, SEIL, h, seg=4); s.stein(o + d * (e * .55 + .010) - Z * L * .36, .0100, w, LEDER if m == STOFF2 else STOFF2)
        s.wehen(None)
    def bs_segel(s):
        """Kein Schulterblech: rechts Tau um den Oberarm, links eine geflochtene Matte, auf der die Rah liegt"""
        for sd, b in ((-1, 'r'), (1, 'l')):
            j, e = s.B['upperarm_' + b], s.B['lowerarm_' + b]; w = s.schulter_w(b); wa = lambda q, b=b: {'upperarm_' + b: 1}
            if sd < 0:
                L = []
                for i in range(76): t = i / 75; x = lerp(.38, .66, t); o = j.lerp(e, x); a = t * 5 * 2 * pi; d = Vector((0, sin(a), cos(a))); q = s.seite[b].ray_cast(o + d * .2, -d)[0]; L.append((q if q is not None and (q - o).length < .10 else o + d * .05) + d * .008)
                s.cord(L, .0078, SEIL, wa, seg=5); s.wehen(lambda q: .7); s.cord(bogenlinie(L[-1], L[-1] + Vector((0, .03, -.05)), L[-1] + Vector((.01, .04, -.15)), n=4), .0060, SEIL, wa, seg=5); s.wehen(None)
            else:
                O = Vector((j.x + .010, j.y - .006, j.z - .030)); B = [s.all]
                for k in range(5):
                    b0 = lerp(.95, -.25, k / 4); R = []
                    for i in range(23):
                        a = lerp(-.95, .95, i / 22); d = Vector((sin(b0), sin(a) * cos(b0), cos(a) * cos(b0))); q = s.all.ray_cast(O + d * .150, -d)[0]
                        if q is not None and (q - O).length < .125: R.append(q + d * (.020 + .006 * (-1) ** (i + k)))
                    if len(R) > 3: s.cord(R, .0098, SEIL, w, seg=5)
    def bk_segel(s):
        P = s.stirnband(s.zt - .066, .024, STOFF, .006); w = s.KOPF; c = P(pi + .5, 0, .012); s.stein(c, .014, w, STOFF); wz = lambda q: {'Head': 1}; s.wehen(lambda q: 1.0 * smooth(0, .25, (q - c).length))
        for x, L in ((.05, .30), (-.03, .22)): s.grid(lambda u, v: c + Vector((-.05 * v + x * v + (u - .5) * .004, .020 + .14 * v, -L * .8 * v + .012 * sin(v * 7 + x * 60))) + Vector((0, 0, 1)) * (u - .5) * lerp(.018, .034, v), 2, 8, STOFF, wz, thick=.0015, su=.03, sv=L)
        s.wehen(None)
    # ---- Grundhorcher: Kragen aus Flicken, Hörrohr, Kupferringe, Rinde
    def b_grund(s, g, voll):
        z = s.taille - .008; w = s.skirt_w; h = lambda q: s.HUEFT(q) if q.z > s.taille - .05 else s.skirt_w(q); Z = Vector((0, 0, 1)); wk = lambda p: s.weights(p, ('spine', 'clavicle', 'upperarm'))
        f, a1 = s.schulterkragen(voll, False, .215 if not voll else .200); n = 14 if not voll else 10; hoch = lambda q: Vector((q.x * .5, (q.y - .03) * .5, .25)).normalized()
        for r, (v0, v1) in enumerate(((.02, .54), (.52, 1.0))):
            for k in range(n):
                m = ((STOFF, LEDER, STOFF2, SEGEL, STOFF, STOFF2, LEDER)[(k * 3 + r * 2) % 7]); hh = .004 * ((k + r) % 2) + .005 * r; s.grid(lambda u, v: (lambda q: q + hoch(q) * hh)(Vector(f((k + lerp(-.02, 1.02, u)) / n, lerp(v0, v1, v)))), 4, 3, m, wk, su=.09, sv=.08, edge=lambda u, v: .1)
                if (k + r) % 2 == 0:
                    for v in (.25, .75): s.cord([(lambda q: q + hoch(q) * .011)(Vector(f((k + x) / n, lerp(v0, v1, v)))) for x in (-.13, .13)], .0020, SEIL, wk, seg=3)
        s.cord([(lambda q: q + hoch(q) * .008)(Vector(f(i / 36, 1.))) for i in range(37)], .0048, SEIL, wk, False, 4); s.wehen(lambda q: .25)
        for i in range(34 if not voll else 12): u = (i + .5) / (34 if not voll else 12); q = Vector(f(u, 1.)); d = (q - Vector(f(u, .85))).normalized(); e = (d * .4 - Z).normalized(); s.cord([q, q + e * .028 + d * .006, q + e * (.058 + .012 * (i % 3))], lambda t: .0040 * (1 - .5 * t), SEIL if i % 3 else STOFF2, wk, seg=3)
        s.wehen(None)
        for u in ((.40, .50, .60) if not voll else (.42, .58)): q = Vector(f(u, .97)); q = q + hoch(q) * .014; s.cord([q + (Vector((cos(t), 0, 0)) + Z * sin(t)) * .013 for t in [i / 12 * 2 * pi for i in range(12)]], .0032, GOLD, wk, True, 4) # Kupferringe
        a = .80; d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); o = g(a, z - .012, .016); c = g(a, z - .060, .030); c = d * max(c.xy.length, o.xy.length + .018, g(a, z - .20, .02).xy.length + .012) + Z * c.z; W1 = w(c - Z * .08); wf = lambda p: W1 # das Hörrohr: ein Ende am Boden, eins am Ohr
        r = (-Z + q * .22).normalized(); m = r.cross(d); s.grid(lambda u, v: c + r * (.205 * v) + (d * cos(u * 2 * pi) + m * sin(u * 2 * pi)) * (.0115 + .030 * v ** 2.6 + .003 * (v < .04)), 12, 8, HOLZ, wf, closed=True, su=.1, sv=.2); s.grid(lambda u, v: c + r * (.205 - .03 * v) + (d * cos(u * 2 * pi) + m * sin(u * 2 * pi)) * .039 * (1 - v * .8), 12, 2, DUNKEL, wf, closed=True)
        for t, x in ((.12, .0140), (.52, .0190), (.98, .0415)): s.cord([c + r * .205 * t + (d * cos(b) + m * sin(b)) * x for b in [i / 14 * 2 * pi for i in range(14)]], .0034, GOLD, wf, True, 4)
        s.cord(bogenlinie(o, c + r * .02 + d * .012, n=3), .0040, LEDER, h); s.cord(bogenlinie(g(a + .35, z - .012, .014), c + r * .10 + d * .016, n=3), .0034, LEDER, h)
        for a, L, art in ((-.42, .15, 0), (-.62, .19, 1), (-.84, .13, 2), (.30, .16, 1))[:4 if not voll else 3]: # Gaben der Goblins: Knöchel, Tonperlen, ein kleiner Napf
            d = Vector((sin(a), -cos(a), 0)); P = [g(a, z - .012 - L * t, .016) for t in (0, .33, .66, 1)]
            for i in range(1, 4): P[i] = d * max(P[i].xy.length, P[i - 1].xy.length - .006) + Z * P[i].z
            s.cord(P, .0024, LEDER, w); s.stein(P[1] + d * .003, .0100, w, STOFF2); s.stein(P[2] + d * .003, .0080, w, GOLD); e = P[3]
            if art == 0: s.cord([e, e - Z * .022, e - Z * .044, e - Z * .058], lambda t: .0075 * (1.2 - .9 * sin(t * pi)), KNOCHEN, w, seg=6)
            elif art == 1: s.cord([e + (Vector((d.y, -d.x, 0)) * cos(t) + Z * sin(t)) * .016 - Z * .014 for t in [i / 12 * 2 * pi for i in range(12)]], .0036, GOLD, w, True, 4); s.stein(e - Z * .014, .0085, w, KRISTALL)
            else: we = w(e); s.grid(lambda u, v: e + Vector((sin(u * 2 * pi), -cos(u * 2 * pi), 0)) * .030 * sin(clamp(.08 + v * .62) * pi) - Z * (.050 - .044 * v), 10, 5, STOFF2, lambda p: we, closed=True, su=.1, sv=.05)
        me = s.body.data; V = [v.co.copy() for v in me.vertices if v.co.z > s.B['Head'].z + .02 and abs(v.co.x) > .076] # Kupfer in beiden Ohren
        for sd in (1, -1):
            for x, r in ((.090, .0085), (.099, .0075), (.108, .0065), (.117, .0055)):
                K = [q for q in V if q.x * sd > 0 and abs(abs(q.x) - x) < .006]
                if K: c = min(K, key=lambda q: q.z); s.cord([c + Vector((0, sin(t), cos(t))) * r for t in [i / 9 * 2 * pi for i in range(9)]], .0017, GOLD, s.KOPF, True, 4)
    def bs_grund(s):
        """Eine Platte aus Rinde auf der linken Schulter, im Riss ist es warm"""
        j = s.B['upperarm_l']; w = s.schulter_w('l'); O = Vector((j.x - .005, j.y - .008, j.z - .02)); rnd = random.Random(8); r0 = .072 if s.weib else .088
        for k in reversed(range(3)):
            Zk = [rnd.uniform(0, 1) for _ in range(13)]
            def f(u, v, ab=0.):
                a = (u - .5) * 2.5 * (1 - .05 * k); i = round(u * 12); x = lerp(-.085, .060 + .012 * Zk[i], v) + .040 * k; r = r0 + .062 - .012 * k + .010 * v + .0045 * sin(u * 41 + k) * (.3 + .7 * v) + ab; return O + Vector((x, sin(a) * r * 1.04, cos(a) * r - .035 * max(0, v - .5) - .020 * k * v))
            s.grid(f, 12, 5, HOLZ, w, thick=.013, su=.13, sv=.30, edge=lambda u, v: .1); ab = len(s.teil.f)
            for u in (.22, .42, .64, .82): s.cord([Vector(f(u + .02 * sin(i * 2 + k), lerp(.05, .92, i / 6), .003)) for i in range(7)], lambda t: .0050 * (1.1 - .5 * t), HOLZ, w, seg=4) # Borke
        s.cord([Vector(f(.52 + .05 * sin(i * 1.7), lerp(.0, .95, i / 9), .004)) for i in range(10)], lambda t: .0050 * sin(clamp(.1 + t * .85) * pi), LICHT, w, seg=4)
        for u, v in ((.16, .15), (.30, .30), (.74, .20), (.86, .45), (.60, .10)): # Moos und zwei kleine Pilze
            q = Vector(f(u, v, .006)); n = (q - O).normalized(); [s.blattklinge(q, (n * .8 + Vector((cos(b), sin(b), .2)) * .7), n, .022, .0085, w, STOFF, .004, .0008, 3, zier=False, rim=None) for b in (0, 2.1, 4.2)]
        for u, v, x in ((.36, .12, 1.), (.41, .22, .72)): q = Vector(f(u, v, .0)); n = (q - O).normalized(); s.cord([q, q + n * .026 * x], .0045 * x, KNOCHEN, w, seg=5); s.grid(lambda a, b: q + n * (.024 + .016 * sin(b * pi / 2)) * x + (n.orthogonal().normalized() * cos(a * 2 * pi) + n.cross(n.orthogonal().normalized()) * sin(a * 2 * pi)) * .017 * x * cos(b * pi / 2), 9, 4, LEDER, w, closed=True)
    def bk_grund(s):
        P = s.stirnband(s.zt - .064, 0, STOFF2); w = s.KOPF; s.cord([P(i / 28 * 2 * pi, .003 * sin(i * 1.3), .004) for i in range(28)], .0042, LEDER, w, True, 4)
        for k in range(7): a = (k - 3) * .20; s.stein(P(a, -.008 - .005 * (3 - abs(k - 3)) / 3, .008), .0072 if k != 3 else .0105, w, KRISTALL if k == 3 else GOLD if k % 2 else STOFF2)
        for a in (1.35, -1.30, -1.55): p = P(a, -.006, .010); s.cord([p + Vector((.004 * sin(i), 0, -.016 * i)) for i in range(6)], .0018, LEDER, w, seg=3); s.stein(p + Vector((0, 0, -.050)), .0080, w, STOFF2); s.stein(p + Vector((0, 0, -.084)), .0090, w, KNOCHEN)
    # ================= Beiwerk, zweite Welle =================
    def schulterkragen(s, voll, ueber, r1, tief=1.):
        """Fläche f(u, v), die sich als Ring um den Hals bis über die Schultern legt; ueber: auch über das eigene Schulterstück"""
        nk = s.B['neck_01']; B = [s.hu]; alt, p0 = s.teil, s.p; s.neu(p0)
        if voll: s.p = 1; s.schultern(GRUND[s.art]['stil']); s.p = p0
        elif ueber: s.p = 2; getattr(s, 'bs_' + GRUND[s.art]['beiwerk'])(); s.p = p0
        S = s.teil; S.f and B.append(BVHTree.FromPolygons(S.v, S.f)); s.neu(p0); s.teil = alt; B.append(BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(not s.dom[i].startswith(('Head', 'neck')) for i in f)])); merk = {}
        def oben(x, y):
            k = (round(x, 3), round(y, 3))
            if k not in merk: H = [b.ray_cast(Vector((x, y, nk.z + .16)), Vector((0, 0, -1)))[0] for b in B]; merk[k] = max([q.z for q in H if q is not None] or [0])
            return merk[k]
        a1 = 2.05 if voll else pi
        def roh(u, v): # Ring um den Hals bis auf die Schultern, vorn spitz
            a = lerp(-a1, a1, u); r = lerp(.064, r1, v); x, y = sin(a) * r * 1.30, nk.y - .012 - cos(a) * r * .74; zz = max(oben(x, y), nk.z - .012 - max(0, r - .10) * (.75 + 1.2 * max(0, cos(a)) ** 2)); return Vector((x, y - (.020 * max(0, cos(a)) * v), zz + .020 * (1 - v * .5) + .024 * sin(v * pi) - .030 * (1 - smooth(0, .22, v))))
        G = [[roh(i / 40, j / 8) for i in range(41)] for j in range(9)]; Z0 = [[q.z for q in r] for r in G]
        for _ in range(7):
            for r in range(1, 9): z_ = [G[r][i].z for i in range(41)]; o_ = [q.z for q in G[r - 1]]; u_ = [q.z for q in G[min(8, r + 1)]]; [setattr(G[r][i], 'z', max(Z0[r][i] - .016, (2 * z_[i] + z_[i - 1 if i or not voll else 0] + z_[(i + 1) % 41 if not voll else min(40, i + 1)] + o_[i] + u_[i]) / 6)) for i in range(41)] # der Stoff überspannt die Kanten der Schultern
        def f(u, v): x, y = clamp(u) * 40, clamp(v) * 8; i, j = min(39, int(x)), min(7, int(y)); return G[j][i].lerp(G[j][i + 1], x - i).lerp(G[j + 1][i].lerp(G[j + 1][i + 1], x - i), y - j)
        return f, a1
    def quer(s, x0, z0, x1, z1, ab, n=30, ueber=True):
        """Linie quer über die Brust, auf Wunsch vorn über die Schulter begonnen"""
        P = []
        for i in range(n + 1): t = i / n; q = Vector((lerp(x0, x1, t), -.6, lerp(z0, z1, t))); y = s.hu.ray_cast(q, Vector((0, 1, 0)))[0]; P.append(Vector((q.x, (y.y if y is not None else -.10) - ab, q.z)))
        if ueber:
            O = []
            for y in ((.050, .022, -.005, -.032, -.056) if s.voll else (.090, .065, .040, .012, -.016, -.042, -.062)):
                h = s.hu.ray_cast(Vector((x0, y, z0 + .30)), Vector((0, 0, -1)))[0]
                if h is not None and h.z > z0 - .03: O.append(Vector((x0, y, h.z + ab)))
            P = O + [q for q in P if not O or q.z < O[-1].z - .012]
        for _ in range(8): P = [P[0]] + [Vector((b.x, min(b.y, (a.y + c.y) / 2), b.z)) for a, b, c in zip(P, P[1:], P[2:])] + [P[-1]]
        return P
    def gurt(s, P, b, mat, rim=None, w=None, dick=.004):
        """Flacher Riemen entlang P, vorn aufliegend"""
        n = len(P) - 1; w = w or (lambda q: s.weights(q, ('spine', 'clavicle'))); N = []
        for i in range(n + 1): t = (P[min(n, i + 1)] - P[max(0, i - 1)]).normalized(); q = P[i]; m = Vector((q.x * .4, -1 if q.y < 0 else .2, .25 + (2.5 if abs(q.y) < .05 and i < 8 else 0))); N.append(t.cross(m).normalized())
        s.platte(lambda u, v: P[round(v * n)] + N[round(v * n)] * (u - .5) * b, 2, n, w, mat, b, sum((a - c).length for a, c in zip(P, P[1:])), rim, dick, .0024, zier=False, grat=False, aus=Vector((0, -1, .4))); return N
    def einseitig(s, sd, ab=0):
        """Nur die Hälfte auf Seite sd behalten"""
        t = s.teil; K = [k for k, f in enumerate(t.f) if k < ab or all(t.v[i].x * sd > 0 for i in f)]
        L = {n: getattr(t, n) for n in ('f', 'm', 'uv', 'smooth', 'haut', 'innen')}; m = len(t.f)
        for n, x in L.items():
            if len(x) >= m: setattr(t, n, [x[k] for k in K])
    def pelz(s, f, nu, nv, L, w, saat=3, dicht=1, ab_=0.):
        """Fell auf einer Fläche: Grund und spitze Strähnen, die dem Fall folgen"""
        rnd = random.Random(saat); s.grid(f, nu, nv, FELL, w, su=.9, sv=.2, edge=lambda u, v: .1)
        for j in range((nv + 1) * dicht):
            for i in range(nu * dicht):
                u, v = clamp((i + rnd.random()) / nu / dicht, .01, .99), lerp(ab_, 1, clamp((j + rnd.random() * .8) / (nv + 1) / dicht, 0, .98)); q = Vector(f(u, v)); e = Vector(f(u, min(1, v + .06))) - Vector(f(u, max(0, v - .06))); t = Vector(f(min(1, u + .02), v)) - Vector(f(max(0, u - .02), v)); n = t.cross(e)
                if n.length < 1e-9: continue
                n = n.normalized(); l0, m, _, _ = s.all.find_nearest(q); n = n if n.dot(m) > 0 else -n; e = e.normalized(); t = e.cross(n); b = L * rnd.uniform(.12, .19); l = L * rnd.uniform(.7, 1.25); sw = t * rnd.uniform(-.4, .4) * b * 2; W = w(q)
                ab = len(s.teil.f); s.teil.add([q - t * b, q + t * b, q + e * l * .5 + n * l * .22 + t * b * .8 + sw * .5, q + e * l * .5 + n * l * .22 - t * b * .8 + sw * .5, q + e * l + n * l * .06 + sw], [[0, 1, 2, 3], [3, 2, 4]], FELL, [(0, 0, .1), (.03, 0, .1), (.03, .04, .1), (0, .04, .1), (.015, .08, .1)], [W] * 5); s.teil.richten(ab, lambda c, n=n: n)
    # ---- Türschatten: Laken als Tuch, Wurfmesser, Spule mit Draht und Glöckchen, die Decke für die Schwelle
    def schal(s, w, r0=.092, z0=0., lagen=3):
        nk = s.B['neck_01']; rnd = random.Random(2)
        for k in range(lagen):
            kipp, ph = (.016, -.012, .006)[k], (0, 2.2, 4.1)[k]; R = r0 + .010 * (1, 0, .5)[k]; zz = nk.z + z0 + (-.012, .014, .036)[k]
            def f(u, v):
                a = u * 2 * pi; c = v * 2 * pi; d = Vector((sin(a), -cos(a), 0)); r = R + .012 * max(0, cos(a)) + .004 * sin(a * 3 + ph); h = .021 + .004 * sin(a * 2 + ph); fa = 1 + .10 * sin(c * 3 + a * 2 + ph); return Vector((0, nk.y - .012, zz + kipp * sin(a + ph) - .016 * max(0, cos(a)))) + d * (r + sin(c) * .015 * fa) + Vector((0, 0, cos(c) * h * fa))
            s.grid(f, 26, 7, STOFF2, w, closed=True, su=.8, sv=.12, edge=lambda u, v: .1)
    def b_tuer(s, g, voll):
        z = s.taille - .012; w = s.skirt_w; h = lambda q: s.HUEFT(q) if q.z > s.taille - .05 else s.skirt_w(q); wb = lambda q: s.weights(q, ('spine', 'clavicle')); nk = s.B['neck_01']
        s.schal(lambda p: {'neck_01': .5, 'spine_03': .5}, .094 if not voll else .098, .004 if not voll else .012)
        s.wehen(lambda q: .30 * smooth(nk.z - .05, nk.z - .32, q.z)) # ein Ende hängt vorn, ausgefranst
        def e(u, v): x = .060 + (u - .5) * lerp(.050, .070, v) + .014 * v; zz = nk.z - .012 - v * .215; q = s.hu.ray_cast(Vector((x, -.6, min(zz, nk.z - .06))), Vector((0, 1, 0)))[0]; return Vector((x, min(-.066 if v < .2 else 9, (q.y if q is not None else -.1) - .018 - .005 * sin(u * 9 + v * 3)), zz - (.016 * (round(u * 6) % 2) if v > .98 else 0)))
        s.grid(e, 6, 10, STOFF2, wb, thick=.002, su=.07, sv=.27); s.wehen(None)
        P = s.quer(-.132, nk.z - .060, .140, z + .045, .014); N = s.gurt(P, .042, LEDER, STOFF2); k0 = [i for i, q in enumerate(P) if q.z < nk.z - .115]; W = wb # Messer im Gurt, griffbereit
        for j in range(5 if not voll else 4):
            i = k0[int(lerp(.06, .80, j / (4 if not voll else 3)) * (len(k0) - 1))]; c = P[i]; d = (N[i] if N[i].z > 0 else -N[i]); d = (d * .9 + Vector((-.25, 0, .25))).normalized(); vor = Vector((0, -1, .05)); wq = W(c); wf = lambda q, wq=wq: wq; c = c + Vector((0, -.011, 0))
            s.blattklinge(c + d * .010, -d, vor, .085, .0095, wf, SILBER, 0, .0014, 5, zier=False, rim=None); s.cord([c + d * .012, c + d * .058], lambda t: .0050 * (1 - .2 * sin(t * pi)), LEDER, wf, seg=5); s.cord([c + d * .058 + (d * cos(a) + d.cross(vor) * sin(a)) * .0065 for a in [i / 8 * 2 * pi for i in range(8)]], .0018, s.rand, wf, True, 4); s.gurt([c + d.cross(vor) * x - vor * -.0045 for x in (-.015, 0, .015)], .016, STOFF2, None, wf, .002)
        a = .86; d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); o = g(a, z - .012, .012); c = g(a, z - .085, .034); c = d * max(c.xy.length, o.xy.length + .018) + Vector((0, 0, c.z)); W1 = w(c); wf = lambda p: W1 # Drahtspule
        s.cord([o, c + Vector((0, 0, .030))], .0030, LEDER, h); dreh = lambda x, r: [c + q * x + (d * cos(t) + Vector((0, 0, sin(t)))) * r for t in [i / 14 * 2 * pi for i in range(14)]]
        for x in (-.024, .024): s.grid(lambda u, v: c + q * (x + (.0035 if x > 0 else -.0035) * (1 if v > .45 else -1)) + (d * cos(u * 2 * pi) + Vector((0, 0, sin(u * 2 * pi)))) * (.031 if .2 < v < .9 else .004), 14, 4, HOLZ, wf, closed=True, su=.2, sv=.06)
        for i in range(6): s.cord(dreh(lerp(-.018, .018, i / 5), .0215 - .001 * (i % 2)), .0036, s.rand, wf, True, 4)
        E = c + q * .010 - d * -.020 + Vector((0, 0, -.012)); s.cord(bogenlinie(E, E + Vector((0, 0, -.05)) + d * .010, E + Vector((0, 0, -.092)) + d * .006, n=3), .0014, s.rand, wf); G0 = E + Vector((0, 0, -.092)) + d * .006 # das Glöckchen, das einmal klingelt
        s.grid(lambda u, v: G0 + Vector((sin(u * 2 * pi), -cos(u * 2 * pi), 0)) * (.003 + .0125 * smooth(0, .5, v) + .004 * smooth(.7, 1, v)) + Vector((0, 0, -.026 * v)), 10, 5, GOLD, wf, closed=True); s.stein(G0 + Vector((0, 0, -.027)), .0045, wf, GOLD)
        a = -.80; d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); o = g(a, z - .012, .014); c = g(a, z - .062, .024); c = d * max(c.xy.length, o.xy.length + .006) + Vector((0, 0, c.z)); W2 = w(c); wf = lambda p: W2; s.cord([o, c + Vector((0, 0, .024))], .0028, LEDER, h) # Schlüssel zu allen Zimmern
        s.cord([c + (q * cos(t) + Vector((0, 0, sin(t)))) * .024 for t in [i / 16 * 2 * pi for i in range(16)]], .0028, s.rand, wf, True, 4)
        for k, (b, L) in enumerate(((-.35, .080), (.05, .100), (.42, .072))):
            r = (q * sin(b) + Vector((0, 0, -cos(b)))); p0 = c + r * .024 + d * .004 * k; s.cord([p0, p0 + r * L], .0030, SILBER, wf, seg=4); m = r.cross(d); s.cord([p0 + r * .010 + (r * cos(t) + m * sin(t)) * .0095 for t in [i / 8 * 2 * pi for i in range(8)]], .0022, SILBER, wf, True, 4)
            for x in (.74, .90): s.cord([p0 + r * L * x, p0 + r * L * x + m * .014], .0026, SILBER, wf, seg=4)
        if not voll: # die Decke, auf der er vor der Tür liegt
            zc = s.taille - .055; y = max(s.hu.ray_cast(Vector((x, .7, zc + dz)), Vector((0, -1, 0)))[0].y for x in (-.08, 0, .08) for dz in (-.05, 0, .05)) + .052; WD = s.HUEFT(Vector()); wf = lambda p: WD; R = .056
            s.grid(lambda u, v: Vector(((v - .5) * .40, y - .010 * (abs(v - .5) * 2) ** 2, zc)) + Vector((0, cos(u * 2 * pi), sin(u * 2 * pi))) * (R * (1 + .05 * sin(v * 23) + .05 * sin(u * 6 * pi + v * 5)) if .015 < v < .985 else R * .72), 18, 14, STOFF2, wf, closed=True, su=.35, sv=.4, edge=lambda u, v: .1)
            for sd in (1, -1): s.cord([Vector((sd * (.2015), y - .010, zc)) + Vector((0, cos(t), sin(t))) * R * (.80 - t * .055) for t in [i * .55 for i in range(23)]], .0042, STOFF2, wf, seg=4); s.cord([Vector((sd * .105, y - .004, zc)) + Vector((0, cos(t), sin(t))) * R * 1.10 for t in [i / 16 * 2 * pi for i in range(16)]], .0062, LEDER, wf, True, 5); s.cord([Vector((sd * .105, y + .01, zc + R * 1.08)), Vector((sd * .112, y - .075, s.taille + .020))], .0055, LEDER, wf, seg=5)
    def bs_tuer(s):
        """Drei weiche Lederblätter auf der linken Schulter, die Seite, die zuerst durch die Tür geht"""
        s.p = 1; s.schale(3, LEDER, .98); s.p = 3; s.einseitig(1)
    def bk_tuer(s):
        """Das Tuch über dem Haar: Fransen vorn, die Ohren frei, hinten geknotet"""
        w = s.KOPF; nk = s.B['neck_01']
        rand = lambda a: (lambda x: .36 - .04 * math.exp(-(x * 1.5) ** 2) + .02 * smooth(.7, 1.3, x) - .16 * smooth(1.35, 1.75, x) - .66 * smooth(1.9, 2.6, x))(abs((a + pi) % (2 * pi) - pi)); C = Vector((0, s.cy, s.zb - .012)); nu, nv = 36, 10
        me = s.hair.data; B = [BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [list(q.vertices) for q in me.polygons]), BVHTree.FromPolygons(s.bv, [q for q in s.bf if all(s.dom[i] == 'Head' and abs(s.bv[i].x) < .086 for i in q)])]
        ri = lambda a, e: Vector((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); R = [[max([(h - C).length for b in B for h in [b.ray_cast(C + ri(a, e) * .22, -ri(a, e))[0]] if h is not None] or [.09]) for i in range(nu) for a in [i / nu * 2 * pi] for e in [lerp(rand(a), pi / 2, j / nv)]] for j in range(nv + 1)] # liegt auf dem Haar, zwischen den Strähnen gespannt
        for _ in range(3): R = [[max(R[j][i], (R[j][i - 1] + R[j][(i + 1) % nu] + R[max(0, j - 1)][i] + R[min(nv, j + 1)][i]) / 4) for i in range(nu)] for j in range(nv + 1)]
        for _ in range(2): R = [[(2 * R[j][i] + R[j][i - 1] + R[j][(i + 1) % nu] + R[max(0, j - 1)][i] + R[min(nv, j + 1)][i]) / 6 for i in range(nu)] for j in range(nv + 1)]
        def P(a, e, h=0.):
            v = clamp((e - rand(a)) / (pi / 2 - rand(a))) * nv; x = (a / 2 / pi * nu) % nu; i, j = int(x) % nu, min(nv - 1, int(v)); x -= int(x); v -= j; r = lerp(lerp(R[j][i], R[j][(i + 1) % nu], x), lerp(R[j + 1][i], R[j + 1][(i + 1) % nu], x), v); return C + ri(a, e) * (r + .0045 + h)
        falte = lambda a, v: .0034 * (1 + sin(a * 6 + 4 * v + 1.3 * sin(a * 2))) * sin(min(1, v * 1.2) * pi) + .0020 * sin(a * 13 + v * 7) * (1 - v)
        s.grid(lambda u, v: P(u * 2 * pi, lerp(rand(u * 2 * pi), pi / 2, v), falte(u * 2 * pi, v)), nu, nv, STOFF2, w, closed=True, su=.75, sv=.22, edge=lambda u, v: .1)
        for k, (dz, r) in enumerate(((.012, .0042), (.050, .0038), (.090, .0032))): s.cord([P(a, rand(a) + dz + .016 * sin(a * 2 + k * 2), .0018 + .0016 * sin(a * 5 + k)) for a in [i / 44 * 2 * pi for i in range(44)]], r, STOFF2, w, True, 5) # Falten am umgeschlagenen Saum
        c = P(pi, -.24, .010); s.stein(c, .017, w, STOFF2); s.stein(c + Vector((.012, .004, -.012)), .013, w, STOFF2); s.wehen(lambda q: .55 * smooth(c.z, c.z - .20, q.z)); wz = lambda q: (lambda t: {'Head': 1 - t, 'spine_03': t})(.6 * smooth(c.z - .03, c.z - .16, q.z))
        for x, L in ((.022, .19), (-.026, .24)): s.grid(lambda u, v: c + Vector((x * (.4 + 1.5 * v) + (u - .5) * lerp(.018, .052, v), .004 + .040 * smooth(0, .4, v) + .006 * sin(v * 8 + u * 3), -L * v)), 4, 8, STOFF2, wz, thick=.002, su=.05, sv=L)
        s.wehen(None)
    # ---- Winteraxt: Pelzkragen über allem, Spaltkeile, Handbeil, Zuggeschirr
    def b_winter(s, g, voll):
        z = s.taille - .008; w = s.skirt_w; h = lambda q: s.HUEFT(q) if q.z > s.taille - .05 else s.skirt_w(q); nk = s.B['neck_01']; wk = lambda p: s.weights(p, ('spine', 'clavicle', 'upperarm'))
        f, a1 = s.schulterkragen(voll, True, .205 if not voll else .190)
        s.pelz(f, 24 if voll else 34, 3 if voll else 5, .072, wk, 7, ab_=.20); c = Vector(f(.5, .92)) + Vector((0, -.022, -.004)) # vorn mit einer Eisenklammer gehalten
        for sd in (1, -1): s.blattklinge(c + Vector((sd * .004, 0, 0)), Vector((sd, 0, .32)), Vector((0, -1, .3)), .075, .015, s.BRUST, SILBER, .004, .0020, 5, zier=False)
        s.edelstein(c + Vector((0, -.008, 0)), Vector((0, -1, .2)), .015, s.BRUST, 1.2)
        for a, L, br in ((.60, .150, .021), (.80, .165, .023), (1.0, .140, .020))[:2 if voll else 3]: # Spaltkeile aus Esche, die Schneide aus Eisen
            d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); o = g(a, z - .010, .012); c = g(a, z - .055, .022); c = d * max(c.xy.length, o.xy.length + .008, g(a, z - .055 - L, .010).xy.length - .015) + Vector((0, 0, c.z)); s.cord([o, c + d * .014], .0030, LEDER, h); K = lambda x, y, t: c + q * x * br * (1 - .15 * t) + d * y * .017 * (1 - t) ** .8 + Vector((0, 0, -L * t))
            for t0, t1, m in ((0, .56, HOLZ), (.54, 1, SILBER)): s.grid(lambda u, v: K((-1, 1, 1, -1)[int(u * 4) % 4], (1, 1, -1, -1)[int(u * 4) % 4], lerp(t0, t1, v)) + d * .001 * (m == SILBER), 4, 2, m, w, closed=True, su=.09, sv=L * .5)
            ab = len(s.teil.f); V = [K(x, y, 0) for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; s.teil.add(V, [[0, 1, 2, 3]], HOLZ, [(0, 0, .1), (.03, 0, .1), (.03, .03, .1), (0, .03, .1)], [w(p) for p in V]); s.teil.richten(ab, lambda p: Vector((0, 0, 1)))
            s.cord([K(x, y, .10) + d * .0015 * y for x, y in ((-1.06, 1.1), (1.06, 1.1), (1.06, -1.1), (-1.06, -1.1))], .0030, LEDER, w, True, 4)
        a = -.86; d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); o = g(a, z - .004, .018); u0 = max(0, max((g(a, o.z - t, .020) - o).dot(d) for t in (.10, .20, .30))); W = w(o - Vector((0, 0, .12))); wf = lambda p: W; r = (Vector((0, 0, -1)) + q * .10 + d * (u0 / .30)).normalized(); o += d * .004 # Handbeil in der Schlaufe, Stiel nach unten
        s.cord([o + Vector((0, 0, .055)) + r * L for L in (0, .10, .20, .29, .33)], lambda t: .0088 * (1 + .25 * smooth(.8, 1, t)), HOLZ, wf, seg=6); s.cord([o + (q * cos(t) + d * sin(t)) * .018 + d * .002 for t in [i / 10 * 2 * pi for i in range(10)]], .0042, LEDER, h, True, 4); e = o + Vector((0, 0, .055)) + r * .020
        for n in (1, -1): s.platte(lambda u, v: e - q * (v - .22) * .105 + r * (u - .5) * lerp(.032, .088, smooth(.15, 1, v)) + r * .010 * v + d * n * .0085 * (1 - v) ** .7, 4, 5, wf, SILBER, .06, .10, None, zier=False, grat=False, aus=d * n)
        if voll: return
        def zug(x0, x1): P = s.quer(x0, nk.z - .075, x1, z + .030, .010, 22, False); s.gurt(P, .034, LEDER, LEDER); return P # Zuggeschirr: damit zieht man Stämme aus dem Schnee
        zug(-.110, .125); zug(.110, -.125); m = s.quer(0, s.B['spine_03'].z + .012, 0, s.B['spine_03'].z, .020, 1, False)[0]; s.cord([m + Vector((sin(t) * .030, .004 * cos(t * 2), cos(t) * .030)) for t in [i / 18 * 2 * pi for i in range(18)]], .0062, SILBER, s.BRUST, True, 6)
        zs = GRUND[s.art]['kleid'][2][2]; merk2 = {} # Pelzsaum
        def fs(u, v): a = u * 2 * pi; zz = zs + .055 - .075 * v; q = g(a, max(zz, zs + .012), .010 + .010 * sin(v * pi)); return Vector((q.x, q.y, zz))
        s.saumwind(); s.pelz(fs, 44, 2, .055, w, 11); s.wehen(None)
        for b, sd in (('l', 1), ('r', -1)): # Fell am Handgelenk
            H, E = s.B['hand_' + b], s.B['lowerarm_' + b]; wa = lambda q, b=b: {'lowerarm_' + b: 1}
            s.pelz(lambda u, v: (lambda o, d: (lambda p: (p if p is not None else o + d * .034) + d * (.020 + .008 * sin(v * pi)))(s.all.ray_cast(o + d * .12, -d)[0]))(E.lerp(H, lerp(.84, .99, v)), Vector((0, cos(u * 2 * pi), sin(u * 2 * pi)))), 16, 1, .042, wa, 13)
    def bs_winter(s): alt = s.p; s.p = 2; s.schale(2, SILBER, 1.04); s.p = alt
    # ---- Liedträger: Muscheln, Köcher für die Lieder, lange Bänder
    def ohrschmuck(s):
        me = s.body.data; V = [v.co.copy() for v in me.vertices if v.co.z > s.B['Head'].z + .02 and abs(v.co.x) > .076]; w = s.KOPF
        for sd in (1, -1):
            O = [q for q in V if q.x * sd > 0]
            for x, L, art in ((.088, .034, 'm'), (.105, .016, 's'), (.121, .010, 'r')):
                K = [q for q in O if abs(abs(q.x) - x) < .006]
                if not K: continue
                c = min(K, key=lambda q: q.z); s.cord([c + Vector((0, sin(t), cos(t))) * .0055 for t in [i / 8 * 2 * pi for i in range(8)]], .0013, s.rand, w, True, 3)
                if art == 'm': s.muschel(c + Vector((sd * .002, -.004, -.024)), Vector((sd * .8, -1, 0)), Vector((0, 0, 1)), .0135, w); s.stein(c + Vector((sd * .002, -.003, -.008)), .0036, w, KRISTALL)
                elif art == 's': s.stein(c + Vector((0, -.002, -.010)), .0048, w, KRISTALL)
    def b_lied(s, g, voll):
        z = s.taille - .012; w = s.skirt_w; h = lambda q: s.HUEFT(q) if q.z > s.taille - .05 else s.skirt_w(q); s.ohrschmuck()
        def lot(a, L, n, ab=.014): # hängt frei, statt der Hüfte nach innen zu folgen
            d = Vector((sin(a), -cos(a), 0)); P = []; r = 0
            for i in range(n + 1): q = g(a, z - L * i / n, ab); r = max(q.xy.length, r - .006); P.append(d * r + Vector((0, 0, q.z)))
            return P, d
        for a0, a1, t in ((.16, 1.05, .055), (-.16, -1.05, .055)) + (() if voll else ((.10, 1.35, .115), (-.10, -1.35, .115))): # Muschelschnüre in Bögen
            P = [g(lerp(a0, a1, i / 18), z - .008 - t * sin(i / 18 * pi), .014) for i in range(19)]; s.cord(P[::2] if voll else P, .0020, SEIL, h, seg=3)
            for i in (4, 9, 14): d = Vector((P[i].x, P[i].y, 0)).normalized(); s.muschel(P[i] + d * .004 + Vector((0, 0, -.014)), d, Vector((0, 0, 1)), .0165 if i == 9 else .0135, h)
        for a, L, k in ((.52, .23, 0), (.66, .17, 1), (-.62, .20, 0)) if not voll else ((.62, .20, 0),):
            P, d = lot(a, L, 6); s.cord(P, .0019, SEIL, w, seg=3)
            for i in (2, 4): s.stein(P[i] + d * .003, .0062, w, KRISTALL if (i + k) % 4 else GOLD)
            if k: s.schnecke(P[-1] + Vector((0, 0, .008)), Vector((.1, 0, -1)), .055, w)
            else: s.muschel(P[-1] + d * .003 + Vector((0, 0, -.018)), d, Vector((0, 0, 1)), .023, w)
        a = -1.12 if not voll else -.98; d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); o = g(a, z - .006, .012); u0 = max(0, max((g(a + x, o.z - t, .030) - o).dot(d) for t in (.06, .14, .22) for x in (-.15, 0, .15))); c = o + d * u0 + Vector((0, 0, -.030)); W = w(c - Vector((0, 0, .08))); wf = lambda p: W; r = (Vector((0, 0, -1)) + q * .30).normalized(); m = r.cross(d); L = .205 # Köcher für die Blätter mit den Namen
        s.grid(lambda u, v: c + r * L * v + (d * cos(u * 2 * pi) + m * sin(u * 2 * pi)) * (.024 if .01 < v < .99 else .006), 10, 5, LEDER, wf, closed=True, su=.15, sv=L)
        for t in (.05, .30, .95): s.cord([c + r * L * t + (d * cos(x) + m * sin(x)) * .0255 for x in [i / 10 * 2 * pi for i in range(10)]], .0040, s.rand, wf, True, 3)
        for k in range(2): s.papier([[c - r * (.012 + .018 * k + .010 * j) + (d * cos(x) + m * sin(x)) * (.012 + .004 * k) for x in [i / 7 * 2 * pi * .95 + k for i in range(8)]] for j in (0, 3)], d, wf)
        for t in (.12, .62): s.cord([c + r * L * t - d * .010, o + r * .02 * t], .0036, LEDER, h)
        for x0, zz, m in (((-.045, s.taille - .50, STOFF), (.050, s.taille - .42, STOFF)) if not voll else ((-.052, s.taille - .40, STOFF),)): # Bänder mit Wellensaum
            f, W3 = s.bahn(x0, .021, s.taille - .012, zz, m, .013 if not voll else .016, 2, 14, rim=GOLD if voll else LEDER, spitz=.028, wind=.8, rim_r=.0024); e = Vector(f(.5, .97)); s.muschel(e + Vector((0, -.008, -.012)), Vector((0, -1, 0)), Vector((0, 0, 1)), .019, W3)
        if not voll: # Halsschnur, in der Mitte die Muschel vom ersten Strand
            nk = s.B['neck_01']; P = []
            for i in range(25): b = lerp(-1.25, 1.25, i / 24); zz = nk.z - .030 - .085 * cos(b * 1.2); q = g(b, zz, .010); P.append(q)
            s.cord(P, .0022, SEIL, lambda q: s.weights(q, ('spine', 'clavicle')), seg=3); s.muschel(P[12] + Vector((0, -.006, -.020)), Vector((0, -1, .15)), Vector((0, 0, 1)), .026, s.BRUST)
            for i in (7, 9, 15, 17): s.stein(P[i] + Vector((0, -.004, 0)), .0058, s.BRUST, KRISTALL)
    def bs_lied(s):
        """Muschelschuppen auf der rechten Schulter, die Harfe liegt an der linken"""
        j = s.B['upperarm_r']; w = s.schulter_w('r'); O = Vector((j.x + .012, j.y - .006, j.z - .030)); B = [s.all]; alt, p0 = s.teil, s.p; s.neu(p0); s.g_kleid(s.art); B.append(BVHTree.FromPolygons(s.teil.v, s.teil.f)); s.neu(p0); s.teil = alt
        def P(a, b, ab): d = Vector((-sin(b), sin(a) * cos(b), cos(a) * cos(b))); H = [x.ray_cast(O + d * .150, -d)[0] for x in B]; r = max([(q - O).dot(d) for q in H if q is not None] or [.08]); return O + d * (r + ab), d
        s.grid(lambda u, v: P(lerp(-1.25, 1.25, u), lerp(-.30, .92, v), .007)[0], 12, 6, LEDER, w, su=.26, sv=.16, rim=s.rand, rim_r=.0032)
        for k in range(4):
            for i in range((4, 5, 4, 3)[k]): n = (4, 5, 4, 3)[k]; a = (i - (n - 1) / 2) * .50; b = lerp(.92, -.10, k / 3); c, d = P(a, b, .012 + .003 * k); s.muschel(c, d, Vector((1, 0, .25)), .032 - .002 * k, w)
    def bk_lied(s):
        """Muschelkamm im Haar über dem rechten Ohr, an der Stirn eine dünne Schnur"""
        w = s.KOPF; z = s.zt - .050; hv = [s.bv[i] for i in range(len(s.bv)) if s.dom[i] == 'Head']; br = [q for q in hv if abs(q.z - z) < .02 and abs(q.x) < .1]; cy = (min(q.y for q in br) + max(q.y for q in br)) / 2 + .008; umr = s.kopfumriss(z, cy); P = lambda a, dz=0., ab=0.: Vector((sin(a) * (umr(a) + ab), cy - cos(a) * (umr(a) + ab), z + dz + .014 * (1 - cos(a))))
        s.cord([P(a, .003 * sin(a * 6), .001) for a in [i / 60 * 2 * pi for i in range(60)]], .0030, SEIL, w, True, 4); s.cord([P(a, .003 * sin(a * 6 + 2), .002) for a in [i / 60 * 2 * pi for i in range(60)]], .0018, GOLD, w, True, 4)
        for k in range(5): a = (k - 2) * .24; s.stein(P(a, -.007 - .003 * (k == 2), .006), .0050 if k != 2 else .0075, w, KRISTALL if k % 2 == 0 else SILBER)
        for a, dz, r, dr in ((-1.42, .004, .034, 0), (-1.08, .012, .026, .5), (-1.80, .010, .028, -.5), (-1.30, .040, .022, .2)): d = Vector((sin(a), -cos(a), .25)); s.muschel(P(a, dz, .010), d, Vector((-dr * cos(a), -dr * sin(a) , -1)), r, w)
        for a, L in ((-1.62, .115), (-1.34, .085)): c = P(a, -.012, .012); s.cord([c + Vector((-.004 * i, .003 * i, -L * i / 5)) for i in range(6)], .0016, SEIL, w, seg=3); s.stein(c + Vector((-.012, .009, -L * .6)), .0050, w, KRISTALL); s.schnecke(c + Vector((-.020, .015, -L)), Vector((-.1, .1, -1)), .036, w)

    # ================= Beiwerk der ersten sieben =================
    def mantel_w(s, p):
        """Was über den Schultern liegt, folgt dem Arm nur ein Stück und ohne Sprung"""
        ux = abs(s.B['upperarm_l'].x); t = smooth(ux - .06, ux + .10, abs(p.x)); b = 'l' if p.x > 0 else 'r'; return {'spine_03': 1 - t, 'clavicle_' + b: t * .50, 'upperarm_' + b: t * .50}
    def darauf(s):
        """Was als Nächstes kommt, liegt auch über allem bisher Gebauten"""
        n = len(s.hv); s.hu = BVHTree.FromPolygons(s.hv + s.teil.v, s.hf + [[i + n for i in f] for f in s.teil.f])
    def ort(s, g, a, z0, z1, ab, weit=0.):
        """Was am Gürtel hängt: Aufhängung o, Mitte c (frei vor allem darunter), Richtung d nach außen, q zur Seite"""
        d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); o = g(a, z0, .012); r = max([o.xy.length] + [g(a + x, zz, 0.).xy.length for x in (-weit, 0, weit) for zz in (z1 + .05, z1, z1 - .05)]); return o, d * (r + ab) + Vector((0, 0, z1)), d, q
    def dreh(s, c, P, mat, W, n=9, ax=None, su=.2):
        """Gedrehter Körper um c: P = [(Radius, Höhe)], ax = Achse"""
        ax = (ax or Vector((0, 0, 1))).normalized(); x = ax.orthogonal().normalized(); y = ax.cross(x); m = len(P) - 1
        def f(u, v): i = min(m - 1, int(v * m + 1e-6)); t = v * m - i; return c + (x * cos(u * 2 * pi) + y * sin(u * 2 * pi)) * lerp(P[i][0], P[i + 1][0], t) + ax * lerp(P[i][1], P[i + 1][1], t)
        s.grid(f, n, m, mat, W, closed=True, su=su, sv=max(.02, abs(P[-1][1] - P[0][1])))
    def ringe(s, c, x, y, r, d, mat, W, n=12, seg=4): s.cord([c + (x * cos(t) + y * sin(t)) * r for t in [i / n * 2 * pi for i in range(n)]], d, mat, W, True, seg)
    def rucken(s, x, z, voll, ab):
        """Punkt auf dem Rücken, in voller Rüstung vor dem Umhang"""
        H = [b.ray_cast(Vector((x, .7, z)), Vector((0, -1, 0)))[0] for b in [s.hu] + ([s.umhanghuelle()] if voll else [])]; return Vector((x, max([q.y for q in H if q is not None] or [.12]) + ab, z))
    def tasche(s, o, c, d, q, b, hh, mat, W, h):
        """Kleine Gürteltasche mit Klappe und Knopf"""
        s.grid(lambda u, v: c + (q * cos(u * 2 * pi) * b + d * max(-.35, sin(u * 2 * pi)) * b * .55) * (.55 + .45 * sin(clamp(.12 + v * .8) * pi) ** .5) + Vector((0, 0, hh * (.5 - v))), 12, 5, mat, W, closed=True, su=.2, sv=hh); s.platte(lambda u, v: c + q * (u - .5) * 2.1 * b * leaf(lerp(.36, .95, v), .35) + d * (b * .60 * sin(lerp(.3, 1.3, v)) + .004) + Vector((0, 0, hh * (.56 - .62 * v))), 4, 4, W, mat, 2 * b, hh * .6, s.rand, .002, .0022, zier=False, grat=False, aus=d); s.stein(c + d * (b * .60 + .006) - Vector((0, 0, hh * .02)), .0055, W, s.rand)
        for x in (-.5, .5): s.cord([o + q * x * b, c + q * x * b + Vector((0, 0, hh * .5)) - d * b * .2], .0040, LEDER, h, seg=4)
    # ---- Schildwacht: Wappenrock mit der Furt, Schildriemen, Wimpel, Horn, Pflöcke
    def b_wacht(s, g, voll):
        z = s.taille - .010; w = s.skirt_w; nk = s.B['neck_01'].z; h = lambda q: s.HUEFT(q) if q.z > s.taille - .05 else s.skirt_w(q); wb = lambda q: s.weights(q, ('spine', 'clavicle')); X, Z = Vector((1, 0, 0)), Vector((0, 0, 1))
        def furt(f, W, b, v0, r, vor, n=3): # drei Wellen, darüber steht einer
            for k in range(n): s.cord([(lambda x: Vector(f(.5 + x * r / b / 2, v0 + .030 * k + .009 * sin(x * 7.5 + k * .9))) + vor * .005)(lerp(-1, 1, i / 14)) for i in range(15)], .0050 if not voll else .0036, s.rand if voll else SILBER, W, seg=4)
            o = Vector(f(.5, v0 - .012)) + vor * .006; s.blattklinge(o, Z, vor, r * 1.55, r * .17, W, SILBER, 0, .0018, 6, zier=False)
            for sd in (1, -1): s.blattklinge(o + X * sd * r * .16, X * sd * .42 + Z, vor, r * .90, r * .12, W, SILBER, 0, .0014, 5, zier=False)
        if voll:
            f, W = s.bahn(0, .072, z - .012, .42, STOFF, .018, 5, 16, rim=GOLD, spitz=.045, rim_r=.0034); furt(f, W, .072, .52, .046, Vector((0, -1, 0)))
        else:
            for seite, v in ((-1, nk - .078), (1, nk - .024)):
                f, W = s.bahn(0, .125, v, .47, STOFF, .013, 9, 22, seite=seite, rim=STOFF2, spitz=.0, rim_r=.0050); furt(f, W, .125, .67, .092, Vector((0, seite, 0)))
                for k in range(2): s.cord([Vector(f(i / 28, .925 - .035 * k + .010 * sin(i * 1.12 + k * 1.6))) + Vector((0, seite * .004, 0)) for i in range(29)], .0034, STOFF2, W, seg=4) # Wellen am Saum
            for sd in (1, -1): # Schulterstege
                V = [Vector(s.hu.ray_cast(Vector((sd * .080, -.6, nk - .090)), Vector((0, 1, 0)))[0]) + Vector((0, -.013, 0))]
                for i in range(12):
                    c = s.hu.ray_cast(Vector((sd * .080, lerp(-.075, .125, i / 11), nk + .30)), Vector((0, 0, -1)))[0]
                    if c is not None and c.z > nk - .045: V.append(c + Vector((0, 0, .011)))
                V.append(Vector(s.hu.ray_cast(Vector((sd * .080, .6, nk - .030)), Vector((0, -1, 0)))[0]) + Vector((0, .013, 0))); n = len(V) - 1; s.platte(lambda u, v: V[round(v * n)] + Vector(((u - .5) * .092, 0, (.5 - u) * sd * .030 - .010 * (1 - abs(2 * v - 1)))), 4, n, wb, STOFF, .06, .30, STOFF2, .003, .0040, zier=False, grat=False, aus=Z)
            F = s.teil; tr = BVHTree.FromPolygons(F.v, F.f); alt = g
            def g(a, zz, ab=.01): p = alt(a, zz, ab); d = Vector((sin(a), -cos(a), 0)); t = tr.ray_cast(Vector((0, 0, zz)) + d * .45, -d)[0]; return d * max(p.xy.length, t.xy.length + ab if t is not None and t.dot(d) > 0 else 0) + Vector((0, 0, zz))
            s.darauf(); p0, art = s.p, s.teil; s.neu(p0); s.halsberge(.062, .018); s.teil, kr = art, s.teil; m = len(s.teil.v)
            s.teil.v += kr.v; s.teil.w += kr.w; s.teil.we += kr.we; s.teil.f += [[i + m for i in x] for x in kr.f]; [getattr(s.teil, k).extend(getattr(kr, k)) for k in ('m', 'uv', 'smooth', 'haut', 'innen')]
            s.band([g(i / 40 * 2 * pi, z, .010) for i in range(41)], .050, LEDER, s.rand, h); c = g(0, z, .016); s.platte(lambda u, v: c + X * (u - .5) * .070 + Z * (.5 - v) * .058 + Vector((0, -.004 * sin(u * pi), 0)), 3, 3, s.HUEFT, SILBER, .07, .06, GOLD, .003, .0040, zier=False, grat=False, aus=Vector((0, -1, 0)))
        P = s.quer(-.118, nk - .055, .140, z + .034, .014 if voll else .018); s.gurt(P, .044 if not voll else .038, LEDER, s.rand); q = P[len(P) * 5 // 9] + Vector((0, -.009, 0)); t = (P[len(P) * 5 // 9 + 1] - P[len(P) * 5 // 9 - 1]).normalized(); m = t.cross(Vector((0, -1, 0))).normalized(); s.ringe(q, t, m, .025, .0048, s.rand, wb, 14, 5); s.cord([q - m * .024, q + m * .024], .0034, s.rand, wb, seg=4) # Schildriemen
        if not voll: H = []; [H.append(s.rucken(lerp(.140, -.118, i / 14), lerp(z + .034, nk - .020, i / 14), False, .016)) for i in range(15)]; s.band(H, .044, LEDER, s.rand)
        x = .105; u0, u1 = s.rucken(x, nk - .27, voll, .022), s.rucken(x, nk - .07, voll, .022); y = max(u0.y, u1.y); top = Vector((x + .075, y + .060, s.zt + .13)); fu = Vector((x - .012, y, nk - .31)); r = (top - fu).normalized(); s.cord([fu, fu.lerp(top, .5), top], .0085, HOLZ, s.BRUST, seg=6); s.blattklinge(top - r * .01, r, Vector((0, -1, 0)), .115, .017, s.BRUST, SILBER, 0, .0022, 6, zier=False); s.dreh(top, [(.0085, -.03), (.014, -.018), (.014, -.006), (.006, .012)], s.rand, s.BRUST, 8, r)
        for t in (.14, .40): c = fu.lerp(top, t); s.dreh(c, [(.0125, -.012), (.0135, 0), (.0125, .012)], LEDER, s.BRUST, 8, r); s.cord([c + Vector((0, -.004, 0)), s.rucken(c.x - .035, c.z - .01, False, .008)], .0052, LEDER, s.BRUST, seg=4)
        s.wehen(lambda q: 1.1 * smooth(.02, .42, (q - top).length)); L = .50 # der Wimpel, nach dem die anderen den Rückweg finden
        W = lambda u, v: top - r * (.035 + .200 * u * (1 - .50 * v)) + Vector((.05 * v + .018 * sin(v * 7), .045 + L * .62 * v, -L * .60 * v ** 1.4 + .020 * sin(v * 6 + u))) + Vector((0, -.045 * (1 - smooth(0, .12, v)), 0)); s.grid(W, 5, 12, STOFF, s.BRUST, thick=.0016, su=.15, sv=L, rim=STOFF2, rim_r=.0030); s.wehen(None)
        o, c, d, q = s.ort(g, -.80, z - .008, z - .105, .034, .2); W1 = w(c); wf = lambda p: W1; K = bogenlinie(c + q * .070 + Z * .045, c + q * .030 - Z * .020, c - q * .025 - Z * .030, c - q * .075 + Z * .012, n=4); s.cord(K, lambda t: lerp(.026, .0070, t ** .8), KNOCHEN, wf, seg=8); e = (K[0] - K[1]).normalized(); x_ = e.orthogonal().normalized(); y_ = e.cross(x_) # das Horn
        s.ringe(K[0], x_, y_, .0265, .0046, s.rand, wf, 12); e = (K[8] - K[7]).normalized(); x_ = e.orthogonal().normalized(); s.ringe(K[8], x_, e.cross(x_), .0145, .0036, s.rand, wf, 9); s.cord([K[1] + d * .010, o + q * .03, o - q * .03, K[9] + d * .006], .0036, LEDER, h, seg=4)
        if not voll: # Pflöcke: damit wird die Furt gemessen
            o, c, d, q = s.ort(g, 1.15, z - .010, z - .090, .018, .15); W2 = w(c); wg = lambda p: W2
            for k in range(4): a = c + q * (.022 * (k - 1.5)) + d * .006 * (k % 2); s.cord([a + Z * (.085 + .010 * (k % 2)), a - Z * .055, a - Z * .125], lambda t: .0095 * (1 - .92 * smooth(.62, 1, t)), HOLZ, wg, seg=6)
            for zz in (.030, -.020): s.cord([c + q * cos(t) * .048 + d * (.006 + sin(t) * .018) + Z * zz for t in [i / 14 * 2 * pi for i in range(14)]], .0044, SEIL, wg, True, 4)
    def bs_wacht(s):
        """Drei breite Schalen je Seite, der Rand gewellt wie das Wasser an der Furt"""
        s.p = 2; s.schale(3, SILBER, 1.10); s.p = 3
        T = BVHTree.FromPolygons(s.teil.v, s.teil.f)
        for sd, b in ((1, 'l'), (-1, 'r')):
            j = s.B['upperarm_' + b]; O = Vector((j.x, j.y - .01, j.z - .02)); L = []
            for i in range(19): a = lerp(-1.0, 1.0, i / 18); d = Vector((sd * (.42 + .13 * sin(i * 1.4)), sin(a), cos(a))).normalized(); q = T.ray_cast(O + d * .5, -d)[0]; q is not None and (q - O).length < .24 and L.append(q + d * .003)
            if len(L) > 5: s.cord(L, .0044, GOLD, s.schulter_w(b), seg=5)
    # ---- Fackelklinge: halber Mantel mit Brandkante, Fackeln, Ölflasche, Zunder
    def b_fackel(s, g, voll):
        z = s.taille - .012; w = s.skirt_w; nk = s.B['neck_01'].z; h = lambda q: s.HUEFT(q) if q.z > s.taille - .05 else s.skirt_w(q); wb = lambda q: s.weights(q, ('spine', 'clavicle')); wk = s.mantel_w; X, Z = Vector((1, 0, 0)), Vector((0, 0, 1))
        F, a1 = s.schulterkragen(voll, False, .262 if not voll else .235); u0, u1 = (.47, .97) if not voll else (.50, .98); f = lambda u, v: F(lerp(u0, u1, u), v); s.wehen(lambda q: .30 * smooth(.10, .24, abs(q.x))); s.grid(f, 20, 8, STOFF if not voll else LEDER, wk, su=.5, sv=.22, edge=lambda u, v: .1); s.versengt(f, wk, 13, .20); s.wehen(None) # links der halbe Mantel, damit rechts die Klinge frei ist
        s.cord([Vector(f(i / 16, 0)) for i in range(17)], .0062, LEDER, wk, seg=5); c = Vector(f(.0, .16)) + Vector((0, -.008, 0)); s.edelstein(c, Vector((0, -1, .2)), .015, wb, 1.); P = [Vector(f(0, v)) for v in (0, .25, .5, .75, .92)]; s.cord(P, .0040, LEDER, wk, seg=4)
        for x, L, ob in ((-.100, .40, .110), (-.052, .36, .045)): # zwei Fackeln quer über den Rücken, die Köpfe glimmen noch
            a = s.rucken(x + .11, nk - .33, voll, .026); b = s.rucken(x, nk - .05, voll, .030); y = max(a.y, b.y) + (.012 if x > -.08 else 0); fu, r = Vector((x + .11, y, nk - .33)), Vector((-.30, .10, 1)).normalized(); K = fu + r * (.38 + ob); s.cord([fu, K], .0098, HOLZ, s.BRUST, seg=6); s.dreh(K, [(.0095, -.050), (.021, -.040), (.027, -.010), (.027, .028), (.020, .048), (.004, .054)], DUNKEL, s.BRUST, 9, r); e = r.orthogonal().normalized(); m = r.cross(e)
            s.cord([K + (e * cos(t) + m * sin(t)) * (.0275 - .004 * max(0, t - 9) / 4) + r * lerp(-.038, .040, t / 13) for t in [i / 32 * 13 for i in range(33)]], .0042, SEIL, s.BRUST, seg=4)
            s.cord([K + (e * cos(t) + m * sin(t)) * .0265 + r * (lerp(-.030, .046, t / 9) + .006 * sin(t * 5)) for t in [i / 26 * 9 for i in range(27)]], .0036, LICHT, s.BRUST, seg=4); s.dreh(K, [(.017, .040), (.013, .058), (.002, .072)], LICHT, s.BRUST, 6, r)
        for t in (.10, .30): s.cord([s.rucken(lerp(-.118, .100, i / 12), nk - .29 + .38 * t + .02 * i / 12, voll, .008 + .034 * glocke_(i / 12 - (.62 - .55 * t), .20)) for i in range(13)], .0080, LEDER, s.BRUST, seg=5, flat=.6)
        s.darauf(); P = s.quer(-.098, nk - .055, .124, z + .034, .012); s.gurt(P, .030, LEDER, s.rand if voll else None); n = len(P) # Zunder in kurzen Hülsen am Brustriemen
        for k in range(6 if not voll else 5):
            i = n * (3 + k) // 10; q = P[i] + Vector((0, -.012, 0)); t = (P[min(n - 1, i + 1)] - P[i - 1]).normalized(); m = t.cross(Vector((0, -1, 0))).normalized(); m = m if m.z > 0 else -m; s.dreh(q, [(.0085, -.026), (.0088, .018), (.0070, .024)], LEDER if k % 2 else HOLZ, wb, 7, m); s.dreh(q, [(.0062, .022), (.0074, .032), (.0020, .038)], DUNKEL if k in (1, 4) else SEIL, wb, 6, m)
        o, c, d, q = s.ort(g, .82, z - .008, z - .120, .040, .2); W1 = w(c); wf = lambda p: W1; s.dreh(c, [(.004, -.062), (.030, -.058), (.040, -.030), (.040, -.004), (.030, .024), (.012, .040), (.011, .060)], KRISTALL, wf, 10) # Öl, bernsteinfarben
        s.dreh(c, [(.031, -.0595), (.0415, -.032), (.0415, -.020)], LEDER, wf, 10); s.dreh(c, [(.0135, .054), (.0150, .062), (.0130, .074), (.004, .078)], s.rand, wf, 8)
        for k in range(4): a = k * pi / 2 + .5; e = d * cos(a) + q * sin(a); s.cord([c + e * .041 - Z * .022, c + e * .0415 - Z * .004, c + e * .0315 + Z * .024, c + e * .014 + Z * .046], .0032, LEDER, wf, seg=4)
        s.cord([c + Z * .060 + q * .012, o + q * .016, o - q * .016, c + Z * .060 - q * .012], .0036, LEDER, h, seg=4)
        o, c, d, q = s.ort(g, -.72, z - .010, z - .080, .020, .15); W2 = w(c); wg = lambda p: W2; s.tasche(o, c, d, q, .040, .075, LEDER, wg, h); a = c - Z * .048 + d * .012; s.cord([a + q * .030 + Z * .010, a + q * .038 - Z * .004, a + q * .020 - Z * .016, a - q * .020 - Z * .016, a - q * .038 - Z * .004, a - q * .030 + Z * .010], .0050, SILBER, wg, seg=5) # Schlagstahl unter der Zunderdose
        if not voll: # Lappen fürs Öl
            o, c, d, q = s.ort(g, 1.30, z - .008, z - .16, .012, .1); s.wehen(lambda p: .7 * smooth(z - .03, z - .28, p.z)); s.grid(lambda u, v: o.lerp(c, min(1, v * 1.6)) + q * (u - .5) * lerp(.030, .095, v) + d * .010 * sin(u * 8 + v * 3) - Z * (max(0, v * 1.6 - 1) * .13 + .03 * v * abs(u - .5)), 6, 7, STOFF2, w, thick=.0016, su=.09, sv=.25); s.wehen(None); s.stein(o + d * .006, .013, h, STOFF2)
    def bs_fackel(s): s.p = 1; s.schale(3, LEDER, .92, .004); s.einseitig(-1); s.p = 3
    # ---- Grenzläufer: Kapuze und Kragen aus grauem Segeltuch, Jagdmesser, Schlingen, sieben Knochen
    def b_grenz(s, g, voll):
        z = s.taille - .010; w = s.skirt_w; nk = s.B['neck_01'].z; h = lambda q: s.HUEFT(q) if q.z > s.taille - .05 else s.skirt_w(q); wb = lambda q: s.weights(q, ('spine', 'clavicle')); wk = s.mantel_w; Z = Vector((0, 0, 1)); rnd = random.Random(8)
        f, a1 = s.schulterkragen(voll, False, .240 if not voll else .215); s.wehen(lambda q: .25); s.grid(lambda u, v: Vector(f(u, v)) + Vector((0, 0, .0035 * sin(u * 60) * v)), 40 if not voll else 30, 7, STOFF2, wk, closed=not voll, su=1., sv=.2, edge=lambda u, v: .1); n = 24 if not voll else 15
        for r in range(2): # Streifen und Laub: aus drei Schritten Entfernung ein Busch
            for k in range(n): u = (k + .5 * r + .25) / n; q = Vector(f(u, 1. - .36 * r)); d = (q - Vector(f(u, .80 - .36 * r))).normalized(); m = Vector((q.x, q.y - .03, .12)).normalized(); s.blattklinge(q + m * .004, d + Vector((rnd.uniform(-.25, .25), rnd.uniform(-.2, .2), -.35)), m, rnd.uniform(.070, .105) - .012 * r, rnd.uniform(.012, .017), wk, (STOFF2, STOFF, STOFF2, LEDER, STOFF)[(k * 2 + r) % 5], .004, .0012, 3, zier=False, rim=None)
        s.wehen(None); s.schal(lambda q: {'neck_01': .45, 'spine_03': .55}, .088, -.004, 2)
        s.darauf(); P = s.quer(.092, nk - .110, -.120, z + .034, .012, 24, False); s.cord(P, .0030, LEDER, wb, seg=3) # sieben Knochen von sieben Feuerstellen
        for k in range(7): i = 4 + k * 2; q = P[i] + Vector((0, -.006, 0)); s.dreh(q - Z * .012, [(.0050, -.020), (.0072, -.015), (.0040, -.004), (.0042, .006), (.0074, .013), (.0044, .018)], DUNKEL if k in (2, 5) else KNOCHEN, wb, 6, Vector((.25 * sin(k * 2.1), 0, 1)))
        o, c, d, q = s.ort(g, .92, z - .006, z - .150, .022, .15); W1 = w(c); wf = lambda p: W1; r = (-Z + q * .34).normalized(); m = r.cross(d).normalized(); a = c + Z * .10 # Jagdmesser
        s.platte(lambda u, v: a + r * v * .215 + m * (u - .5) * .050 * leaf(lerp(.42, .97, v), .35) + d * .012, 4, 7, wf, LEDER, .05, .21, s.rand, .003, .0028, zier=False, aus=d); s.platte(lambda u, v: a + r * v * .215 - m * (u - .5) * .050 * leaf(lerp(.42, .97, v), .35) - d * .004, 2, 4, wf, LEDER, .05, .21, None, .002, .002, zier=False, grat=False, aus=-d)
        s.cord([a - m * .030 + d * .004, a - r * .006 + d * .004, a + m * .030 + d * .004], .0062, SILBER, wf, seg=5); s.cord(bogenlinie(a - r * .008 + d * .004, a - r * .055 + d * .006, a - r * .100 + m * .008 + d * .004, n=3), lambda t: .0115 * (1 - .22 * sin(t * pi)), KNOCHEN, wf, seg=7); s.stein(a - r * .106 + m * .009 + d * .004, .0135, wf, SILBER)
        for t in (.02, .10): s.cord([a + r * t - m * .026 + d * .008, o + q * (.02 - .3 * t)], .0044, LEDER, h, seg=4)
        o, c, d, q = s.ort(g, -.78, z - .008, z - .095, .016, .2); W2 = w(c); wg = lambda p: W2 # Schlingen
        for k in range(4): b = .050 - .005 * k; s.cord([c + d * .005 * k + q * (sin(t) * b + .006 * k - .008) + Z * (cos(t) * b * 1.35 - .006 * k + .015) for t in [i / 18 * 2 * pi for i in range(18)]], .0024, SILBER if k % 2 else SEIL, wg, True, 3)
        s.cord([o, c + Z * .082], .0046, LEDER, h, seg=4); s.dreh(c + Z * .066, [(.013, -.012), (.015, 0), (.013, .012)], LEDER, wg, 8)
        for a_, L, k in ((-1.10, .150, 0), (-1.24, .125, 1)) if not voll else ((-1.12, .140, 0),): o, c, d, q = s.ort(g, a_, z - .010, z - .045, .010, .05); s.cord([o, c], .0026, LEDER, h); [s.feder(c + d * .004 * j, Vector((.22 * (j - .5), 0, -1)) + d * .06, d, L - .020 * j, .017, w, nv=5) for j in (0, 1)]
        if not voll: o, c, d, q = s.ort(g, .42, z - .010, z - .075, .018, .12); W3 = w(c); s.tasche(o, c, d, q, .036, .070, LEDER, lambda p: W3, h)
    def bk_grenz(s):
        """Die Kapuze: Schlitze für die Ohren, vorn ein umgeschlagener Rand, hinten eine kurze Spitze"""
        w = lambda q: (lambda t: {'Head': 1 - t, 'neck_01': t})(.75 * smooth(s.zb - .06, s.zb - .15, q.z)); nk = s.B['neck_01']
        x_ = lambda a: abs((a + pi) % (2 * pi) - pi); rand = lambda a: (lambda x: .66 - .10 * smooth(.35, .85, x) - .74 * smooth(.72, 1.12, x) + .10 * glocke_(x - 1.42, .16) - .62 * smooth(1.70, 2.2, x))(x_(a)); C = Vector((0, s.cy + .004, s.zb - .012)); nu, nv = 40, 11
        me = s.hair.data; B = [BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [list(q.vertices) for q in me.polygons]), BVHTree.FromPolygons(s.bv, [q for q in s.bf if all(s.dom[i].startswith(('Head', 'neck')) and abs(s.bv[i].x) < .086 for i in q)])]
        ri = lambda a, e: Vector((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); R = [[max([(h - C).length for b in B for h in [b.ray_cast(C + ri(a, e) * .24, -ri(a, e))[0]] if h is not None] or [.09]) for i in range(nu) for a in [i / nu * 2 * pi] for e in [lerp(rand(a), pi / 2, j / nv)]] for j in range(nv + 1)]
        for _ in range(4): R = [[max(R[j][i], (R[j][i - 1] + R[j][(i + 1) % nu] + R[max(0, j - 1)][i] + R[min(nv, j + 1)][i]) / 4) for i in range(nu)] for j in range(nv + 1)]
        for _ in range(3): R = [[(2 * R[j][i] + R[j][i - 1] + R[j][(i + 1) % nu] + R[max(0, j - 1)][i] + R[min(nv, j + 1)][i]) / 6 for i in range(nu)] for j in range(nv + 1)]
        def P(i, j, h=0.): i %= nu; a = i / nu * 2 * pi; e = lerp(rand(a), pi / 2, j / nv); x = x_(a); sp = glocke_(x - pi, .55) * glocke_(e - .55, .42); q = C + ri(a, e) * (R[j][i] + .012 + h + .010 * smooth(1.2, .3, x) + .030 * sp + .0025 * sin(a * 9 + j * .8)); return q + Vector((0, .030 * sp, .012 * sp - .004 * sin(j / nv * pi)))
        s.grid(lambda u, v: P(round(u * nu), round(v * nv)), nu, nv, STOFF2, w, closed=True, su=.75, sv=.24, edge=lambda u, v: .1); s.grid(lambda u, v: P(round(u * nu), round((1 - v) * 3), -.007), nu, 3, STOFF2, w, closed=True, su=.75, sv=.06, edge=lambda u, v: .1)
        s.cord([P(i, 0, -.002) for i in range(nu)], .0066, STOFF2, w, True, 6); s.cord([P(i, 1, .0015) for i in range(nu)], .0022, LEDER, w, True, 3)
        for i in range(4): s.cord([P(nu // 2, j, .003) for j in range(1, nv)], .0028, LEDER, w, seg=3) if i == 0 else None
    # ---- Elementarmagier: Adern im Gewand, Amtskette der vier Zeichen, vier Steine, die mitgehen
    def b_adern(s, g, voll):
        z = s.taille - .010; w = s.skirt_w; nk = s.B['neck_01'].z; wb = lambda q: s.weights(q, ('spine', 'clavicle')); wa = lambda q: w(q) if q.z < s.taille - .02 else wb(q); X, Z = Vector((1, 0, 0)), Vector((0, 0, 1))
        for k in range(5): # fünf Adern vom Kragen bis zum Saum
            o = k - 2; z0, z1, n = (nk - .055 - .012 * abs(o), .10 + .06 * abs(o), 26) if not voll else (z - .06, .16 + .06 * abs(o), 10)
            if voll and abs(o) == 1: continue
            L = [g(o * lerp(.30 if not voll else .13, .30, smooth(z0, z1, zz)) * (1 - .35 * glocke_(zz - s.taille, .12)) + (.040 + .015 * sin(k * 3.)) * sin(zz * (30 + 3 * k) + k * 2.2), zz, .0065 if not voll else .012) for zz in [lerp(z0, z1, i / n) for i in range(n + 1)]]
            for i in range(1, n + 1):
                if L[i].z < z - .05 and L[i].xy.length < L[i - 1].xy.length - .004: L[i] = Vector((L[i].x, L[i].y, 0)).normalized() * (L[i - 1].xy.length - .004) + Z * L[i].z
            s.cord(L, lambda t: .0010 + .0028 * sin(clamp(.12 + t * .80) * pi), LICHT, wa, seg=3)
            if not voll:
                for i in (11, 17, 22): e = L[i]; sd = 1 if (i + k) % 2 else -1; a = math.atan2(e.x, -e.y) + sd * .11; s.cord([e, g(a - sd * .05, e.z - .030, .0065), g(a, e.z - .075, .0065)], lambda t: .0024 * (1.1 - .8 * t), LICHT, wa, seg=3)
        D = []
        for k, a in enumerate((-.92, -.34, .34, .92)): # Eis, Feuer, Sturm, Erde
            zz = nk - (.108 if k in (1, 2) else .072); c = g(a, zz, .016); d = Vector((sin(a), -cos(a), .10)).normalized(); q = d.cross(Z).normalized(); u_ = q.cross(d); D.append((c, d, q, u_)); r = .026; s.dreh(c, [(.002, .004), (r * .9, .003), (r, 0), (r * .8, -.005)], SILBER if k != 1 else GOLD, wb, 14, d); s.ringe(c + d * .003, q, u_, r, .0034, s.rand, wb, 14)
            s.sinnbild(c + d * .0062, d, q, u_, r * .74, k, wb)
        for (a, b), t in zip(((0, 1), (1, 2), (2, 3)), (.03, .035, .03)): (c0, _, _, _), (c1, _, _, _) = D[a], D[b]; a0, a1 = math.atan2(c0.x, -c0.y), math.atan2(c1.x, -c1.y); s.kette([g(lerp(a0, a1, x), lerp(c0.z, c1.z, x) - t * sin(x * pi), .015) for x in [lerp(.18, .82, i / 20) for i in range(21)]], .0190, .0070, .0022, 0, wb, 6)
        for sd, (c, _, _, _) in ((-1, D[0]), (1, D[3])): s.cord([c + Z * .020] + [q for q in [Vector((c.x * .92, y, (lambda t: t.z if t is not None else 0)(s.hu.ray_cast(Vector((c.x * .92, y, nk + .2)), Vector((0, 0, -1)))[0]) + .008)) for y in (-.03, .0, .03, .055)] if q.z > nk - .07], .0036, s.rand, wb, seg=4)
        rnd = random.Random(5); W = s.BRUST # die Steine folgen ihm, keiner berührt ihn
        for k, (x, y, zz) in enumerate(((-.31, .17, .115), (-.140, .285, .200), (.140, .285, .200), (.31, .17, .115))):
            c = Vector((x, y, nk + zz))
            if k == 0: # Eis: ein langer Splitter und kleine
                for dx, dz, L, b in ((0, 0, .075, .020), (.026, -.030, .040, .012), (-.024, .026, .034, .010)): s.dreh(c + Vector((dx, 0, dz)), [(.001, -L), (b, -L * .25), (b * .9, L * .30), (.001, L)], KRISTALL, W, 6, Vector((dx * 4, .1, 1)))
            elif k == 1: # Feuer: Kohle, von innen hell
                s.dreh(c, [(.001, -.038), (.024, -.026), (.034, -.004), (.026, .018), (.006, .026)], DUNKEL, W, 6); [s.cord([c + Vector((sin(b) * r_, cos(b) * r_, h_)) for b, r_, h_ in ((i * 2.09, .027, -.026), (i * 2.09 + .5, .036, -.006), (i * 2.09 + .2, .029, .017), (i * 2.09 + .7, .008, .028))], .0042, LICHT, W, seg=4) for i in range(3)]; s.dreh(c, [(.016, .020), (.018, .034), (.009, .056), (.001, .080)], LICHT, W, 6)
            elif k == 2: # Sturm: ein Band, das sich um nichts dreht
                s.cord([c + Vector((sin(t) * r_, cos(t) * r_, lerp(-.045, .055, t / 14))) for t in [i / 36 * 14 for i in range(37)] for r_ in [.012 + .026 * sin(t / 14 * pi)]], lambda t: .0010 + .0050 * sin(t * pi), SILBER, W, seg=5); s.stein(c, .0095, W, LICHT)
            else: # Erde: Fels in Lagen
                [s.dreh(c + Vector(o_), [(.002, -r_ * 1.1), (r_ * .85, -r_ * .55), (r_, r_ * .15), (r_ * .55, r_ * .85), (.002, r_)], m_, W, 5, Vector(x_)) for o_, r_, x_, m_ in (((0, 0, 0), .034, (.3, .1, 1), DUNKEL), ((.026, .004, -.012), .022, (1, .2, .4), LEDER), ((-.022, -.008, .012), .021, (-.6, .5, 1), LEDER))]; [s.blattklinge(c + Z * .030, e, Vector((e.y, -e.x, .3)), .040, .009, W, STOFF2, .004, .001, 3, zier=False, rim=None) for e in (Vector((.4, 0, 1)), Vector((-.4, .2, .9)))]
    def sinnbild(s, c, d, q, u, r, k, W):
        """Vier Zeichen: 0 Eis, 1 Feuer, 2 Sturm, 3 Erde"""
        P = lambda x, y: c + (q * x + u * y) * r
        if k == 0: [s.cord([P(-sin(a), -cos(a)), P(sin(a), cos(a))], .0020, LICHT, W, seg=3) for a in (0, pi / 3, 2 * pi / 3)]
        elif k == 1: [s.blattklinge(P(x, -.75), q * x * .5 + u, d, r * l, r * .30, W, LICHT, 0, .001, 4, zier=False, rim=None) for x, l in ((0, 1.6), (.35, 1.05), (-.35, 1.05))]
        elif k == 2: s.cord([P(sin(t) * t / 9, cos(t) * t / 9) for t in [i / 18 * 8.6 for i in range(19)]], .0020, LICHT, W, seg=3)
        else: s.cord([P(-.9, -.5), P(-.35, .45), P(-.05, -.1), P(.35, .75), P(.9, -.5)], .0022, LICHT, W, seg=3); s.cord([P(-.8, -.72), P(.8, -.72)], .0022, LICHT, W, seg=3)
    def bs_adern(s): s.p = 2; s.schale(2, SILBER, .90); s.p = 3
    # ---- Glutwahrerin: Schuppenkragen aus Gold, Stola, die Schale mit der Glut an drei Ketten
    def b_glut(s, g, voll):
        z = s.taille - .012; w = s.skirt_w; nk = s.B['neck_01'].z; h = lambda q: s.HUEFT(q) if q.z > s.taille - .05 else s.skirt_w(q); wb = lambda q: s.weights(q, ('spine', 'clavicle')); wk = s.mantel_w; X, Z = Vector((1, 0, 0)), Vector((0, 0, 1)); vor = Vector((0, -1, 0))
        if not voll:
            f, a1 = s.schulterkragen(False, False, .200); s.grid(f, 32, 5, STOFF2, wk, closed=True, su=.8, sv=.15)
            for r in range(3): # Schuppen, außen lang wie Strahlen
                n = (34, 28, 22)[r]
                for k in range(n): u = (k + .5 * (r % 2)) / n; v0 = (.72, .42, .14)[r]; q = Vector(f(u, v0)); e = (Vector(f(u, v0 + .22)) - q).normalized(); m = Vector((q.x * .5, (q.y - .03) * .5, .22)).normalized(); s.blattklinge(q + m * (.005 + .003 * r), e, m, (.075 if k % 2 else .105, .056, .046)[r], (.0135, .0150, .0130)[r], wk, GOLD if (k + r) % 3 else s.rand, .003, .0012, 3, zier=False, rim=None)
        def sonne(o, r, W, n=vor):
            s.edelstein(o + n * .004, n, r * .42, W, 1.)
            for k in range(10): a = k * pi / 5; e = X * sin(a) + Z * cos(a); s.blattklinge(o + e * r * .46, e, n, r * (.62 if k % 2 else .95), r * .13, W, GOLD, 0, .001, 3, zier=False, rim=None)
        for sd in (1, -1) if not voll else (0,): # Stola
            f, W = s.bahn(sd * .074, .034 if not voll else .040, nk - .075 if not voll else z - .02, .34 if not voll else .42, STOFF2, .016 if not voll else .018, 2, 20 if not voll else 9, rim=GOLD, spitz=.040, rim_r=.0030); o = Vector(f(.5, .90)) + vor * .006; sonne(o, .032, W)
            if not voll: [s.cord([Vector(f(u / 3, t)) + vor * .004 for u in range(4)], .0026, GOLD, W, seg=3) for t in (.80, .815)]; [s.blattklinge(Vector(f(.5, t)) + vor * .005, -Z, vor, .034, .009, W, GOLD, 0, .001, 4, zier=False, rim=None) for t in (.42, .50, .58, .66)]
        o, c, d, q = s.ort(g, .74, z - .006, z - .165, .046, .10); W1 = w(c); wf = lambda p: W1; n = 14 if not voll else 11 # die Schale
        s.dreh(c, [(.012, -.044), (.030, -.036), (.048, -.014), (.056, .010), (.052, .012), (.040, -.006)], GOLD, wf, n); s.ringe(c + Z * .011, d, q, .0555, .0040, s.rand, wf, n); s.dreh(c, [(.020, -.058), (.016, -.050), (.008, -.042)], GOLD, wf, 8); s.grid(lambda u, v: c + (d * cos(u * 2 * pi) + q * sin(u * 2 * pi)) * .046 * (1 - v) + Z * (.004 + .016 * v + .004 * sin(u * 25) * (1 - v)), 10, 3, DUNKEL, wf, closed=True)
        rnd = random.Random(3)
        for k in range(8 if not voll else 5): a, r = k * 2.4, .010 + .024 * ((k * .37) % 1); s.dreh(c + (d * cos(a) + q * sin(a)) * r + Z * (.016 + .006 * (k % 2)), [(.001, -.011), (.0115, -.002), (.0085, .008), (.001, .012)], LICHT if k % 3 else KRISTALL, wf, 5, Vector((rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), 1)))
        for a in (0, 2.09, 4.19): e = c + (d * cos(a) + q * sin(a)) * .055 + Z * .012; t = c + Z * .135; s.kette([e.lerp(t, i / 12) for i in range(13)], .0165, .0062, .0020, 0, wf, 6 if not voll else 5)
        s.ringe(c + Z * .140, q, Z, .011, .0030, s.rand, wf, 9); s.cord([c + Z * .150, o + Z * .004], .0048, LEDER, h, seg=4)
        if not voll:
            P = lambda b, t: g(b, z + .010 - t * sin((b + 1.3) / 2.6 * pi), .012); s.kette([P(lerp(-1.3, 1.3, i / 44), .060) for i in range(45)], .0205, .0078, .0024, 0, h, 6) # Kette der gelöschten Schreine
            for k in range(5): b = lerp(-.85, .55, k / 4); q_ = P(b, .060); e = Vector((sin(b), -cos(b), 0)); s.dreh(q_ - Z * .022 + e * .006, [(.001, -.016), (.010, -.006), (.0075, .008), (.002, .014)], (KRISTALL, DUNKEL, KRISTALL, DUNKEL, DUNKEL)[k], h, 6)
            o, c, d, q = s.ort(g, -.80, z - .008, z - .085, .022, .15); W2 = w(c); s.tasche(o, c, d, q, .040, .075, STOFF2, lambda p: W2, h); s.cord([c + q * .052 + Z * .055, c + q * .050 - Z * .110], .0048, s.rand, lambda p: W2, seg=5); s.dreh(c + q * .050 - Z * .118, [(.004, .012), (.013, .004), (.012, -.010), (.004, -.014)], s.rand, lambda p: W2, 7) # Löffel für die Glut
    def bs_glut(s): pass
    def bk_glut(s):
        """Goldringe an beiden Ohren, hinter dem Knoten ein schmaler Strahlenkamm"""
        me = s.body.data; V = [v.co.copy() for v in me.vertices if v.co.z > s.B['Head'].z + .02 and abs(v.co.x) > .076]; w = s.KOPF
        for sd in (1, -1):
            O = [q for q in V if q.x * sd > 0]; L = []
            for x, r in ((.090, .0090), (.100, .0075), (.110, .0065), (.121, .0060)):
                K = [q for q in O if abs(abs(q.x) - x) < .006]
                if K: c = min(K, key=lambda q: q.z); L.append(c); s.cord([c + Vector((.002 * cos(t), sin(t) * r, cos(t) * r - r * .4)) for t in [i / 10 * 2 * pi for i in range(10)]], .0016, GOLD, w, True, 4)
            if L: s.stein(L[0] + Vector((0, -.002, -.020)), .0052, w, KRISTALL); s.cord([L[0] + Vector((0, 0, -.004)), L[0] + Vector((0, -.002, -.018))], .0012, GOLD, w, seg=3)
        c = Vector((0, s.cy + .070, s.zt + .004)); n = 9
        for k in range(n): a = lerp(-1.18, 1.18, k / (n - 1)); e = Vector((sin(a), .34, cos(a))).normalized(); s.blattklinge(c + e * .030, e, Vector((0, -1, .3)), .150 - .030 * abs(a) - .030 * (k % 2), .0078, w, GOLD, .006, .0014, 5, zier=False, rim=None)
        s.cord([c + Vector((sin(a), .34, cos(a))).normalized() * .062 + Vector((0, -.004, 0)) for a in [lerp(-1.3, 1.3, i / 14) for i in range(15)]], .0042, GOLD, w, seg=5); P = s.stirnband(s.zt - .052, 0, GOLD); s.cord([P(i / 36 * 2 * pi, 0, .003) for i in range(36)], .0034, GOLD, w, True, 4); s.edelstein(P(0, .002, .007), Vector((0, -1, .1)), .0100, w, 1.2)
    # ---- Fadenheilerin: Kittel, Schultertuch, Garnrollen, Nadelkissen, Schere, Knäuel
    def b_garn(s, g, voll):
        z = s.taille - .010; w = s.skirt_w; nk = s.B['neck_01'].z; h = lambda q: s.HUEFT(q) if q.z > s.taille - .05 else s.skirt_w(q); wb = lambda q: s.weights(q, ('spine', 'clavicle')); wk = s.mantel_w; X, Z = Vector((1, 0, 0)), Vector((0, 0, 1)); vor = Vector((0, -1, 0))
        if not voll:
            f, W = s.bahn(0, .108, nk - .105, .36, STOFF2, .014, 7, 24, rim=LEDER, rim_r=.0030, spitz=-.0, wind=.35, oben=.72); s.cord([Vector(f(lerp(.06, .94, i / 24), .95)) + vor * .004 + Z * .010 * (-1) ** i for i in range(25)], .0026, STOFF, W, seg=3); s.cord([Vector(f(lerp(.06, .94, i / 24), .925)) + vor * .004 for i in range(25)], .0026, LEDER, W, seg=3) # Kittel mit gesticktem Saum
            fl = lambda u, v: Vector(f(lerp(.16, .84, u), lerp(.50, .64, v))) + vor * (.006 + .006 * sin(u * pi)); s.platte(fl, 6, 3, W, STOFF2, .14, .12, STOFF, .002, .0026, zier=False, grat=False, aus=vor); s.cord([Vector(fl(.5, v / 3)) + vor * .003 for v in range(4)], .0022, STOFF, W, seg=3)
            F, a1 = s.schulterkragen(False, False, .220); t = lambda u, v: Vector(F(u, v)) + Vector((0, .10 * smooth(.55, 1, v) * glocke_(abs(u - .5) - .5, .10), -.13 * smooth(.45, 1, v) * glocke_(abs(u - .5) - .5, .10))); s.wehen(lambda q: .2 * smooth(0, .15, q.y)); s.grid(t, 40, 7, STOFF2, wk, closed=True, su=1., sv=.2, edge=lambda u, v: .1) # Schultertuch, hinten spitz
            for v, m, x in ((.90, STOFF, .030), (.80, LEDER, 0)): s.cord([t(i / 60, v + x * (-1) ** i) + Vector((0, 0, .0045)) for i in range(61)], .0026, m, wk, seg=3)
            for i in range(26): u = (i + .5) / 26; q = t(u, 1.); s.cord([q, q + Vector((0, 0, -.030))], lambda t: .0042 * (1 - .5 * t), (STOFF2, STOFF, STOFF2, LEDER)[i % 4], wk, seg=3)
            s.wehen(None); c = t(.5, .98) + vor * .006; s.stein(c, .014, wb, STOFF); [s.cord([c, c + X * x + Z * -.055 + vor * .006, c + X * x * 1.5 - Z * .10 + vor * .004], .0046, STOFF, wb, seg=4) for x in (-.022, .018)]
        s.darauf(); P = s.quer(-.112, nk - .055, .136, z + .032, .015); n = len(P) # ein Strang Garn quer über die Brust
        for k, m in enumerate((STOFF, STOFF2, LEDER, STOFF, SEIL)[:5 if not voll else 4]): s.cord([q + Vector(((k - 2) * .0078, -.004 * cos((k - 2) * .8) + .0025 * sin(i * .9 + k * 2), (k - 2) * .0050)) for i, q in enumerate(P)][::1 if not voll else 2], .0058, m, wb, seg=4)
        i = n * 6 // 10; q = P[i]; T = (P[i + 1] - P[i - 1]).normalized(); s.dreh(q, [(.022, -.014), (.025, 0), (.022, .014)], LEDER, wb, 9, T)
        i = n * 4 // 10; c = P[i] + vor * .012; d = Vector((.0, -1, .25)).normalized(); s.dreh(c, [(.034, -.006), (.036, .004), (.027, .020), (.012, .028), (.001, .030)], STOFF if voll else LEDER, wb, 11, d); a_, b_ = d.orthogonal().normalized(), None; b_ = d.cross(a_) # Nadelkissen
        for k in range(8 if not voll else 4): t = k * 2.4; r = .006 + .021 * ((k * .29) % 1); e = (d + (a_ * cos(t) + b_ * sin(t)) * .55).normalized(); o = c + (a_ * cos(t) + b_ * sin(t)) * r + d * .020; s.cord([o, o + e * .030], .0012, SILBER, wb, seg=3); s.stein(o + e * .031, .0040, wb, (KRISTALL, GOLD, STOFF2)[k % 3])
        for k, a in enumerate((-.24, -.44, -.64, -.84, -1.04, -1.24) if not voll else (-.50, -.72, -.94)): # Garnrollen am Gürtel, jede für eine andere Naht
            o, c, d, q = s.ort(g, a, z - .006, z - .062 - .016 * (k % 2), .024, .1); W1 = w(c); wf = lambda p, W1=W1: W1; m = (STOFF, LEDER, SEIL, KRISTALL, STOFF, STOFF2)[k]; s.dreh(c, [(.004, -.034), (.021, -.033), (.021, -.027), (.0165, -.024), (.0180, 0), (.0165, .024), (.021, .027), (.021, .033), (.004, .034)], HOLZ, wf, 9); s.dreh(c, [(.0175, -.024), (.0205, -.010), (.0205, .010), (.0175, .024)], m, wf, 10); s.cord([c + Z * .032, o], .0024, SEIL, h, seg=3)
        o, c, d, q = s.ort(g, .58, z - .006, z - .110, .016, .12); W2 = w(c); wg = lambda p: W2; s.cord([o + q * .005, c + Z * .055], .0044, STOFF, h, seg=4) # Schere am Band
        for sd in (1, -1): s.ringe(c + q * sd * .019 + Z * .038, q, Z, .0165, .0036, s.rand, wg, 11); s.blattklinge(c + q * sd * .010 + Z * .022, -Z - q * sd * .13, d, .120, .0085, wg, SILBER, 0, .0014, 5, zier=False, rim=None)
        s.stein(c - Z * .010 + d * .006, .0062, wg, s.rand)
        o, c, d, q = s.ort(g, 1.18, z - .008, z - .125, .052, .2); W3 = w(c); wj = lambda p: W3; R = .050 if not voll else .044; s.dreh(c, [(R * sin(clamp(i / 7, .02, .98) * pi), -R * cos(i / 7 * pi)) for i in range(8)], STOFF, wj, 11) # das große Knäuel im Netz
        for k in range(5 if not voll else 3): e = Vector((sin(k * 1.9), cos(k * 1.3), sin(k * 2.7 + 1))).normalized(); x_ = e.orthogonal().normalized(); s.ringe(c + e * R * .25, x_, e.cross(x_), R * 1.0, .0036, (STOFF2, STOFF, SEIL)[k % 3], wj, 16, 3)
        for k in range(3): t = k * 2.09; s.cord([c + (d * cos(t) + q * sin(t)) * R * 1.08 + Z * .004, c + (d * cos(t) + q * sin(t)) * R * .75 + Z * R * .85, o], .0030, LEDER, h, seg=3)
        L = [c + d * R * .9, c + d * R * 1.1 - Z * .05]; [L.append(g(lerp(1.18, .40, t), z - .19 - .075 * sin(t * pi), .026)) for t in (.15, .32, .50, .68, .85, 1)]; s.cord(bogenlinie(*L, n=3), .0024, LICHT, w, seg=3) # ein Faden, der schon etwas hält
    def bk_garn(s):
        """Das Haar mit Garn gebunden, zwei Nadeln stecken darin"""
        P = s.stirnband(s.zt - .046, 0, STOFF, neig=.020); w = s.KOPF
        for k, m in enumerate((STOFF, STOFF2, LEDER)): s.cord([P(a, .0065 * (k - 1) + .0035 * sin(a * 8 + k * 2.1), .005 + .003 * cos(a * 8 + k * 2.1)) for a in [i / 46 * 2 * pi for i in range(46)]], .0040, m, w, True, 4)
        for a, dz in ((1.05, .004), (1.28, .002)): c = P(a, dz, .012); e = Vector((-.25, -.62, .72)).normalized(); s.cord([c - e * .045, c + e * .055], lambda t: .0021 * (1.1 - .7 * t), SILBER, w, seg=4); s.stein(c - e * .047, .0044, w, KRISTALL)
        c = P(-1.75, 0, .012); s.stein(c, .0105, w, STOFF); [s.cord([c, c + Vector((-.010 - .008 * k, .012, -.040)), c + Vector((-.008 - .014 * k, .022, -.085 + .015 * k))], .0032, (STOFF, STOFF2)[k], w, seg=4) for k in (0, 1)]
    # ---- Schattenweberin: Spitze aus einem Netz, das sie selbst zerrissen hat
    def b_netz(s, g, voll):
        z = s.taille - .010; w = s.skirt_w; nk = s.B['neck_01'].z; h = lambda q: s.HUEFT(q) if q.z > s.taille - .05 else s.skirt_w(q); wk = s.mantel_w; X, Z = Vector((1, 0, 0)), Vector((0, 0, 1)); rnd = random.Random(21)
        F, a1 = s.schulterkragen(voll, False, .262 if not voll else .230); n = 22 if not voll else 14; hoch = lambda q: Vector((q.x * .5, (q.y - .03) * .5, .25)).normalized() * .004; weg = {(1, 3), (2, 3), (2, 2), (9, 3), (15, 3), (15, 2), (16, 3)}; f = lambda u, v: (lambda q: q + hoch(q))(Vector(F(u % 1 if not voll else clamp(u), v)))
        s.wehen(lambda q: .18 * smooth(.10, .24, abs(q.x))); s.grid(lambda u, v: Vector(F(u, v * .62)), 32 if not voll else 22, 4, STOFF2, wk, closed=not voll, su=.8, sv=.12, edge=lambda u, v: .1)
        for k in range(n + (1 if voll else 0)): lang = 1. if k % 2 == 0 else .86; s.cord([f(k / n, lerp(.04, lang, i / 7)) for i in range(8)], lambda t: .0030 * (1.1 - .4 * t), SILBER, wk, seg=3)
        for r, v in enumerate((.30, .52, .74, .95)): # die Bögen hängen zwischen den Speichen; wo sie gerissen sind, bleiben Enden
            for k in range(n):
                P = [f((k + t) / n, v - .075 * sin(t * pi)) for t in (0, .25, .5, .75, 1)]
                if (k, r) in weg: s.cord(P[:2] + [P[1] - Z * .030], .0022, SILBER, wk, seg=3); continue
                s.cord(P, .0025, SILBER, wk, seg=3)
                if r == 3 and k % 2 == 0: q = f((k + .0) / n, 1.); W0 = wk(q); s.stein(q - Z * .006, .0062, lambda p, W0=W0: W0, KRISTALL)
        s.wehen(None); a0 = .30 # Schleppe aus Netz über dem Rock
        s.wehen(lambda q: .35 * smooth(z - .05, z - .6, q.z)); m = 16 if not voll else 5
        for sd, br in ((0, 0),) if not voll else ((1, .85), (-1, .85)):
            A = lambda t: lerp(a0 + .35, 2 * pi - a0 - .35, t) if not voll else sd * lerp(.40, .40 + br, t); top = z - .020; merk = {}
            def N(t, v):
                a = A(t); r = 0
                for i in range(int(v * 12) + 1): r = max(r - .004, g(a, lerp(top, .22, i / 12), .012).xy.length)
                return Vector((sin(a), -cos(a), 0)) * max(r, g(a, lerp(top, .22, v), .012).xy.length) + Z * lerp(top, .22, v)
            for k in range(m + 1): e = (.97, .70, .86, .58)[k % 4]; s.cord([N(k / m, lerp(0, e, i / 9)) for i in range(10)], lambda t: .0030 * (1.1 - .5 * t), SILBER, h, seg=3); (k % 2 or not voll) and s.stein(N(k / m, e) - Z * .005, .0062, h, KRISTALL if k % 2 else SILBER)
            for r, v in enumerate((.14, .27, .41, .56)):
                for k in range(m):
                    if (k * 5 + r * 3) % 11 == 0 or r == 3 and k % 4 == 3: continue
                    s.cord([N((k + t) / m, v + .050 * sin(t * pi)) for t in (0, .33, .67, 1)], .0023, SILBER, h, seg=3)
        s.wehen(None)
        for x, zu in ((-.052, .40), (.036, .52)) if not voll else ((0, .46),): f2, W = s.bahn(x, .024, z - .004, zu, STOFF2, .018, 2, 14, rim=SILBER, rim_r=.0018, spitz=.05, wind=.9) # Streifen gelöster Seide
        for k, a in enumerate((.62, .84, 1.06) if not voll else (.70, .92)): # Gift in kleinen Flaschen
            o, c, d, q = s.ort(g, a, z - .006, z - .068 - .018 * (k % 2), .020, .08); W1 = w(c); wf = lambda p, W1=W1: W1; s.dreh(c, [(.002, -.034), (.014, -.026), (.0165, -.006), (.0080, .012), (.0065, .026)], KRISTALL, wf, 8); s.dreh(c, [(.0085, .022), (.0095, .030), (.004, .038)], SILBER, wf, 7); s.cord([c + Z * .034, o], .0024, SILBER, h, seg=3)
        c = g(0, z, .022); s.edelstein(c, Vector((0, -1, .05)), .017, s.HUEFT, 1.4)
    def bs_netz(s):
        """Links zwei schmale dunkle Blätter, rechts nichts: Dort lag früher das Zeichen"""
        s.p = 2; s.schale(3, LEDER, .92, .004, spitz=.07, nv=7); s.einseitig(1); s.p = 3

# ================= Netz mit allen Angaben =================
def verdeckung(V, N, baeume, n=18, weit=.11):
    """Wie viel Himmel sieht eine Ecke: dunkle Fugen zwischen den Lagen"""
    rnd = random.Random(1); R = []
    while len(R) < n:
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        if .1 < d.length < 1: R.append(d.normalized())
    out = []
    for p, nn in zip(V, N):
        o = p + nn * .0025; t = 0.
        for d in R:
            d = (d + nn * 1.05).normalized()
            for b in baeume:
                h = b.ray_cast(o, d, weit)
                if h[0] is not None: t += 1 - (h[3] / weit) ** .8; break
        out.append(1 - t / n)
    return out
def fertig(s, name):
    """Netz aus s.teil: UV0 Muster in Kacheln, UV1 Randabstand und Werkstoff, Farbe (Verdeckung, Glut, Adern, Wind)"""
    t = s.teil; me = bpy.data.meshes.new(name); me.from_pydata(t.v, [], t.f); me.polygons.foreach_set('use_smooth', t.smooth); me.update()
    baum = BVHTree.FromPolygons(t.v, t.f); ao = verdeckung(t.v, [v.normal.copy() for v in me.vertices], [baum] + ([s.all] if s.arm else [])); UV, UW, C, F = [], [], [], []
    for f, m, uv, hl in zip(t.f, t.m, t.uv, t.haut):
        k = FELD[m]; g = KACHEL[k]; e, b = GLUT.get(m, ((0, 0),) * 4)[s.p - 1]; F.append(k)
        for i, q in zip(f, uv): UV += [q[0] * g, q[1] * g]; UW += [min(q[2], .2) * 10, k + .5]; C += [ao[i], e, b, t.we[i]]
    a = me.uv_layers.new(name='UVMap'); a.uv.foreach_set('vector', UV); a = me.uv_layers.new(name='Rand'); a.uv.foreach_set('vector', UW); a = me.color_attributes.new(name='Farbe', type='FLOAT_COLOR', domain='CORNER'); a.data.foreach_set('color', C)
    a = me.attributes.new('feld', 'INT', 'FACE'); a.data.foreach_set('value', F); me.color_attributes.active_color = me.color_attributes['Farbe']; me.color_attributes.render_color_index = 0
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if s.arm:
        for i, w in enumerate(t.w):
            tot = sum(w.values()) or 1
            for n, x in w.items(): (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([i], x / tot, 'ADD')
        o.parent = s.arm; m = o.modifiers.new('Skelett', 'ARMATURE'); m.object = s.arm
    return o
def beiwerkteile(s, n):
    """Alle Zeichenteile einer Klasse als Netze"""
    g = GRUND[n]; O = []; b = g.get('beiwerk'); s.art = n
    if not b: return O
    for voll in (False, True): s.neu(3); s.sparsam = True; s.beiwerk(n, voll); O.append(fertig(s, 'beiwerk_voll' if voll else 'beiwerk'))
    for vor, name in (('bs_', 'schulter'), ('bk_', 'kopf')):
        if hasattr(s, vor + b): s.neu(3); getattr(s, vor + b)(); O.append(fertig(s, name))
    s.sparsam = False; return O
def dreiecke(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)

PLAETZE = dict(helm=('helm_', ('platte', 'leder', 'tuch')), schultern=('schultern', ('platte', 'leder', 'tuch')), ruestung=('ruestung', ('platte', 'leder', 'tuch')), handschuhe=('handschuhe', ('platte', 'leder', 'tuch')), guertel=('guertel_', ('platte', 'leder', 'tuch')), stiefel=('stiefel_', ('platte', 'leder', 'tuch')), umhang=('umhang_', ('segel', 'feder', 'pelz')))
def stueck(s, platz, form, p):
    """Baut ein Stück an den Körper s und gibt das Netz zurück"""
    s.neu(p); getattr(s, PLAETZE[platz][0])(form); return fertig(s, f'{platz}_{form}_{p}')
def haarhuelle(s, umhang):
    """Alles, worauf langes Haar liegen muss: Rüstung, hoher Kragen, Umhang"""
    if not hasattr(s, '_kh'):
        alt, p = s.teil, s.p; s.neu(4); s.kragen(STOFF2, 13, .165, None, 2); s.stehkragen(.11); s._kh = BVHTree.FromPolygons(s.teil.v, s.teil.f); s.neu(p); s.teil = alt
    return [s.panzerhuelle(), s._kh] + ([s.umhanghuelle()] if umhang else [])
TON = {STOFF2: (.10, .03), STOFF: (.6625, .325), LEDER: (.575, .25), DUNKEL: (.60, .5875)} # helle bis dunkle Flecken in T_Haar_farbe
def haar_lang(s, laenge, umhang=False, helm=False, seite=0., zopf=0):
    """Das Haar wird im Nacken zusammengenommen, damit es in jeden Kragen passt. Darunter fällt es offen über den Rücken,
    über einem Umhang als geflochtener Zopf. seite rückt es neben den Köcher, zopf = Stärke, dann ist es immer ein Zopf."""
    if not laenge: return
    me = s.hair.data; nk = s.B['neck_01']; hz = s.B['Head'].z; zg = nk.z + (.055 if helm else .118); yn = nk.y - .005; hue = haarhuelle(s, umhang)
    for v in me.vertices: # Nacken schmal, Strähnen vor den Ohren bleiben
        q = v.co
        if q.y > s.cy - .008 and q.z < zg + .075: k = smooth(zg + .075, zg - .01, q.z); d = Vector((q.x, q.y - yn, 0)); l = d.length; v.co = q - d * (1 - min(1, .068 / max(l, .01))) * k
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(v.co.z for v in f.verts) < nk.z + .03], context='FACES'); bm.to_mesh(me); bm.free()
    y0 = max([v.co.y for v in me.vertices if abs(v.co.z - zg) < .03 and abs(v.co.x) < .04] or [yn + .07]) - .006; n = 44; L = (.30 + laenge * .55) if umhang else (.24 + laenge * .75); z1 = zg - L
    def lauf(x0, x1, auf, br, fall=.30): # Linie, die vom Nacken über Kragen und Rücken fällt wie ein Seil
        P = []
        for i in range(n + 1):
            t = i / n; z = lerp(zg, z1, t); x = lerp(x0, x1, smooth(0, .55, t)); y = y0 if i < 3 else -9
            for h in hue:
                for dx in (-br, 0, br):
                    q = h.ray_cast(Vector((x + dx, .6, z)), Vector((0, -1, 0)))[0]
                    if q is not None and q.y < .42 and i >= 3: y = max(y, q.y + auf)
            P.append([x, y if y > -1 else y0, z])
        for _ in range(60): # nur nach außen glätten
            for i in range(1, n): P[i][1] = max(P[i][1], (P[i - 1][1] + P[i + 1][1]) / 2 - .0004)
        for i in range(4, n + 1): P[i][1] = max(P[i][1], P[i - 1][1] - L / n * fall) # hängt, statt dem Hohlkreuz zu folgen
        return [Vector(q) for q in P]
    alt, pr = s.teil, s.p; s.neu(1)
    def w(q): a = smooth(hz + .02, hz - .12, q.z); b = smooth(hz - .06, hz - .20, q.z); return {'Head': 1 - a, 'neck_01': a * (1 - b), 'spine_03': a * b}
    if umhang or zopf:
        zd = zopf or 1.; M = lauf(0, seite, .021 * zd, .02)
        if zopf: M[0] += Vector((0, -.034, .022)); M[1] += Vector((0, -.022, .014)); M[2] += Vector((0, -.010, .006)) # wächst aus dem Nacken
        dick = lambda t: .0128 * zd * (1 - .45 * t) * smooth(-.04, .05, t)
        zs = (24 if helm else 28) if umhang and hasattr(s, 'eigenhaar') else 60 # unter Helm und Umhang ist kaum etwas davon zu sehen
        for k in range(3):
            C = []
            for i in range(zs + 1): t = i / zs; j = min(n - 1, int(t * n)); q = M[j].lerp(M[j + 1], t * n - j); ph = 2 * pi * k / 3 + t * L / (.052 * zd) * pi; e = (1 - .45 * t) * zd; C.append(q + Vector((.0140 * e * sin(ph), .0075 * e * sin(2 * ph), 0)))
            s.cord(C, dick, LEDER if zopf and k == 1 else STOFF, w, seg=5)
        e = M[-1]; [s.cord([e + Vector((0, 0, h)) + Vector((cos(a) * .0105, sin(a) * .0105, 0)) for a in [i / 10 * 2 * pi for i in range(10)]], .0032, STOFF, w, True, 4) for h in (.004, -.002)]
        for k in range(5 if zs > 24 else 3): a = k * (1.257 if zs > 24 else 2.094); s.cord([e + Vector((cos(a) * .010 * sin(t * 2.4) * 1.3, sin(a) * .010 * sin(t * 2.4), -.075 * t)) for t in [i / 7 for i in range(8)]], lambda t: (.0062 * (1 - t) ** .6 + .0004) * zd, STOFF2 if zopf else STOFF, w, seg=5)
    else:
        for r_, m, b0 in ((0, 6, .021), (1, 7, .019)): # zwei Lagen gewölbter Strähnen
            for k in range(m):
                o = (k - (m - 1) / 2) / ((m - 1) / 2); M = lauf(o * .038 + seite * .3, o * .088 + seite * .7, .010 + .009 * r_, .008, .10); M[0].y -= .024; M[1].y -= .010; M[2].y -= .003; le = 1 - .16 * abs(o) - .10 * ((k * 7 + r_ * 3) % 4) / 3
                def f(u, v):
                    t = v * le; j = min(n - 1, int(t * n)); q = M[j].lerp(M[j + 1], t * n - j); x = (u - .5) * 2; g = b0 * smooth(-.05, .08, v) * (.75 + .5 * sin(min(1, v * 1.35) * pi * .5)) * (1 - smooth(.60, 1, v) ** 1.6 * .97); return q + Vector((x * g + .010 * sin(v * 7 + k * 1.9) * v, .011 * (1 - x * x) * (g / b0) - .004, 0))
                s.grid(f, 4, 20, STOFF, w)
        for ph in (0, pi): s.cord([Vector((seite * .3 + sin(a) * (.050 + .003 * cos(a * 9 + ph)), y0 - .004 + cos(a) * (.022 + .003 * cos(a * 9 + ph)), zg - .012 + .006 * sin(a * 9 + ph) + .010 * cos(a * 2))) for a in [i / 54 * 2 * pi for i in range(54)]], .0058, STOFF, w, True, 5) # geflochtenes Band
    bm = bmesh.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.verify(); uv = bm.loops.layers.uv.active; gr = {x: (s.hair.vertex_groups.get(x) or s.hair.vertex_groups.new(name=x)).index for x in ('Head', 'neck_01', 'spine_03')}; ober = [f for f in bm.faces if all(v.co.z > hz + .06 and v.co.y > s.cy for v in f.verts)] or list(bm.faces); u0 = ober[len(ober) // 2].loops[0][uv].uv.copy(); N = []
    for q, ww in zip(s.teil.v, s.teil.w):
        v = bm.verts.new(q); N.append(v)
        for x, y in ww.items():
            if y > .001: v[dl][gr[x]] = y
    for f, m in zip(s.teil.f, s.teil.m):
        try: g = bm.faces.new([N[i] for i in f])
        except ValueError: continue
        g.smooth = True
        for l in g.loops: l[uv].uv = TON[m] if hasattr(s, 'eigenhaar') else u0
    for v in list(bm.verts)[:-len(N)]:
        if v.co.z < zg + .08: # der Nacken folgt derselben Aufteilung wie der Zopf
            for x, y in w(v.co).items(): v[dl][gr[x]] = y
    bm.to_mesh(me); bm.free(); me.update(); s.teil = alt; s.p = pr
def haut_teil(s, ohne_haende, arme=False):
    """Nur Kopf und Hals, dazu die Hände, wenn kein Handschuh sie deckt"""
    s.haut_beschneiden(lambda s, i: s.dom[i].startswith(('Head', 'neck') + (() if ohne_haende else HAENDE)) or (arme and s.dom[i].startswith(('upperarm', 'lowerarm', 'clavicle'))) and abs(s.bv[i].x) > s.B['upperarm_l'].x - .06 or (s.bv[i].z > s.B['neck_01'].z - .03 and abs(s.bv[i].x) < .11))
