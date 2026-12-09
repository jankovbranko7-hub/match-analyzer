# Playbook

Ein Programm, das die 60 Strategien aus dem PDF „The Ultimate Football Betting Playbook – 60 Proven
Strategies to Beat the Bookies“ nimmt, jede in eine prüfbare Regel übersetzt, sie gegen die Vergangenheit
testet und bei kommenden Spielen meldet, welche auslösen – zusammen mit dem, was der Test über sie sagt.

Es liegt nur auf dem Branch `playbook` und ist vom System „Spielbild“ getrennt: eigene Dateien, eigenes
Protokoll, keine gemeinsamen Regeln.

## Was das Programm ist – und was nicht

Das PDF behauptet 60 „bewährte“ Strategien, belegt aber keine mit Zahlen. Das Programm prüft die
Behauptungen, statt sie zu übernehmen. **Stand des Tests** (`ergebnisse/BACKTEST.md`, 51 873 Ligaspiele aus
45 Ligen, Saisons 2023 bis 2026):

- **Keine einzige Strategie mit Quote ist bestätigt.** Jede Zeile verliert auf Dauer, meist etwa so viel,
  wie der Buchmacher in der Quote einbehält (im Mittel 7 bis 8 %). Die Filter des PDF wählen Spiele aus, in
  denen die Wette öfter aufgeht – aber die Quote ist dort entsprechend niedriger.
- Kombiwetten sind durchweg schlechter als die Einzelwetten, aus denen sie bestehen: Der Abzug vervielfacht sich.
- Mehrere Live-Aussagen stimmen schon der Richtung nach nicht: Nach einem 0:0 zur Pause fallen **weniger**
  Tore in der 2. Halbzeit als im Schnitt aller Spiele, nicht mehr; ein Favorit, der nach 60 Minuten
  zurückliegt, gewinnt in rund 9 % der Fälle (starke Favoriten in rund 20 %) – das PDF nennt dafür Quoten von
  2,50 bis 5,00, nötig wären über 10 (bei starken Favoriten knapp 5).
- 14 Strategien lassen sich mit den Daten gar nicht prüfen (Live-Statistik, Live-Quoten, Derbys).

Das Programm ist deshalb **kein Tippgeber**. Es ist ein Werkzeug, das zeigt, wo eine Regel des PDF auslöst,
wie sie bisher abgeschnitten hat und welche Quote man mindestens bräuchte – und es führt Buch, ob sich daran
im laufenden Betrieb etwas ändert.

## Die Dateien

| Datei | Zweck |
|---|---|
| `STRATEGIEN.md` | Alle 60 Strategien: was das PDF sagt, wie das Programm sie umsetzt, was offen bleibt, was der Test ergab. Erzeugt aus `strategien.py`. |
| `ergebnisse/BACKTEST.md` | Der Test gegen die Vergangenheit als Tabelle. Erzeugt von `backtest.py`. |
| `strategien.py` | Katalog, Festlegungen, Regeln und Abrechnung der Wettarten – die eine Quelle für alles. |
| `merkmale.py` | Was vor dem Anpfiff über ein Spiel bekannt war (Form, Serien, Tabelle, direkter Vergleich, Schiedsrichter, Pause). |
| `daten.py` | Lädt die Saisons von FootyStats in `daten/` (wird nicht committet). |
| `backtest.py` | Test gegen die Vergangenheit; schreibt `ergebnisse/`. |
| `scan.py` | Meldet für kommende Spiele, welche Strategien auslösen. |
| `auswerten.py` | Wertet die Papierwetten in `protokoll.csv` aus (Vorwärtstest). |
| `pruefung.py` | Prüft das Programm selbst (neun Prüfungen). |
| `katalog.py` | Schreibt `STRATEGIEN.md` neu. |

## So gehst du vor

Alle Befehle im Ordner des Repos, auf dem Branch `playbook`. Du kannst mir auch einfach schreiben, was du
willst („Scan für Samstag“, „Playbook auswerten“) – ich führe die Befehle aus.

