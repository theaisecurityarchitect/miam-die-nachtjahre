// Formen der Zauber, ohne Texturen. Reine Rechnung in u (-1..1), deshalb auch außerhalb von Unity prüfbar (Werkzeuge/formen.swift).
// Stoff s: 0 Feuer, 1 Eis, 2 Erde, 3 Sturm, 4 Licht, 5 Dunkel, 6 Gewebe, 7 Blut, 8 Gift, 9 Schwarzes Feuer, 10 Nebel, 11 Laub. l = Lauf 0..1, sa = Saat, z = Zeit, c = Farbe.
// Rückgabe: rgb schon mit Deckung malgenommen, a = wie viel vom Untergrund verschwindet.
#ifndef WIRKUNG_FORMEN
#define WIRKUNG_FORMEN
#define TAU 6.2831853

float Z1(float2 p) { p = frac(p * float2(123.34, 456.21)); p += dot(p, p + 45.32); return frac(p.x * p.y); }
float2 Z2(float2 p) { float n = Z1(p); return float2(n, Z1(p + n + 7.1)); }
float Ra(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3.0 - 2.0 * f); return lerp(lerp(Z1(i), Z1(i + float2(1, 0)), f.x), lerp(Z1(i + float2(0, 1)), Z1(i + float2(1, 1)), f.x), f.y); }
float Wolke(float2 p) { float2 q = float2(p.x * .8 - p.y * .6, p.x * .6 + p.y * .8); return Ra(p) * .53 + Ra(q * 2.07 + 3.1) * .29 + Ra(p * 4.31 + 9.7) * .18; }
float2 Dreh(float2 u, float a) { float s = sin(a), c = cos(a); return float2(u.x * c - u.y * s, u.x * s + u.y * c); }
/// Zellen: x = Abstand zur nächsten Kante, y = Zufallszahl der Zelle, z = Abstand zur Mitte
float3 Zelle(float2 p)
{
    float2 i = floor(p), f = frac(p), mr = float2(0, 0), mg = float2(0, 0); float md = 9.0;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { float2 g = float2(x, y), r = g + Z2(i + g) * .82 + .09 - f; float d = dot(r, r); if (d < md) { md = d; mr = r; mg = g; } }
    float k = 9.0; for (int b = -1; b <= 1; b++) for (int a = -1; a <= 1; a++) { float2 g = mg + float2(a, b), r = g + Z2(i + g) * .82 + .09 - f; float2 e = r - mr; if (dot(e, e) > .0001) k = min(k, dot(.5 * (mr + r), normalize(e))); }
    return float3(k, Z1(i + mg), sqrt(md));
}
/// Verzweigter Blitz aus der Mitte. Äste teilen sich nach außen.
float Geaest(float2 u, float sa, float n, float dick)
{
    float r = length(u), w = atan2(u.y, u.x), a = 0.0; for (int k = 0; k < 3; k++) { float m = n * pow(2.0, float(k)), ab = float(k) * .26; float ww = w + (Ra(float2(r * 5.0 + float(k) * 9.0, sa + float(k) * 3.0)) - .5) * .62 + (Ra(float2(r * 15.0 + float(k) * 4.0, sa * 2.0 + float(k))) - .5) * .46; float x = ww * m / TAU + sa; float id = floor(x); float lang = .45 + .6 * Z1(float2(id, sa + float(k))); float d = abs(frac(x) - .5) / m * TAU * r; a = max(a, smoothstep(dick * (1.25 - r), dick * .15, d) * step(ab, r) * smoothstep(lang, lang - .22, r)); } return a;
}

/// Blätter: verstreut in Zellen, jedes dreht sich anders. x = Fläche, y = Rippe, z = Zufallszahl
float3 Blaetter(float2 p, float sa, float dicht)
{
    float2 i = floor(p), f = frac(p); float3 o = float3(0, 0, 0); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { float2 g = float2(x, y), h = Z2(i + g + sa); float zu = Z1(i + g + sa * 3.0 + 1.7); if (zu > dicht) continue; float2 q = Dreh(f - g - .5 - (h - .5) * .7, h.x * TAU); float b = .26 * (1.0 - q.x * q.x * 5.5) * (.8 + .4 * h.y); float m = smoothstep(.0, .035, b - abs(q.y) * 1.25) * step(abs(q.x), .43); if (m > o.x) o = float3(m, m * smoothstep(.028, .0, min(abs(q.y), abs(frac((q.x - abs(q.y)) * 7.0) - .5) * .16 + step(.12, abs(q.y)))), frac(zu * 13.7)); } return o;
}

