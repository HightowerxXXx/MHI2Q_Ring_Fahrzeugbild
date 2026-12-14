#!/usr/bin/env python3
"""MHI2Q Ring-Fahrzeugbild – Werkzeug

Das Auto im Hauptmenü-Ring (MIB2 High) ist ein einzelnes PNG in
MAINWIZARD_<Modell>.kzb (Q5 FY: MAINWIZARD_AU426.kzb, 311x220 RGBA,
premultiplied alpha). Es wird an derselben Stelle ersetzt, die Datei
behaelt ihre Groesse.

Befehle:
  python ring_tool.py info     MAINWIZARD_AU426.kzb
  python ring_tool.py extract  MAINWIZARD_AU426.kzb ring_original.png
  python ring_tool.py build    MAINWIZARD_AU426.kzb mein_auto.png NEU/MAINWIZARD_AU426.kzb [Optionen]
  python ring_tool.py preview  mein_auto.png vorschau.png [Optionen]

Optionen fuer build/preview:
  --hintergrund auto|gruen|weiss|keiner   Freistellen (Standard: auto)
                       keiner = Bild hat schon Transparenz
  --toleranz 0.12      wie stark sich das Auto vom Hintergrund abheben muss
  --maske maske.png    eigene Maske (weiss = Auto, schwarz = weg), ueberschreibt Freistellen
  --rand 4             Abstand zum Bildrand in Pixeln
  --groesse 311x220    nur noetig, wenn dein Modell eine andere Bildgroesse hat
"""
import io, struct, sys, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SIG = b'\x89PNG\r\n\x1a\n'

def find_pngs(d):
    """alle eingebetteten PNGs: (offset, laenge, breite, hoehe, farbtyp)"""
    out = []; i = d.find(SIG)
    while i >= 0:
        w, h = struct.unpack('>II', d[i+16:i+24]); ct = d[i+25]
        e = d.find(b'IEND', i)
        if e > 0: out.append((i, e + 8 - i, w, h, ct))
        i = d.find(SIG, i + 1)
    return out

def find_ring(d, size):
    hits = [p for p in find_pngs(d) if (p[2], p[3]) == size and p[4] == 6]
    if not hits:
        sys.exit(f'Kein {size[0]}x{size[1]}-RGBA-Bild in der Datei gefunden. Mit "info" nachsehen und --groesse angeben.')
    if len(hits) > 1:
        print('Achtung: mehrere passende Bilder, nehme das erste:', [hex(h[0]) for h in hits])
    return hits[0]

def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def cutout(img, mode, tol, maskfile):
    """liefert RGBA float (nicht premultiplied)"""
    im = img.convert('RGBA'); a = np.asarray(im).astype(np.float32) / 255
    rgb = a[..., :3]
    if maskfile:
        m = Image.open(maskfile).convert('L').resize(im.size)
        al = np.asarray(m.filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32) / 255
        return np.dstack([rgb, al])
    if mode == 'keiner':
        return a
    H, W = rgb.shape[:2]
    if mode == 'gruen': bg = np.array([0, 1, 0], np.float32)
    elif mode == 'weiss': bg = np.array([1, 1, 1], np.float32)
    else:  # auto: Randpixel = Hintergrund (Verlauf erlaubt: pro Zeile Mittel der beiden Raender)
        k = max(4, W // 100)
        row = (rgb[:, :k].mean(1) + rgb[:, -k:].mean(1)) / 2
        bg = row[:, None, :]
    dist = np.sqrt(((rgb - bg) ** 2).sum(2))
    fg = dist > tol
    # Loecher schliessen: alles, was nicht vom Rand aus erreichbar ist, gehoert zum Auto
    m = Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    flood = m.copy()
    for xy in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1)]:
        if flood.getpixel(xy) == 0: ImageDraw.floodfill(flood, xy, 128)
    solid = (np.asarray(flood) != 128).astype(np.uint8) * 255
    al = np.asarray(Image.fromarray(solid).filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32) / 255
    if mode == 'gruen':  # gruenen Saum entfernen
        g = rgb[..., 1]; lim = np.maximum(rgb[..., 0], rgb[..., 2])
        rgb = rgb.copy(); rgb[..., 1] = np.minimum(g, lim + 0.02)
    return np.dstack([rgb, al])

