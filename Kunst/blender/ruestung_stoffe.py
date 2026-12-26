"""Gemeinsame Werkstoffe aller Ausrüstungsstücke: 16 kachelbare Bilder in einem 4x4-Bogen, dazu die Ranke für Säume.
blender -b --factory-startup -P ruestung_stoffe.py
Farbe grau (der Shader tönt), Maske: R Metall, G Vertiefung, B Adern (leuchten ab Pracht 3), A Glätte.
Feld k liegt in Spalte k%4, Reihe k//4 von UNTEN gezählt, so liest es auch Ruestungsbau.cs."""
import os, math, numpy as np
sin, cos, pi = math.sin, math.cos, math.pi
ORT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ruestung/')
N = 512; X, Y = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N)
RNG = np.random.default_rng(7)

def rausch(fx, fy=None, okt=4, h=.55):
    """Kachelbares Rauschen, Werte etwa 0..1"""
    fy = fy or fx; F = np.fft.fft2(RNG.standard_normal((N, N))); kx = np.fft.fftfreq(N, 1 / N)[None]; ky = np.fft.fftfreq(N, 1 / N)[:, None]; A = np.zeros((N, N)); a = 1.
    for o in range(okt): r = np.hypot(kx / (fx * 2 ** o), ky / (fy * 2 ** o)); B = np.real(np.fft.ifft2(F * np.exp(-(r - 1) ** 2 * 6))); A += a * B / B.std(); a *= h
    return np.clip(.5 + A / A.std() * .20, 0, 1)
def linie(D, P, r, X=X, Y=Y):
    n = len(P)
    for i in range(n - 1):
        a, b = np.array(P[i]), np.array(P[i + 1]); d = b - a; q = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / (d @ d + 1e-12), 0, 1); np.minimum(D, np.hypot(X - a[0] - q * d[0], Y - a[1] - q * d[1]) - r(i / n), out=D)
def blatt(D, p, w, L, b, X=X, Y=Y, ader=True):
    c, s = cos(w), sin(w); x = (X - p[0]) * c + (Y - p[1]) * s; y = -(X - p[0]) * s + (Y - p[1]) * c; t = np.clip(x / L, 0, 1); k = b * np.sin(np.pi * t ** .8) * (1 - .3 * t)
    d = np.maximum(np.abs(y) - k, np.maximum(-x, x - L))
    if ader: d = np.where(np.abs(y) < b * .10, np.maximum(d, b * .10 - np.abs(y)), d)
    np.minimum(D, d, out=D)
def maske(D, w): return np.clip(.5 - D / w, 0, 1)
def weich(A, r):
    k = np.hypot(np.fft.fftfreq(A.shape[1])[None], np.fft.fftfreq(A.shape[0])[:, None]); return np.real(np.fft.ifft2(np.fft.fft2(A) * np.exp(-2 * (np.pi * k * r) ** 2)))
def normal(H, st):
    dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * .5 * st; dy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * .5 * st; l = np.sqrt(dx * dx + dy * dy + 1); return np.stack([-dx / l, -dy / l, 1 / l], -1) * .5 + .5
def mix(a, b, t): return a + (b - a) * t

def smst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ornament():
    """Symmetrische Ranke für eine einzelne Platte: u quer, v von der Wurzel zur Spitze. Stamm, Volutenpaare, Blätter."""
    U = np.abs(X - .5); D = np.full(X.shape, 9.); st = lambda t: .0055 * (1.2 - .7 * t)
    linie(D, [(0, .06), (0, .93)], lambda t: .006 * (1.25 - .8 * t), U)
    for k, (y, g) in enumerate(((.10, 1.), (.30, 1.08), (.50, .92), (.68, .70))):
        # Volute: wächst vom Stamm nach außen oben und rollt sich über der Schulter ein
        P = [(0, y - .06), (.03 * g, y - .01), (.065 * g, y + .06 * g)]
        for i in range(27): t = i / 26; a = pi - .15 - t * 6.4; r = .105 * g * (1 - t) ** .7 + .006; P.append((.195 * g + cos(a) * r - .01 * t, y + .125 * g + sin(a) * r))
        linie(D, P, st, U)
        blatt(D, (.02, y - .03), .35, .19 * g, .030 * g, U); blatt(D, (.05 * g, y + .03), -.05, .16 * g, .024 * g, U); blatt(D, (.29 * g, y + .17 * g), .75, .15 * g, .026 * g, U); blatt(D, (.10 * g, y + .19 * g), 1.9, .10 * g, .020 * g, U)
    blatt(D, (0, .84), pi / 2, .14, .03, U)
    return D