// ------------------------------------------------------------ Reste am Boden
float4 Boden(int s, float2 u, float l, float sa, float3 c, float z)
{
    float r = length(u), w = atan2(u.y, u.x); float auf = saturate(l * 14.0), ab = saturate((1.0 - l) * 2.6); float ro = Wolke(u * 2.6 + sa * 7.3), rand = r / (.35 + .65 * auf) + (ro - .5) * .75; float3 weiss = float3(1, 1, 1);
    if (s == 0)
    {
        float kohle = smoothstep(.98, .50, rand); float3 v = Zelle(u * 4.5 + sa * 5.0 + (ro - .5) * 1.2); float riss = smoothstep(.10, .0, v.x) * (.35 + .65 * Wolke(u * 5.0 + float2(0, z * .25) + sa)); float heiss = kohle * pow(1.0 - l, 1.6); float fl = .75 + .25 * sin(z * 7.0 + v.y * 20.0);
        float3 g = lerp(c, float3(1, .85, .5), saturate(heiss * 1.2 - r)) * (riss * 2.6 + smoothstep(.55, .0, r) * .35 * (1.0 - l)) * heiss * fl; float saum = smoothstep(.16, .0, abs(rand - .80)) * (1.0 - l) * .5; return float4(g + c * saum * auf, kohle * .78 * ab);
    }
    if (s == 1)
    {
        float m = smoothstep(1.0, .62, rand); float3 v = Zelle(u * 5.5 + sa * 3.0), v2 = Zelle(u * 13.0 + sa); float faser = smoothstep(.09, .0, v.x) * .9 + smoothstep(.10, .0, v2.x) * .35 * smoothstep(1.0, .3, r); float f6 = abs(frac(w / TAU * 6.0 + sa) - .5) * TAU / 6.0 * r; float ast = smoothstep(.022, .0, f6) + smoothstep(.020, .0, abs(frac((r - f6 * 1.6) * 7.0) - .5) * .14 - .004) * smoothstep(.30, .0, f6) * .6;
        float blink = pow(v.y, 14.0) * (.5 + .5 * sin(z * 4.0 + v.y * 60.0)) * smoothstep(.35, .0, v.z); float3 g = lerp(c, weiss, .45) * (faser * .55 + ast * .55 + .10 + v.y * .10) + weiss * blink * 1.6; return float4(g * m * ab, m * .34 * ab);
    }
    if (s == 2)
    {
        float2 q = u + (Wolke(u * 3.0 + sa) - .5) * .30; float3 v = Zelle(q * 2.7 + sa * 4.0); float dick = max(.0005, .13 * smoothstep(1.02, .1, r) * auf); float riss = smoothstep(dick, dick * .35, v.x) ; float hell = smoothstep(dick * 2.1, dick, v.x) * (1.0 - riss) * smoothstep(1.0, .3, r); float staub = smoothstep(1.0, .4, rand) * .22;
        float glut = riss * smoothstep(.75, .0, r) * pow(1.0 - l, 2.0); float kipp = smoothstep(.9, .3, r) * (v.y - .5) * .22; return float4((float3(.62, .52, .40) * hell * .40 + float3(1, .55, .18) * glut * .9 + float3(.5, .42, .33) * (staub * .4 + max(kipp, .0))) * ab, saturate(riss * .92 + staub * .55 + max(-kipp, .0)) * ab);
    }
    if (s == 3)
    {
        float a = Geaest(u, sa + 1.0, 5.0, .055), zu = pow(1.0 - l, 1.4); float fl = step(.35, Z1(float2(floor(z * 17.0), sa))) * .6 + .4; float russ = smoothstep(.9, .0, r + (ro - .5) * .5) * .5; float kern = smoothstep(.35, .0, r) * pow(1.0 - l, 4.0);
        return float4((lerp(c, weiss, a * .7) * a * 1.9 * fl + c * kern * 1.3 + c * smoothstep(.9, .1, r) * .10) * zu * auf, saturate(a * .55 + russ * .6) * ab);
    }
    if (s == 4)
    {
        float blatt = 0.0; for (int k = 0; k < 2; k++) { float n = 8.0, a = abs(frac((w + float(k) * TAU / 16.0) / TAU * n) - .5) / n * TAU * 2.0, q = r * (k == 0 ? 1.12 : 1.6); float form = sin(saturate((q - .22) / .72) * 3.14159) * .30 / n * TAU; blatt += smoothstep(.028, .0, abs(a * r - form * r * .9)) * step(.22, q) * step(q, .94) * (k == 0 ? 1.0 : .7); }
        float kreis = smoothstep(.014, .0, abs(r - .93 * auf)) + smoothstep(.010, .0, abs(r - .87 * auf)) * .6 + smoothstep(.012, .0, abs(r - .20)) * .9; float strahl = pow(abs(cos(w * 8.0 + sa)), 40.0) * smoothstep(.95, .2, r) * .30; float schein = pow(saturate(1.0 - r), 2.0) * .55; float puls = .85 + .15 * sin(z * 3.0 - r * 7.0);
        return float4((lerp(c, weiss, .35) * (blatt * .85 + kreis) + c * (schein + strahl)) * auf * ab * puls * step(r, 1.0), .10 * schein * ab);
    }
    if (s == 5)
    {
        float2 q = Dreh(u, r * 2.6 - z * .22 + sa); float n1 = Wolke(q * 2.3 + sa), n2 = Wolke(q * 4.6 + n1 * 2.2 - z * .10); float m = smoothstep(.98, .48, r / (.3 + .7 * auf) + (n2 - .5) * .85); float saum = smoothstep(.0, .35, m) * smoothstep(1.0, .45, m); float ader = pow(1.0 - abs(n2 * 2.0 - 1.0), 7.0);
        return float4(c * (saum * .75 + ader * m * .55) * ab, m * .90 * ab);
    }
    if (s == 6)
    {
        float n = 11.0, x = w / TAU * n + sa, id = floor(x), fx = frac(x) - .5; float laenge = .80 + .18 * Z1(float2(id, sa)); float speiche = smoothstep(.013, .0, abs((frac(x + .5) - .5) / n * TAU) * r) * smoothstep(1.0, .92, r / .97); float bauch = r + (.25 - fx * fx) * .16 * r * 1.6; float reihe = bauch * 9.0; float reif = floor(reihe); float faden = smoothstep(.11, .0, abs(frac(reihe) - .5) ) * step(Z1(float2(id, reif + sa * 3.0)), .90 - l * .5) * step(bauch, laenge); float tau_ = pow(Z1(float2(id * 7.0 + floor(fx * 9.0), reif)), 12.0) * faden * (.5 + .5 * sin(z * 3.0 + id));
        float zug = smoothstep(auf, auf - .12, r); return float4((lerp(c, weiss, .45) * (speiche * .85 + faden * .60) + weiss * tau_ * 2.0 + c * .06 * smoothstep(1.0, .0, r)) * ab * zug, (.16 * smoothstep(1.0, .3, r) + .2 * faden) * ab * zug);
    }
    if (s == 7)
    {
        float lappen = .40 + .20 * Wolke(float2(cos(w), sin(w)) * 1.8 + sa * 3.0) + .20 * pow(Ra(float2(cos(w), sin(w)) * 4.5 + sa), 3.0); float m = smoothstep(lappen + .03, lappen - .03, r / auf); float2 zp = Dreh(u, sa) * 5.0, zi = floor(zp), ort = frac(zp) - .5 - (Z2(zi + sa) - .5) * .5; float gr = .32 * Z1(zi + 3.3 + sa) * smoothstep(1.0, .35, r) * step(.42, Z1(zi + 1.7)); m = max(m, smoothstep(gr, gr - .06, length(ort)) * step(.05, gr) * step(r, .98)); float hoch = Wolke(u * 5.0 + sa), glanz = pow(saturate(1.0 - abs(hoch - .52) * 7.0), 3.0) * m;
        return float4((c * float3(.42, .10, .10) * m + float3(1, .55, .5) * glanz * .16 * (1.0 - l)) * ab, m * .86 * ab);
    }
    if (s == 9)
    {   // Flamme ohne Licht: man sieht nur, was dahinter fehlt, und einen dünnen Saum
        float n = Wolke(u * 3.4 - u / max(r, .05) * z * .55 + sa), rn = rand + (n - .5) * .55; float m = smoothstep(.96, .74, rn); float saum = smoothstep(.10, .0, abs(rn - .85)); float zunge = pow(1.0 - abs(Wolke(u * 5.0 - u / max(r, .05) * z * .8 + sa * 2.0) * 2.0 - 1.0), 9.0) * smoothstep(.15, .7, r); float glimm = step(.93, Z1(floor(Dreh(u, sa) * 22.0))) * (.5 + .5 * sin(z * 5.0 + u.x * 40.0));
        return float4(c * (saum * 1.1 + zunge * m * .8 + glimm * m * .7) * ab * auf, m * .95 * ab * auf);
    }
    if (s == 10)
    {
        float n1 = Wolke(u * 1.9 + float2(z * .10, sa)), n2 = Wolke(Dreh(u, r * 1.4 + z * .06) * 3.6 + n1 * 1.6 + sa); float m = smoothstep(1.0, .35, r + (n2 - .5) * .8); float ring = pow(saturate(cos((r * 3.2 - z * .22 + n1 * .5) * TAU)), 18.0) * smoothstep(.95, .4, r); return float4((lerp(c, weiss, .35) * m * (.10 + .42 * n2 * n2) + lerp(c, weiss, .5) * ring * .30) * ab * auf, m * (.22 + .40 * n2) * ab * auf);
    }
    if (s == 11)
    {
        float m = smoothstep(1.0, .70, rand); float3 b = Blaetter(Dreh(u, sa) * 4.2 + 9.0, sa, .80 * (1.05 - r * .5)), b2 = Blaetter(Dreh(u, sa + 1.3) * 6.5 + 3.0, sa + 2.0, .65); float moos = Wolke(u * 11.0 + sa) * Wolke(u * 4.0 + sa); float3 gr = lerp(float3(.13, .24, .06), c * .55, .35); float3 lb = lerp(gr * 1.5, float3(.55, .42, .10), step(.72, b.z)) * (.75 + b.z * .5);
        float3 g = gr * moos * 1.5 * (1.0 - b2.x) + gr * 1.25 * b2.x; g = lerp(g, lb, b.x) + c * b.y * .35 + c * smoothstep(.05, .0, abs(rand - .86)) * (1.0 - l) * .6; return float4(g * m * ab * auf, m * saturate(.45 * moos + .35 + b.x * .6 + b2.x * .4) * ab * auf);
    }
    float mg = smoothstep(.88, .62, rand); float2 bp = u * 5.0 + sa * 3.0, bi = floor(bp); float bz = Z1(bi + 2.0), bl = frac(z * (.35 + bz * .4) + bz * 7.0), bd = length(frac(bp) - .5 - (Z2(bi) - .5) * .4), br = .001 + .34 * bl * (.4 + bz * .6); float blase = (smoothstep(.05, .0, abs(bd - br)) + smoothstep(br, .0, bd) * .25) * smoothstep(1.0, .8, bl); float schlier = Wolke(Dreh(u, r * 2.0) * 3.0 + float2(z * .12, sa));
    return float4((c * (.16 + schlier * .34 + blase * .9) + c * smoothstep(.12, .0, abs(rand - .74)) * .5) * mg * ab, mg * .62 * ab);
}

