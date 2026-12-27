using System;
using Unity.Scripting.LifecycleManagement;
using UnityEngine;

namespace Nachtjahre
{
    /// Verweise auf Modelle, Stoffe und Klänge. Wird von HallenBauer angelegt (Resources/Bestand.asset).
    [NoAutoStaticsCleanup]
    public class Bestand : ScriptableObject
    {
        [Serializable] public class Teil { public string name; public Mesh mesh, schatten; public Material[] stoffe; }
        [Serializable] public class Klang { public string name; public AudioClip[] clips; public float laut = 1; }
        public Teil[] teile; public GameObject[] figuren; public Klang[] klaenge; public GameObject[] deko;
        public Material halme, leuchten, flamme, rauch, geist; public Shader hausfarbe;
        public Teil spinneLeib, spinneHinter, beinA, beinB, beinC, krebsLeib, krebsGross, krebsKlein, krebsA, krebsB, krebsC; public Material meer, sterne, fluss, furt, truemmer, lager, stollen, wald, aschegrund, tiefenboden, tempelboden, grundboden; public Teil[] tiere; public GameObject speer;
        public Teil Tierteil(string n) => Array.Find(tiere, t => t.name == n) ?? throw new Exception("Tierteil fehlt: " + n);

        static Bestand _i;
        public static Bestand I => _i ? _i : (_i = Resources.Load<Bestand>("Bestand"));
        public Teil T(string n) => Array.Find(teile, t => t.name == n) ?? throw new Exception("Bauteil fehlt: " + n);
        public string Name(string vor, string n) => vor != "" && Array.Exists(teile, t => t.name == vor + n) ? vor + n : vor is "L_" or "T_" ? Name("U_", n) : n;
        public GameObject Figur(string n) => Array.Find(figuren, f => f && f.name == n) ?? throw new Exception("Figur fehlt: " + n);

        public static GameObject Stelle(string teil, Vector3 p, float gier, Transform eltern, float g = 1)
        {
            var t = I.T(teil); var go = new GameObject(teil); go.transform.SetParent(eltern, false);
            go.transform.localPosition = p; go.transform.localRotation = Quaternion.Euler(0, gier, 0); go.transform.localScale = Vector3.one * g;
            go.AddComponent<MeshFilter>().sharedMesh = t.mesh; go.AddComponent<MeshRenderer>().sharedMaterials = t.stoffe; return go;
        }
    }
}
