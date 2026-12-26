// Talboden: Gras, laubige Erde und Flusskies, nach Weltkoordinaten weich gemischt, damit keine Kachel zu sehen ist. _Nass macht daraus die Furt.
Shader "Nachtjahre/Flur"
{
    Properties
    {
        _GrasMap("Gras", 2D) = "white" {} _GrasN("Gras Normal", 2D) = "bump" {} _ErdeMap("Erde", 2D) = "white" {} _ErdeN("Erde Normal", 2D) = "bump" {} _KiesMap("Kies", 2D) = "white" {} _KiesN("Kies Normal", 2D) = "bump" {}
        _GrasTon("Grasfarbe", Color) = (1,1,1,1) _ErdeTon("Erdfarbe", Color) = (1,1,1,1) _KiesTon("Kiesfarbe", Color) = (1,1,1,1) _Kies("Kiesanteil", Range(0,1)) = .3 _Nass("Nässe", Range(0,1)) = 0
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry" "RenderPipeline"="UniversalPipeline" }
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial) float4 _GrasTon, _ErdeTon, _KiesTon; float _Kies, _Nass; CBUFFER_END
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            TEXTURE2D(_GrasMap); TEXTURE2D(_GrasN); TEXTURE2D(_ErdeMap); TEXTURE2D(_ErdeN); TEXTURE2D(_KiesMap); TEXTURE2D(_KiesN); SAMPLER(sampler_GrasMap);
            struct A { float4 p : POSITION; float3 n : NORMAL; };
            struct V { float4 p : SV_POSITION; float3 w : TEXCOORD0; float3 n : TEXCOORD1; float fog : TEXCOORD2; };
            V vert(A i) { V o; o.w = TransformObjectToWorld(i.p.xyz); o.p = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(i.n); o.fog = ComputeFogFactor(o.p.z); return o; }
            float h(float2 p) { p = frac(p * float2(.1031, .1030)); p += dot(p, p.yx + 33.33); return frac((p.x + p.y) * p.x * 7.13); }
            float n(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1,0)), f.x), lerp(h(i + float2(0,1)), h(i + 1), f.x), f.y); }
            #define TEX(t, u) SAMPLE_TEXTURE2D(t, sampler_GrasMap, u)
            float4 frag(V i) : SV_Target
            {
                float2 p = i.w.xz, u = p * .42, u2 = float2(p.y, -p.x) * .19 + 3.1; float gross = n(p * .16) * .65 + n(p * .47 + 9) * .35, fein = n(p * 2.3);
                float3 g = lerp(TEX(_GrasMap, u).rgb, TEX(_GrasMap, u2).rgb, .4) * _GrasTon.rgb * lerp(.72, 1.18, n(p * .31 + 20)); float3 e = TEX(_ErdeMap, u * .9).rgb * _ErdeTon.rgb; float3 k = TEX(_KiesMap, u * .95).rgb * _KiesTon.rgb;
                float hg = dot(g, 1), he = dot(e, 1), hk = dot(k, .8);
                float we = smoothstep(-.12, .16, gross - .53 + (he - hg) * .14 + (fein - .5) * .10), wk = smoothstep(-.06, .08, (1 - gross) - (1 - _Kies * .62) + .10 + (hk - .8) * .10 + (fein - .5) * .12);
                float3 c = lerp(lerp(g, e, we), k, wk); float3 tn = lerp(lerp(UnpackNormal(TEX(_GrasN, u)), UnpackNormal(TEX(_ErdeN, u * .9)), we), UnpackNormal(TEX(_KiesN, u * .95)), wk);
                float nass = saturate(_Nass + smoothstep(.62, .3, gross) * .15); c *= lerp(1, .58, nass); float3 nn = normalize(normalize(i.n) + float3(tn.x, 0, tn.y) * lerp(1.1, .7, nass));
                InputData d = (InputData)0; d.positionWS = i.w; d.positionCS = i.p; d.normalWS = nn; d.viewDirectionWS = GetWorldSpaceNormalizeViewDir(i.w); d.shadowCoord = TransformWorldToShadowCoord(i.w); d.fogCoord = i.fog; d.bakedGI = SampleSH(nn); d.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.p); d.shadowMask = 1;
                SurfaceData s = (SurfaceData)0; s.albedo = c; s.smoothness = lerp(.12, .30, wk) + nass * .5; s.occlusion = lerp(.72, 1, saturate(dot(c, 2.2))); s.alpha = 1; s.normalTS = float3(0, 0, 1);
                float4 f = UniversalFragmentPBR(d, s); return float4(MixFog(f.rgb, i.fog), 1);
            }
            ENDHLSL
        }
        Pass { Tags { "LightMode"="DepthOnly" } ColorMask R HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            float4 vert(float4 p : POSITION) : SV_POSITION { return TransformObjectToHClip(p.xyz); }
            float4 frag() : SV_Target { return 0; }
            ENDHLSL }
        Pass { Tags { "LightMode"="DepthNormals" } HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            struct V { float4 p : SV_POSITION; float3 n : TEXCOORD0; };
            V vert(float4 p : POSITION, float3 n : NORMAL) { V o; o.p = TransformObjectToHClip(p.xyz); o.n = TransformObjectToWorldNormal(n); return o; }
            float4 frag(V i) : SV_Target { return float4(normalize(i.n), 0); }
            ENDHLSL }
    }
}
