"""Gemeinsames Werkzeug für die drei Bausätze von Akt IX: nachtjahre_nandemar.py (E_), nachtjahre_spiegel.py (V_), nachtjahre_ungwemar.py (W_).
Baut auf glutzeit_tempel.py auf: gleiche Maße, Ursprünge und Ausgabe. Hier liegen Kristalle, Netze, Hauswappen, Tücher, die Vorschau mit den echten Stoffen des Spiels und der gemeinsame Ablauf.
Neue Stoffnamen (fehlen noch im Wörterbuch `st` in HallenBauer.cs, Vorschlag in STOFFE): Spiegelkristall, Spiegelfacette, Spiegelkante, Spiegelgrund, Spiegelglas, Spiegelschein, Spiegelwasser, Steinseide, Nachtseide, Pilzlicht, Nachtlicht."""
import sys, os, math, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hallen as H, stille as T, glutzeit_tempel as G
from glutzeit_tempel import *
WURZEL = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
NEU = ('Spiegelfacette', 'Spiegelkante', 'Spiegelgrund', 'Spiegelkristall', 'Spiegelglas', 'Spiegelschein', 'Spiegelwasser', 'Steinseide', 'Nachtseide', 'Pilzlicht', 'Nachtlicht')
H.MATS.update({n: (.3, .3, .3) for n in NEU + ('Knochen', 'Bleich', 'Grundstein')})

