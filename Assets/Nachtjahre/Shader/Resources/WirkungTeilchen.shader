// Teilchen mit eigener Form je Element. _Form: 0 Flammenzunge, 1 Eissplitter, 2 Glanzstern, 3 Staubballen, 4 Faden, 5 Tropfen, 6 Blatt, 7 schwarze Flammenzunge
Shader "Nachtjahre/WirkungTeilchen"
{
    Properties { _Form("Form", Float) = 0 _Kraft("Kraft", Float) = 1.6 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent+21" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Blend One OneMinusSrcAlpha ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "../WirkungFormen.hlsl"
            CBUFFER_START(UnityPerMaterial) float _Form, _Kraft; CBUFFER_END
            // TEXCOORD0: uv, Alter 0..1, feste Zufallszahl (Reihenfolge der Ströme in WirkenPracht.cs)
            struct A { float4 p : POSITION; float4 c : COLOR; float4 t : TEXCOORD0; };
            struct V { float4 p : SV_POSITION; float4 c : COLOR; float4 t : TEXCOORD0; };
            V vert(A i) { V o; o.p = TransformObjectToHClip(i.p.xyz); o.c = i.c; o.t = float4(i.t.xy * 2 - 1, i.t.zw); return o; }
            float4 frag(V i) : SV_Target
            {
                float4 c = Teil((int)(_Form + .5), i.t.xy, saturate(i.t.z), i.t.w, i.c.rgb) * i.c.a; float tief = LinearEyeDepth(SampleSceneDepth(GetNormalizedScreenSpaceUV(i.p)), _ZBufferParams); c *= saturate((tief - i.p.w) * 3 + .15); return float4(clamp(c.rgb * _Kraft, 0, 40), saturate(c.a));
            }
            ENDHLSL
        }
    }
}
