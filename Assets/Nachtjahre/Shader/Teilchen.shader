// Teilchen ohne Texturen: Flammenzungen, Funken, Rauch. _Rauch 0 = leuchtend, 1 = deckend
Shader "Nachtjahre/Teilchen"
{
    Properties { _Rauch("Rauch", Float) = 0 _Staerke("Stärke", Float) = 2 _Ruppig("Ausgefranst", Float) = .6 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent+20" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Blend One OneMinusSrcAlpha ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            CBUFFER_START(UnityPerMaterial) float _Rauch, _Staerke, _Ruppig; CBUFFER_END
            struct A { float4 p : POSITION; float4 c : COLOR; float2 uv : TEXCOORD0; };
            struct V { float4 p : SV_POSITION; float4 c : COLOR; float2 uv : TEXCOORD0; float3 w : TEXCOORD1; };
            V vert(A i) { V o; o.w = TransformObjectToWorld(i.p.xyz); o.p = TransformWorldToHClip(o.w); o.c = i.c; o.uv = i.uv * 2 - 1; return o; }
            float h(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
            float n(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1,0)), f.x), lerp(h(i + float2(0,1)), h(i + 1), f.x), f.y); }
            float4 frag(V i) : SV_Target
            {
                float r = length(i.uv); float q = n(i.w.xy * 7 + float2(i.w.z * 5, -_Time.y * 3)) * .65 + n(i.w.xz * 15 + _Time.y * 2) * .35;
                float a = saturate(1 - r); a = saturate(a * a * 1.6 - (q - .35) * _Ruppig * (1 - a)) ;
                float tief = LinearEyeDepth(SampleSceneDepth(GetNormalizedScreenSpaceUV(i.p)), _ZBufferParams); a *= saturate((tief - i.p.w) * 3 + .15);
                a *= i.c.a; return float4(i.c.rgb * a * lerp(_Staerke, 1, _Rauch), a * _Rauch);
            }
            ENDHLSL
        }
    }
}
