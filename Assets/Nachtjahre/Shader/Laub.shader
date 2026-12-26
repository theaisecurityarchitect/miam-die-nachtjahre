// Laub, Farn, Gras und Schilf: beidseitig, bewegt sich im Wind, die tiefe Sonne scheint durch die Blätter.
Shader "Nachtjahre/Laub"
{
    Properties { _Farbe("Farbe", Color) = (.2,.3,.08,1) _Zweit("Zweite Farbe", Color) = (.5,.4,.1,1) _Durch("Gegenlicht", Range(0,3)) = 1.4 _Wind("Wind", Range(0,1)) = .35 }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry" "RenderPipeline"="UniversalPipeline" } Cull Off
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial) float4 _Farbe, _Zweit; float _Durch, _Wind; CBUFFER_END
        float3 Weht(float3 w) { float t = _Time.y, k = saturate(w.y * .55) * _Wind; float b = sin(t * 1.1 + w.x * .22 + w.z * .17) * .6 + .4; float2 z = float2(sin(t * 2.3 + w.x * 1.3 + w.z * .7), cos(t * 1.9 + w.z * 1.4 + w.x * .5)) * .10 + float2(.16, .09) * b; w.xz += z * k; w.y += sin(t * 3.7 + w.x * 4 + w.z * 5) * .018 * k; return w; }
        float4 _HeldOrt; float _Bildnr;
        // Laub zwischen Kamera und Held löst sich in ein Punktraster auf, damit man immer sieht, wo man steht.
        void Lichte(float3 w, float2 pix) { float3 k = _WorldSpaceCameraPos, a = _HeldOrt.xyz + float3(0, 1, 0) - k; float l = max(length(a), .1), t = dot(w - k, a / l); float ab = length(w - k - a / l * t); float s = saturate((3.6 - ab) * .8) * saturate((l - 1.2 - t) * .8) * _HeldOrt.w; s = max(s, saturate((6.5 - t) * .5)); clip(InterleavedGradientNoise(pix, _Bildnr) - s * .94); }
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            struct A { float4 p : POSITION; float3 n : NORMAL; };
            struct V { float4 p : SV_POSITION; float3 w : TEXCOORD0; float3 n : TEXCOORD1; float fog : TEXCOORD2; float2 q : TEXCOORD3; };
            V vert(A i) { V o; float3 r = TransformObjectToWorld(i.p.xyz); o.w = Weht(r); o.p = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(i.n); o.fog = ComputeFogFactor(o.p.z); o.q = float2(sin(r.x * .9 + r.z * 1.3) * .28 + sin(r.x * 31 + r.z * 27 + r.y * 23) * .22 + .5, saturate(r.y * 1.6 + .35)); return o; }
            float4 frag(V i, bool vorn : SV_IsFrontFace) : SV_Target
            {
                Lichte(i.w, i.p.xy); float3 n0 = normalize(i.n) * (vorn ? 1 : -1), n = normalize(lerp(n0, float3(0, 1, 0), .55)), v = GetWorldSpaceNormalizeViewDir(i.w); float3 c = lerp(_Farbe.rgb, _Zweit.rgb, i.q.x * .55) * lerp(.62, 1.1, i.q.y);
                Light l = GetMainLight(TransformWorldToShadowCoord(i.w)); float3 e = SampleSH(n) + l.color * l.shadowAttenuation * (saturate(dot(n, l.direction)) * 1.0 + pow(saturate(dot(-v, l.direction) * .5 + .5), 3) * _Durch * .5 + saturate(-dot(n0, l.direction)) * _Durch * .22);
                #if defined(_ADDITIONAL_LIGHTS)
                InputData inputData = (InputData)0; inputData.positionWS = i.w; inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.p); uint zahl = GetAdditionalLightsCount();
                LIGHT_LOOP_BEGIN(zahl) Light a = GetAdditionalLight(lightIndex, i.w); e += a.color * a.distanceAttenuation * (saturate(dot(n, a.direction)) * .8 + .2); LIGHT_LOOP_END
                #endif
                return float4(MixFog(c * e, i.fog), 1);
            }
            ENDHLSL
        }
        Pass { Tags { "LightMode"="ShadowCaster" } ColorMask 0 HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection, _LightPosition;
            float4 vert(float4 p : POSITION, float3 n : NORMAL) : SV_POSITION { float3 w = Weht(TransformObjectToWorld(p.xyz));
                #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                float3 l = normalize(_LightPosition - w);
                #else
                float3 l = _LightDirection;
                #endif
                return ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(w, l, l))); }
            float4 frag() : SV_Target { return 0; }
            ENDHLSL }
        Pass { Tags { "LightMode"="DepthOnly" } ColorMask R HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            struct V { float4 p : SV_POSITION; float3 w : TEXCOORD0; };
            V vert(float4 p : POSITION) { V o; o.w = Weht(TransformObjectToWorld(p.xyz)); o.p = TransformWorldToHClip(o.w); return o; }
            float4 frag(V i) : SV_Target { Lichte(i.w, i.p.xy); return 0; }
            ENDHLSL }
        Pass { Tags { "LightMode"="DepthNormals" } HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            struct V { float4 p : SV_POSITION; float3 n : TEXCOORD0; float3 w : TEXCOORD1; };
            V vert(float4 p : POSITION, float3 n : NORMAL) { V o; o.w = Weht(TransformObjectToWorld(p.xyz)); o.p = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(n); return o; }
            float4 frag(V i) : SV_Target { Lichte(i.w, i.p.xy); return float4(normalize(i.n), 0); }
            ENDHLSL }
    }
}
