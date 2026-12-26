// Färbt den Stoff einer Klasse in die Farbe des Hauses um. Läuft einmal je Figur in eine Textur.
Shader "Hidden/Nachtjahre/Hausfarbe"
{
    Properties { _MainTex("", 2D) = "white" {} _Alt("", Color) = (0,0,1,1) _Neu("", Color) = (1,0,0,1) _Weite("", Float) = .35 }
    SubShader
    {
        Pass
        {
            ZTest Always Cull Off ZWrite Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex; float4 _Alt, _Neu; float _Weite;
            v2f_img vert(appdata_img v) { return vert_img(v); }
            float4 frag(v2f_img i) : SV_Target
            {
                float4 c = tex2D(_MainTex, i.uv); float mc = max(c.r, max(c.g, c.b)) + 1e-4, ma = max(_Alt.r, max(_Alt.g, _Alt.b)) + 1e-4;
                float d = distance(c.rgb / mc, _Alt.rgb / ma); float w = smoothstep(_Weite, _Weite * .45, d) * smoothstep(.002, .008, mc);
                float hell = mc / ma; return float4(lerp(c.rgb, _Neu.rgb * min(hell, 2.2), w), c.a);
            }
            ENDHLSL
        }
    }
}