def ranke():
    W, H = 1024, 256; X2, Y2 = np.meshgrid((np.arange(W) + .5) / W * 4, (np.arange(H) + .5) / H); D = np.full(X2.shape, 9.)
    for o in (-4, 0, 4):
        linie(D, [(o + t / 24, .5 + .17 * sin(t / 24 * pi)) for t in range(97)], lambda t: .030, X2, Y2)
        for k in range(4):
            sg = 1 if k % 2 == 0 else -1; x = o + k + .5
            linie(D, [(x - .30 + .34 * q - .16 * sin(q * 5) * q, .5 + sg * (.13 - .30 * q + .16 * q * q)) for q in [i / 14 for i in range(15)]], lambda t: .024 * (1.1 - .6 * t), X2, Y2)
            for dx, dy, w, L, b in ((-.02, .19, -.9, .40, .085), (.06, .17, -.1, .30, .06), (-.12, .18, None, .26, .055)): blatt(D, (x + dx, .5 + sg * dy), pi + sg * .75 if w is None else sg * w, L, b, X2, Y2)
    for y in (.045, .955): np.minimum(D, np.abs(Y2 - y) - .026, out=D)
    return maske(D, .02)
def brokat():
    D = np.full(X.shape, 9.)
    for cx, cy, g in ((.5, .5, 1), (0, 0, .62), (1, 0, .62), (0, 1, .62), (1, 1, .62)):
        for k in range(8): blatt(D, (cx + cos(k * pi / 4) * .02, cy + sin(k * pi / 4) * .02), k * pi / 4, (.17 if k % 2 == 0 else .10) * g, .022 * g)
        np.minimum(D, np.abs(np.hypot(X - cx, Y - cy) - .205 * g) - .005, out=D)
    for b in ((0, 0), (1, 0), (0, 1), (1, 1)):
        d = np.array(b) - .5; w = math.atan2(d[1], d[0]); m = .5 + d * .52
        for sg in (1, -1): blatt(D, m, w + sg * .8, .10, .020); blatt(D, m, w + pi + sg * .8, .10, .020)
    return maske(D, .010)
def koeper(f=64): a = np.sin((X * f + Y * f) * 2 * pi); return .5 + .5 * a * np.sin((X - Y) * f * .5 * 2 * pi)
def sterne():
    D = np.full(X.shape, 9.)
    for cx, cy, g in ((.5, .5, 1.), (0, 0, .7), (1, 0, .7), (0, 1, .7), (1, 1, .7)):
        for k in range(8): blatt(D, (cx, cy), k * pi / 4 + pi / 2, (.12 if k % 2 == 0 else .06) * g, .010 * g, ader=False)
    return maske(D, .006)

def kratzer(n=70):
    """Feine Kratzer in alle Richtungen, kachelnd"""
    D = np.full(X.shape, 9.); R = np.random.default_rng(3)
    for _ in range(n):
        p = R.random(2); a = R.random() * 2 * pi; l = R.uniform(.05, .28); b = R.uniform(-.25, .25); P = [(p[0] + cos(a + b * t) * l * t, p[1] + sin(a + b * t) * l * t) for t in (0, .33, .66, 1)]
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                if all(-.1 < q[0] + ox < 1.1 and -.1 < q[1] + oy < 1.1 for q in (P[0], P[-1])) or (ox == 0 and oy == 0): linie(D, [(x + ox, y + oy) for x, y in P], lambda t: 0.)
    return maske(D, .0022)
