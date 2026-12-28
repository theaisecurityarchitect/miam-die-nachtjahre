"""Bausatz für Akt IX, Halle 16: E_ Nandemar bei Nacht (Jahr 3012). Derselbe Tempel wie G_ (glutzeit_tempel.py), vierhundert Jahre später:
Die Schalen sind aus, über ihnen liegen Netze, Fenster und Türen sind vernagelt, an den Brettern stehen Kreidestriche für jede überstandene Nacht. Am Rand liegt geschichtetes Holz, noch kalt.
blender -b --factory-startup -P nachtjahre_nandemar.py [-- [Ziel ORDNER] [Teilnamen] [Bild | Szene nandemar | Szene nandemar_kampf]]   Ablauf und Stoffe: nachtjahre_werk.py
Feuerpunkte (Höhe über dem Ursprung): Glutschrein .95, FeuerstossBrand 1.15, Feuerkorb 1.62, Feuerbecken 1.12."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nachtjahre_werk import *
ALT = {'Glut': 'Kohle', 'Glutrinne': 'Kohle', 'Fenster': 'Leere', 'Goldtuch': 'Asche', 'Banner': 'Asche', 'Gruentuch': 'Seil'} # was vor vierhundert Jahren brannte und blühte
STEIN, GOLD, HOLZ = 'Schuppenstein', 'Tempelgold', 'Stollenholz'

# ---------------------------------------------------------------- Wände
def E_WandA(): # Schuppenrelief, einige Schuppen fehlen, zwei Drachen des Frieses sind abgeschlagen; Kreide am Stein
    G.tempelwand(71, gold=.05, weg=(2,)); [drachlein(flach_(M(-.66 + k * .33, WY - .006, 3.54 if k % 2 else 3.05)), .58, VORN, GOLD, k, .06) for k in (0, 1, 3)]
    r = random.Random(4); riss_ = [(.98, 2.70), (.70, 2.30), (.78, 1.95), (.52, 1.62), (.60, 1.30)]; karten([[(a[0] - w, WY - .105, a[1]), (b[0] - w, WY - .105, b[1]), (b[0] + w, WY - .105, b[1]), (a[0] + w, WY - .105, a[1])] for a, b in zip(riss_, riss_[1:]) for w in (.018,)], 'Ruine')
    quader(.74, .030, .50, 'Ruine', M(-.42, WY - .085, 1.14)); kreide(-.72, 1.44, 17, WY - .108, 2); kreide(-.72, 1.21, 13, WY - .108, 5)
def E_WandB(): # vernagelte Tür, dahinter wacht jemand: ein Spalt Licht zwischen den Brettern
    u = umriss(0, .40, .62, 1.75, 2.70, 5); G.tempelwand(72, [u], ('Leere',), .22, (.62, 3.74), False); G.lanzette_(u); karten([((-.40, .312, .62), (.44, .312, .66), (.44, .312, 2.30), (-.40, .312, 2.24))], 'Fenster')
    [bohle((x, .25, .40), (x, .25, 2.98 - abs(x) * .9), .235, .05, HOLZ, int(x * 9) + 20, .006) for x in (-.50, -.255, .0, .25, .50)]; verschlag(-.80, .80, .62, 2.62, 5, -.02, 3); bohle((-.78, -.06, .60), (.74, -.06, 2.30), .15, .04, 'Eiche', 7); kreide(-.40, 1.38, 14, -.125, 3, .17); flammenzeichen(M(0, WY - .10, 3.20), .60, GOLD, .035)
    lanze(1.30, .050, 'Eiche', M(-.72, -.20, .03, 0, 5, 8), .035, 0, 3)
def schalennetz(z, r, mx=None, saat=0, tief=.13):
    """Netz, über eine Schale gezogen: in der Mitte liegt es auf, ringsum ist es verklebt."""
    q = random.Random(saat); m = mx or Matrix(); W = [i / 12 * 2 * pi for i in range(13)]; Z = [q.uniform(.10, .26) for _ in range(12)]; hoch = lambda e: z + .05 * (1 - e * e)
    def F_(u, v): a = u * 2 * pi; k = int(u * 12) % 12; e = v * 1.25; return m @ Vector((r * min(e, 1.03) * cos(a), r * min(e, 1.03) * sin(a), hoch(min(1, e)) if e <= 1.001 else z - Z[k]))
    bm = bmesh.new(); mi = bm.verts.new(m @ Vector((0, 0, hoch(0)))); R = [[bm.verts.new(m @ Vector((r * g * cos(a), r * g * sin(a), hoch(g) if g <= 1 else z - Z[i]))) for i, a in enumerate(W[:-1])] for g in (.5, 1.0, 1.04)]
    [bm.faces.new((mi, R[0][i], R[0][(i + 1) % 12])) for i in range(12)]; [bm.faces.new((a[i], b[i], b[(i + 1) % 12], a[(i + 1) % 12])) for a, b in zip(R, R[1:]) for i in range(12)]; bm.verts.index_update(); K = [(0, 0)] + [(g * cos(a), g * sin(a)) for g in (.5, 1.0, 1.4) for a in W[:-1]]; o = ab(bm, 'Netz', None, True); me = o.data; me.uv_layers.new(name='UVMap'); b = me.uv_layers.new(name='NetzUV')
    for l in me.loops: x, y = K[l.vertex_index]; b.data[l.index].uv = (.5 + x * .34, .5 + y * .34)
    [rohr([m @ Vector((r * g * cos(a), r * g * sin(a), hoch(g) + .006 if g <= 1 else z - q.uniform(.16, .34))) for g in (.02, .5, 1.0, 1.05)], .0075, 'Kokon', 3) for a in W[:-1:2]]; rohr([m @ Vector((r * .55 * cos(a), r * .55 * sin(a), hoch(.55) + .005)) for a in W], .006, 'Kokon', 3)
    [rohr([m @ Vector((r * 1.02 * cos(a), r * 1.02 * sin(a), z - .02)), m @ Vector((r * 1.35 * cos(a + .1), r * 1.35 * sin(a + .1), z - q.uniform(.45, .7)))], .005, 'Nachtseide', 3) for a in (.5, 2.4, 4.3)]
def E_WandNische(): # die Opfernische: Schalen aus und zugesponnen, davor hat jemand trotzdem Brot gelegt
    u = umriss(0, .92, .56, 1.55, 2.55, 5); G.tempelwand(73, [u], ('Fahne',), .30, (.62, 3.74), False); G.lanzette_(u, WY, .058); flammenzeichen(M(0, .385, 1.62), 1.15, GOLD, .035); quader(1.46, .40, .10, STEIN, M(0, .06, .82)); quader(1.48, .014, .032, GOLD, M(0, -.142, .855)); [G.lanze(.34, .09, STEIN, M(x, -.06, .84, 0, 0, 180), .05, -.2, 4) for x in (-.52, 0, .52)]
    a = len(H.teile); opferschale(M(0, .06, .92), .20, 'glut'); opferschale(M(-.42, .02, .92), .125, 'glut'); opferschale(M(.42, .04, .92), .13, None); um(ALT, a); schalennetz(1.115, .205, M(0, .06, 0), 3)
    netztuch(lambda s, t: Vector((lerp(-.60, .60, s) * (1 - .30 * t), WY - .03 + .10 * sin(pi * s) * sin(pi * t), lerp(1.30, 3.35, t))), 5, 5); [faden([(s * .56, WY - .06, z), (s * -.1, WY + .06, z + .75)], .006, 'Kokon', 3, .08, 4) for s, z in ((-1, 1.5), (1, 1.9), (1, 2.3))]
    [dreh([(.026, 0), (.024, h), (0, h + .004)], 6, 'Asche', M(x, -.06, .92)) for x, h in ((-.21, .07), (.20, .05), (.60, .09))]; dreh([(0, -.12), (.050, -.07), (.056, .03), (0, .12)], 7, 'Eiche', M(.26, -.09, .955, 20, 0, 90))
def E_WandBruch(): # die Bresche, mit allem verrammelt, was im Haus war
    r = random.Random(64); u = [(.50, -.06, .10), (.80, -.26, .20), (1.15, -.18, .36), (1.5, -.40, .28), (1.95, -.30, .46), (2.4, -.46, .32), (2.75, -.22, .42), (3.1, -.16, .16), (3.45, .02, .10)]; G.tempelwand(74, [u], ('Leere',), .20, (.62, 3.74), False)
    verschlag(-.72, .70, .72, 2.95, 5, .02, 8, schraeg=11); bohle((-.66, -.30, .02), (-.18, .02, 2.55), .14, .12, 'Eiche', 4); bohle((.62, -.30, .02), (.30, .02, 2.30), .13, .12, 'Eiche', 6)
    m = M(.02, -.13, .02, 4, -7); quader(.86, .06, 1.02, 'Eiche', m); [quader(.90, .03, .09, 'Eiche', m @ M(0, -.045, z)) for z in (.10, .84)]; kreide(-.32, .52, 21, 0, 9, .17, m @ M(0, -.034, 0)) # ein Tisch, hochkant
    [splitter(r.uniform(.07, .13), STEIN, M(r.uniform(-.8, .8), r.uniform(-.36, -.20), .05, k * 50), k) for k in range(6)]; sack(M(-.62, -.22, 0, 20)); sack(M(.68, -.20, 0, -14, 0, 0, .9))
def sack(m, mat='Seil', saat=0):
    bm = bmesh.new(); n = 8; R = [[bm.verts.new((x * cos(a), y * sin(a), z + .015 * sin(a * 3 + saat))) for a in [i / n * 2 * pi for i in range(n)]] for x, y, z in ((.19, .13, 0), (.25, .17, .10), (.22, .15, .24), (.10, .07, .33), (.05, .04, .36), (.09, .07, .42))]; [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for a, b in zip(R, R[1:]) for i in range(n)]; bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return ab(bm, mat, m, True)
def E_WandNiedrig(): # Brüstung zur Kamera hin, eine Zinne fehlt, dort liegt Holz bereit
    leiste(.50, .30, .27, 0, STEIN); leiste(.40, .10, .27, .42, STEIN); quader(2.0, .30, .14, STEIN, M(0, .27, .29)); quader(2.0, .012, .026, GOLD, M(0, .066, .455)); [zinne(-.75 + k * .5, .27, .50, .225, .46, .13) for k in (0, 1, 3)]; [zinne(-.5 + k * .5, .30, .50, .15, .24, .10) for k in (0,)]
    [scheit((.10 + e, .20 + .11 * k, .575 + z), (.42 + e, .20 + .11 * k + .01, .575 + z), .052, saat=k, seg=5) for k, e, z in ((0, .0, 0), (1, .02, 0), (0, .03, .09))]

# ---------------------------------------------------------------- Boden: dieselben Platten wie 2600, nur dunkler vom Ruß
E_BodenA, E_BodenB, E_BodenC = [(lambda f, n: (f, setattr(f, '__name__', n))[0])((lambda q: lambda: q())(q), n) for q, n in ((G.G_BodenA, 'E_BodenA'), (G.G_BodenB, 'E_BodenB'), (G.G_BodenC, 'E_BodenC'))]
def E_BodenD(): # zwei gesprungene Platten und eine Aschewehe; liegt in jeder Drehung richtig, anders als die Rinne G_BodenD
    boden_([[(-1, -1), (0, -1), (0, -.28), (-.42, 0), (-1, 0)], [(0, -.28), (0, 0), (-.42, 0)], [(0, -1), (1, -1), (1, 0), (0, 0)], [(-1, 0), (0, 0), (0, 1), (-1, 1)], [(0, 0), (1, 0), (1, .38), (.30, 1), (0, 1)], [(1, .38), (1, 1), (.30, 1)]], 4); aschehaufen(.42, .30, .022, M(.36, -.42, 0, 30), 3, 'Aschegrund', 5)
def E_BodenSiegel(): G.G_BodenSiegel()

# ---------------------------------------------------------------- Säulen, Becken, Feuer
def E_Pfeiler(): # der Drache um die Säule, das Netz reicht ihm bis zum Hals
    G.G_Pfeiler(); um(ALT); [rohr(weich([(.30 * cos(a), .30 * sin(a), z), (.42 * cos(a + .7), .42 * sin(a + .7), z + .34), (.27 * cos(a + 1.5), .27 * sin(a + 1.5), z + .8)]), .0075, 'Kokon', 3) for a, z in ((0, 2.3), (1.3, 2.6), (2.6, 2.2), (3.9, 2.7), (5.2, 2.4))]
def E_PfeilerBruch(): G.G_PfeilerBruch(); um(ALT)
def E_Saeule(): # Kandelaber, erloschen und zugesponnen
    G.G_Saeule(); um(ALT); schalennetz(2.775, .285, None, 5)
def E_Feuerbecken(): G.G_Feuerbecken()
def kaltasche(r, z, n, saat, mat='Kohle'): q = random.Random(saat); [splitter(q.uniform(.045, .085), mat if q.random() < .7 else 'Aschegrund', M(e * cos(k * 2.4), e * sin(k * 2.4), z + q.uniform(-.01, .015), k * 50), k + saat) for k in range(n) for e in (r * math.sqrt((k + .3) / n),)]
def E_SchaleKalt(): # Feuerbecken ohne Glut, gleiche Maße: darüber passt E_Schalennetz
    G.G_Feuerbecken(); um({'Glut': 'Kohle'}); aschehaufen(.24, .24, .05, M(0, 0, 1.075), 4, 'Aschegrund', 4)
def E_Schalennetz(): schalennetz(1.145, .44, None, 1) # nur das Netz, Ursprung wie E_Feuerbecken
def E_Feuerkorb(): # mannshoher Eisenkorb für den Endkampf, die Glut liegt bei 1.45 m
    for k in range(4): m = M(0, 0, 0, k * 90 + 45); rohr([m @ Vector(p) for p in weich([(0, -.62, .02), (0, -.34, .55), (0, -.20, .95), (0, -.40, 1.30), (0, -.46, 1.66)])], lambda t: .036 * (1.2 - .4 * t), 'Eisen', 5); dreh([(.09, 0), (.07, .05), (.03, .07)], 6, 'Eisen', m @ M(0, -.62, 0)); lanze(.30, .055, GOLD, m @ M(0, -.455, 1.58), .016, .12, 4)
    [ring(q, z, d, 'Eisen', 16, 4) for q, z, d in ((.24, .80, .020), (.36, 1.20, .022), (.44, 1.50, .026))]; dreh([(0, 1.10), (.30, 1.13), (.34, 1.17), (0, 1.20)], 12, 'Eisen')
    for k in range(12): a = k * pi / 6; rohr([(.31 * cos(a), .31 * sin(a), 1.15), (.38 * cos(a), .38 * sin(a), 1.26), (.44 * cos(a), .44 * sin(a), 1.50)], .012, 'Eisen', 3)
    q = random.Random(2); [scheit((-.30 * cos(a), -.30 * sin(a), 1.24 + z), (.30 * cos(a + .2), .30 * sin(a + .2), 1.30 + z), .055, 'Kohle', k, None, 5) for k, (a, z) in enumerate(((.3, 0), (1.5, .04), (2.5, .10), (.9, .16)))]; glutbett(.27, 1.40, 14, 5, None, .72, (.055, .085))
def stoss(brand=False):
    """Der Holzstoß des Rings: Kreuzlage auf Feldsteinen, darüber ein Kegel aus langen Scheiten. 1.9 m breit, 1.75 m hoch."""
    q = random.Random(12); R, S_ = ('Kohle', None) if brand else ('Rinde', 'Eiche')
    for k in range(11): a = k / 11 * 2 * pi; splitter(q.uniform(.13, .19), 'Bergfels', M(.98 * cos(a), .98 * sin(a), .06, k * 40, 0, 0, (1.1, 1, .8)), k)
    for lage in range(3):
        for i in range(5):
            x = -.52 + .26 * i; l = .72 - .06 * lage - abs(x) * .25; z = .12 + lage * .165; p = (Vector((x, -l, z)), Vector((x + q.uniform(-.04, .04), l, z + .01))); p = p if lage % 2 == 0 else tuple(Vector((v.y, v.x, v.z)) for v in p); scheit(*p, .083 * q.uniform(.88, 1.08), R, k + lage * 7 + i, S_)
    n = 9 if brand else 12; spitz = 1.38 if brand else 1.72
    for k in range(n): a = k / n * 2 * pi + q.uniform(-.1, .1); u = .74 if k % 2 else .58; h = spitz * q.uniform(.82, 1.02); scheit((u * cos(a), u * sin(a), .10 if k % 2 else .56), (-.05 * cos(a), -.05 * sin(a), h), .066 * q.uniform(.85, 1.15), R, k + 30, S_, 6)
    if brand:
        glutbett(.80, .13, 26, 6, None, .75, (.07, .12)); glutbett(.42, .62, 16, 9, None, .85, (.07, .12)); aschehaufen(1.10, 1.10, .05, M(), 4, 'Aschegrund', 8)
        for k in range(8): a = k * 2.4; e = .30 + .05 * (k % 4); karten([[Vector((e * cos(a), e * sin(a), .34 + .07 * k)) + Vector(v) for v in ((-.05, 0, -.08), (.05, 0, -.08), (.02, 0, .10), (-.03, 0, .09))]], 'Glut', None, (cos(a), sin(a), 0))
    else:
        for k in range(14): a = k * 2.4; e = .50 + .28 * (k % 3) / 2; rohr([(e * cos(a), e * sin(a), .40), (e * .45 * cos(a + .2), e * .45 * sin(a + .2), .98 + .08 * (k % 3))], .012, 'Seil', 3) # Reisig
        [lanze(.26, .05, 'Seil', M(.55 * cos(a), .55 * sin(a), .58, grad(a) + 90, 0, 24), .02, 0, 2) for a in (.2, 1.4, 2.7, 3.9, 5.3)]; ring(.36, 1.02, .016, 'Seil', 12, 4)
def E_Feuerstoss(): stoss()
def E_FeuerstossBrand(): stoss(True)
def E_Holzstapel(): # tragbar, .62 breit: Ursprung unten in der Mitte, zwei Seilschlaufen
    r = .058
    for k, (x, z) in enumerate([(-.18 + .12 * i, r) for i in range(4)] + [(-.12 + .12 * i, r + .104) for i in range(3)] + [(-.06 + .12 * i, r + .208) for i in range(2)]): scheit((x, -.31 + .02 * (k % 3), z), (x + .005, .31 - .02 * (k % 2), z), r * (.92 + .05 * (k % 3)), saat=k)
    for y in (-.15, .15): rohr([(x, y, z) for x, z in ((-.24, .03), (-.225, .11), (-.12, .29), (0, .345), (.12, .29), (.225, .11), (.24, .03), (0, -.002), (-.24, .03))], .012, 'Seil', 4); rohr(weich([(-.06, y, .33), (0, y * .7, .44), (.06, y, .33)]), .012, 'Seil', 4)
def E_Glutschrein(): # der alte Hausherd, darauf ein Kegel aus Scheiten, darunter liegt Glut bereit; ringsum die Bank
    G.G_Glutschrein(); um({'Goldtuch': 'Asche'}); q = random.Random(3)
    for k in range(9): a = k / 9 * 2 * pi; scheit((.33 * cos(a), .33 * sin(a), .42), (-.03 * cos(a), -.03 * sin(a), 1.12 * q.uniform(.86, 1.04)), .048 * q.uniform(.9, 1.15), 'Rinde', k, 'Eiche', 5)
    ring(.17, .80, .012, 'Seil', 9, 3)

# ---------------------------------------------------------------- Tore
def E_Bogentor(): # derselbe Bogen; rechts und links lehnen die ausgehängten Läden, oben hängt ein zerrissenes Netz
    G.G_Bogentor(); [verschlag(-.26, .26, .05, 2.0, 4, 0, 5 + s, naegel=False, mx=M(s * 2.36, -.44, 0, 0, -6)) for s in (-1, 1)]; [bohle((s * 2.36 + x, -.43, .02), (s * 2.36 + x, -.20, 2.05), .08, .035, 'Eiche', 9, .004) for s in (-1, 1) for x in (-.15, .15)]; [kreide(-.20, z, n, -.030, n, .13, M(s * 2.36, -.44, 0, 0, -6)) for s, z, n in ((-1, .75, 9), (1, 1.72, 10))]
    for s in (-1, 1): netztuch(lambda u, v, s=s: Vector((s * lerp(2.0, .25, u) , -.12 + .05 * sin(u * pi), lerp(2.30 + 1.95 * u ** .7, max(2.4, .3 + 2.3 + 1.72 * sin(math.acos(min(1, lerp(2.0, .25, u) / 2.06))) ** 1.1), v))), 6, 3, uv=(.0, .5, .5, 1) if s < 0 else (1, .5, .5, 1))
    [faden([(s * 2.02, -.22, 2.9), (s * .5, -.22, 4.25)], .008, 'Kokon', 3, .10, 6) for s in (-1, 1)]; [faden([(x, -.21, 4.3 - .25 * abs(x)), (x + .02, -.22, l)], .006, 'Kokon', 3) for x, l in ((-.7, 3.5), (.45, 3.75), (1.2, 3.3))]
def E_Siegeltuer(): # das Tor zum alten Tempel, von außen verrammelt: drei Balken, sehr viele Striche
    G.G_Siegeltuer(); um(ALT)
    for z, w in ((.72, 1.5), (1.40, -2), (3.02, 1)): bohle((-1.72, -.19, z - w * .03), (1.72, -.19, z + w * .03), .24, .13, 'Eiche', int(z * 9), .010); [quader(.10, .16, .30, 'Eisen', M(x, -.18, z - .03)) for x in (-1.45, 1.45)]
    kreide(-1.34, .66, 23, -.262, 7, .13); kreide(-1.30, 1.32, 27, -.262, 8, .14); kreide(-1.2, 2.98, 25, -.262, 9, .13)
    netztuch(lambda u, v: Vector((lerp(-1.0, 1.0, u), -.13 - .06 * sin(pi * u) * sin(pi * v), lerp(1.15, 3.15, v))), 5, 5)
def E_Siegelring(): # Halbrund und Säulengang, leer; vor der großen Flamme aus Gold hängt ein einziges, sehr großes Netz
    G.G_Siegelring(); um(ALT); cy, y = -1.36, 2.20; a = len(H.teile)
    netztuch(lambda u, v: Vector((lerp(-1.75, 1.75, u), y - .62 - .16 * sin(pi * u) * sin(pi * v), lerp(3.05, 7.05, v))), 8, 8); rad(M(0, y - .66, 5.10), 1.95, 14, 6, .014, 'Kokon', 6); [faden([(s * 1.55, y - .66, z), (s * x, y - .3, zz)], .013, 'Kokon', 4, .08, 5) for s in (-1, 1) for z, x, zz in ((6.0, 3.0, 5.72), (4.4, 2.9, 4.9), (3.4, 2.6, 3.2))]; spinne(M(.62, y - .74, 5.7, 0, 0, 24), .62, 'Basalt', 'Basalt', 'Nachtseide')
    for w0, w1, z in ((15, 40, 2.1), (62, 78, 2.1), (102, 118, 2.1), (140, 165, 2.1)): # zwischen den Säulen Bretter
        for k in range(4): p, q = [Vector((3.50 * cos(radians(w)), cy + 3.50 * sin(radians(w)), z + .18 + k * .42 + e)) for w, e in ((w0, .04 * (k % 2)), (w1, .05 * ((k + 1) % 2)))]; bohle(p, q, .19, .04, HOLZ, k + int(w0), .008)
    [aschehaufen(.5, .3, .05, M(x, z_, h, w), k, 'Aschegrund', 5) for k, (x, z_, h, w) in enumerate(((1.2, .62, .80, 30), (-1.9, .35, 1.2, 140)))]

# ---------------------------------------------------------------- Beiwerk
def E_Kokon(): # Barrikade aus Hausrat: Truhe, Säcke, ein Rad
    quader(.86, .46, .44, 'Eiche', M(-.12, .18, 0, 8)); [quader(.05, .48, .46, 'Eisen', M(-.12, .18, 0, 8) @ M(x, 0, 0)) for x in (-.30, .30)]; quader(.90, .50, .05, 'Eiche', M(-.12, .18, .44, 8)); sack(M(-.30, .16, .49, 30)); sack(M(.14, .20, .49, -20, 0, 0, .85), 'Asche', 1); sack(M(.52, .06, 0, 40)); sack(M(-.62, -.20, 0, 5, 0, 0, .9), 'Asche', 2)
    m = M(.16, -.24, .44, 6, -14); rohr([m @ Vector((.42 * cos(a), 0, .42 * sin(a))) for a in [i / 14 * 2 * pi for i in range(15)]], .035, 'Eiche', 5); [rohr([m @ Vector((.40 * cos(a), 0, .40 * sin(a))), m @ Vector((-.40 * cos(a), 0, -.40 * sin(a)))], .020, 'Eiche', 4) for a in (.3, 1.35, 2.4)]; dreh([(.075, -.06), (.075, .06)], 7, 'Eisen', m @ M(0, 0, 0, 0, 90))
def E_Netz(): # gespanntes Netz, 2 m breit, hängt wie G_Netz in 2.9 m Höhe
    netztuch(lambda u, v: Vector((-1 + 2 * u, -.03 - .20 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2), lerp(-.80, 1.10, v))), 6, 6); [faden([(0, -.12, .15), p], .006, 'Kokon', 3, .04, 4) for p in ((-1, 0, 1.05), (1, 0, 1.1), (-.98, 0, -.55), (.95, 0, -.75), (.1, 0, 1.15))]; [faden([(x, -.02, z), (x + .03, -.05, z - l)], .005, 'Nachtseide', 3) for x, z, l in ((-.55, -.5, .6), (.35, -.6, .45), (.7, -.4, .7))]
def E_Gras(): # Asche, Späne, ein Stummel Kreide
    aschehaufen(.22, .16, .018, M(-.04, .05, 0), 2, 'Aschegrund', 4); r = random.Random(9); [quader(r.uniform(.05, .11), .02, .008, 'Eiche', M(r.uniform(-.24, .24), r.uniform(-.24, .24), .006, r.uniform(0, 180), 0, r.uniform(-8, 8))) for k in range(8)]; [splitter(.022, 'Kohle', M(r.uniform(-.2, .2), r.uniform(-.2, .2), .012), k) for k in range(4)]; dreh([(.010, -.03), (.010, .03)], 5, 'Bleich', M(.12, -.10, .012, 30, 90))
def E_Schutt(): # geschichteter Holzstoß am Rand, kalt und ordentlich, 1.7 m breit; ein Fell gegen den Regen
    q = random.Random(5); [bohle((x, -.34, .04), (x, .34, .04), .10, .08, 'Eiche', int(x * 5) + 9) for x in (-.62, .62)]; [bohle((s * .82, y, 0), (s * .84, y, 1.02), .07, .07, 'Eiche', 6 + s) for s in (-1, 1) for y in (-.18, .18)]
    for k in range(5):
        for i in range(8 - k % 2): x = -.68 + (i + .5 * (k % 2)) * .194; scheit((x, -.33 + q.uniform(-.05, .05), .17 + k * .166), (x, .33 + q.uniform(-.04, .04), .17 + k * .166), .092 * q.uniform(.86, 1.06), saat=k * 11 + i, seg=5)
    bm = bmesh.new(); V = [[bm.verts.new((x, y, .985 + .05 * sin(x * 5) - 1.5 * max(0, abs(y) - .30) - .05 * abs(x))) for x in [-.55 + i * .22 for i in range(6)]] for y in (-.46, -.28, 0, .28, .44)]; [bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])) for a, b in zip(V, V[1:]) for i in range(5)]; ab(bm, 'Leder', None, True)
def E_Grab(): G.G_Grab(); um({**ALT, 'Glut': 'Kohle'}); netztuch(lambda u, v: Vector((lerp(-.52, .52, u), lerp(-.95, .70, v), .86 + .16 * sin(pi * v) * sin(pi * u) - .30 * (abs(2 * u - 1) > .99))), 6, 5)
def E_Banner(): # verblichen und zerschlissen, die Flamme hält noch
    rohr([(0, 0, 0), (0, .01, 1.3), (0, 0, 2.55)], .028, 'Eiche', 6); [ring(.034, z, .012, GOLD, 6, 4) for z in (.9, 1.0, 2.1)]; rohr([(-.42, -.02, 2.26), (0, -.05, 2.30), (.42, -.02, 2.22)], .022, GOLD, 5); [flammenzeichen(M(0, y, 2.42, w), .50, GOLD, .03) for y, w in ((-.012, 0), (.012, 180))]; tuch(.74, 1.40, 'Fahne', M(0, .02, 2.26), .34, 2, 3.1); flammenzeichen(M(0, -.115, 1.36), .74, GOLD, .015)
def E_Rinne(): G.G_Rinne() # für den Kampfplatz: dieselben acht Rinnen, kalt
def E_Haus(): # Tempelturm, die Fenster zu, kein Rauch
    G.G_Haus(); um(ALT); [verschlag(x - .32, x + .32, 4.68, 5.55, 3, .06, int(x + 5), naegel=False) for x in (-1, 0, 1)]; [verschlag(-.24, .24, .02, .58, 2, 0, k, naegel=False, mx=M(0, 1.5, 0) @ M(0, 0, 6.45, k * 45 + 22.5) @ M(0, -.96, 0)) for k in (0, 1, 7)]
def E_HausB(): # Pilgerhaus: Läden vernagelt, hinter einem ein Spalt Licht
    G.G_HausB(); um({k: v for k, v in ALT.items() if k != 'Fenster'}); [verschlag(x - .38, x + .38, 4.0, 5.38, n, .06, int(x * 3 + 7), naegel=False, d=.05) for x, n in ((-.86, 4), (0, 6), (.86, 5))]
    m = {'Fenster': 'Leere'}; f = [o for o in H.teile if o.data.materials[0].name == 'Fenster']; f[-1].data.materials[0] = bpy.data.materials['Leere'] if len(f) > 1 else f[-1].data.materials[0]

# ---------------------------------------------------------------- Zusatzteile
def E_Tuer(): # freistehendes Bauteil vor eine Wand: Haustür mit Steinrahmen, vernagelt, 1.7 m breit, 2.55 m hoch, Rückseite bei y = 0
    a, b = 1.55, 2.30; P = [(x, z) for x, z in spitzbogen(.60, a, b, 6)]; keile([[[(x, y, z) for x, z in P] for y in (-.05, -.005)]], 'Leere'); [bohle((x, -.085, .02), (x, -.085, 2.20 - abs(x) * 1.15), .225, .05, HOLZ, int(x * 9) + 12, .006) for x in (-.47, -.235, 0, .235, .47)]
    rohr([(x, -.09, z) for x, z in spitzbogen(.70, a, b + .14, 7)], .105, STEIN, 6); rohr([(x, -.19, z) for x, z in spitzbogen(.70, a, b + .14, 7)], .020, GOLD, 4); [quader(.28, .30, .22, STEIN, M(s * .71, -.12, 0)) for s in (-1, 1)]; quader(1.70, .36, .07, STEIN, M(0, -.17, 0))
    verschlag(-.80, .80, .34, 2.02, 4, -.225, 6); bohle((-.72, -.262, .42), (.74, -.262, 1.90), .16, .04, 'Eiche', 8); kreide(-.52, .47, 22, -.252, 3, .15); kreide(-.44, 1.30, 19, -.262, 4, .15); kreide(-.40, 1.72, 11, -.256, 8, .13); flammenzeichen(M(0, -.17, 2.36), .34, GOLD, .03)
def E_BeckenLeer(): # Becken der Großen Flamme, erloschen: gleiche Maße wie G_Becken, innen nur Asche und ein Rest vom letzten Netz
    G.G_Becken(); weg_(lambda c, m, d: m in ('Kohle', 'Glut') and c.z > .3); dreh([(1.77, .50), (1.3, .50), (.7, .54), (0, .56)], 24, 'Aschegrund', None, .02, 5); r = random.Random(8); [splitter(r.uniform(.07, .16), 'Kohle' if k % 4 else STEIN, M(q * cos(k * 2.4), q * sin(k * 2.4), .53, k * 50), k) for k in range(26) for q in (1.62 * math.sqrt((k + .5) / 26),)]
    W = lambda u, v: Vector((lerp(-1.95, .7, u), lerp(-1.75, 1.75, v) * (1 - .25 * u), 0)); netztuch(lambda u, v: W(u, v) + Vector((0, 0, .84 + (.06 if W(u, v).length > 1.7 else -.16 * sin(pi * u)))), 7, 7); [faden([(2.0 * cos(a), 2.0 * sin(a), .82), (1.95 * cos(b), 1.95 * sin(b), .82)], .009, 'Kokon', 3, .10, 6) for a, b in ((2.2, 4.1), (2.7, 4.9), (1.6, 3.5), (3.3, 5.4))]

# ---------------------------------------------------------------- Musterräume
def himmel(): licht(0, 0, 0, (.32, .46, 1), 1.05, 'SUN', (46, 0, 28)); licht(0, 0, 0, (.35, .45, .9), .30, 'SUN', (62, 0, -140))
WAENDE = ('WandA', 'WandB', 'WandA', 'WandNische', 'WandBruch', 'WandB', 'WandA', 'WandNische', 'WandB')
def szene(L, pfad):
    S_ = raum(L, WAENDE); r = random.Random(3); S_('BodenSiegel', 9, 8, 0, 1, -.04); S_('Glutschrein', 9, 8); S_('Pfeiler', 4, 14, 100); S_('PfeilerBruch', 14, 4); S_('Saeule', 4, 4, 20); S_('Pfeiler', 14, 14, 200); S_('Grab', 16.3, 8.4, -90); S_('Kokon', 16.9, 11.5, -90); S_('Schutt', 5.6, 16.6, 0); S_('Schutt', 16.8, 5.6, -90); S_('Banner', 7.4, 16.6, -20); S_('Banner', 12.7, 16.6, -30)
    S_('Feuerstoss', 12.4, 10.6, 20); S_('FeuerstossBrand', 5.2, 9.2); S_('Holzstapel', 10.8, 11.6, 40); S_('Holzstapel', 7.0, 10.3, -20); S_('Feuerbecken', 1.4, 14); S_('SchaleKalt', 14.6, 1.6); S_('Schalennetz', 14.6, 1.6); S_('SchaleKalt', 15.2, 16.4); S_('Schalennetz', 15.2, 16.4); [S_('Gras', r.uniform(1, 17), r.uniform(1, 17), k * 60) for k in range(8)]; S_('Netz', 17.4, 13, -90, 1, 2.9); S_('Netz', 3, 17.4, 0, 1, 2.9)
    flamme(9, 8, .85, .9, 420); flamme(5.2, 9.2, 1.15, 1.7, 1500); flamme(1.4, 14, 1.12, .85, 420); licht(9, 20, 3, (1, .6, .3), 180); warnkreis(13.2, 7.0, 1.7); figur(8.3, 5.2); figur(10.5, 12.8, 0, 'Banner'); himmel(); spielkamera((9.6, 10.6, 0), 21, pfad, himmel=(.010, .014, .034))
def szene_kampf(L, pfad):
    S_ = G.setzer(L); r = random.Random(7); q = lambda i: i * 2 - 13; [S_(r.choice(('BodenA', 'BodenA', 'BodenB', 'BodenC')), q(i), q(j), r.randrange(4) * 90) for i in range(14) for j in range(14)]; [(S_(WAENDE[i % 9], q(i), 14), S_(WAENDE[(i * 2 + 3) % 9], 14, q(i), -90)) for i in range(14)]; S_('Siegelring', 0, 11.2); S_('BeckenLeer', 0, 0); S_('Pfeiler', 14, 14)
    for k in range(8):
        for e in range(4): a = radians(k * 45); d = 3.25 + e * 2; S_('Rinne', -d * sin(a), d * cos(a), k * 45)
    for k in range(4): a = radians(k * 90 + 22); S_('Pfeiler', 7 * cos(a), 7 * sin(a), k * 72); b = radians(k * 90 + 67); S_('Feuerkorb', 8.2 * cos(b), 8.2 * sin(b), 0); flamme(8.2 * cos(b), 8.2 * sin(b), 1.55, 1.2, 900)
    S_('Tuer', 13.6, 3, -90); S_('Holzstapel', 5, 1); warnkreis(-3.5, -3.8, 2.4); figur(2.6, -3.4); himmel(); spielkamera((1.2, 3.4, 0), 30, pfad, himmel=(.010, .014, .034))
if __name__ == '__main__': lauf('E_', globals(), {'nandemar': szene, 'nandemar_kampf': szene_kampf})