// ------------------------------------------------------------ Druckwelle am Boden
float4 Front(int s, float2 u, float l, float sa, float3 c, float z)
{
    float r = length(u), w = atan2(u.y, u.x), k = 1.0 - pow(1.0 - l, 3.0), aus = 1.0 - l; float2 e = float2(cos(w), sin(w)); float3 weiss = float3(1, 1, 1); float hinter = r - k * .86; if (r > 1.0) return float4(0, 0, 0, 0);
    if (s == 0 || s == 8) { float n = Wolke(e * 3.6 + float2(sa, -r * 3.2 + l * 4.0)), zunge = k * .86 + (n - .42) * .36 * (.4 + aus); float leib = smoothstep(zunge, zunge - .10, r) * smoothstep(zunge - .55, zunge - .05, r) * (.35 + n); float kante = smoothstep(.07, .0, abs(r - zunge)); float3 f = lerp(c, s == 0 ? float3(1, .9, .6) : float3(.9, 1, .6), saturate(kante * .8 + leib * leib * .5)); return float4(f * (leib * 1.3 + kante * 1.5) * aus * 1.4, leib * .5 * aus * l); }
    if (s == 1) { float x = w / TAU * 34.0, id = floor(x), sp = abs(frac(x) - .5) * 2.0, h = .06 + .16 * Z1(float2(id, sa)); float spitze = k * .82 + h * (1.0 - sp); float zack = smoothstep(spitze + .012, spitze - .012, r) * smoothstep(k * .60, k * .84, r); float kant = smoothstep(.022, .0, abs(r - spitze)); float3 v = Zelle(u * 8.0 + sa); return float4((lerp(c, weiss, .5) * (zack * (.35 + v.y * .7) + kant * 1.5) + c * smoothstep(.06, .0, v.x) * smoothstep(k * .85, .0, r) * .55) * aus * 1.5, zack * .35 * aus); }
    if (s == 2 || s == 7) { float n = Wolke(e * 5.0 + float2(sa, r * 2.0)); float wulst = smoothstep(.17, .0, abs(hinter + (n - .5) * .16)); float staub = smoothstep(.0, -.45, hinter) * smoothstep(-.9, -.2, hinter) * n; float brock = step(.80, Z1(floor(Dreh(u, sa) * 24.0))) * wulst; float3 b = s == 2 ? float3(.60, .50, .38) : c * .55; return float4((b * (wulst * .75 * n + staub * .35) + (s == 2 ? c * wulst * .20 : c * wulst * .7)) * aus * 1.5, saturate(wulst * .55 + staub * .55 + brock * .7) * aus); }
    if (s == 3) { float a = 0.0; for (int i = 0; i < 3; i++) { float zk = (Ra(float2(w * 7.0 + float(i) * 17.0, sa + floor(z * 24.0) * .37)) - .5) * .20 + (Ra(float2(w * 23.0, sa + float(i) + floor(z * 24.0))) - .5) * .07; float d = abs(hinter + float(i) * .10 - zk); a += smoothstep(.030, .0, d) * (1.0 - float(i) * .28) + smoothstep(.12, .0, d) * .16; } a *= .35 + .65 * step(.28, Ra(float2(w * 3.0 + z * 9.0, sa))); return float4((lerp(c, weiss, saturate(a * .7)) * a * 1.7 + c * pow(saturate(1.0 - r / max(k, .05)), 1.5) * .35) * aus, .0); }
    if (s == 4) { float bo = abs(sin(w * 12.0)) * .055; float a = smoothstep(.022, .0, abs(hinter)) * 1.4 + smoothstep(.018, .0, abs(hinter + .05 + bo)) + smoothstep(.012, .0, abs(hinter + .15 - bo)) * .7; float st = pow(abs(cos(w * 12.0 + sa)), 26.0) * smoothstep(.02, -.50, hinter) * smoothstep(-.75, -.1, hinter) * .8; float sch = smoothstep(.0, -.6, hinter) * step(hinter, .0) * .16; return float4((lerp(c, weiss, .45) * a + c * (st + sch)) * aus * 1.6, .0); }
    if (s == 5) { float n = Wolke(e * 2.6 + float2(sa, r * 3.5 - l * 3.0)); float d = hinter + (n - .5) * .30; float leib = smoothstep(.02, -.10, d) * smoothstep(-.62, -.12, d); float saum = smoothstep(.055, .0, abs(d)); return float4(c * (saum * 1.7 + leib * n * .30) * aus * 1.4, leib * .88 * aus); }
    if (s == 9) { float n = Wolke(e * 3.8 + float2(sa, -r * 3.4 + l * 4.0)), zunge = k * .86 + (n - .42) * .42 * (.4 + aus); float leib = smoothstep(zunge, zunge - .06, r) * smoothstep(zunge - .65, zunge - .18, r); float kante = smoothstep(.045, .0, abs(r - zunge)); return float4(c * (kante * 1.9 + leib * pow(n, 6.0) * 5.0) * aus * 1.4, leib * .95 * saturate(aus * 1.6)); }
    if (s == 10) { float n = Wolke(e * 3.0 + float2(sa, r * 2.4 - l * 2.0)); float wulst = smoothstep(.34, .0, abs(hinter + .10 + (n - .5) * .22)); float saum = smoothstep(.03, .0, abs(hinter + (n - .5) * .10)); return float4((lerp(c, weiss, .4) * wulst * n * .75 + lerp(c, weiss, .6) * saum * .9) * aus * 1.3, wulst * n * .75 * aus); }
    if (s == 11) { float2 q = Dreh(u, l * 1.7 + sa) / (.35 + .65 * k); float3 b = Blaetter(q * 6.0 + 7.0, sa, .85); float wulst = smoothstep(.26, .0, abs(hinter + .10)); float m = b.x * wulst; float saum = smoothstep(.022, .0, abs(hinter)); return float4((lerp(float3(.26, .44, .10), float3(.62, .48, .14), step(.7, b.z)) * m * 1.1 + c * (b.y * wulst * .6 + saum * 1.3 + wulst * .12)) * aus * 1.5, m * .8 * aus); }
    float x6 = w / TAU * 22.0, f6 = frac(x6) - .5; float boe = hinter + (.25 - f6 * f6) * .22; float ring = smoothstep(.020, .0, abs(boe)) + smoothstep(.016, .0, abs(boe + .11)) * .7 + smoothstep(.013, .0, abs(boe + .22)) * .45; float sp6 = smoothstep(.012, .0, abs((frac(x6 + .5) - .5) / 22.0 * TAU) * r) * smoothstep(.10, .0, hinter) * smoothstep(-.6, .0, hinter); return float4(lerp(c, weiss, .4) * (ring + sp6) * aus * 1.7, .0);
}

