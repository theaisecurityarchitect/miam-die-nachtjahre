"""Bausteine für getragene Stücke: Gewänder, Stiefel, Gürtel, Schultern, Helme, Schmuck, Steine."""
from symbol_mehr import *
def loft(prof, mat, falten=0, tief=.0, offen=None, n=96, fein=5, dick=.025, wo=None):
    """Hülle aus liegenden Ellipsen (y, rx, rz[, cx]). Winkel 0 zeigt nach vorn. offen(t) = halber Öffnungswinkel in Grad. tief(t) = Faltentiefe."""
    p = weich([(q[1], q[0], q[2]) for q in prof], fein); cx = weich([(q[3] if len(q) > 3 else 0, 0, 0) for q in prof], fein); m = len(p); ft = fkt(tief); ec, fl = [], []
    for i in range(m):
        t = i / (m - 1); o = math.radians(offen(t)) if offen else 0
        for k in range(n + 1):
            a = o + (TAU - 2 * o) * k / n; f = 1 + ft(t) * (math.sin(a * falten) + .35 * math.sin(a * falten * 2.3 + t * 4)) if falten else 1; ec.append((cx[i].x + p[i].x * math.sin(a) * f, p[i].y, p[i].z * math.cos(a) * f))
    fl = [(i * (n + 1) + k, i * (n + 1) + k + 1, (i + 1) * (n + 1) + k + 1, (i + 1) * (n + 1) + k) for i in range(m - 1) for k in range(n)]; o = netz_('Loft', ec, fl, mat)
    if dick: o.modifiers.new('d', 'SOLIDIFY').thickness = dick
    if wo is not None: wo.extend([ec[i * (n + 1):(i + 1) * (n + 1)] for i in range(m)])
    return o
def streuen(vorlagen, orte, mat, glatt=False):
    """Viele Kopien weniger Vorlagen als ein Netz. orte: (Matrix, Vorlagennummer)."""
    ec, fl = [], []; q = [([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]) for o in vorlagen]
    for m, k in orte: a = len(ec); vs, fs = q[k % len(q)]; ec += [m @ v for v in vs]; fl += [tuple(a + i for i in f) for f in fs]
    for o in vorlagen: bpy.data.objects.remove(o)
    return netz_('Besatz', ec, fl, mat, glatt)
def besatz(ringe, mat, vorl, reihen=10, je=26, ab=0., bis=1., abstand=.03, wirr=.12, heben=.25, vorn=360, seite=0):
    """Federn oder Fell auf einem loft (ringe aus wo=)."""
    orte = []; m = len(ringe); n = len(ringe[0]) - 1
    for r in range(reihen):
        t = ab + (bis - ab) * r / max(reihen - 1, 1); i = min(m - 2, int(t * (m - 1)))
        for k in range(je):
            j = int((k + (.5 if r % 2 else 0) + zufall(-wirr, wirr)) / je * n) % n; p = V(ringe[i][j]); q = V(ringe[i + 1][j]); s = V(ringe[i][(j + 2) % n]) - V(ringe[i][j - 2]); y = (q - p).normalized(); no = s.cross(y).normalized()
            if no.dot(V((p.x, 0, p.z))) < 0: no = -no
            if p.z < -.12: continue
            y = (y + no * heben + V([zufall(-wirr, wirr) for _ in range(3)])).normalized(); x = y.cross(no).normalized(); z = x.cross(y); mt = Matrix((x, y, z)).transposed().to_4x4(); mt.translation = p + no * abstand; orte.append((mt @ Matrix.Scale(zufall(.85, 1.15), 4), Z.r.randrange(3)))
    return streuen(vorl, orte, mat)
