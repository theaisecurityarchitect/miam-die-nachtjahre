// Himmel der Langen Nacht: Sterne, ein helles Band, kein Mond. Steht als große Fläche hinter der Kulisse.
Shader "Nachtjahre/Sterne"
{
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry+10" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct A { float4 p : POSITION; float2 uv : TEXCOORD0; };
            struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; };
            V vert(A i) { V o; o.p = TransformObjectToHClip(i.p.xyz); o.uv = i.uv; return o; }
            float2 h2(float2 p) { return frac(sin(float2(dot(p, float2(127.1, 311.7)), dot(p, float2(269.5, 183.3)))) * 43758.5453); }
            float n(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h2(i).x, h2(i + float2(1,0)).x, f.x), lerp(h2(i + float2(0,1)).x, h2(i + 1).x, f.x), f.y); }
            float3 lage(float2 u, float dichte, float gross, float hell) { float2 z = floor(u * dichte), f = frac(u * dichte) - .5; float2 r = h2(z); float d = length(f - (r - .5) * .7); float s = pow(r.y, 14) * hell; float fl = .75 + .25 * sin(_Time.y * (1 + r.x * 3) + r.x * 40); return lerp(float3(.65, .80, 1), float3(1, .90, .75), r.x * r.x) * s * fl * smoothstep(gross, 0, d); }
            float4 frag(V i) : SV_Target
            {
                float2 u = i.uv * float2(3.2, 1); float band = exp(-pow((u.y - .32 - u.x * .16) * 5.5, 2)); float wolke = n(u * 7) * .5 + n(u * 17) * .3 + n(u * 40) * .2;
                float3 c = lerp(float3(.020, .038, .056), float3(.004, .008, .018), saturate(i.uv.y * 1.5)); c += float3(.030, .050, .085) * band * wolke * wolke * 2.4;
                c += lage(u, 34, .10, 2.6) + lage(u + 7, 70, .13, 1.3 + band) + lage(u + 3, 130, .18, .5 + band * .8); c *= lerp(.4, 1, smoothstep(.02, .22, i.uv.y)); return float4(c, 1);
            }
            ENDHLSL
        }
    }
}
