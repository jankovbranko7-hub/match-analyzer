# System Z („Zwei-Quellen-Rechner“) – Version 1.1 (04.12.2026)

Wunsch des Nutzers vom 04.12.2026: ein neues System **nur aus Sportmonks und FootyStats**, für **fünf Ligen** (Bundesliga,
2. Bundesliga, La Liga, Serie A, Ligue 1), mit einem **Rechenprogramm**, das die Tipps für die **sechs Märkte** ausgibt
(Heimsieg, Auswärtssieg, Beide treffen Ja/Nein, Über/Unter 2,5). Eigenes System – ändert nichts am Sports-Mole-Check, an
System C oder an der Spielsuche. Keine anderen Quellen (kein Sports Mole, keine Länderquellen, kein API-Football).

**Kein Gewinnversprechen** – bei jeder Liste dazusagen.

## Wer liefert was

- **FootyStats:** alle Zahlen des Modells (Tore, xG, Schüsse aufs Tor, Spielort, Ligaschnitt) und die Quoten für Preisvergleich
  und Abrechnung. Die Quote geht **nicht** in die Wahrscheinlichkeit ein.
- **Sportmonks:** Ausfälle und Sperren je Spiel und die Aufstellungen (Stammspieler = mindestens 5 Starts in den letzten 8
  Spielen). **Nur Anzeige** – siehe Prüfung. Kein Status „fraglich“ bei Sportmonks.

## Rechenweg (`werkzeuge/z_modell.py`)

1. Je Team zeitgewichtete Werte aus den bisherigen Spielen **in dieser Liga** (Halbwertszeit 12 Spiele, höchstens 40 Spiele
   zurück): Tore, xG, Schüsse aufs Tor – für und gegen, gesamt und am Spielort; alles im Verhältnis zum Ligaschnitt. Wenig
   Vorgeschichte wird zum Ligaschnitt hin gedämpft (Aufsteiger: Angriff ×0,85, Abwehr ×1,15 als Vorwissen).
2. Poisson-Regression -> erwartete Tore Heim und Gast.
3. Ergebnis-Verteilung (Dixon-Coles-Korrektur) -> Wahrscheinlichkeit der sechs Märkte, je Markt mit zwei Zahlen nachgeeicht.
4. **Tipp = der wahrscheinlichste der sechs Märkte.** „Spielen: ja“ nur ab **60 %** Modell-Wahrscheinlichkeit.
   **„Beide treffen – Ja“ wird nur beobachtet** (in beiden Prüfteilen −8 bis −10 % je Einsatz).

## Prüfung an alten Spielen (04.12.2026; `z_modell.py test`)

Lernteil 2020/21–2023/24, **Nachprüf-Teil ab 2024/25** (3.951 Spiele, vom Modell nie gesehen):

- Das Modell ist klar besser als die Grundrate, aber in **jedem** Markt etwas schlechter als der Wettmarkt.
- Tippregel ab 60 %: 1.911 Tipps, 66,4 % Treffer, **−2,8 % je Einsatz**. Ab 65 %: 837 / 72,6 % / −0,1 %. Ab 70 %: 422 / 78,4 % /
  +1,5 %. Ab 75 %: 246 / 82,9 % / +3,5 % (in der inneren Probe 2023/24 lagen 70 % und 75 % dagegen bei −5,5 % und −6,2 % – also
  kein belastbarer Vorteil).
- Je Markt ab 60 %: Heimsieg 642 / 72,0 % / −0,3 %; Auswärtssieg 223 / 65,5 % / −2,4 %; Beide treffen – Ja 710 / 60,0 % / −8,1 %;
  Über 2,5 279 / 70,3 % / +4,1 %; Unter 2,5 57 / 68,4 % / −2,4 %. „Beide treffen – Nein“ kam ab 60 % nicht vor.
- Je Liga: Bundesliga −2,5 %, 2. Bundesliga −9,1 %, La Liga +1,8 %, Serie A −2,7 %, Ligue 1 −1,7 %.
- „Preis-Regel“ (nur tippen, wenn Modell × Quote > 1): −1 % bis −6 % – verworfen.

Sportmonks-Ausfälle (`z_ausfall.py`, Bundesliga 2023/24–2026/27, gemessen an den echten Aufstellungen):

- Anteil der **neu fehlenden Stammspieler, die gelistet waren:** 2023/24 37 %, 2024/25 70 %, 2025/26 6 %, 2026/27 bisher 53 %.
  Das Ziel des Nutzers „ab 70 %“ wird nur in einer von vier Spielzeiten erreicht. Vorbehalt: alte Einträge können nachträglich
  ergänzt sein (100 % der Gelisteten standen wirklich nicht im Kader – das spricht dafür); das echte Maß entsteht nur vorwärts.
