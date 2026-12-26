// Ausrüstung am Körper: ein Stoff für alle Stücke. Ecken tragen Werkstoff, Randabstand, Verdeckung und Leuchtstärke (Kunst/blender/ruestung.py),
// die 16 Werkstoffe liegen als Bildfelder in _Farben, _Normalen, _Masken. Je Stück setzt Garderobe.cs Töne und Schein.
Shader "Nachtjahre/Pracht"
{
    Properties
    {
        [NoScaleOffset] _Farben("Farben", 2DArray) = "" {} [NoScaleOffset] _Normalen("Normalen", 2DArray) = "" {} [NoScaleOffset] _Masken("Masken", 2DArray) = "" {} [NoScaleOffset] _Ranke("Ranke", 2D) = "black" {}
        _BaseColor("Tönung", Color) = (1,1,1,1) _Haus("Hausfarbe", Vector) = (.05,.09,.25,1) _Zweit("Zweitstoff", Vector) = (.6,.6,.62,1) _Leder("Leder", Vector) = (.12,.07,.045,1) _Metall("Metall", Vector) = (.62,.66,.72,1) _Zier("Zier", Vector) = (.62,.47,.27,1) _Feder("Feder", Vector) = (.76,.76,.74,1)
        _Schein("Schein", Vector) = (.3,.6,1,1) _Glut("Glut", Float) = .6 _Puls("Puls", Range(0,1)) = 0 _Glanz("Glanz", Range(0,1)) = 1 _Zug("Zug", Vector) = (0,0,0,0)
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry" "RenderPipeline"="UniversalPipeline" } Cull Off
        HLSLINCLUDE
        #pragma target 3.5
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial) float4 _BaseColor, _Haus, _Zweit, _Leder, _Metall, _Zier, _Feder, _Schein, _Zug; float _Glut, _Puls, _Glanz; CBUFFER_END
        // Stoffe wehen: _Zug kommt aus der Bewegung der Figur, dazu ein leiser Wind
        float3 Weht(float3 w, float a) { float k = a * sqrt(a), t = _Time.y; w += _Zug.xyz * k; w.xz += float2(sin(t * 1.7 + w.x * 2.1 + w.y * 3.0), cos(t * 1.4 + w.z * 2.3 + w.y * 2.6)) * .018 * k * (1 + 2 * length(_Zug.xyz)); return w; }
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            TEXTURE2D_ARRAY(_Farben); SAMPLER(sampler_Farben); TEXTURE2D_ARRAY(_Normalen); TEXTURE2D_ARRAY(_Masken); TEXTURE2D(_Ranke); SAMPLER(sampler_Ranke);
            // Kacheln je Meter, wie KACHEL in ruestung.py (für den Saum zurück in Meter)
            static const float Kachel[16] = { 9, 6, 6, 4, 10, 6, 4, 9, 14, 1, 5, 1, 1, 1, 3.4, 1 };
            struct A { float4 p : POSITION; float3 n : NORMAL; float4 t : TANGENT; float2 uv : TEXCOORD0; float2 rand : TEXCOORD1; float4 c : COLOR; };
            struct V { float4 p : SV_POSITION; float3 w : TEXCOORD0; float3 n : TEXCOORD1; float4 t : TEXCOORD2; float4 uv : TEXCOORD3; float4 c : TEXCOORD4; float fog : TEXCOORD5; };
            V vert(A i) { V o; o.w = Weht(TransformObjectToWorld(i.p.xyz), i.c.a); o.p = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(i.n); o.t = float4(TransformObjectToWorldDir(i.t.xyz), i.t.w * GetOddNegativeScale()); o.uv = float4(i.uv, i.rand); o.c = i.c; o.fog = ComputeFogFactor(o.p.z); return o; }
            float4 frag(V i, bool vorn : SV_IsFrontFace) : SV_Target
            {
                int k = clamp((int)floor(i.uv.w), 0, 15); float2 uv = i.uv.xy; float d = i.uv.z * .1;
                float3 c = SAMPLE_TEXTURE2D_ARRAY(_Farben, sampler_Farben, uv, k).rgb; float4 m = SAMPLE_TEXTURE2D_ARRAY(_Masken, sampler_Farben, uv, k); float2 nxy = SAMPLE_TEXTURE2D_ARRAY(_Normalen, sampler_Farben, uv, k).xy * 2 - 1;
                bool tuch = k == 1 || k == 2 || k == 14, blech = k == 3 || (k >= 11 && k <= 13);
                float3 ton = (k == 1 || k == 14) ? _Haus.rgb : (k == 2 || k == 13) ? _Zweit.rgb : (k == 5 || k == 12) ? _Leder.rgb : (k == 3 || k == 11) ? _Metall.rgb : k == 4 ? _Zier.rgb : k == 9 ? _Feder.rgb : k == 0 ? float3(.045, .045, .055) : k == 10 ? float3(.42, .36, .30) : k == 8 ? .10 + .90 * _Schein.rgb : k == 15 ? _Schein.rgb : 1;
                c *= ton; float metall = m.r, glatt = m.a, licht = m.b * i.c.b;
                if (k >= 11 && k <= 13) { float deck = saturate(m.b / .15); c = lerp(c, _Zier.rgb, deck); metall = max(metall, deck * .9); glatt = lerp(glatt, .66, deck); } // eingelegtes Gold
                if (k == 3 || k == 11) { float ri = smoothstep(.0105, .0115, d) * smoothstep(.0140, .0130, d) * step(.01, _Glut); c *= lerp(1, float3(.30, .28, .30), ri); glatt -= ri * .3; c = lerp(c, 1, .22 * smoothstep(.005, 0, d)); } // Zierrille, blanke Kante
                if (k == 5 || k == 12) { float na = smoothstep(.0072, .0078, d) * smoothstep(.0104, .0098, d) * step(.36, frac((uv.x + uv.y) * (k == 5 ? 12.5 : 22))); c = lerp(c, float3(.02, .014, .01), .5 * smoothstep(.0055, .0065, d) * smoothstep(.0120, .0110, d)); c = lerp(c, float3(.42, .31, .19), na); } // Naht
                float2 meter = uv / Kachel[k]; float lage = (d - .006) / .040; float r = SAMPLE_TEXTURE2D(_Ranke, sampler_Ranke, float2((meter.x + meter.y) / .16, saturate(lage))).r;
                if (tuch && lage > 0 && lage < 1 && _Glut > 0) { c *= lerp(1, float3(.42, .42, .48), .45); c = lerp(c, _Zier.rgb, r); metall = max(metall, r * .85); glatt += r * .4; licht += r * r * .6 * i.c.b; }
                if (blech) licht += smoothstep(.007, 0, d) * i.c.b * .45;
                licht += i.c.g; float ao = pow(saturate(i.c.r), 1.4) * m.g; c *= lerp(float3(.22, .20, .24), 1, ao);
                float seite = vorn ? 1 : -1; float3 n = normalize(i.n) * seite, t = normalize(i.t.xyz), b = cross(i.n, t) * i.t.w; float3 tn = float3(nxy, sqrt(saturate(1 - dot(nxy, nxy)))); float3 nn = normalize(t * tn.x + b * tn.y + n * tn.z); float3 v = GetWorldSpaceNormalizeViewDir(i.w); if (k == 8) { float st = saturate(dot(n, v)); licht *= .22 + .78 * st * st; }
                float puls = lerp(1, .74 + .26 * sin(_Time.y * 1.7 - i.w.y * 3.2), _Puls); float saum = pow(saturate(1 - dot(nn, v)), 3) * _Puls * .16;
                InputData e = (InputData)0; e.positionWS = i.w; e.positionCS = i.p; e.normalWS = nn; e.viewDirectionWS = v; e.shadowCoord = TransformWorldToShadowCoord(i.w); e.fogCoord = i.fog; e.bakedGI = SampleSH(nn); e.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.p); e.shadowMask = 1;
                SurfaceData s = (SurfaceData)0; s.albedo = c * _BaseColor.rgb; s.metallic = metall; s.smoothness = saturate(glatt * _Glanz); s.occlusion = ao; s.alpha = 1; s.normalTS = tn; s.emission = _Schein.rgb * _Glut * (licht * puls + saum) + max(0, _BaseColor.rgb - 1) * c * .35;
                float4 f = UniversalFragmentPBR(e, s); return float4(MixFog(f.rgb, i.fog), 1);
            }
            ENDHLSL
        }
        Pass { Tags { "LightMode"="ShadowCaster" } ColorMask 0 HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection, _LightPosition;
            float4 vert(float4 p : POSITION, float3 n : NORMAL, float4 c : COLOR) : SV_POSITION { float3 w = Weht(TransformObjectToWorld(p.xyz), c.a);
                #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                float3 l = normalize(_LightPosition - w);
                #else
                float3 l = _LightDirection;
                #endif
                return ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(w, TransformObjectToWorldNormal(n), l))); }
            float4 frag() : SV_Target { return 0; }
            ENDHLSL }
        Pass { Tags { "LightMode"="DepthOnly" } ColorMask R HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            float4 vert(float4 p : POSITION, float4 c : COLOR) : SV_POSITION { return TransformWorldToHClip(Weht(TransformObjectToWorld(p.xyz), c.a)); }
            float4 frag() : SV_Target { return 0; }
            ENDHLSL }
        Pass { Tags { "LightMode"="DepthNormals" } HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            struct V { float4 p : SV_POSITION; float3 n : TEXCOORD0; };
            V vert(float4 p : POSITION, float3 n : NORMAL, float4 c : COLOR) { V o; o.p = TransformWorldToHClip(Weht(TransformObjectToWorld(p.xyz), c.a)); o.n = TransformObjectToWorldNormal(n); return o; }
            float4 frag(V i, bool vorn : SV_IsFrontFace) : SV_Target { return float4(normalize(i.n) * (vorn ? 1 : -1), 0); }
            ENDHLSL }
    }
}
