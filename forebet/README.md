# Forebet-Auswahl

Eine eigene Sache neben dem System „Spielbild“. Sie gehört **nicht** zu `spielbild/SPIELBILD.md`,
ändert daran nichts und fließt in kein Spielbild und keinen Spielbild-Tipp ein. Angelegt auf Wunsch
des Nutzers am 12.12.2026 in einem eigenen Branch.

## Wozu

Der Nutzer schickt die Forebet-Seiten eines Spieltags als PDF – „1X2“, „Halbzeit/Endstand“, „Beide
treffen“, am besten alle drei (Safari → Teilen → „Als PDF sichern“, Seite vorher bis ganz unten
laden). Zurück bekommt er eine kurze Liste: Spiel → Wette. Was nicht auf der Liste steht, wird nicht
gespielt. Nur 1. und 2. Ligen, ohne Jugend- und Frauenfußball.

```
python3 forebet/auswahl.py PFAD/1X2.pdf PFAD/HALBZEIT-ENDSTAND.pdf PFAD/BEIDE-TREFFEN.pdf
```

Der Nutzer will es **einfach und eindeutig** (12.12.2026: „Ich weiß nicht mal was ich spielen soll
… eindeutig was gespielt werden kann ganz einfach“): im Chat nur die Liste und ein, zwei Sätze –
keine Analysen, keine Tabellenfluten, keine eigenen Zählungen unter Forebets Angaben gemischt.

## Die Regeln (Stand 12.12.2026) – stehen in `regeln.py`

| Seite | Forebet zeigt | Wette | Ging bisher auf | Spiele |
|---|---|---|---|---|
| 1X2 | Tipp 1, Heim-Zahl 68 oder höher | Heimsieg | 87 von 100 | 52 |
| 1X2 | Tipp 2, Gast-Zahl 68 oder höher | Auswärtssieg | 80 von 100 | 49 |
| Halbzeit/Endstand | Tipp 1/1, Zahl 32 oder höher | Heimsieg | 80 von 100 | 56 |
| Halbzeit/Endstand | Tipp 2/2, Zahl 32 oder höher | Auswärtssieg | 80 von 100 | 41 |
| Beide treffen (schwächer) | Ja-Zahl 60 bis 69 | BTTS Ja | 62 von 100 | 468 |

- **★ Beide Seiten zeigen dieselbe Sieg-Wette** (1X2 ab 68 und 1/1 bzw. 2/2 ab 32): die besten
  Spiele – Heimsieg 83 von 100 (23 Spiele), Auswärtssieg 93 von 100 (15 Spiele). Kleine Gruppen.
- **BTTS Ja** wird nur gespielt, wenn die 1X2-Seite keinen klaren Favoriten zeigt (Heim- und
  Gast-Zahl weniger als 25 auseinander): dann 65 von 100 (312 Spiele); mit klarem Favoriten 53.
  Fehlt die 1X2-Seite, gilt die Ja-Zahl allein (62 von 100).
- **Nicht spielen:** Unentschieden; X/1, X/2, X/X; Sieg-Tipps unter den Grenzen; BTTS Nein; BTTS Ja
  unter 60 oder ab 70.

Die Grenzen sind die Stellen, an denen die Trefferzahl springt (1X2: 63–67 % erst 70 / 66 von 100;
Halbzeit/Endstand: 28–31 % erst 66 / 46). Die Begründung steht in den drei gründlichen Analysen
`berichte/1x2.md`, `berichte/htft.md`, `berichte/btts.md` – zum Nachschlagen, nicht für den Chat.
`spielzettel.py` druckt die Regeln als eine Seite (PDF für den Nutzer).

Die Zahlen zeigen, wie oft etwas eintraf – nicht, ob sich die Wette bei der Quote lohnt. Quoten
wertet diese Auswahl nicht aus (Nutzer: „Quote brauchst du nicht“). Die Regeln sind auf denselben
Spielen gefunden, auf denen sie gezählt sind; ob sie halten, zeigen erst neue Spieltage.

## Aufbau des Programms

Jede Datei hat genau eine Aufgabe. Von unten nach oben:

