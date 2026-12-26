// Lichtdunst: Mondstrahlen durch Kronen und Bögen, Lichthöfe um Lampen und Bodennebel, der die Kanten der Hallen schluckt.
// Pass 0 rechnet in halber Auflösung (rgb = Licht im Dunst, a = Durchsicht), Pass 1 legt es kantentreu über das Bild. Punktlichter werden geschlossen integriert und rauschen darum nicht.
Shader "Hidden/Nachtjahre/Dunst"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" } ZTest Always ZWrite Off Cull Off
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
        struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; };
        V vert(uint id : SV_VertexID) { V o; o.p = GetFullScreenTriangleVertexPosition(id); o.uv = GetFullScreenTriangleTexCoord(id); return o; }
        ENDHLSL
        Pass
        {
            Name "Dunst" Blend Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #define VIELE 24
            float4 _DunstPos[VIELE], _DunstFarben[VIELE]; int _DunstZahl, _DunstSchritte, _DunstBild;
            float4 _DunstFarbe; // rgb Eigenfarbe des Nebels, a Dichte in Bodennähe
            float4 _DunstMass;  // x Höhe (m), y Stärke des Himmelslichts, z Stärke der Punktlichter, w Grunddichte
            float rausch(float3 p) { float3 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); float n = dot(i, float3(1, 57, 113)); float4 a = frac(sin(float4(n, n + 57, n + 113, n + 170)) * 43758.55), b = frac(sin(float4(n, n + 57, n + 113, n + 170) + 1) * 43758.55), c = lerp(a, b, f.x); return lerp(lerp(c.x, c.y, f.y), lerp(c.z, c.w, f.y), f.z); }
            float dichte(float3 w)
            {
                float h = max(0, w.y + .2); float3 q = w * float3(.23, .5, .23) + float3(_Time.y * .045, -_Time.y * .02, _Time.y * .03); float n = rausch(q) * .65 + rausch(q * 2.7 + 5) * .35;
                return _DunstMass.w + _DunstFarbe.a * exp(-h / _DunstMass.x) * smoothstep(.22, .85, n) * 1.7;
            }
            float hg(float c, float g) { return (1 - g * g) / (12.566 * pow(max(1e-3, 1 + g * g - 2 * g * c), 1.5)); }
            float4 frag(V i) : SV_Target
            {
                float tiefe = SampleSceneDepth(i.uv); float3 w = ComputeWorldSpacePosition(i.uv, tiefe, UNITY_MATRIX_I_VP), o = _WorldSpaceCameraPos, r = w - o; float weit = length(r); r /= weit;
                // unter dem Boden der Hallen beginnt der Abgrund: dort endet der Strahl in dichtem Nebel statt im Schwarz
                float ab = r.y < -.01 ? (-7 - o.y) / r.y : 60; weit = min(weit, min(ab, 60));
                float t0 = r.y < -.01 && o.y > 6 ? min((6 - o.y) / r.y, weit * .9) : 0, dt = (weit - t0) / _DunstSchritte; float korn = InterleavedGradientNoise(i.p.xy, _DunstBild);
                float3 licht = 0; float durch = 1; float3 himmel = _MainLightColor.rgb * _DunstMass.y * (hg(dot(r, _MainLightPosition.xyz), .45) + .03);
                for (int k = 0; k < _DunstSchritte; k++)
                {
                    float t = t0 + (k + korn) * dt; float3 p = o + r * t; float d = dichte(p); float tief = saturate(-p.y * .35); d += tief * .16;
                    float wolke = lerp(1, rausch(float3(p.xz * .11 + _Time.y * .02, _Time.y * .03)) * 1.5, tief); float s = MainLightRealtimeShadow(TransformWorldToShadowCoord(p)); float a = exp(-d * dt); licht += durch * (1 - a) * (himmel * s * 6 * (1 - tief) + _DunstFarbe.rgb * lerp(1, .30, tief) * wolke); durch *= a;
                }
                // Lichthöfe: Integral von 1/(d²+t²) entlang des Blicks
                for (int j = 0; j < _DunstZahl; j++)
                {
                    float3 q = _DunstPos[j].xyz - o; float m = dot(q, r), h2 = max(dot(q, q) - m * m, .02); float reich = _DunstPos[j].w; if (h2 > reich * reich) continue;
                    float h = sqrt(h2 + .09), fenster = 1 - h2 / (reich * reich); float s = (atan((weit - m) / h) + atan(m / h)) / h; licht += _DunstFarben[j].rgb * (max(0, s) * fenster * fenster * _DunstMass.z * (_DunstMass.w + _DunstFarbe.a * .12));
                }
                return float4(min(licht, 8), durch);
            }
            ENDHLSL
        }
        Pass
        {
            Name "Auflegen" Blend One SrcAlpha, Zero One
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            TEXTURE2D(_DunstBildchen); float4 _DunstBildchen_TexelSize;
            float4 frag(V i) : SV_Target
            {
                float z = LinearEyeDepth(SampleSceneDepth(i.uv), _ZBufferParams); float2 g = _DunstBildchen_TexelSize.xy; float4 s = 0; float n = 0;
                for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { float2 u = i.uv + float2(x, y) * g * .9; float a = LinearEyeDepth(SampleSceneDepth(u), _ZBufferParams), k = exp(-abs(a - z) * 1.6) * (x == 0 && y == 0 ? 2 : 1) + 1e-4; s += SAMPLE_TEXTURE2D_LOD(_DunstBildchen, sampler_LinearClamp, u, 0) * k; n += k; }
                return s / n;
            }
            ENDHLSL
        }
    }
}