- **Beitrag zum Modell: nicht messbar.** Je gelistetem eigenen Stammspieler ändern sich die eigenen Tore um +1,6 % (±5,4 %);
  selbst mit den wirklich Fehlenden (perfekte Teamnews) +2,4 % (±3,6 %). Darum gehen Ausfälle **nicht** in die Rechnung ein.

## Ablauf

- Auslöser: **„System Z <Datum>“** (ohne Datum: heute).
- Vorbereiten je Sitzung: `pip install scipy numpy`; `python3 -I werkzeuge/h_daten.py holen --cache <Ordner>`;
  `python3 -I werkzeuge/z_sportmonks.py holen --cache <Ordner>` (Cache außerhalb des Repos).
- Liste: `python3 -I werkzeuge/z_tag.py liste --cache <Ordner> --tag JJJJ-MM-TT [--tage N] --eintragen` (frischt die laufende
  Saison selbst auf). Im Chat je Spiel: Anstoß, Paarung, Tipp mit Wahrscheinlichkeit, „Spielen: ja/nein“, Grund, gelistete
  Stammspieler; dazu „kein Gewinnversprechen“.
- Auswertung: `python3 -I werkzeuge/z_tag.py auswertung --cache <Ordner>`; Tippbuch `system-z/tipps.jsonl` (enthält auch die
  Sportmonks-Liste je Spiel für das Vorwärts-Maß der Verlässlichkeit).
- Sportmonks-Paket prüfen: `python3 -I werkzeuge/z_sportmonks.py ligen`. Token nur in der Umgebung (`SPORTMONKS_API_TOKEN`,
  als Abfrageparameter `api_token`, ohne „Bearer“), nie ausgeben oder speichern.
- Änderungen an Version 1.0 nur nach Prüfung an alten Spielen mit getrenntem Nachprüf-Teil; der Nachprüf-Teil ab 2024/25 ist
  jetzt gesehen – künftige Änderungen zählen erst mit neuen Spielen (Tippbuch).

## Version 1.1 (04.12.2026, Wunsch des Nutzers: „Alle 3 einbauen“)

1. **Gegnerstärke herausgerechnet** (`GEGNER = 1.0` in `z_modell.py`): Jeder Wert eines alten Spiels wird durch das
   xG-Stärkeverhältnis des damaligen Gegners (vor jenem Spiel, zum Ligaschnitt) geteilt. Gewählt nach der inneren Probe 2023/24
   (Log-Verlust in drei von vier Märkten besser). Nachprüf-Teil ab 2024/25 mit 1.1 (bereits gesehen, daher nur zur Einordnung):
   Tippregel ab 60 % 1.897 Tipps, 67,2 % Treffer, −1,9 % je Einsatz; Heimsieg 620 / 72,7 % / −0,1 %; Auswärtssieg 218 / 67,4 % /
   +0,5 %; Beide treffen – Ja 709 / 62,3 % / −4,3 % (bleibt nur Beobachtung); Über 2,5 257 / 69,6 % / +2,7 %; Unter 2,5 93 / 59,1 % /
   −13,9 %. Je Liga: Bundesliga −1,5 %, 2. Bundesliga −7,7 %, La Liga +0,3 %, Serie A −2,3 %, Ligue 1 +1,8 %. Weiter in jedem
   Markt etwas schlechter als der Wettmarkt.
2. **Startelf-Lauf** (`z_tag.py startelf --cache <Ordner> [--fenster 90]`, Auslöser „System Z Startelf“): für Spiele aus dem
   Tippbuch, die in den nächsten 90 Minuten beginnen, die echte Aufstellung von Sportmonks holen (nur freigeschaltete Ligen) und
   neu rechnen. Gilt erst, wenn auch die Bank gemeldet ist – Sportmonks zeigt Tage vorher eine Platzhalter-Elf ohne Bank.
   Korrektur: je Stammspieler, der nicht im Kader steht, erwartete Tore des **Gegners** ×1,056 (gemessen an 682 Bundesliga-Spielen:
   +5,6 % ±3,4 %; für die eigenen Tore war nichts messbar – auch nicht nach Position: Angreifer −0,7 % ±9,2 %, Mittelfeld +2,9 %
   ±6,0 %; Verteidiger/Torwart des Gegners +7,0 % ±5,5 %). Die Fassung mit Startelf steht im Tippbuch neben der ersten und wird
   getrennt ausgewertet; ändert sich Tipp oder „Spielen“, im Chat ausdrücklich sagen. Der Faktor ist an denselben Spielen gemessen,
   an denen er wirkt – ob er hilft, zeigt erst das Tippbuch.