# ---------------------------------------------------------------- Stoffe wie in HallenBauer.cs: ('Stein', Bild, Ton, glatt, Relief, Kachel) oder ('Glatt', Farbe, metall, glatt, Leuchten)
STOFFE = {
 'Schuppenstein': ('rock_boulder_dry', (.98, .88, .73), .30, .5, 1), 'Tempelboden': ('rock_surface', (.74, .66, .56), .38, .6, 1), 'Bergfels': ('rock_face_03', (.60, .48, .39), .20, 1.1, 1), 'Ruine': ('rock_face_03', (.30, .27, .26), .14, 1, 1), 'Kohle': ('jolcham_oak_bark_01', (.10, .085, .08), .22, 1.2, 1),
 'Eisen': ('rusty_metal_02', (.62, .58, .56), .42, .8, 1), 'Leder': ('fabric_leather_02', (.66, .50, .36), .20, 1, 1), 'Fahne': ('rough_linen', (.055, .12, .36), .16, 1, 1), 'Asche': ('rough_linen', (.60, .57, .52), .08, 1, 1), 'Banner': ('rough_linen', (.46, .045, .030), .10, 1, 1), 'Goldtuch': ('rough_linen', (.62, .40, .09), .20, 1, 1), 'Gruentuch': ('rough_linen', (.05, .20, .10), .16, 1, 1), 'Seil': ('rough_linen', (.58, .47, .32), .1, 1.2, 3),
 'Dach': ('rock_surface', (.24, .31, .43), .34, 1, 1.4), 'Eiche': ('weathered_planks', (.55, .42, .30), .22, 1.2, 1), 'Stollenholz': ('weathered_planks', (.72, .62, .52), .30, .8, 1), 'Rinde': ('jolcham_oak_bark_01', (.90, .82, .72), .14, 1.2, 1), 'Basalt': ('rock_boulder_dry', (.24, .24, .29), .48, .5, 1), 'Tiefenfels': ('rock_face_03', (.50, .58, .72), .38, .9, 1), 'Tiefenboden': ('rock_surface', (.42, .45, .50), .3, .6, .5),
 'Kokon': ('rock_surface', (1, .98, .93), .45, .6, 2), 'Knochen': ('rock_boulder_dry', (.98, .90, .74), .20, .55, 1.2), 'Schlacke': ('burned_ground_01', (.50, .40, .36), .30, 1.3, 1), 'Aschegrund': ('burned_ground_01', (.52, .48, .48), .2, 1, 1), 'Grundstein': ('rock_boulder_dry', (.70, .74, .82), .36, .45, 1), 'Mauer': ('rock_boulder_dry', (.60, .62, .68), .22, 1, 1),
 'Tempelgold': ((.95, .64, .24), .65, .58), 'Silber': ((.72, .75, .82), 1, .74), 'Bronze': ((.55, .34, .15), 1, .62), 'Leere': ((.004, .004, .006), 0, 0), 'Bleich': ((.80, .77, .70), 0, .45), 'Glut': ((.25, .09, .02), 0, .4, (1.5, .20, .02)), 'Glutrinne': ((.13, .028, .008), 0, .3, (.55, .083, .01)), 'Fenster': ((.30, .16, .05), 0, .8, (1.5, .62, .14)), 'Kristall': ((.30, .50, .70), 0, .92, (.83, 1.77, 2.6)), 'Mondglas': ((.10, .15, .24), 0, .94, (.144, .243, .45)),
 # neu in Akt IX
 'Spiegelkristall': ((.085, .098, .130), .10, .88), 'Spiegelfacette': ((.155, .190, .255), .10, .84), 'Spiegelkante': ((.27, .35, .45), 0, .85, (.020, .036, .056)), 'Spiegelgrund': ('rock_surface', (.27, .35, .47), .30, .15, .35),
 'Spiegelschein': ((.105, .135, .185), 0, .5, (.002, .004, .007)), 'Spiegelglas': ((.04, .055, .08), 0, .95), 'Spiegelwasser': ((.03, .055, .085), .0, .92),
 'Steinseide': ('rock_surface', (.66, .60, .74), .46, .45, .5), 'Nachtseide': ('rough_linen', (.40, .10, .44), .34, .8, 1), 'Pilzlicht': ((.16, .26, .14), 0, .5, (.62, 1.25, .50)), 'Nachtlicht': ((.13, .05, .24), 0, .6, (.46, .15, 1.05)),
}
ZWEISEITIG = ('Banner', 'Fahne', 'Goldtuch', 'Gruentuch', 'Asche', 'Leder', 'Dach', 'Nachtseide', 'Netz')
def schaustoffe():
    """Dieselben Bilder und Töne wie im Spiel, damit die Vorschau nicht schmeichelt. Beim Export bleiben nur die Namen."""
    lin = lambda c: tuple(x ** 2.2 for x in c)
    for m in bpy.data.materials:
        m.use_backface_culling = m.name not in ZWEISEITIG; t = m.node_tree; b = t.nodes.get('Principled BSDF')
        if m.name == 'Netz':
            p = os.path.join(WURZEL, 'Assets/Nachtjahre/Erzeugt/Netz.png'); i = t.nodes.new('ShaderNodeTexImage'); b.inputs['Base Color'].default_value = (.72, .74, .88, 1); b.inputs['Emission Strength'].default_value = 0
            if os.path.exists(p): i.image = bpy.data.images.load(p); q = t.nodes.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = .85; t.links.new(i.outputs['Alpha'], q.inputs[0]); t.links.new(q.outputs[0], b.inputs['Alpha'])
            continue
        s = STOFFE.get(m.name)
        if not s: continue
        if isinstance(s[0], str):
            bild, ton, glatt, relief, kachel = s; d = os.path.join(WURZEL, f'Assets/Fremd/PolyHaven/Stoffe/{bild}/{bild}_'); k = t.nodes.new('ShaderNodeTexCoord'); w = t.nodes.new('ShaderNodeMapping'); w.inputs['Scale'].default_value = (kachel,) * 3; t.links.new(k.outputs['UV'], w.inputs['Vector']); i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(d + 'diff_2k.jpg', check_existing=True); t.links.new(w.outputs[0], i.inputs[0])
            x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*lin(ton), 1); t.links.new(i.outputs[0], x.inputs[6]); t.links.new(x.outputs[2], b.inputs['Base Color'])
            n = t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(d + 'nor_gl_2k.jpg', check_existing=True); n.image.colorspace_settings.name = 'Non-Color'; t.links.new(w.outputs[0], n.inputs[0]); q = t.nodes.new('ShaderNodeNormalMap'); q.inputs[0].default_value = relief; t.links.new(n.outputs[0], q.inputs[1]); t.links.new(q.outputs[0], b.inputs['Normal']); b.inputs['Metallic'].default_value = 0
        else:
            c, metall, glatt, *e = s; b.inputs['Base Color'].default_value = (*lin(c), 1); b.inputs['Metallic'].default_value = metall
            if e: b.inputs['Emission Color'].default_value = (*e[0], 1); b.inputs['Emission Strength'].default_value = 1
        b.inputs['Roughness'].default_value = max(.03, (1 - glatt))
        if m.name in ('Spiegelglas', 'Spiegelwasser'): b.inputs['Alpha'].default_value = .40 if m.name == 'Spiegelglas' else .32