def fit(rgba, size, margin):
    al = rgba[..., 3]; ys, xs = np.where(al > 0.02)
    if len(xs) == 0: sys.exit('Freistellen hat nichts uebrig gelassen – --toleranz kleiner oder --maske nutzen.')
    crop = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
    crop[..., :3] *= crop[..., 3:]                       # premultiplied vor dem Skalieren
    W, H = size; h, w = crop.shape[:2]
    s = min((W - 2 * margin) / w, (H - 2 * margin) / h)
    nw, nh = max(1, round(w * s)), max(1, round(h * s))
    small = Image.fromarray((crop * 255 + .5).clip(0, 255).astype(np.uint8), 'RGBA').resize((nw, nh), Image.LANCZOS)
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    canvas.paste(small, ((W - nw) // 2, (H - nh) // 2))
    return np.asarray(canvas).copy()                     # premultiplied uint8

def encode(pm, limit):
    for bits in (8, 7, 6, 5, 4):
        q = pm.copy(); sh = 8 - bits
        if sh: q[..., :3] = ((q[..., :3] >> sh) << sh) | (q[..., :3] >> (8 - sh))
        q[..., :3] = np.minimum(q[..., :3], q[..., 3:])   # premultiplied: Farbe <= Alpha
        b = io.BytesIO(); Image.fromarray(q, 'RGBA').save(b, 'PNG', optimize=True, compress_level=9)
        if limit is None or len(b.getvalue()) <= limit:
            if bits < 8: print(f'Hinweis: Farbtiefe auf {bits} Bit reduziert, damit es passt.')
            return b.getvalue()
    sys.exit('Bild passt auch mit reduzierter Farbtiefe nicht in den Platz. Weniger Details/Rauschen im Bild verwenden.')

def preview_png(pm, out):
    p = pm.astype(np.float32) / 255; bg = np.array([0.08, 0.085, 0.10])
    c = p[..., :3] + bg * (1 - p[..., 3:])
    h, w = c.shape[:2]
    Image.fromarray((c * 255).clip(0, 255).astype(np.uint8)).resize((w * 3, h * 3), Image.LANCZOS).save(out)
    print('Vorschau:', out)

def parse_size(s):
    w, h = s.lower().split('x'); return int(w), int(h)

def main():
    ap = argparse.ArgumentParser(description='MHI2Q Ring-Fahrzeugbild')
    ap.add_argument('cmd', choices=['info', 'extract', 'build', 'preview'])
    ap.add_argument('args', nargs='*')
    ap.add_argument('--hintergrund', default='auto', choices=['auto', 'gruen', 'weiss', 'keiner'])
    ap.add_argument('--toleranz', type=float, default=0.12)
    ap.add_argument('--maske')
    ap.add_argument('--rand', type=int, default=4)
    ap.add_argument('--groesse', default='311x220')
    a = ap.parse_args(); size = parse_size(a.groesse)

    if a.cmd == 'info':
        d = open(a.args[0], 'rb').read()
        print('Kopf:', d[:4], 'Laenge laut Kopf:', struct.unpack('>I', d[4:8])[0], 'Datei:', len(d))
        for o, l, w, h, ct in find_pngs(d):
            mark = '  <- Ring-Bild?' if (w, h) == size and ct == 6 else ''
            if w >= 150: print(f'  {hex(o):>10}  {w}x{h}  Typ {ct}  {l} B{mark}')
    elif a.cmd == 'extract':
        d = open(a.args[0], 'rb').read(); o, l, *_ = find_ring(d, size)
        open(a.args[1], 'wb').write(d[o:o + l]); print('gespeichert:', a.args[1], '(premultiplied alpha)')
    elif a.cmd == 'preview':
        pm = fit(cutout(Image.open(a.args[0]), a.hintergrund, a.toleranz, a.maske), size, a.rand)
        preview_png(pm, a.args[1])
    elif a.cmd == 'build':
        src, img, out = a.args
        d = bytearray(open(src, 'rb').read())
        if d[:4] != b'.KZB': sys.exit('Keine .kzb-Datei')
        o, l, *_ = find_ring(d, size)
        pm = fit(cutout(Image.open(img), a.hintergrund, a.toleranz, a.maske), size, a.rand)
        png = encode(pm, l)
        d[o:o + l] = png + b'\0' * (l - len(png))       # gleicher Platz, Dateigroesse bleibt
        open(out, 'wb').write(d)
        print(f'fertig: {out} ({len(d)} Bytes, Bild {len(png)}/{l} B)')
        preview_png(pm, out.rsplit('.', 1)[0] + '_vorschau.png')

if __name__ == '__main__':
    main()
