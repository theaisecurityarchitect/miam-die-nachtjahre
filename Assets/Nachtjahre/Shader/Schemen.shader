// Nebelgestalten: dunkler Leib, leuchtender Rand, unten lösen sie sich in Nebel auf. Deckend mit Lochmuster, damit Tiefe und Kantenglättung stimmen.
Shader "Nachtjahre/Schemen"
{
    Properties { _BaseMap("Farbe", 2D) = "gray" {} _BaseColor("Ton", Color) = (1,1,1,1) _Schein("Schein", Color) = (.30,.62,1,1) _Kraft("Kraft", Float) = 1.5 _Hoehe("Nebelhöhe", Float) = .95 }
    SubShader
    {
        Tags { "RenderType"="TransparentCutout" "Queue"="AlphaTest" "RenderPipeline"="UniversalPipeline" }
        Cull Off
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial) float4 _BaseMap_ST, _BaseColor, _Schein; float _Kraft, _Hoehe; CBUFFER_END
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        struct A { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; };
        struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; float3 w : TEXCOORD1; float3 n : TEXCOORD2; float fog : TEXCOORD3; };
        V vert(A i) { V o; o.w = TransformObjectToWorld(i.p.xyz); o.p = TransformWorldToHClip(o.w); o.uv = i.uv; o.n = TransformObjectToWorldNormal(i.n); o.fog = ComputeFogFactor(o.p.z); return o; }
        float h(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
        float n(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1,0)), f.x), lerp(h(i + float2(0,1)), h(i + 1), f.x), f.y); }
        float fetzen(float3 w) { return n(float2(w.x + w.z, w.y * 1.4 - _Time.y * .9) * 3.2) * .65 + n(float2(w.x - w.z, w.y - _Time.y * 1.4) * 8) * .35; }
        void loch(V i) { float d = saturate(i.w.y / _Hoehe) * 1.25 + (fetzen(i.w) - .5) * .9; float3 v = normalize(GetWorldSpaceViewDir(i.w)); float mitte = abs(dot(normalize(i.n), v)); clip(d - .26 - mitte * .42 * (1.15 - i.w.y * .34) - (h(floor(i.p.xy) + frac(_Time.y) * 7) - .3) * .55); }
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            float4 frag(V i, bool vorn : SV_IsFrontFace) : SV_Target
            {
                loch(i); float3 t = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb; float g = dot(t, float3(.3, .6, .1)); float3 v = normalize(GetWorldSpaceViewDir(i.w)), nn = normalize(i.n) * (vorn ? 1 : -1); float rand = pow(1 - saturate(dot(nn, v)), 2.2); float oben = saturate(i.w.y / 1.9);
                float3 c = lerp(g.xxx, t, .5) * lerp(_Schein.rgb, 1, .35) * (.16 + .55 * oben * oben) + _Schein.rgb * _Kraft * rand * (.25 + .9 * fetzen(i.w)); c *= _BaseColor.rgb; return float4(MixFog(c, i.fog), 1);
            }
            ENDHLSL
        }
        Pass { Tags { "LightMode"="DepthOnly" } ColorMask R HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            float4 frag(V i) : SV_Target { loch(i); return 0; }
            ENDHLSL }
    }
}
