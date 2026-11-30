# PDF-Regeln-System (System D) · Version 2.4

System aus den fünf Wettsystemen der FootyStats-Seite, die der Nutzer am 29.11.2026 als PDF geschickt hat: Über/Unter 2,5 ·
Europa-League-Kater · Tore in der 1. Halbzeit · 0:0 zur Pause · Heim-xG-Vorteil. **System D wendet diese Regeln so an, wie
sie in den PDFs stehen** – jede Regel ist ein Baustein, alle laufen in einer Tagesliste zusammen.

**Version 2.4 (30.11.2026, Wunsch des Nutzers: „etwas einbauen, was die Tipps auswählt, wo das System sich sicher ist“ – „für
mich sind nur Wetten interessant, die auch aufgehen“):** Die Liste zeigt **nur noch die Stufe „trifft oft“** (Abschnitt
unten) – die Wetten, die im Rückblick am häufigsten eintrafen. Alle anderen Wetten stehen nur noch im Tippbuch.

**Seit Version 2.3 (30.11.2026, Wunsch des Nutzers: „Ich möchte nicht je Paarung 3 Wetten abgeben“ – „Ja, Weg A“):** je Spiel
höchstens eine Wette nach fester Rangfolge (Abschnitt „Eine Wette je Spiel“). Die drei Regeln selbst sind unverändert; das
Tippbuch führt weiter alle Wetten.

**Seit Version 2.2 (30.11.2026, Wunsch des Nutzers):** Gespielt werden **drei Regeln – 1, 3 und 5** (die Nummern bleiben wie in den
PDFs und im Prüfbericht). Es entfallen:
- **Regel 4 (0:0 zur Pause)** seit Version 2.1 – sie ist eine Wette während des Spiels („ich spiele keine Live-Wetten“).
- **Regel 2 (Europa-League-Kater)** seit Version 2.2 – „Regel 2 auch raus bitte“.

Die Versionen 2.0 bis 2.3 liegen in `archiv/SYSTEM-D-2.0.md`, `-2.1.md`, `-2.2.md` und `-2.3.md`.

Version 1.0 vom selben Tag („Mindestquoten-Check“) hatte die PDF-Regeln durch eine eigene Rechnung ersetzt; das war nicht der
Wunsch des Nutzers („Ich wollte, dass du ein passendes System mit diesen Dateien bildest“). Sie liegt in
`archiv/SYSTEM-D-1.0.md` und wird nicht mehr verwendet.

System D steht **neben** dem Sports-Mole-Check (System B) und dem Zahlen-Check (System C) und ändert dort nichts. Welches System
gilt, bestimmt der Nutzer mit seinem Auftrag: „System D …“ = dieses System.

**Quoten:** System D verwendet Quoten (aus FootyStats) – die PDF-Regeln vergleichen ihre Prozentzahl mit der Quote. Im
Sports-Mole-Check bleiben Quoten ausgeschlossen.

## Die Regeln

Alle Zahlen eines Teams stammen aus den Ligaspielen der laufenden Saison vor dem Spiel (dieselben Zahlen, die FootyStats auf der
Seite zeigt – der Abgleich mit den FootyStats-Werten ergab eine Übereinstimmung von 0,99).

**Regel 1 – Über/Unter 2,5** (PDF „Over/Under 2.5 System“)
- Combined % = Mittel aus „Anteil der Heimspiele des Heimteams mit 3+ Toren“ und „Anteil der Auswärtsspiele des Gastes mit 3+ Toren“.
- **Über 2,5**, wenn Combined % größer ist als die Wahrscheinlichkeit der Quote (100 geteilt durch die Quote für Über 2,5).
- Sonst **Unter 2,5**, wenn (100 − Combined %) größer ist als die Wahrscheinlichkeit der Quote für Unter 2,5.
- Festlegung, weil das PDF keine nennt: jedes Team mindestens 5 Spiele am Spielort.

**Regel 2 – Europa-League-Kater** (PDF „Europa League Hangover System“) – **entfällt seit Version 2.2** (Wunsch des Nutzers).
Die Liste zeigt dazu nichts mehr; auch nicht für die Champions League.

**Regel 3 – Tor in der 1. Halbzeit** (PDF „First Half Goals System“)
- Combined % = Mittel aus „Anteil der Heimspiele des Heimteams mit Tor vor der Pause“ und „Anteil der Auswärtsspiele des Gastes
  mit Tor vor der Pause“.