**1. Einmal je Sitzung: Daten laden und prüfen** (rund zwei Minuten)

    FOOTYSTATS_KEY="$APIKEY" python3 playbook/daten.py
    python3 playbook/pruefung.py

Die Prüfung muss mit „ALLES IN ORDNUNG“ enden. Meldet sie, `backtest.json` sei älter als die Daten:

    FOOTYSTATS_KEY="$APIKEY" python3 playbook/backtest.py && python3 playbook/katalog.py

**2. Spiele scannen**

    FOOTYSTATS_KEY="$APIKEY" python3 playbook/scan.py 2026-12-12                  (ein Tag, deutsche Zeit)
    FOOTYSTATS_KEY="$APIKEY" python3 playbook/scan.py 2026-12-12 --bis 2026-12-14 (mehrere Tage)
    FOOTYSTATS_KEY="$APIKEY" python3 playbook/scan.py 2026-12-12 bundesliga       (nur Liga oder Team)

Je Spiel steht eine Tabelle: Strategie, Wette, Quote aus den Daten, Testergebnis, Einstufung, nötige Quote.

**3. Die Meldung lesen**

- **Einstufung „bestätigt“:** die Strategie hat im Test in beiden Hälften Gewinn gebracht, statistisch
  abgesichert. Gibt es derzeit nicht.
- **„Beobachtung“:** Gewinn in beiden Hälften, aber noch im Bereich des Zufalls. Gibt es derzeit nicht.
- **„nicht bestätigt“:** zur Quote aus den Daten ein Verlustgeschäft. Die Spalte **nötige Quote
  (vorsichtig)** sagt, ab welcher Quote sich die Wette im Test getragen hätte. Nur wenn dein Buchmacher
  mindestens diese Quote bietet, wäre die Wette rechnerisch vertretbar – das ist selten, denn dafür muss
  seine Quote meist 5 bis 10 % über der üblichen liegen.
- **„ohne Quote“:** die Daten führen für diese Wettart keine Quote. Es steht nur, wie oft die Wette aufging,
  und daraus die nötige Quote. Liegt die Quote deines Buchmachers darunter: lassen.
- **„zu wenige Fälle“:** keine Aussage möglich.

Der Scanner sagt nie „spiel das“. Eine Meldung heißt nur: Die Regel des PDF trifft auf dieses Spiel zu.

**4. Papierwetten eintragen (Vorwärtstest)**

    FOOTYSTATS_KEY="$APIKEY" python3 playbook/scan.py 2026-12-12 --eintragen

Schreibt jede Meldung als Zeile in `protokoll.csv` – ohne Geld, nur zum Mitzählen. Hast du eine Wette
wirklich gespielt, trage in der Spalte `eigene_quote` deine Quote ein; dann rechnet die Auswertung mit ihr.

**5. Auswerten** (wenn die Spiele beendet sind)

    FOOTYSTATS_KEY="$APIKEY" python3 playbook/auswerten.py

Zeigt je Strategie Wetten, Treffer und Bilanz in Einheiten. Erst ab 100 ausgewerteten Wetten je Strategie
sagt die Zahl etwas.

**6. Live-Strategien**

Für die Strategien, die im Spiel auslösen (Nr. 2, 6, 7, 12, 20–30, 32, 37–40, 53, 55), meldet der Scanner
nichts – ihr Auslöser liegt nach dem Anpfiff. Was sich davon nachbauen ließ, steht mit Trefferquote und
nötiger Quote in `STRATEGIEN.md`. Wer live wettet, vergleicht die angebotene Quote mit der nötigen Quote
dort; liegt sie darunter, ist die Wette auf Dauer ein Verlust.

## Wie der Test rechnet