def fellvorlage(l=.2, b=.035): return [klinge(l * g, lambda q: b * (1 - q) ** .7, b * .5, STOFFLOS(), krumm=lambda q, s=s: s * .3 * l * q * q, n=5) for g, s in ((1, .5), (.8, -.6), (1.15, .1))]
def STOFFLOS(): return tuch('#808080')
def naht_(pts, mat, d=.012, lang=.06, quer=.05):
    """Grobe Stiche entlang einer Linie."""
    p = weich(pts, 14); t = []; weg = 0; nx = 0
    for a, b in zip(p, p[1:]):
        weg += (b - a).length
        if weg >= nx: r = (b - a).normalized(); s = V((-r.y, r.x, 0)); t.append(rohr([a - s * quer, a + V((0, 0, .03)), a + s * quer + r * .02], d, mat, seg=6)); nx += lang * 1.6
    return leer(t)
MANTEL = [(.74, .17, .15), (.66, .36, .2), (.5, .43, .25), (.2, .40, .26), (-.08, .34, .24), (-.5, .48, .33), (-.95, .62, .42)]
@motiv
def mantel(mat=None, saum=None, innen=None, falten=9, nur=0, wo=None):
    """Langer Mantel auf unsichtbarer Büste."""
    m = mat or tuch('#c8c0b0'); g = saum or metall(SILBER); r = wo if wo is not None else []; t = [loft(MANTEL, m, falten, lambda q: .10 * max(0, q - .5) * 2, lambda q: 3 + 16 * max(0, q - .5), wo=r)]
    for s in (-1, 1): t += [rohr([(.33 * s, .56, 0), (.52 * s, .36, .02), (.62 * s, .02, .08), (.66 * s, -.34, .16)], [.17, .165, .15, .19], m, seg=22, fein=10), rohr([(.655 * s, -.3, .15), (.665 * s, -.38, .165)], [.19, .2], g, seg=22, fein=2)]; t.append(rohr([tuple(V(q[0 if s > 0 else -1]) + V((0, 0, .015))) for q in r], .018, g, roh=True, seg=7))
    t.append(loft([(.72, .19, .17), (.82, .22, .19), (.88, .25, .2)], m, offen=lambda q: 14 + q * 16)); t.append(rohr(r[-1][::4], .02, g, roh=True, seg=7)); return leer(t)
@motiv
def brustharnisch(mat=None, zier=None, stein_=None, ranken=1):
    m = mat or metall('#8a93a6', .3); g = zier or metall(GOLD, .24); t = [loft([(.62, .2, .15), (.56, .38, .22), (.34, .5, .32), (.05, .46, .32), (-.25, .35, .26), (-.42, .4, .3), (-.6, .5, .36)], m)]
    t += [loft([(-.22, .37, .28), (-.32, .375, .285)], g), rohr([(math.sin(w) * .22, .62, math.cos(w) * .17) for w in (TAU * i / 40 for i in range(41))], .028, g, roh=True)]
    if ranken: t += [lege(klinge(.75, blattbreite(.09, .5), .06, g, n=20), 0, -.24, .33)] + [rohr([(.04 * s, -.1, .345), (.25 * s, .05, .33), (.33 * s, .28, .28), (.18 * s, .36, .33), (.14 * s, .24, .345)], [.028, .026, .02, .014, .004], g, seg=8) for s in (-1, 1)] + [lege(kugel(.075, stein_ or S.edelstein(Z.pal[1], Z.pal[2], .8), 3), 0, .32, .36)]
    for s in (-1, 1): t += [rohr([(.26 * s, .5, 0), (.44 * s, .42, .02), (.56 * s, .26, .04), (.6 * s, .1, .05)], [.13, .17, .165, .15], m, seg=24, fein=10), rohr([(.6 * s, .12, .05), (.605 * s, .06, .05)], [.155, .165], g, seg=24, fein=2)]
    return leer(t)
