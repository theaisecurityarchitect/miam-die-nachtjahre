"""Waffen der offenen Klassen in vier Prachtstufen. Griff im Ursprung, Schaft entlang z, Schauseite -y, Fußpunkt wie bei den alten
Waffen (Figurenbau stellt den Stab danach auf den Boden). Neue Familie: eine Funktion und eine Zeile in FAMILIEN."""
from ruestung import *
from math import radians

class Schmied(Gemeinsam, Waffe):
    def __init__(s): Waffe.__init__(s); s.neu()
    W = staticmethod(lambda p: {'w': 1})
    def stufe(s, *w): return w[s.p - 1]
    def schaft(s, z0, z1, r=.0125, mat=HOLZ, n=14, dick=None):
        """Schaft mit leichtem Schwung im Querschnitt; dick(t) ändert die Stärke"""
        s.cord([Vector((0, 0, lerp(z0, z1, i / n))) for i in range(n + 1)], dick or (lambda t: r * (1 - .18 * t)), mat, s.W, seg=8)
    def reif(s, z, r=.017, h=.012, mat=0): mat = s.rand if mat == 0 else mat; s.grid(lambda u, v: Vector((sin(u * 2 * pi) * (r + .005 * sin(v * pi)), -cos(u * 2 * pi) * (r + .005 * sin(v * pi)), z + (v - .5) * h)), 12, 3, mat, s.W, closed=True)
    def wickel(s, z0, z1, r, mat=LEDER, d=.0036, umd=6): s.cord([Vector((sin(i / 60 * umd * 2 * pi) * r, -cos(i / 60 * umd * 2 * pi) * r, lerp(z0, z1, i / 60))) for i in range(61)], d, mat, s.W, seg=4, flat=1)
    def rankung(s, r, z0, z1, umd=2.5, mat=0, d=.0026):
        mat = s.rand if mat == 0 else mat
        for ph in (0, pi): s.cord([Vector((sin(i / 44 * umd * 2 * pi + ph) * r, -cos(i / 44 * umd * 2 * pi + ph) * r, lerp(z0, z1, i / 44))) for i in range(45)], d, mat, s.W, seg=4)
    def schneide(s, z0, L, b, form=None, bieg=0., dick=.007, mat=SILBER, n=18, rille=0., x0=0.):
        """Zweischneidige Klinge mit Grat. form(t) = halbe Breite 0..1. Ab Pracht 3 geätzt, ab 4 leuchten die Schneiden."""
        form = form or (lambda t: leaf(lerp(.10, 1, t), .35)); m = PLATTE if s.p >= 3 and mat == SILBER else mat; kach = max(1, round(abs(L) / b / 3.4)); V, UV = [], []
        for j in range(n + 1):
            t = j / n; w = b * form(t); c = Vector((x0 + bieg * (t * t - .35 * sin(t * pi)), 0, z0 + t * L)); d = dick * (1 - .75 * t)
            for sg in (-1, 1):
                for x, y in ((-1, 0), (-.42, .72), (0, 1 - rille), (.42, .72), (1, 0)): V.append(c + Vector((x * w, sg * y * d * min(1, w / b * 3), 0))); UV.append((x * .5 + .5, t * kach, (1 - abs(x)) * w) if m == PLATTE else (x * w, t * L, (1 - abs(x)) * w))
        F = [[j * 10 + g * 5 + k, j * 10 + g * 5 + k + 1, (j + 1) * 10 + g * 5 + k + 1, (j + 1) * 10 + g * 5 + k] for j in range(n) for g in (0, 1) for k in range(4)]
        for g in (0, 1):
            G = [q for i, q in enumerate(F) if (i // 4) % 2 == g]; ab = len(s.teil.f); s.teil.add(V, G, m, UV, [{'w': 1}] * len(V)); s.teil.richten(ab, lambda p, g=g: Vector((0, -1 if g == 0 else 1, 0)))
    def zwei(s, f): f(1); f(-1)
    def fluegel(s, z, n, L, b, x=.010, el0=.2, el1=1.1, mat=SILBER, krumm=0., tief=0.):
        """Gestaffelte Blätter zu beiden Seiten, nach oben gefächert"""
        for sd in (1, -1):
            for k in range(n): t = k / max(1, n - 1); e = lerp(el0, el1, t); s.blattklinge(Vector((sd * x, tief * (k - n / 2), z + .012 * k)), Vector((sd * cos(e), 0, sin(e))), Vector((0, -1, 0)), L * (.72 + .28 * sin(t * pi * .7 + .6)), b, s.W, mat, krumm, .0018, 6, zier=False)
    def lichtkern(s, pts, r): s.cord(pts, r, LICHT, s.W, seg=6)

    # ---------- Speer und Schild ----------
    def speer(s):
        p = s.p; s.schaft(-.95, 1.14); s.schneide(-.93, -.12, .012, lambda t: leaf(lerp(.4, 1, t)), n=5); s.reif(1.14, .016, .05); s.wickel(-.16, .16, .0145, umd=9); s.reif(.19); s.reif(-.19)
        L, b = s.stufe((.27, .028), (.34, .034), (.42, .044), (.50, .050)); bl = [lambda t: leaf(lerp(.12, 1, t), .32), lambda t: leaf(lerp(.12, 1, t), .32), lambda t: leaf(lerp(.10, 1, t), .26) * (1 + .20 * sin(t * 9)), lambda t: leaf(lerp(.08, 1, t), .24) * (1 + .26 * sin(t * 9.5))][p - 1]
        s.schneide(1.19, L, b, bl, dick=.009)
        if p >= 2: s.rankung(.0140, .74, 1.10); s.fluegel(1.15, s.stufe(1, 1, 2, 3), s.stufe(0, .12, .15, .20), .015, el0=.75, el1=1.25)
        if p >= 3: s.zwei(lambda sg: s.edelstein(Vector((0, -sg * .013, 1.175)), Vector((0, -sg, 0)), s.stufe(0, 0, .013, .017), s.W)); s.reif(.72, .017, .02); s.rankung(.0135, -.78, -.24, 4)
        if p >= 3: # Wimpel im Hausstoff
            s.wehen(lambda q: clamp((1.10 - q.z) / .30)); s.zwei(lambda sd: s.grid(lambda u, v: Vector((sd * (.016 + .05 * v + .010 * sin(v * 7)), .004 + (u - .5) * .038 * (1 - v * .6), 1.09 - v * s.stufe(0, 0, .24, .34))), 2, 7, STOFF, s.W, su=.04, sv=.28)); s.wehen(None)
        if p == 4: s.zwei(lambda sg: s.lichtkern([Vector((0, -sg * .0095 * (1 - .7 * t), 1.24 + t * .36)) for t in [i / 8 for i in range(9)]], lambda t: .0034 * (1.1 - .9 * t)))
    def schild(s):
        p = s.p; H, B = s.stufe((.94, .25), (1.04, .28), (1.08, .29), (1.14, .30))
        def f(u, v, g=0.): x = (u - .5) * 2; b = B * (math.sqrt(max(0, 1 - (1 - min(1, v / .42)) ** 2.1)) if v < .42 else max(0, cos((v - .42) / .58 * pi / 2)) ** .72); return Vector((x * b, -.085 + .115 * (x * b / B) ** 2 + .07 * (v - .45) ** 2 - g - .010 * math.exp(-(x * b / .02) ** 2), H * .5 - v * H + .03 * (1 - x * x) * (1 - v) ** 6))
        s.grid(f, 14, 20, STOFF, s.W, thick=.012, su=.58, sv=H, rim=SILBER, rim_r=.011, edge=lambda u, v: .1); c = f(.5, .40, .008); X, Z = Vector((1, 0, 0)), Vector((0, 0, 1))
        s.cord([Vector((x, .035 - .3 * x * x, 0)) for x in (-.11, -.06, 0, .06, .11)], .010, LEDER, s.W)
        if p == 1: s.grid(lambda u, v: c + Vector((sin(u * 2 * pi) * .055 * sin(v * pi / 2), -.022 * cos(v * pi / 2), cos(u * 2 * pi) * .055 * sin(v * pi / 2))), 14, 4, SILBER, s.W, closed=True); return
        s.cord([f(.5 + .43 * sin(a), .47 - .40 * cos(a), .006) for a in [i / 56 * 2 * pi for i in range(56)]], .004, GOLD, s.W, True, 4)
        s.stern(c, X, Z, s.stufe(0, .13, .165, .19), s.W, SILBER, 8, .016); s.stern(c + Vector((0, -.004, 0)), Vector((.924, 0, .383)), Vector((-.383, 0, .924)), .085, s.W, GOLD, 8, .016); s.edelstein(c + Vector((0, -.018, 0)), Vector((0, -1, 0)), s.stufe(0, .014, .020, .026), s.W, 1)
        if p >= 3:
            for sd in (1, -1):
                s.cord([f(.5 + sd * (.10 + .20 * sin(t * 3.0)), .66 + t * .24 - .05 * sin(t * 6), .007) for t in [i / 18 for i in range(19)]], lambda t: .0048 * (1.1 - .7 * t), GOLD, s.W, seg=4); s.cord([f(.5 + sd * (.06 + .24 * sin(t * 2.6)), .20 - t * .13 + .03 * sin(t * 6), .007) for t in [i / 18 for i in range(19)]], lambda t: .0048 * (1.1 - .7 * t), GOLD, s.W, seg=4)
                for v0, x0, dz in ((.70, .20, -1), (.77, .26, -1), (.15, .16, 1), (.11, .24, 1)): s.blattklinge(f(.5 + sd * x0, v0, .009), Vector((sd * .6, 0, dz)), Vector((0, -1, 0)), .085, .015, s.W, SILBER, zier=False)
        if p == 4:
            for k in range(6): # Schwingen an der Oberkante, Lichtblätter am Rand
                for sd in (1, -1): s.blattklinge(f(.5 + sd * (.16 + .055 * k), .055 + .018 * k, .004), Vector((sd * (.25 + .16 * k), 0, 1 - .10 * k)), Vector((0, -1, 0)), .15 - .012 * k, .020, s.W, SILBER, .01, .0022, 6, zier=False)
            for sd in (1, -1): s.cord([f(.5 + sd * .40 * sin(lerp(.25, 2.75, i / 24)), .47 - .36 * cos(lerp(.25, 2.75, i / 24)), .007) for i in range(25)], .0034, LICHT, s.W, seg=4)
    # ---------- Schwert ----------
    def schwert(s):
        p = s.p; s.schaft(-.10, .10, .0135, LEDER, 5); s.wickel(-.09, .09, .0142, STOFF2 if p > 2 else LEDER, .0022, 8); L, b = s.stufe((.70, .024), (.78, .027), (.84, .031), (.92, .034)); bg = s.stufe(0, -.04, -.07, -.09)
        fo = [lambda t: leaf(lerp(.45, 1, t), .62), lambda t: leaf(lerp(.45, 1, t), .62), lambda t: leaf(lerp(.40, 1, t), .66) * (1 - .16 * sin(t * 5.2)), lambda t: leaf(lerp(.36, 1, t), .68) * (1 - .24 * sin(t * 5.4))][p - 1]
        s.schneide(.125, L, b, fo, bg, .0065, n=20, rille=.35); s.reif(.115, .020, .03)
        for sg in (1, -1):
            for sd in (1, -1): s.blattklinge(Vector((0, -sg * .008, .115)), Vector((sd, 0, .28 if sd > 0 or p > 2 else -.28)), Vector((0, -sg, 0)), s.stufe(.075, .105, .12, .135), .017, s.W, s.rand, .0, .0018, 6, zier=False)
            if p >= 2: s.edelstein(Vector((0, -sg * .021, .115)), Vector((0, -sg, 0)), s.stufe(0, .009, .011, .013), s.W)
            if p >= 3: # goldenes Blatt, das die Klinge fasst
                s.blattklinge(Vector((0, -sg * .0075, .13)), Vector((bg * .2, 0, 1)), Vector((0, -sg, 0)), .16 if p == 3 else .20, .013, s.W, GOLD, -.002, .0014, 6, zier=False)
            if p == 4: s.lichtkern([Vector((bg * (t * t - .35 * sin(t * pi)), -sg * .0062 * (1 - .75 * t) - sg * .0004, .125 + t * L)) for t in [lerp(.20, .94, i / 14) for i in range(15)]], lambda t: .0030 * (1.1 - .8 * t))
        if p >= 3: s.fluegel(.120, s.stufe(1, 1, 2, 4), s.stufe(0, 0, .085, .125), .012, el0=.55, el1=1.25)
        s.grid(lambda u, v: Vector((sin(u * 2 * pi) * sin(v * pi) * .020, -cos(u * 2 * pi) * sin(v * pi) * .016, -.118 - cos(v * pi) * .026)), 10, 5, s.rand, s.W, closed=True)
        if p >= 2: s.edelstein(Vector((0, -.015, -.118)), Vector((0, -1, 0)), .009, s.W)
        if p >= 3: s.fluegel(-.135, 1, .055, .010, .008, -1.0, -1.0)
    # ---------- Bogen ----------
    def bogen(s):
        p = s.p; W = s.W; weit = s.stufe(.64, .70, .74, .80); tief = s.stufe(.15, .20, .22, .24); m = HOLZ if p < 4 else SILBER
        def pt(t, sd): return Vector((0, -.02 + tief * sin(t * 2.0) ** 1.5 - (tief * .85) * smooth(.72, 1, t), sd * (.06 + t * weit)))
        for sd in (1, -1):
            s.cord([pt(i / 22, sd) for i in range(23)], lambda t: .0135 * (1.05 - .72 * t), m, W, seg=7)
            if p >= 2: s.cord([pt(i / 22, sd) + Vector((0, -.008, 0)) for i in range(2, 20)], lambda t: .0055 * (1.1 - .6 * t), GOLD, W, seg=5)
            for k in range(s.stufe(1, 1, 3, 4)): # Blattschuppen den Wurfarm entlang
                t0 = .05 + .17 * k; d = pt(t0 + .08, sd) - pt(t0, sd); s.blattklinge(pt(t0, sd) + Vector((0, -.012, 0)), d, Vector((0, -1, 0)), .15 - .015 * k, .018 - .002 * k, W, SILBER if p > 1 else LEDER, .006, .0018, 6, zier=False)
                if p >= 3:
                    for q in (1, -1): s.blattklinge(pt(t0 + .05, sd) + Vector((q * .008, 0, 0)), d + Vector((q * .055, -.02, 0)), Vector((q, -1, 0)), .09 if p == 3 else .125, .012, W, SILBER, .010, .0016, 5, zier=False)
            s.blattklinge(pt(1, sd), Vector((0, -.8, sd)), Vector((1, 0, 0)), s.stufe(.04, .055, .08, .11), .011, W, s.rand, zier=False)
            if p >= 3: s.edelstein(pt(.03, sd) + Vector((0, -.020, 0)), Vector((0, -1, 0)), .011, W)
            if p == 4: s.lichtkern([pt(i / 18, sd) + Vector((0, .0125 * (1.05 - .7 * i / 18), 0)) for i in range(1, 18)], lambda t: .0030)
        s.cord([Vector((0, -.02, z / 100)) for z in range(-7, 8, 2)], .015, LEDER, W, seg=7); s.reif(.075, .014); s.reif(-.075, .014); s.cord([pt(.95, 1), pt(.95, -1)], .0016 if p < 4 else .0022, FEDER if p < 4 else LICHT, W, seg=4)
    # ---------- Stäbe ----------
    def sternstab(s):
        p = s.p; s.schaft(-.92, .88, .0135); s.schneide(-.90, -.08, .012, mat=s.rand, n=4); s.reif(.44); s.reif(.87, .017, .04); c = Vector((0, 0, s.stufe(1.00, 1.06, 1.09, 1.12))); r = s.stufe(.075, .125, .150, .175)
        if p == 1:
            for sg in (1, -1): s.stern(c, Vector((sg, 0, 0)), Vector((0, 0, 1)), .10, s.W, GOLD, 8, .014)
            s.cord([Vector((0, 0, .87)), c], .008, HOLZ, s.W); return
        s.rankung(.0150, .45, .85); s.cord([c + Vector((sin(a) * r, 0, -cos(a) * r)) for a in [lerp(-2.55, 2.55, i / 36) for i in range(37)]], lambda t: .003 + .012 * sin(t * pi), SILBER, s.W, seg=7)
        for sg in (1, -1): s.stern(c + Vector((0, 0, .02)), Vector((sg, 0, 0)), Vector((0, 0, 1)), r * .72, s.W, GOLD, 8, .016); s.edelstein(c + Vector((0, -sg * .016, .02)), Vector((0, -sg, 0)), s.stufe(0, .016, .022, .028), s.W, 1)
        s.cord([c + Vector((0, 0, -r - .02)), c + Vector((0, 0, -r * .5))], .006, GOLD, s.W); s.fluegel(.88, s.stufe(1, 1, 2, 3), s.stufe(0, .13, .15, .17), .017, el0=.45, el1=1.0)
        if p >= 3:
            for k in range(s.stufe(0, 0, 5, 9)): a = lerp(-1.25, 1.25, k / s.stufe(1, 1, 4, 8)); d = Vector((sin(a), 0, cos(a))); s.blattklinge(c + d * (r + .010), d, Vector((0, -1, 0)), (.085 if k % 2 == 0 else .055) * (1 if p == 3 else 1.35), .011, s.W, SILBER if k % 2 == 0 else GOLD, 0, .0016, 6, zier=False)
            for sd in (1, -1): s.cord([c + Vector((sd * r * .96, 0, -.01 - .10 * t)) for t in (0, .5, 1)], .0016, GOLD, s.W, seg=4); s.edelstein(c + Vector((sd * r * .96, 0, -.125)), Vector((0, -1, 0)), .008, s.W, 1.8)
        if p == 4: s.lichtkern([c + Vector((sin(a) * r * .84, 0, -cos(a) * r * .84)) for a in [lerp(-2.6, 2.6, i / 36) for i in range(37)]], .0030); s.wickel(-.80, -.25, .0150, LICHT, .0018, 5)
    def kristall(s, c, h, r, mat=KRISTALL, dreh=0.):
        n = 6; V = [c - Vector((0, 0, h * .42)), c + Vector((0, 0, h * .58))] + [c + Vector((sin(a) * q, -cos(a) * q, z)) for z, q in ((-h * .10, r), (h * .22, r * .92)) for a in [i / n * 2 * pi + dreh for i in range(n)]]
        F = [[0, 2 + (i + 1) % n, 2 + i] for i in range(n)] + [[2 + i, 2 + (i + 1) % n, 2 + n + (i + 1) % n, 2 + n + i] for i in range(n)] + [[1, 2 + n + i, 2 + n + (i + 1) % n] for i in range(n)]
        for k, f in enumerate(F): ab = len(s.teil.f); s.teil.add([V[i] for i in f], [list(range(len(f)))], mat, [(.05 * k + .02 * i, .03 * (i // 2) + .013 * k, .1) for i in range(len(f))], [{'w': 1}] * len(f), True); s.teil.richten(ab, lambda q: q - c)
    def kristallstab(s):
        p = s.p; s.schaft(-.92, .80, .015); s.reif(.10, .019); s.reif(-.16, .020); s.wickel(-.15, .09, .0165, umd=7); H, R = s.stufe((.15, .024), (.22, .036), (.27, .044), (.34, .052)); n = s.stufe(3, 4, 5, 5); hoch = s.stufe(.30, .42, .48, .50); breit = s.stufe(.045, .068, .080, .098)
        for k in range(n): # Äste umschließen den Kristall wie eine Knospe, je prächtiger, desto weiter offen
            a0 = k / n * 2 * pi; auf = s.stufe(0, 0, .03, .075); s.cord([Vector((sin(a0 + t * 1.5) * (.012 + breit * sin(t * pi) ** .8 + auf * t ** 3), -cos(a0 + t * 1.5) * (.012 + breit * sin(t * pi) ** .8 + auf * t ** 3), .72 + t * hoch)) for t in [i / 20 for i in range(21)]], lambda t: .0115 * (1.1 - .85 * t), HOLZ if p < 4 else SILBER, s.W, seg=6)
            if p >= 2: a = a0 + .5; s.blattklinge(Vector((sin(a) * .02, -cos(a) * .02, .77)), Vector((sin(a), -cos(a), 1.1)), Vector((sin(a), -cos(a), -.8)), s.stufe(0, .12, .14, .17), .018, s.W, SILBER, .012, .0018, 6, zier=False)
        s.kristall(Vector((0, 0, .72 + hoch * .52)), H, R)
        if p >= 2: s.rankung(.0165, .25, .72, 2, SILBER)
        if p >= 3:
            for k in range(s.stufe(0, 0, 3, 5)): a = k / s.stufe(1, 1, 3, 5) * 2 * pi + .4; s.kristall(Vector((sin(a) * .030, -cos(a) * .030, .74)), .085, .010, dreh=a)
            s.wickel(-.80, -.30, .0165, SILBER, .0026, 4)
        if p == 4: # schwebende Splitter
            for k in range(6): a = k * pi / 3; q = .155 + .012 * (k % 2); s.kristall(Vector((sin(a) * q, -cos(a) * q, .98 + .05 * (k % 3))), .07, .0085, dreh=a)
            s.lichtkern([Vector((sin(i / 30 * 2 * pi) * .125, -cos(i / 30 * 2 * pi) * .125, .915 + .012 * sin(i / 30 * 6 * pi))) for i in range(31)], .0020)
    def spinnenstab(s):
        p = s.p; s.schaft(-.92, .86, .0135, DUNKEL if p > 1 else HOLZ); s.reif(.34); s.wickel(-.15, .15, .0150, umd=8); c = Vector((0, 0, 1.0)); r = s.stufe(.034, .046, .054, .062)
        if p >= 2: s.rankung(.0150, .35, .85, 3, SILBER)
        for k in range(s.stufe(4, 4, 8, 8)): # Beine, die den Leib halten
            n = s.stufe(4, 4, 8, 8); a = k / n * 2 * pi + .4; g = 1 + .22 * (p - 1); e = Vector((sin(a), -cos(a), 0)); oben = s.stufe(1.10, 1.15, 1.20, 1.25) - (.09 if k % 2 and p > 2 else 0); K = [Vector((0, 0, .84)) + e * .01, Vector((0, 0, .92)) + e * .07 * g, Vector((0, 0, 1.03)) + e * .105 * g, Vector((0, 0, oben)) + e * .055 * g]; s.cord(bogenlinie(*K, n=4), lambda t: .0095 * (1.1 - .85 * t), SILBER, s.W, seg=5)
            if p >= 2: s.blattklinge(K[2] - Vector((0, 0, .012)), e * 1. + Vector((0, 0, .5)), Vector((0, 0, 1)) - e * .3, .035 + .014 * p, .008, s.W, SILBER, 0, .0012, 4, zier=False)
        s.grid(lambda u, v: c + Vector((sin(u * 2 * pi) * sin(v * pi) * r, -cos(u * 2 * pi) * sin(v * pi) * r, -cos(v * pi) * r * 1.2)), 12, 7, KRISTALL, s.W, closed=True)
        if p >= 3: # Netz zwischen den Beinen und Tropfen
            for z, q in ((.965, .098), (1.07, .104)): s.cord([Vector((sin(a) * q * (1 + .22 * (p - 1)) * (1 - .10 * abs(sin(a * 4 - 1.6))), -cos(a) * q * (1 + .22 * (p - 1)) * (1 - .10 * abs(sin(a * 4 - 1.6))), z)) for a in [i / 40 * 2 * pi for i in range(40)]], .0015, LICHT if p == 4 else SILBER, s.W, True, 4)
            for k in range(4): a = k * pi / 2 + .4; e = Vector((sin(a), -cos(a), 0)); s.cord([e * .125 + Vector((0, 0, .95 - .06 * t)) for t in (0, 1)], .0012, SILBER, s.W, seg=4); s.edelstein(e * .125 + Vector((0, 0, .872)), e, .008, s.W, 1.8)
        if p == 4:
            for k in range(5): a = lerp(-1.1, 1.1, k / 4); s.blattklinge(Vector((sin(a) * .05, 0, 1.22 + .02 * cos(a))), Vector((sin(a), 0, cos(a) * 1.3)), Vector((0, -1, 0)), .12 - .02 * abs(k - 2), .012, s.W, SILBER, 0, .0016, 6, zier=False)
            s.wickel(-.80, -.25, .0148, LICHT, .0018, 5)
    # ---------- Krummstab ----------
    def krummstab(s):
        """Ein Ast, der so gewachsen ist. Oben hängt ein geflochtener Fisch, wie Kinder sie aus Binsen machen."""
        p = s.p; W = s.W; st = Vector((0, 0, 0)); g = s.stufe(.92, 1., 1.08, 1.16); z0 = .80
        K = [Vector((x * g, y, z0 + z * g)) for x, y, z in ((.004, 0, 0), (-.022, .006, .12), (-.012, 0, .25), (.060, -.006, .335), (.150, 0, .305), (.182, .004, .215), (.158, 0, .150))]; B = bogenlinie(*K, n=7)
        A = [Vector((.006 * sin(z * 9) * smooth(z0, z0 - .2, z) + .004 * smooth(z0 - .2, z0, z), .005 * cos(z * 7) * smooth(z0, z0 - .2, z), z)) for z in [lerp(-.95, z0, i / 20) for i in range(20)]]; na = len(A); rb = lambda i: .0158 * (1.02 - .55 * clamp(i / (len(B) - 1))); s.cord(A + B, lambda t: (rb(t * (na + len(B) - 1) - na) + .0022 * (1 - t)) * (1 + .09 * sin(t * 87) * sin(t * 31)), HOLZ, W, seg=8); tip = B[-1]
        for t0, dx, dz, L in ((.10, -1, .75, .085), (.30, -.9, 1, .11), (.46, -.1, 1, .13), (.60, .5, 1, .10), (.76, 1, .45, .075))[:s.stufe(2, 3, 5, 5)]: # Seitentriebe mit Knospen oder kleinem Geweih
            c = B[int(t0 * (len(B) - 1))]; d = Vector((dx, .15 * sin(t0 * 30), dz)).normalized(); L *= g * (.72 if p < 4 else .95); e = c + d * L + Vector((0, 0, L * .35)); s.cord(bogenlinie(c, c + d * L * .55, e, n=5), lambda t: .0080 * (1.1 - .85 * t), HOLZ, W, seg=6)
            if p >= 3: f = c + d * L * .5; s.cord([f, f + Vector((d.x * .1 + .3 * L, 0, L * .30)), f + Vector((d.x * .1 + .42 * L, 0, L * .62))], lambda t: .0055 * (1.1 - .85 * t), HOLZ, W, seg=5)
            for k in range(s.stufe(2, 3, 3, 3)): a = lerp(-.9, .9, k / max(1, s.stufe(1, 2, 2, 2))); q = Vector((d.x * cos(a) - d.z * sin(a), -.35 + .3 * k, d.x * sin(a) + d.z * cos(a))); s.blattklinge(e, q, Vector((.15 * k - .15, -1, .25)), s.stufe(.062, .074, .080, .092), s.stufe(.016, .019, .020, .022), W, STOFF2 if p < 3 or k == 1 else SILBER, .010, .0012, 5, zier=False, rim=LEDER if p == 1 else GOLD)
        s.wickel(-.17, .13, .0172, SEIL, .0040, 13); s.reif(.145, .0175, .012, LEDER if p == 1 else 0); s.reif(-.185, .0180, .012, LEDER if p == 1 else 0)
        for ph in ((0,), (0, pi), (0, pi), (0, pi))[p - 1]: s.cord([Vector((sin(t * 11 + ph) * .0195, -cos(t * 11 + ph) * .0195, lerp(.24, z0 + .02, t))) for t in [i / 40 for i in range(41)]], .0034, HOLZ if p < 3 or ph else GOLD, W, seg=5) # Ranke am Schaft
        for k in range(s.stufe(2, 4, 6, 8)): t = (k + .5) / s.stufe(2, 4, 6, 8); a = t * 11 + (k % 2) * pi; e = Vector((sin(a), -cos(a), 0)); s.blattklinge(e * .019 + Vector((0, 0, lerp(.26, z0, t))), e * .8 + Vector((0, 0, 1)), e - Vector((0, 0, .6)), .055, .013, W, STOFF2 if p < 3 else (SILBER if k % 2 else STOFF2), .008, .0012, 5, zier=False, rim=LEDER if p == 1 else GOLD)
        # der Fisch: zwei gegenläufige Flechtlagen um einen flachen Leib
        L = s.stufe(.150, .165, .185, .205); o = tip + Vector((0, 0, -.045)); s.cord([tip + Vector((0, 0, .006)), o], .0022, SEIL, W); br = lambda t: L * .225 * sin(clamp(.06 + t * .94) * pi) ** .72 + .003; F = lambda t, a: o + Vector((cos(a) * br(t), sin(a) * br(t) * .42, -t * L)); m = SEIL if p < 3 else GOLD
        for q in (1, -1):
            for k in range(5): s.cord([F(t, q * (t * 3.4 + k * 2 * pi / 5)) for t in [i / 18 for i in range(19)]], s.stufe(.0034, .0034, .0032, .0034), m if q > 0 else (HOLZ if p < 3 else SILBER), W, seg=4)
        s.grid(lambda u, v: F(lerp(.05, .95, v), u * 2 * pi) * 1. - Vector((0, 0, 0)), 10, 7, LEDER, W, closed=True) if p < 3 else s.kristall(o - Vector((0, 0, L * .5)), L * .80, L * .125)
        for sd in (1, -1):
            for k in range(3): s.cord(bogenlinie(F(.97, 0) * .5 + F(.97, pi) * .5, o + Vector((sd * L * (.10 + .05 * k), 0, -L * 1.13)), o + Vector((sd * L * (.13 + .10 * k), 0, -L * (1.36 - .05 * k))), n=4), lambda t: .0032 * (1.1 - .5 * t), m, W, seg=4)
            s.stein(F(.20, 0 if sd > 0 else pi) * .55 + o * .45 + Vector((0, 0, -.2 * L * .45)) + Vector((0, -.010, 0)), .005 + .001 * p, W, GOLD if p == 1 else KRISTALL) if sd > 0 else None
        for sd in (1, -1): s.blattklinge(F(.34, 0 if sd > 0 else pi), Vector((sd * .8, 0, -1)), Vector((0, -1, 0)), L * .30, L * .055, W, STOFF2 if p < 3 else SILBER, 0, .0012, 4, zier=False, rim=LEDER if p == 1 else GOLD)
        if p >= 3: # Beeren und Blütenkranz am Bogen
            for k in range(s.stufe(0, 0, 4, 7)): c = B[int(lerp(.15, .92, k / s.stufe(1, 1, 3, 6)) * (len(B) - 1))]; s.edelstein(c + Vector((0, -.016, 0)), Vector((0, -1, 0)), .0085 + .0015 * (k % 2), W, 1)
            s.fluegel(z0 - .06, s.stufe(0, 0, 2, 3), s.stufe(0, 0, .12, .16), .017, el0=.75, el1=1.25, mat=SILBER)
        if p == 4: # der Saft leuchtet
            s.lichtkern([c + Vector((0, -rb(i) * .97, 0)) for i, c in enumerate(B)], lambda t: .0040 * (1.1 - .7 * t)); s.lichtkern([Vector((sin(t * 9) * .0185, -cos(t * 9) * .0185, lerp(-.85, -.25, t))) for t in [i / 30 for i in range(31)]], .0026)
            for sd in (1, -1): # Schalen eines Geweihs hinter dem Bogen
                H = bogenlinie(Vector((sd * .004, .006, z0 - .06)), Vector((sd * .13, .05, z0 + .22)), Vector((sd * .20, .05, z0 + .42)), Vector((sd * .15, .03, z0 + .58)), n=6); s.cord(H, lambda t: .0115 * (1.1 - .85 * t), KNOCHEN, W, seg=6)
                for j, l in ((7, .15), (12, .13)): s.cord(bogenlinie(H[j], H[j] + Vector((-sd * .02, -.01, l * .6)), H[j] + Vector((-sd * .015, -.02, l)), n=4), lambda t: .0080 * (1.1 - .85 * t), KNOCHEN, W, seg=5)
        s.teil.v = [Vector((-q.x, q.y, q.z)) for q in s.teil.v]; [x.reverse() for x in s.teil.f]; [x.reverse() for x in s.teil.uv] # der Bogen öffnet sich vom Kopf weg, der Fisch hängt frei
    # ---------- Bootshaken ----------
    def bootshaken(s):
        """Gerader Schaft, oben Dorn und Haken aus Schiffseisen, gegenüber die blaue Lampe am Ausleger"""
        p = s.p; W = s.W; z1 = .96; g = s.stufe(.95, 1.05, 1.14, 1.24); s.schaft(-.95, z1 + .06, .0150); s.schneide(-.93, -.07, .013, mat=s.rand, n=4); s.wickel(-.17, .15, .0165, SEIL, .0042, 14); s.wickel(.66, .78, .0150, SEIL, .0040, 7); s.reif(-.185, .0185); s.reif(.165, .0180); s.reif(z1 - .03, .0195, .10, SILBER); s.reif(z1 + .055, .0205, .018); s.reif(z1 - .09, .0205, .014)
        s.schneide(z1 + .05, .22 * g, .019 * g, lambda t: leaf(lerp(.30, 1, t), .34), dick=.010, n=10) # Dorn
        def haken(sd, m):
            H = bogenlinie(*[Vector((sd * x * g, 0, z1 + z * g)) for x, z in ((.010, .01), (.060, .075), (.125, .088), (.172, .040), (.170, -.030), (.130, -.075))], n=6); n = len(H) - 1; br = lambda t: .021 * g * (.75 + .5 * sin(t * pi)) * (1 - smooth(.72, 1, t) * .96)
            for sg in (1, -1): # flacher Haken mit Grat
                def f(u, v): i = min(n - 1, int(v * n)); q = H[i].lerp(H[i + 1], v * n - i); d = (H[min(n, i + 1)] - H[max(0, i - 1 if v * n - i < .5 else i)]).normalized(); return q + Vector((-d.z, 0, d.x)) * (u - .5) * 2 * br(v) + Vector((0, -sg * .0095 * (1 - abs(u - .5) * 2) * (1 - .6 * v), 0))
                s.platte(f, 2, 26, W, m, .04, .42, None, zier=p >= 3, grat=False, aus=Vector((0, -sg, 0)))
            if p >= 3: # Wellenkämme auf dem Rücken des Hakens
                for k in range(s.stufe(0, 0, 3, 5)): t = lerp(.14, .62, k / s.stufe(1, 1, 2, 4)); i = int(t * n); d = (H[i + 1] - H[i - 1]).normalized(); q = Vector((-d.z, 0, d.x)) * sd; s.blattklinge(H[i] + q * br(t) * .7, q + d * .9, Vector((0, -1, 0)), (.055 if p == 3 else .080) * (1 - .10 * k), .011, W, SILBER, 0, .0016, 5, zier=False)
            if p == 4: s.zwei(lambda sg: s.lichtkern([q + Vector((0, -sg * .0085 * (1 - .6 * i / n), 0)) for i, q in enumerate(H)], lambda t: .0030 * (1.1 - .8 * t)))
            return H
        haken(1, SILBER)
        A = bogenlinie(Vector((-.010, 0, z1 - .10)), Vector((-.055 * g, 0, z1 - .01)), Vector((-.125 * g, 0, z1 + .015)), Vector((-.150 * g, 0, z1 - .02)), n=5); s.cord(A, lambda t: .0080 * (1.1 - .5 * t), SILBER, W, seg=6); s.cord([Vector((-.008, 0, z1 - .17)), Vector((-.06 * g, 0, z1 - .085)), A[6]], .0045, s.rand, W)
        s.laterne(A[-1], s.stufe(.80, .95, 1.10, 1.28))
        if p >= 2: s.rankung(.0160, .30, .64, 3, SILBER)
        if p >= 3: # Netz mit Glasschwimmern
            for k in range(7): a = k / 7 * 2 * pi; s.cord([Vector((sin(a + t * 1.6) * (.017 + .030 * sin(t * pi)), -cos(a + t * 1.6) * (.017 + .030 * sin(t * pi)), lerp(.82, .64, t))) for t in [i / 8 for i in range(9)]] , .0016, SEIL, W); s.cord([Vector((sin(a - t * 1.6) * (.017 + .030 * sin(t * pi)), -cos(a - t * 1.6) * (.017 + .030 * sin(t * pi)), lerp(.82, .64, t))) for t in [i / 8 for i in range(9)]] , .0016, SEIL, W)
            for a in (.4, 2.5, 4.6): s.stein(Vector((sin(a) * .036, -cos(a) * .036, .70)), .013, W)
            s.fluegel(z1 + .055, s.stufe(0, 0, 1, 2), s.stufe(0, 0, .10, .13), .018, el0=.95, el1=1.2)
        if p == 4: # Gischt: ein leuchtender Bogen um den Kopf
            s.lichtkern([Vector((sin(a) * .215, .010 * sin(a * 6), z1 + .06 + cos(a) * .215)) for a in [lerp(-1.25, 1.9, i / 34) for i in range(35)]], lambda t: .0012 + .0034 * sin(t * pi)); s.wickel(-.82, -.28, .0158, LICHT, .0019, 4)
            for k in range(5): a = lerp(-1.0, 1.7, k / 4); s.kristall(Vector((sin(a) * .245, 0, z1 + .06 + cos(a) * .245)), .050 + .012 * (k % 2), .0080, dreh=a)
    # ---------- Streitkolben ----------
    def streitkolben(s):
        """Der Kopf ist eine Bootsklampe: ein schwerer Fuß und zwei stumpfe Hörner, an denen einmal ein Tau festgemacht war"""
        p = s.p; W = s.W; g = s.stufe(.92, 1.0, 1.08, 1.18); L = .50; s.schaft(-.13, L, .0150, HOLZ, 8, lambda t: .0150 * (1 + .12 * sin(t * pi))); s.wickel(-.11, .12, .0168, SEIL if p < 3 else LEDER, .0040, 12); s.reif(.135, .0190, .016); s.reif(-.125, .0200, .020)
        s.grid(lambda u, v: Vector((sin(u * 2 * pi) * sin(clamp(.05 + v * .95) * pi) * .023, -cos(u * 2 * pi) * sin(clamp(.05 + v * .95) * pi) * .023, -.150 - cos(v * pi) * .022)), 10, 5, s.rand, W, closed=True)
        if p >= 2: s.rankung(.0170, .16, L - .10, 2, s.rand)
        c = Vector((0, 0, L + .100 * g)); X, Y = Vector((1, 0, 0)), Vector((0, 1, 0)) # Fuß der Klampe: vom Schaft zum Balken geschwungen, unten kantig
        P = [(.0175, -.012), (.030, -.004), (.031, .006), (.026, .016), (.027, .040), (.036, .066), (.050, .090)]
        def fuss(u, v): x = v * (len(P) - 1); i = min(len(P) - 2, int(x)); a = u * 2 * pi; r = lerp(P[i][0], P[i + 1][0], x - i) * g; k = (abs(sin(a)) ** 3 + abs(cos(a)) ** 3) ** -.333; return Vector((sin(a) * r * k, -cos(a) * r * k * .86, L + lerp(P[i][1], P[i + 1][1], x - i) * g))
        s.grid(fuss, 20, len(P) - 1, SILBER, W, closed=True, su=.24, sv=.12)
        def balken(e, lang, r0): # ein Stück: dicke Mitte, zwei stumpfe Hörner, leicht nach oben gezogen
            H = [c + e * x * lang + Vector((0, 0, (.050 * abs(x) ** 2.4) * g)) for x in [lerp(-1, 1, i / 26) for i in range(27)]]; rr = lambda t: r0 * (lerp(.50, 1.0, (1 - abs(2 * t - 1)) ** .75) + .10 * smooth(.80, .97, abs(2 * t - 1)))
            s.cord(H, rr, SILBER, W, seg=12); n = len(H) - 1
            for sd in (0, 1): # runde Kappen
                k = H[n * sd]; d = (H[-1] - H[-2] if sd else H[0] - H[1]).normalized(); q = d.orthogonal().normalized(); z = d.cross(q); r = rr(sd) * 1.05
                s.grid(lambda u, v: k + (q * cos(u * 2 * pi) + z * sin(u * 2 * pi)) * r * (1 if v < .3 else cos((v - .3) / .7 * pi / 2 * .98)) + d * (lerp(-.030, 0, v / .3) if v < .3 else sin((v - .3) / .7 * pi / 2) * r * .75) , 12, 7, s.rand, W, closed=True, su=.1, sv=.05)
            for t in ((.24,), (.20, .30), (.18, .26, .34), (.18, .26, .34))[p - 1]:
                for t in (t, 1 - t): i = round(t * n); f = (H[i + 1] - H[i - 1]).normalized(); q = f.orthogonal().normalized(); z = f.cross(q); s.cord([H[i] + (q * cos(b) + z * sin(b)) * (rr(i / n) + .001) for b in [j / 14 * 2 * pi for j in range(14)]], .0042, s.rand, W, True, 5)
            return H, rr
        balk = [balken(X, .178 * g, .0400 * g)] + ([balken(Y, .118 * g, .0360 * g)] if p >= 3 else [])
        tau = SEIL if p < 4 else GOLD; m = [] # das Tau, kreuzweise belegt wie an einer Klampe
        for i in range(97): t = i / 96 * 2 * pi; m.append(t)
        for lage in range(s.stufe(2, 2, 3, 3)):
            q = .058 - .011 * lage; s.cord([c + Vector((sin(t) * (q + .012) * 1.05, -cos(t) * (.043 + .003 * lage), -.028 * cos(2 * t + .3) + .014 * sin(t) - .010 - .009 * lage)) * g for t in [i / 26 * 2 * pi for i in range(26)]], .0062 * g, tau, W, True, 6)
            s.cord([Vector((sin(t), -cos(t) * .86, 0)) * (.0345 + .002 * lage) * g + Vector((0, 0, L + (.030 + .012 * lage) * g)) for t in [i / 20 * 2 * pi for i in range(20)]], .0062 * g, tau, W, True, 6)
        s.zwei(lambda sg: s.edelstein(c + (Vector((0, -sg * .0405, .010)) if p < 3 else Vector((0, -sg * .134, .056))) * g, Vector((0, -sg, .15 if p < 3 else .3)), s.stufe(.017, .021, .013, .014) * g, W, 1)) # der warme Stein
        if p >= 2: # stumpfe Knospe obenauf
            n = s.stufe(0, 5, 6, 8); h = s.stufe(0, .070, .092, .120)
            for k in range(n): a = k / n * 2 * pi + .3; e = Vector((sin(a), -cos(a), 0)); f = lambda u, v, e=e: c + Vector((0, 0, .030 * g + v * h)) + (e + Vector((-e.y, e.x, 0)) * (u - .5) * 1.3 * leaf(lerp(.35, .96, v), .4)) * (.028 + .016 * sin(v * pi * .9) - .018 * v ** 2) * g; s.platte(f, 4, 6, W, SILBER if k % 2 or p < 3 else GOLD, .035, h, dick=.003, rr=.0020, zier=False, grat=False, aus=e)
            s.stein(c + Vector((0, 0, .036 * g + h)), .013 * g, W, KRISTALL if p > 2 else GOLD)
            if p >= 3: s.stein(c + Vector((0, 0, .030 * g + h * .5)), .022 * g, W)
        if p == 4: # die Glut im Metall: Adern auf den Hörnern, ein ruhiger Reif darüber
            for H, rr in balk:
                for h_ in (H[3:11], H[16:24]): i0 = H.index(h_[0]); s.lichtkern([q + Vector((0, 0, rr((i0 + i) / 26) * .97)) for i, q in enumerate(h_)], .0036)
            s.lichtkern([c + Vector((sin(a) * .095, -cos(a) * .095, .115)) * g for a in [i / 40 * 2 * pi for i in range(41)]], .0024)
            for k in range(8): a = k * pi / 4; s.kristall(c + Vector((sin(a) * .095, -cos(a) * .095, .115)) * g, .030, .0055, dreh=a)
    # ---------- Schuldbuch ----------
    def schuldbuch(s):
        """Aufgeschlagen, Seiten nach -y, Rücken entlang z. Schwebt neben dem Helden; das Licht der Kerzen fällt auf die Zeilen."""
        p = s.p; W = s.W; B, H = s.stufe((.150, .235), (.168, .262), (.186, .290), (.205, .320)); rnd = random.Random(p); knick = .30; T = s.stufe(.022, .026, .031, .036)
        deck = lambda sd, x, z, h=0.: Vector((sd * x, -x * knick - h, z)); wolb = lambda x: T * (smooth(0, .16, x / B) * (1.12 - .42 * x / B)) + .003
        for sd in (1, -1):
            for h, aus, m in ((.004, -1, LEDER), (-.004, 1, LEDER)): s.platte(lambda u, v: deck(sd, lerp(.004, B, u), (v - .5) * H, h), 8 if p > 1 else 4, 10 if p > 1 else 5, W, m, B, H, s.rand if aus > 0 else None, .008, .0034, zier=p >= 2 and aus > 0, grat=False, aus=Vector((0, aus, 0)))
            b, hh = B * .94, H * .94; seite = lambda x, z, e=0.: deck(sd, x, z, wolb(x) + .004 + e); XS = [b * t for t in (0, .05, .12, .25, .45, .7, 1)]
            s.papier([[seite(x, (v - .5) * hh) for x in XS] for v in (0, .33, .66, 1)], Vector((0, -1, 0)))
            for z, n in ((-.5, Vector((0, 0, -1))), (.5, Vector((0, 0, 1)))): s.papier([[deck(sd, x, z * hh, .004) for x in XS], [seite(x, z * hh) for x in XS]], n)
            s.papier([[deck(sd, b, -.5 * hh, .004), deck(sd, b, .5 * hh, .004)], [seite(b, -.5 * hh), seite(b, .5 * hh)]], Vector((sd, 0, 0)))
            for k in range(s.stufe(8, 9, 10, 11)): # Zeilen: Posten links, Betrag rechts; niemand hat sie geschrieben
                z = lerp(.40, -.38, k / 10) * hh; e = rnd.uniform(.50, .74); m = LICHT if p == 4 or (p == 3 and k % 3 == 0) else DUNKEL
                if k > s.stufe(6, 7, 8, 11): continue
                for x0, x1 in ((.17, e), (.82, .92)): Q = [lerp(x0, x1, i / 3) * b for i in range(4)]; ab = len(s.teil.f); s.teil.add([seite(x, z + dz + .0008 * sin(x * 300), .0012) for x in Q for dz in (-.0024, .0024)], [[i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2] for i in range(3)], m, [(i * .01, 0, .1) for i in range(8)], [{'w': 1}] * 8); s.teil.richten(ab, lambda q: Vector((0, -1, 0)))
            for zz in (-1, 1): # Eckbeschläge außen und an den Seitenrändern
                for aus in (1, -1):
                    o = deck(sd, B * 1.012, zz * H * .506, -.006 if aus > 0 else .007); s.platte(lambda u, v: o + Vector((-sd, knick, 0)) * v * .30 * B * (1 - .55 * u) * .8 + Vector((0, 0, -zz)) * u * .30 * B * (1 - .55 * v) * .8, 3, 3, W, SILBER, .04, .04, s.rand if aus > 0 else None, .002, .0018, zier=False, grat=False, aus=Vector((0, aus, 0)))
            if p >= 2: s.edelstein(deck(sd, B * .52, 0, -.010), Vector((sd * knick, 1, 0)), .010 + .002 * p, W, 1.2); s.cord([deck(sd, B * .52 + cos(a) * B * .26, sin(a) * H * .26, -.0075) for a in [i / 28 * 2 * pi for i in range(28)]], .0030, s.rand, W, True, 4)
            if p >= 3:
                for k in range(8): a = k / 8 * 2 * pi; d = Vector((sd * cos(a), -knick * cos(a), sin(a))); s.blattklinge(deck(sd, B * .52, 0, -.008) + d * B * .10, d, Vector((sd * knick, 1, 0)), B * (.30 if k % 2 == 0 else .20), .010, W, SILBER if k % 2 else GOLD, 0, .0014, 5, zier=False)
        s.cord([Vector((0, .008, z * H * .52)) for z in (-1, -.5, 0, .5, 1)], .0125, LEDER, W, seg=8); [s.cord([Vector((cos(a) * .0150, .008 + sin(a) * .0150, z * H)) for a in [i / 10 * 2 * pi for i in range(10)]], .0034, s.rand, W, True, 5) for z in (-.40, -.16, .16, .40)]
        for k in range(s.stufe(0, 1, 1, 2)): # Blätter, die sich gerade wenden
            sd, h = ((1, .62), (-1, .30), (1, .16))[k]; hh = H * .93; Q = [Vector((0, -T * .4, 0))]
            for i in range(9): a = h + .75 * (i / 8) ** 1.5; Q.append(Q[-1] + Vector((sd * sin(a), -cos(a), 0)) * B * .93 / 9)
            for n in (-1, 1): s.papier([[q + Vector((0, n * .0004, (v - .5) * hh)) for q in Q] for v in (0, 1)], Vector((-sd * .8, n, 0)))
            for z in range(s.stufe(8, 9, 10, 11)): # auch das wendende Blatt ist beschrieben
                e = 6 + (z * 7 + k) % 3; m = LICHT if p == 4 or (p == 3 and z % 3 == 1) else DUNKEL; zz = lerp(.40, -.38, z / 10) * hh; ab = len(s.teil.f); s.teil.add([Q[i] + Vector((-sd * .0012, -.0012, zz + dz)) for i in range(2, e + 1) for dz in (-.0024, .0024)], [[i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2] for i in range(e - 2)], m, [(i * .01, 0, .1) for i in range(2 * e - 2)], [{'w': 1}] * (2 * e - 2)); s.teil.richten(ab, lambda q: Vector((-sd * .8, -1, 0)))
        LOT = Matrix.Rotation(radians(35), 3, 'X') # die Seiten liegen im Spiel schräg wie auf einem Pult: Kette und Kerzen folgen trotzdem dem Lot
        def lot(ab, o): s.teil.v[ab:] = [o + LOT @ (q - o) for q in s.teil.v[ab:]]
        ab0 = len(s.teil.v); kette = bogenlinie(Vector((0, .016, -H * .52)), Vector((.03, .03, -H * .52 - .09)), Vector((-.02, .05, -H * .52 - .19)), Vector((.03, .03, -H * .52 - s.stufe(.24, .28, .33, .38))), n=60); kette = s.kette(kette, .0205, .0095, .0025, SILBER)
        e = kette[-1] + Vector((0, 0, .004)); s.cord([e + Vector((0, 0, -.012 - .010 * i)) for i in range(5)], .0042, s.rand, W, seg=6); s.cord([e + Vector((cos(a) * .012, 0, -.066 + sin(a) * .012)) for a in [i / 10 * 2 * pi for i in range(10)]], .0032, s.rand, W, True, 5) ; lot(ab0, Vector((0, .016, -H * .52))) # ein Schlüssel, zu dem niemand die Tür kennt
        if p >= 3: s.kette([Vector((sin(a) * (B + .035), .035 + .02 * cos(a * 2), cos(a) * (H * .5 + .03))) for a in [lerp(.7 if p == 3 else .5, 2.5 if p == 3 else 2.7, i / 90) for i in range(91)]], .0205, .0090, .0023)
        if p == 4: s.kette([Vector((-sin(a) * (B + .035), .035 + .02 * cos(a * 2), cos(a) * (H * .5 + .03))) for a in [lerp(.5, 2.7, i / 90) for i in range(91)]], .0205, .0090, .0023)
        for x, y, z, h in ((-.62, .020, .505, .040), (.80, .012, .505, .060), (0, .060, .60, .052), (-1.28, -.01, .12, .055), (1.28, -.01, -.02, .045))[:s.stufe(1, 2, 3, 5)]: o = Vector((x * B, y - abs(x) * B * knick if abs(x) < 1 else y, z * H + (.012 if abs(x) < 1 else 0))); ab0 = len(s.teil.v); s.kerze(o, h * (1 + .08 * p), .0125 + .0008 * p, s.W); lot(ab0, o)

    # ---------- Dolche ----------
    def dolche(s):
        """Zwei kurze Klingen, gebaut wie Schlüssel: der Griff endet in einer Räute, der Rücken der Klinge trägt einen Bart. Ein Netz für beide Hände."""
        p = s.p; W = s.W; s.schaft(-.062, .058, .0118, LEDER, 5); s.wickel(-.056, .052, .0126, STOFF2, .0026, 9 if p < 3 else 11); s.reif(.062, .0155, .016); s.reif(-.064, .0150, .012); L, b = s.stufe((.235, .0165), (.275, .0185), (.315, .0205), (.360, .0225)); bg = s.stufe(.010, .018, .026, .034)
        fo = lambda t: (lerp(.86, 1.0, smooth(0, .45, t)) * (1 - smooth(.50, 1.02, t) ** 1.7)) * (1 - (.16 if p >= 3 else .06) * sin(t * 6.0) * (1 - t)); s.schneide(.074, L, b, fo, -bg, .0055, n=20, rille=.40)
        mitte = lambda t: -bg * (t * t - .35 * sin(t * pi))
        n = s.stufe(2, 3, 3, 4) # der Bart: Zähne am Rücken, jeder anders
        for k in range(n):
            t = .10 + .070 * k; hh, l = .0125, (.013, .019, .010, .016)[k] * (1 + .10 * p); o = Vector((mitte(t) - b * .93, 0, .074 + L * t)); V = [o + Vector((x, y, z)) for x in (.012, -l) for y in (-.0036, .0036) for z in (-hh * .5, hh * .5)]; ab = len(s.teil.f); s.teil.add(V, [[0, 1, 5, 4], [2, 3, 7, 6], [4, 5, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]], SILBER if p < 3 or k % 2 else GOLD, [(.01 * i, .012 * (i % 3), .02) for i in range(8)], [{'w': 1}] * 8, True); m = sum(V, Vector()) / 8
            for f in range(ab, len(s.teil.f)): # jede Fläche nach außen
                q = s.teil.f[f]; a, c, d = (s.teil.v[i] for i in q[:3]); nn = (c - a).cross(d - a); mm = sum((s.teil.v[i] for i in q), Vector()) / 4 - m
                if nn.dot(mm) < 0: q.reverse(); s.teil.uv[f].reverse()
        for sg in (1, -1): # Parierblätter, nach vorn gebogen wie ein Türriegel
            for sd in (1, -1): s.blattklinge(Vector((0, -sg * .0060, .066)), Vector((sd, 0, .55 if sd > 0 else .22)), Vector((0, -sg, 0)), s.stufe(.042, .054, .066, .080), .0095, W, s.rand, .0, .0016, 5, zier=False)
            if p >= 2: s.edelstein(Vector((0, -sg * .0160, .066)), Vector((0, -sg, 0)), s.stufe(0, .0068, .0085, .0100), W)
            if p >= 3: s.blattklinge(Vector((0, -sg * .0062, .078)), Vector((mitte(.35) * .4, 0, 1)), Vector((0, -sg, 0)), .105 if p == 3 else .135, .0095, W, GOLD, -.001, .0012, 6, zier=False)
            if p == 4: s.lichtkern([Vector((mitte(t), -sg * (.0052 * (1 - .72 * t) + .0004), .074 + t * L)) for t in [lerp(.30, .95, i / 12) for i in range(13)]], lambda t: .0026 * (1.1 - .8 * t))
        r = s.stufe(.0165, .0185, .0200, .0215); c = Vector((0, 0, -.074 - r)) # die Räute: ein Ring, darin je nach Pracht ein Dreipass
        s.cord([c + Vector((sin(a), 0, cos(a) * 1.08)) * r for a in [i / 20 * 2 * pi for i in range(20)]], s.stufe(.0036, .0040, .0042, .0044), s.rand, W, True, 6)
        for k in range(s.stufe(0, 3, 3, 5)): a = k / s.stufe(1, 3, 3, 5) * 2 * pi; s.cord([c + (Vector((sin(a), 0, cos(a))) * .52 + Vector((sin(x), 0, cos(x))) * .34) * r for x in [i / 8 * 2 * pi for i in range(8)]], .0019, SILBER, W, True, 4)
        if p >= 3: [s.edelstein(c + Vector((0, -sg * .0015, 0)), Vector((0, -sg, 0)), .0062, W, 1) for sg in (1, -1)]
        if p >= 3: s.fluegel(-.066, 1, .034 if p == 3 else .046, .0068, .012, -.5, -.5)
        if p == 4: # Schattenflügel hinter der Parierstange, wie ein Nachtfalter, der ruht
            s.fluegel(.070, 3, .098, .0090, .010, .70, 1.25)
            for sd in (1, -1): s.kristall(Vector((sd * .054, 0, .118)), .034, .0050)
    # ---------- Großaxt ----------
    def grossaxt(s):
        """Eine Fälleraxt, die einen Winter lang nicht aus der Hand gelegt wurde. Je prächtiger, desto mehr Eis wächst aus dem Eisen."""
        p = s.p; W = s.W; z0, z1 = -.40, .66; g = s.stufe(1.04, 1.12, 1.20, 1.30); ax = lambda z: .020 * sin((z - z0) / (z1 - z0) * pi * 1.6) - .010 * smooth(-.25, z0, z)
        P = [Vector((ax(z), 0, z)) for z in [lerp(z0, z1 + .10 * g, i / 26) for i in range(27)]]; s.cord(P, lambda t: .0158 * (1 + .55 * smooth(.10, 0, t) - .10 * sin(t * pi) + .16 * smooth(.80, .95, t)), HOLZ, W, seg=8) # Stiel mit Rehfuß
        wick = lambda a, b, um, m, d=.0040: s.cord([Vector((ax(lerp(a, b, i / 70)) + sin(i / 70 * um * 2 * pi) * .0178, -cos(i / 70 * um * 2 * pi) * .0178, lerp(a, b, i / 70))) for i in range(71)], d, m, W, seg=4)
        wick(-.13, .12, 15, LEDER); wick(-.34, -.24, 6, SEIL if p < 3 else LEDER)
        for z in ((-.14, .13) if p == 1 else (-.14, .13, -.23, -.35)): s.cord([Vector((ax(z) + sin(a) * .0195, -cos(a) * .0195, z)) for a in [i / 14 * 2 * pi for i in range(14)]], .0044, LEDER if p == 1 else s.rand, W, True, 5)
        c = Vector((ax(z1), 0, z1)); H, T = .150 * g, .215 * g # Kopf: Nacken als Keil, breites Blatt mit Bart
        oben = lambda x: lerp(.038, .092, smooth(.0, 1, x) ** 1.4) * g + .018 * g * smooth(.75, 1, x); unten = lambda x: -(lerp(.036, .044, smooth(0, .35, x)) + .098 * smooth(.38, 1, x) ** 1.3) * g
        m = PLATTE if p >= 3 else SILBER; nx, nz = 12, 8
        for sg in (1, -1):
            def f(u, v):
                x = u; z = lerp(unten(x), oben(x), v); k = 1 - (2 * v - 1) ** 2; xx = .012 + x * T + .030 * g * smooth(.6, 1, x) * k; dick = (lerp(.0225, .0085, x / .80) if x < .80 else lerp(.0085, .0006, (x - .80) / .20)) * g * (.80 + .20 * k); return c + Vector((xx, -sg * dick, z))
            V = [f(i / nx, j / nz) for j in range(nz + 1) for i in range(nx + 1)]; ab = len(s.teil.f); s.teil.add(V, [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i] for j in range(nz) for i in range(nx)], m, [((i / nx, j / nz, min((nx - i) / nx * T, min(j, nz - j) / nz * H)) if m == PLATTE else (i / nx * T, j / nz * H, min((nx - i) / nx * T, min(j, nz - j) / nz * H))) for j in range(nz + 1) for i in range(nx + 1)], [{'w': 1}] * len(V)); s.teil.richten(ab, lambda q: Vector((0, -sg, 0)))
            if p >= 2: # Zierkante entlang des Bartes und Stein im Auge
                s.cord([f(u, .055) + Vector((0, -sg * .0012, 0)) for u in [i / 12 for i in range(12)]], .0026, s.rand, W, seg=4); s.cord([f(u, .945) + Vector((0, -sg * .0012, 0)) for u in [i / 12 for i in range(12)]], .0026, s.rand, W, seg=4); s.edelstein(c + Vector((.004, -sg * .0265 * g, 0)), Vector((0, -sg, 0)), s.stufe(0, .013, .017, .021), W, 1.25)
            if p >= 3: # Eisblumen, zum Rand hin offen
                for k in range(5): e = lerp(-1.0, .95, k / 4); s.blattklinge(c + Vector((.040 * g, -sg * .0205 * g, 0)), Vector((cos(e), -sg * -.10, sin(e))), Vector((0, -sg, 0)), (.105, .125, .140, .115, .080)[k] * g, .0100, W, GOLD if k % 2 else SILBER, 0, .0014, 6, zier=False)
            if p == 4: s.lichtkern([f(.93, v) + Vector((0, -sg * .0016, 0)) for v in [lerp(.05, .95, i / 14) for i in range(15)]], lambda t: .0010 + .0028 * sin(t * pi))
        K = [(-.066, .021, .030), (-.026, .024, .036), (.016, .0235, .038)] # Nacken mit Schlagfläche und Auge
        s.grid(lambda u, v: (lambda i, t: c + Vector((lerp(K[i][0], K[i + 1][0], t) * g, 0, 0)) + (lambda a, k: Vector((0, -cos(a) * lerp(K[i][1], K[i + 1][1], t) * k * g, sin(a) * lerp(K[i][2], K[i + 1][2], t) * k * g)))(u * 2 * pi, (abs(sin(u * 2 * pi)) ** 5 + abs(cos(u * 2 * pi)) ** 5) ** -.2))(min(1, int(v * 2)), v * 2 - min(1, int(v * 2))), 16, 2, SILBER, W, closed=True, su=.2, sv=.08)
        V = [c + Vector((-.066 * g, -cos(a) * .021 * k * g, sin(a) * .030 * k * g)) for a in [i / 16 * 2 * pi for i in range(16)] for k in [(abs(sin(a)) ** 5 + abs(cos(a)) ** 5) ** -.2]]; ab = len(s.teil.f); s.teil.add(V, [list(range(16))], s.rand, [(q.y, q.z, .01) for q in V], [{'w': 1}] * 16, True); s.teil.richten(ab, lambda q: Vector((-1, 0, 0)))
        for z in (-.046, .046): s.cord([c + Vector((ax(z1 + z) - c.x + sin(a) * .0215 * g, -cos(a) * .0215 * g, z * g)) for a in [i / 14 * 2 * pi for i in range(14)]], .0050, s.rand, W, True, 5)
        if p >= 2: # Keil aus Fell unter dem Kopf, damit das Schmelzwasser nicht am Stiel herunterläuft
            rnd = random.Random(p); n = s.stufe(0, 12, 16, 20)
            for k in range(n * 2): a = k / n * 2 * pi + rnd.uniform(-.1, .1); e = Vector((sin(a), -cos(a), 0)); o = Vector((ax(z1 - .07), 0, z1 - .058 * g - .022 * (k // n))); s.blattklinge(o + e * .016, Vector((0, 0, -1)) + e * .42, e, rnd.uniform(.050, .078), .0095, W, FELL, -.004, .0010, 3, zier=False, rim=None)
        if p >= 3: # Eis wächst aus dem Nacken
            for k, (x, z, dx, dz, h, r) in enumerate(((-.060, .010, -1, .25, .110, .0130), (-.054, .028, -.75, .9, .090, .0110), (-.056, -.016, -.9, -.55, .080, .0100), (-.030, .040, -.25, 1, .105, .0120), (.020, .062, .15, 1, .085, .0100), (.075, .078, .35, 1, .070, .0085), (-.062, -.004, -1, -.1, .070, .0085))[:5 if p == 3 else 7]):
                h *= g * (1 if p == 3 else 1.45); d = Vector((dx, .12 * (-1) ** k, dz)).normalized(); ab = len(s.teil.v); s.kristall(Vector((0, 0, h * .30)), h, r * (1 if p == 3 else 1.2), dreh=k); M = Vector((0, 0, 1)).rotation_difference(d).to_matrix(); o = c + Vector((x, 0, z)) * g; s.teil.v[ab:] = [o + M @ q for q in s.teil.v[ab:]]
            ab = len(s.teil.v); s.rankung(.0172, .17, .52, 3, SILBER); s.teil.v[ab:] = [q + Vector((ax(q.z), 0, 0)) for q in s.teil.v[ab:]]
        if p == 4: # der Atem des Winters um den Kopf
            s.lichtkern([c + Vector((sin(a) * .200, .012 * sin(a * 5), cos(a) * .200)) * g for a in [lerp(-2.5, .15, i / 30) for i in range(31)]], lambda t: .0008 + .0030 * sin(t * pi))
            for k in range(6): a = lerp(-2.3, .0, k / 5); s.kristall(c + Vector((sin(a) * .225, 0, cos(a) * .225)) * g, .040 + .014 * (k % 2), .0065, dreh=k)
            ab = len(s.teil.v); s.wickel(.18, .50, .0166, LICHT, .0016, 4); s.teil.v[ab:] = [q + Vector((ax(q.z), 0, 0)) for q in s.teil.v[ab:]]
    # ---------- Harfe ----------
    def harfe(s):
        """Aus einem Spant geschnitten, mit Saiten aus Segelgarn. Säule bei +x (vom Helden weg), Schallkasten bei -x, der Griff unten in der Beuge."""
        p = s.p; W = s.W; g = s.stufe(.92, 1.0, 1.06, 1.13); K = lambda x, z, y=0.: Vector((x * g, y, z * g))
        saeule = bogenlinie(K(-.035, -.045), K(.060, -.040), K(.135, .035), K(.172, .165), K(.168, .300), K(.128, .415), K(.120, .455), n=7) # der Spant: außen gewölbt wie eine Bordwand
        hals = bogenlinie(K(.120, .455), K(.060, .430), K(-.010, .455), K(-.085, .505), K(-.150, .500), n=7)
        kasten = bogenlinie(K(-.030, -.055), K(-.070, .060), K(-.108, .200), K(-.140, .350), K(-.155, .498), n=7)
        def balken(P, br, di, mat, n=8, ecke=.45): # Vierkant mit runden Ecken entlang P in der xz-Ebene
            m = len(P) - 1
            def f(u, v): i = round(v * m); t = (P[min(m, i + 1)] - P[max(0, i - 1)]).normalized(); q = Vector((t.z, 0, -t.x)); a = u * 2 * pi + pi / n; k = (abs(sin(a)) ** (2 / ecke) + abs(cos(a)) ** (2 / ecke)) ** (-ecke / 2); return P[i] + q * cos(a) * k * br(v) + Vector((0, sin(a) * k * di(v), 0))
            l = sum((a - b).length for a, b in zip(P, P[1:])); ab = len(s.teil.f); s.grid(f, n, m, mat, W, closed=True, su=.12, sv=l)
            for k in range(ab, len(s.teil.f)): s.teil.uv[k] = [(x[1], x[0], .1) for x in s.teil.uv[k]] # Maserung der Länge nach
            for i, d in ((0, P[0] - P[1]), (m, P[m] - P[m - 1])): V = [f(k / n, i / m) for k in range(n)]; ab = len(s.teil.f); s.teil.add(V, [list(range(n))], mat, [(q.x, q.z, .1) for q in V], [{'w': 1}] * n, True); s.teil.richten(ab, lambda q, d=d: d)
        balken(kasten, lambda t: lerp(.034, .015, t) * g, lambda t: lerp(.046, .020, t) * g, HOLZ, 12, .6); balken(saeule, lambda t: (.0150 + .0040 * sin(t * pi)) * g, lambda t: .0125 * g, HOLZ, 8); balken(hals, lambda t: (.0170 + .0050 * sin(t * pi)) * g, lambda t: .0115 * g, HOLZ, 8)
        for k in range(s.stufe(3, 4, 5, 5)): i = int(lerp(.16, .86, k / s.stufe(2, 3, 4, 4)) * (len(saeule) - 1)); s.zwei(lambda sg: s.stein(saeule[i] + Vector((0, -sg * .0135 * g, 0)), .0050, W, SILBER if p == 1 else GOLD)) # Nägel der alten Planken
        n = s.stufe(9, 11, 13, 15); sm = LICHT if p >= 3 else SEIL # Saiten vom Schallkasten zum Hals
        for k in range(n):
            t = (k + .5) / n; a = kasten[int(lerp(.10, .92, t) * (len(kasten) - 1))]; H = hals[int(lerp(.12, .90, t) * (len(hals) - 1))]; a = a + Vector((lerp(.030, .013, t) * g, 0, 0)); s.cord([a, H + Vector((0, -.0135 * g, -.004))], s.stufe(.0013, .0012, .0012, .0014), sm, W, seg=3)
            s.cord([H + Vector((0, y * g, -.002)) for y in (-.0215, .0165)], .0030, SILBER if p < 3 or k % 2 else GOLD, W, seg=5) # Wirbel
        # Kopf: ein Steven, der sich wie eine Welle einrollt
        c = saeule[-1]; r = s.stufe(.030, .036, .042, .050) * g; wl = [c + Vector((r * .95, 0, r * .35)) + Vector((-cos(a), 0, sin(a))) * r * (1 - .72 * i / 24) for i, a in ((i, i / 24 * 2.7 * pi) for i in range(25))]; s.cord([c + Vector((-.004, 0, -.020))] + wl, lambda t: .0125 * g * (1.05 - .72 * t), HOLZ if p < 3 else SILBER, W, seg=7); s.zwei(lambda sg: s.stein(wl[-1] + Vector((0, -sg * .004, 0)), .0070, W, KRISTALL if p > 1 else SILBER))
        s.cord([kasten[2] + Vector((cos(a) * .040 * g, sin(a) * .052 * g, .004)) for a in [i / 18 * 2 * pi for i in range(18)]], .0036, LEDER if p == 1 else s.rand, W, True, 5)
        for sg in (1, -1): # Schalllöcher als Muscheln, Beschläge
            for t, q in ((.30, .017), (.55, .0135), (.76, .010)): o = kasten[int(t * (len(kasten) - 1))] + Vector((0, -sg * lerp(.0465, .0215, t) * g, 0)); s.muschel(o, Vector((0, -sg, 0)), Vector((-.25, 0, 1)), q * g, W)
            if p >= 2: s.cord([q + Vector((0, -sg * .0130 * g, 0)) for q in saeule[4:-3]], .0024, s.rand, W, seg=4); s.cord([q + Vector((0, -sg * .0120 * g, .008 * g)) for q in hals[2:-2]], .0022, s.rand, W, seg=4)
            if p >= 3: # silberne Wellenblätter auf Säule und Hals
                for k in range(5): i = int(lerp(.20, .84, k / 4) * (len(saeule) - 1)); d = (saeule[i + 1] - saeule[i]).normalized(); s.blattklinge(saeule[i] + Vector((0, -sg * .0125 * g, 0)), d + Vector((d.z, 0, -d.x)) * .55, Vector((0, -sg, 0)), .062 if p == 3 else .085, .0110, W, SILBER if k % 2 == 0 else GOLD, .003, .0014, 5, zier=False)
                s.edelstein(hals[len(hals) // 2] + Vector((0, -sg * .0165 * g, .002)), Vector((0, -sg, 0)), s.stufe(0, 0, .013, .017), W, 1)
        if p >= 3: # Gischtkämme außen am Spant
            for k in range(s.stufe(0, 0, 4, 7)): i = int(lerp(.34, .90, k / s.stufe(1, 1, 3, 6)) * (len(saeule) - 1)); d = (saeule[i + 1] - saeule[i - 1]).normalized(); q = Vector((d.z, 0, -d.x)); s.blattklinge(saeule[i] + q * .012, q + d * 1.0, Vector((0, -1, 0)), .070 if p == 3 else .105 - .008 * abs(k - 3), .0115, W, SILBER, 0, .0015, 5, zier=False)
        for x, L in ((-.004, .17), (.014, .13)) + (((.030, .20),) if p >= 3 else ()): # Bänder und kleine Muscheln unten am Fuß
            s.wehen(lambda q: clamp((-.05 - q.z) / .15)); o = K(-.020, -.060); s.grid(lambda u, v: o + Vector((x + (u - .5) * .016 + .016 * sin(v * 5 + x * 90) * v, .006 * sin(v * 7), -L * v)), 1, 7, STOFF, W, su=.03, sv=L); e = o + Vector((x + .016 * sin(5 + x * 90), 0, -L)); s.zwei(lambda sg: s.muschel(e + Vector((0, -sg * .003, -.008)), Vector((0, -sg, 0)), Vector((0, 0, 1)), .0115, W)); s.wehen(None)
        if p == 4: # der Ton, der noch in der Luft steht
            for k in range(3): r = .10 + .045 * k; o = K(.01, .22); s.lichtkern([o + Vector((sin(a) * r * 1.35, .010 * sin(a * 7 + k), cos(a) * r * 1.9)) for a in [lerp(-.62, .62, i / 16) + (pi / 2 - .25) for i in range(17)]] if k else [q + Vector((.006 * g, 0, 0)) for q in saeule[5:-3]], (lambda t: .0006 + .0022 * sin(t * pi)) if k else .0030)
            for k in range(5): a = lerp(.7, 2.0, k / 4); s.kristall(K(.01, .22) + Vector((sin(a) * .285, 0, cos(a) * .40)), .034, .0052, dreh=k)

    # ---------- Welle 3 ----------
    def schmiedehammer(s):
        """Kopf aus dem Eisen des Flusstors: vorn eine Bahn, hinten eine Finne, in der Mitte die Niete, die gehalten hat"""
        p = s.p; W = s.W; g = s.stufe(.94, 1.0, 1.08, 1.16); L = .56; X, Z = Vector((1, 0, 0)), Vector((0, 0, 1)); s.schaft(-.15, L + .02, .0165, HOLZ, 9, lambda t: .0165 * (1 + .14 * sin(t * pi * 1.1) + .16 * smooth(.12, 0, t))); s.wickel(-.13, .10, .0190, LEDER, .0044, 11); s.reif(.112, .0205, .016); s.reif(-.145, .0215, .018)
        if p >= 2: s.rankung(.0178, .15, L - .10, 2.5)
        c = Z * (L + .012 * g); M = SILBER # Querschnitte entlang x: (x, halbe Höhe, halbe Tiefe, Eckigkeit)
        Q = [(-.158, .044, .0045, 8), (-.150, .045, .0085, 8), (-.105, .044, .024, 6), (-.066, .040, .034, 6), (-.052, .037, .036, 6), (-.044, .046, .043, 7), (.044, .046, .043, 7), (.052, .037, .036, 6), (.070, .037, .036, 5), (.088, .046, .044, 4), (.104, .054, .052, 4), (.150, .055, .053, 4), (.160, .049, .047, 4)]
        P = lambda q, a, k=1.: (lambda r: c + (X * q[0] + Vector((0, sin(a) * r * q[2] * k, cos(a) * r * q[1] * k))) * g)((abs(sin(a)) ** q[3] + abs(cos(a)) ** q[3]) ** (-1 / q[3]))
        n = 20; V = [P(q, i / n * 2 * pi + pi / n) for q in Q for i in range(n + 1)]; UV = [(q[0], i / n * .28, .1) for q in Q for i in range(n + 1)]; ab = len(s.teil.f); m = n + 1; s.teil.add(V, [[j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i] for j in range(len(Q) - 1) for i in range(n)], M, UV, [{'w': 1}] * len(V)); s.teil.richten(ab, lambda q: Vector((0, q.y, q.z - c.z)))
        for q, d in ((Q[0], -X), (Q[-1], X)): V = [P(q, i / n * 2 * pi + pi / n) for i in range(n)]; ab = len(s.teil.f); s.teil.add(V, [list(range(n))], M, [(v.y, v.z, .1) for v in V], [{'w': 1}] * n, True); s.teil.richten(ab, lambda q, d=d: d)
        for x, r in (((-.048, 1.0), (.048, 1.0)) if p < 3 else ((-.048, 1.0), (.048, 1.0), (.100, 1.0), (-.100, 1.0))): q = min(Q, key=lambda t: abs(t[0] - x)); s.cord([P((x, max(q[1], .044), max(q[2], .040) if abs(x) < .06 else q[2], q[3]), i / 28 * 2 * pi, 1.03) for i in range(28)], .0052 * g, s.rand, W, True, 5)
        s.cord([c + Z * .040 * g, c + Z * .066 * g], .020 * g, HOLZ, W, seg=8); s.cord([c + Z * .056 * g + (X * cos(a) + Vector((0, sin(a), 0))) * .021 * g for a in [i / 14 * 2 * pi for i in range(14)]], .0045, s.rand, W, True, 5)
        s.zwei(lambda sg: s.edelstein(c + Vector((0, -sg * .044 * g, 0)), Vector((0, -sg, 0)), s.stufe(.014, .017, .021, .023) * g, W, 1, SILBER if p == 1 else KRISTALL))
        for sg in (1, -1):
            v = Vector((0, -sg, 0))
            for x, z in ((-.032, .032), (.032, .032), (-.032, -.032), (.032, -.032)): s.stein(c + (X * x + Z * z) * g + v * .043 * g, .0062 * g, W, s.rand)
            if p >= 2: # die Punze auf der Bahn: ein Tor mit einem Keil
                o = c + X * .127 * g + v * .0535 * g; s.cord([o + (X * x + Z * z) * g for x, z in ((-.013, -.030), (-.013, .010), (0, .028), (.013, .010), (.013, -.030))], .0021 * g, GOLD if p < 4 else LICHT, W, seg=4); s.cord([o + (X * x + Z * z) * g for x, z in ((-.006, -.030), (0, -.006), (.006, -.030))], .0021 * g, GOLD if p < 4 else LICHT, W, seg=4)
            if p >= 3: # Blätter, die den Kopf fassen
                for x, d, l in ((-.056, -1, .085), (.056, 1, .040)):
                    for k in (-1, 0, 1): s.blattklinge(c + (X * x + Z * k * .020) * g + v * .040 * g, X * d + Z * k * .32, v, l * (1.15 if k == 0 else .85) * g, .0125 * g, W, GOLD if k else SILBER, -.012 if d < 0 else .004, .0015, 5, zier=False)
        if p >= 3:
            for sd in (1, -1): s.blattklinge(c + X * sd * .040 * g + Z * .046 * g, Vector((sd * .75, 0, 1)), Vector((0, -1, 0)), s.stufe(0, 0, .085, .125) * g, .016 * g, W, SILBER, 0, .0018, 6, zier=False); s.blattklinge(c + X * sd * .022 * g + Z * .050 * g, Vector((sd * .28, 0, 1)), Vector((0, -1, 0)), s.stufe(0, 0, .10, .155) * g, .014 * g, W, GOLD, 0, .0018, 6, zier=False)
            s.stein(c + Z * .078 * g, .017 * g, W)
        if p == 4: # Glut in den Fugen, Funken, die nicht fallen
            for x in (-.074, .078): q = (x, .041, .036, 5); s.lichtkern([P(q, i / 28 * 2 * pi, 1.02) for i in range(29)], .0036 * g)
            s.lichtkern([P((.1605, .038, .036, 4), i / 28 * 2 * pi) for i in range(29)], .0030 * g); rnd = random.Random(2)
            for k in range(9): a = k * .7; s.kristall(c + Vector((.205 + .035 * sin(k * 2.1), .060 * sin(a * 2.3), .075 * cos(a * 1.7))) * g, .020 + .010 * (k % 3), .0042, dreh=a)
            s.lichtkern([Vector((sin(t * 5 * pi) * .0195, -cos(t * 5 * pi) * .0195, lerp(.14, L - .07, t))) for t in [i / 40 for i in range(41)]], .0018)
    def lanze(s):
        """Schwer und kaum länger als ein Speer, das Blatt glatt: Man zieht sie wieder heraus. Ein Teller schützt die Hand vor der Hitze"""
        p = s.p; W = s.W; X, Z = Vector((1, 0, 0)), Vector((0, 0, 1)); s.schaft(-.95, 1.02, .0150, HOLZ, 16, lambda t: .0150 * (1.10 - .24 * t)); s.schneide(-.93, -.15, .013, lambda t: leaf(lerp(.4, 1, t)), n=5); s.reif(-.90, .0185, .03); s.wickel(-.20, .20, .0172, LEDER, .0036, 13); s.reif(-.215, .0195); R = s.stufe(.058, .068, .080, .092); z0 = .235
        s.grid(lambda u, v: Vector((sin(u * 2 * pi), -cos(u * 2 * pi), 0)) * lerp(R, .0165, smooth(0, 1, v) ** .55) * (1 + .05 * cos(u * 16 * pi) * (1 - v) * (p > 1)) + Z * (z0 + .125 * v), 24, 7, SILBER, W, closed=True, su=.36, sv=.14); s.grid(lambda u, v: Vector((sin(u * 2 * pi), -cos(u * 2 * pi), 0)) * lerp(R * .97, .016, v) + Z * (z0 + .004 + .040 * v), 24, 2, DUNKEL, W, closed=True); s.cord([Vector((sin(a), -cos(a), 0)) * R * (1 + .05 * cos(a * 8) * (p > 1)) + Z * z0 for a in [i / 32 * 2 * pi for i in range(32)]], .0044, s.rand, W, True, 5); s.reif(z0 + .130, .0195, .02)
        L, b = s.stufe((.34, .023), (.39, .026), (.44, .030), (.48, .034)); fo = lambda t: lerp(.62, 1, smooth(0, .22, t)) * (1 - t ** 2.6) ** .9 if t < 1 else 0; s.reif(.995, .0195, .05); s.grid(lambda u, v: Vector((sin(u * 2 * pi), -cos(u * 2 * pi) * lerp(1, .7, v), 0)) * lerp(.0185, .0120, v) + Z * (.99 + .10 * v), 10, 3, SILBER, W, closed=True, su=.1, sv=.1); s.schneide(1.05, L, b, fo, dick=.0095, n=20, rille=.35 if p > 1 else 0)
        if p >= 2: s.rankung(.0158, .40, .94, 3.5); s.zwei(lambda sg: s.edelstein(Vector((0, -sg * .0155, 1.065)), Vector((0, -sg, 0)), s.stufe(0, .010, .014, .017), W))
        if p >= 3:
            for k in range(8): a = k * pi / 4; e = Vector((sin(a), -cos(a), 0)); s.blattklinge(e * .020 + Z * (z0 + .115), e * .55 + Z, e, .085 if k % 2 else .120, .0135, W, GOLD if k % 2 else SILBER, .010, .0016, 5, zier=False)
            for sd in (1, -1): s.blattklinge(X * sd * .012 + Z * 1.02, X * sd * .34 + Z, Vector((0, -1, 0)), s.stufe(0, 0, .15, .21), .0135, W, GOLD, 0, .0016, 6, zier=False) # schmiegt sich an, nichts hakt
            s.wehen(lambda q: clamp((.88 - q.z) / .30)); n = 7
            for x, l in ((.014, .42), (-.010, .32)): # Wimpel, unten versengt
                f = lambda u, v: Vector((sd_(x) * (.010 + .010 * smooth(0, .15, v) + .055 * v + u * lerp(.006, .046, smooth(0, .3, v))) + .012 * sin(v * 8 + x * 90), .010 * sin(v * 6 + x * 50) + (u - .5) * .030, 0.895 - v * l - .03 * v * abs(u - .5))); s.grid(f, 2, 8, STOFF, W, su=.05, sv=l); s.grid(lambda u, v: f(u, lerp(.80 - .05 * (round(u * 2) % 2), 1.0, v)) + Vector((.0015, 0, -.012 * v * (round(u * 2) % 2))), 2, 2, DUNKEL, W); s.cord([f(u, .795 - .05 * (round(u * 2) % 2)) for u in (0, .5, 1)], .0022, LICHT, W, seg=4)
            s.wehen(None); s.reif(.89, .018, .022)
        if p == 4:
            s.zwei(lambda sg: s.lichtkern([Vector((0, -sg * .0088 * (1 - .75 * t), 1.10 + t * (L - .08))) for t in [i / 12 for i in range(13)]], lambda t: .0040 * (1.1 - .9 * t))); s.lichtkern([Vector((sin(a), -cos(a), 0)) * R * .72 + Z * (z0 + .040) for a in [i / 32 * 2 * pi for i in range(33)]], .0036)
            for k in range(3): s.lichtkern([Vector((sin(a), -cos(a), 0)) * lerp(.060, .034, t) + Z * (1.08 + .10 * k + .10 * t) for t in [i / 16 for i in range(17)] for a in [t * 1.5 * pi + k * 2.1]], lambda t: .0004 + .0024 * sin(t * pi)) # Glut, die mitsteigt
    def trommelstab(s):
        """Eine Wurzel, die eine kleine Rahmentrommel hält. Die Trommel ist ein Geschenk der Goblins, der Stab ist elbisch"""
        p = s.p; W = s.W; X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)); R = s.stufe(.105, .118, .130, .142); c = Z * (.80 + R + .035); T = s.stufe(.030, .032, .035, .037)
        stab = bogenlinie(Vector((0, 0, -.95)), Vector((.008, .004, -.55)), Vector((-.004, -.003, -.15)), Vector((0, 0, .15)), Vector((.012, .004, .45)), Vector((-.006, 0, .72)), Vector((0, 0, .815)), n=5); s.cord(stab, lambda t: .0165 * (1 + .12 * sin(t * 31) * smooth(.62, .7, t) + .30 * smooth(.90, 1, t) - .22 * (1 - t)), HOLZ, W, seg=8); s.wickel(-.14, .14, .0185, LEDER, .0040, 10); s.reif(-.93, .0165, .035, s.rand)
        for sd in (1, -1): # zwei Wurzeln greifen um den Rahmen
            for ph, r, e in ((0, .0118, 2.55), (.014, .0085, 1.75)): P = [Z * .74 + Y * ph * sd] + [c + (X * sd * sin(a) - Z * cos(a)) * (R + .012 + ph) + Y * (ph * 1.4 * sd + .010 * sin(a * 3)) for a in [lerp(.22, e if p > 1 else e * .72, i / 14) for i in range(15)]]; s.cord(P, lambda t, r=r: r * (1.15 - .80 * t), HOLZ, W, seg=6)
        K = lambda a, r, y: c + (X * sin(a) + Z * cos(a)) * r + Y * y; rei = lambda r, y, d, m, n=36, sg=5: s.cord([K(i / n * 2 * pi, r, y) for i in range(n)], d, m, W, True, sg)
        s.grid(lambda u, v: K(u * 2 * pi, R + .0035 * sin(v * pi), lerp(-T, T, v)), 32, 3, HOLZ if p < 3 else LEDER, W, closed=True, su=.8, sv=T * 2); rei(R + .002, T, .0052, s.rand); rei(R + .002, -T, .0052, s.rand)
        for sg in (1, -1): # gespannte Haut: eine ebene Stelle im Federfeld
            V = [K(0, 0, -sg * (T + .008))] + [K(i / 24 * 2 * pi, R * r, -sg * (T + .008 * (1 - r))) for r in (.35, .70, .99) for i in range(24)]; F = [[0, 1 + i, 1 + (i + 1) % 24] for i in range(24)] + [[1 + 24 * j + i, 25 + 24 * j + i, 25 + 24 * j + (i + 1) % 24, 1 + 24 * j + (i + 1) % 24] for j in (0, 1) for i in range(24)]; ab = len(s.teil.f); s.teil.add(V, F, FEDER, [(.5332 + v.x * .022, .6621 + (v.z - c.z) * .022, .1) for v in V], [{'w': 1}] * len(V)); s.teil.richten(ab, lambda q, sg=sg: -Y * sg)
            y = -sg * (T + .0062); zm = LEDER if p < 3 else LICHT # Zeichen: der Berg, der atmet, darunter die Adern
            for h, br in ((.52, .62), (.30, .40), (.10, .20)): s.cord([K(0, 0, y - sg * .0016) + X * x * br * R + Z * (R * (h * (1 - abs(x) ** 1.3) - .18)) for x in [lerp(-1, 1, i / 10) for i in range(11)]], s.stufe(.0026, .0026, .0028, .0034), zm, W, seg=4)
            for x in (-.45, 0, .45): s.cord([K(0, 0, y - sg * .0010) + X * (x * R + .010 * sin(t * 9 + x * 5)) + Z * R * lerp(-.28, -.74 + .16 * abs(x), t) for t in [i / 7 for i in range(8)]], .0022, STOFF2 if p < 4 else LICHT, W, seg=4)
        for k in range(s.stufe(9, 10, 12, 12)): n = s.stufe(9, 10, 12, 12); a, b = k / n * 2 * pi, (k + .5) / n * 2 * pi; s.cord([K(a, R + .007, T), K(b, R + .008, -T), K(a + 2 * pi / n, R + .007, T)], .0021, SEIL, W, seg=3) # Schnürung
        s.wehen(lambda q: .25)
        for sd in (1, -1): # zwei Klöppel an Schnüren
            o = K(sd * 1.62, R + .014, 0); e = o + X * sd * .022 - Z * .105; s.cord(bogenlinie(o, o + X * sd * .020 - Z * .045, e, n=4), .0022, SEIL, W, seg=3); s.stein(e - Z * .006, s.stufe(.0125, .014, .015, .016), W, KNOCHEN if p < 3 else GOLD)
        s.wehen(None)
        for k in range(s.stufe(2, 3, 4, 5)): z = .70 - .030 * k; s.cord([Vector((sin(a) * .024, -cos(a) * .024 , z + .005 * sin(a + k * 2))) for a in [i / 16 * 2 * pi for i in range(16)]], .0036, GOLD if k % 2 or p > 1 else SEIL, W, True, 5) # Kupferringe am Hals
        for x, L in ((.018, .13), (-.016, .10)): s.wehen(lambda q: clamp((.60 - q.z) / .15)); s.grid(lambda u, v: Vector((x + (u - .5) * .022 + x * 1.2 * v, -.022 - .006 * sin(v * 6), .60 - L * v)), 1, 5, STOFF, W, su=.03, sv=L); s.wehen(None)
        if p >= 2: s.zwei(lambda sg: s.edelstein(Vector((0, -sg * .0245, .775)), Vector((0, -sg, 0)), s.stufe(0, .012, .015, .018), W)); s.rankung(.0180, .18, .55, 2)
        if p >= 3: # oben treibt die Wurzel, Rindenblätter und Knochen fassen den Rahmen
            for k in range(s.stufe(0, 0, 5, 9)): n = s.stufe(1, 1, 5, 9); a = lerp(-1.05, 1.05, k / (n - 1)); s.blattklinge(K(a, R + .004, 0), X * sin(a) + Z * cos(a), -Y, s.stufe(0, 0, .070, .105) * (1.25 - .55 * abs(a)), .0145, W, GOLD if k % 2 else SILBER, 0, .0018, 6, zier=False)
            for a in (.80, 1.25, -.80, -1.25): s.stein(K(a, R + .009, -T * .1), .0095, W, KRISTALL)
        if p == 4: # der Schlag, der noch durch den Boden läuft
            for k in range(3): r = R + .040 + .030 * k; s.lichtkern([K(a, r, 0) for a in [lerp(-1.15 + .2 * k, 1.15 - .2 * k, i / 18) + (pi / 2 if k % 2 else -pi / 2) for i in range(19)]], lambda t: .0006 + .0026 * sin(t * pi))
            for sg in (1, -1): s.lichtkern([K(i / 32 * 2 * pi, R * .90, -sg * (T + .0045)) for i in range(33)], .0026)
            for k in range(6): a = (k + .5) / 6 * 2 * pi; s.kristall(K(a, R + .125, 0) + Z * .02, .030, .0055, dreh=a)
def sd_(x): return 1 if x > 0 else -1

# Familie: (Bauplan, Haltung, Beigabe). Haltung: stab = senkrecht im Fackelarm, hand = rechte Hand, links = linke Hand, haende = am Skelett beider Hände,
# arm = aufrecht im angewinkelten linken Arm; Beigabe paar = dasselbe Netz noch einmal in der linken Hand, Klinge am Unterarm entlang;
# schwebt = neben der linken Schulter, ohne Hand (Garderobe.cs führt sie nach).
FAMILIEN = dict(speer=(Schmied.speer, 'stab', 'schild'), schwert=(Schmied.schwert, 'hand', None), bogen=(Schmied.bogen, 'links', 'koecher'), kristallstab=(Schmied.kristallstab, 'stab', None), sternstab=(Schmied.sternstab, 'stab', None), spinnenstab=(Schmied.spinnenstab, 'stab', None), faeden=(None, 'haende', None),
    krummstab=(Schmied.krummstab, 'stab', None), bootshaken=(Schmied.bootshaken, 'stab', None), streitkolben=(Schmied.streitkolben, 'hand', None), schuldbuch=(Schmied.schuldbuch, 'schwebt', None),
    dolche=(Schmied.dolche, 'hand', 'paar'), grossaxt=(Schmied.grossaxt, 'hand', None), harfe=(Schmied.harfe, 'arm', None),
    schmiedehammer=(Schmied.schmiedehammer, 'hand', None), lanze=(Schmied.lanze, 'stab', None), handreife=(None, 'haende', None), trommelstab=(Schmied.trommelstab, 'stab', None))
def waffe(name, p):
    s = Schmied(); s.neu(p); (Schmied.schild if name == 'schild' else FAMILIEN[name][0])(s); return fertig(s, f'waffe_{name}_{p}')