# ---------------------------------------------------------------- Zusammenfügen: Das Netzbild behält seine eigenen Koordinaten
def netztuch(f, n, m, mat='Netz', mx=None, uv=(0, 0, 1, 1)):
    """Fläche f(u, v) mit dem Fadenbild; uv: Ausschnitt des Bildes."""
    bm = bmesh.new(); V = [[bm.verts.new(f(i / n, j / m)) for i in range(n + 1)] for j in range(m + 1)]; [bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i])) for j in range(m) for i in range(n)]; bm.verts.index_update(); o = ab(bm, mat, mx, True); me = o.data
    a = me.uv_layers.new(name='UVMap'); b = me.uv_layers.new(name='NetzUV')
    for l in me.loops: j, i = divmod(l.vertex_index, n + 1); b.data[l.index].uv = (lerp(uv[0], uv[2], i / n), lerp(uv[1], uv[3], j / m))
    me.uv_layers.active = me.uv_layers['UVMap']; return o
def fuege2(name):
    for o in H.teile:
        me = o.data
        if 'UVMap' not in me.uv_layers: me.uv_layers.new(name='UVMap')
        me.uv_layers.active = me.uv_layers['UVMap']
    o = H.fuege(name); me = o.data; q = me.uv_layers.get('NetzUV')
    if q:
        a = me.uv_layers['UVMap']; netz = {i for i, m in enumerate(me.materials) if m.name == 'Netz'}
        for p in me.polygons:
            if p.material_index in netz:
                for l in p.loop_indices: a.data[l].uv = q.data[l].uv
        me.uv_layers.remove(q)
    return o
def um(karte, ab_=0):
    """Tauscht Stoffe in allem, was seit Stück ab_ entstanden ist: So wird aus dem Tempel von 2600 der von 3012."""
    for o in H.teile[ab_:]:
        for i, m in enumerate(o.data.materials):
            if m.name in karte: o.data.materials[i] = bpy.data.materials[karte[m.name]]
def weg_(wenn, ab_=0):
    """Nimmt einzelne Stücke wieder heraus: wenn(Mitte, Stoff, Maße)."""
    for o in H.teile[ab_:]:
        P = [v.co for v in o.data.vertices]; lo, hi = [Vector([f(p[i] for p in P) for i in range(3)]) for f in (min, max)]
        if wenn((lo + hi) / 2, o.data.materials[0].name, hi - lo): H.teile.remove(o); bpy.data.objects.remove(o)

# ---------------------------------------------------------------- Kristall
def kristall(mx, r, h, saat=0, n=6, mat='Spiegelkristall', spitz=.26, unter=.0, schief=.35, platt=1.):
    """Sechskant mit ungleichen Flächen und schräger Spitze, Fuß im Ursprung. Ab 12 cm Radius sind die Kanten gebrochen, dort blitzt das Licht. platt < 1 macht eine Tafel daraus."""
    q = random.Random(saat * 7 + 3); W = [i / n * 2 * pi + q.uniform(-.16, .16) for i in range(n)]; R = [r * q.uniform(.84, 1.14) for _ in range(n)]; s = Vector((q.uniform(-1, 1) * r * schief, q.uniform(-1, 1) * r * schief * platt, h)); k = min(h * spitz, r * 2.4); E = [(w + e, q_) for w, q_ in zip(W, R) for e in ((-.075, .075) if r >= .12 else (0,))]; n = len(E); bm = bmesh.new()
    A = [bm.verts.new((q_ * cos(w), q_ * sin(w) * platt, -unter)) for w, q_ in E]; B = [bm.verts.new((q_ * .93 * cos(w), q_ * .93 * sin(w) * platt, h - k * (1 - .5 * (cos(w) * s.x + sin(w) * s.y) / r))) for w, q_ in E]; t = bm.verts.new(s)
    for i in range(n): j = (i + 1) % n; bm.faces.new((A[i], A[j], B[j], B[i])); bm.faces.new((B[i], B[j], t))
    return ab(bm, mat, mx)
