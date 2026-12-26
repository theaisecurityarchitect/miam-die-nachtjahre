// Nachtmeer um die Küste: dunkles Wasser, Sternenglanz, Schaumlinien. Weit draußen verschluckt es der Nebel.
Shader "Nachtjahre/Meer"
{
    Properties { _Tief("Tiefe", Color) = (.006,.014,.022,1) _Schaum("Schaum", Color) = (.30,.40,.46,1) _Glanz("Glanz", Color) = (.35,.55,.75,1) _Mond("Mondlicht", Range(0,1)) = 0 }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry" "RenderPipeline"="UniversalPipeline" }
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial) float4 _Tief, _Schaum, _Glanz; float _Mond; CBUFFER_END
        struct A { float4 p : POSITION; };
        struct V { float4 p : SV_POSITION; float3 w : TEXCOORD0; float fog : TEXCOORD1; };
        V vert(A i) { V o; o.w = TransformObjectToWorld(i.p.xyz); o.p = TransformWorldToHClip(o.w); o.fog = ComputeFogFactor(o.p.z); return o; }
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            float h(float2 p) { p = frac(p * float2(.1031, .1030)); p += dot(p, p.yx + 33.33); return frac((p.x + p.y) * p.x * 7.13); }
            float n(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1,0)), f.x), lerp(h(i + float2(0,1)), h(i + 1), f.x), f.y); }
            float hoehe(float2 p) { float t = _Time.y; return n(p * .22 + float2(t * .10, t * .16)) * .6 + n(p * .55 + float2(-t * .22, t * .15)) * .28 + n(p * 1.6 + float2(t * .5, -t * .35)) * .12; }
            float4 frag(V i) : SV_Target
            {
                float2 p = i.w.xz; float e = .12, a = hoehe(p); float3 nn = normalize(float3((a - hoehe(p + float2(e, 0))) / e * .8, 1, (a - hoehe(p + float2(0, e))) / e * .8));
                float3 v = normalize(GetWorldSpaceViewDir(i.w)); float fr = pow(1 - saturate(dot(nn, v)), 4); float3 l = normalize(float3(-.35, .75, .55)); float sp = pow(saturate(dot(nn, normalize(l + v))), 90);
                float s = n(p * .9 + _Time.y * float2(.25, .18)) * n(p * 2.7 - _Time.y * .3); float kamm = smoothstep(.62, .80, a + s * .22); float netz = smoothstep(.36, .62, s) * smoothstep(.45, .7, a);
                float3 c = _Tief.rgb * (1 + a) + _Glanz.rgb * (fr * .10 + sp * lerp(.35, 2.6, _Mond)) + _Schaum.rgb * (kamm * .30 + netz * .22) * lerp(1, 1.9, _Mond);
                return float4(MixFog(c, i.fog), 1);
            }
            ENDHLSL
        }
        Pass { Tags { "LightMode"="DepthOnly" } ColorMask R HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            float4 frag(V i) : SV_Target { return 0; }
            ENDHLSL }
    }
}
