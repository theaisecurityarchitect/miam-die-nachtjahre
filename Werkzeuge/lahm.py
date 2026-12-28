#!/usr/bin/env python3
"""Langsame Leitung für zwei Spiele auf einem Rechner: nimmt Pakete an <eigene Adresse>:7787 an, hält sie auf und reicht sie an 127.0.0.1:7787 weiter, und zurück.
lahm.py Adresse Verzug_ms Streuung_ms Verlust_% [Sekunden]   Der Gast tritt mit der Adresse statt 127.0.0.1 bei. Zahlen stehen in /tmp/lahm.txt.
(SetDebugSimulatorParameters von Unity hat seit Netcode 2 keine Wirkung mehr.)"""
import heapq, random, select, socket, sys, time
adr, verzug, streu, verlust = sys.argv[1], float(sys.argv[2]) / 1000, float(sys.argv[3]) / 1000, float(sys.argv[4]) / 100; bis = time.time() + float(sys.argv[5] if len(sys.argv) > 5 else 900); ziel = ("127.0.0.1", 7787)
vorn = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); vorn.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); vorn.bind((adr, 7787)); wege = {}; warten = []; n = hin = her = weg = 0; sag = 0
while time.time() < bis:
    jetzt = time.time(); r, _, _ = select.select([vorn, *wege.values()], [], [], max(0, min(.05, warten[0][0] - jetzt)) if warten else .05); jetzt = time.time()
    for s in r:
        try: d, von = s.recvfrom(65536)
        except ConnectionRefusedError: continue
        if s is vorn:
            if von not in wege: w = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); w.connect(ziel); wege[von] = w
            aus, an = wege[von], None; hin += 1
        else: aus, an = vorn, next(k for k, w in wege.items() if w is s); her += 1
        if random.random() < verlust: weg += 1; continue
        n += 1; heapq.heappush(warten, (jetzt + verzug + random.uniform(-streu, streu), n, aus, an, d))
    while warten and warten[0][0] <= time.time():
        _, _, aus, an, d = heapq.heappop(warten)
        try: aus.send(d) if an is None else aus.sendto(d, an)
        except OSError: pass
    if jetzt > sag: sag = jetzt + 1; open("/tmp/lahm.txt", "w").write(f"Gast->Wirt {hin}, Wirt->Gast {her}, verloren {weg}, Verzug je Richtung {verzug*1000:.0f}±{streu*1000:.0f} ms\n")
