# Forebet „Halbzeit/Endstand“ – Bericht mit Quoten

Eine eigene Sache neben dem System „Spielbild“. Sie gehört **nicht** zu `spielbild/SPIELBILD.md`,
ändert daran nichts und fließt in kein Spielbild und keinen Spielbild-Tipp ein. Angelegt auf Wunsch
des Nutzers am 12.12.2026 in einem eigenen Branch.

## Das Programm

In diesem Ordner gibt es genau ein Programm (Nutzer 12.12.2026: „Dieses Programm als einziges im
Branch“):

```
python3 forebet/htft.py                      Bericht aus den vorhandenen Daten
python3 forebet/htft.py SPIELTAG.pdf …       erst diese Spieltage aufnehmen, dann der Bericht
python3 forebet/htft.py … --pdf ZIEL.pdf     Ziel des PDF (sonst ausgabe/Forebet_Halbzeit-Endstand.pdf)
python3 forebet/htft.py … --html ZIEL.html   nur die HTML-Vorlage, kein PDF
```

Der Nutzer schickt die Forebet-Seiten „Halbzeit/Endstand“ und „Beide treffen“ **beendeter**
Spieltage als PDF (Safari → Teilen → „Als PDF sichern“, Seite vorher bis ganz unten laden). Das
Programm nimmt die beendeten Spiele in die Daten auf (ohne Doppelte) und schreibt den Bericht als
PDF. „Halbzeit/Endstand“ liefert die Prognosen, „Beide treffen“ desselben Spieltags die Quoten
für die BTTS-Wetten; fehlt sie, fehlt für diesen Tag nur die BTTS-Bilanz.

## Was der Bericht zeigt

Je HT/FT-Prognose von Forebet (X/X, X/1, X/2, 1/1, 2/2 …), was wirklich herauskam – nur 1. und
2. Ligen, ohne Jugend- und Frauenfußball:

1. Je Prognose: Halbzeit richtig, Endstand richtig, beides richtig, BTTS, über 2,5 Tore
2. X/X im Detail: nach Prozentzahl und nach getipptem Ergebnis
3. 1/1 und 2/2 nach Prozentstufen und nach getipptem Ergebnis (Nutzer 12.12.2026: „Bei 1/1 oder
   2/2 mit welchem Ergebnis bitte das auch immer anführen“) – Ergebnisse mit weniger als 10 Spielen
   stehen zusammen als „andere“
4. Je exaktem Prozentwert (13 bis 40+) für 1/1, 2/2 und X/X
5. X/1, X/2 und die Wende-Tipps
6. Der Pausenstand: was aus Führung, Remis und Rückstand des getippten Siegers wurde
7. BTTS Ja und BTTS Nein je Prognose, nach Prozent und nach getipptem Ergebnis, mit Quote und Bilanz (Nutzer 12.12.2026: „BTTS aus X/X
   oder 1/1 2/2 … oder BTTS No hast du nicht gerechnet“)
8. Die Gegenrichtung (Nutzer 12.12.2026: „wo wäre die Gegenrichtung … und was tatsächlich
   rauskommt, ob Sieg Heim, Auswärts oder BTTS yes or no“): je Prognose und getipptem Ergebnis, wie
   oft das Gegenteil kam – beim Endstand als einfache Sieg-Wette (Heimsieg statt getipptem Gast,
   Auswärtssieg statt getipptem Heimteam; keine doppelte Chance, Nutzer 15.12.2026: „davon war nie
   die Rede“), bei BTTS Ja statt Nein und umgekehrt, in der früheren und späteren Hälfte der
   Spieltage, mit der Mindestquote (100 / Trefferzahl). Für die Gegenwette steht auf den
   Forebet-Seiten keine Quote – eine Bilanz in Einheiten gibt es dafür deshalb nicht
9. „Was du daraus holen kannst“ (vor dem Spiel · zur Pause · gegen Forebet) und die Einordnung

**Mit Quoten** (Nutzer 12.12.2026: „Ja mit Quoten, und als pdf“): Jede Tabelle zeigt die
Durchschnittsquote, die Bilanz in Einheiten und den Gewinn oder Verlust je 100 Einsatz. Die Quote
ist die der Forebet-Seite (Spalte „Koeff.“ = Quote für Forebets HT/FT-Tipp). Gerechnet wird
1 Einheit je Tipp; ein Treffer bringt Quote − 1, sonst −1. Trefferzahlen gelten für alle Spiele,
die Bilanz nur für die Spiele, bei denen die Quote auf der Seite steht.

Die Quote für BTTS steht auf der Seite „Beide treffen“ – und dort nur für die Seite, die Forebet
tippt (Ja oder Nein). Die Bilanz „BTTS Ja“ zählt deshalb nur Spiele, bei denen Forebet dort Ja
tippt, „BTTS Nein“ nur die mit Tipp Nein.

Alle Zahlen und Sätze des Berichts entstehen bei jedem Lauf neu aus den Daten. Die Zeile „Spielen“
(X/X ab 17 % mit getipptem 1:1 oder 2:2) ist auf denselben Spielen gefunden, auf denen sie gezählt
ist – ob sie hält, zeigen erst neue Spieltage. Ihre Grenzen stehen oben in `htft.py`
(`XX_AB`, `XX_ERGEBNISSE`) und werden nur auf das Ja des Nutzers hin geändert.

## Dateien

| Datei | Aufgabe |
|---|---|
| `htft.py` | **das Programm**: Spieltage aufnehmen, zählen, Bericht schreiben |
| `seiten.py` | Beschreibung der Forebet-Seiten: welche Spalte wo steht |
| `parser.py` | liest den PDF-Export nach dieser Beschreibung |
| `ligen.py` | welche Spiele zählen: 1./2. Liga, ohne Jugend und Frauen |
| `daten.py` | Datensatz laden, abgeleitete Angaben ergänzen, speichern |
| `html_zu_pdf.js` | HTML-Vorlage → PDF (wird von `htft.py` aufgerufen) |
| `daten/htft.json` | 4.095 beendete Spiele der Seite „Halbzeit/Endstand“ mit Quote (9 Spieltage, 24.11.–08.12.2026), davon 1.858 aus 1. und 2. Ligen |
| `daten/btts.json` | 5.742 beendete Spiele der Seite „Beide treffen“ mit Quote (16 Spieltage) – daraus kommen die BTTS-Quoten |
| `daten/x12.json` | früher aufgenommene Spiele der Seite „1X2“ – aufbewahrt, vom Programm nicht benutzt |

## Hinweise

- Meldet das Programm bei einer Datei auffällig wenige Spiele oder viele „nicht
  beendet/unvollständig“, ist der Export unvollständig oder Forebet hat das Seitenbild geändert –
  dem Nutzer sagen, nicht raten.
- Antwort an den Nutzer auf Deutsch, einfach und kurz; das PDF ist die Ausgabe.
- Braucht `pdftotext` (poppler-utils) und für das PDF Node mit Playwright. Kein Schlüssel, kein
  Netzwerk.
