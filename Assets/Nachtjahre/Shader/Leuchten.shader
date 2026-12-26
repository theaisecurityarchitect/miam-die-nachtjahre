// Bodenzeichen und Hiebspuren ohne Texturen. _Art: 0 Schein, 1 Welle, 2 Hieb, 3 Warnkreis, 4 Netz, 5 Strahl, 6 Warnbahn, 7 Siegel
Shader "Nachtjahre/Leuchten"
{
    Properties { [HDR] _Farbe("Farbe", Color) = (1,1,1,1) _Art("Art", Float) = 0 _Lauf("Lauf", Range(0,1)) = 0 _Winkel("Winkel", Float) = 100 _Deckung("Deckung", Float) = 1 _Saat("Saat", Float) = 0 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent+10" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Blend One OneMinusSrcAlpha ZWrite Off Cull Off Offset -2,-2
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial) float4 _Farbe; float _Art, _Lauf, _Winkel, _Deckung, _Saat; CBUFFER_END
            struct A { float4 p : POSITION; float2 uv : TEXCOORD0; };
            struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; };
            V vert(A i) { V o; o.p = TransformObjectToHClip(i.p.xyz); o.uv = i.uv * 2 - 1; return o; }
            float h(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
            float n(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1,0)), f.x), lerp(h(i + float2(0,1)), h(i + 1), f.x), f.y); }
            float4 frag(V i) : SV_Target
            {
                float2 u = i.uv; float r = length(u), w = atan2(u.x, u.y), a = 0, dunkel = 0; int art = (int)(_Art + .5);
                if (art == 0) a = pow(saturate(1 - r), 2.2) * (1 - _Lauf);
                else if (art == 1)
                {
                    float k = 1 - pow(1 - _Lauf, 2.5), b = .05 + .09 * (1 - _Lauf); float q = n(float2(w * 5 + _Saat, r * 6 - _Lauf * 5));
                    a = smoothstep(b, 0, abs(r - k * .9)) * (.45 + q) * (1 - _Lauf) * 1.7 + pow(saturate(1 - r / max(k, .01)), 1.5) * .10 * (1 - _Lauf);
                }
                else if (art == 2)
                {
                    float hw = radians(_Winkel) * .5, s = (w / hw) * .5 + .5; float kopf = lerp(-.15, 1.25, _Lauf); float spur = smoothstep(kopf - .75, kopf, s) * step(s, kopf) * step(0, s) * step(s, 1);
                    float innen = lerp(.95, .66, sqrt(saturate(sin(saturate(s) * PI)))); float band = smoothstep(innen, innen + .10, r) * smoothstep(1, .965, r); float kante = smoothstep(.90, .955, r) * smoothstep(1, .965, r); a = spur * (band * (.12 + .75 * pow(n(float2(r * 46, w * 1.4 + _Saat)), 2)) + kante * 1.5) * 1.6 * (1 - _Lauf * _Lauf * .7);
                }
                else if (art == 3)
                {
                    float rand = smoothstep(.05, 0, abs(r - .95)), fuell = step(r, _Lauf * .95); a = rand * .9 + step(r, .95) * (.13 + fuell * .22 + .18 * smoothstep(.12, 0, abs(r - _Lauf * .95))); dunkel = step(r, .95) * .25;
                }
                else if (art == 4)
                {
                    float f = PI / 6; float s = abs(frac(w / f + _Saat) - .5) * f * r; float speiche = smoothstep(.022, .004, abs(s - f * r * .5)); float bogen = r + .06 * cos((frac(w / f + _Saat) - .5) * 6.28);
                    float ring = smoothstep(.13, .02, abs(frac(bogen * 6) - .5) * .9); a = (speiche + ring * .8) * smoothstep(1, .85, r) * _Deckung * .8; dunkel = smoothstep(1, .4, r) * .3 * _Deckung;
                }
                else if (art == 5) a = pow(saturate(1 - abs(u.x)), 3) * smoothstep(1, -.9, u.y) * (.7 + .3 * n(float2(u.x * 3, u.y * 3 - _Time.y * .8)));
                else if (art == 6) { float rand = max(smoothstep(.06, 0, abs(abs(u.x) - .94)), smoothstep(.03, 0, abs(abs(u.y) - .97))); a = rand * .8 + .13 + step(u.y * .5 + .5, _Lauf) * .25; dunkel = .2; }
                else
                {
                    // Elbisches Siegel. Die Linien bleiben auch bei großen Kreisen fein: e rechnet die Strichstärke auf die Weltgröße um, geteilt durch die Steigung der Kurve.
                    float g = length(unity_ObjectToWorld._m00_m10_m20), e = min(1, 2 / g), z = g < 2.6 ? 4 : g < 6 ? 6 : 8, v = w + _Time.y * .35 * e, si = sin(v * z), co = cos(v * z), m = max(r, .15);
                    float bl = abs(r - (.58 + .28 * abs(co))) / sqrt(1 + pow(.28 * z * si / m, 2)), zw = abs(r - (.58 - .20 * abs(si))) / sqrt(1 + pow(.20 * z * co / m, 2)), gg = abs(r - (.70 + .10 * cos(v * z * 2))) / sqrt(1 + pow(.20 * z * si * co * 2 / m, 2));
                    #define LINIE(d, b) (smoothstep((b) * e, 0, d) + .16 * smoothstep((b) * 5 * e, 0, d))
                    a = LINIE(abs(r - .95), .020) + .6 * LINIE(abs(r - .885), .012) + .85 * LINIE(bl, .020) + .65 * LINIE(zw, .016) + .5 * LINIE(abs(r - .34), .013);
                    if (g > 2.6) a += .4 * LINIE(gg, .012) + .4 * LINIE(abs(r - .30), .008);
                    if (g > 6) a *= lerp(.4, 1, smoothstep(.80, .88, r)); // in großen Kampfkreisen trägt der Rand, die Mitte bleibt ruhig
                    float t = z * 8, ab = abs(frac(v * t / TWO_PI) - .5) * TWO_PI / t * r, lang = fmod(floor(v * t / TWO_PI) + t * 8, 4) < .5 ? .055 : .025; a += .7 * smoothstep(.010 * e, 0, ab) * step(.89, r) * step(r, .89 + lang);
                    a += .09 * smoothstep(.3, .95, r) * step(r, .95); a *= _Deckung;
                }
                a *= art == 1 ? .42 * smoothstep(0, .16, _Lauf) : art == 2 ? .8 : art == 7 ? .55 : art == 5 ? .55 : 1; float3 c = _Farbe.rgb * a * _Farbe.a; return float4(c, saturate(dunkel * _Farbe.a));
            }
            ENDHLSL
        }
    }
}
