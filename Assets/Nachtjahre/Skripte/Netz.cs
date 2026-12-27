using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using Unity.Collections;
using Unity.Netcode;
using Unity.Netcode.Transports.UTP;
using Unity.Services.Authentication;
using Unity.Services.Core;
using Unity.Services.Multiplayer;
using UnityEngine;

namespace Nachtjahre
{
    /// Gemeinsam spielen: Eine öffnet ihre Halle, bis zu drei andere kommen dazu, mit einem Code über das Internet oder im selben Heimnetz.
    /// Wer eröffnet hat, rechnet die Feinde. Jeder rechnet seinen eigenen Helden. Alle Post läuft über den, der eröffnet hat.
    [Unity.Scripting.LifecycleManagement.AutoStaticsCleanup] public class Netz : MonoBehaviour
    {
        public const int Hoechstens = 4; public const ushort Tor = 7787; const string Fester = "njf", Loser = "njl"; const float Schritt = 1 / 20f; const int Brocken = 1050;
        public static Netz I { get; private set; }
        /// Läuft eine gemeinsame Sitzung? Gast: jemand anderes hat eröffnet. Wirt gilt auch allein.
        public static bool An { get; private set; } public static bool Gast { get; private set; } public static bool Wirt => !Gast;
        /// Ist gerade jemand da, der zuhört?
        public static bool Zuhoerer => An && (Gast ? willkommen : Runde.Count > 1);
        public static byte Nr { get; private set; } public static string Code { get; private set; } = ""; public static string Lage { get; private set; } = ""; public static string Fehler = ""; public static bool Beschaeftigt { get; private set; }
        /// Einmal je Netzschritt wahr, für alles, was sich laufend ändert
        public static bool Takt { get; private set; }
        public class Mitglied { public byte nr; public ulong client; public Held held; public string name; public Mitspieler leib; public bool bereit, liegt; public float ruht; }
        public static readonly SortedDictionary<byte, Mitglied> Runde = new(); static bool willkommen;

        NetworkManager nm; UnityTransport bahn; ISession sitzung; Heimnetz heim; float seit; bool schliesst;
        class Ausgang { public ulong client; public readonly Puffer fest = new(), lose = new(); } readonly List<Ausgang> aus = new(); static readonly Puffer brief = new(), lese = new(); static Post art; byte[] ein = new byte[4096];

        // ------------------------------------------------------------ Öffnen, beitreten, gehen
        static Netz Hole()
        {
            if (I) return I; var g = new GameObject("Netz"); DontDestroyOnLoad(g); I = g.AddComponent<Netz>(); I.bahn = g.AddComponent<UnityTransport>(); I.nm = g.AddComponent<NetworkManager>(); I.bahn.MaxPacketQueueSize = 512; I.bahn.MaxPayloadSize = 64 * 1024; I.bahn.DisconnectTimeoutMS = 12000; I.bahn.MaxConnectAttempts = 12; I.bahn.ConnectTimeoutMS = 1000;
            I.nm.NetworkConfig = new NetworkConfig { NetworkTransport = I.bahn, EnableSceneManagement = false, ConnectionApproval = true, ForceSamePrefabs = false, TickRate = 30, ClientConnectionBufferTimeout = 12, ConnectionData = System.Text.Encoding.ASCII.GetBytes(Fassung) }; I.nm.RunInBackground = true;
            I.nm.ConnectionApprovalCallback = I.Pruefe; I.nm.OnServerStarted += I.WirtDa; I.nm.OnClientConnectedCallback += I.Verbunden; I.nm.OnClientDisconnectCallback += I.Getrennt; I.nm.OnClientStopped += I.Gestoppt; return I;
        }
        /// Nur gleiche Fassungen spielen zusammen, sonst passen die Hallen nicht aufeinander.
        static string Fassung => "NJ" + Application.version;
        void Pruefe(NetworkManager.ConnectionApprovalRequest r, NetworkManager.ConnectionApprovalResponse a)
        {
            a.CreatePlayerObject = false; bool selbst = r.ClientNetworkId == NetworkManager.ServerClientId; bool gleich = System.Text.Encoding.ASCII.GetString(r.Payload ?? Array.Empty<byte>()) == Fassung; a.Approved = selbst || gleich && Runde.Count < Hoechstens; if (!a.Approved) a.Reason = gleich ? "Die Runde ist voll" : $"Hier wird Fassung {Application.version} gespielt. Bringt beide Spiele auf denselben Stand";
        }
        public static void Eroeffne(bool internet) => _ = Hole().Versuche(internet ? "Die Runde wird eröffnet" : "Das Heimnetz wird geöffnet", async n =>
        {
            Gast = false; if (internet) { await Anmelden(); n.sitzung = await MultiplayerService.Instance.CreateSessionAsync(new SessionOptions { MaxPlayers = Hoechstens, IsPrivate = true, Name = "Nachtjahre" }.WithRelayNetwork()); Code = n.sitzung.Code; }
            else { n.bahn.SetConnectionData("127.0.0.1", Tor, "0.0.0.0"); if (!n.nm.StartHost()) throw new Exception("Der Anschluss ist belegt"); Code = Heimnetz.Adresse; n.heim = Heimnetz.Antworte(() => Spiel.I && Spiel.I.held != null ? Spiel.I.held.name : "", () => Runde.Count); }
        });
        /// Mit Code über das Internet, mit Adresse (Punkte darin) direkt im Heimnetz
        public static void TrittBei(string code) => _ = Hole().Versuche("Die Runde wird gesucht", async n =>
        {
            Gast = true; code = (code ?? "").Trim(); if (code.Contains('.')) { n.bahn.SetConnectionData(code, Tor); if (!n.nm.StartClient()) throw new Exception("Keine Verbindung"); }
            else { await Anmelden(); n.sitzung = await MultiplayerService.Instance.JoinSessionByCodeAsync(code.ToUpperInvariant()); }
            Code = code; for (float w = 0; !willkommen && w < 20; w += .1f) { if (!n || n.schliesst || !n.nm.IsListening) throw new Exception(string.IsNullOrEmpty(n ? n.nm.DisconnectReason : null) ? "Niemand hat geantwortet" : n.nm.DisconnectReason); await Task.Delay(100); } if (!willkommen) throw new Exception("Niemand hat geantwortet");
        });
        /// Anonyme Anmeldung bei Unity: nur eine zufällige Kennung, kein Name, keine Adresse. Sie wird erst hier angelegt, nie beim Start des Spiels.
        static async Task Anmelden()
        {
            if (UnityServices.State != ServicesInitializationState.Initialized) { var o = new InitializationOptions(); if (Application.isEditor) o.SetProfile("e" + Mathf.Abs(Application.dataPath.GetHashCode())); else if (Messlauf.An) o.SetProfile(Environment.CommandLine.Contains("gast") ? "messgast" : "messwirt"); await UnityServices.InitializeAsync(o); } if (!AuthenticationService.Instance.IsSignedIn) await AuthenticationService.Instance.SignInAnonymouslyAsync();
        }
        async Task Versuche(string was, Func<Netz, Task> tu)
        {
            if (Beschaeftigt || An) return; Beschaeftigt = true; Fehler = ""; Lage = was; schliesst = false; willkommen = false; Application.runInBackground = true;
            try { await tu(this); Lage = ""; }
            catch (Exception e) { Debug.LogWarning("Netz: " + e.Message); var w = Worte(e); Beschaeftigt = false; await Schliesse(); Fehler = w; }
            finally { Beschaeftigt = false; Lage = ""; }
        }
        static string Worte(Exception e) => e switch
        {
            SessionException s => s.Error switch { SessionError.SessionNotFound => "Diesen Code gibt es nicht (mehr)", SessionError.RateLimitExceeded => "Zu viele Versuche. Warte einen Moment", _ => "Die Runde ist nicht erreichbar" }, AuthenticationException or RequestFailedException => "Die Vermittlung im Internet ist nicht erreichbar", _ => e.Message.Length < 90 ? e.Message : "Keine Verbindung"
        };
        /// Die gemeinsame Sitzung beenden. Wer eröffnet hat, schickt damit alle nach Hause.
        public static void Verlasse() { if (I) _ = I.Schliesse(); }
        async Task Schliesse()
        {
            if (schliesst) return; schliesst = true; if (An && !Gast) { Neu(Post.Schluss).Fest(); Schicke(); await Task.Delay(150); } Ende(); heim?.Dispose(); heim = null; var s = sitzung; sitzung = null; try { if (s != null) await s.LeaveAsync(); } catch (Exception) { } if (nm && nm.IsListening) nm.Shutdown(); while (nm && nm.ShutdownInProgress) await Task.Delay(30); schliesst = false;
        }
        void Ende() { bool war = An; An = false; bool gast = Gast; Gast = false; willkommen = false; Nr = 0; Code = ""; foreach (var m in Runde.Values) if (m.leib) Destroy(m.leib.gameObject); Runde.Clear(); aus.Clear(); Funk.Leere(); Application.runInBackground = Application.isEditor || Messlauf.An; if (war && Spiel.I) Spiel.I.NetzZuEnde(gast); }
        void Gestoppt(bool wirt) { if (!schliesst && (An || Beschaeftigt)) { var r = nm.DisconnectReason; bool war = An; _ = Schliesse(); if (war) Fehler = string.IsNullOrEmpty(r) ? "Die Verbindung ist abgerissen" : r; } }
        void OnDestroy() { heim?.Dispose(); if (I == this) { I = null; An = Gast = false; Runde.Clear(); Application.runInBackground = Application.isEditor; } }
        void OnApplicationQuit() { if (An && !Gast) { Neu(Post.Schluss).Fest(); Schicke(); } }

        // ------------------------------------------------------------ Wer da ist
        void WirtDa() { An = true; Gast = false; Nr = 0; Runde.Clear(); Runde[0] = new Mitglied { nr = 0, client = nm.LocalClientId, held = Spiel.I.held, name = Spiel.I.held.name, bereit = true }; Funk.Leere(); Hinhoeren(); Spiel.I.NetzOffen(); }
        void Hinhoeren() { nm.CustomMessagingManager.RegisterNamedMessageHandler(Fester, (c, r) => Ankunft(c, r, true)); nm.CustomMessagingManager.RegisterNamedMessageHandler(Loser, (c, r) => Ankunft(c, r, false)); }
        void Verbunden(ulong c)
        {
            if (nm.IsServer) { if (c == nm.LocalClientId) return; byte nr = 1; while (Runde.ContainsKey(nr)) nr++; Runde[nr] = new Mitglied { nr = nr, client = c }; return; }
            if (c != nm.LocalClientId) return; An = true; Gast = true; aus.Clear(); aus.Add(new Ausgang { client = NetworkManager.ServerClientId }); Funk.Leere(); Hinhoeren(); var h = Spiel.I.held; Neu(Post.Hallo).S(h.Reisepass()).Fest();
        }
        void Getrennt(ulong c)
        {
            if (!nm.IsServer) return; var m = Runde.Values.FirstOrDefault(x => x.client == c); if (m == null || m.nr == 0) return; Fort(m.nr); aus.RemoveAll(a => a.client == c); Neu(Post.HeldWeg).B(m.nr).Fest();
        }
        static void Fort(byte nr) { if (!Runde.Remove(nr, out var m)) return; if (m.leib) Destroy(m.leib.gameObject); Funk.Vergiss(nr); if (m.name != null && Spiel.I) Spiel.I.ui.Hinweis(m.name + " hat die Runde verlassen"); }

        // ------------------------------------------------------------ Post
        /// Beginnt eine Nachricht. Danach füllen und mit Fest(), Lose() oder An() abschicken.
        public static Puffer Neu(Post a) { art = a; return brief.Neu(); }
        internal static void Lege(bool sicher, int nur = -1) { if (!I || !An) return; Verteile(Nr, art, brief.b, 0, brief.n, sicher, nur, -1); }
        static void Verteile(byte von, Post a, byte[] b, int ab, int lang, bool sicher, int nur, int ohne)
        {
            foreach (var x in I.aus) { if (nur >= 0 && Wer(x.client) != nur || ohne >= 0 && Wer(x.client) == ohne) continue; var p = sicher || lang > Brocken - 8 ? x.fest : x.lose; p.L(lang).B(von).B((byte)a).Roh(b, ab, lang); }
        }
        static int Wer(ulong client) { if (Gast) return 0; foreach (var m in Runde.Values) if (m.client == client) return m.nr; return -1; }
        void LateUpdate()
        {
            Takt = false; if (!An) return; seit += Time.unscaledDeltaTime; if (seit < Schritt) return; seit = Mathf.Min(seit - Schritt, Schritt); if (Spiel.I && Spiel.I.InHalle && Zuhoerer) Spiel.I.Netzschritt(); Takt = true; Schicke();
        }
        void Schicke() { if (!nm || !nm.IsListening || nm.CustomMessagingManager == null) return; foreach (var a in aus) { Raus(a.client, a.fest, 24000, Fester, NetworkDelivery.ReliableFragmentedSequenced); Raus(a.client, a.lose, Brocken, Loser, NetworkDelivery.UnreliableSequenced); } }
        /// Teilt an Nachrichtengrenzen, damit kein Paket zu groß wird.
        void Raus(ulong c, Puffer p, int gross, string kanal, NetworkDelivery wie)
        {
            int ab = 0; while (ab < p.n) { int e = ab; while (e < p.n) { int q = e, l = p.b[q++]; if (l == 255) { l = p.b[q] | p.b[q + 1] << 8; q += 2; } q += 2 + l; if (q - ab > gross && e > ab) break; e = q; } int lang = e - ab; using var w = new FastBufferWriter(lang + 4, Allocator.Temp); w.WriteValueSafe(lang); w.WriteBytesSafe(p.b, lang, ab); nm.CustomMessagingManager.SendNamedMessage(kanal, c, w, wie); Gesendet += lang; ab = e; } p.Neu();
        }
        public static long Gesendet, Empfangen;
        void Ankunft(ulong c, FastBufferReader r, bool fest)
        {
            r.ReadValueSafe(out int lang); if (lang < 0 || lang > 1 << 20) return; Empfangen += lang; var b = ein.Length >= lang && !liest ? ein : new byte[lang]; r.ReadBytesSafe(ref b, lang); if (!liest) ein = b; bool vor = liest; liest = true; int client = nm.IsServer ? Wer(c) : 0; if (client < 0) return;
            try
            {
                var kopf = new Puffer(); kopf.Liest(b, 0, lang); while (kopf.p < lang)
                {
                    int l = kopf.L(); byte von = kopf.B(); var a = (Post)kopf.B(); int ab = kopf.p; if (ab + l > lang) return; kopf.p += l; if (nm.IsServer) von = (byte)client; var p = new Puffer(); p.Liest(b, ab, l);
                    try { using var _ = Funk.In(Funk.Kreis.Aus); Empfange(von, a, p); } catch (Exception e) { Debug.LogWarning($"Netz: {a} von {von}: {e}"); }
                    if (!An) return; if (nm.IsServer && Funk.FuerAlle(a)) Verteile(von, a, b, ab, l, fest, -1, von);
                }
            }
            finally { liest = vor; }
        }
        bool liest;
        void Empfange(byte von, Post a, Puffer p)
        {
            switch (a)
            {
                case Post.Hallo: if (Gast || !Runde.TryGetValue(von, out var neu)) return; neu.held = Held.AusPass(p.S()); if (neu.held == null) return; neu.name = neu.held.name; aus.Add(new Ausgang { client = neu.client });
                    Neu(Post.Willkommen).B(von).B(Runde.Values.Count(m => m.held != null && m.nr != von)); foreach (var m in Runde.Values) if (m.held != null && m.nr != von) brief.B(m.nr).S(m.nr == 0 ? Spiel.I.held.Reisepass() : m.held.Reisepass()); Spiel.I.SchreibeHalle(brief); brief.Nur(von); foreach (var m in Runde.Values) if (m.nr != von && m.nr != 0) Neu(Post.Held).B(von).S(neu.held.Reisepass()).Nur(m.nr); Stelle(neu); Spiel.I.ui.Hinweis(neu.name + " kommt dazu"); Ton.Spiele("Segen", Spiel.I.spieler.transform.position); break;
                case Post.Willkommen: { if (!Gast) return; Nr = p.B(); Runde.Clear(); Runde[Nr] = new Mitglied { nr = Nr, client = nm.LocalClientId, held = Spiel.I.held, name = Spiel.I.held.name, bereit = true }; int k = p.B(); for (int i = 0; i < k; i++) { byte nr = p.B(); var h = Held.AusPass(p.S()); Runde[nr] = new Mitglied { nr = nr, held = h, name = h.name }; } willkommen = true; Spiel.I.BetreteGast(p); break; }
                case Post.Bereit: if (Runde.TryGetValue(von, out var b)) { b.bereit = true; if (!Gast) Spiel.I.ZeigeAlles(von); } break;
                case Post.Held: { byte nr = Gast ? p.B() : von; if (!Gast) p.B(); var h = Held.AusPass(p.S()); if (nr == Nr || h == null) return; if (!Runde.TryGetValue(nr, out var m)) { Runde[nr] = m = new Mitglied { nr = nr }; Spiel.I.ui.Hinweis(h.name + " kommt dazu"); } m.held = h; m.name = h.name; Stelle(m); if (!Gast) foreach (var x in Runde.Values) if (x.nr != 0 && x.nr != von) Neu(Post.Held).B(von).S(h.Reisepass()).Nur(x.nr); break; }
                case Post.HeldWeg: if (Gast) Fort(p.B()); break;
                case Post.Schluss: if (Gast) { _ = Schliesse(); Fehler = "Die Runde ist zu Ende"; } break;
                default: if (Spiel.I && Spiel.I.InHalle) Funk.Nimm(von, a, p); break;
            }
        }
        /// Körper der Mitspieler in der Halle aufstellen oder neu einkleiden
        public static void Stelle(Mitglied m) { if (m.nr == Nr || m.held == null || !Spiel.I.InHalle) return; if (!m.leib) { m.leib = new GameObject("Mitspieler " + m.nr).AddComponent<Mitspieler>(); m.leib.Richte(m); } else m.leib.Kleide(m.held); }
        public static void StelleAlle() { foreach (var m in Runde.Values) Stelle(m); }
    }

    public static class PostWege
    {
        /// Kommt sicher und der Reihe nach an.
        public static void Fest(this Puffer _) => Netz.Lege(true);
        /// Darf verloren gehen: Bilder, laufende Stände.
        public static void Lose(this Puffer _) => Netz.Lege(false);
        /// Sicher, aber nur an einen
        public static void Nur(this Puffer _, byte nr) => Netz.Lege(true, nr);
    }
}
