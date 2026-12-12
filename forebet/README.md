# Forebet-Auswahl

Eine eigene Sache neben dem System „Spielbild“. Sie gehört **nicht** zu `spielbild/SPIELBILD.md`,
ändert daran nichts und fließt in kein Spielbild und keinen Spielbild-Tipp ein. Angelegt auf Wunsch
des Nutzers am 12.12.2026 in einem eigenen Branch.

## Wozu

Der Nutzer schickt die Forebet-Seite „1X2“ und/oder „Halbzeit/Endstand“ eines Spieltags als PDF
(Safari → Teilen → „Als PDF sichern“, Seite vorher bis ganz unten laden). Daraus werden die Spiele
herausgesucht, auf die eine der Regeln passt – nur 1. und 2. Ligen, ohne Jugend- und Frauenfußball.
Am meisten sagt die Auswahl, wenn beide Seiten desselben Spieltags vorliegen.

```
python3 forebet/auswahl.py PFAD/1X2.pdf PFAD/HALBZEIT-ENDSTAND.pdf
```

Die Ausgabe ist eine fertige Tabelle: zuerst die Sieg-Wetten, dann die schwächeren BTTS-Hinweise,
jeweils mit der Zahl, wie oft die Wette bisher aufging. Antwort an den Nutzer auf Deutsch, einfach,
ohne eigene Zählungen unter Forebets Angaben zu mischen.

## Regeln aus „Halbzeit/Endstand“ (Stand 12.12.2026)

Gezählt auf 1.858 beendeten Spielen aus 1. und 2. Ligen, 9 Spieltage (24.11.–08.12.2026).

**Sieg-Wetten** – Forebet tippt Halbzeit/Endstand 1/1 oder 2/2 mit hoher Prozentzahl:

| Forebet tippt | Wette | Trifft | Spiele |
|---|---|---|---|
| 1/1 ab 28 % | Heimsieg | 74 von 100 | 97 |
| 1/1 ab 30 % | Heimsieg | 78 von 100 | 76 |
| 1/1 ab 32 % | Heimsieg | 80 von 100 | 56 |
| 2/2 ab 28 % | Auswärtssieg | 67 von 100 | 69 |
| 2/2 ab 32 % | Auswärtssieg | 80 von 100 | 41 |
| 2/2 ab 33 % | Auswärtssieg | 86 von 100 | 37 |

Unter 28 % gewinnt bei 1/1 das Heimteam nur in 55 von 100, bei 2/2 der Gast in 43 von 100.
Jede Stufe einzeln gezählt (gründliche Auswertung in **`berichte/htft.md`**): Der Sprung liegt bei
32 % (1/1 → Heimsieg 80, 2/2 → Auswärtssieg 80 von 100); von 28 bis 31 % sind es erst 66 und 46.
X/1, X/2 und X/X taugen nicht für Sieg-Wetten (50, 36 und 35 von 100, bei jeder Prozentzahl).

**BTTS-Hinweise** – schwächer, kleine Gruppen, schwanken zwischen den Spieltagen:

| Forebet tippt | Wette | Trifft | Spiele |
|---|---|---|---|
| 2/X | BTTS Ja | 68 von 100 | 60 |
| 2/2 unter 25 % | BTTS Ja | 62 von 100 | 134 |
| 1/1 unter 20 % | BTTS Ja | 60 von 100 | 97 |
| 1/1 ab 28 % mit getipptem Gast-Tor (2:1, 3:1 …) | BTTS Nein | 67 von 100 | 49 |
| X/X mit getipptem 0:0 | BTTS Nein | 62 von 100 | 99 |

Die Zahlen zeigen, wie oft etwas eintraf – nicht, ob sich die Wette bei der Quote lohnt. Quoten
wertet diese Auswahl nicht aus (Nutzer: „Quote brauchst du nicht“).

## Was nicht hält