// ------------------------------------------------------------ Aufschlag, zur Kamera gedreht
float4 Schlag(int s, float2 u, float l, float sa, float3 c, float z)
{
    float r = length(u), w = atan2(u.y, u.x), k = 1.0 - pow(1.0 - l, 4.0), aus = pow(1.0 - l, 1.5); float2 e = float2(cos(w), sin(w)); float3 weiss = float3(1, 1, 1); if (r > 1.0) return float4(0, 0, 0, 0); float weich = smoothstep(1.0, .75, r); float blitz = pow(saturate(1.0 - r * (1.2 + l * 3.0)), 3.0) * pow(1.0 - l, 3.0) * 2.4;
    if (s == 0 || s == 8) { float n = Wolke(e * 2.4 + float2(sa, -r * 2.4 + l * 2.2)) * .6 + Wolke(u * 4.0 - e * l * 2.0 + sa) * .4; float g = k * .80 + (n - .45) * .75; float m = smoothstep(g, g - .22, r); float kern = smoothstep(g - .15, g - .60, r) * (1.0 - l); float3 heiss = s == 0 ? float3(1, .88, .55) : float3(.88, 1, .5); float3 f = lerp(c * .75, heiss, saturate(kern * 1.3 + (n - .5))); float rauch = m * smoothstep(.25, .8, l); return float4((f * m * (1.0 - smoothstep(.35, .95, l)) * 1.7 + weiss * blitz) * weich, rauch * .55 * (1.0 - l) * 2.0 * weich * (s == 0 ? 1.0 : .6)); }
    if (s == 1) { float a = 0.0, h = 0.0; for (int i = 0; i < 2; i++) { float n = 9.0 + float(i) * 6.0, x = (w + sa + float(i)) / TAU * n, id = floor(x), f = abs(frac(x) - .5) * 2.0; float lang = k * (.45 + .55 * Z1(float2(id, sa + float(i)))) * (i == 0 ? 1.0 : .62); float breit = saturate(1.0 - r / max(lang, .01)); float b = smoothstep(breit + .05, breit - .05, f * (.55 + r)) * step(r, lang); a = max(a, b * (.45 + .55 * step(frac(x), .5))); h = max(h, smoothstep(.10, .0, f) * step(r, lang)); } return float4((lerp(c, weiss, .35) * a * 1.4 + weiss * h * .7 * (1.0 - r)) * aus + weiss * blitz, a * .45 * aus); }
    if (s == 2) { float n = Wolke(u * 3.2 - e * k * 1.4 + sa), g = k * .82 + (n - .5) * .55; float m = smoothstep(g, g - .30, r) * n * 1.5; float2 q = Dreh(u, sa) * 7.0 / (.25 + k); float2 qi = floor(q); float br = step(.72, Z1(qi + sa)) * smoothstep(.42, .34, length(frac(q) - .5) + .12 * Z1(qi + 5.0)) * step(r, k * .95); return float4((float3(.58, .49, .38) * m * .85 + c * blitz * .8 + float3(.35, .29, .22) * br) * (1.0 - l) * weich, saturate(m * .85 + br) * (1.0 - l) * weich); }
    if (s == 3) { float a = Geaest(u / (.35 + .65 * k), sa + floor(z * 20.0) * .31, 6.0, .085); return float4(lerp(c, weiss, a) * a * 2.4 * aus + (c * .8 + .2) * blitz * 1.5, .0); }
    if (s == 4) { float st = pow(abs(cos(w * 2.0)), 90.0 * (.3 + r)) * smoothstep(1.0, .0, r) * 1.6 + pow(abs(cos(w * 2.0 + .785)), 140.0 * (.3 + r)) * smoothstep(.62, .0, r) + pow(abs(cos(w * 9.0 + sa)), 30.0) * smoothstep(k * .8, .0, r) * .35; float ring = smoothstep(.030, .0, abs(r - k * .72)) * .9; return float4((lerp(c, weiss, .55) * (st + ring) + c * pow(saturate(1.0 - r), 2.5) * .8) * aus * 1.5 + weiss * blitz, .0); }
    if (s == 5) { float kern = smoothstep(.52 * (1.0 - l * .5), .28 * (1.0 - l), r + (Wolke(e * 2.0 + z * .6 + sa) - .5) * .30); float x = w / TAU * 26.0, id = floor(x), an = frac(Z1(float2(id, sa)) - l * 1.6), str = smoothstep(.34, .0, abs(frac(x) - .5)) * smoothstep(.22, .0, abs(r - .22 - an * .75)) * smoothstep(1.0, .8, r); float saum = smoothstep(.10, .0, abs(r - .46 * (1.0 - l * .5) - (Wolke(e * 2.0 + z * .6 + sa) - .5) * .30)); return float4(c * (str * 1.3 + saum * 1.9) * aus * 1.3, kern * .95 * (1.0 - l)); }
    if (s == 6) { float a = 0.0; for (int i = 0; i < 2; i++) { float n = 13.0 + float(i) * 8.0, x = (w + sin(r * 5.0 + sa + float(i) * 2.0) * .30 * l + float(i)) / TAU * n + sa, id = floor(x), lang = k * (.55 + .45 * Z1(float2(id, sa))); a += smoothstep(.020, .0, abs(frac(x) - .5) / n * TAU * r) * step(r, lang) * smoothstep(l * .7 - .1, l * .7 + .15, r); } return float4(lerp(c, weiss, .45) * a * aus * 1.6 + (c + .2) * blitz * .7, .0); }
    if (s == 9) { float n = Wolke(e * 2.6 + float2(sa, -r * 2.6 + l * 2.4)) * .6 + Wolke(u * 4.0 - e * l * 2.0 + sa) * .4; float g = k * .84 + (n - .45) * .85; float m = smoothstep(g, g - .10, r), kante = smoothstep(.07, .0, abs(r - g + .02)); return float4(c * (kante * 2.1 + m * pow(n, 5.0) * 3.0) * aus * 1.4 * weich, m * .96 * saturate((1.0 - l) * 2.0) * weich); }
    if (s == 10) { float n = Wolke(u * 2.6 - e * k * 1.1 + sa), g = k * .92 + (n - .5) * .6; float m = smoothstep(g, g - .55, r) * n * 1.6; return float4((lerp(c, weiss, .45) * m * .55 + (c + .3) * blitz * .55) * (1.0 - l) * weich, saturate(m * .55) * (1.0 - l) * weich); }
    if (s == 11) { float2 q = Dreh(u, sa + l * .9) / (.30 + .80 * k); float3 b = Blaetter(q * 4.0 + 5.0, sa, .78); float m = b.x * smoothstep(1.0, .75, r / max(k, .05)) * smoothstep(.0, .12 + l * .4, r); return float4((lerp(float3(.34, .56, .14), float3(.72, .54, .16), step(.68, b.z)) * m * 1.15 + c * b.y * m * .7) * saturate(aus * 1.6) * weich + (c * .8 + .2) * blitz * .9, m * .85 * saturate(aus * 1.6) * weich); }
    float a7 = 0.0; for (int i7 = 0; i7 < 3; i7++) { float n = 7.0 + float(i7) * 4.0, x = (w + sa * float(i7 + 1)) / TAU * n, id = floor(x), zu = Z1(float2(id, sa + float(i7))), weit = k * (.25 + .65 * zu); float2 p = float2(r - weit, (frac(x) - .5) / n * TAU * r); a7 = max(a7, smoothstep(.055 * zu + .012, .055 * zu - .008, length(p * float2(.42, 1.0)))); } float mitte = smoothstep(.34 * (1.0 - l), .20 * (1.0 - l), r + (Wolke(e * 3.0 + sa) - .5) * .28); float m7 = max(a7, mitte); return float4((c * .62 * m7 + float3(1, .6, .55) * mitte * .20 + c * blitz * .6) * (1.0 - l), m7 * .8 * (1.0 - l));
}