UMHANG = [(.72, .2, .15), (.62, .36, .22), (.4, .46, .28), (0, .56, .32), (-.5, .68, .38), (-.95, .8, .44)]
@motiv
def umhang(mat=None, saum=None, falten=8, tief=.09, weit=34, wo=None):
    m = mat or tuch('#3a4a7a'); r = wo if wo is not None else []; t = [loft(UMHANG, m, falten, lambda q: tief * max(0, q - .12) * 1.6, lambda q: 2 + weit * max(0, q - .16) ** .8, wo=r)]
    if saum: t += [rohr([q[0] for q in r], .02, saum, roh=True, seg=7), rohr([q[-1] for q in r], .02, saum, roh=True, seg=7), rohr(r[-1][::3], .02, saum, roh=True, seg=7)]
    return leer(t)
@motiv
def stiefel(mat=None, sohle=None, zier=None, hoch=.8, paar=1, umschlag=1, ranken=1, extra=None):
    """Stiefelpaar, Spitze nach rechts."""
    m = mat or leder('#5a3a24'); so = sohle or leder('#1e1410'); g = zier or metall(SILBER, .22); y0 = hoch
    def einer():
        t = [loft([(y0, .25, .22, -.12), (y0 * .5, .225, .2, -.12), (-.05, .175, .165, -.12), (-.3, .17, .16, -.11), (-.46, .22, .175, -.04), (-.58, .34, .19, .08), (-.68, .43, .2, .15), (-.76, .45, .2, .17)], m), loft([(-.75, .47, .215, .17), (-.80, .475, .22, .17), (-.84, .46, .21, .17)], so, dick=0), lege(kugel(.18, so, 3, form=lambda c: V((c.x, c.y * .55, c.z * 1.05))), -.16, -.88)]
        t.append(lege(platte([(math.cos(w) * .46 + .17, math.sin(w) * .21) for w in (TAU * i / 36 for i in range(36))], .02, so, 0), 0, -.84, 0, rx=90))
        if umschlag: t.append(loft([(y0 + .02, .275, .245, -.12), (y0 - .08, .285, .255, -.12), (y0 - .17, .262, .235, -.12)], g if umschlag == 2 else m, 5, .03))
        if ranken: t += [rohr([(-.12, -.1, .175), (-.02, .1, .195), (-.2, .3, .2), (-.04, .48, .215)], [.02, .02, .016, .005], g, seg=7), lege(klinge(.26, blattbreite(.06), .03, g, n=10), -.1, .1, .19, rz=-40), lege(klinge(.22, blattbreite(.05), .03, g, n=10), -.14, .32, .2, rz=46)] + [rohr([(-.1 + math.sin(w) * .19, -.27 + .05 * math.sin(w), math.cos(w) * .18) for w in (TAU * i / 30 for i in range(30))], .022, g, roh=True, zu=True, seg=7)]
        if extra: t += extra()
        return leer(t)
    e = [lege([einer()], .0, .02, .25)]
    if paar: e.append(lege([einer()], -.3, .1, -.45, ry=14))
    return leer(e)
@motiv
def gurt(mat=None, schnalle=None, breit=.17, zier=None, naehte=1):
    """Gürtel als liegender Ring, Schnalle vorn."""
    m = mat or leder('#5a3a24'); g = zier or metall(GOLD, .24); r = []; t = [loft([(breit, .84, .6), (0, .86, .62), (-breit, .84, .6)], m, dick=.05, wo=r)]
    if naehte: t += [rohr([(math.sin(w) * .872, y, math.cos(w) * .632) for w in (TAU * i / 80 for i in range(80))], .01, S.tuch('#d8c49a'), roh=True, zu=True, seg=5) for y in (breit * .8, -breit * .8)]
    t.append(schnalle if schnalle else lege([reif(.21, .045, g, n=40), lege(klinge(.42, blattbreite(.09, .5), .06, g, n=14), 0, -.21, .02), lege(kugel(.07, S.edelstein(Z.pal[1], Z.pal[2], .8), 3), 0, 0, .06)], 0, 0, .68)); return lege([leer(t)], rx=22)