- **Zeitraum:** Saisons mit Startjahr 2023 bis 2026 werden gewertet; 2021 und 2022 sind Vorlauf.
- **Nur Vorher-Wissen:** Eine Regel vor dem Anpfiff bekommt ausschließlich Teams, Liga, Spieltag, Quoten
  und Merkmale aus früheren Spielen. Das Ergebnis des Spiels selbst ist für sie nicht erreichbar.
- **Zwei Hälften:** 2023/2024 und 2025/2026. Eine Strategie muss in beiden Gewinn bringen.
- **Einstufung** steht fest und wurde vor dem ersten Test gesetzt (siehe Kopf von `backtest.py`).
- **Festlegungen:** Wo das PDF nur „stark“, „oft“ oder „gute Form“ sagt, gilt eine Zahl aus
  `strategien.py` (Liste in `STRATEGIEN.md`). Sie werden nicht nachträglich so gedreht, dass ein Ergebnis
  besser aussieht. Einzige nachträgliche Ergänzung: bei Nr. 12 eine zweite, für das PDF günstigere Zeile.

## Die Prüfungen

`python3 playbook/pruefung.py` rechnet nach, ob das Programm tut, was es soll:

1. **Katalog** – 60 Strategien lückenlos, jede mit Text und Art; Regel dort, wo eine sein muss.
2. **Vorab-Sicht** – Regeln vor dem Anpfiff sehen kein einziges Ergebnisfeld.
3. **Abrechnung** – jede Wettart an Spielen mit von Hand gesetztem Ausgang (113 Fälle).
4. **Regeln** – jede Regel an einem Fall, der auslösen muss, und einem, der nicht auslösen darf (158 Fälle),
   mit den Grenzwerten des PDF genau auf der Kante.
5. **Daten** – Tore gegen Torminuten, Halbzeit gegen Endstand, doppelte Spiele, Quoten; die eigene
   Abrechnung von Over und BTTS gegen die Kennzeichen, die FootyStats mitliefert.
6. **Zukunftstest** – alle Ergebnisse ab einem Zeitpunkt werden verfälscht; die Merkmale der Spiele zu
   diesem Zeitpunkt müssen unverändert bleiben.
7. **Zweitrechnung** – die Merkmale von 400 Spielen ein zweites Mal auf anderem Rechenweg.
8. **Gegenrechnung** – ausgewählte Zeilen des Tests direkt aus den Rohdaten, dazu die Rechenbausteine.
9. **Stand** – passt `backtest.json` zu den geladenen Daten?

Zusätzlich wurde bei der Erstellung (09.12.2026) zweierlei gemacht: Fünf absichtlich eingebaute Fehler
mussten von der Prüfung gefunden werden, und ein unabhängiger Agent hat das PDF Seite für Seite gegen
Katalog, Regeln und Abrechnung gelesen. Ergebnis beider Gegenproben: siehe Abschnitt „Stand der Gegenproben“.

## Grenzen

- **Quoten:** Es sind die Quoten, die FootyStats zum Spiel speichert. Welcher Buchmacher und welcher
  Zeitpunkt dahinterstehen, sagt die Quelle nicht. Deine Quote kann abweichen – nach oben wie nach unten.
- **Fehlende Wettarten:** Für Handicaps, Teamtore, Karten, Elfmeter, HT/FT und alle Kombinationen aus zwei
  Märkten führen die Daten keine Quote; dort gibt es nur Trefferquoten.
- **Live:** Schüsse, Ballbesitz, Ecken und Karten nach Minuten sowie Live-Quoten fehlen. 14 Strategien sind
  deshalb ungeprüft, 10 nur zum Teil.
- **Pokale:** Nationale Pokalspiele kennt die Quelle nicht; Pausen zwischen Spielen können kürzer sein als gerechnet.
- **Viele Tests:** Bei rund 50 geprüften Zeilen landet eine schon durch Zufall im Plus. Deshalb die zwei
  Hälften, der 95-%-Bereich – und der Vorwärtstest.
- **Keine Zusage:** Auch eine bestätigte Strategie kann morgen aufhören zu tragen.

## Stand der Gegenproben

GEGENPROBEN