- **Über 0,5 Tore 1. Halbzeit**, wenn Combined % größer ist als die Wahrscheinlichkeit der Quote.
- Festlegung wie bei Regel 1: jedes Team mindestens 5 Spiele am Spielort.

**Regel 4 – 0:0 zur Pause** (PDF „0-0 at HT Betting System“) – **entfällt seit Version 2.1.** Die Wette wird erst in der
Halbzeitpause gesetzt; der Nutzer spielt keine Live-Wetten. Die Liste zeigt dazu nichts mehr.

**Regel 5 – Heim-xG-Vorteil** (PDF „Home xG Advantage System“)
- Ab dem 11. Spieltag (jedes Team mindestens 10 Saisonspiele, mindestens 4 Spiele am Spielort mit xG).
- Die xG-Differenz des Heimteams in seinen Heimspielen ist größer als die xG-Differenz des Gastes in seinen Auswärtsspielen.
- Ist die Quote für 1X höher als die für X2 (1X ist der Außenseiter) → **Doppelte Chance 1X**.
- Ist 1X der Favorit → **1X** nur, wenn der xG-Abstand größer ist als der Quoten-Abstand (Quote X2 minus Quote 1X).

## Stufe „trifft oft“ (seit Version 2.4) – das zeigt die Liste

Gezeigt wird je Spiel höchstens eine Wette, und nur, wenn sie eine dieser beiden Bedingungen erfüllt (in dieser Reihenfolge):

1. **Regel 3** zeigt an **und Combined % ist 90 oder höher** → Über 0,5 Tore 1. Halbzeit.
2. Sonst: **Regel 5** zeigt an, **1X ist der Favorit und der xG-Abstand ist 1,0 oder größer** → Doppelte Chance 1X.

- Beide Zahlen kommen aus den PDF-Regeln selbst (Combined %, xG-Abstand); die Regeln sind nicht verändert, nur strenger gelesen.
- **Was „trifft oft“ heißt** (`system-d/pruefung-sicher-2026-11-30.md`, älterer | neuerer Zeitraum): 4.690 | 2.090 Wetten,
  **Treffer 78,7 % | 78,4 %**, mittlere Quote 1,24 | 1,22, **Ertrag je Einsatz −3,2 % | −5,2 %**. Das sind rund 10 % bis 16 %
  der Spiele, in denen die Regeln überhaupt eine Wette anzeigen.
- **Was es nicht heißt:** Keine Wette ist sicher, und die Stufe gewinnt im Rückblick nicht. Etwa vier von fünf Wetten treffen;
  eine verlorene kostet den Gewinn von rund vier gewonnenen. An Tagen mit 4 bis 6 solchen Wetten gingen nur an rund jedem
  vierten Tag alle auf (29 % | 25 %), an Tagen mit einer Wette an rund vier von fünf Tagen (82 % | 78 %).
- **Ein Merkmal, das Gewinn-Wetten erkennt, gibt es in den Regeln nicht** – rund 35 Gruppen geprüft, keine im Plus. Bei so
  vielen Gruppen kann der kleine Vorsprung der Stufe auch Zufall sein; das Tippbuch misst ihn.
- An Tagen ohne Spiel, das die Bedingung erfüllt, zeigt die Liste keine Wette. `--weg-a` zeigt zum Nachsehen die übrigen
  Weg-A-Wetten, `--alle` alle Wetten je Regel.

## Eine Wette je Spiel (Weg A, seit Version 2.3) – wird im Tippbuch mitgeführt, nicht mehr gezeigt

Oft zeigen zwei oder drei Regeln im selben Spiel eine Wette an (im Rückblick in rund 57 % der Spiele mit Wette). Die Liste zeigt
dann nur **eine** – die erste dieser festen Rangfolge:

1. **Regel 3** – Über 0,5 Tore 1. Halbzeit
2. **Regel 5, wenn 1X der Favorit ist**
3. **Regel 1** – Über oder Unter 2,5
4. **Regel 5, wenn 1X der Außenseiter ist**

- Zeigt ein Spiel nur eine Regel an, wird diese Wette gezeigt – gleich welchen Rang sie hat.
- Die Rangfolge folgt dem Ertrag je Einsatz der Regeln in der Prüfung vom 29.11.2026 (kleinstes Minus zuerst): Regel 3
  −3,6 % | −5,2 % · Regel 5 Favorit −4,5 % | −7,2 % · Regel 1 −6,5 % | −7,2 % · Regel 5 Außenseiter −9,5 % | −9,0 %.
