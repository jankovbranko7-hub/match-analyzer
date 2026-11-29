# Fünf-Regeln-System (System D) · Version 2.0 – ARCHIV (ersetzt am 30.11.2026 durch Version 2.1 ohne Regel 4, Wunsch des Nutzers)

System aus den fünf Wettsystemen der FootyStats-Seite, die der Nutzer am 29.11.2026 als PDF geschickt hat: Über/Unter 2,5 ·
Europa-League-Kater · Tore in der 1. Halbzeit · 0:0 zur Pause · Heim-xG-Vorteil. **System D wendet diese fünf Regeln so an, wie
sie in den PDFs stehen** – jede Regel ist ein Baustein, alle fünf laufen in einer Tagesliste zusammen.

Version 1.0 vom selben Tag („Mindestquoten-Check“) hatte die PDF-Regeln durch eine eigene Rechnung ersetzt; das war nicht der
Wunsch des Nutzers („Ich wollte, dass du ein passendes System mit diesen Dateien bildest“). Sie liegt in
`archiv/SYSTEM-D-1.0.md` und wird nicht mehr verwendet.

System D steht **neben** dem Sports-Mole-Check (System B) und dem Zahlen-Check (System C) und ändert dort nichts. Welches System
gilt, bestimmt der Nutzer mit seinem Auftrag: „System D …“ oder „Fünf-Regeln-System …“ = dieses System.

**Quoten:** System D verwendet Quoten (aus FootyStats) – die PDF-Regeln vergleichen ihre Prozentzahl mit der Quote. Im
Sports-Mole-Check bleiben Quoten ausgeschlossen.

## Die fünf Regeln

Alle Zahlen eines Teams stammen aus den Ligaspielen der laufenden Saison vor dem Spiel (dieselben Zahlen, die FootyStats auf der
Seite zeigt – der Abgleich mit den FootyStats-Werten ergab eine Übereinstimmung von 0,99).

**Regel 1 – Über/Unter 2,5** (PDF „Over/Under 2.5 System“)
- Combined % = Mittel aus „Anteil der Heimspiele des Heimteams mit 3+ Toren“ und „Anteil der Auswärtsspiele des Gastes mit 3+ Toren“.
- **Über 2,5**, wenn Combined % größer ist als die Wahrscheinlichkeit der Quote (100 geteilt durch die Quote für Über 2,5).
- Sonst **Unter 2,5**, wenn (100 − Combined %) größer ist als die Wahrscheinlichkeit der Quote für Unter 2,5.
- Festlegung, weil das PDF keine nennt: jedes Team mindestens 5 Spiele am Spielort.

**Regel 2 – Europa-League-Kater** (PDF „Europa League Hangover System“)
- Ein Team hat Europa League oder Conference League gespielt (ab der Ligaphase) und bestreitet höchstens 5 Tage später sein
  nächstes Ligaspiel → Wette auf den **Sieg des Gegners**.
- Kein Tipp, wenn auch der Gegner in den 5 Tagen davor Europa League oder Conference League gespielt hat.

**Regel 3 – Tor in der 1. Halbzeit** (PDF „First Half Goals System“)
- Combined % = Mittel aus „Anteil der Heimspiele des Heimteams mit Tor vor der Pause“ und „Anteil der Auswärtsspiele des Gastes
  mit Tor vor der Pause“.
- **Über 0,5 Tore 1. Halbzeit**, wenn Combined % größer ist als die Wahrscheinlichkeit der Quote.
- Festlegung wie bei Regel 1: jedes Team mindestens 5 Spiele am Spielort.

**Regel 4 – 0:0 zur Pause** (PDF „0-0 at HT Betting System“)
- Vor dem Spiel wird der **Kandidat** bestimmt: jedes Team mindestens 11 Saisonspiele; „AVG Goals“ (Mittel aus den Toren je Spiel
  in den Heimspielen des Heimteams und den Auswärtsspielen des Gastes) mindestens 2,50; kein Team mit 5 Spielen in Folge ohne
  eigenes Tor.
- Steht es zur Halbzeit **0:0** → **Über 1,5 Tore** oder (Empfehlung des PDFs) **asiatisch Über 1** (Geld zurück bei genau einem Tor).
- Den Blick auf frühere Direktvergleiche, den das PDF als Möglichkeit nennt und selbst gering gewichtet, macht System D nicht.

