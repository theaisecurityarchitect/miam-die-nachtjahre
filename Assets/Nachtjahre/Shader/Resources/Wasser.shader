// Wogen: durchscheinendes Wasser mit Schaum auf dem Kamm, ziehenden Adern und weichem Saum am Boden. Die Höhe über dem Boden steht in der Stelle selbst (y oben, Woge ist einen Meter hoch).
Shader "Nachtjahre/Wasser"
{
    Properties { _Farbe("Farbe", Color) = (.2,.5,.55,1) }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent+12" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Blend One OneMinusSrcAlpha ZWrite On Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial) float4 _Farbe; CBUFFER_END
            struct A { float3 p : POSITION; float3 n : NORMAL; }; struct V { float4 p : SV_POSITION; float3 o : TEXCOORD0; float3 n : TEXCOORD1; float3 w : TEXCOORD2; };
            float h3(float3 p) { p = frac(p * .1031); p += dot(p, p.zyx + 31.32); return frac((p.x + p.y) * p.z); }
            float n3(float3 p) { float3 i = floor(p), f = p - i; f = f * f * (3 - 2 * f); return lerp(lerp(lerp(h3(i), h3(i + float3(1,0,0)), f.x), lerp(h3(i + float3(0,1,0)), h3(i + float3(1,1,0)), f.x), f.y), lerp(lerp(h3(i + float3(0,0,1)), h3(i + float3(1,0,1)), f.x), lerp(h3(i + float3(0,1,1)), h3(i + 1), f.x), f.y), f.z); }
            V vert(A i)
            {
                V o; float3 p = i.p; float t = _Time.y; float a = n3(float3(p.x * 4, p.z * 4 + t * 2, p.y * 3 - t * 3)) - .5; p += i.n * a * .07; o.w = TransformObjectToWorld(p); o.p = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(i.n); o.o = p; return o;
            }
            float4 frag(V i) : SV_Target
            {
                float t = _Time.y; float grob = n3(float3(i.o.x * 2.6, i.o.y * 2 - t * 2.2, i.o.z * 2)), fein = n3(float3(i.o.x * 19, i.o.y * 11 - t * 6, i.o.z * 14)), faden = n3(float3(i.o.x * 30, i.o.y * 2.6 - t * 4, 3));
                float3 n = normalize(normalize(i.n) + (float3(grob, .5, faden) - .5) * .28), blick = GetWorldSpaceNormalizeViewDir(i.w); float steil = abs(dot(n, blick)), kante = pow(1 - steil, 3), glanz = pow(saturate(dot(reflect(-blick, n), normalize(float3(-.4, .8, .3)))), 60);
                float schaum = smoothstep(.84, 1.0, i.o.y + (fein - .5) * .30 + (grob - .5) * .16), adern = smoothstep(.70, .84, faden * .7 + fein * .3) * smoothstep(.35, .85, i.o.y); schaum = saturate(schaum + adern * .30);
                float fuss = smoothstep(.0, .42, i.o.y + (fein - .5) * .10), seite = 1 - smoothstep(.62, 1, abs(i.o.x) + (grob - .5) * .2); float da = saturate(lerp(.40 + .34 * kante, .80, schaum)) * fuss * seite; clip(da - .02);
                float3 tief = _Farbe.rgb * float3(.45, .75, .95), licht = _Farbe.rgb * float3(.95, 1.45, 1.40) + float3(0, .03, .04); float3 c = lerp(tief, licht, saturate(i.o.y * .75 + kante * .35 + (faden - .5) * .35)); c = lerp(c, float3(.58, .76, .78), schaum * .75) + glanz * .45; return float4(c * da, da);
            }
            ENDHLSL
        }
    }
}
