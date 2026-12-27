using System;
using System.Collections.Generic;
using System.Net;
using System.Net.NetworkInformation;
using System.Net.Sockets;
using System.Text;
using System.Threading.Tasks;
using UnityEngine;

namespace Nachtjahre
{
    /// Runden im selben Heimnetz finden: Wer sucht, ruft einmal in die Runde, wer eröffnet hat, antwortet mit Name und Zahl.
    public sealed class Heimnetz : IDisposable
    {
        const int Rufkanal = 47787; const string Frage = "NJ-WER-SPIELT", Antwort = "NJ-HIER"; UdpClient u; bool zu;
        public class Runde { public string adresse, name, fassung; public int zahl; }

        /// Die eigene Adresse im Heimnetz, für alle, die sie von Hand eingeben wollen
        public static string Adresse { get { foreach (var (a, _) in Karten()) return a.ToString(); return "127.0.0.1"; } }
        static List<(IPAddress a, IPAddress alle)> Karten()
        {
            var l = new List<(IPAddress, IPAddress)>(); try { foreach (var n in NetworkInterface.GetAllNetworkInterfaces()) { if (n.OperationalStatus != OperationalStatus.Up || n.NetworkInterfaceType == NetworkInterfaceType.Loopback) continue; foreach (var x in n.GetIPProperties().UnicastAddresses) { if (x.Address.AddressFamily != AddressFamily.InterNetwork) continue; var b = x.Address.GetAddressBytes(); if (b[0] == 169) continue; byte[] m; try { m = x.IPv4Mask.GetAddressBytes(); } catch (Exception) { m = new byte[] { 255, 255, 255, 0 }; } if (m[0] == 0) m = new byte[] { 255, 255, 255, 0 }; var r = new byte[4]; for (int i = 0; i < 4; i++) r[i] = (byte)(b[i] | ~m[i]); bool eigen = b[0] == 192 || b[0] == 10 || b[0] == 172; if (eigen) l.Insert(0, (x.Address, new IPAddress(r))); else l.Add((x.Address, new IPAddress(r))); } } } catch (Exception) { } return l;
        }
        public static Heimnetz Antworte(Func<string> name, Func<int> zahl)
        {
            var h = new Heimnetz(); try { h.u = new UdpClient { ExclusiveAddressUse = false }; h.u.Client.SetSocketOption(SocketOptionLevel.Socket, SocketOptionName.ReuseAddress, true); h.u.Client.Bind(new IPEndPoint(IPAddress.Any, Rufkanal)); _ = h.Hoere(name, zahl); } catch (Exception e) { Debug.LogWarning("Heimnetz: " + e.Message); } return h;
        }
        async Task Hoere(Func<string> name, Func<int> zahl)
        {
            while (!zu) try { var r = await u.ReceiveAsync(); if (Encoding.UTF8.GetString(r.Buffer) != Frage) continue; var a = Encoding.UTF8.GetBytes($"{Antwort}\n{Application.version}\n{zahl()}\n{name()}"); await u.SendAsync(a, a.Length, r.RemoteEndPoint); } catch (Exception) { if (zu) return; await Task.Delay(500); }
        }
        /// Sucht knapp anderthalb Sekunden.
        public static async Task<List<Runde>> Suche()
        {
            var da = new Dictionary<string, Runde>(); using var s = new UdpClient(new IPEndPoint(IPAddress.Any, 0)) { EnableBroadcast = true }; var f = Encoding.UTF8.GetBytes(Frage); var ziele = new List<IPAddress> { IPAddress.Broadcast, IPAddress.Loopback }; foreach (var (_, alle) in Karten()) ziele.Add(alle);
            for (int lauf = 0; lauf < 2; lauf++)
            {
                foreach (var z in ziele) try { await s.SendAsync(f, f.Length, new IPEndPoint(z, Rufkanal)); } catch (Exception) { }
                float bis = Time.realtimeSinceStartup + .7f; while (Time.realtimeSinceStartup < bis)
                {
                    if (s.Available == 0) { await Task.Delay(30); continue; } try { var r = await s.ReceiveAsync(); var t = Encoding.UTF8.GetString(r.Buffer).Split('\n'); if (t.Length < 4 || t[0] != Antwort) continue; var a = r.RemoteEndPoint.Address.ToString(); da[t[3] + t[1]] = new Runde { adresse = a, fassung = t[1], zahl = int.TryParse(t[2], out int n) ? n : 1, name = t[3].Length > 24 ? t[3][..24] : t[3] }; } catch (Exception) { }
                }
            }
            return new List<Runde>(da.Values);
        }
        public void Dispose() { zu = true; try { u?.Close(); } catch (Exception) { } }
    }
}