// ------------------------------------------------------------ Vorbereitung: Kraft strömt zusammen, ein Zeichen schließt sich
float4 Ansatz(int s, float2 u, float l, float sa, float3 c, float z)
{
    float r = length(u), w = atan2(u.y, u.x), an = smoothstep(.0, .25, l) * smoothstep(1.0, .88, l); float3 weiss = float3(1, 1, 1); if (r > 1.0) return float4(0, 0, 0, 0); float n = s == 1 ? 24.0 : s == 6 ? 18.0 : s == 3 ? 15.0 : 32.0, bieg = s == 5 || s == 10 ? 1.6 : s == 0 || s == 9 ? .7 : s == 2 ? .0 : .35;
    float x = (w + r * bieg) / TAU * n, id = floor(x), zu = Z1(float2(id, sa)), wo = frac(zu * 3.0 - l * (1.3 + zu)), d = abs(r - .12 - wo * .85); float strom = smoothstep(.15, .0, d) * smoothstep(.40, .05, abs(frac(x) - .5)) * smoothstep(1.0, .8, r) * (.4 + .6 * zu); if (s == 3) strom *= step(.4, Ra(float2(r * 14.0, id + floor(z * 20.0))));
    float ri = lerp(.95, .42, l * l), q = 0.0; if (s == 0 || s == 9) q = smoothstep(.07, .0, abs(r - ri - (Wolke(float2(w * 3.0, z * 2.0) + sa) - .5) * .16)); else if (s == 1) q = smoothstep(.020, .0, abs(r * cos(frac(w / TAU * 6.0 + l * .15) * TAU / 6.0 - TAU / 12.0) - ri * .86)); else if (s == 2) q = smoothstep(.035, .0, abs(r - ri)) * step(.30, frac(w / TAU * 12.0 + sa)); else if (s == 3) q = smoothstep(.028, .0, abs(r - ri - (Ra(float2(w * 9.0, floor(z * 22.0))) - .5) * .14)); else if (s == 4) { float a = abs(sin(w * 4.0 + l * 1.5)); q = smoothstep(.018, .0, abs(r - ri)) + smoothstep(.022, .0, abs(r - ri * (.62 + .32 * a))); } else if (s == 5 || s == 10) q = smoothstep(.09, .0, abs(r - ri - (Wolke(Dreh(u, z) * 2.0 + sa) - .5) * .22)) * .8; else if (s == 6) { float f = frac(w / TAU * 9.0 + l * .3) - .5; q = smoothstep(.018, .0, abs(r + (.25 - f * f) * .16 - ri)) + smoothstep(.015, .0, abs(r + (.25 - f * f) * .16 - ri * .72)) * .7; } else q = smoothstep(.04, .0, abs(r - ri - sin(w * 5.0 + z * 5.0) * .03));
    float mitte = pow(saturate(1.0 - r / (.25 + .35 * l)), 2.0) * l; float dunkel = s == 5 || s == 9 ? smoothstep(.55, .0, r) * l * .75 : .0; return float4((lerp(c, weiss, .3) * (q * 1.1 + strom * .9) + c * mitte * .9) * an, dunkel * an);
}