**Regel 5 – Heim-xG-Vorteil** (PDF „Home xG Advantage System“)
- Ab dem 11. Spieltag (jedes Team mindestens 10 Saisonspiele, mindestens 4 Spiele am Spielort mit xG).
- Die xG-Differenz des Heimteams in seinen Heimspielen ist größer als die xG-Differenz des Gastes in seinen Auswärtsspielen.
- Ist die Quote für 1X höher als die für X2 (1X ist der Außenseiter) → **Doppelte Chance 1X**.
- Ist 1X der Favorit → **1X** nur, wenn der xG-Abstand größer ist als der Quoten-Abstand (Quote X2 minus Quote 1X).

## Wie die fünf Regeln zusammenlaufen

1. **Eine Tagesliste für alle fünf Regeln.** Jede Regel steht für sich; jede Wette ist eine Einzelwette.
2. **Ligen:** alle 46 Vereinsligen des FootyStats-Abos, auf Wunsch nur die genannte Liga. (Die PDFs selbst nutzten Regel 1 in der
   MLS, Regel 3 in Brasilien, Regel 5 in den fünf großen Ligen Europas; Regel 2 und 4 überall.)
3. **Reihenfolge in der Liste:** Regel 1 und 3 nach dem größten „Vorteil laut Regel“ (Combined % minus Wahrscheinlichkeit der
   Quote), Regel 5 nach dem größten xG-Abstand, Regel 2 nach der niedrigsten Quote, Regel 4 nach den höchsten AVG Goals.
4. **Spiele mit drei oder mehr Regeln** stehen oben in einem eigenen Block. Das ist nur eine Übersicht: Im Rückblick waren
   Wetten, bei denen mehrere Regeln dasselbe Spiel anzeigen, nicht besser als die anderen (Abschnitt 9 der Prüfung).
5. **Einsatz:** immer dieselbe Einheit je Wette, wie in den PDFs („level stakes“). Eine Einheit = 1 % des Spielgeldes, das der
   Nutzer für sich festgelegt hat und verlieren kann. Keine Kombiwetten.
6. **Monatsgrenze:** Sind in einem Kalendermonat 10 Einheiten verloren, ist bis zum Monatsende Pause.
7. **Regel 4 mit Richtwert:** Das PDF nennt keine Quote. Die Liste zeigt je Kandidat, ab welcher Quote sich die Pausen-Wette nach
   der Prüfung lohnt (aus 20.612 Spielen mit 0:0 zur Halbzeit) – als Anhalt, nicht als Regel.

## Was die Prüfung über die Regeln sagt – kein Gewinnversprechen

Alle fünf Regeln wurden an 94.077 Ligaspielen (46 Ligen, 2020/21 bis 29.11.2026) nachgespielt, dazu je PDF dieselbe Liga und
derselbe Zeitraum (`system-d/pruefung-2026-11-29.md`). Ertrag je Einsatz zu den FootyStats-Quoten, älterer | neuerer Zeitraum:

- Regel 1 Über/Unter 2,5: **−6,5 % | −7,2 %** (PDF: +50,5 % und +66,6 %; Nachbau MLS: −7,8 % und +7,6 %)
- Regel 2 Kater: **−19,1 % | −17,1 %** (PDF: +25,7 %; Nachbau: −10,4 %)
- Regel 3 Tor 1. Halbzeit: **−3,6 % | −5,2 %** (PDF: +28,0 %; Nachbau Brasilien 2021: −20,3 %)
- Regel 4 0:0 zur Pause: nach einem 0:0 fallen bei „AVG Goals“ ab 2,50 in **44,3 % | 45,7 %** der Spiele noch 2+ Tore – nötig
  wäre eine Quote ab etwa 2,26 bzw. 2,19 (asiatisch Über 1: 1,52 bzw. 1,49). Quoten während des Spiels sind nicht geprüft.
- Regel 5 Heim-xG-Vorteil: **−6,0 % | −7,7 %** (PDF: +14,6 %; Nachbau: −5,5 %)

Die Gewinne aus den PDFs haben sich an keiner Stelle bestätigt. Wer nach System D spielt, muss damit rechnen, im Schnitt zu
verlieren. Das steht bei jeder Liste dabei; das Tippbuch misst, wie die Regeln ab jetzt laufen.

## Ablauf eines Auftrags

1. **Auslöser:** Der Nutzer schreibt „System D“ oder „Fünf-Regeln-System“, auf Wunsch mit Tag und Liga (ohne Tag: heute). Die
   Quoten stehen in FootyStats meist erst ein bis zwei Tage vor dem Spiel vollständig.
