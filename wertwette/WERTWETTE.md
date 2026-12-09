# Wertwette

Ein Programm aus dem Buch „Winning Soccer Bets with AI“ – gebaut so, dass es sich selbst prüft.

**Der eine Grundsatz** (Nutzer 09.12.2026: „Picke nur das Positive aus den Büchern raus“): Als Tipp kommt
nur heraus, was gegen echte Ergebnisse gerechnet wurde und dabei **im Plus** lag – in den Entwicklungs-Saisons
und in den Prüf-Saisons. Alles andere aus dem Buch fällt weg.

## Wo es steht (Stand des Prüfberichts)

Die Rückrechnung über rund 66.000 Ligaspiele seit 2022 sagt:

- **Keine Regel des Buchs schlägt die Quoten.** Alle liegen im Minus, meist zwischen 3 und 8 % je Wette.
- **Das Modell des Programms trifft schlechter als der Markt.** Von 65 Varianten „wetten, wenn das Modell Wert
  sieht“ besteht keine; drei liegen knapp im Plus, bei viel zu wenigen Wetten, um etwas zu heißen.
- **Das Positive:** Von 93 geprüften Varianten lagen 4 in beiden Zeiträumen im Plus (`PRUEFBERICHT.md`,
  Abschnitt „Das Positive“). Alle vier hängen am selben Gedanken: **BTTS Ja oder Over 1.5 dort, wo das Modell
  Wert sieht** – am stärksten, wenn beide Teams zuletzt regelmäßig getroffen haben.

| Variante | Wetten | Ertrag | Unsicherheit | Stufe |
|---|---|---|---|---|
| B4 + Modell: beide Teams trafen in mind. 8 ihrer letzten 10 Spiele, Modell sieht Wert → BTTS Ja | 2137 | +2,1 % | ± 3,9 % | PLUS |
| B5 + Modell: beide Teams trafen in jedem ihrer letzten 5 Spiele, Modell sieht Wert → BTTS Ja | 591 | +2,1 % | ± 7,4 % | PLUS (dünn) |
| BTTS Ja, wenn das Modell mindestens 20 % Wert sieht | 353 | +0,6 % | ± 12,6 % | PLUS (dünn) |
| Over 1.5, wenn das Modell mindestens 20 % Wert sieht | 214 | +3,6 % | ± 15,1 % | PLUS (dünn) |

- **Gesichert ist keines davon.** Bei jeder Zeile ist die Unsicherheit größer als der Ertrag: Der wahre Wert der
  ersten Zeile kann ebenso gut bei −1,8 % wie bei +6,0 % liegen. Und bei 93 Versuchen sind ein paar Plus-Zeilen
  auch dann zu erwarten, wenn nichts dahintersteckt. Das Positive ist also ein **Kandidat**, kein Beweis – ob es
  hält, zeigt das Protokoll der kommenden Spiele.
- **Sicher belegt** ist, was Geld spart: Hohe Quoten und Kombiwetten sind die teuersten Wetten.

Die genauen Zahlen: `PRUEFBERICHT.md`. Wie das Buch Stück für Stück eingeordnet ist: `BUCH.md`.

## Was das Programm kann

| Datei | Aufgabe |
|---|---|
| `daten.py` | lädt Ligen und Spiele von FootyStats und legt sie lokal ab (eine Abfrage je Saison) |
| `modell.py` | Stand jedes Teams **vor** einem Spiel; daraus Wahrscheinlichkeiten für 13 Märkte |
| `regeln.py` | die prüfbaren Aussagen des Buchs als Regeln B1–B12, jede mit ihrer Stelle im Buch |
| `backtest.py` | Rückrechnung: Regeln, Modell, Kombis, Goal Escalator, Ligen → `PRUEFBERICHT.md`, `pruefung.json` |
| `analyse.py` | kommende Spiele: nur das Positive (`--plus`); je Spiel Datenblatt, Markt gegen Modell, Stufe |
| `protokoll.py` | jeder Tipp, abgerechnet nach dem Spiel, mit Bilanz je Stufe und Variante |
| `selbsttest.py` | prüft, ob das Programm richtig rechnet |

