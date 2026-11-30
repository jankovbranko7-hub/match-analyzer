# Filter-System (System E) · Version 1.0

Eigenständiges System aus drei Seiten der FootyStats-„Academy“, die der Nutzer am 30.11.2026 als PDF geschickt hat:
„Match Search – Finding Value“ · „Betting on BTTS“ · „Match Feed – Understanding PPG, Form and Various Stats“.
**System E wendet die Suchfilter so an, wie sie in den PDFs stehen** – jeder Filter ist eine Regel, alle laufen in einer
Tagesliste zusammen.

System E steht **neben** dem Sports-Mole-Check (System B), dem Zahlen-Check (System C) und dem Fünf-Regeln-System (System D) und
ändert dort nichts. Welches System gilt, bestimmt der Nutzer mit seinem Auftrag: „System E …“ = dieses System.

**Quoten:** System E verwendet Quoten (aus FootyStats) – jeder Filter der PDFs verbindet eine Zahl der Seite mit einer
Mindestquote. Im Sports-Mole-Check bleiben Quoten ausgeschlossen.

## Die Zahlen der Seite

Alle Zahlen eines Teams stammen aus den Ligaspielen der laufenden Saison vor dem Spiel – für das **Heimteam aus seinen
Heimspielen**, für den **Gast aus seinen Auswärtsspielen** (so rechnet FootyStats, PDF „Match Feed“ und „Betting on BTTS“):

- **PPG** – Punkte je Spiel am Spielort (die farbigen Kästchen neben den Teamnamen; höchstens 3,00).
- **BTTS-Rang** – Mittel aus „Anteil der Heimspiele des Heimteams, in denen beide trafen“ und demselben Anteil des Gastes auswärts.
- **Über-2,5-Rang** – dasselbe für Spiele mit drei und mehr Toren.
- **AVG Goals** – Mittel aus „Tore je Heimspiel des Heimteams“ und „Tore je Auswärtsspiel des Gastes“ (beide Teams zusammen).

Die selbst gezählten Zahlen stimmen mit den FootyStats-Werten überein (Korrelation 0,985 bis 0,991; gleich bis auf Rundung in
94–95 % der Spiele).

## Die Regeln

„PDF“ = die Zahl steht so im PDF. „Festlegung“ = das PDF nennt keine Zahl; sie wurde vor der Prüfung gesetzt.

**Regel 1 – Starkes Heimteam** (PDF „Match Search“, „High Value Bets for Home Teams“)
- PPG des Heimteams daheim **≥ 2,00** (Festlegung – das PDF sagt „strong home teams“ und nennt 2,08 „very good“).
- Quote Heimsieg **≥ 1,80** (PDF).
- → **Heimsieg**.

**Regel 2 – Starkes Auswärtsteam** (PDF: „You can also flip this search for away teams“)
- PPG des Gastes auswärts **≥ 2,00** (Festlegung wie Regel 1) und Quote Auswärtssieg **≥ 1,80** (PDF).
- → **Auswärtssieg**.

**Widerspruch (Festlegung):** Zeigen Regel 1 und Regel 2 im selben Spiel auf beide Sieger (beide Teams „stark“, beide Quoten
≥ 1,80), gilt **keine** der beiden. Die Liste nennt diese Spiele am Ende.

**Regel 3 – Beide treffen, Suche** (PDF „Match Search“, „High Value Bets for BTTS Games“)
- BTTS-Rang **≥ 65 %** (PDF) und Quote „Beide treffen – Ja“ **≥ 1,60** (PDF).
- → **Beide treffen – Ja**. Die Liste zeigt je Wette, wie viele der sieben Punkte der Prüfliste (Regel 4) erfüllt sind.

**Regel 4 – Beide treffen, Prüfliste** (PDF „Betting on BTTS“)
- BTTS-Rang **≥ 65 %**, Über-2,5-Rang **≥ 65 %**, Quote **≥ 1,80** (alle drei PDF) – und alle Punkte der Prüfliste:
  1. Über-2,5-Rang ≥ 65 % (PDF)
  2. Heimteam kassiert daheim **≥ 1,50** Tore je Spiel (PDF: „I personally look for ~1.50 goals conceded“)
  3. Gast kassiert auswärts ≥ 1,50 Tore je Spiel (PDF: „For both sides …“)
  4. Heimteam blieb daheim in **höchstens 20 %** der Spiele ohne eigenes Tor (Festlegung; Beispiel des PDFs: 10 %)
  5. Gast blieb auswärts in höchstens 20 % der Spiele ohne eigenes Tor (Festlegung; Beispiel des PDFs: 0 %)
  6. Heimteam traf in **mindestens 4 der letzten 5** Heimspiele (PDF-Beispiel: „score in four of those games“)
  7. Gast traf in mindestens 4 der letzten 5 Auswärtsspiele (PDF-Beispiel: „scoring in every game“)