def strebe(a, b, r, saat=0, n=6, mat='Spiegelkristall', **k):
    """Kristall von a nach b."""
    a, b = Vector(a), Vector(b); d = b - a; return kristall(Matrix.Translation(a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), r, d.length, saat, n, mat, **k)
def scherben(n, x0, x1, y0, y1, saat, a=.04, b=.10, mat='Spiegelkristall', z=.02):
    r = random.Random(saat); [kristall(M(r.uniform(x0, x1), r.uniform(y0, y1), z, r.uniform(0, 360), r.uniform(60, 100)), q * .5, q * 2.2, k + saat, 4, mat, .4) for k in range(n) for q in (r.uniform(a, b),)]
def umrissfigur(mx, g=1., mat='Spiegelschein', art=0):
    """Schemen im Kristall: schmale Gestalt im Mantel, spitze Ohren, aus wenigen Flächen, Schauseite -Y, g = Höhe. art 0: hebt die Klinge, art 1: legt beide Hände an die Scheibe."""
    T_ = [[(-.036, .825), (.036, .825), (.090, .795), (.108, .740), (.066, .600), (.062, .545), (.092, .420), (.128, .130), (.140, .010), (.098, .045), (.060, .0), (.018, .050), (-.030, .005), (-.072, .040), (-.120, .0), (-.112, .150), (-.086, .420), (-.060, .545), (-.066, .600), (-.108, .740), (-.090, .795)],
          [(-.020, .815), (.020, .815), (.030, .860), (.036, .885), (.052, .965), (.034, .925), (.032, .955), (0, .985), (-.032, .955), (-.034, .925), (-.052, .965), (-.036, .885), (-.030, .860)]]
    if art == 0: T_ += [[(.080, .790), (.108, .735), (.205, .700), (.268, .790), (.244, .806), (.196, .738)], [(.232, .770), (.246, .756), (.330, .905), (.318, .915)], [(.270, .820), (.292, .806), (.430, 1.130), (.400, 1.100)], [(-.108, .740), (-.090, .770), (-.128, .600), (-.142, .450), (-.166, .455), (-.156, .610)]]
    else: T_ += [q for s in (-1, 1) for q in ([(s * .078, .790), (s * .108, .735), (s * .172, .665), (s * .206, .800), (s * .182, .808), (s * .158, .716)], [(s * .172, .800), (s * .216, .795), (s * .232, .840), (s * .214, .885), (s * .184, .880), (s * .168, .840)])]
    karten([[(x * g, -.001 * i, z * g) for x, z in p] for i, p in enumerate(T_)], mat, mx)