@motiv
def schultern(mat=None, zier=None, lagen=3, stein_=None, spitz=.0):
    """Schulterpaar aus Blattlagen."""
    m = mat or metall('#8a93a6', .3); g = zier or metall(GOLD, .24); t = []
    for s in (-1, 1):
        k = []
        for i in range(lagen):
            b = .43 - i * .03; u = [(math.cos(w) * b, math.sin(w) * b * (.72 if math.sin(w) > 0 else 1.0 + spitz) - .0) for w in (TAU * j / 44 for j in range(44))]; k.append(lege([schale(u, lambda r, i=i: .27 * (1 - r * r), m, dicke=.04), rohr([(*p, .0) for p in u], .024, g, roh=True, zu=True, seg=8)], .06 * i, -.17 * i + .1, -.09 * i, rz=0, rx=-6 * i))
        if stein_: k.append(lege(kugel(.075, stein_, 3), 0, .12, .28))
        t.append(lege(k, .47 * s, .06, 0, ry=s * 24, rz=-s * 16))
    return leer(t)
@motiv
def helm(mat=None, zier=None, fluegel_=1):
    m = mat or metall('#8a93a6', .28); g = zier or metall(GOLD, .24); t = [loft([(.82, .01, .01), (.76, .15, .16), (.6, .3, .32), (.35, .4, .43), (.05, .42, .45), (-.2, .41, .43), (-.5, .37, .38)], m, offen=lambda q: 0 if q < .5 else min(36, (q - .5) * 260)), rohr([(math.sin(w) * .425, .1 - .02 * math.cos(w), math.cos(w) * .455) for w in (TAU * i / 50 for i in range(50))], .032, g, roh=True, zu=True)]
    t += [rohr([(0, .1, .46), (0, .4, .43), (0, .66, .28), (0, .84, .02), (0, .74, -.25)], [.03, .045, .045, .05, .02], g), lege(klinge(.42, blattbreite(.06, .4), .04, g, n=12), 0, .14, .47, rz=180)]
    if fluegel_: t += [lege([lege(klinge(.62 - .13 * i, blattbreite(.1, .4), .03, g if i == 0 else m, n=14), 0, 0, .02 * i, rz=-s * (14 + 24 * i)) for i in range(3)], .42 * s, .1, .08, ry=s * 30) for s in (-1, 1)]
    return leer(t)
@motiv
def stirnreif(mat=None, stein_=None, spitze=1, d=.028):
    m = mat or metall(SILBER, .18); t = [rohr([(math.sin(w) * .72, .13 * max(0, math.cos(w)) ** 6 * spitze, math.cos(w) * .6) for w in (TAU * i / 80 for i in range(80))], d, m, roh=True, zu=True)]
    if spitze: t += [rohr([(.05 * s, .1, .62), (.2 * s, .28, .58), (.38 * s, .2, .52), (.6 * s, .04, .38)], [.02, .026, .02, .004], m, seg=8) for s in (-1, 1)] + [lege(klinge(.4, blattbreite(.09, .4), .04, m, n=14), 0, .06, .62)] + [lege(klinge(.26, blattbreite(.06, .4), .03, m, n=12), .22 * s, .12, .57, rz=-s * 30) for s in (-1, 1)]
    if stein_: t.append(lege([geschliffen('tropfen', .12, stein_)], 0, .2, .67))
    return lege([leer(t)], rx=20)
