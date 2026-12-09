# Regeln (Branch `wertwette`)

**Auf diesem Branch liegt das Programm „Wertwette“ – `wertwette/WERTWETTE.md`.** Es ist aus dem Buch
„Winning Soccer Bets with AI“ entstanden (Nutzer 09.12.2026: eigenes Programm, eigener Branch, gleiche
Umgebung, gleiches Repo). Das System „Spielbild“ liegt auf `main` und hat mit diesem Branch nichts zu tun:
Hier wird nichts von dort gelesen, benutzt oder verglichen, und dieser Branch wird nicht nach `main` gemergt.

**Der Grundsatz:** Gewettet wird nur, was gegen echte Ergebnisse gerechnet wurde und bestanden hat
(`wertwette/PRUEFBERICHT.md`). Die Ampel in `analyse.py` folgt allein `pruefung.json` – nie einem Eindruck,
nie dem Gedächtnis. „KEINE WETTE“ ist ein gültiges Ergebnis; es wird nicht durch einen Tipp ersetzt.

**Ablauf, wenn der Nutzer Spiele oder ein Datum schickt:**
1. `FOOTYSTATS_KEY="$APIKEY" python3 wertwette/analyse.py --datum DATUM [Filter]` oder `--suche heim gast` – IDs finden.
2. `… analyse.py ID … --ordner ausgabe/DATUM --eintragen` – Datenblatt je Spiel, Ampel, Protokoll.
3. Im Chat: Tabelle Spiel | Anstoß | Ampel | Regel → Markt @Quote, darunter in einem Satz, was das heißt
   (WETTE = 1 Einheit; BEOBACHTUNG = nur Papier, kein Einsatz; KEINE WETTE = kein Einsatz). Das Datenblatt
   je Spiel als Datei.
4. Vor der nächsten Analyse und sobald Spiele beendet sind: `… protokoll.py` – abrechnen, Bilanz nennen.

**Fest:**
- Keine Zahl und kein Wissen über Kader, Trainer, Verletzungen oder Form aus dem Gedächtnis. Fehlt etwas in
  den Daten, steht „fehlt“.
- „Wert laut Modell“ ist Auskunft, kein Tipp – das Modell trifft schlechter als der Markt (Prüfbericht 3, 4).
- Keine Kombiwetten (Prüfbericht 8). Einsatz: 1 Einheit = 2 % der Bank, nie erhöhen, um aufzuholen.
- Nichts schönreden: Steht eine Regel im Minus, wird das so gesagt.

**Neue Regeln und Änderungen** nur, wenn der Nutzer es verlangt. Eine neue Idee kommt als neue Regel mit
eigener Nummer in `regeln.py`, danach `backtest.py` und `selbsttest.py`. An einer Regel wird nicht gedreht,
bis sie in den Prüf-Saisons gut aussieht; eine geänderte Regel ist eine neue Regel. Der Prüfbericht nennt
immer alle geprüften Regeln. Eine Regel, die neu besteht, läuft zuerst 50 Wetten auf dem Papier.

**Neu rechnen** einmal im Monat oder auf Zuruf: `daten.py --frisch`, `backtest.py`, `selbsttest.py`. Ändert
sich ein Urteil, wird es dem Nutzer gesagt. Scheitert der Selbsttest, wird nichts ausgegeben, bis der Fehler
behoben ist.

## Technik

- FootyStats: Der Key liegt in der Umgebung als `APIKEY`; Aufruf mit `FOOTYSTATS_KEY="$APIKEY"` davor. Fehlt
  er: dem Nutzer sagen, dass er ihn in den Umgebungseinstellungen hinterlegen soll.
- Schlüssel **nie** im Chat erfragen, ausgeben, loggen, in eine Datei schreiben oder committen.
- Ein `HTTP 417` ist das Stundenlimit von FootyStats (1.800 Abfragen) – dann warten.
- Nach einem frischen Start ist der Zwischenspeicher leer: erst `daten.py` (rund 290 Abfragen, ein paar Minuten).
- `wertwette/daten/` und `ausgabe/` werden nicht committet. `wertwette/protokoll.csv`, `PRUEFBERICHT.md` und
  `pruefung.json` schon – nach jeder Eintragung, Abrechnung und jedem neuen Bericht, auf den Branch `wertwette`.

Antworten auf Deutsch.