## So gehst du vor

**1. Zeitraum schicken.** Schreib „Wertwette“ und dazu einen Tag oder Zeitraum, wenn du willst mit Liga:

> Wertwette: Samstag
> Wertwette: Freitag bis Montag, Bundesliga

Dann läuft „nur das Positive“ über alle Ligen des Abos:

```
FOOTYSTATS_KEY="$APIKEY" python3 wertwette/analyse.py --plus 2026-12-12 bis 2026-12-14 --eintragen
```

Willst du zu einzelnen Spielen das ganze Datenblatt, nenn die Spiele:

```
FOOTYSTATS_KEY="$APIKEY" python3 wertwette/analyse.py --suche koeln leipzig                       # ID finden
FOOTYSTATS_KEY="$APIKEY" python3 wertwette/analyse.py 8572468 --ordner ausgabe/2026-12-12 --eintragen
```

**2. Antwort lesen.** Im Chat steht je Tipp eine Zeile: Spiel | Liga | Anstoß | Tipp | Quote | nötige
Trefferquote | Stufe | Grundlage | Rückrechnung. Spiele ohne Tipp erscheinen nicht.

| Stufe | Bedeutung | Einsatz |
|---|---|---|
| **WETTE** | es gilt eine Variante, die die Rückrechnung bestanden hat (gesichert) – zurzeit keine | 1 Einheit |
| **PLUS** | Variante lag in beiden Zeiträumen im Plus, mit genug Wetten – nicht gesichert | wenn, dann 1 Einheit |
| **PLUS (dünn)** | wie PLUS, aber auf zu wenigen Wetten | wenn, dann höchstens 1 Einheit |
| **KEINE WETTE** | alles andere – wird bei `--plus` nicht gezeigt | keiner |

Ob du PLUS-Tipps mit Geld spielst oder erst mitlaufen lässt, entscheidest du. Ins Protokoll kommen sie so oder
so, mit 1 Einheit gerechnet – nur so zeigt sich, ob das Plus der Rückrechnung in echten Spielen hält.

**3. Nach den Spielen abrechnen.**

```
FOOTYSTATS_KEY="$APIKEY" python3 wertwette/protokoll.py
```

trägt die Ergebnisse ein und zeigt die Bilanz: Trefferquote gegen nötige Trefferquote, Einheiten, Ertrag,
größter Rückgang, längste Verlustserie – getrennt nach Stufe und nach Variante.

**4. Einmal im Monat neu rechnen** (oder wenn du es sagst):

```
FOOTYSTATS_KEY="$APIKEY" python3 wertwette/daten.py --frisch
python3 wertwette/backtest.py
python3 wertwette/selbsttest.py
```

Fällt eine Variante aus dem Plus oder kommt eine dazu, steht das im neuen Abschnitt „Das Positive“, und die
Tipps folgen von selbst.

**5. Eigene Ideen prüfen lassen.** Das ist der eigentliche Nutzen: Nenn eine Regel („Heimteam nach zwei
Niederlagen gegen Aufsteiger“), sie kommt als neue Regel in `regeln.py`, und nach einer halben Minute steht
fest, was sie in 66.000 Spielen gebracht hätte – bevor Geld darauf liegt.

## Regeln des Programms

- **Im Plus** (Stufe PLUS) heißt: Ertrag über null in den Entwicklungs-Saisons (Beginn 2022–2024) **und** in den
  Prüf-Saisons (Beginn ab 2025), dort mindestens 300 Wetten. Mit weniger Wetten: PLUS (dünn).
- **Bestehen** (Stufe WETTE) heißt zusätzlich: Der Ertrag über alles bleibt auch nach Abzug von zwei
  Standardfehlern über null.
- **Die Prüf-Saisons sind nur zum Messen da.** An einer Regel wird nicht gedreht, bis sie dort gut aussieht –
  sonst misst die Prüfung nichts mehr. Eine geänderte Regel ist eine neue Regel mit eigener Nummer.
- **Je mehr Regeln geprüft werden, desto eher besteht eine durch Zufall.** Der Prüfbericht nennt deshalb immer
  alle geprüften Regeln, nicht nur die guten.