- Die Größe des „Vorteils laut Regel“ und der xG-Abstand entscheiden **nicht** – beide sagten im Rückblick nichts über den Ertrag.
- **Was die Auswahl bringt und was nicht** (`system-d/pruefung-weg-a-2026-11-30.md`, dieselben Spiele wie die Prüfung): Die
  Zahl der Wetten sinkt um rund 42 % (78.456 → 45.709 im älteren, 22.743 → 13.169 im neueren Zeitraum). Der Ertrag je Einsatz
  bleibt praktisch gleich: alle Wetten −5,7 % | −6,9 %, Weg A −5,3 % | −6,9 %. Die Auswahl macht die Wetten also nicht besser –
  sie senkt die Zahl der Einsätze und damit den erwarteten Verlust in Einheiten.
- Das Tippbuch führt weiter **alle** Wetten nach den drei Regeln (Feld `auswahl`: gezeigt ja/nein, `rang`), damit die Auswertung
  die gezeigten mit den nicht gezeigten vergleichen kann.

## Wie die Regeln zusammenlaufen

1. **Eine Tagesliste, nur Stufe „trifft oft“, je Spiel höchstens eine Wette.** Jede Wette ist eine Einzelwette, vor dem Spiel gesetzt.
2. **Ligen:** alle 46 Vereinsligen des FootyStats-Abos, auf Wunsch nur die Ligen, die der Nutzer nennt – eine oder mehrere.
   (Die PDFs selbst nutzten Regel 1 in der MLS, Regel 3 in Brasilien, Regel 5 in den fünf großen Ligen Europas.)
3. **Reihenfolge in der Liste:** nach Anstoß. Sind es mehr Wetten als Zeilen (`--zeilen`, Vorgabe 40), werden die ersten
   gezeigt und die Gesamtzahl genannt.
4. **Mehrere Regeln im selben Spiel** sind kein Zeichen für eine bessere Wette (Abschnitt 9 der Prüfung); die Liste hebt sie
   nicht hervor.
5. **Einsatz:** immer dieselbe Einheit je Wette, wie in den PDFs („level stakes“). Eine Einheit = 1 % des Spielgeldes, das der
   Nutzer für sich festgelegt hat und verlieren kann. Keine Kombiwetten.
6. **Monatsgrenze:** Sind in einem Kalendermonat 10 Einheiten verloren, ist bis zum Monatsende Pause.
7. **Quote des eigenen Anbieters bei Regel 1 und 3:** Die Liste nennt je Wette, über welcher Quote sie gilt (100 geteilt durch
   Combined %). Zahlt der Anbieter des Nutzers weniger, gilt die Wette nicht.

## Was die Prüfung über die Regeln sagt – kein Gewinnversprechen

Alle Regeln wurden an 94.077 Ligaspielen (46 Ligen, 2020/21 bis 29.11.2026) nachgespielt, dazu je PDF dieselbe Liga und
derselbe Zeitraum (`system-d/pruefung-2026-11-29.md`). Ertrag je Einsatz zu den FootyStats-Quoten, älterer | neuerer Zeitraum:

- Regel 1 Über/Unter 2,5: **−6,5 % | −7,2 %** (PDF: +50,5 % und +66,6 %; Nachbau MLS: −7,8 % und +7,6 %)
- Regel 3 Tor 1. Halbzeit: **−3,6 % | −5,2 %** (PDF: +28,0 %; Nachbau Brasilien 2021: −20,3 %)
- Regel 5 Heim-xG-Vorteil: **−6,0 % | −7,7 %** (PDF: +14,6 %; Nachbau: −5,5 %)

Die Gewinne aus den PDFs haben sich an keiner Stelle bestätigt. Wer nach System D spielt, muss damit rechnen, im Schnitt zu
verlieren. Das steht bei jeder Liste dabei; das Tippbuch misst, wie die Regeln ab jetzt laufen.

## Ablauf eines Auftrags

1. **Auslöser:** Der Nutzer schreibt „System D“, auf Wunsch mit Tag und einer oder mehreren Ligen (ohne Tag: heute). Die
   Quoten stehen in FootyStats meist erst ein bis zwei Tage vor dem Spiel vollständig.
2. Claude lässt `werkzeuge/d_tag.py liste --cache <Ordner> --tag <JJJJ-MM-TT> [--liga …] --eintragen` laufen, speichert die Liste
   unter `system-d/JJJJ-MM-TT.md` und macht die **Gegenprobe:** zweiter Lauf, Vergleich der gezeigten Wetten; Uhrzeit mit
   `TZ=Europe/Berlin date`.
