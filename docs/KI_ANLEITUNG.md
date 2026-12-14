# Dein eigenes Auto mit KI erstellen

Im Repo sind **keine Audi-Originaldateien und keine Pressefotos**. Jeder erstellt sein Bild selbst, z. B. mit ChatGPT, Gemini oder Midjourney.

## Was das Bild braucht
- Dein Modell in **Dreiviertel-Ansicht von vorne rechts** (wie das Original im Ring), ganzes Auto im Bild, nichts abgeschnitten.
- Querformat, etwa 3:2 bis 16:10, mindestens 1200 px breit.
- **Einfarbiger Hintergrund** – am besten knallgrün, dann klappt das Freistellen am saubersten.
- Deine Lackfarbe, Felgen, Optikpaket (schwarz/Chrom), Lichtform.

## Beispiel-Prompt
> Fotorealistisches Studiobild eines Audi Q5 (Typ FY, Baujahr 2019) in Navarrablau metallic, Optikpaket schwarz (schwarzer Grill, schwarze Fensterleisten, schwarze Dachreling, schwarze Spiegelkappen), schwarze 5-Arm-Felgen, Scheinwerfer an. Dreiviertelansicht von vorne rechts, leicht erhöhte Kamera, das ganze Auto im Bild mit etwas Rand. Hintergrund komplett einfarbig grün (#00FF00), keine Spiegelung, kein Schatten, keine Schrift.

Danach ggf. nachbessern: „Dachreling auch schwarz“, „Felgen dunkler“, „etwas mehr Rand oben“.

## Hintergrund-Varianten
| Bild | Option |
|---|---|
| grüner Hintergrund | `--hintergrund gruen` (empfohlen) |
| weißer Hintergrund | `--hintergrund weiss` |
| dunkles Studio / Verlauf | `--hintergrund auto` (Standard; schwarze Reifen am dunklen Boden können fehlen → `--toleranz` kleiner) |
| PNG mit Transparenz (z. B. remove.bg) | `--hintergrund keiner` |
| alles andere | eigene Maske malen (weiß = Auto) und `--maske maske.png` |

Immer erst `preview` anschauen, dann `build`.
