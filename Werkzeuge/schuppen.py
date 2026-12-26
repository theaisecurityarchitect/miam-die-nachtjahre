#!/usr/bin/env python3
"""Rechnet eine kachelbare Schuppenhaut (Farbe, Höhenrichtung, Verdeckung) für Drachen und Echsen.
Aufruf im Projektordner mit Blenders Python (numpy): …/python3.13 -I Werkzeuge/schuppen.py"""
import numpy as np, os, struct, zlib
Z = 'Assets/Nachtjahre/Stoffe/Schuppen/'; os.makedirs(Z, exist_ok=True); N = 1024; SP, RE = 12, 14   # Schuppen je Kachel: Spalten, Reihen (gerade Zahl)
rg = np.random.default_rng(98); wert, neig = rg.random((RE, SP)), rg.random((RE, SP, 2)) - .5
y, x = np.mgrid[0:N, 0:N] / N; H = np.full((N, N), -1.); ton = np.zeros((N, N)); tief = np.zeros((N, N))
for r in range(RE + 1, -3, -1):   # jede Reihe liegt über der nächsten, halb versetzt: eine Schuppe ist ein Blatt mit Mittelgrat
    v = (y * RE - r) / 2.15; o = .5 * (r % 2); u = (x * SP - o) % SP; sp = np.floor(u).astype(int) % SP; du = (u % 1) - .5
    b = .53 * np.clip(1 - np.clip((v - .30) / .70, 0, 1) ** 1.9, 0, 1) ** .72; drin = (v > -.0) & (v < 1) & (np.abs(du) < b); q = np.abs(du) / np.maximum(b, 1e-4)
    h = r * .0 + .30 + .62 * v - .30 * q ** 2.6 + .10 * np.clip(1 - np.abs(du) / .07, 0, 1) * (1 - v) + neig[r % RE][sp][..., 0] * du * .35; w = wert[r % RE][sp]
    rand = np.clip(np.minimum((1 - q) * 5, (1 - v) * 7), 0, 1); H = np.where(drin, h, H); ton = np.where(drin, w, ton); tief = np.where(drin, rand, tief)
def welle(a, k):   # weich machen, kachelbar
    for _ in range(k): a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a
f = np.fft.fftfreq(N) * N; fx, fy = np.meshgrid(f, f); rau = np.real(np.fft.ifft2(np.fft.fft2(rg.random((N, N))) / (1 + np.hypot(fx, fy)) ** 1.0)); rau = (rau - rau.min()) / np.ptp(rau)
H = welle(H, 2) + rau * .16; k = 15.; dx, dy = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * k * .5, (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * k * .5
n = np.dstack([-dx, dy, np.ones_like(H)]); n /= np.linalg.norm(n, axis=2, keepdims=True)   # y nach oben (OpenGL)
ao = np.clip(.30 + .70 * welle(tief, 6), 0, 1); hell = np.clip(.58 + .20 * (ton - .5) + .22 * (rau - .5) + .24 * (H - H.mean()), .08, 1) * (.45 + .55 * ao)
farbe = np.dstack([hell * (1.0 + .05 * ton), hell, hell * (1.0 - .06 * ton)])
def png(p, a):
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); a = a if a.ndim == 3 else np.dstack([a] * 3); s = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(p, 'wb').write(b'\x89PNG\r\n\x1a\n' + s(b'IHDR', struct.pack('>IIBBBBB', a.shape[1], a.shape[0], 8, 2, 0, 0, 0)) + s(b'IDAT', zlib.compress(np.hstack([np.zeros((a.shape[0], 1), np.uint8), a.reshape(a.shape[0], -1)]).tobytes(), 9)) + s(b'IEND', b''))
png(Z + 'schuppen_farbe.png', farbe); png(Z + 'schuppen_normal.png', n * .5 + .5); png(Z + 'schuppen_ao.png', ao); print('fertig', H.min(), H.max())