| Datei | Aufgabe |
|---|---|
| `seiten.py` | **Beschreibung** der drei Forebet-Seiten: welche Spalte wo steht, welche Werte ein Spiel hat. Ändert Forebet das Seitenbild, wird hier eine Zahl geändert. |
| `parser.py` | **Lesen**: PDF-Export → Spiele, nach der Beschreibung aus `seiten.py`. |
| `ligen.py` | **Welche Spiele zählen**: 1./2. Liga, ohne Jugend und Frauen. |
| `daten.py` | **Datensätze**: laden, abgeleitete Angaben ergänzen, Seiten verknüpfen, speichern. |
| `zahlen.py` | **Zählen**: Treffer von 100, getrennt nach früheren und späteren Spieltagen. |
| `regeln.py` | **Die Regeln der Auswahl**: fünf einfache Regeln, die Grenzen als Konstanten oben. |
| `bericht.py` | **Bericht-Bausteine**: Abschnitt, Merksatz, Tabelle → Markdown oder HTML. |
| `analyse.py` | **Gerüst der Analysen**: die Spiele einer Seite, Helfer für Texte, Bericht schreiben. |

Darauf sitzen die Aufrufe:

| Aufruf | Zweck |
|---|---|
| `python3 forebet/auswahl.py PDF …` | Spieltag → kurze Liste „Spiel → Wette“ (Sieg-Wetten, dann BTTS Ja) |
| `python3 forebet/spielzettel.py [--html DATEI]` | die Regeln auf einer Seite (Text; mit `--html` Vorlage fürs PDF) |
| `python3 forebet/aufnehmen.py PDF …` | beendete Spieltage in die Daten aufnehmen, ohne Doppelte |
| `python3 forebet/zaehlen.py` | die fünf Regeln nachzählen, früher / später |
| `python3 forebet/analyse_1x2.py [--html DATEI]` | gründliche Analyse der 1X2-Seite → `berichte/1x2.md` (und HTML-Vorlage) |
| `python3 forebet/analyse_htft.py [--html DATEI]` | dasselbe für „Halbzeit/Endstand“ → `berichte/htft.md` |
| `python3 forebet/analyse_btts.py [--html DATEI]` | dasselbe für „Beide treffen“ → `berichte/btts.md` |
| `node forebet/html_zu_pdf.js VORLAGE.html ZIEL.pdf` | HTML-Vorlage → PDF (braucht Playwright) |
| `python3 forebet/pruefen.py [ORDNER_MIT_PDFS]` | Selbsttest: Daten, Ligen, Regeln, die drei Berichte; mit Ordner: alle PDFs neu lesen und mit den Daten vergleichen |

Daten und Berichte:

| Datei | Inhalt |
|---|---|
| `daten/htft.json` | 4.095 beendete Spiele der Seite „Halbzeit/Endstand“ (9 Spieltage) |
| `daten/btts.json` | 5.742 beendete Spiele der Seite „Beide treffen“ (16 Spieltage) |
| `daten/x12.json` | 6.536 beendete Spiele der Seite „1X2“ (17 Spieltage, 24.11.–12.12.2026) |
| `berichte/1x2.md`, `htft.md`, `btts.md` | die drei gründlichen Analysen, aus den Daten erzeugt – alle gleich aufgebaut: vorn „So liest du eine Zeile“, dann die Begründung, hinten die Grenzen |

## Ablauf, wenn der Nutzer eine Seite schickt

1. Seiten eines **kommenden** Spieltags: `auswahl.py` laufen lassen, die Liste ausgeben – kurz, ohne Analyse.
2. Seite eines **beendeten** Spieltags: erst `aufnehmen.py` (die Daten wachsen), dann `zaehlen.py`
   ansehen und die drei Analysen (`analyse_1x2.py`, `analyse_htft.py`, `analyse_btts.py`) neu laufen lassen. Verschieben sich die Zahlen deutlich, das dem
   Nutzer sagen; an den Regeln in `regeln.py` wird nur auf sein Ja hin etwas geändert.
3. Meldet der Parser „nicht lesbar“ oder auffällig wenige Spiele, ist der Export unvollständig
   oder Forebet hat das Seitenbild geändert – dem Nutzer sagen, nicht raten.

4. Nach jeder Änderung an `parser.py` oder `seiten.py`: `pruefen.py` mit dem Ordner der PDFs laufen
   lassen – jedes Spiel muss wieder genau so gelesen werden, wie es im Datensatz steht.

Braucht `pdftotext` (poppler-utils). Kein Schlüssel, kein Netzwerk.
