// Körper aus Kohle und Glut, und der Schatten, den sie auf den Boden werfen. _Art 0: Körper, 0.4: Leib in Bewegung (Muster aus den UV, sonst schwimmt es), 1: Haut der Schwingen (Saum bei uv.y = 0), 2: Schatten am Boden (weich, aus der Fläche gerechnet), 3: Schuppe (Rand bei uv.y = 0 glüht), 4: Rinne am Boden (uv.x quer von -1 bis 1, uv.y längs; _Da: wie weit sie gelaufen ist, _Glut: 0 erkaltet, _Lang: Länge in Metern), 5: Auge oder Spalt, der einfach leuchtet.
// _Da: 0 zerfallen, 1 ganz. _Glut: Leuchtstärke der Risse. Nutzt kein Licht der Szene, damit in jeder Halle derselbe Umriss bleibt.
Shader "Nachtjahre/WirkungGlut"
{
    Properties { _Farbe("Farbe", Color) = (1,.45,.12,1) _Art("Art", Float) = 0 _Da("Da", Float) = 1 _Glut("Glut", Float) = 1 _Lang("Lang", Float) = 1 [HideInInspector] _Tiefe("Tiefe", Float) = 1 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent+18" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Blend One OneMinusSrcAlpha ZWrite [_Tiefe] Cull Off
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial) float4 _Farbe; float _Art, _Da, _Glut, _Lang, _Tiefe; CBUFFER_END
            struct A { float3 p : POSITION; float3 n : NORMAL; float2 u : TEXCOORD0; }; struct V { float4 p : SV_POSITION; float3 o : TEXCOORD0; float3 n : TEXCOORD1; float3 w : TEXCOORD2; float2 u : TEXCOORD3; };
            float h3(float3 p) { p = frac(p * .1031); p += dot(p, p.zyx + 31.32); return frac((p.x + p.y) * p.z); }
            float n3(float3 p) { float3 i = floor(p), f = p - i; f = f * f * (3 - 2 * f); return lerp(lerp(lerp(h3(i), h3(i + float3(1,0,0)), f.x), lerp(h3(i + float3(0,1,0)), h3(i + float3(1,1,0)), f.x), f.y), lerp(lerp(h3(i + float3(0,0,1)), h3(i + float3(1,0,1)), f.x), lerp(h3(i + float3(0,1,1)), h3(i + 1), f.x), f.y), f.z); }
            V vert(A i) { V o; o.w = TransformObjectToWorld(i.p); o.p = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(i.n); o.o = _Art > .3 && _Art < .5 ? float3(cos(i.u.x * 6.2832) * .24, sin(i.u.x * 6.2832) * .24, i.u.y) : i.p; o.u = i.u; return o; }
            float4 frag(V i) : SV_Target
            {
                float t = _Time.y; if (_Art > 4.5) { float mitte = abs(dot(normalize(i.n), GetWorldSpaceNormalizeViewDir(i.w))); return float4(lerp(_Farbe.rgb, float3(1, .78, .42), mitte * mitte * .55) * (.55 + .75 * mitte) * (.92 + .08 * sin(t * 3.1 + i.w.x * 2)) * _Glut, 1); }
                if (_Art > 3.5)
                {
                    float l = i.u.y * _Lang, boden = n3(i.w * 7), s = abs(i.u.x) + (n3(i.w * 3.7) - .5) * .20; clip(_Da * 1.03 - i.u.y - boden * .02); float zieht = t * .55; float grobe = n3(float3(i.u.x * 1.5, l * 1.7 - zieht, 3)), feine = n3(float3(i.u.x * 4.5, l * 4.6 - zieht * 1.5, 7));
                    float glut = 1 - smoothstep(.40, .56, s), platte = smoothstep(.40, .58, grobe * .62 + feine * .38), hitze = (1 - platte * .80) * lerp(.55, 1, 1 - smoothstep(0, .45, s)) * _Glut + platte * (1 - smoothstep(0, .055, abs(feine - .5))) * .55 * _Glut, spitze = smoothstep(.10, 0, _Da - i.u.y) * step(_Da, .995);
                    float3 rot = _Farbe.rgb * (.10 + .95 * hitze + .35 * spitze) + _Farbe.rgb * _Farbe.rgb * .30 * hitze * hitze, erde = float3(.070, .054, .043) * (.45 + 1.1 * boden) * (.55 + .6 * saturate(normalize(i.n).y)) + _Farbe.rgb * .30 * _Glut * exp(-max(0.0, s - .46) * 11);
                    float da = (1 - smoothstep(.76, .98, s)) * _Farbe.a; clip(da - .01); return float4(lerp(erde, rot, glut) * da, da);
                }
                if (_Art > 2.5) { float m3 = n3(i.o * 13), st = abs(dot(normalize(i.n), GetWorldSpaceNormalizeViewDir(i.w))), r3 = 1 - smoothstep(.02, .30, i.u.y + (m3 - .5) * .14), ader = (1 - smoothstep(0, .05, abs(m3 - .5))) * .22; return float4(float3(.060, .052, .056) * (.5 + m3) * (.45 + .75 * st) + _Farbe.rgb * (r3 * r3 * 1.05 + ader) * (.75 + .25 * sin(t * 2.1 + i.w.x * 3 + i.w.y * 2)) * _Glut, 1); }
                if (_Art > 1.5) { float ax = abs(i.u.x), y = i.u.y, vorn = .26 + .22 * ax - .62 * ax * ax, tief = .62 * (1 - ax) + .10; float fl = smoothstep(.15, -.08, y - vorn) * smoothstep(-.22, .10, y - vorn + tief) * smoothstep(1, .55, ax), leib = exp(-ax * ax * 110) * smoothstep(-1, -.35, y) * smoothstep(.95, .50, y); return float4(0, 0, 0, saturate(max(fl, leib * .9)) * saturate(_Da) * _Farbe.a); }
                float grob = n3(i.o * 7 + float3(0, t * .10, 0)), fein = n3(i.o * 21 + float3(0, -t * .35, t * .2)), zerfall = grob * .65 + fein * .35; clip(_Da * 1.25 - zerfall - .02);
                float3 blick = GetWorldSpaceNormalizeViewDir(i.w); float steil = abs(dot(normalize(i.n), blick)), kante = pow(1 - steil, 2.5); float riss = 1 - smoothstep(0, .085, abs(grob - .5 + (fein - .5) * .22)); float puls = .70 + .30 * sin(t * 2.3 + i.w.x * 1.7 + i.w.z * 1.3), saum = 0, deckung = .96;
                if (_Art > .5) { if (i.u.x < 8.5) { saum = 1 - smoothstep(0, .34, i.u.y + (fein - .5) * .22); clip(i.u.y + fein * .30 - .13); deckung = lerp(.62, .90, saum); riss *= .45; } else riss *= .7; }
                float brennt = 1 - smoothstep(0, .16, _Da * 1.25 - zerfall - .02); float3 kohle = float3(.030, .024, .026) * (.6 + grob) + _Farbe.rgb * .05 * steil; float3 heiss = lerp(_Farbe.rgb, float3(1, .78, .42), saturate(riss * riss * .55));
                float3 c = kohle + heiss * (riss * 1.5 * puls + kante * .55 + saum * 1.25 + brennt * 2.2) * _Glut; return float4(min(c, 12) * deckung, deckung);
            }
            ENDHLSL
        }
    }
}
