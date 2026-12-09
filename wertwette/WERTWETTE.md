# Wertwette

Ein Programm aus dem Buch „Winning Soccer Bets with AI“ – gebaut so, dass es sich selbst prüft.

**Der eine Grundsatz:** Gewettet wird nur, was gegen echte Ergebnisse gerechnet wurde und bestanden hat.
Alles andere ist Auskunft oder läuft auf dem Papier mit.

## Wo es steht (Stand des Prüfberichts)

Die Rückrechnung über rund 66.000 Ligaspiele seit 2022 sagt:

- **Keine Regel des Buchs schlägt die Quoten.** Alle liegen im Minus, meist zwischen 3 und 8 % je Wette.
- **Das Modell des Programms trifft schlechter als der Markt.** Wo es allein „Wert“ sah, ging Geld verloren.
- **Bestanden hat nichts.** Die Ampel zeigt deshalb für fast jedes Spiel „KEINE WETTE“.
- **Auf Beobachtung** steht eine einzige Verbindung (Regel B4 und Modell zusammen, BTTS Ja): im Plus, aber nicht
  gesichert. Sie läuft auf dem Papier mit, ohne Einsatz.
- **Sicher belegt** ist nur, was Geld spart: Hohe Quoten und Kombiwetten sind die teuersten Wetten.

Das ist kein Mangel des Programms, sondern sein Ergebnis. Ein Programm, das trotzdem zu jedem Spiel einen
Tipp ausgäbe, würde verlieren – das ist gerechnet, nicht vermutet. Die genauen Zahlen: `PRUEFBERICHT.md`.
Wie das Buch Stück für Stück eingeordnet ist: `BUCH.md`.

## Was das Programm kann

| Datei | Aufgabe |
|---|---|
| `daten.py` | lädt Ligen und Spiele von FootyStats und legt sie lokal ab (eine Abfrage je Saison) |
| `modell.py` | Stand jedes Teams **vor** einem Spiel; daraus Wahrscheinlichkeiten für 13 Märkte |
| `regeln.py` | die prüfbaren Aussagen des Buchs als Regeln B1–B12, jede mit ihrer Stelle im Buch |
| `backtest.py` | Rückrechnung: Regeln, Modell, Kombis, Goal Escalator, Ligen → `PRUEFBERICHT.md`, `pruefung.json` |
| `analyse.py` | kommende Spiele: Datenblatt (die Fragen des Buchs, beantwortet), Markt gegen Modell, Ampel |
| `protokoll.py` | jede Wette und Beobachtung, abgerechnet nach dem Spiel, mit Bilanz |
| `selbsttest.py` | prüft, ob das Programm richtig rechnet |

## So gehst du vor

**1. Spiele schicken.** Schreib „Wertwette“ und dazu ein Datum oder die Spiele:

> Wertwette: Samstag, Bundesliga
> Wertwette: Köln – Leipzig, Mainz – Freiburg

Dann geschieht:

```
FOOTYSTATS_KEY="$APIKEY" python3 wertwette/analyse.py --datum 2026-12-12 bundesliga     # Liste mit IDs und Ampel
FOOTYSTATS_KEY="$APIKEY" python3 wertwette/analyse.py 8572468 8572542 --ordner ausgabe/2026-12-12 --eintragen
```

**2. Antwort lesen.** Im Chat steht eine Zeile je Spiel (Spiel | Anstoß | Ampel | Regel → Markt @Quote), je Spiel
gibt es eine Datei mit dem Datenblatt.

| Ampel | Bedeutung | Einsatz |
|---|---|---|
| **WETTE** | eine Regel gilt, die die Rückrechnung bestanden hat | 1 Einheit |
| **BEOBACHTUNG** | eine Regel gilt, die im Plus liegt, aber nicht gesichert ist | keiner – nur Papier |
| **KEINE WETTE** | alles andere | keiner |

**3. Nach den Spielen abrechnen.**

```
FOOTYSTATS_KEY="$APIKEY" python3 wertwette/protokoll.py
```

trägt die Ergebnisse ein und zeigt die Bilanz: Trefferquote gegen nötige Trefferquote, Einheiten, Ertrag,
größter Rückgang, längste Verlustserie – getrennt nach echten Wetten und Papier.

**4. Einmal im Monat neu rechnen** (oder wenn du es sagst):

```
FOOTYSTATS_KEY="$APIKEY" python3 wertwette/daten.py --frisch
python3 wertwette/backtest.py
python3 wertwette/selbsttest.py
```

Ändert sich das Urteil einer Regel, steht das im neuen Prüfbericht, und die Ampel folgt von selbst.

**5. Eigene Ideen prüfen lassen.** Das ist der eigentliche Nutzen: Nenn eine Regel („Heimteam nach zwei
Niederlagen gegen Aufsteiger“), sie kommt als neue Regel in `regeln.py`, und nach einer halben Minute steht
fest, was sie in 66.000 Spielen gebracht hätte – bevor Geld darauf liegt.

## Regeln des Programms

- **Bestehen** heißt: Ertrag über null in den Entwicklungs-Saisons (Beginn 2022–2024) **und** in den
  Prüf-Saisons (Beginn 2025–2026), dort mindestens 300 Wetten, und der Ertrag über alles bleibt auch nach
  Abzug von zwei Standardfehlern über null.
- **Die Prüf-Saisons sind nur zum Messen da.** An einer Regel wird nicht gedreht, bis sie dort gut aussieht –
  sonst misst die Prüfung nichts mehr. Eine geänderte Regel ist eine neue Regel mit eigener Nummer.
- **Je mehr Regeln geprüft werden, desto eher besteht eine durch Zufall.** Der Prüfbericht nennt deshalb immer
  alle geprüften Regeln, nicht nur die guten. Eine Regel, die neu besteht, läuft zuerst 50 Wetten auf dem Papier.
- **Einsatz:** 1 Einheit = 2 % der Bank, am Monatsanfang neu gerechnet. Nie erhöhen, um Verluste aufzuholen.
  Keine Kombiwetten.
- **Fehlt etwas in den Daten, steht „fehlt“.** Nichts wird geschätzt, nichts aus dem Gedächtnis ergänzt.
- **Der Schlüssel** kommt aus der Umgebung (`APIKEY`) und wird nie ausgegeben, geloggt oder gespeichert.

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
- **Nur Ligaspiele** der 45 Ligen des FootyStats-Abos. Europapokal dient nur als Spielplan (Regel B11).
- **Zwischenspeicher** (`wertwette/daten/`) und `ausgabe/` werden nicht committet; nach einem frischen Start
  lädt `daten.py` alles neu (rund 290 Abfragen, Stundenlimit 1.800).
