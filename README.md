# MHI2Q_Ring_Fahrzeugbild

Eigenes Auto im **Hauptmenü-Ring** des Audi MMI (MIB2 High / MHI2Q) – selbst gemacht statt gekauft.

> Teil 2 von 3: [MHI2Q_Startanimation](https://github.com/HightowerxXXx/MHI2Q_Startanimation) · **Ring-Fahrzeugbild** · MHI2Q_DriveSelect_Fahrzeug (folgt)

## Was es macht
Das Auto im Ring ist ein einzelnes Bild in `MAINWIZARD_AU426.kzb`. Das Werkzeug stellt dein KI-Bild frei, bringt es auf die richtige Größe und das richtige Format (premultiplied alpha) und setzt es an der Originalstelle ein. Die Datei bleibt gleich groß.

**Getestet:** Audi Q5 FY, MHI2Q, Firmware P5092. Andere Modelle: siehe `docs/FORMAT.md`.

## Voraussetzungen
- Root-Zugang zur Unit (SSH oder [mib2-toolbox](https://github.com/jilleb/mib2-toolbox))
- `<SD>` = Pfad deiner SD-Karte auf der Unit (je nach Slot unterschiedlich, z. B. mit `ls /net/mmx/fs/` nachsehen) – oder Dateien per scp nach `/tmp` kopieren
- PC mit Python 3 und `pip install -r requirements.txt`
- Ein eigenes Bild deines Autos → `docs/KI_ANLEITUNG.md`

## Ablauf
**1. Original von der Unit holen** (bleibt bei dir, kommt nicht ins Repo)
```sh
sh ring.sh export <SD>        # oder per scp: /eso/hmi/lsd/kzbs/HMISystemEvoHigh/MAINWIZARD_AU426.kzb
```

**2. Vorschau ansehen und bauen** (am PC)
```sh
python tools/ring_tool.py preview mein_auto.png vorschau.png --hintergrund gruen
python tools/ring_tool.py build   MAINWIZARD_AU426.kzb mein_auto.png neu/MAINWIZARD_AU426.kzb --hintergrund gruen
```

**3. Einspielen** (neue Datei + `ring.sh` auf SD oder per scp nach `/tmp`)
```sh
sh ring.sh install <SD>/neu/MAINWIZARD_AU426.kzb
```
Das Skript prüft Kopf und Größe, legt **einmalig** `MAINWIZARD_AU426.kzb.bak` an, kopiert, vergleicht und macht `sync`. Danach die Unit stromlos neu starten.

**Zurück zum Original:** `sh ring.sh restore` · **Stand:** `sh ring.sh status`

## Wichtig
- Immer aus der **eigenen** Original-Datei bauen (gleiche Firmware).
- Nach jedem Neustart ist `/mnt/app` wieder schreibgeschützt – das Skript macht `mount -uw /mnt/app` selbst.
- Keine Audi-Dateien oder Pressefotos ins Repo hochladen.

## Werkzeug
| Befehl | Zweck |
|---|---|
| `info datei.kzb` | alle eingebetteten Bilder, Ring-Bild markiert |
| `extract datei.kzb ring.png` | aktuelles Ring-Bild auslesen |
| `preview bild.png vorschau.png` | freigestellt + skaliert auf dunklem Grund ansehen |
| `build original.kzb bild.png neu.kzb` | neue kzb bauen (+ Vorschau) |

Optionen: `--hintergrund auto|gruen|weiss|keiner`, `--toleranz`, `--maske`, `--rand`, `--groesse`.

## Lizenz
MIT – Nutzung auf eigene Gefahr. Backup vorher, Änderungen an der Unit erfolgen auf eigenes Risiko.