# ---------------------------------------------------------------- Fäden, Spinne, Tuch, Hauswappen
def faden(P, d=.010, mat='Kokon', seg=3, haengt=0., n=5):
    """Faden durch P; mit haengt: Durchhang zwischen zwei Punkten."""
    if haengt: a, b = Vector(P[0]), Vector(P[-1]); P = [a.lerp(b, i / n) - Vector((0, 0, haengt * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    return rohr(P, d, mat, seg)
def rad(mx, r, sp=9, ringe=4, d=.009, mat='Kokon', saat=0, a0=0., a1=2 * pi, innen=.16):
    """Radnetz in der Ebene xz als flache Bänder, die Ringe hängen zwischen den Speichen durch. Schauseite -Y."""
    q = random.Random(saat); voll = a1 - a0 > 6.2; W = [a0 + (a1 - a0) * (k + (q.uniform(-.14, .14) if voll or 0 < k < sp - 1 else 0)) / (sp if voll else sp - 1) for k in range(sp)]; Q = []; L = [r * q.uniform(.94, 1.04) for _ in W]
    def band(a, b, e): n = Vector((-(b[1] - a[1]), b[0] - a[0])).normalized() * e; Q.append([(a[0] - n.x, 0, a[1] - n.y), (b[0] - n.x, 0, b[1] - n.y), (b[0] + n.x, 0, b[1] + n.y), (a[0] + n.x, 0, a[1] + n.y)])
    for w, l in zip(W, L): band((0, 0), (l * cos(w), l * sin(w)), d)
    for k in range(ringe):
        e = r * lerp(innen, .92, k / max(1, ringe - 1))
        for i in range(sp if voll else sp - 1):
            a, b = W[i], W[(i + 1) % sp] + (2 * pi if i == sp - 1 else 0); m = (a + b) / 2; t = e * cos((b - a) / 2) * .90; p = [(e * cos(a), e * sin(a)), (t * cos(m), t * sin(m)), (e * cos(b), e * sin(b))]; band(p[0], p[1], d * .75); band(p[1], p[2], d * .75)
    return karten(Q, mat, mx)
def spinne(mx, g=1., leib='Basalt', bein='Basalt', zier=None, spann=1.):
    """Spinne als Zierde, sitzt auf der Fläche y=0 und schaut nach -Y, Kopf nach unten, etwa 1.1 g breit."""
    dreh([(0, -.19), (.085, -.14), (.125, -.02), (.10, .10), (0, .17)], 8, leib, mx @ M(0, -.07 * g, .15 * g, 0, 0, 0, (g, g * .7, g))); dreh([(0, -.09), (.066, -.05), (.070, .03), (0, .08)], 7, leib, mx @ M(0, -.05 * g, -.09 * g, 0, 0, 0, (g, g * .7, g)))
    for s in (-1, 1):
        for a, l, k in ((62, .50, .16), (22, .44, .13), (-18, .44, .12), (-56, .52, .15)):
            a = radians(a); K = Vector((s * .05, -.05, -.06)); E = Vector((s * l * spann * cos(a), -.012, -.06 + l * sin(a))); m = K.lerp(E, .52) + Vector((s * .02, -k * .7, k * (.55 if a > 0 else -.35))); rohr([mx @ (p * g) for p in (K, m, E)], lambda t: .017 * g * (1.15 - .75 * t), bein, 4)
    if zier: lanze(.20 * g, .040 * g, zier, mx @ M(0, -.158 * g, .05 * g), .006, 0, 3)
WAPPEN = {h: open(os.path.join(WURZEL, f'docs/wappen/{h}.svg'), encoding='utf8').read().split(' d="')[1].split('"')[0] for h in ('narendur', 'sornion', 'tarion', 'ondion')}
def wappenzuege(haus, n=4):
    """Der Umriss aus docs/wappen als Linienzüge, Mitte im Ursprung, Höhe 1."""
    t = re.findall(r'[MLCZ]|-?[\d.]+', WAPPEN[haus]); Z = []; i = 0; bef = None; w = lambda k: (float(t[k]), float(t[k + 1]))
    while i < len(t):
        if t[i] in 'MLCZ': bef = t[i]; i += 1
        if bef == 'Z': Z[-1].append(Z[-1][0]); bef = None; continue
        if bef == 'M': Z.append([w(i)]); i += 2; bef = 'L'
        elif bef == 'L': Z[-1].append(w(i)); i += 2
        elif bef == 'C': a = Z[-1][-1]; b, c, d = w(i), w(i + 2), w(i + 4); i += 6; Z[-1] += [tuple((1 - s) ** 3 * a[k] + 3 * (1 - s) ** 2 * s * b[k] + 3 * (1 - s) * s * s * c[k] + s ** 3 * d[k] for k in (0, 1)) for s in [j / n for j in range(1, n + 1)]]
    return [[((x - 50) / 100, (50 - y) / 100) for x, y in z] for z in Z]
def wappen(haus, f, g, mat, b=.030, seiten=(1, -1)):
    """Stickt das Wappen auf ein Tuch: f(u, z, vor) liefert den Punkt, vor > 0 ist die Schauseite."""
    for s in seiten:
        Q = []
        for P in wappenzuege(haus):
            P = [Vector(p) * g for p in P]
            for a, c in zip(P, P[1:]):
                if (c - a).length < .001: continue
                d = (c - a).normalized(); n = Vector((-d.y, d.x)) * b * g; a, c = a - d * b * g * .5, c + d * b * g * .5; Q.append([f(p.x, p.y, s * .012) for p in (a - n, c - n, c + n, a + n)])
        bm = bmesh.new()
        for q in Q:
            e = bm.faces.new([bm.verts.new(p) for p in q]); e.normal_update()
        H_ = f(0, 0, s * .1) - f(0, 0, 0); [e.normal_flip() for e in bm.faces if e.normal.dot(H_) < 0]; ab(bm, mat)
def fahnentuch(b, L, mat, mx, haus=None, faden_='Goldtuch', saat=0, zipfel=.20, falte=.040, riss=0., g=None, n=8, m=7):
    """Hängendes Banner, oben fest, unten zwei Zipfel; das Wappen folgt den Falten."""
    q = random.Random(saat); R = [q.uniform(0, riss) for _ in range(n + 1)]; tief = lambda x, z: -.02 - falte * (-z / L) * sin(x / b * 9 + saat) - .05 * (-z / L) ** 2; F_ = lambda x, z, v: mx @ Vector((x, tief(x, z) - v, z)); bm = bmesh.new()
    V = [[bm.verts.new(F_(s * b / 2, -t * L * (1 - zipfel + zipfel * abs(s) ** 1.3 - R[i] * t), 0)) for i in range(n + 1) for s in (i / n * 2 - 1,)] for t in [j / m for j in range(m + 1)]]; [bm.faces.new((a[i], a[i + 1], c[i + 1], c[i])) for a, c in zip(V, V[1:]) for i in range(n)]; K = [[r[i].co.copy() for r in V] for i in (0, n)] + [[v.co.copy() for v in V[-1]]]; ab(bm, mat, None, True)
    [rohr(k, .012, faden_, 3) for k in K]
    if haus: g = g or b * .92; wappen(haus, lambda u, z, v: F_(u, z - L * .42, v), g, faden_)

# ---------------------------------------------------------------- Holz
def scheit(a, b, r, mat='Rinde', saat=0, schnitt='Eiche', seg=6):
    """Rundholz mit hellen Schnittflächen."""
    q = random.Random(saat); a, b = Vector(a), Vector(b); d = (b - a).normalized(); m = a.lerp(b, .5) + Vector((q.uniform(-1, 1), q.uniform(-1, 1), 0)) * r * .25; rohr([a, m, b], lambda t: r * (1.05 - .1 * t), mat, seg)
    if schnitt:
        for p, s in ((a, -1), (b, 1)): dreh([(r * .86, 0), (0, .002)], seg, schnitt, Matrix.Translation(p + d * s * .003) @ (d * s).to_track_quat('Z', 'Y').to_matrix().to_4x4())
def verschlag(x0, x1, z0, z1, n, y, saat=0, mat='Stollenholz', schraeg=5., d=.035, naegel=True, mx=None):
    """Bretter quer vor einer Öffnung, eilig genagelt."""
    q = random.Random(saat); mx = mx or Matrix(); h = (z1 - z0) / n
    for k in range(n):
        z = z0 + (k + .5) * h; w = math.tan(radians(q.uniform(-schraeg, schraeg))) * (x1 - x0) / 2; e, f = q.uniform(-.05, .05), q.uniform(-.05, .05); v = y - .010 * (k % 2); bohle((x0 + e, v, z - w), (x1 + f, v, z + w), h * q.uniform(.60, .86), d, mat if q.random() < .75 else 'Eiche', saat * 9 + k, .008, mx)
        if naegel: [dreh([(.016, 0), (0, .012)], 5, 'Eisen', mx @ M(x, v - d / 2 - .002, z + s * w * .88 + u, 0, 90)) for x, s in ((x0 + .09, -1), (x1 - .09, 1)) for u in (-h * .16, h * .16)]
def kreide(x, z, zahl, y, saat=0, h=.15, mx=None): T.kerben(x, y, z, zahl, saat, h, 'Bleich', mx)

# ---------------------------------------------------------------- Ablauf
def spielkamera(ziel, weit, pfad, groesse=(1600, 1000), himmel=(.004, .005, .010), welt=None):
    """Blick wie Spiel.cs: 51 Grad geneigt, nach Nordosten, Öffnung 39 Grad senkrecht."""
    s = bpy.context.scene; a = radians(51); d = Vector((-cos(a) * sin(pi / 4), -cos(a) * cos(pi / 4), sin(a))); s.render.image_settings.file_format = 'JPEG' if pfad.endswith('jpg') else 'PNG'; s.render.image_settings.quality = 88
    cam = bpy.data.objects.new('K', bpy.data.cameras.new('K')); s.collection.objects.link(cam); s.camera = cam; cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = radians(39); cam.location = Vector(ziel) + Vector((0, 0, .9)) + d * weit; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    s.world = bpy.data.worlds.new('W'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (*himmel, 1); s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x, s.render.resolution_y = groesse; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.filepath = pfad; welt and welt(s); bpy.ops.render.render(write_still=True)
def lauf(vor, alles, szenen):
    """blender -b --factory-startup -P <skript> [-- [Ziel ORDNER] [Teilnamen] [Bild | Szene NAME]]; ohne Bild und Szene wird ausgegeben."""
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; ziel = H.OUT; TEILE = [f for n, f in list(alles.items()) if n.startswith(vor) and callable(f)]
    if 'Ziel' in arg: i = arg.index('Ziel'); ziel = os.path.join(arg[i + 1], ''); del arg[i:i + 2]
    sz = None
    if 'Szene' in arg: i = arg.index('Szene'); sz = arg[i + 1]; del arg[i:i + 2]
    nur = [a for a in arg if a != 'Bild']; H.neu(); schaustoffe(); fertig = []; schau = os.path.join(WURZEL, 'Kunst/schau/')
    for i, f in enumerate(TEILE):
        if nur and f.__name__ not in nur: continue
        rnd.seed(i); f(); o = fuege2(f.__name__); fertig.append(o)
        for q in o.data.polygons: q.use_smooth = True
        o.data.set_sharp_from_angle(angle=radians(40))
        for q in o.data.polygons: q.use_smooth = not o.data.materials[q.material_index].name.startswith('Spiegel') # Kristall bleibt facettiert
        k = {o.data.materials[p.material_index].name for p in o.data.polygons}; [o.data.materials.pop(index=j) for j in reversed(range(len(o.data.materials))) if o.data.materials[j].name not in k]
    for o in fertig: P = [v.co for v in o.data.vertices]; print('##', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [[round(f(p[a] for p in P), 2) for a in range(3)] for f in (min, max)], [m.name for m in o.data.materials])
    if sz: szenen[sz]({o.name[2:]: o for o in fertig}, schau + f'akt9_{sz}.jpg')
    elif 'Bild' in arg:
        fertig.sort(key=lambda o: -o.dimensions.z); x = y = 0; tiefe = 0; breit = 31 if len(fertig) > 8 else 99; dicht = len(fertig) <= 8
        for o in fertig:
            b = o.dimensions.x + (.3 if dicht else .9); lo = min(q[0] for q in o.bound_box)
            if x + b > breit: x = 0; y -= tiefe + 1.6; tiefe = 0
            o.location = (x - lo, y, 0); x += b; tiefe = max(tiefe, o.dimensions.y, o.dimensions.z * .75)
        hoch = max(o.dimensions.z for o in fertig); ort = Vector((x / 2, 0, hoch / 2)) if dicht else Vector((15.5, y / 2 + 1.5, 1.5)); w = max(x, hoch * 1.5) * 1.05 + .3 if dicht else 47
        for e, r, c in ((3.6, (50, 0, 35), (1, .92, .82)), (1.6, (60, 0, -120), (.6, .75, 1)), (1.0, (70, 0, -20), (1, 1, 1))): licht(0, 0, 0, c, e, 'SUN', r)
        T.kamera(ort, (-.06 if dicht else .10, -1, .60 if dicht else .72), w, 40, '/tmp/r9/' + (nur[0] if nur else vor + 'alles') + '.png', (1700, 1050) if dicht else (2000, 1250), (.16, .17, .20))
    else:
        os.makedirs(ziel, exist_ok=True)
        for o in fertig:
            for q in bpy.context.selected_objects: q.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.transform(Matrix.Rotation(pi, 4, 'Z'))
            bpy.ops.export_scene.fbx(filepath=ziel + o.name + '.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, mesh_smooth_type='FACE')
def raum(L, waende, dahinter=True, n=9, tor=4, boeden=('BodenA', 'BodenA', 'BodenB', 'BodenC'), bodenD=((1, 2), (6, 6)), saat=5):
    """Ein Raum genau nach Hallen.cs: n x n Zellen, im Norden der Gang mit dem Bogentor, Ecken mit Pfeilern. Liefert den Setzer."""
    S_ = G.setzer(L); r = random.Random(saat)
    for i in range(n):
        for j in range(n): S_('BodenD' if (i, j) in bodenD else r.choice(boeden), i * 2 + 1, j * 2 + 1, r.randrange(4) * 90)
        if i not in (tor, tor + 1): S_(waende[i % len(waende)], i * 2 + 1, n * 2)
        S_(waende[(i * 2 + 1) % len(waende)], n * 2, i * 2 + 1, -90); S_('WandNiedrig', i * 2 + 1, 0, 180); S_('WandNiedrig', 0, i * 2 + 1, 90)
    for j in range(n, n + 4): [S_(r.choice(boeden), i * 2 + 1, j * 2 + 1, r.randrange(4) * 90) for i in (tor, tor + 1)]; S_(waende[j % 3], tor * 2 + 4, j * 2 + 1, -90); S_('WandNiedrig', tor * 2, j * 2 + 1, 90)
    e = n * 2; S_('Bogentor', tor * 2 + 2, e); S_('Pfeiler', e + .05, e + .05, 72); S_('Pfeiler', tor * 2 - .1, e + .3, 144); S_('Pfeiler', tor * 2 + 4.1, e + .3, 216); S_('Saeule', -.05, e + .05, 72); S_('PfeilerBruch', e + .05, -.05, 144)
    if dahinter:
        for t, x, y, w in (('Haus', 3, e + 2.5, 0), ('HausB', e - 3, e + 2.5, 0), ('Haus', e + 2.5, 3, -90), ('HausB', e + 2.5, 8, -90), ('Haus', e + 2.5, 13.5, -90)): S_(t, x, y, w)
    return S_
def figur(x, y, w=0, farbe='Fahne'):
    """Maßstab: schlichte Gestalt, 1.8 m."""
    o = [dreh([(.26, 0), (.20, .5), (.16, 1.0), (.23, 1.38), (.08, 1.52)], 10, farbe, M(x, y, 0)), dreh([(0, 1.50), (.10, 1.58), (.11, 1.68), (0, 1.80)], 10, 'Bleich', M(x, y, 0))]; H.teile.clear()
def licht(x, y, z, c, e, art='POINT', dreh_=None):
    T.licht(x, y, z, c, e, art, dreh_)
    if art == 'POINT': bpy.context.scene.collection.objects[-1].data.shadow_soft_size = .08; bpy.context.scene.collection.objects[-1].data.specular_factor = 0
def warnkreis(x, y, r=2.2, z=.035):
    """Roter Warnkreis wie im Spiel, um die Lesbarkeit des Bodens zu prüfen."""
    m = bpy.data.materials.new('Warn'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.4, .01, .01, 1); b.inputs['Emission Color'].default_value = (1, .03, .02, 1); b.inputs['Emission Strength'].default_value = .55; b.inputs['Alpha'].default_value = .42; dreh([(r, 0), (0, .001)], 48, 'Warn', M(x, y, z)); ring(r, z + .005, .03, 'Warn', 48, 4, M(x, y)); H.teile.clear()
def flamme(x, y, z, g=1., stark=420, farbe=(1, .58, .28), kern='Glut'):
    if kern: lanze(.75 * g, .17 * g, kern, M(x, y, z - .08), .13 * g); lanze(.5 * g, .12 * g, kern, M(x + .1 * g, y, z - .08, 40), .10 * g); H.teile.clear()
    licht(x, y, z + .9 * g, farbe, stark)
