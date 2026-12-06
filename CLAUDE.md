# Regeln

**Das System ist `spielbild/SPIELBILD.md` – genau so, wie es dort steht, und nichts sonst.**
Der Nutzer hat am 06.12.2026 entschieden: „Spielbild soll komplett alles Alte definitiv ersetzen
und es soll keine alten Analyse-Berichte oder Daten mehr aufrufen.“

**Nichts Altes aufrufen.** Das frühere System (`SYSTEM.md`, `system/`, `scripts/`, `references/`,
`evals/`, `reports/`, `research_notes/`, der alte Änderungsverlauf) ist entfernt. Es wird nicht
wiederhergestellt, nicht aus dem Git-Verlauf gelesen und nicht als Vergleich, Maßstab oder Quelle
benutzt – keine alten Analysen, keine alten Trefferquoten, keine früheren Lesarten. Jede Analyse
entsteht neu aus dem heute gebauten Topf des Spiels und heute gelesenen Quellen.

**Immer der ganze Ablauf** aus `SPIELBILD.md`, für jedes Spiel: Spiel zuordnen → Topf bauen
(`spielbild/topf.py`) → News vervollständigen → Spielbild → sechs Märkte (Heimsieg,
Auswärtssieg, Over 2.5, Under 2.5, BTTS Ja, BTTS Nein) → Tipp, dann ⚠️ → Prüf-Agent
(`spielbild-pruefer`, ein einziger Agent je Batch für alle fünf Spiele) → Ausgabe.

**Zu jedem Spielbild ein präziser Tipp** (Nutzer 06.12.): immer genau eine der sechs Wettarten, nie
„keine Wette“. Ist das Bild knapp oder hat der Topf Lücken, wird trotzdem getippt – mit ⚠️ und Grund.

**Der Prüf-Agent bestätigt nicht nur** (Nutzer 06.12.): Er bildet erst blind sein eigenes Bild aus dem
Topf und prüft dann gegen, ob der abgegebene Tipp dem gerecht wird, was aus Analyse und Spielbild
entsteht. Ist er es nicht, wird der Tipp neu gewählt und noch einmal geprüft.

**Ein Prüf-Agent je Batch, nicht fünf** (Nutzer 06.12.: „je Batch der 5 Spiele ein einziger Prüf-Agent –
es soll das Limit nicht extrem auslasten“). Er prüft die fünf Spiele nacheinander und wird erst
gestartet, wenn alle fünf Analysen fertig sind. Überhaupt sparsam mit Agenten: keine Agenten je Spiel.

**Fest:** keine Schwellen, keine Backtests, keine Zahl und kein Wissen über Kader, Trainer oder
Verletzungen aus dem Gedächtnis; fehlt etwas, steht „fehlt“. Am System wird nur etwas geändert,
wenn der Nutzer es verlangt.

**Spiele kommen als Batch:** je Analyse ein Batch mit 5 Spielen, nummeriert. Jedes Spiel heißt
„Batch X · Nr. Y“ – nichts vertauschen. Im Chat: Übersicht (Spiel | Tipp | ⚠️ Gefahr | Prüfung) mit
fünf Tipps und die Liste der freigegebenen Tipps; die vollständige Analyse je Spiel als Datei.

**Auswerten** heißt: nur die freigegebenen Tipps (ohne ⚠️) des genannten Zeitraums
gegen die echten Ergebnisse prüfen – nur Analysen dieses Systems.

## Technik (nicht Teil des Systems)

- FootyStats: Der Key liegt in dieser Umgebung als `APIKEY`; Aufruf
  `FOOTYSTATS_KEY="$APIKEY" python3 spielbild/topf.py ID … --ordner ausgabe/DATUM`. Fehlt er: dem
  Nutzer sagen, dass er ihn in den Umgebungseinstellungen hinterlegen soll.
- API-Football (`v3.football.api-sports.io`) braucht hier keinen Schlüssel (der Proxy setzt ihn);
  Sportmonks nimmt `SPORTMONKS_API_TOKEN` aus der Umgebung.
- Schlüssel **nie** im Chat erfragen, ausgeben, loggen, in eine Datei schreiben oder committen.
- Ein `HTTP 417` ist das Stundenlimit von FootyStats – dann warten.
- `ausgabe/` wird nicht committet. Saison-IDs und Namensvarianten: `spielbild/api_hinweise.md`.

Antworten auf Deutsch.