Gründliche Auswertung der Seite „Beide treffen“ in **`berichte/btts.md`** (2.730 Spiele aus 1. und
2. Ligen): Die Ja-Zahl stimmt im Einzelnen kaum (Ja 22 → beide treffen 44, Ja 86 → 57 von 100). Nur
bei Ja 60–69 % schlägt sie aus (62 von 100; ohne klaren Favoriten auf der 1X2-Seite 65), ab 70 %
fällt es wieder auf 51. Nichts kommt stabil über rund 65 von 100.

Geprüft auf allen Spielen (4.095 „Halbzeit/Endstand“, 5.742 „Beide treffen“), Regeln in frühen
Spieltagen gesucht und an späten geprüft: Für BTTS Ja/Nein gibt es auf den Forebet-Seiten kein
starkes stabiles Muster (Ja ab 63 % → 59 von 100; getippt 0:0 → Nein 58 von 100; Ja ab 90 % →
72 von 100 bei nur 101 Spielen und fällt später ab). Der exakte Halbzeit/Endstand trifft höchstens
bei 1/1 brauchbar oft ein (45 von 100, ab 20 % 49 von 100); X/X 19, X/1 17, X/2 13 von 100.
Forebet tippt Halbzeit-Remis zu oft (56 von 100 getippt, 40 von 100 tatsächlich).

## 1X2-Seite (ausgewertet 12.12.2026, auf das Ja des Nutzers in die Auswahl aufgenommen)

Die gründliche Auswertung steht in **`berichte/1x2.md`** (erzeugt von `analyse_1x2.py`, bei jedem
Lauf neu aus den Daten). Gezählt auf 3.152 beendeten Spielen aus 1. und 2. Ligen, 17 Spieltage
(24.11.–12.12.2026, ohne 01.12. und 02.12.). Das Wichtigste:

- Die Seite zeigt drei Prozentzahlen (1 · X · 2, zusammen 100). Der Tipp ist immer die größte, das
  getippte Ergebnis sagt denselben Sieger – die Zeile enthält nur eine Auskunft: die drei Zahlen.
- Forebets Heim-Zahl ist durchgehend zu niedrig (im Schnitt 8 Punkte), die X-Zahl zu hoch (6), die
  Gast-Zahl leicht zu hoch (3). Sieht Forebet beide gleichauf, gewinnt das Heimteam 42, der Gast 27
  von 100.
- Sieg-Wetten: unter 60 % keine (Heim-Tipps 54, Gast-Tipps 40 von 100). 63–67 %: Heim 70, Gast 66.
  Der eigentliche Sprung liegt bei 68 %: Heim 87, Gast 80 von 100.
- Gegenprobe mit „Halbzeit/Endstand“ (1.755 Spiele auf beiden Seiten): Tipp ab 60 % und 1/1 bzw.
  2/2 ab 28 % → Heim 80, Gast 70 von 100; ohne → Heim 59, Gast 52.
- Unentschieden taugt nicht als Wette (X-Tipp 33 von 100; öfter gewinnt dann das Heimteam, 41).
  BTTS lässt sich aus dieser Seite nicht lesen (nichts stabil über gut 60 von 100).

In der Auswahl gelten die Stufen 63 / 66 / 68 / 70 % (`SIEG` in `regeln.py`), jeweils als „ab“.
Liegen beide Seiten eines Spieltags vor, zeigt die Auswahl bei jedem Spiel mit getipptem Sieger ab
60 %, ob Halbzeit/Endstand ihn stützt (1/1 bzw. 2/2 ab 28 %) oder nicht, mit der passenden Zahl.

## Aufbau des Programms

Jede Datei hat genau eine Aufgabe. Von unten nach oben:

