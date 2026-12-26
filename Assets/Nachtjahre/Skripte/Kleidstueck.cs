using UnityEngine;

namespace Nachtjahre
{
    /// Ein Netz der Ausrüstung mit den Namen seiner Knochen. Liegt unter Resources/Ruestung und wird nur geladen, wenn es jemand trägt.
    public class Kleidstueck : ScriptableObject { public Mesh netz; public string[] knochen; public string wurzel; public Bounds grenzen; public bool weht; }
}