3. **Im Chat** (handytauglich, Liste): die Wetten der Stufe „trifft oft“ mit Anstoß, Liga, Paarung, Wette, Quote, Regel und der
   Zahl der Regel (Combined %, xG-Abstand); dazu die Zahl der nicht gezeigten Spiele. Immer mit dem Satz, dass rund vier von
   fünf treffen und die Stufe im Rückblick trotzdem im Minus lag. Immer
   mit dem Satz, dass die Regeln aus den PDFs stammen, im Rückblick im Minus lagen und kein Gewinn versprochen ist.
4. **Quote des eigenen Anbieters:** Regel 1 und 3 gelten nur, solange Combined % über der Wahrscheinlichkeit der Quote liegt, die
   der Nutzer tatsächlich bekommt – ist seine Quote niedriger als die der Liste, kann die Wette herausfallen (die Liste nennt
   beide Zahlen). Regel 5 braucht die Quoten 1X und X2 des Anbieters; die Liste rechnet mit dem Preis aus Sieg- und Remis-Quote.
5. **Meldet der Nutzer eine gespielte Wette** (Spiel, Regel, Quote), trägt Claude sie mit `d_tag.py gespielt` ein.
6. **Auswertung:** „Auswertung System D“ → `werkzeuge/d_tag.py auswertung --cache <Ordner>`, vollständig im Chat.
7. Tagesliste und Tippbuch werden committet und gepusht wie die Listen der anderen Systeme.

## Messen und Bericht

- **Tippbuch** (`system-d/tipps.jsonl`): jede Wette, die nach einer der drei Regeln qualifiziert – auch die nicht gezeigten und
  nicht gespielten –, mit Quote und der Zahl der Regel, `oft` (gezeigt, Stufe „trifft oft“), `auswahl` (Weg A) und `rang`, später Ergebnis;
  gespielte Wetten mit der gemeldeten Quote. Die Auswertung nennt die Stufe „trifft oft“, Weg A und die übrigen Wetten getrennt.
- **Bericht an den Nutzer** nach je 100 ausgewerteten Wetten einer Regel: Treffer, mittlere Quote, Gewinn/Verlust in Einheiten –
  je Regel getrennt, dazu die gespielten Wetten.
- **Version 2.4 bleibt unverändert**, bis je Regel 300 Wetten ausgewertet sind – außer bei einem Fehler im Werkzeug oder auf
  Wunsch des Nutzers. Änderungen erst an alten Spielen mit getrenntem Nachprüf-Teil testen (`werkzeuge/d_test.py`).

## Grenzen

- Die Quoten kommen aus dem FootyStats-Datenstrom; welcher Anbieter und welcher Zeitpunkt, steht dort nicht.
- Das Feld „Doppelte Chance“ ist bei FootyStats seit 2025/26 in rund einem Drittel der Spiele falsch belegt. Regel 5 rechnet
  darum mit dem Preis aus Sieg- und Remis-Quote; echte Quoten der Doppelten Chance liegen meist rund 1,5 % höher.
- Pokal- und Europapokalspiele bewertet System D nicht; in Play-off-Runden laufen die Regeln nicht.
- Brasilien Série B (PDF 3) ist nicht im Abo.

## Werkzeuge und Dateien

- `werkzeuge/d_tag.py` – Tagesliste (`liste`, nur Stufe „trifft oft“; `--weg-a` und `--alle` zum Nachsehen), gespielte Wetten (`gespielt`),
  Auswertung (`auswertung`).
- `werkzeuge/d_test.py` – Prüfung der fünf Regeln an alten Spielen; enthält die Regeln selbst (`r1`, `r3`, `r4`, `r5`), die die
  Tagesliste benutzt – Liste und Prüfung rechnen also gleich.
- `werkzeuge/d_daten.py` – lädt die Ligen des Abos in einen Cache-Ordner außerhalb des Repos (`holen`, `stand`).
- `werkzeuge/d_modell.py` – Markt ohne Marge und Eichung (für die Prüfung; die Tagesliste nutzt daraus nur die Treffer-Wertung).
- `system-d/pruefung-2026-11-29.md` – Ergebnis der Prüfung · `system-d/pruefung-weg-a-2026-11-30.md` – Prüfung der Auswahl ·
  `system-d/pruefung-sicher-2026-11-30.md` – Prüfung der Stufe „trifft oft“ · `system-d/JJJJ-MM-TT.md` – Tageslisten · `system-d/tipps.jsonl` – Tippbuch.
- Der Schlüssel bleibt in der Umgebung (`APIKEY`) und wird nie ausgegeben oder gespeichert.
