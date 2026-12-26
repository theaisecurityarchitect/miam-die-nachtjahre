// Flaches Wasser über dem Talboden: Bach und Furt. Trägt sein eigenes Bett aus Kies, fließt entlang _Band.zw, Schaum an Ufern und Füßen, Sonne glitzert darauf.
Shader "Nachtjahre/Furt"
{
    Properties { _Tief("Farbe", Color) = (.05,.12,.12,1) _Himmel("Himmel", Color) = (.5,.55,.6,1) _Schaum("Schaum", Color) = (.8,.86,.88,1) _Band("Mitte und Richtung", Vector) = (0,0,1,0) _Breite("Halbe Breite", Float) = 7 _Halb("Halbe Länge", Float) = 50 _KiesMap("Flussbett", 2D) = "gray" {} }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent-100" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend SrcAlpha OneMinusSrcAlpha ZWrite Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            CBUFFER_START(UnityPerMaterial) float4 _Tief, _Himmel, _Schaum, _Band; float _Breite, _Halb; CBUFFER_END
            TEXTURE2D(_KiesMap); SAMPLER(sampler_KiesMap); struct V { float4 p : SV_POSITION; float3 w : TEXCOORD0; float fog : TEXCOORD1; };
            V vert(float4 p : POSITION) { V o; o.w = TransformObjectToWorld(p.xyz); o.p = TransformWorldToHClip(o.w); o.fog = ComputeFogFactor(o.p.z); return o; }
            float h(float2 p) { p = frac(p * float2(.1031, .1030)); p += dot(p, p.yx + 33.33); return frac((p.x + p.y) * p.x * 7.13); }
            float n(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h(i), h(i + float2(1,0)), f.x), lerp(h(i + float2(0,1)), h(i + 1), f.x), f.y); }
            float hoehe(float2 q) { float t = _Time.y; return n(q * float2(1.5, .55) - float2(0, t * 1.0)) * .5 + n(q * float2(3.1, 1.3) + float2(t * .15, -t * 1.7)) * .32 + n(q * float2(6.5, 3.4) - float2(t * .3, t * 2.4)) * .18; }
            float4 frag(V i) : SV_Target
            {
                float2 d = _Band.zw, r = i.w.xz - _Band.xy, q = float2(dot(r, float2(d.y, -d.x)), dot(r, d)); float ufer = min(_Breite - abs(q.x), (_Halb - 1.2 - abs(q.y)) * 1.0) + (n(i.w.xz * .45) - .5) * 1.8 + (n(i.w.xz * 1.9) - .5) * .5; clip(ufer);
                float e = .05, a = hoehe(q); float2 g = float2(a - hoehe(q + float2(e, 0)), a - hoehe(q + float2(0, e))) / e; float3 nn = normalize(float3(d.y * g.x + d.x * g.y, 5.5, -d.x * g.x + d.y * g.y));
                float3 v = GetWorldSpaceNormalizeViewDir(i.w); Light l = GetMainLight(TransformWorldToShadowCoord(i.w)); float3 sonne = l.color * l.shadowAttenuation, licht = SampleSH(float3(0, 1, 0)); float fr = .03 + .97 * pow(1 - saturate(dot(nn, v)), 5);
                // Bett: scheinbar tiefer, je weiter vom Ufer, gebrochen durch die Wellen, von Lichtnetzen überlaufen
                float t = saturate(ufer / 3.2); t = t * t * (3 - 2 * t) * .75; float2 bett = i.w.xz - v.xz / max(v.y, .3) * t + nn.xz * (.10 + t * .5); float3 kies = SAMPLE_TEXTURE2D(_KiesMap, sampler_KiesMap, bett * .55).rgb * lerp(.55, .85, n(bett * .35 + 11));
                float n1 = n(bett * 2.1 + _Time.y * .55), n2 = n(bett * 2.7 - _Time.y * .45 + 7); float netz = pow(saturate(1 - abs(n1 + n2 - 1) * 2.6), 4); float3 durch = exp(-t * float3(3.4, 1.7, 1.5)); float3 c = kies * (licht * .8 + sonne * (.45 + netz * .9)) * durch + _Tief.rgb * (licht * 1.2 + sonne * .28) * (1 - durch);
                float3 spiegel = GlossyEnvironmentReflection(reflect(-v, nn), .12, 1); c = lerp(c, spiegel, saturate(fr * 1.8 + .16)); float3 fein = normalize(nn + float3(n(i.w.xz * 9 + _Time.y * 2) - .5, 0, n(i.w.xz * 9 - _Time.y * 1.7 + 30) - .5) * .35); c += sonne * pow(saturate(dot(fein, normalize(l.direction + v))), 420) * 9;
                // Schaum nur dort, wo Wasser an etwas stößt: zerrissener Saum am Ufer, Ring um Füße, einzelne Kämme
                float2 uv = GetNormalizedScreenSpaceUV(i.p); float dick = LinearEyeDepth(SampleSceneDepth(uv), _ZBufferParams) - LinearEyeDepth(i.p.z, _ZBufferParams), soll = .14 / max(v.y, .3); float locker = n(i.w.xz * 5.5 + _Time.y * .3) * .6 + n(i.w.xz * 13 - _Time.y * .5) * .4;
                float saum = smoothstep(.26, .02, ufer + (a - .5) * .5) * smoothstep(.38, .66, locker), fuss = smoothstep(.10, 0, dick + (a - .5) * .05), kamm = smoothstep(.70, .86, n(q * float2(1.6, .45) - float2(0, _Time.y * 1.1))) * smoothstep(.52, .70, locker); float s = saturate(saum * .5 + fuss * .6 + kamm * .35 * t);
                c = lerp(c, _Schaum.rgb * (licht * .9 + sonne * .45), s); float al = smoothstep(0, .16, ufer) * lerp(.25, 1, saturate(dick / (soll * .85))); return float4(MixFog(c, i.fog), saturate(al + s * .3));
            }
            ENDHLSL
        }
    }
}