3. **Probelauf:** Eine Aussage über das System gibt es erst nach **50 gespielten und ausgewerteten Tipps**
   (`z_tag.py auswertung` zeigt den Zählerstand). Bis dahin bei jeder Liste: „Probelauf, kein Gewinnversprechen“.

## Nachtrag 04.12.2026: Starter-Paket aktiv, alle fünf Ligen freigeschaltet

Sportmonks „Starter“ (Probezeit bis 18.12.2026) mit Bundesliga, 2. Bundesliga, La Liga, Serie A, Ligue 1; Rückblick je Liga ab
2024/25. Verlässlichkeit der Ausfallliste (neu fehlende Stammspieler, die gelistet waren; 2024/25 · 2025/26 · 2026/27 bisher):

- Bundesliga 70 % · 6 % · 53 %
- 2. Bundesliga 65 % · 37 % · 31 %
- La Liga 22 % · 2 % · 42 %
- Serie A 82 % · 5 % · 50 %
- Ligue 1 26 % · 60 % · 27 %

In der laufenden Saison erreicht **keine** Liga die 70 % des Nutzers. Beitrag zum Modell in keiner Liga messbar. Mit den wirklich
Fehlenden (Obergrenze), je Liga Bundesliga / 2. Bundesliga / La Liga / Serie A / Ligue 1: Tore des Gegners +5,8 / −3,5 / +3,0 /
+3,9 / +1,1 %, eigene Tore +2,1 / +0,7 / −0,3 / −4,1 / −3,1 % (je ±4 %). Mittel über alle fünf: Gegner +2,1 % (±1,7 %), eigene
−0,9 % (±1,8 %). **Der Startelf-Lauf rechnet deshalb seit diesem Nachtrag mit ×1,02 (Gegner) und ×0,99 (eigene Tore)** statt
×1,056 – der Bundesliga-Wert allein war zu hoch.

## Prüfer (seit 04.12.2026, Wunsch des Nutzers: „Prüfer einbauen“)

- **Genau ein Prüfer** (Projekt-Agent `z-pruefer`, `.claude/agents/z-pruefer.md`), nie mehrere gleichzeitig, auf dem stärksten
  verfügbaren Modell. Er sieht nur die Spiele mit „Spielen: ja“ und nutzt nur Sportmonks und FootyStats.
- Er ändert **weder Tipp noch Wahrscheinlichkeiten**. Er darf nur ein **Veto** geben, und nur aus dieser festen Liste:
  1. Datenfehler (Spiel fehlt, Anstoß um mehr als 12 Stunden verschoben, Quote fehlt, falsche Zuordnung bei Sportmonks);
  2. Europapokal-Spiel eines Teams höchstens 3,5 Tage vor dem Anstoß;
  3. erstes Ligaspiel eines neuen Trainers höchstens 7 Tage vor dem Anstoß;
  4. ein Team mit weniger als 6 Ligaspielen im Bestand dieser Liga;
  5. bestätigte Startelf: bei einem Team fehlen mindestens 3 Stammspieler, die nicht in der Ausfallliste standen.
- Ablauf: nach `z_tag.py liste --eintragen` startet Claude den Prüfer mit Cache-Ordner, Tag und Zahl der Tage; der Prüfer ruft
  `werkzeuge/z_pruefung.py` selbst ab und berichtet je Spiel „kein Veto“ oder „VETO Grund n“. Claude liest jedes Veto gegen das
  Faktenblatt nach und trägt es mit `z_tag.py veto --id <id> --grund <n> --text "…"` ein. Nach dem Startelf-Lauf geht Punkt 5 per
  Weiterführung an denselben Prüfer. Im Chat je Spiel: „Prüfer: kein Veto“ oder „Prüfer: Veto – <Grund>“.
- Ein Spiel mit Veto heißt im Chat „Spielen: nein – Veto des Prüfers“; Tipp und Zahlen bleiben im Tippbuch und werden ausgewertet.
  Für den Probelauf zählen nur Tipps mit „Spielen: ja“ ohne Veto.
- **Messung:** `z_tag.py auswertung` zeigt die gestrichenen Tipps getrennt, je Veto-Grund. Laufen sie nach 50 gespielten Tipps
  nicht schlechter als die gespielten, wird der Prüfer wieder abgeschafft.
- Grenzen der zwei Quellen: nationale Pokalspiele sind nicht enthalten; ein Trainerwechsel ist erst nach dem ersten Spiel des
  neuen Trainers sichtbar.
