// Knöcheltiefes, stilles Wasser in der Halle der Spiegel. Durchsichtig genug, dass man die Kristallplatten darunter sieht; Lampen und Klinge liegen als zitternde Lichtpunkte darauf, ein feines Lichtnetz wandert langsam mit.
Shader "Nachtjahre/Spiegelsee"
{
    Properties { _Tief("Farbe", Color) = (.02,.05,.10,.42) _Schein("Kühler Schein", Color) = (.40,.66,1,1) _Netz("Lichtnetz", Range(0,2)) = .6 _Punkt("Lichtpunkte", Range(0,4)) = 1 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent-100" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend One OneMinusSrcAlpha ZWrite Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            CBUFFER_START(UnityPerMaterial) float4 _Tief, _Schein; float _Netz, _Punkt; CBUFFER_END
            struct V { float4 p : SV_POSITION; float3 w : TEXCOORD0; float fog : TEXCOORD1; };
            V vert(float4 p : POSITION) { V o; o.w = TransformObjectToWorld(p.xyz); o.p = TransformWorldToHClip(o.w); o.fog = ComputeFogFactor(o.p.z); return o; }
            // Fünf lange Wellen, deren Verhältnisse nie aufgehen: billig, ohne Kachel, Steigung gleich mitgerechnet
            float2 steigung(float2 p, float t)
            {
                p += .35 * sin(p.yx * .73 + t * .21); float2 g = 0;
                g += float2(.83, .56) * cos(dot(p, float2(.83, .56)) * 1.9 + t * .55); g += float2(-.42, .91) * cos(dot(p, float2(-.42, .91)) * 2.7 - t * .70) * .8; g += float2(.97, -.23) * cos(dot(p, float2(.97, -.23)) * 4.3 + t * .95) * .55;
                g += float2(.31, .95) * cos(dot(p, float2(.31, .95)) * 7.1 - t * 1.3) * .35; g += float2(-.77, -.64) * cos(dot(p, float2(-.77, -.64)) * 11.3 + t * 1.9) * .22; return g;
            }
            float netz(float2 p, float t) { float2 q = p * 1.15; float a = 0; for (int k = 0; k < 3; k++) { q = float2(.80 * q.x - .60 * q.y, .60 * q.x + .80 * q.y) * 1.31; q += .55 * sin(q.yx * 1.1 + t * (.24 + k * .09)); a += abs(sin(q.x) + sin(q.y)); } a = saturate(1 - a * .62); return a * a; }
            float4 frag(V i) : SV_Target
            {
                float t = _Time.y; float2 g = steigung(i.w.xz, t); float3 nn = normalize(float3(-g.x * .020, 1, -g.y * .020)), nk = normalize(float3(-g.x * .055, 1, -g.y * .055)); float3 v = GetWorldSpaceNormalizeViewDir(i.w); float fr = .03 + .97 * pow(1 - saturate(dot(nn, v)), 5);
                Light m = GetMainLight(); float3 licht = SampleSH(float3(0, 1, 0)) + m.color * saturate(m.direction.y) * .5, punkt = 0; float hl = pow(saturate(dot(nk, normalize(m.direction + v))), 500); punkt += m.color * hl * 2;
                #if defined(_ADDITIONAL_LIGHTS)
                InputData inputData = (InputData)0; inputData.positionWS = i.w; inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.p); uint zahl = GetAdditionalLightsCount();
                LIGHT_LOOP_BEGIN(zahl)
                    Light l = GetAdditionalPerObjectLight(lightIndex, i.w); float hell = dot(l.color, float3(.3, .5, .2)); float3 c = lerp(l.color, hell * _Schein.rgb * 1.25, .45) * l.distanceAttenuation; float3 h = normalize(l.direction + v);
                    licht += c * saturate(l.direction.y) * .5; float d = saturate(dot(nk, h)); punkt += l.color * l.distanceAttenuation * (pow(d, 3200) * 2.4 + pow(saturate(dot(nn, h)), 90) * .06);
                LIGHT_LOOP_END
                #endif
                float hl2 = min(dot(licht, .3333), 1.2); float3 o = _Tief.rgb * licht * _Tief.a + _Schein.rgb * hl2 * netz(i.w.xz, t) * _Netz * .16 + GlossyEnvironmentReflection(reflect(-v, nn), .15, 1) * saturate(fr + .10 + g.x * .03) + min(punkt * _Punkt, 4);
                float f = ComputeFogIntensity(i.fog); return float4(o * f, _Tief.a * f);
            }
            ENDHLSL
        }
    }
}