// ------------------------------------------------------------ Säule vom Himmel. u.x quer -1..1, u.y 0 unten .. 1 oben
float4 Saeule(int s, float2 u, float l, float sa, float3 c, float z)
{
    float x = abs(u.x), y = u.y, aus = pow(1.0 - l, 1.3), eng = 1.0 - .75 * l * l, unten = smoothstep(.0, .04, y + .02), oben = smoothstep(1.0, .55, y); float3 weiss = float3(1, 1, 1);
    if (s == 3) { float a = 0.0; for (int i = 0; i < 3; i++) { float t = floor(z * 26.0) + float(i) * 5.0, zk = (Ra(float2(y * 7.0 + sa, t)) - .5) * 1.1 * smoothstep(.0, .25, y) + (Ra(float2(y * 24.0, t + 3.0)) - .5) * .30; float d = abs(u.x - zk * (.5 + float(i) * .28)); a += smoothstep(.10, .0, d) * (1.0 - float(i) * .3) + smoothstep(.42, .0, d) * .12; } return float4(lerp(c, weiss, saturate(a)) * a * 1.8 * aus * oben, .0); }
    float n = Wolke(float2(u.x * 2.2 + sa, y * 5.0 + (s == 5 ? 1.0 : -1.0) * z * 2.6)), saum = eng * (.62 + (n - .5) * (s == 4 ? .25 : .75)); float leib = smoothstep(saum, saum - .35, x), kern = smoothstep(saum * .42, .0, x);
    if (s == 4 || s == 6) { float str = .6 + .4 * Ra(float2(u.x * 9.0 + sa, z * .7)); return float4((c * leib * .75 * str + weiss * kern * 1.0) * aus * oben * 1.5, .0); }
    if (s == 9) { float ka = smoothstep(.16, .0, abs(x - saum + .06)); return float4(c * (ka * 1.7 + leib * pow(n, 5.0) * 3.0) * aus * oben, smoothstep(saum, saum - .12, x) * .95 * saturate(aus * 1.5) * oben); }
    if (s == 10) return float4(lerp(c, weiss, .4) * leib * (.2 + n * .6) * aus * oben, leib * n * .55 * aus * oben);
    if (s == 5) return float4(c * smoothstep(.22, .0, abs(x - saum + .12)) * 1.5 * aus * oben, leib * .85 * aus * oben);
    if (s == 1) { float v = step(.5, frac(u.x * 2.5 + y * .7 + sa)); return float4((lerp(c, weiss, .4) * leib * (.45 + .4 * v) + weiss * kern * .6) * aus * oben * 1.3, leib * .2 * aus * oben); }
    if (s == 2) return float4(float3(.55, .46, .36) * leib * n * aus * oben * unten, leib * n * .8 * aus * oben);
    float3 f = lerp(c, s == 0 ? float3(1, .9, .6) : weiss, kern * .85); return float4(f * leib * (.5 + n) * 1.6 * aus * oben, leib * .12 * aus * oben);
}

