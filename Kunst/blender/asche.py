"""Malt aus der Orkhaut die Haut der Aschhäute: entfärbt, mit Asche eingerieben, in Falten dunkel. blender -b --factory-startup -P asche.py"""
import bpy, os, numpy as np
D = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/Nachtjahre/Figuren')); r = np.random.default_rng(66)
def rauschen(n, g):
    a = r.random((g + 1, g + 1)); t = np.linspace(0, g, n, endpoint=False); i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f); y, x = f[:, None], f[None, :]
    return (a[i][:, i] * (1 - y) + a[i + 1][:, i] * y) * (1 - x) + (a[i][:, i + 1] * (1 - y) + a[i + 1][:, i + 1] * y) * x
def weich(a, k):
    for ax in (0, 1):
        for _ in range(2): p = np.concatenate([np.repeat(a.take([0], ax), k + 1, ax), a, np.repeat(a.take([-1], ax), k, ax)], ax); c = np.cumsum(p, ax); w = 2 * k + 1; a = (c.take(range(w, c.shape[ax]), ax) - c.take(range(0, c.shape[ax] - w), ax)) / w
    return a
for k in ('Orc_Male', 'Orc_Female'):
    b = bpy.data.images.load(f'{D}/T_Haut_{k}_farbe.png'); n = b.size[0]; a = np.empty(n * n * 4, 'f'); b.pixels.foreach_get(a); a = a.reshape(n, n, 4); l = a[..., :3] @ np.array([.30, .55, .15])
    falte = np.clip((weich(l, n // 110) - l) * 9, 0, 1); f = .55 * rauschen(n, 9) + .30 * rauschen(n, 40) + .15 * rauschen(n, 220); asche = (np.clip((f - .36) * 3.4, 0, 1) * (1 - falte * .85) * .86)[..., None]; hell = np.clip(l / max(np.percentile(l, 92), .01), 0, 1.1)[..., None]
    a[..., :3] = np.clip(hell * np.array([.36, .31, .30]) * (1 - asche) + np.array([.70, .68, .64]) * (.62 + .38 * hell) * asche, 0, 1)
    o = bpy.data.images.new('A', n, n); o.pixels.foreach_set(a.ravel()); o.filepath_raw = f'{D}/T_Haut_{k}_Asche_farbe.png'; o.file_format = 'PNG'; o.save(); print('ASCHE', k, n, a.mean((0, 1)))
