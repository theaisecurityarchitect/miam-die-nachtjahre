// Schweif hinter Geschossen: heller Kern, weicher Rand, ausgefranste Fäden, die zum Ende hin zerfallen. Farbe und Deckung kommen aus dem TrailRenderer.
Shader "Nachtjahre/Spur"
{
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent+20" "RenderPipeline"="UniversalPipeline" } Blend SrcAlpha One Cull Off ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct A { float3 p : POSITION; float4 c : COLOR; float2 u : TEXCOORD0; }; struct V { float4 p : SV_POSITION; float4 c : COLOR; float2 u : TEXCOORD0; };
            float h2(float2 p) { p = frac(p * float2(.1031, .1030)); p += dot(p, p.yx + 33.33); return frac((p.x + p.y) * p.x * 7.3); }
            float n2(float2 p) { float2 i = floor(p), f = p - i; f = f * f * (3 - 2 * f); return lerp(lerp(h2(i), h2(i + float2(1, 0)), f.x), lerp(h2(i + float2(0, 1)), h2(i + 1), f.x), f.y); }
            V vert(A i) { V o; o.p = TransformObjectToHClip(i.p); o.c = i.c; o.u = i.u; return o; }
            float4 frag(V i) : SV_Target
            {
                float l = saturate(i.u.x), q = abs(i.u.y * 2 - 1), t = _Time.y; float n = n2(float2(l * 7 + t * 9, i.u.y * 5)) * .6 + n2(float2(l * 17 + t * 15, i.u.y * 11)) * .4;
                float rand = saturate(1 - q), kern = pow(rand, 5) * (1 - l) * (1 - l), faden = smoothstep(l * .75, l * .75 + .35, n) * smoothstep(0, .55, rand); return float4(i.c.rgb * (faden * .9 + kern * 1.6) + kern * .5, saturate((faden * .55 + kern) * i.c.a * (1 - l)));
            }
            ENDHLSL
        }
    }
}
