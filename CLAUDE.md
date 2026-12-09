# Regeln (Branch `wertwette`)

**Auf diesem Branch liegt das Programm „Wertwette“ – `wertwette/WERTWETTE.md`.** Es ist aus dem Buch
„Winning Soccer Bets with AI“ entstanden (Nutzer 09.12.2026: eigenes Programm, eigener Branch, gleiche
Umgebung, gleiches Repo). Das System „Spielbild“ liegt auf `main` und hat mit diesem Branch nichts zu tun:
Hier wird nichts von dort gelesen, benutzt oder verglichen, und dieser Branch wird nicht nach `main` gemergt.

**Der Grundsatz** (Nutzer 09.12.2026: „Picke nur das Positive aus den Büchern raus“): Als Tipp kommt nur
heraus, was gegen echte Ergebnisse gerechnet wurde und dabei in Entwicklungs- **und** Prüf-Saisons im Plus lag
(`wertwette/PRUEFBERICHT.md`, Abschnitt „Das Positive“). Die Stufe in `analyse.py` folgt allein `pruefung.json` –
nie einem Eindruck, nie dem Gedächtnis. Ein Spiel ohne Tipp bleibt ohne Tipp.

**Stufen:** WETTE (bestanden, gesichert – zurzeit keine) · PLUS (im Plus, genug Wetten, nicht gesichert) ·
PLUS (dünn) (im Plus auf zu wenigen Wetten) · KEINE WETTE. Bei jedem PLUS-Tipp stehen Ertrag und Unsicherheit
der Rückrechnung dabei; dass das Plus nicht gesichert ist, wird nie weggelassen. Ob der Nutzer PLUS-Tipps mit
Geld spielt, entscheidet er.

**Ablauf, wenn der Nutzer einen Tag, Zeitraum oder Spiele schickt:**
1. Vorher abrechnen, sobald Spiele beendet sind: `FOOTYSTATS_KEY="$APIKEY" python3 wertwette/protokoll.py` – Bilanz nennen.
2. Tag oder Zeitraum: `… analyse.py --plus DATUM [bis DATUM] [Filter] --eintragen` – nur das Positive, über alle Ligen.
3. Einzelne Spiele: `… analyse.py --suche heim gast` (ID finden), dann `… analyse.py ID … --ordner ausgabe/DATUM
   --eintragen` – Datenblatt je Spiel als Datei.
4. Im Chat: Tabelle Spiel | Liga | Anstoß | Tipp | Quote | nötig | Stufe | Grundlage | Rückrechnung, darunter in
   einem Satz, was die Stufen heißen. Liegt eine PLUS-Variante im Protokoll nach 100 abgerechneten Tipps im
   Minus, wird das gesagt.

**Fest:**
- Keine Zahl und kein Wissen über Kader, Trainer, Verletzungen oder Form aus dem Gedächtnis. Fehlt etwas in
  den Daten, steht „fehlt“.
- „Wert laut Modell“ ist Auskunft, kein Tipp – das Modell trifft schlechter als der Markt (Prüfbericht 3, 4).
- Keine Kombiwetten (Prüfbericht 8). Einsatz: 1 Einheit = 2 % der Bank, nie erhöhen, um aufzuholen.
- Nichts schönreden: Steht eine Regel im Minus, wird das so gesagt.

**Neue Regeln und Änderungen** nur, wenn der Nutzer es verlangt. Eine neue Idee kommt als neue Regel mit
eigener Nummer in `regeln.py`, danach `backtest.py` und `selbsttest.py`. An einer Regel wird nicht gedreht,
bis sie in den Prüf-Saisons gut aussieht; eine geänderte Regel ist eine neue Regel. Der Prüfbericht nennt
immer alle geprüften Regeln.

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
