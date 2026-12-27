"""Überliefertes aus Akt VII, unterer Grund: die beiden Stücke des Zählmeisters."""
from symbol_dinge8 import *
from symbol_dinge8 import _farbe
P = PAL['grau']
@S.stoff
def _russleder(farbe='#3a2a22'):
    """Leder, dessen Innenseite (+z) schwarz ist von Ruß, zur Stulpe hin verwischt."""
    tc = K.n('ShaderNodeTexCoord'); a = K.n('ShaderNodeSeparateXYZ'); b = K.n('ShaderNodeSeparateXYZ'); K.t.links.new(tc.outputs['Normal'], a.inputs[0]); K.t.links.new(tc.outputs['Object'], b.inputs[0]); n = rausch(5, 5)
    f = (K(a.outputs[2]) + (n - .5) * .9).glatt(-.15, .35) * (K(b.outputs[1]) + (n - .5) * .5).glatt(-.02, .22); return S._bsdf(mix(f, mix(n.glatt(.3, .7), farbe, misch(farbe, '#0a0605', .5)), '#020202'), 0, .56, .42, bump=rausch(38, 3), bumpkraft=.5, kante=(1. - f) * .35, kantfarbe=misch(farbe, '#ffd9a8', .5))
@u('ring_der_vierzehn_zeilen', 'dunkel', pal=P)
def _():
    m = metall(SILBER, .2); g = metall('#8f949e', .3); tinte = _farbe(.006, .006, .01); r = .66; h = .27; t = [drehen([(r - .10, -h), (r - .03, -h - .02), (r, -h + .03), (r, h - .03), (r - .03, h + .02), (r - .10, h), (r - .10, -h)], m, 96)] + [lege(reif(r + .002, .022, g, n=80), 0, y, 0, rx=90) for y in (-h + .045, h - .045)]
    q = random.Random(14); W = [math.radians(-46 + 106 * i / 13) for i in range(14)]
    for w in W: e = q.uniform(-.012, .012); t.append(rohr([(math.sin(w + e) * (r + .004), .15, math.cos(w + e) * (r + .004)), (math.sin(w) * (r + .008), 0, math.cos(w) * (r + .008)), (math.sin(w - e) * (r + .004), -.15, math.cos(w - e) * (r + .004))], [.008, .015, .008], tinte, seg=7))
    a, b = W[-1] - .13, W[-1] + .13; t.append(rohr([(math.sin(a + (b - a) * i / 4) * (r + .016), -.10 + .05 * i, math.cos(a + (b - a) * i / 4) * (r + .016)) for i in range(5)], [.012, .022, .012], _farbe(.42, .012, .008), seg=7))
    lege(t, 0, -.02, 0, rx=24, ry=-16, rz=-9, gr=1.14)
@u('haende_aus_russ', 'erde', pal=P)
def _():
    l = leder('#3a2a22'); s = leder('#241914'); e = metall('#6a6c74', .4)
    def eine(links, ring):
        k = -1 if links else 1; t = [hand('schale', _russleder(), links=links), loft([(.12, .235, .2), (-.1, .25, .21), (-.45, .31, .25), (-.60, .34, .27)], l), loft([(-.56, .35, .275), (-.64, .352, .28)], s), naht_([(-.2, -.12, .22), (0, -.16, .25), (.2, -.12, .22)], S.tuch('#8a7660'), .012, .07, .04)]
        if ring: t += [lege(reif(.36, .052, e, zu=TAU * .80, ab=TAU * .85, n=44), 0, -.34, 0, rx=78), lege(reif(.085, .026, e, n=24), .36, -.40, .16, ry=60)]
        return leer(t)
    lege([eine(False, 1)], .34, -.36, .2, rz=-13, ry=6, gr=1.02); lege([eine(True, 0)], -.34, -.22, -.2, rz=13, ry=-168, gr=1.02)