2. Claude lässt `werkzeuge/d_tag.py liste --cache <Ordner> --tag <JJJJ-MM-TT> [--liga …] --eintragen` laufen, speichert die Liste
   unter `system-d/JJJJ-MM-TT.md` und macht die **Gegenprobe:** zweiter Lauf, Vergleich der gezeigten Wetten; Uhrzeit mit
   `TZ=Europe/Berlin date`.
3. **Im Chat** (handytauglich, Liste): je Regel die Wetten mit Anstoß, Liga, Paarung, Wette, Quote und der Zahl der Regel
   (Combined %, xG-Abstand, AVG Goals, Europapokal-Spiel); bei vielen Wetten die ersten der Reihenfolge und die Gesamtzahl. Immer
   mit dem Satz, dass die Regeln aus den PDFs stammen, im Rückblick im Minus lagen und kein Gewinn versprochen ist.
4. **Quote des eigenen Anbieters:** Regel 1 und 3 gelten nur, solange Combined % über der Wahrscheinlichkeit der Quote liegt, die
   der Nutzer tatsächlich bekommt – ist seine Quote niedriger als die der Liste, kann die Wette herausfallen (die Liste nennt
   beide Zahlen). Regel 5 braucht die Quoten 1X und X2 des Anbieters; die Liste rechnet mit dem Preis aus Sieg- und Remis-Quote.
5. **Meldet der Nutzer eine gespielte Wette** (Spiel, Regel, Quote), trägt Claude sie mit `d_tag.py gespielt` ein.
6. **Auswertung:** „Auswertung System D“ → `werkzeuge/d_tag.py auswertung --cache <Ordner>`, vollständig im Chat.
7. Tagesliste und Tippbuch werden committet und gepusht wie die Listen der anderen Systeme.

## Messen und Bericht

- **Tippbuch** (`system-d/tipps.jsonl`): jede Wette, die nach einer der fünf Regeln qualifiziert – auch die nicht gezeigten und
  nicht gespielten –, mit Quote und der Zahl der Regel, später Ergebnis; gespielte Wetten mit der gemeldeten Quote; bei Regel 4,
  ob es 0:0 zur Halbzeit stand und wie viele Tore danach fielen.
- **Bericht an den Nutzer** nach je 100 ausgewerteten Wetten einer Regel: Treffer, mittlere Quote, Gewinn/Verlust in Einheiten –
  je Regel getrennt, dazu die gespielten Wetten.
- **Version 2.0 bleibt unverändert**, bis je Regel 300 Wetten ausgewertet sind – außer bei einem Fehler im Werkzeug oder auf
  Wunsch des Nutzers. Änderungen erst an alten Spielen mit getrenntem Nachprüf-Teil testen (`werkzeuge/d_test.py`).

## Grenzen

- Die Quoten kommen aus dem FootyStats-Datenstrom; welcher Anbieter und welcher Zeitpunkt, steht dort nicht.
- Das Feld „Doppelte Chance“ ist bei FootyStats seit 2025/26 in rund einem Drittel der Spiele falsch belegt. Regel 5 rechnet
  darum mit dem Preis aus Sieg- und Remis-Quote; echte Quoten der Doppelten Chance liegen meist rund 1,5 % höher.
- Regel 2 erfasst nur Teams aus den 46 Ligen des Abos. Pokalspiele bewertet System D nicht; in Play-off-Runden laufen die
  Regeln 1, 3, 4 und 5 nicht.
- Für Regel 4 gibt es keine Quoten während des Spiels – die Wette selbst setzt der Nutzer in der Pause bei seinem Anbieter.
- Brasilien Série B (PDF 3) ist nicht im Abo.

## Werkzeuge und Dateien

- `werkzeuge/d_tag.py` – Tagesliste (`liste`), gespielte Wetten (`gespielt`), Auswertung (`auswertung`).
- `werkzeuge/d_test.py` – Prüfung der fünf Regeln an alten Spielen; enthält die Regeln selbst (`r1`, `r3`, `r4`, `r5`), die die
  Tagesliste benutzt – Liste und Prüfung rechnen also gleich.
- `werkzeuge/d_daten.py` – lädt die Ligen des Abos in einen Cache-Ordner außerhalb des Repos (`holen`, `stand`).
- `werkzeuge/d_modell.py` – Markt ohne Marge und Eichung (für den Richtwert der Regel 4).
- `system-d/pruefung-2026-11-29.md` – Ergebnis der Prüfung · `system-d/JJJJ-MM-TT.md` – Tageslisten · `system-d/tipps.jsonl` – Tippbuch.
- Der Schlüssel bleibt in der Umgebung (`APIKEY`) und wird nie ausgegeben oder gespeichert.
