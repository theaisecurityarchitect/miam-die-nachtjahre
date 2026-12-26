// Zauberformen je Element (siehe WirkungFormen.hlsl). _Art: 0 Boden, 1 Front, 2 Schlag, 3 Ansatz, 4 Säule, 5 Schnitt, 6 Hülle
// Liegt in einem Resources-Ordner, damit der Build ihn ohne Verweis mitnimmt. Geladen von WirkenPracht.cs.
Shader "Nachtjahre/WirkungKraft"
{
    Properties { [HDR] _Farbe("Farbe", Color) = (1,1,1,1) _Art("Art", Float) = 0 _Stoff("Stoff", Float) = 0 _Lauf("Lauf", Range(0,1)) = 0 _Winkel("Winkel", Float) = 2 _Saat("Saat", Float) = 0 _Kraft("Kraft", Float) = 1 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent+12" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Blend One OneMinusSrcAlpha ZWrite Off Cull Off Offset -2,-2
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "../WirkungFormen.hlsl"
            CBUFFER_START(UnityPerMaterial) float4 _Farbe; float _Art, _Stoff, _Lauf, _Winkel, _Saat, _Kraft; CBUFFER_END
            struct A { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; };
            struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; float3 n : TEXCOORD1; float3 w : TEXCOORD2; float3 o : TEXCOORD3; };
            V vert(A i) { V o; o.w = TransformObjectToWorld(i.p.xyz); o.p = TransformWorldToHClip(o.w); o.uv = i.uv * 2 - 1; o.n = TransformObjectToWorldNormal(i.n); o.o = i.p.xyz; return o; }
            float4 frag(V i) : SV_Target
            {
                int art = (int)(_Art + .5), s = (int)(_Stoff + .5); float l = saturate(_Lauf), z = fmod(_Time.y, 600.0); float3 f = _Farbe.rgb; float4 c = float4(0, 0, 0, 0); float weich = 1;
                if (art == 0) c = Boden(s, i.uv, l, _Saat, f, z); else if (art == 1) c = Front(s, i.uv, l, _Saat, f, z); else if (art == 2) c = Schlag(s, i.uv, l, _Saat, f, z); else if (art == 3) c = Ansatz(s, i.uv, l, _Saat, f, z);
                else if (art == 4) c = Saeule(s, float2(i.uv.x, i.uv.y * .5 + .5), l, _Saat, f, z); else if (art == 5) c = Schnitt(s, i.uv, l, _Saat, f, _Winkel, z);
                else { float3 n = normalize(i.n), v = normalize(GetWorldSpaceViewDir(i.w)); float rand = 1 - abs(dot(n, v)); float3 k = normalize(i.o); c = Huelle(s, float2(atan2(k.x, k.z) / 3.14159, k.y), rand, l, _Saat, f, z) * pow(1 - l, 1.2); }
                if (art == 2 || art == 4 || art == 6) { float tief = LinearEyeDepth(SampleSceneDepth(GetNormalizedScreenSpaceUV(i.p)), _ZBufferParams), d = tief - i.p.w; weich = saturate(d * (art == 6 ? 4.0 : 1.6) + .1); if (art == 6) c.rgb += f * saturate(1 - abs(d) * 3.5) * pow(1 - l, 1.2) * .9; }
                c *= weich; return float4(clamp(c.rgb * _Kraft, 0, 40), saturate(c.a));
            }
            ENDHLSL
        }
    }
}