def felder():
    """Je Feld: Farbe (H,W,3), Höhe, Stärke, Metall, Vertiefung, Adern, Glätte"""
    G, F_ = .5 + (rausch(3) - .5) * .45, rausch(40, okt=3); nul = np.zeros((N, N)); eins = nul + 1; grau = lambda a: np.repeat(a[..., None], 3, -1); orn = ornament(); O = maske(orn, .010); K_ = np.clip(-orn / .009, 0, 1) ** 1.5 * .85 + .15 * O; Od = np.clip(-orn / .02, 0, 1)
    ritz = kratzer(); w = koeper(); b = brokat(); st = sterne(); L = []
    fein = koeper(96)
    L.append((grau(.75 + .25 * G + .12 * (fein - .5)), fein * .5 + F_ * .5, 1.6, nul, .85 + .15 * fein, nul, .22 + .1 * G)) # 0 dunkler Unterstoff
    L.append((grau((.62 + .22 * G) * (.92 + .16 * w) + b * .34), w * .35 + b * 1.1, 2.2, nul, .8 + .2 * w, b * .25, .16 + b * .34)) # 1 Brokat
    L.append((grau((.74 + .16 * G) * (.93 + .14 * w) + b * .10), w * .40 + b * .7, 2.0, nul, .8 + .2 * w, b * .25, .16 + b * .26)) # 2 Damast
    def metall(farb, dellen, tief=1.): g = rausch(3, okt=5); h = dellen * .34 - ritz * .035 + (rausch(9, okt=2) - .5) * .10; return grau(farb * (.86 + .16 * g) * (1 - .05 * ritz)), h, 2.2 * tief, eins * .92, eins, nul, np.clip(.80 - .22 * np.abs(g - .5) * 2 - .12 * ritz, 0, 1)
    L.append(metall(.92, rausch(4, okt=2))) # 3 Silber
    L.append(metall(.92, rausch(14, okt=2), 3.)) # 4 Gold, gehämmert
    n = rausch(34, okt=3); ris = 1 - np.abs(n - .5) * 2; ld = np.clip(ris, 0, 1) ** 6; fl = rausch(4)
    leder = (grau(.52 + .42 * fl - .18 * ld), -ld * .9 + F_ * .25, 2.6, nul, 1 - .4 * ld, nul, .34 + .16 * fl - .12 * ld); L.append(leder) # 5 Leder
    ma = rausch(2, 30, 4); L.append((mix(np.array([.30, .20, .12]), np.array([.74, .58, .40]), ma[..., None]), ma, 2.2, nul, .7 + .3 * ma, nul, .45 + .1 * ma)) # 6 Holz
    # 7 Kette: versetzte Ringe
    M = 14; D = nul.copy()
    for ph in (0, 1):
        a = (X * M + ph * .5) % 1 - .5; c = (Y * M + ph * .5) % 1 - .5; r = np.hypot(a, c * (1.0 + .3 * (a > 0))); D = np.maximum(D, np.clip(1 - np.abs(r - .40) / .13, 0, 1) ** .5 * (.75 + .25 * np.sign(ph - .5) * np.sign(a)))
    L.append((grau(.18 + .72 * D), D, 5., .55 + .45 * (D > .15), .35 + .65 * D, nul, .30 + .38 * D))
    # 8 Kristall: Schliff
    P = RNG.random((26, 2)); B = np.full(X.shape, 9.); idx = nul.copy()
    for i, (px, py) in enumerate(P):
        dx = np.abs(X - px); dy = np.abs(Y - py); d = np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy)); q = d < B; B = np.where(q, d, B); idx = np.where(q, i, idx)
    fz = RNG.random(26)[idx.astype(int)]; L.append((grau(.55 + .45 * fz), B * 3 * fz, 2.5, nul, eins, .55 + .45 * fz, eins * .95))
    # 9 Feder: Äste schräg vom Kiel; u quer 0..1, v längs
    U = np.abs(X - .5) * 2; fr = rausch(3, 26, 3); ae = np.sin((Y * 44 + U * 12 + fr * .8) * 2 * pi); sch = np.clip(np.sin((Y * 5.0 + U * 1.6 + fr * .35) * 2 * pi) - .93, 0, .07) / .07 * smst(.35, .8, U); kiel = np.exp(-(U / .045) ** 2); band = smst(.62, .98, Y); L.append((grau(np.clip((.80 + .13 * ae + .16 * (fr - .5) - .16 * U ** 2) * (1 - .45 * band) * (1 - .55 * sch) + .16 * kiel, 0, 1)), ae * .45 + kiel * 2.4 - sch * 1.6, 2.4, nul, .8 + .2 * ae * .5, kiel * .8, .40 + .10 * ae))
    fe = rausch(70, 5, 3); L.append((grau(.30 + .70 * fe), fe, 4., nul, .35 + .65 * fe, nul, .18 + .15 * fe)) # 10 Fell
    si = metall(.92, rausch(4, okt=2)); ho = 1 - .0 * O # 11 Platte: geätzte Ranke
    L.append((si[0] * (1 + .0 * O)[..., None], si[1] - O * 1.0, 3., .92 - .10 * O, 1 - .45 * O, K_, np.clip(si[6] - .28 * O, 0, 1)))
    L.append((leder[0] * (1 + .3 * O)[..., None], leder[1] * .7 - Od * 1.6, 3.2, nul, leder[4] * (1 - .35 * O), K_, leder[6] + .06 * O)) # 12 Lederblatt, punziert
    L.append((grau((.70 + .16 * G) * (.93 + .14 * w) - O * .10), w * .3 + Od * 1.6, 2.4, O * .55, .8 + .2 * w, K_, .18 + O * .45)) # 13 Stoffblatt, bestickt
    se = koeper(64) * .5 + .5 * np.abs(np.sin(X * 80 * 2 * pi)) * np.abs(np.sin(Y * 80 * 2 * pi)); L.append((grau((.66 + .24 * G) * (.90 + .18 * se) + st * .55), se * .5 + st * 1.3, 2.4, st * .7, .8 + .2 * se, st, .16 + st * .5)) # 14 Segeltuch mit Sternen
    L.append((grau(eins), F_ * .1, .5, nul, eins, eins, eins * .8)) # 15 Licht
    return L

def speichern(name, A, srgb):
    import bpy
    h, w = A.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=A.shape[2] == 4); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'
    px = np.ones((h, w, 4), np.float32); px[..., :A.shape[2]] = np.clip(A, 0, 1); im.pixels.foreach_set(px.ravel()); im.filepath_raw = ORT + name + '.png'; im.file_format = 'PNG'; im.save()
if __name__ == '__main__':
    os.makedirs(ORT, exist_ok=True); L = felder(); B = [np.zeros((N * 4, N * 4, c)) for c in (3, 3, 4)]
    for k, (f, h, st, me, ao, ad, gl) in enumerate(L):
        y, x = k // 4 * N, k % 4 * N; q = (slice(y, y + N), slice(x, x + N)); B[0][q] = f; B[1][q] = normal(h, st * 1.6); B[2][q] = np.stack([me, ao, ad, gl], -1)
    r = ranke(); n = normal(r, 3.); [speichern(*a) for a in (('farbe', B[0], True), ('normal', B[1], False), ('maske', B[2], False), ('ranke', np.stack([r, n[..., 0], n[..., 1]], -1), False))]; print('FERTIG Stoffe')