// ------------------------------------------------------------ Hiebspur. win = Öffnung in Bogenmaß
float4 Schnitt(int s, float2 u, float l, float sa, float3 c, float win, float z)
{
    float r = length(u), w = atan2(u.x, u.y), hw = win * .5, t = w / hw * .5 + .5; if (r > 1.0 || t < .0 || t > 1.0) return float4(0, 0, 0, 0); float3 weiss = float3(1, 1, 1);
    float kopf = lerp(-.05, 1.30, 1.0 - pow(1.0 - l, 2.2)), spur = smoothstep(kopf - .85, kopf - .02, t) * step(t, kopf), bauch = sqrt(saturate(sin(t * 3.14159))), innen = lerp(.96, .60, bauch), x = saturate((r - innen) / max(.02, .985 - innen)), band = smoothstep(.0, .35, x) * smoothstep(1.0, .97, r), kante = smoothstep(.80, .97, x) * smoothstep(1.0, .975, r); float aus = 1.0 - l * l;
    float n = Wolke(float2(t * 6.0 + sa, r * 12.0)), str = pow(Ra(float2(r * 52.0 + sa, t * 2.2)), 2.0); float3 g = c * band * (.18 + .85 * str) + lerp(c, weiss, .65) * kante * 1.7; float a = .0;
    if (s == 0) { float zn = smoothstep(.25, .75, Wolke(float2(t * 9.0 - z * 2.0 + sa, r * 7.0 - l * 3.0)) + x * .35 - .12); g = lerp(c, float3(1, .88, .55), saturate(x * x + kante)) * (band * zn * 1.25 + kante * 1.5); }
    else if (s == 1) { float3 v = Zelle(float2(t * 11.0 + sa, r * 9.0)); g = lerp(c, weiss, .35) * band * (.25 + .8 * step(.45, v.y)) + weiss * (kante + smoothstep(.07, .0, v.x) * band * .5); a = band * .25; }
    else if (s == 2) { g = float3(.62, .52, .40) * band * n * 1.1 + lerp(c, weiss, .4) * kante * 1.2; a = band * n * .7; }
    else if (s == 3) { float zk = (Ra(float2(t * 16.0, floor(z * 24.0) + sa)) - .5) * .5; float d = abs(x - .62 - zk); g = c * band * .35 * str + lerp(c, weiss, .7) * (kante * 1.4 + smoothstep(.10, .0, d) * 1.3); }
    else if (s == 4) { float bl = smoothstep(.10, .0, abs(x - .5 - .28 * sin(t * 22.0))) + smoothstep(.10, .0, abs(x - .5 + .28 * sin(t * 22.0))); g += lerp(c, weiss, .4) * bl * .55 * band; }
    else if (s == 5) { g = c * (kante * 1.6 + smoothstep(.30, .0, x) * band * .9); a = band * (.45 + .5 * n); }
    else if (s == 6) { float f = smoothstep(.16, .0, abs(frac(x * 5.0 + sin(t * 9.0) * .3) - .5) - .02); g = lerp(c, weiss, .4) * (f * band * .8 + kante * 1.3); }
    else if (s == 7) { float tr = smoothstep(.42, .62, Wolke(float2(t * 8.0 + sa, r * 9.0)) + x * .25); g = c * float3(.75, .55, .55) * band * tr + lerp(c, weiss, .35) * kante * 1.3; a = band * tr * .6; }
    else if (s == 9) { float zn = smoothstep(.30, .55, Wolke(float2(t * 9.0 - z * 2.0 + sa, r * 7.0 - l * 3.0)) + x * .5 - .12); g = c * (kante * 2.0 + smoothstep(.16, .0, abs(zn - .5)) * band * 1.1); a = band * zn * .95; }
    else if (s == 10) { g = lerp(c, weiss, .4) * (band * n * .7 + kante * 1.1); a = band * n * .45; }
    else if (s == 11) { float3 bl = Blaetter(float2(t * hw * 5.0 + sa, r * 6.0 - l), sa, .82); g = lerp(float3(.30, .50, .12), float3(.66, .50, .15), step(.7, bl.z)) * bl.x * band * 1.2 + c * (bl.y * band * .5 + kante * 1.2); a = bl.x * band * .7; }
    else { g = c * (band * (.25 + n * .8) + kante * 1.4); a = band * n * .2; }
    return float4(g * spur * aus * 1.35, a * spur * aus);
}