- → **Beide treffen – Ja**. Diese Regel schlägt selten an: 37-mal in sechseinhalb Jahren über alle 46 Ligen.

**Regel 5 – Tore satt** (PDF „Match Search“, „High Value Bets for Goal Galore“)
- AVG Goals **≥ 3,50** (PDF) und Quote Über 2,5 **≥ 1,85** (PDF: „~1.90“).
- → **Über 2,5**.

**Für alle Regeln:** jedes Team mindestens **5 Spiele am Spielort** (Festlegung; Filter „Matches Played“ des PDFs). Nur
Ligaspiele; in Play-off-Runden laufen die Regeln nicht.

**Nicht gebaut**, weil die PDFs dazu keine Regel nennen: der Schnellfilter „Low-Scoring Games“ (in der Prüfung nur zur Ansicht),
Ecken, Karten, Tore in der 1. Halbzeit.

## Wie die Regeln zusammenlaufen

1. **Eine Tagesliste für alle fünf Regeln.** Jede Regel steht für sich; jede Wette ist eine Einzelwette, vor dem Spiel gesetzt.
2. **Ligen:** alle 46 Vereinsligen des FootyStats-Abos, auf Wunsch nur die Ligen, die der Nutzer nennt.
3. **Reihenfolge in der Liste** wie im PDF („sort the table“): Regel 1 und 2 nach der höchsten PPG, Regel 3 und 4 nach dem
   höchsten BTTS-Rang, Regel 5 nach den höchsten AVG Goals.
4. **Quote des eigenen Anbieters:** Jede Wette gilt nur, wenn der Anbieter des Nutzers mindestens die Mindestquote der Regel zahlt
   (1,80 · 1,80 · 1,60 · 1,80 · 1,85). Zahlt er weniger, gilt die Wette nicht.
5. **Einsatz:** immer dieselbe Einheit je Wette. Eine Einheit = 1 % des Spielgeldes, das der Nutzer für sich festgelegt hat und
   verlieren kann. Keine Kombiwetten.
6. **Monatsgrenze:** Sind in einem Kalendermonat 10 Einheiten verloren, ist bis zum Monatsende Pause.

## Was die Prüfung über die Regeln sagt – kein Gewinnversprechen

Die PDFs nennen keine Zahl zum Ertrag („will yield incredible results“). Alle Regeln wurden an 64.172 Ligaspielen nachgespielt
(46 Ligen, 2020/21 bis 30.11.2026; `system-e/pruefung-2026-11-30.md`). Ertrag je Einsatz zu den FootyStats-Quoten,
älterer | neuerer Zeitraum:

- Regel 1 Starkes Heimteam: **−5,4 % | −6,4 %** (5.858 Wetten)
- Regel 2 Starkes Auswärtsteam: **−6,9 % | −14,1 %** (2.287 Wetten)
- Regel 3 Beide treffen, Suche: **−3,9 % | −4,4 %** (6.590 Wetten); davon mit Quote ≥ 1,80: −1,1 % | −2,0 % (2.618 Wetten)
- Regel 4 Beide treffen, Prüfliste: 37 Wetten, +11,6 % (±30,4) – **zu wenige für eine Aussage**
- Regel 5 Tore satt: **−6,6 % | −12,2 %** (196 Wetten)

Keine Regel lag in beiden Zeiträumen im Plus. Die Zahl der Seite weiß nicht mehr als die Quote: In jeder Gruppe trifft es etwa so
oft ein, wie der Markt sagt. Wer nach System E spielt, muss damit rechnen, im Schnitt zu verlieren – am wenigsten bei Regel 3 mit
Quote ab 1,80. Das steht bei jeder Liste dabei; das Tippbuch misst, wie die Regeln ab jetzt laufen.

## Ablauf eines Auftrags

1. **Auslöser:** Der Nutzer schreibt „System E“, auf Wunsch mit Tag und einer oder mehreren Ligen (ohne Tag: heute). Die Quoten
   für „Beide treffen“ und „Über 2,5“ stehen in FootyStats meist erst ein bis zwei Tage vor dem Spiel; die Liste nennt, wie viele
   Spiele noch ohne vollständige Quoten sind.
