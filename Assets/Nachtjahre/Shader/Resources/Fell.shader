// Fell aus Schichten: Dasselbe Netz wird mehrmals gezeichnet, jede Schicht etwas weiter außen, und jede lässt nur die Haare stehen, die so weit reichen.
// Haare sitzen fest auf der Haut (Ort in Ruhelage), darum schwimmt nichts, wenn das Tier läuft. Kammrichtung und Länge kommen je Punkt aus tiere_bauen.py.
Shader "Nachtjahre/Fell"
{
    Properties { _BaseMap("Farbe", 2D) = "white" {} _EmissionMap("Licht", 2D) = "black" {} _BaseColor("Ton", Color) = (1,1,1,1) [HDR] _EmissionColor("Glut", Color) = (1,1,1,1) _Schicht("Schicht", Range(0,1)) = .5 _Zelle("Haarabstand", Float) = .015 _Zug("Zug", Vector) = (0,0,0,0) }
    SubShader
    {
        Tags { "RenderType"="TransparentCutout" "Queue"="AlphaTest" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            CBUFFER_START(UnityPerMaterial) float4 _BaseColor, _EmissionColor, _Zug; float _Schicht, _Zelle; CBUFFER_END
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap); TEXTURE2D(_EmissionMap); SAMPLER(sampler_EmissionMap);
            struct A { float3 p : POSITION; float3 n : NORMAL; float2 u : TEXCOORD0; float3 ruh : TEXCOORD1; float4 kamm : TEXCOORD2; float3 rn : TEXCOORD3; };
            struct V { float4 p : SV_POSITION; float3 w : TEXCOORD0; float3 n : TEXCOORD1; float2 u : TEXCOORD2; float4 ruh : TEXCOORD3; float3 rn : TEXCOORD4; float3 haar : TEXCOORD5; float nebel : TEXCOORD6; };
            float3 h33(float3 p) { p = frac(p * float3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return frac((p.xxy + p.yxx) * p.zyx); }
            float3 weich(float3 p) { float3 i = floor(p), f = p - i; f = f * f * (3 - 2 * f); float2 e = float2(0, 1); return lerp(lerp(lerp(h33(i), h33(i + e.yxx), f.x), lerp(h33(i + e.xyx), h33(i + e.yyx), f.x), f.y), lerp(lerp(h33(i + e.xxy), h33(i + e.yxy), f.x), lerp(h33(i + e.xyy), h33(i + e.yyy), f.x), f.y), f.z); }
            V vert(A i)
            {
                V o; float h = _Schicht; float3 w = TransformObjectToWorld(i.p), n = normalize(TransformObjectToWorldNormal(i.n)), k = TransformObjectToWorldDir(i.kamm.xyz); k -= n * dot(k, n); k /= max(length(k), .25);
                float L = i.kamm.w * length(float3(unity_ObjectToWorld._m02, unity_ObjectToWorld._m12, unity_ObjectToWorld._m22)); float3 zug = _Zug.xyz + float3(.10, 0, .05) * sin(_Time.y * 1.7 + w.x * 1.3 + w.z); zug -= n * min(0, dot(zug, n));
                w += L * (n * h * (1 - .42 * h) + (k * .85 + zug) * pow(h, 1.5)); o.haar = normalize(n * (1 - .6 * h) + k * (.35 + h)); o.w = w; o.n = n; o.u = i.u; o.ruh = float4(i.ruh, i.kamm.w); o.rn = i.rn; o.p = TransformWorldToHClip(w); o.nebel = ComputeFogFactor(o.p.z); return o;
            }
            float4 frag(V i) : SV_Target
            {
                float h = _Schicht; clip(i.ruh.w - .003); float3 r = i.ruh.xyz / _Zelle, rn = normalize(i.rn), s = weich(r * .23 + 7); // s: Strähne
                float3 q = r + (s - .5) * 5 * h * h, z = floor(q), a = h33(z + 41), d = q - z - lerp(.32, .68, a); d -= rn * dot(d, rn); float lang = lerp(.55, 1, a.y) * lerp(.55, 1.05, smoothstep(.25, .7, s.y)); float rest = 1 - h / lang; clip(rest); clip(.66 * sqrt(rest) - length(d));
                float3 n = normalize(i.n), v = GetWorldSpaceNormalizeViewDir(i.w), t = normalize(i.haar); n = normalize(n + (s - .5) * .55); float tief = lerp(.30, 1.12, saturate(h * 1.15)); float3 f = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.u).rgb * _BaseColor.rgb * lerp(.72, 1.28, a.z); f = lerp(f, f * 1.25 + .012, h * h);
                Light l = GetMainLight(TransformWorldToShadowCoord(i.w)); float rand = pow(1 - saturate(dot(n, v)), 3) * h; float3 e = SampleSH(n) * (tief + rand * .7), g = 0;
                // Dicht an Feuern würde helles Fell sonst ausbrennen
                #define HAAR(L, C) { C /= 1 + max(C.r, max(C.g, C.b)) * .16; float w = saturate(dot(n, L.direction) * .72 + .28); w *= w; float th = dot(t, normalize(L.direction + v)); e += C * w * tief; g += C * (pow(sqrt(saturate(1 - th * th)), 28) * .10 * w + rand * pow(saturate(dot(-v, L.direction) * .5 + .5), 2) * .5) * h; }
                float3 c = l.color * l.shadowAttenuation; HAAR(l, c)
                #if defined(_ADDITIONAL_LIGHTS)
                InputData inputData = (InputData)0; inputData.positionWS = i.w; inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.p); uint zahl = GetAdditionalLightsCount();
                LIGHT_LOOP_BEGIN(zahl) Light b = GetAdditionalLight(lightIndex, i.w, half4(1, 1, 1, 1)); c = b.color * b.distanceAttenuation * b.shadowAttenuation; HAAR(b, c) LIGHT_LOOP_END
                #endif
                float3 aus = f * e + g * (f + .06) * 1.6 + SAMPLE_TEXTURE2D(_EmissionMap, sampler_EmissionMap, i.u).rgb * _EmissionColor.rgb * (1 - .55 * h); return float4(MixFog(aus, i.nebel), 1);
            }
            ENDHLSL
        }
    }
}