// ------------------------------------------------------------ Teilchen. f: 0 Flammenzunge, 1 Eissplitter, 2 Glanzstern, 3 Staubballen, 4 Faden, 5 Tropfen, 6 Blatt, 7 schwarze Flammenzunge. al = Alter 0..1
float4 Teil(int f, float2 u, float al, float sa, float3 c)
{
    float r = length(u), aus = smoothstep(1.0, .6, al) * smoothstep(.0, .08, al); float3 weiss = float3(1, 1, 1);
    if (f == 0) { float n = Wolke(float2(u.x * 1.6 + sa * 9.0, u.y * 1.3 - al * 2.4 + sa * 5.0)); float b = .62 * sqrt(saturate((1.0 - u.y) * .5)) * smoothstep(-1.0, -.35, u.y); float m = smoothstep(b, b * .25, abs(u.x + (n - .5) * .8 * (u.y * .5 + .5))) * smoothstep(al * .9 - .25, al * .9 + .2, n + .25); float k = smoothstep(b * .55, .0, abs(u.x)) * smoothstep(.5, -.6, u.y) * (1.0 - al); return float4(lerp(c, float3(1, .92, .62), k) * m * aus * 1.5, m * al * .25 * aus); }
    if (f == 1) { float2 q = Dreh(u, sa * TAU); float d = abs(q.x) * 2.6 + abs(q.y) * 1.05; float m = smoothstep(.98, .90, d); float fl = q.x > .0 ? 1.0 : .45; float bl = pow(saturate(sin((al * 5.0 + sa) * TAU)), 10.0); return float4((lerp(c, weiss, .35) * m * (.35 + .55 * fl) + weiss * m * bl * 1.4 + weiss * smoothstep(.10, .0, abs(q.x)) * m * .4) * aus, m * .3 * aus); }
    if (f == 2) { float st = smoothstep(.09 * (1.0 - r), .0, min(abs(u.x), abs(u.y))) * pow(saturate(1.0 - r), 1.4); float h = pow(saturate(1.0 - r), 4.0); float fun = .55 + .45 * sin((al * 4.0 + sa) * TAU); return float4((weiss * st * 1.3 + c * h * 1.5) * aus * fun, .0); }
    if (f == 3) { float n = Wolke(u * 1.7 + sa * 11.0 + float2(.0, -al * .5)), m = smoothstep(.95, .25, r + (n - .5) * .9) * smoothstep(al * 1.05 - .35, al * 1.05 + .15, n + .2); float licht = saturate(.55 + u.y * .35 + (n - .5) * 1.1); return float4(c * licht * m * aus * .8, m * aus * .75); }
    if (f == 4) { float2 q = Dreh(u, sa * TAU); float d = abs(q.y - sin(q.x * 2.4 + sa * 9.0 + al * 2.0) * .32); float m = smoothstep(.05, .0, d) * smoothstep(1.0, .7, abs(q.x)); return float4(lerp(c, weiss, .5) * m * aus * 1.4, .0); }
    if (f == 6) { float2 q = Dreh(u, sa * TAU + al * 3.0); q.y /= .35 + .65 * abs(cos((al * 1.7 + sa) * TAU)); float b = .42 * (1.0 - q.x * q.x * 1.25); float m = smoothstep(.0, .05, b - abs(q.y)) * step(abs(q.x), .88), rip = m * smoothstep(.05, .0, min(abs(q.y), abs(frac((q.x - abs(q.y)) * 3.5) - .5) * .4 + step(.32, abs(q.y)))); return float4((c * m * (.55 + .35 * step(q.y, .0)) + c * rip * .6) * aus, m * .92 * aus); }
    if (f == 7) { float n = Wolke(float2(u.x * 1.6 + sa * 9.0, u.y * 1.3 - al * 2.4 + sa * 5.0)); float b = .66 * sqrt(saturate((1.0 - u.y) * .5)) * smoothstep(-1.0, -.35, u.y), d = abs(u.x + (n - .5) * .8 * (u.y * .5 + .5)); float hin = smoothstep(al * .9 - .25, al * .9 + .2, n + .25), m = smoothstep(b, b * .75, d) * hin, k = smoothstep(.11, .0, abs(d - b * .86)) * hin * smoothstep(1.0, .6, r); return float4(c * k * aus * 1.6, m * .95 * aus); }
    float ho = smoothstep(.62, .50, length(u * float2(1.25, 1.0))), gl = smoothstep(.20, .05, length(u - float2(-.16, .20))); return float4((c * (.35 + .35 * (u.y * .5 + .5)) * ho + weiss * gl * .6 * ho) * aus, ho * .85 * aus);
}

// ------------------------------------------------------------ Hülle: Kuppel oder Kugel. f = Randlicht 0..1, u = Lage auf der Hülle
float4 Huelle(int s, float2 u, float f, float l, float sa, float3 c, float z)
{
    float3 weiss = float3(1, 1, 1); float m = 0.0, a = .0; if (s == 0 || s == 8 || s == 9) { m = smoothstep(.45, .80, Wolke(u * 5.0 + float2(sa, -z * 1.6)) + f * .30) * .9; if (s == 9) { a = m; m *= .25; } } else if (s == 1) { float3 v = Zelle(u * 6.0 + sa); m = smoothstep(.06, .0, v.x) * .9 + v.y * .28; } else if (s == 2) { m = Wolke(u * 6.0 + sa) * .5; a = m * .5; } else if (s == 3) m = pow(1.0 - abs(Wolke(u * 4.0 + floor(z * 18.0) * .7) * 2.0 - 1.0), 12.0) * 1.6; else if (s == 4) { float2 g = abs(frac(u * float2(12.0, 7.0)) - .5); m = smoothstep(.05, .0, abs(g.x + g.y - .42)) * .7; } else if (s == 5 || s == 10) { m = Wolke(u * 3.0 + float2(z * .2, sa)) * .3; a = s == 5 ? .35 + m : m * .8; } else if (s == 6) { float2 g = abs(frac(float2(u.x * 14.0 + u.y * 4.0, u.x * 14.0 - u.y * 9.0)) - .5); m = smoothstep(.06, .0, min(g.x, g.y)) * .6; } else m = Wolke(u * 5.0 + sa) * .5;
    float rand = pow(f, 2.6); return float4((c * m * (.25 + f) + lerp(c, weiss, .35) * rand * 1.1), a * (1.0 - f * .5));
}
#endif