2. Claude lädt die Daten, falls der Cache-Ordner leer ist (`werkzeuge/e_daten.py holen --cache <Ordner>`), lässt
   `werkzeuge/e_tag.py liste --cache <Ordner> --tag <JJJJ-MM-TT> [--liga …] --eintragen` laufen, speichert die Liste unter
   `system-e/JJJJ-MM-TT.md` und macht die **Gegenprobe:** zweiter Lauf, Vergleich der gezeigten Wetten; Uhrzeit mit
   `TZ=Europe/Berlin date`.
3. **Im Chat** (handytauglich, Liste): je Regel die Wetten mit Anstoß, Liga, Paarung, Wette, Quote und der Zahl der Regel; bei
   vielen Wetten die ersten der Reihenfolge und die Gesamtzahl; am Ende die Spiele mit Widerspruch. Immer mit dem Satz, dass die
   Regeln aus den PDFs stammen, im Rückblick im Minus lagen und kein Gewinn versprochen ist.
4. **Meldet der Nutzer eine gespielte Wette** (Spiel, Regel, Quote), trägt Claude sie mit `e_tag.py gespielt` ein.
5. **Auswertung:** „Auswertung System E“ → `werkzeuge/e_tag.py auswertung --cache <Ordner>`, vollständig im Chat.
6. Tagesliste und Tippbuch werden committet und gepusht wie die Listen der anderen Systeme.

## Messen und Bericht

- **Tippbuch** (`system-e/tipps.jsonl`): jede Wette, die nach einer der fünf Regeln qualifiziert – auch die nicht gezeigten und
  nicht gespielten –, mit Quote, Zahl der Regel und (Regel 3 und 4) der Zahl der erfüllten Prüflisten-Punkte, später Ergebnis;
  gespielte Wetten mit der gemeldeten Quote.
- **Bericht an den Nutzer** nach je 100 ausgewerteten Wetten einer Regel: Treffer, mittlere Quote, Gewinn/Verlust in Einheiten –
  je Regel getrennt, bei Regel 3 zusätzlich „Quote ≥ 1,80“ und „Prüfliste 5–7 von 7“, dazu die gespielten Wetten.
- **Version 1.0 bleibt unverändert**, bis je Regel 300 Wetten ausgewertet sind (Regel 4 und 5 schlagen selten an – für sie gilt
  der Stand der anderen) – außer bei einem Fehler im Werkzeug oder auf Wunsch des Nutzers. Änderungen erst an alten Spielen mit
  getrenntem Nachprüf-Teil testen (`werkzeuge/e_test.py`).

## Grenzen

- **Schwelle „starkes Team“:** Die PDFs nennen nicht, welche Werte der Schnellfilter „Strong Home Teams“ der Seite einstellt, und
  die Seite ließ sich nicht abrufen (gesperrt). PPG ≥ 2,00 ist eine Festlegung. Schickt der Nutzer die Werte des Schnellfilters
  (Bildschirmfoto), wird die Regel darauf umgestellt und neu geprüft.
- Die Quoten kommen aus dem FootyStats-Datenstrom; welcher Anbieter und welcher Zeitpunkt, steht dort nicht.
- Pokal- und Europapokalspiele bewertet System E nicht (keine Heim-/Auswärtstabelle); in Play-off-Runden laufen die Regeln nicht.
- Zu Saisonbeginn gibt es wenige Wetten: Jedes Team braucht erst 5 Spiele am Spielort.
- Das Beispielspiel des BTTS-PDFs (Brechin – Raith Rovers, Schottland League One) liegt nicht im Abo.

## Werkzeuge und Dateien

- `werkzeuge/e_tag.py` – Tagesliste (`liste`), gespielte Wetten (`gespielt`), Auswertung (`auswertung`).
- `werkzeuge/e_regeln.py` – die fünf Regeln mit allen Zahlen; Tagesliste und Prüfung benutzen dieselben Funktionen.
- `werkzeuge/e_test.py` – Prüfung der Regeln an alten Spielen.
- `werkzeuge/e_daten.py` – lädt die Ligen des Abos in einen Cache-Ordner außerhalb des Repos (`holen`, `stand`).
- `system-e/pruefung-2026-11-30.md` – Ergebnis der Prüfung · `system-e/JJJJ-MM-TT.md` – Tageslisten · `system-e/tipps.jsonl` – Tippbuch.
- Der Schlüssel bleibt in der Umgebung (`APIKEY`) und wird nie ausgegeben oder gespeichert.
