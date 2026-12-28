"""Bausatz für Akt IX, Halle 17: V_ die Halle der Spiegel (Jahr 3038). Natürliche Höhle aus schwarzem Kristall, knöcheltiefes, stilles Wasser.
Der Weg ist mit den Bannern von Nárendur und Sornion gesteckt, je tiefer, desto öfter liegt eines im Wasser. Gleiche Maße und Namen wie G_ und D_.
blender -b --factory-startup -P nachtjahre_spiegel.py [-- [Ziel ORDNER] [Teilnamen] [Bild | Szene spiegel | Szene spiegel_kampf]]   Ablauf und Stoffe: nachtjahre_werk.py
Lichtpunkte (Höhe über dem Ursprung): Saeule 2.55, Lichtstuetze 1.30 (Mitte der Laterne), Feuerbecken 1.12. Glutschrein: fünf Kerzen, vorn und seitlich (siehe dort)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nachtjahre_werk import *
FELS, KR, FA, KA, WAS = 'Spiegelgrund', 'Spiegelkristall', 'Spiegelfacette', 'Spiegelkante', 'Spiegelwasser'

# ---------------------------------------------------------------- Kristall: große glatte Flächen, jede gebrochene Kante ist ein eigener schmaler Streifen aus Spiegelkante
def flaechen(L, mx=None):
    """Ein Netz aus [(Stoff, Punkte)], von außen gegen den Uhrzeigersinn."""
    bm = bmesh.new(); N = {}; S = []; v = lambda p: N.setdefault(tuple(round(c, 5) for c in p), None) or N.__setitem__(tuple(round(c, 5) for c in p), bm.verts.new(p)) or N[tuple(round(c, 5) for c in p)]
    for mat, P in L:
        V = list(dict.fromkeys(v(p) for p in P))
        if len(V) < 3 or bm.faces.get(V): continue
        if mat not in S: S.append(mat)
        bm.faces.new(V).material_index = S.index(mat)
    o = ab(bm, S[0], mx); [o.data.materials.append(bpy.data.materials[m]) for m in S[1:]]; return o
def kristall(mx, r, h, saat=0, n=6, mat=KR, spitz=.26, unter=.0, schief=.35, platt=1.):
    """Sechskant mit ungleichen Flächen und schräger Spitze, Fuß im Ursprung. platt < 1 macht eine Tafel daraus. Ab 13 cm Radius sind die Kanten gebrochen, etwa jede zweite leuchtet schwach."""
    q = random.Random(saat * 7 + 3); W = [i / n * 2 * pi + q.uniform(-.20, .20) for i in range(n)]; R = [r * q.uniform(.84, 1.14) for _ in range(n)]; s = Vector((q.uniform(-1, 1) * r * schief, q.uniform(-1, 1) * r * schief * platt, h)); k = min(h * spitz, r * 2.4); fein = r >= .13 and mat == KR; e = min(max(r * .055, .009), .017) / 2 / r
    E = [(w + d, q_) for w, q_ in zip(W, R) for d in ((-e, e) if fein else (0,))]; n = len(E); A = [Vector((q_ * cos(w), q_ * sin(w) * platt, -unter)) for w, q_ in E]; B = [Vector((q_ * .93 * cos(w), q_ * .93 * sin(w) * platt, h - k * (1 - .5 * (cos(w) * s.x + sin(w) * s.y) / r))) for w, q_ in E]; k2 = q.random() < .4; C = [b.lerp(s, min(.2, e * 2 * r / (s - b).length)) for b in B] if fein else B; L = []
    for i in range(n):
        j = (i + 1) % n; kante = fein and i % 2 == 0; m = (KA if q.random() < .5 else FA) if kante else FA if mat == KR and q.random() < .22 else mat; L.append((m, (A[i], A[j], B[j], B[i])))
        if fein: L.append((KA if k2 else FA, (B[i], B[j], C[j], C[i])))
        L.append((KA if kante else FA if mat == KR and q.random() < .45 else mat, (C[i], C[j], s)))
    return flaechen(L, mx)
def strebe(a, b, r, saat=0, n=6, mat=KR, **k): a, b = Vector(a), Vector(b); d = b - a; return kristall(Matrix.Translation(a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), r, d.length, saat, n, mat, **k)
def scherben(n, x0, x1, y0, y1, saat, a=.04, b=.10, mat=KR, z=.02):
    r = random.Random(saat); [kristall(M(r.uniform(x0, x1), r.uniform(y0, y1), z, r.uniform(0, 360), r.uniform(60, 100)), q * .5, q * 2.2, k + saat, 4, mat, platt=.4) for k in range(n) for q in (r.uniform(a, b),)]
def stutzen(ab_, g=1.05):
    """Schneidet alles ab, was seitlich über das Feld hinausragt, und schließt den Schnitt."""
    for o in H.teile[ab_:]:
        for s in (-1, 1):
            if max(v.co.x * s for v in o.data.vertices) <= g: continue
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(s * g, 0, 0), plane_no=(s, 0, 0), clear_outer=True); V = [v for v in bm.verts if abs(v.co.x - s * g) < 1e-4]
            if len(V) > 2:
                c = sum((v.co for v in V), Vector()) / len(V); V.sort(key=lambda v: math.atan2(v.co.z - c.z, v.co.y - c.y)); f = bm.faces.new(V); f.normal_update()
                if f.normal.x * s < 0: f.normal_flip()
            bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=.0005); bm.to_mesh(o.data); bm.free()

# ---------------------------------------------------------------- Gestalten: still, unscharf (weiter Hof, kleiner Kern), immer hinter dunklem Glas
def kopf(x, z, neig=0., b=.036, h=.056): c, s = cos(radians(neig)), sin(radians(neig)); return [(x + u * c + v * s, z - u * s + v * c) for u, v in ((-.020, -h * 1.45), (.020, -h * 1.45), (.020, -h * .9), (b * .75, -h * .62), (b, h * .05), (b * 1.45, h * .72), (b * .92, h * .55), (b * .55, h * .95), (0, h * 1.10), (-b * .55, h * .95), (-b * .92, h * .55), (-b * 1.45, h * .72), (-b, h * .05), (-b * .75, -h * .62), (-.020, -h * .9))]
def leib(arm=(1, 1), breit=1., links=.17, rechts=.19): # Schultern, Ellbogen, schmale Mitte, Rock bis zum Boden; der Saum läuft in Zipfel aus
    E_ = lambda s, da, w: [(s * .040, .838), (s * .085, .812), (s * .112, .780), (s * .122, .700), (s * .140, .600), (s * .108, .545), (s * .074, .520), (s * .082, .450), (s * .108, .300), (s * w * .85, .120), (s * w, .015)] if da else [(s * .040, .838), (s * .085, .812), (s * .108, .780), (s * .088, .700), (s * .070, .600), (s * .066, .530), (s * .082, .450), (s * .108, .300), (s * w * .85, .120), (s * w, .015)]
    return [(x * breit, z) for x, z in E_(1, arm[0], rechts) + [(.10, .050), (.03, .0), (-.06, .045), (-.11, .005)] + E_(-1, arm[1], links)[::-1]]
GESTALT = { # Höhe 1, Schauseite -Y
 'wartet': [leib(), kopf(.010, .918, 10)], # steht, die Hände vor dem Leib, der Kopf leicht geneigt
 'kniet': [[(-.31, .0), (-.33, .03), (-.25, .080), (-.165, .115), (-.190, .200), (-.165, .320), (-.135, .430), (-.075, .500), (-.010, .525), (.032, .495), (.046, .430), (.085, .345), (.140, .262), (.128, .228), (.070, .245), (.050, .215), (.120, .190), (.205, .145), (.232, .080), (.215, .0)], kopf(.052, .580, 38, .038, .058)], # von der Seite, das Haupt gesenkt
 'lauscht': [leib((0, 1)), kopf(-.026, .914, -16), [(.070, .800), (.108, .775), (.140, .690), (.172, .655), (.196, .735), (.222, .770), (.226, .842), (.208, .862), (.186, .842), (.180, .775), (.160, .722), (.128, .752), (.100, .700)]], # eine Hand flach am Glas, das Ohr daneben
 'wacht': [leib((1, 0), 1.12, .15, .17), kopf(.010, .918, -4, .040, .060), [(-.222, .0), (-.204, .0), (-.196, 1.02), (-.176, 1.075), (-.205, 1.200), (-.234, 1.075), (-.214, 1.02)], [(-.090, .800), (-.135, .760), (-.185, .690), (-.228, .690), (-.228, .640), (-.180, .630), (-.090, .690)]]} # einer vom Heer, auf den Speer gestützt
def weite_(P, d):
    """Schiebt den Umriss um d nach außen."""
    P = [Vector(p) for p in P]; f = sum(a.x * b.y - b.x * a.y for a, b in zip(P, P[1:] + P[:1])); s = 1 if f > 0 else -1; Q = []
    for i, p in enumerate(P): a, b = (p - P[i - 1]).normalized(), (P[(i + 1) % len(P)] - p).normalized(); n = Vector((a.y + b.y, -a.x - b.x)) * s; n = n.normalized() if n.length > .2 else Vector((a.y, -a.x)) * s; Q.append(p + n * d)
    return [tuple(q) for q in Q]
def gestalt(mx, g, art, tief=.012): # Hof hinten, Kern vorn
    for k, (d, mat) in enumerate(((.016, 'Spiegelschein'), (-.006, FA))): karten([[(x * g, -tief * k - .002 * i, z * g) for x, z in weite_(P, d)] for i, P in enumerate(GESTALT[art])], mat, mx)
def tafel(x0, z, w, h, y, tief, art=None, g=2., dx=0., dz=.10):
    """Glatte Scheibe in Knospenform, dahinter ein flacher Schacht im Kristall. Ganz hinten steht jemand."""
    P = [(x0 + x, q + z) for x, q in ((-w * .80, 0), (w * .80, 0), (w, h * .22), (w * .94, h * .66), (w * .45, h * .90), (0, h), (-w * .52, h * .88), (-w * .96, h * .62), (-w, h * .20))]; m = Vector((x0, 0, z + h * .45)); R = weite_(P, .020); A = weite_(P, .12); K = list(zip(range(len(P)), list(range(1, len(P))) + [0]))
    karten([[(x, y + tief, q) for x, q in P]], KR); karten([[(x, y, q) for x, q in P]], 'Spiegelglas')
    for i, j in K: a, b = P[i], P[j]; c = Vector(((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2)); karten([[(a[0], y, a[1]), (b[0], y, b[1]), (b[0], y + tief, b[1]), (a[0], y + tief, a[1])]], KR, None, tuple(m - c))
    karten([[(P[i][0], y, P[i][1]), (P[j][0], y, P[j][1]), (R[j][0], y + .004, R[j][1]), (R[i][0], y + .004, R[i][1])] for i, j in K], KA); karten([[(R[i][0], y + .004, R[i][1]), (R[j][0], y + .004, R[j][1]), (A[j][0], y + .26, A[j][1]), (A[i][0], y + .26, A[i][1])] for i, j in K], FA)
    if art: gestalt(M(x0 + dx, y + tief - .010, z + dz), g, art, min(.05, tief * .25))

WSP = .03 # Höhe des Wasserspiegels über dem Boden
def saum(P, z=WSP + .004, b=.016, zu=False): # heller Strich, wo Stein und Kristall aus dem stillen Wasser steigen
    P = [Vector(p) for p in P]; Q = []; P = P + P[:1] if zu else P
    for a, c in zip(P, P[1:]): d = (c - a).normalized(); n = Vector((d.y, -d.x)) * b; Q.append([(p.x, p.y, z) for p in (a, c, c + n, a + n)])
    karten(Q, KA, None, (0, 0, 1))
def kranz(r, n, x=0, y=0): saum([(x + r * cos(a), y + r * sin(a)) for a in [i / n * 2 * pi for i in range(n)]], zu=True)
# ---------------------------------------------------------------- Wände: gewachsener schwarzer Kristall, unten ein schmaler Sockel aus Stein. An den Rändern x = ±1 immer dasselbe Profil
def kristallwand(L, saat, eben=False):
    """Rückfläche aus wenigen großen Facetten, davor die Kristalle L: x, y, z, Neigung vor, Neigung seitlich, Drehung, Radius, Länge, platt."""
    r = random.Random(saat); H_ = 4.46; X = (-1, -.36, .30, 1); Z = (0, 1.4, 3.0, H_); Y = [[.18 if eben or i in (0, 3) or j in (0, 3) else .18 - r.uniform(.02, .14) for i in range(4)] for j in range(4)]; F_ = []
    for j in range(3):
        for i in range(3): a, b, c, d = [(X[u], Y[v][u], Z[v]) for u, v in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; F_ += [(KR, (a, b, c)), (KR, (a, c, d))]
    F_ += [(KR, ((-1, .18, H_), (1, .18, H_), (1, .62, H_), (-1, .62, H_))), (KR, ((1, .62, 0), (-1, .62, 0), (-1, .62, H_), (1, .62, H_))), (KR, ((-1, .62, 0), (-1, .18, 0), (-1, .18, H_), (-1, .62, H_))), (KR, ((1, .18, 0), (1, .62, 0), (1, .62, H_), (1, .18, H_)))]; flaechen(F_)
    keile([[[(x, y, z) for y, z in ((-.18, -.12), (-.16, .06), (-.02, .17), (.40, .17), (.40, -.12))] for x in (-1, 1)]], FELS); saum([(-1, -.165), (1, -.165)]); n = len(H.teile); [kristall(M(x, y, z, 0, rx, ry) @ M(0, 0, 0, w), q, h, saat * 20 + k, 6, KR, platt=p) for k, (x, y, z, rx, ry, w, q, h, p) in enumerate(L)]; stutzen(n)
def drusen(L, saat=0): [kristall(M(x, y, z, k * 47, rx, ry), r, h, saat + k) for k, (x, y, z, rx, ry, r, h) in enumerate(L)] # x, y, z, Neigung nach vorn, zur Seite, Radius, Länge
def V_WandA(): # drei mächtige Säulen, Fläche an Fläche
    kristallwand(((-.56, .16, -.1, 0, -1.5, 10, .56, 4.30, .62), (.16, .20, -.1, 0, 1.5, -8, .52, 4.86, .66), (.72, .12, -.1, 1.5, 3, 24, .44, 3.35, .70), (.40, -.10, -.1, 5, 6, 12, .19, 1.55, .9), (-.90, -.08, -.1, 4, -5, 30, .17, 1.05, .9), (.86, .30, 2.6, 0, 2, 0, .30, 2.05, .7)), 1)
def V_WandB(): # schräg gewachsene Tafeln; in der untersten Fläche kniet jemand
    kristallwand(((-.80, .25, -.1, 0, 8, 6, .46, 4.70, .60), (-.10, .27, 1.3, 0, 11, -8, .50, 3.35, .55), (.62, .18, -.1, 1, 9, 10, .42, 3.50, .62), (.80, .02, -.1, 3, 12, 0, .24, 1.70, .8), (.52, .30, 2.4, 0, 9, 0, .36, 2.20, .6), (-.92, -.10, -.1, 5, 7, 20, .15, .90, .9)), 2); tafel(-.14, .20, .52, 2.05, -.36, .30, 'kniet', 1.60, .06, .12)
def V_WandNische(): # hohe Scheibe zwischen zwei Säulen; ganz hinten wartet jemand, der nicht im Raum steht
    kristallwand(((-.90, .14, -.1, 0, -1, 8, .34, 4.10, .85), (.90, .14, -.1, 0, 1, 20, .33, 4.55, .85), (.04, .28, 2.6, 0, 1, 0, .50, 2.12, .60), (-.58, .16, 2.5, 0, 6, 12, .30, 1.95, .7), (.74, -.24, -.1, 4, 7, 0, .15, .95, .9), (-.78, -.26, -.1, 4, -7, 0, .13, .70, .9)), 3); tafel(0, .20, .58, 3.05, -.36, .30, 'wartet', 2.15, 0, .12)
def V_WandBruch(): # aufgesprungene Druse, davor liegt, was hineingezogen wurde
    kristallwand(((-.86, .16, -.1, 0, -1, 10, .36, 4.40, .85), (.88, .16, -.1, 0, 1, 14, .36, 4.05, .85), (.10, .22, 3.35, 0, -3, 0, .46, 1.36, .6), (-.50, .20, 3.0, 0, 5, 0, .30, 1.55, .7)), 4, True); r = random.Random(5); karten([[(.62 * sin(a), .150, 1.85 - 1.72 * cos(a)) for a in [i / 14 * 2 * pi for i in range(14)]]], 'Leere')
    for k in range(15): a = k / 15 * 2 * pi + .2; x, z = .60 * sin(a), 1.85 - 1.72 * cos(a); strebe((x * 1.10, .14, z), (x * r.uniform(.34, .62), r.uniform(-.24, -.04), 1.85 + (z - 1.85) * r.uniform(.62, .84)), r.uniform(.11, .18), k + 40)
    scherben(6, -.7, .8, -.42, -.20, 6); schild(M(.52, -.30, .30, -16, 24, 28), 'Eisen', GOLD, GOLD, .26, .54); helm_(M(-.42, -.36, .10, 40, 30, 70))
def helm_(m, g=1.): # leerer Helm mit Nasensteg und hohem Kamm
    m = m @ M(s=g); dreh([(.125, -.10), (.135, 0), (.115, .10), (.060, .18), (0, .22)], 9, 'Eisen', m); dreh([(.110, -.098), (0, -.02)], 9, 'Leere', m); lanze(.34, .040, GOLD, m @ M(0, .10, .10, 0, -14), .010, -.3, 4); quader(.024, .02, .13, GOLD, m @ M(0, -.135, -.09))
def V_WandNiedrig(): # Felsrand zur Kamera hin, höchstens .96 hoch
    bm = bmesh.new(); X = [-1, -.9, -.6, -.3, 0, .3, .6, .9, 1]; r = random.Random(3); K = [((.02, 0), (.05, .22), (.12, .40), (.30, .47), (.50, .42), (.52, 0))]; V = [[bm.verts.new((x, y + (r.uniform(-.05, .05) if 0 < i < 8 and i not in (1, 7) and 0 < j < 5 else 0), z + (r.uniform(-.07, .08) if 0 < i < 8 and i not in (1, 7) and 0 < j < 5 else 0))) for j, (y, z) in enumerate(K[0])] for i, x in enumerate(X)]
    [bm.faces.new((a[j], a[j + 1], b[j + 1], b[j])) for a, b in zip(V, V[1:]) for j in range(5)]; [bm.faces.new(v) for v in (V[0], V[-1])]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ab(bm, FELS, None, True)
    saum([(-1, .015), (1, .015)]); drusen([(-.78, .28, .30, 4, -12, .13, .58), (-.50, .30, .30, -4, 6, .16, .66), (-.16, .26, .30, 8, -8, .10, .44), (.24, .30, .30, 2, 14, .15, .60), (.55, .28, .30, 6, -10, .11, .50), (.84, .30, .30, -2, 8, .14, .62)], 50)

# ---------------------------------------------------------------- Boden: große Kristallplatten, Oberkante 0. Die Fugen treffen jede Kachelkante genau in der Mitte, darum laufen sie in jeder Drehung weiter und das Raster verschwindet. Darüber liegt V_Wasser
RAND = [(1.002 * x, 1.002 * y) for x, y in ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))]
def fugen(L, z=.0025, b=.013):
    Q = []
    for a, c in L: a, c = Vector(a), Vector(c); d = (c - a).normalized(); n = Vector((-d.y, d.x)) * b; Q.append([(p.x, p.y, z) for p in (a - n, c - n, c + n, a + n)])
    karten(Q, KR, None, (0, 0, 1))
def platte(): karten([[(x, y, 0) for x, y in RAND]], FELS, None, (0, 0, 1)); quader(2.02, 2.02, .03, KR, M(0, 0, -.115))
def senke(P, tief): # P: acht Punkte, je einer zu jedem Punkt in RAND; die Platte darin liegt tiefer
    I = [(x * .95, y * .95) for x, y in P]; K = [(i, (i + 1) % 8) for i in range(8)]; karten([[(*RAND[i], 0), (*RAND[j], 0), (*P[j], 0), (*P[i], 0)] for i, j in K] + [[(x, y, -tief) for x, y in I]], FELS, None, (0, 0, 1)); karten([[(*P[i], 0), (*P[j], 0), (*I[j], -tief), (*I[i], -tief)] for i, j in K], KR, None, (0, 0, 1)); quader(2.02, 2.02, .03, KR, M(0, 0, -.115)); fugen([(RAND[i], P[i]) for i in (0, 2, 4, 6)])
def V_BodenA(): platte(); a, b = (-.30, .16), (.26, -.20); fugen([((-1, 0), a), ((0, 1), a), (a, b), (b, (1, 0)), (b, (0, -1))])
def V_BodenB(): platte(); a = (.20, .26); fugen([(p, a) for p in ((-1, 0), (0, 1), (1, 0), (0, -1))])
def V_BodenC(): platte(); a, b, c = (-.42, -.22), (.10, .38), (.44, -.30); fugen([((-1, 0), a), ((0, 1), b), ((1, 0), c), ((0, -1), c), (a, b), (b, c)])
def V_BodenD(): senke([(.72, .02), (.55, .50), (.04, .70), (-.52, .52), (-.70, .05), (-.48, -.56), (-.02, -.68), (.56, -.50)], .080); drusen([(-.12, .08, -.10, 8, -14, .085, .20), (.08, .04, -.10, -10, 10, .065, .17), (-.02, -.14, -.10, 24, 4, .055, .16)], 60) # tiefe Stelle, drei Spitzen ragen knapp aus dem Wasser
def V_BodenSiegel(): # Ring aus flachen Kristalltafeln, darin steht das Wasser still
    for k in range(14): a0, a1 = k * 2 * pi / 14 + .018, (k + 1) * 2 * pi / 14 - .018; am = (a0 + a1) / 2; r1 = 2.93 if k % 2 else 2.84; keile([[[(q * cos(a), q * sin(a), z) for a, q in ((a0, 2.30), (a0, r1 - .06), (am, r1 - .005), (a1, r1 - .06), (a1, 2.30), (am, 2.27))] for z in (-.10, .045)], [[(q * cos(a), q * sin(a), z) for a, q in ((a0, 2.30), (a0, r1 - .06), (am, r1 - .005), (a1, r1 - .06), (a1, 2.30), (am, 2.27))] for z in (.045,)] + [[(lerp(q * cos(a), 2.6 * cos(am), .10), lerp(q * sin(a), 2.6 * sin(am), .10), .066) for a, q in ((a0, 2.30), (a0, r1 - .06), (am, r1 - .005), (a1, r1 - .06), (a1, 2.30), (am, 2.27))]]], KR)
    dreh([(2.31, .030), (0, .031)], 36, FELS); ring(2.27, .030, .030, FELS, 36, 4); ring(1.22, .030, .030, KR, 28, 4)
    for k in range(7): a = k * 2 * pi / 7 + .22; lanze(.92, .070, 'Silber', M(1.30 * cos(a), 1.30 * sin(a), .034, grad(a) - 90, -90), .008, 0, 4)

# ---------------------------------------------------------------- Pfeiler, Licht
def V_Pfeiler(): # Bündel vom Boden bis zur Decke
    drusen([(0, 0, -.1, 0, 0, .34, 4.88), (.24, .10, -.1, -3, 5, .22, 4.2), (-.22, .12, -.1, -4, -5, .21, 3.6), (.02, -.25, -.1, 5, 0, .19, 3.2), (.30, -.18, -.1, 8, 9, .13, 1.7), (-.30, -.16, -.1, 9, -10, .14, 2.2), (-.05, .32, -.1, -10, 2, .13, 1.6), (.44, .10, -.1, -3, 20, .09, .8), (-.42, .02, -.1, 2, -20, .09, .9)], 70); dreh([(.58, -.05), (.52, .08), (.38, .16), (0, .22)], 9, FELS, None, .10, 4)
def V_PfeilerBruch(): # der Schaft ist umgefallen und in drei Stücke zersprungen
    dreh([(.60, -.05), (.54, .08), (.40, .16), (0, .22)], 9, FELS, None, .10, 4); drusen([(.02, .02, -.1, 0, 4, .34, 1.45), (.26, .12, -.1, -6, 10, .20, 1.0), (-.24, .10, -.1, -6, -12, .18, 1.15), (-.10, -.26, -.1, 14, -4, .15, .78), (.20, -.24, -.1, 16, 12, .11, .55)], 80)
    kristall(M(-.55, .62, .24, -62, 84), .28, 1.05, 86, 6, KR, .20); kristall(M(.62, .40, .17, 34, 80), .20, .62, 87); scherben(7, -.5, .8, -.75, .3, 88)
def laterne_(m, g=1.): # Laterne des Heeres: Silberrahmen, warmes Licht, Blatthaube; Ursprung Mitte des Glases
    m = m @ M(s=g); dreh([(0, -.17), (.095, -.13), (.115, 0), (.080, .13), (0, .17)], 6, 'Fenster', m); [rohr([m @ Vector((q * cos(a), q * sin(a), z)) for q, z in ((.03, -.21), (.108, -.13), (.130, 0), (.092, .14), (.02, .24))], .011 * g, 'Silber', 3) for a in [k * pi / 3 for k in range(6)]]; dreh([(.115, .13), (.075, .18), (.03, .27), (0, .30)], 6, 'Silber', m); dreh([(.06, -.17), (.035, -.22), (0, -.25)], 6, 'Silber', m)
def V_Saeule(): # schlanker Kristall, dem jemand eine Laterne umgehängt hat
    dreh([(.30, -.05), (.26, .06), (0, .14)], 8, FELS, None, .10, 4); drusen([(0, .04, -.1, 0, 1, .155, 3.30), (.13, .10, -.1, -4, 8, .10, 1.9), (-.12, .08, -.1, -4, -9, .09, 1.3), (.05, -.14, -.1, 14, 6, .07, .6)], 90); [rohr([(.185 * cos(a), .04 + .185 * sin(a), z + .015 * sin(3 * a)) for a in [i / 8 * 2 * pi for i in range(9)]], .018, 'Silber', 4) for z in (2.72, 2.79)]
    rohr(weich([(0, -.13, 2.76), (0, -.30, 2.96), (0, -.42, 2.98), (0, -.44, 2.86)]), .018, 'Silber', 4); laterne_(M(0, -.44, 2.56), 1.15)
def V_Lichtstuetze(): # drei zusammengebundene Speere tragen eine Laterne, 2.2 m hoch
    for k in range(3): m = M(0, 0, 0, k * 120 + 30); a, b = m @ Vector((0, -.46, .0)), m @ Vector((0, .115, 2.20)); rohr([a, b], .027, 'Eiche', 5); d = (b - a).normalized(); lanze(.30, .045, 'Eisen', Matrix.Translation(b - d * .02) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), .014, 0, 4)
    [ring(.070, 0, .018, 'Leder', 7, 4, M(0, 0, z, k * 30, 6)) for k, z in enumerate((1.76, 1.80, 1.84))]; rohr([(0, 0, 1.78), (0, 0, 1.62)], .008, 'Silber', 3); laterne_(M(0, 0, 1.30), 1.45)
def V_Feuerbecken(): # Kohlenpfanne des Heeres auf gekreuzten Speerschäften, Rand 1.12 m
    dreh([(.05, .93), (.26, .95), (.38, 1.02), (.41, 1.12), (.38, 1.12), (.34, 1.04), (0, 1.02)], 14, 'Eisen'); ring(.405, 1.12, .018, 'Silber', 14, 4); [ (rohr([m @ Vector((0, -.42, .02)), m @ Vector((0, .02, .62)), m @ Vector((0, .30, 1.0))], .022, 'Eiche', 5), lanze(.22, .06, 'Silber', m @ M(0, -.40, 1.0, 0, 8), .012, .1, 4)) for m in (M(0, 0, 0, k * 120) for k in range(3))]; ring(.10, .60, .020, 'Leder', 8, 4); glutbett(.26, 1.07, 10, 7, None, .7, (.06, .09)); drusen([(.0, .0, -.05, 0, 0, .10, .34), (.12, .06, -.05, -10, 14, .06, .22)], 95)
def V_Glutschrein(): # Insel im Wasser mit einem Banner in der Mitte, darum Kerzenstümpfe, die auf Licht warten
    bm = bmesh.new(); n = 14; r = random.Random(4); R = [[bm.verts.new((q * cos(a) * r.uniform(.94, 1.04), q * sin(a) * r.uniform(.94, 1.04), z)) for a in [i / n * 2 * pi for i in range(n)]] for q, z in ((1.06, -.05), (1.02, .10), (.86, .17), (.44, .24), (.16, .30))]; [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for a, b in zip(R, R[1:]) for i in range(n)]; bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ab(bm, FELS, None, True)
    drusen([(.30, .46, .08, -12, 12, .15, 1.25), (-.02, .56, .08, -12, 0, .18, 1.65), (-.36, .44, .08, -10, -14, .13, 1.0), (.62, .30, .06, -8, 26, .09, .6), (-.64, .24, .06, -4, -28, .09, .55)], 100)
    stange_(M(0, .06, .20, 0, -3)); fahnentuch(.92, 1.50, 'Banner', M(0, .06, .20, 0, -3) @ M(0, -.05, 2.36), 'narendur', 'Goldtuch', 2)
    for x, y, z, h in ((0, -.52, .20, .20), (-.36, -.40, .20, .14), (.36, -.42, .20, .16), (-.68, -.36, .15, .11), (.70, -.32, .15, .12)): dreh([(.052, 0), (.046, h * .5), (.044, h), (0, h - .01)], 7, 'Bleich', M(x, y, z)); dreh([(.012, h - .01), (.016, h + .02), (0, h + .06)], 5, 'Glut', M(x, y, z)); dreh([(.075, 0), (.085, .018), (0, .02)], 8, 'Silber', M(x, y, z))
    helm_(M(.30, -.62, .24, 30, 12), .9)

# ---------------------------------------------------------------- Tore
def V_Bogentor(): # zwei Bündel wachsen aufeinander zu; 4 m lichte Weite
    for s in (-1, 1):
        dreh([(.52, -.05), (.46, .10), (.30, .20), (0, .26)], 9, FELS, M(s * 2.42, 0, 0), .10, 4); [strebe(a, b, r, 110 + k + (s > 0) * 9) for k, (a, b, r) in enumerate((((s * 2.36, 0, -.1), (s * 2.24, .02, 3.55), .27), ((s * 2.55, .16, -.1), (s * 2.62, .16, 4.6), .20), ((s * 2.52, -.22, -.1), (s * 2.50, -.20, 2.5), .16), ((s * 2.36, .02, 2.75), (s * .98, 0, 4.90), .25), ((s * 1.62, .02, 3.95), (s * -.16, 0, 5.42), .22), ((s * 2.52, .10, 3.1), (s * 1.75, .10, 5.1), .17), ((s * 1.35, .10, 4.35), (s * .75, .12, 5.55), .13), ((s * 2.30, -.36, -.1), (s * 2.34, -.40, .95), .09), ((s * 2.66, -.34, -.1), (s * 2.86, -.46, 1.2), .10)))]
    kristall(M(0, 0, 5.22, 20, 180), .13, .72, 131); kristall(M(0, 0, 4.98, 0, 0), .17, .72, 132)
    for s, h, f in ((-1, 'narendur', 'Banner'), (1, 'sornion', 'Leder')): rohr([(s * 2.36, -.20, 2.62), (s * 2.36, -.44, 2.70)], .018, 'Eisen', 4); fahnentuch(.46, 1.05, f, M(s * 2.36, -.44, 2.68), h, 'Goldtuch', 3, .22, n=4, m=5)
def V_Siegeltuer(): # eine einzige Scheibe im schwarzen Kristall; davor steht, wer kommt, und dahinter lauscht jemand
    P = spitzbogen(1.82, 2.5, 4.55, 9); keile([[[(x, y, z) for x, z in P] for y in (.02, .20)]], KR); bogen(1.77, 2.46, 4.48, .060, 'Silber', M(0, -.01, 0), 5, 10); tafel(0, .10, 1.24, 4.08, -.16, .165, 'lauscht', 2.75, -.05, .16)
    r = random.Random(8); Q = [] # Sprünge laufen vom Rand der Scheibe zum Rahmen
    for a, b in (((-1.30, 1.0), (-1.74, .55)), ((-1.32, 2.1), (-1.74, 2.45)), ((1.30, .7), (1.74, 1.15)), ((1.32, 2.5), (1.70, 2.9)), ((-.80, 3.75), (-1.02, 4.0)), ((.72, 3.85), (.86, 4.12))): a, b = Vector(a), Vector(b); d = (b - a).normalized(); n = Vector((-d.y, d.x)) * .012; Q.append([(q.x, .014, q.y) for q in (a - n, b - n, b + n, a + n)])
    karten(Q, KA); rad(M(-1.70, -.175, 4.1), 1.15, 6, 5, .010, 'Kokon', 4, -1.35, .10); rad(M(1.74, -.175, .15), 1.0, 6, 4, .010, 'Kokon', 6, pi / 2, pi)
def V_Siegelring(): # Thron der Spiegelkönigin: ein Fächer aus Kristall, in der Mitte die eine Fläche ohne Gesicht
    cy = .9
    for k, (q, z) in enumerate(((3.9, .22), (3.2, .44), (2.5, .66))): keile([[[(q * cos(a) * 1.02, cy + .3 - q * .72 * sin(a), e) for a in [i * pi / 9 for i in range(10)]] for e in (-.05, z - .03)] + [[(q * .985 * cos(a) * 1.02, cy + .3 - q * .705 * sin(a), z) for a in [i * pi / 9 for i in range(10)]]]], FELS if k == 0 else KR)
    quader(8.3, 1.7, 1.6, FELS, M(0, 1.95, -.05)); r = random.Random(3)
    for k in range(19): # der Fächer, hinten hoch, zur Seite fallend
        t = (k - 9) / 9; w = t * 62; L = lerp(6.9, 3.4, abs(t) ** .8) * r.uniform(.90, 1.04) * (.80 if k % 2 else 1); kristall(M(t * 2.5, 1.75 + .30 * (k % 2) + .25 * abs(t), .2, 0, -3 if k % 2 else 3, w * .62), lerp(.40, .27, abs(t)) * r.uniform(.9, 1.1), L, 140 + k, 6, KR)
    for s in (-1, 1): [kristall(M(s * x, y, -.1, k * 40, 8, s * w), q, h, 170 + k + (s > 0) * 7) for k, (x, y, w, q, h) in enumerate(((3.75, .75, 16, .30, 3.0), (3.45, .15, 22, .20, 1.7), (3.95, .25, 30, .16, 1.3), (3.05, 1.0, 10, .26, 3.9), (3.8, -.35, 26, .13, .8)))]
    tafel(0, .66, 1.02, 4.5, .80, .28, 'wartet', 3.0, 0, .30); [strebe(a, b, q, 190 + k) for k, (a, b, q) in enumerate((((-1.05, .98, .6), (-1.22, 1.0, 4.4), .20), ((1.05, .98, .6), (1.22, 1.0, 4.4), .20), ((-1.15, .98, 4.0), (-.10, .92, 5.75), .19), ((1.15, .98, 4.0), (.10, .92, 5.75), .19)))]; [bohle((s * .98, .90, 1.0), (s * .98, .88, 3.9), .035, .03, 'Silber', 3, 0) for s in (-1, 1)]
    ring(.17, 0, .022, 'Silber', 18, 4, M(.04, .76, 3.86, 0, 90)); [lanze(.34, .035, 'Silber', M(.04, .76, 3.86, 0, 0, w) @ M(0, 0, .20), .010, 0, 3) for w in (-50, -25, 0, 25, 50)] # Krone über einem Umriss ohne Gesicht
    keile([[[(x, y, z) for x, y in ((-.62, .30), (.62, .30), (.70, .86), (-.70, .86))] for z in (.66, 1.02)]], KR); [strebe((s * .66, .42, .7), (s * .84, .28, 1.75), .10, 200 + s) for s in (-1, 1)] # der Sitz
    [rad(M(s * 2.55, .52, 3.9), 1.35, 9, 5, .011, 'Kokon', 5 + s) for s in (-1, 1)]; [faden([(s * 1.5, .7, z), (s * 3.7, .3, zz)], .010, 'Nachtseide', 3, .22, 6) for s, z, zz in ((-1, 4.6, 2.9), (1, 4.8, 3.2), (-1, 2.9, 1.6), (1, 2.6, 1.5))]
    stange_(M(2.1, -.52, .30, 0, 34, 24), 2.2); fahnentuch(.80, 1.2, 'Leder', M(2.1, -.52, .30, 0, 34, 24) @ M(0, -.05, 2.0), 'sornion', 'Goldtuch', 7, riss=.3)

# ---------------------------------------------------------------- Banner des Heeres
def stange_(m, L=2.55, quer=.50): # Schaft mit Blattspitze, Querholz in Höhe L - .19
    rohr([m @ Vector(p) for p in ((0, 0, -.10), (0, .008, L * .5), (0, 0, L))], .027, 'Eiche', 6); [ring(.034, z, .011, GOLD, 6, 4, m) for z in (.95, 1.05)]; q = L - .19; rohr([m @ Vector(p) for p in ((-quer, -.03, q - .03), (0, -.05, q), (quer, -.03, q - .03))], .020, GOLD, 5); lanze(.40, .070, GOLD, m @ M(0, 0, L - .04), .020, 0, 5); [dreh([(0, -.05), (.032, 0), (0, .07)], 5, GOLD, m @ M(s * quer, -.03, q - .03)) for s in (-1, 1)]
def banner_(haus, stoff, saat): stange_(M()); fahnentuch(.92, 1.50, stoff, M(0, -.05, 2.36), haus, 'Goldtuch', saat); drusen([(.0, .10, -.06, -6, 3, .08, .30), (.10, .0, -.06, 10, 20, .06, .22), (-.09, -.04, -.06, 12, -18, .055, .2)], 210 + saat)
def imwasser(haus, stoff, saat):
    """Liegt flach: Ursprung unter der Tuchmitte in Höhe des Wasserspiegels, Spitze nach +x (Unity +x). Der Schaft ist halb versunken."""
    m = M(-1.32, .10, -.004, 0) @ Matrix.Rotation(pi / 2, 4, 'Y'); rohr([m @ Vector(p) for p in ((0, 0, -.05), (.012, .01, 1.3), (0, 0, 2.55))], .027, 'Eiche', 6); q = 2.36; rohr([m @ Vector((0, y, q)) for y in (-.50, 0, .50)], .020, GOLD, 5); lanze(.40, .070, GOLD, m @ M(0, 0, 2.51), .020, 0, 5); r = random.Random(saat); b, L = .92, 1.50; n, k_ = 8, 8
    F_ = lambda u, z, v: Vector((1.02 + z, .10 + u * (1 + .10 * sin(z * 4 + saat)) + .10 * (z / L) ** 2, .014 + .016 * sin(u * 7 + z * 5 + saat) + v * .6 + .020 * (z / L) * sin(z * 6))); bm = bmesh.new(); V = [[bm.verts.new(F_(s * b / 2, -t * L * (.80 + .20 * abs(s) ** 1.3), 0)) for i in range(n + 1) for s in (i / n * 2 - 1,)] for t in [j / k_ for j in range(k_ + 1)]]; [bm.faces.new((a[i], a[i + 1], c[i + 1], c[i])) for a, c in zip(V, V[1:]) for i in range(n)]; K = [[x[i].co.copy() for x in V] for i in (0, n)] + [[v.co.copy() for v in V[-1]]]; ab(bm, stoff, None, True); [rohr(p, .011, 'Goldtuch', 3) for p in K]; wappen(haus, lambda u, z, v: F_(u, z - L * .42, abs(v) + .012), .85, 'Goldtuch', seiten=(1,))
def V_Banner(): banner_('narendur', 'Banner', 1)
def V_BannerNarendur(): banner_('narendur', 'Banner', 1)
def V_BannerSornion(): banner_('sornion', 'Leder', 4)
def V_BannerNarendurWasser(): imwasser('narendur', 'Banner', 1)
def V_BannerSornionWasser(): imwasser('sornion', 'Leder', 4)

# ---------------------------------------------------------------- Spiegelkristall und Wasser
SPIEGEL = [(-.62, .10, 5, -7, .26, 2.75), (.62, .12, 5, 7, .25, 2.55), (-.42, .70, -1, -4, .28, 3.05), (.40, .72, -1, 5, .27, 2.9), (0, .76, -1, 0, .30, 3.35), (-.80, -.16, 12, -16, .13, 1.2), (.82, -.14, 12, 17, .12, 1.0), (-.62, -.34, 18, -14, .09, .62), (.58, -.36, 18, 12, .08, .5)]
def V_Spiegel(): # hinter der Glastafel ist eine Nische frei: .80 breit, 2.05 hoch, .42 tief, Fußpunkt der Figur (0, .08, .12); auf ihrer Rückwand steht schon einer, ganz schwach
    dreh([(1.0, -.05), (.94, .06), (.80, .11), (0, .12)], 14, FELS, M(0, .06, 0)); kranz(.985, 14, 0, .06); drusen([(x, y, -.05, rx, ry, r, h) for x, y, rx, ry, r, h in SPIEGEL], 220); karten([((-.50, .38, .1), (.50, .38, .1), (.50, .38, 2.45), (-.50, .38, 2.45))], KR); gestalt(M(.04, .370, .16), 1.75, 'wacht', .03)
    P = [(-.42, .11), (.42, .11), (.47, .55), (.45, 1.75), (.24, 2.30), (.02, 2.52), (-.26, 2.26), (-.46, 1.70), (-.47, .50)]; f = lambda x, z: -.17 + .06 * abs(x) - .02 * z; karten([[(x, f(x, z), z) for x, z in P]], 'Spiegelglas'); rohr([(x, f(x, z), z) for x, z in P + P[:1]], .016, KA, 4)
    strebe((-.46, -.06, 2.0), (.06, -.04, 2.92), .13, 231); strebe((.48, -.06, 1.95), (.10, -.02, 2.75), .12, 232)
def V_SpiegelBruch(): # derselbe Fuß, die Tafel liegt in Scherben davor
    dreh([(1.0, -.05), (.94, .06), (.80, .11), (0, .12)], 14, FELS, M(0, .06, 0)); kranz(.985, 14, 0, .06); drusen([(x, y, -.05, rx * 1.6, ry * 1.5, r, h * k) for (x, y, rx, ry, r, h), k in zip(SPIEGEL, (.42, .55, .36, .30, .40, .8, .5, 1, 1))], 240); r = random.Random(7)
    for k in range(8): a = r.uniform(-2.7, -.4); q = r.uniform(.55, 1.05); g = r.uniform(.16, .34); m = M(q * cos(a), .1 + q * sin(a) * .9, .125 if q < .8 else .06, r.uniform(0, 360), r.uniform(-14, 14), r.uniform(-14, 14)); keile([[[(x * g, y * g, z) for x, y in ((-.5, -.3), (.35, -.55), (.6, .25), (-.1, .7))] for z in (0, .022)]], KR if k % 3 else FA, m)
    kristall(M(.18, -.10, .20, -140, 78), .17, 1.05, 251); kristall(M(-.55, -.46, .13, 100, 82), .12, .7, 252); scherben(9, -1.0, 1.0, -.85, -.1, 253, .03, .07, z=.05); lanze(.42, .05, FA, M(0, .30, .55, 0, 0, 20), .02, 0, 3)
def V_Wasser(): karten([((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0))], WAS, None, (0, 0, 1)) # 2 x 2 m, beliebig skalierbar und aneinanderreihbar, Spiegel bei 0

# ---------------------------------------------------------------- Beiwerk
def V_Kokon(): # einer vom Heer, eingesponnen und an die Wand gestellt; der Schild schaut noch heraus
    n = 12; bm = bmesh.new(); P = [(.05, 0), (.17, .10), (.24, .45), (.27, .95), (.30, 1.30), (.20, 1.55), (.17, 1.78), (.10, 1.95), (.02, 2.06)]; m = M(0, .10, 0, 0, -8); V = [[bm.verts.new((r * 1.12 * cos(a) * (1 + .07 * sin(z * 21 + 2 * a)), r * .86 * sin(a) * (1 + .07 * sin(z * 21 + 2 * a)), z)) for a in [i / n * 2 * pi for i in range(n)]] for r, z in P]; [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for a, b in zip(V, V[1:]) for i in range(n)]; bm.faces.new(V[0]); bm.faces.new(V[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ab(bm, 'Kokon', m, True)
    schild(m @ M(.10, -.27, .92, -10, 0, 14), 'Banner', GOLD, GOLD, .22, .50); [rohr([m @ Vector((.33 * cos(a), .27 * sin(a), z + .10 * sin(a + k))) for a in [i / 9 * 2 * pi for i in range(10)]], .011, 'Kokon', 3) for k, z in enumerate((.50, .74, 1.02, 1.30, 1.62))]; [faden([(.2 * cos(a), .15, z), (q, .02, 0)], .009, 'Nachtseide' if q > .4 else 'Kokon', 3, .05, 4) for a, z, q in ((3, 1.2, -.72), (0, 1.0, .66), (2.6, .6, -.5), (.4, 1.7, .85))]; netztuch(lambda u, v: Vector((lerp(-.62, .62, u) * (1 - .5 * v), lerp(-.26, .02, v), lerp(.02, .85, v))), 4, 3)
def V_Netz(): # Netz zwischen Kristallen, 2 m breit, hängt in 2.9 m Höhe
    netztuch(lambda u, v: Vector((-1 + 2 * u, -.05 - .22 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2), lerp(-.85, 1.05, v))), 6, 6); [faden([(0, -.15, .10), p], .006, 'Kokon', 3, .04, 4) for p in ((-1, 0, 1.0), (1, 0, 1.05), (-.95, 0, -.6), (.98, 0, -.7))]; [strebe(a, b, .055, 260 + k) for k, (a, b) in enumerate((((-1.02, .10, .75), (-.84, -.12, 1.12)), ((1.03, .10, .85), (.86, -.12, 1.15)), ((-1.02, .10, -.45), (-.82, -.12, -.72))))]; [faden([(x, -.10, z), (x, -.12, z - l)], .005, 'Nachtseide', 3) for x, z, l in ((-.4, -.5, .5), (.3, -.55, .7))]
def V_Gras(): scherben(7, -.24, .24, -.24, .24, 13, .025, .055); [kristall(M(x, y, -.03, k * 40, rx, ry), .030, h, 270 + k, 5) for k, (x, y, rx, ry, h) in enumerate(((.05, .04, 0, 8, .15), (-.03, .09, -14, -10, .11), (.02, -.04, 20, 0, .09)))]
def V_Schutt(): # zersprungene Tafeln, dazwischen ein Schild und ein Speer
    r = random.Random(12); [kristall(M(r.uniform(-.6, .6), r.uniform(-.5, .5), r.uniform(.06, .22), r.uniform(0, 360), r.uniform(62, 98)), r.uniform(.12, .22), r.uniform(.5, 1.0), 280 + k) for k in range(7)]; drusen([(-.2, .2, -.1, -10, -20, .20, .95), (.25, .25, -.1, -16, 14, .16, .75)], 290); scherben(9, -.9, .9, -.8, .5, 14); schild(M(.42, -.48, .34, 24, 30, -20), 'Leder', GOLD, GOLD, .28, .58); rohr([(-.95, -.40, .06), (.35, .10, .55)], .020, 'Eiche', 5); d = Vector((1.3, .5, .49)).normalized(); lanze(.32, .05, 'Eisen', Matrix.Translation(Vector((.33, .09, .54))) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), .014, 0, 4)
def V_Grab(): # Bahre der Gefallenen: Steine, ein Umhang, Schild und Schwert darauf, am Kopf der Helm
    r = random.Random(6); [splitter(r.uniform(.15, .22), FELS, M(.44 * cos(a) * 1.0, .80 * sin(a) * 1.0 - .04, .08, k * 50, 0, 0, (1, 1, .9)), k) for k, a in enumerate([i / 13 * 2 * pi for i in range(13)])]; keile([[[(x, y, z) for x, y in ((-.42, -.86), (.42, -.86), (.46, 0), (.40, .78), (-.40, .78), (-.46, 0))] for z in (.05, .30)]], FELS)
    bm = bmesh.new(); n, m = 8, 9; hoch = lambda x, y: .30 + .26 * max(0, 1 - (x / .34) ** 2) ** .5 * (1 - .35 * (abs(y + .1) / .8) ** 2) * (1.15 if .30 < y < .60 else 1); V = [[bm.verts.new((x, y, max(.30 - 1.2 * max(0, abs(x) - .40), hoch(x, y)) + .008 * sin(y * 13 + x * 5))) for x in [-.50 + i / n for i in range(n + 1)]] for y in [-.80 + 1.44 * j / m for j in range(m + 1)]]; [bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])) for a, b in zip(V, V[1:]) for i in range(n)]; ab(bm, 'Banner', None, True); wappen('narendur', lambda u, z, v: Vector((u, z - .30, hoch(u, z - .30) + .018 + v)), .52, 'Goldtuch', seiten=(1,))
    lanze(1.05, .038, 'Silber', M(0, -.62, .60, 0, -90), .012, 0, 5).data.transform(M(0, 0, 0)); rohr([(-.13, .42, .60), (.13, .42, .60)], .018, GOLD, 5); rohr([(0, .43, .60), (0, .60, .59)], .018, 'Leder', 5); helm_(M(0, .78, .42)); [ (dreh([(.040, 0), (.036, h), (0, h)], 6, 'Bleich', M(x, y, .02)), dreh([(.012, h), (.016, h + .03), (0, h + .08)], 5, 'Fenster', M(x, y, .02))) for x, y, h in ((-.56, .55, .22), (.55, .62, .16), (.50, -.80, .12))]
def V_Haus(): # Kristallgebirge hinter der Wand, bis 9 m
    drusen([(0, 1.5, -1, 0, 3, 1.05, 10.2), (-1.0, 1.2, -1, 3, -7, .72, 8.0), (1.05, 1.4, -1, 2, 8, .66, 7.4), (.45, .75, -1, 6, 6, .48, 6.6), (-.55, .60, -1, 7, -5, .42, 6.1), (1.45, .9, -1, 5, 16, .36, 6.2), (-1.5, 1.6, -1, 2, -15, .40, 6.6), (.1, 2.5, -1, -8, -2, .60, 8.4)], 300); kristall(M(-.25, .30, 3.6, 0, 16, -14), .22, 2.0, 310)
def V_HausB(): # überhängende Tafeln, dazwischen ein Spalt mit fernem Schein
    [kristall(M(x, y, -1, 0, rx, ry) @ M(0, 0, 0, w), r, h, 320 + k, 6, KR, platt=.42) for k, (x, y, rx, ry, w, r, h) in enumerate(((-.9, 1.5, 3, 9, 12, 1.0, 9.6), (.35, 1.2, 4, 12, -6, .85, 8.2), (1.2, 1.6, 3, 7, 14, .75, 7.0), (-1.35, .8, 6, 4, 4, .55, 6.4), (.8, .55, 8, 14, 0, .42, 5.9), (-.2, 2.4, -6, 8, 0, .9, 8.8)))]; karten([((-.45, .55, 4.2), (-.15, .55, 4.2), (.55, .75, 6.6), (.42, .75, 6.7))], KA); quader(3.0, 1.6, 4.6, FELS, M(0, 1.5, -1))

# ---------------------------------------------------------------- Musterräume
WAENDE = ('WandA', 'WandB', 'WandA', 'WandNische', 'WandBruch', 'WandB', 'WandA', 'WandNische', 'WandB')
KLINGE = (.70, .86, 1)
def glanz(k=.6, r=.12): d = bpy.context.scene.collection.objects[-1].data; d.specular_factor = k; d.shadow_soft_size = r # hier darf das Licht im Wasser stehen
def welt(s):
    """Umgebung wie Lichtbild.Spiegel im Spiel mit den Farben aus Abschnitt 2.2 des Entwurfs: Verlauf und heller Saum gegenüber der Kamera. Der Hintergrund selbst bleibt nebelschwarz."""
    n, m = 128, 64; o, h, u = (.08, .10, .14), (.07, .08, .11), (.05, .07, .09); P = []
    for j in range(m):
        e = (j + .5) / m * pi - pi / 2; dy = sin(e)
        for i in range(n):
            a = ((i + .5) / n - .5) * 2 * pi; d = max(0, cos(a - pi / 4)); t = abs(dy) ** .5; z = o if dy > 0 else u; saum = d * d * math.exp(-((dy - .12) / .22) ** 2) * 1.6; P += [1.5 * lerp(h[c], z[c], t) + saum * o[c] for c in range(3)] + [1]
    b = bpy.data.images.new('Himmel', n, m, float_buffer=True); b.colorspace_settings.name = 'Non-Color'; b.pixels = P; b.pack(); t = s.world.node_tree; i = t.nodes.new('ShaderNodeTexEnvironment'); i.image = b; k = t.nodes.new('ShaderNodeMapping'); g = t.nodes.new('ShaderNodeTexCoord'); k.inputs['Rotation'].default_value = (0, 0, pi); t.links.new(g.outputs['Generated'], k.inputs[0]); t.links.new(k.outputs[0], i.inputs[0]); t.links.new(i.outputs[0], t.nodes['Background'].inputs[0]); s.render.film_transparent = True; s.view_settings.exposure = .55
def lampe(x, y, z, stark=420): licht(x, y, z, (1, .66, .36), stark); glanz()
def klinge(x, y, stark=1100): # die Lichtklinge des Helden und ihr Widerschein im Wasser
    m = M(x + .30, y - .20, .75, 30, 40); lanze(1.05, .035, 'Kristall', m, .012, 0, 4); H.teile.clear(); licht(x + .3, y - .5, 2.3, KLINGE, stark * 1.8); glanz(); licht(x + .5, y + .4, .25, KLINGE, stark * .12)
def szene(L, pfad):
    S_ = raum(L, WAENDE, saat=11, bodenD=((1, 2), (6, 6))); r = random.Random(3); S_('BodenSiegel', 9, 8, 0, 1, -.04); S_('Glutschrein', 9, 8); S_('Pfeiler', 4, 14, 100); S_('PfeilerBruch', 14.2, 4); S_('Saeule', 4, 4, 20); S_('Saeule', 14, 14, 10); S_('Grab', 16.4, 8.2, -90); S_('Kokon', 16.7, 11.6, -90); S_('Schutt', 5.2, 16.2, 30)
    S_('BannerSornion', 7.4, 16.2, -24); S_('BannerNarendur', 12.8, 16.2, -34); S_('BannerSornionWasser', 12.4, 9.6, 25); S_('BannerNarendurWasser', 5.6, 6.4, -40); S_('Spiegel', 3.0, 10.2, -40); S_('SpiegelBruch', 15.6, 14.4, -60); S_('Lichtstuetze', 6.2, 12.0); S_('Lichtstuetze', 12.8, 6.6, 40); S_('Feuerbecken', 1.4, 15.6); S_('Netz', 17.4, 5, -90, 1, 2.9); [S_('Gras', r.uniform(1, 17), r.uniform(1, 17), k * 60) for k in range(4)]
    S_('Wasser', 9, 9, 0, 9, .03); [S_('Wasser', x, y, 0, 1, .03) for y in (19, 21, 23, 25) for x in (9, 11)]
    lampe(6.2, 11.7, 1.5); lampe(12.8, 6.3, 1.5); lampe(4, 3.4, 2.4); lampe(14, 13.4, 2.4); lampe(1.4, 15.4, 1.8); lampe(9, 7.0, 1.2, 120); figur(9.6, 12.6); klinge(9.6, 12.6); warnkreis(8.4, 13.6, 1.7); spielkamera((9.6, 10.6, 0), 21, pfad, welt=welt)
def szene_kampf(L, pfad):
    S_ = G.setzer(L); r = random.Random(7); q = lambda i: i * 2 - 13; [S_(r.choice(('BodenA', 'BodenA', 'BodenB', 'BodenC')), q(i), q(j), r.randrange(4) * 90) for i in range(14) for j in range(14)]; [(S_(WAENDE[i % 9], q(i), 14), S_(WAENDE[(i * 2 + 3) % 9], 14, q(i), -90)) for i in range(14)]; S_('Siegelring', 0, 11.2); S_('Pfeiler', 14, 14); S_('Wasser', 0, 0, 0, 14, .03)
    for k in range(8): a = radians(k * 45 + 22.5); x, y = 10.4 * cos(a), 10.4 * sin(a); S_('SpiegelBruch' if k in (0, 6) else 'Spiegel', x, y, k * 45 + 22.5 - 90) if not (y > 8 and abs(x) < 4.5) else 0
    S_('BannerNarendurWasser', 3.4, -2.6, 30); S_('BannerSornionWasser', -3.6, 2.2, -60); S_('Lichtstuetze', 5.8, 3.6); S_('Lichtstuetze', -6, -3.4); lampe(5.8, 3.3, 1.5, 500); lampe(-6, -3.7, 1.5, 500); licht(0, 8, 4, KLINGE, 900); figur(-.6, .4); klinge(-.6, .4, 2600); warnkreis(1.6, -2.6, 2.4); spielkamera((1.2, 3.4, 0), 30, pfad, welt=welt)
def szene_nah(L, pfad): # die Wände aus der Nähe, um Kanten und Gestalten zu beurteilen
    S_ = G.setzer(L); [S_('Boden' + 'ABCA'[(i + j) % 4], i * 2 + 1, j * 2 + 1, 90 * (i * j % 4)) for i in range(7) for j in range(4)]; [S_(t, i * 2 + 1, 8) for i, t in enumerate(('WandA', 'WandNische', 'WandB', 'WandA', 'WandBruch', 'WandNische', 'WandB'))]; S_('Spiegel', 9.2, 4.2, -20); S_('Wasser', 7, 4, 0, 7, .03); figur(6.6, 4.4); klinge(6.6, 4.4); licht(3, 5, 3, KLINGE, 300); spielkamera((6.4, 6.6, .6), 10.5, pfad, welt=welt)
if __name__ == '__main__': lauf('V_', globals(), {'spiegel': szene, 'spiegel_kampf': szene_kampf, 'spiegel_nah': szene_nah})