- **Abbruch:** Liegt eine PLUS-Variante im Protokoll nach 100 abgerechneten Tipps im Minus, wird das gesagt –
  dann spricht mehr für Zufall als für einen Vorteil.
- **Einsatz:** 1 Einheit = 2 % der Bank, am Monatsanfang neu gerechnet. Nie erhöhen, um Verluste aufzuholen.
  Keine Kombiwetten.
- **Fehlt etwas in den Daten, steht „fehlt“.** Nichts wird geschätzt, nichts aus dem Gedächtnis ergänzt.
- **Der Schlüssel** kommt aus der Umgebung (`APIKEY`) und wird nie ausgegeben, geloggt oder gespeichert.

## Wie das Programm geprüft ist

- **Selbsttest** (`selbsttest.py`, 82 Prüfungen): Wahrscheinlichkeiten gegen geschlossene Formeln; Abrechnung aller
  13 Märkte; kein Blick in die Zukunft (spätere Ergebnisse werden verfälscht, der Stand davor darf sich nicht
  ändern); 300 Team-Stände ein zweites Mal direkt aus den Rohdaten gerechnet; Quoten gegen Wirklichkeit
  (vertauschte Felder fielen auf); jede Regel an einer erfundenen Saison; Protokoll; mit `--netz` eine Saison
  zweimal frisch geladen und verglichen.
- **Unabhängige Gegenprüfung** (09.12.2026, eigener Agent, eigene Skripte, ohne den Programmcode zu benutzen):
  Modell, alle 14 Regeln und die Statistik aus den Rohdaten nachgebaut – gleiche Zahlen wie der Prüfbericht.
  Gefunden und behoben: fehlende Halbzeitstände der Quelle galten als 0:0 (machte eine Zeile zum Scheingewinn);
  echte Nullen bei Schüssen aufs Tor und Ecken galten als „fehlt“; xG und Tore der Regel B10 stammten nicht aus
  denselben Spielen; der Text von B11 nannte 4 statt 4,5 Tage; Spiele, die beim Anpfiff noch liefen, galten als
  bekannt; künftige Saisons wären in keinem Zeitraum gezählt worden; dieselbe Wette hätte doppelt im Protokoll
  stehen können; unmögliche Quoten wurden mitgerechnet; zwei Sätze im Bericht standen fest im Code statt aus den
  Zahlen zu folgen. Kein Urteil hat sich dadurch geändert.
- **Nicht prüfbar:** ob die Quoten in FootyStats Schlussquoten sind und ob verschobene Spiele überall das neue
  Datum tragen (die Indizien sprechen dafür).

## Grenzen

- **Ausfälle, Aufstellungen, Wetter, Taktik** kennt das Programm nicht (FootyStats führt sie nicht). Die Quoten
  kennen sie.
- **Live-Wetten** gehen nicht: keine Live-Daten.
- **Eine Quotenquelle.** Die Quoten stammen aus FootyStats, mit rund 7–8 % Marge im 1X2. Wer bei einem
  Anbieter mit kleinerer Marge spielt, verliert weniger – dass eine Regel dort ins Plus dreht, ist damit
  nicht gezeigt.
- **Die Tabelle** ist aus den Spielen gerechnet, ohne Gruppen, Konferenzen und Punktabzüge.
- **„Markt (ohne Marge)“** rechnet die Marge anteilig heraus. Klare Favoriten treffen in Wirklichkeit etwas
  öfter, als diese Zahl sagt (Prüfbericht 1, nach Höhe der Quote).
- **Viele Versuche.** Geprüft wurden 93 Varianten (14 Regeln, 14 Verbindungen, 65 Wertwetten). Bei so vielen kann
  eine durch Zufall gut aussehen – deshalb zählt am Ende das Protokoll, nicht die Rückrechnung.
- **Nur Ligaspiele** der 45 Ligen des FootyStats-Abos. Europapokal dient nur als Spielplan (Regel B11).
- **Zwischenspeicher** (`wertwette/daten/`) und `ausgabe/` werden nicht committet; nach einem frischen Start
  lädt `daten.py` alles neu (rund 290 Abfragen, Stundenlimit 1.800).
