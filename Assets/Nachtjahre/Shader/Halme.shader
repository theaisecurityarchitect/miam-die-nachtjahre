// Gras aus einzelnen Halmen. Die Farbe kommt aus der Bodenmischung, darum wächst es ohne sichtbare Kante aus dem Flur. Wind von Westen, um den Helden legt es sich um.
Shader "Nachtjahre/Halme"
{
    Properties { _GrasMap("Gras", 2D) = "white" {} _GrasTon("Grasfarbe", Color) = (1,1,1,1) _Spitze("Spitzen", Color) = (.42,.40,.16,1) _Durch("Gegenlicht", Range(0,3)) = 1 }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry+5" "RenderPipeline"="UniversalPipeline" } Cull Off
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
            CBUFFER_START(UnityPerMaterial) float4 _GrasTon, _Spitze; float _Durch; CBUFFER_END
            TEXTURE2D(_GrasMap); SAMPLER(sampler_GrasMap); float4 _HeldOrt;
            struct A { float3 p : POSITION; float3 n : NORMAL; float2 q : TEXCOORD0; }; // q.x Höhe im Halm 0..1, q.y Zufall
            struct V { float4 p : SV_POSITION; float3 w : TEXCOORD0; float3 n : TEXCOORD1; float3 c : TEXCOORD2; float2 q : TEXCOORD3; };
            V vert(A i)
            {
                V o; float3 w = TransformObjectToWorld(i.p); float t = _Time.y, k = i.q.x * i.q.x; float boe = sin(t * .9 + w.x * .31 + w.z * .23) * .5 + .5; float2 z = float2(.13, .06) * boe + float2(sin(t * 2.7 + w.x * 1.7 + i.q.y * 6), cos(t * 2.2 + w.z * 1.9 + i.q.y * 6)) * .035;
                float2 d = w.xz - _HeldOrt.xz; float a = length(d), weg = saturate(1 - a / .85) * saturate(1.2 - abs(w.y - _HeldOrt.y)); z += d / max(a, .05) * weg * .30; w.xz += z * k; w.y -= (dot(z, z) * 1.6 + weg * .10) * k;
                float2 u = w.xz * .42; float3 b = SAMPLE_TEXTURE2D_LOD(_GrasMap, sampler_GrasMap, u, 4).rgb * _GrasTon.rgb; o.c = lerp(b * .50, lerp(b * 1.8, _Spitze.rgb, i.q.y * .45), i.q.x); o.w = w; o.n = normalize(i.n + float3(z.x, 0, z.y) * 2); o.q = i.q; o.p = TransformWorldToHClip(w); return o;
            }
            float4 frag(V i) : SV_Target
            {
                float3 n = normalize(i.n), v = GetWorldSpaceNormalizeViewDir(i.w); Light l = GetMainLight(TransformWorldToShadowCoord(i.w)); float durch = pow(saturate(dot(-v, l.direction) * .5 + .5), 3) * _Durch * i.q.x;
                float3 e = SampleSH(n) * lerp(.55, 1.1, i.q.x) + l.color * l.shadowAttenuation * (saturate(dot(n, l.direction)) + durch);
                #if defined(_ADDITIONAL_LIGHTS)
                InputData inputData = (InputData)0; inputData.positionWS = i.w; inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.p); uint zahl = GetAdditionalLightsCount();
                LIGHT_LOOP_BEGIN(zahl) Light a = GetAdditionalLight(lightIndex, i.w, half4(1, 1, 1, 1)); e += a.color * (a.distanceAttenuation * a.shadowAttenuation * (saturate(dot(n, a.direction)) * .8 + .2 * i.q.x)); LIGHT_LOOP_END
                #endif
                return float4(MixFog(i.c * e, ComputeFogFactor(TransformWorldToHClip(i.w).z)), 1);
            }
            ENDHLSL
        }
    }
}
