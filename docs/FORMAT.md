# Ring-Fahrzeugbild – Format

## Wo liegt das Bild?
- Datei: `/eso/hmi/lsd/kzbs/HMISystemEvoHigh/MAINWIZARD_<Modell>.kzb` (Q5 FY = **AU426**).
- `/eso` liegt auf `/mnt/app` → vor dem Schreiben `mount -uw /mnt/app`.
- Lose PNGs gibt es dafür nicht, das Bild ist in der Kanzi-Datei (`.kzb`) eingebettet.

## Das Bild
| Eigenschaft | Q5 FY (AU426) |
|---|---|
| Größe | 311 × 220 px |
| Format | PNG, RGBA (Farbtyp 6) |
| Alpha | **premultiplied** (Farbe bereits mit Alpha multipliziert, Farbe ≤ Alpha) |
| Platz in der Datei | genau so viele Bytes wie das Original-PNG (Q5: 74317 B) |

Ohne premultiplied alpha bekommt das Auto einen hellen Rand.

## Ersetzen
- Das neue PNG wird **an derselben Stelle** eingesetzt, der Rest wird mit Nullbytes aufgefüllt. Die `.kzb` behält ihre Größe, Verzeichnis und Header bleiben unverändert.
- Ist das PNG zu groß, reduziert `ring_tool.py` die Farbtiefe (8 → 7 → 6 … Bit), bis es passt. Bei 311×220 sieht man 7 oder 6 Bit praktisch nicht.
- Das Werkzeug sucht das Bild über die Größe (311×220, RGBA). Andere Modelle: `info` zeigt alle Bilder, dann `--groesse BxH`.

## Kanzi-Kopf
`.KZB` + Gesamtlänge (4 Byte, big endian) bei Offset 4. Da die Größe gleich bleibt, muss hier nichts angepasst werden.

## Getestet
- MHI2Q (MIB2 High), Firmware P5092, Audi Q5 FY – Bench-Unit.
