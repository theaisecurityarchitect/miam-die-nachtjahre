using System;
using Unity.Scripting.LifecycleManagement;
using UnityEngine;

namespace Nachtjahre
{
    /// Klassen und Waffenfamilien der Ausrüstung. Baut Ruestungsbau.cs aus Kunst/ruestung/verzeichnis.json.
    [NoAutoStaticsCleanup]
    public class Kleiderverzeichnis : ScriptableObject
    {
        /// name = Figur.form, koerper = m oder w, stil = Form der Teile ohne eigene Angabe. beiwerk: Zeichen der Klasse, das auch über voller Rüstung sichtbar bleibt; schulter und kopf nur, solange dort nichts anderes sitzt; schein: Licht seiner Lampen und Steine (linear); gesicht: eigener Kopf mit eigenen Augen statt des gemeinsamen Körpers; arme: bloße Arme, solange keine Rüstung angelegt ist
        [Serializable] public class Klasse { public string name, koerper, stil, umhang, waffe; public float[] zweit, leder, schein; public bool beiwerk, schulter, kopf, gesicht, arme; }
        /// haltung: stab, hand, links (tauscht das Netz der Waffe in der Hand), schwebt (dasselbe, aber neben der Schulter statt in der Hand) arm (lehnt im angewinkelten linken Arm) oder haende (hängt am Skelett). beigabe: schild, koecher oder paar (dasselbe Netz noch einmal in der linken Hand)
        [Serializable] public class Familie { public string name, haltung, beigabe; }
        public Klasse[] klassen; public Familie[] familien; public Material stoff;
        static Kleiderverzeichnis _i; static bool gesucht;
        public static Kleiderverzeichnis I { get { if (!_i && !gesucht) { gesucht = true; _i = Resources.Load<Kleiderverzeichnis>("Ruestung/Verzeichnis"); } return _i; } }
        public Klasse K(string form) => Array.Find(klassen, k => k.name == form);
        public Familie F(string name) => Array.Find(familien, f => f.name == name);
    }
}