| Datei | Aufgabe |
|---|---|
| `seiten.py` | **Beschreibung** der drei Forebet-Seiten: welche Spalte wo steht, welche Werte ein Spiel hat. Ändert Forebet das Seitenbild, wird hier eine Zahl geändert. |
| `parser.py` | **Lesen**: PDF-Export → Spiele, nach der Beschreibung aus `seiten.py`. |
| `ligen.py` | **Welche Spiele zählen**: 1./2. Liga, ohne Jugend und Frauen. |
| `daten.py` | **Datensätze**: laden, abgeleitete Angaben ergänzen, Seiten verknüpfen, speichern. |
| `zahlen.py` | **Zählen**: Treffer von 100, getrennt nach früheren und späteren Spieltagen. |
| `regeln.py` | **Die Regeln der Auswahl** als Liste (Sieg-Stufen, beide Seiten zusammen, BTTS-Hinweise). |
| `bericht.py` | **Bericht-Bausteine**: Abschnitt, Merksatz, Tabelle → Markdown oder HTML. |
| `analyse.py` | **Gerüst der Analysen**: die Spiele einer Seite, Helfer für Texte, Bericht schreiben. |

Darauf sitzen die Aufrufe:

| Aufruf | Zweck |
|---|---|
| `python3 forebet/auswahl.py PDF …` | Spieltag → ausgewählte Spiele mit Wette und bisheriger Trefferzahl |
| `python3 forebet/aufnehmen.py PDF …` | beendete Spieltage in die Daten aufnehmen, ohne Doppelte |
| `python3 forebet/zaehlen.py` | alle Regeln nachzählen, früher / später |
| `python3 forebet/analyse_1x2.py [--html DATEI]` | gründliche Analyse der 1X2-Seite → `berichte/1x2.md` (und HTML-Vorlage) |
| `python3 forebet/analyse_htft.py [--html DATEI]` | dasselbe für „Halbzeit/Endstand“ → `berichte/htft.md` |
| `python3 forebet/analyse_btts.py [--html DATEI]` | dasselbe für „Beide treffen“ → `berichte/btts.md` |
| `node forebet/html_zu_pdf.js VORLAGE.html ZIEL.pdf` | HTML-Vorlage → PDF (braucht Playwright) |
| `python3 forebet/pruefen.py [ORDNER_MIT_PDFS]` | Selbsttest: Daten, Ligen, Regeln, die drei Berichte; mit Ordner: alle PDFs neu lesen und mit den Daten vergleichen |

Daten und Berichte:

| Datei | Inhalt |
|---|---|
| `daten/htft.json` | 4.095 beendete Spiele der Seite „Halbzeit/Endstand“ (9 Spieltage) |
| `daten/btts.json` | 5.742 beendete Spiele der Seite „Beide treffen“ (16 Spieltage) – aufbewahrt, von der Auswahl nicht benutzt |
| `daten/x12.json` | 6.536 beendete Spiele der Seite „1X2“ (17 Spieltage, 24.11.–12.12.2026) |
| `berichte/1x2.md`, `htft.md`, `btts.md` | die drei gründlichen Analysen, aus den Daten erzeugt – alle gleich aufgebaut: vorn „So liest du eine Zeile“, dann die Begründung, hinten die Grenzen |

## Ablauf, wenn der Nutzer eine Seite schickt

1. Seite eines **kommenden** Spieltags: `auswahl.py` laufen lassen, Tabelle ausgeben.
2. Seite eines **beendeten** Spieltags: erst `aufnehmen.py` (die Daten wachsen), dann `zaehlen.py`
   ansehen und die drei Analysen (`analyse_1x2.py`, `analyse_htft.py`, `analyse_btts.py`) neu laufen lassen. Verschieben sich die Zahlen deutlich, das dem
   Nutzer sagen; an den Regeln in `regeln.py` wird nur auf sein Ja hin etwas geändert.
3. Meldet der Parser „nicht lesbar“ oder auffällig wenige Spiele, ist der Export unvollständig
   oder Forebet hat das Seitenbild geändert – dem Nutzer sagen, nicht raten.

4. Nach jeder Änderung an `parser.py` oder `seiten.py`: `pruefen.py` mit dem Ordner der PDFs laufen
   lassen – jedes Spiel muss wieder genau so gelesen werden, wie es im Datensatz steht.

Braucht `pdftotext` (poppler-utils). Kein Schlüssel, kein Netzwerk.