# ------------------------------------------------------------------ Steine und Schmuck
def umr(form, r):
    if form == 'rund': return [(math.cos(TAU * i / 16) * r, math.sin(TAU * i / 16) * r) for i in range(16)]
    if form == 'eck': return [(x * r, y * r) for x, y in ((.45, .95), (-.45, .95), (-.8, .6), (-.8, -.6), (-.45, -.95), (.45, -.95), (.8, -.6), (.8, .6))]
    if form == 'tropfen': return [(math.sin(w) * r * .82 * math.sin(w / 2) ** .9, math.cos(w) * r * -1 * -1 * 1.05) for w in (TAU * i / 16 for i in range(16))][::-1]
    if form == 'blatt': return [(math.sin(w) * r * .62 * (1 if abs(math.cos(w)) < .98 else 1), math.copysign(abs(math.cos(w)) ** .85, math.cos(w)) * r * 1.12) for w in (TAU * i / 14 for i in range(14))][::-1]
    if form == 'sechs': return [(math.sin(w) * r, math.cos(w) * r) for w in (TAU * i / 6 for i in range(6))][::-1]
    if form == 'raute': return [(x * r, y * r) for x, y in ((0, 1.1), (-.34, .55), (-.72, 0), (-.34, -.55), (0, -1.1), (.34, -.55), (.72, 0), (.34, .55))]
    if form == 'kissen': return [(math.copysign(abs(math.cos(w)) ** .55, math.cos(w)) * r * .85, math.copysign(abs(math.sin(w)) ** .55, math.sin(w)) * r * .85) for w in (TAU * (i + .5) / 16 for i in range(16))]
@motiv
def geschliffen(form='rund', r=.5, mat=None):
    """Geschliffener Stein: Tafel, Kronenfacetten, Rundist, Pavillon."""
    u = umr(form, r); n = len(u); h = r * .42; mi = lambda i, f: ((u[i % n][0] + u[(i + 1) % n][0]) / 2 * f, (u[i % n][1] + u[(i + 1) % n][1]) / 2 * f); ec = [(x, y, 0) for x, y in u] + [(*mi(i, .84), h * .55) for i in range(n)] + [(x * .56, y * .56, h) for x, y in u] + [(0, 0, h * 1.02)] + [(*mi(i, .5), -r * .45) for i in range(n)] + [(0, 0, -r * .85)]; a, b, c, d, e, f = 0, n, 2 * n, 3 * n, 3 * n + 1, 4 * n + 1; fl = []
    for i in range(n): j = (i + 1) % n; fl += [(a + i, a + j, b + i), (b + i, a + j, c + j), (b + i, c + j, c + i), (a + i, b + i, c + i), (c + i, c + j, d), (a + j, a + i, e + i), (a + j, e + i, e + j), (e + i, f, e + j)]
    return netz_('Stein', ec, fl, mat or S.edelstein(Z.pal[1], Z.pal[2], .7), False)
def krappen(form, r, mat, n=8, d=.03): u = umr(form, r); k = len(u); return leer([rohr([(x * 1.03, y * 1.03, -.05) for x, y in u], d, mat, zu=True, fein=3, seg=8)] + [rohr([(u[i][0] * 1.1, u[i][1] * 1.1, -.14), (u[i][0] * 1.08, u[i][1] * 1.08, .02), (u[i][0] * .86, u[i][1] * .86, r * .22)], [d * 1.2, d * 1.1, d * .5], mat, seg=8) for i in range(0, k, max(1, k // n))])
def halskette(pracht, mat=None, unten=.4, d=.028):
    p = [(-.62, 1.25, -.35), (-.42, .85, -.1), (-.12, unten + .1, 0), (0, unten, .02), (.12, unten + .1, 0), (.42, .85, -.1), (.62, 1.25, -.35)]
    return rohr(p, .026, leder('#6b4528')) if pracht < 2 else kette(p, mat or metall(GOLD if pracht > 2 else SILBER, .24), .06 if pracht < 4 else .068, .016 if pracht < 4 else .019)
def ringband(r=.62, d=.1, mat=None, flach=.75, spitz=0): 
    """Stehender Ring, Kopf oben."""
    n = 80; return rohr([(math.sin(TAU * i / n) * r, math.cos(TAU * i / n) * r + spitz * max(0, math.cos(TAU * i / n)) ** 10, 0) for i in range(n)], lambda q: d * (1 + .35 * max(0, math.cos(q * TAU)) ** 3), mat or metall(SILBER, .18), roh=True, zu=True, seg=16, flach=flach)
