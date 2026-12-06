# Regeln

**Das System ist `spielbild/SPIELBILD.md` – genau so, wie es dort steht, und nichts sonst.**
Der Nutzer hat am 06.12.2026 entschieden: „Spielbild soll komplett alles Alte definitiv ersetzen
und es soll keine alten Analyse-Berichte oder Daten mehr aufrufen.“

**Nichts Altes aufrufen.** Das frühere System (`SYSTEM.md`, `system/`, `scripts/`, `references/`,
`evals/`, `reports/`, `research_notes/`, der alte Änderungsverlauf) ist entfernt. Es wird nicht
wiederhergestellt, nicht aus dem Git-Verlauf gelesen und nicht als Vergleich, Maßstab oder Quelle
benutzt – keine alten Analysen, keine alten Trefferquoten, keine früheren Lesarten. Jede Analyse
entsteht neu aus dem heute gebauten Topf des Spiels und heute gelesenen Quellen. Tipp-Protokoll und
Lernliste dieses Systems werden nur beim Auswerten gelesen, nie für eine Analyse.

**Immer der ganze Ablauf** aus `SPIELBILD.md`, für jedes Spiel: Spiel zuordnen → Topf bauen
(`spielbild/topf.py`) → News vervollständigen (der eine Agent des Batches) → Spielbild → sechs Märkte (Heimsieg,
Auswärtssieg, Over 2.5, Under 2.5, BTTS Ja, BTTS Nein) → Tipp, dann ⚠️ → Prüf-Agent
(`spielbild-pruefer`, derselbe eine Agent des Batches) → Ausgabe.

**Zu jedem Spielbild ein präziser Tipp** (Nutzer 06.12.): immer genau eine der sechs Wettarten, nie
„keine Wette“. Ist das Bild knapp oder hat der Topf Lücken, wird trotzdem getippt – mit ⚠️ und Grund.

**Der Prüf-Agent bestätigt nicht nur** (Nutzer 06.12.): Er bildet erst blind sein eigenes Bild aus dem
Topf und prüft dann gegen, ob der abgegebene Tipp dem gerecht wird, was aus Analyse und Spielbild
entsteht. Ist er es nicht, wird der Tipp neu gewählt und noch einmal geprüft.

**Ein einziger Agent je Batch – für News und Prüfung derselbe** (Nutzer 06.12.: „je Batch der 5 Spiele
ein einziger Prüf-Agent – es soll das Limit nicht extrem auslasten“; „News soll auch nur derselbe
1 Agent je Batch arbeiten“). `spielbild-pruefer` recherchiert erst die News für alle fünf Spiele
(Auftrag A, vor der Analyse) und wird nach den fünf Analysen fortgesetzt und prüft sie nacheinander
(Auftrag B). Nie ein Agent je Spiel, nie ein zweiter Agent daneben.

**Fest:** keine Schwellen, keine Backtests, keine Zahl und kein Wissen über Kader, Trainer oder
Verletzungen aus dem Gedächtnis; fehlt etwas, steht „fehlt“. Am System wird nur etwas geändert,
wenn der Nutzer es verlangt.

**Spiele kommen als Batch:** je Analyse ein Batch mit 5 Spielen, nummeriert. Jedes Spiel heißt
„Batch X · Nr. Y“ – nichts vertauschen. Im Chat: Übersicht (Spiel | Tipp | ⚠️ Gefahr | Prüfung) mit
fünf Tipps und die Liste der freigegebenen Tipps; die vollständige Analyse je Spiel als Datei.

**Auswerten** heißt: die Tipps des genannten Zeitraums aus `spielbild/protokoll.md` gegen die echten
Ergebnisse prüfen (`spielbild/ergebnis.py`) – nur Tipps dieses Systems. Die Trefferquote gilt den
freigegebenen Tipps (ohne ⚠️); die Tipps mit ⚠️ stehen getrennt daneben.

**Lernen aus Fehlern** (Nutzer 06.12.): Nach jeder Ausgabe kommt jeder Tipp ins Tipp-Protokoll. Beim
Auswerten bekommt jeder falsche Tipp eine Einordnung – Bild richtig (Pech) · Bild falsch · News –;
„Bild falsch“ und „News“ kommen in `spielbild/lernliste.md`. Aus einem einzelnen Fehltipp wird nichts
geändert. Erst ein Muster, das mehrfach auftritt, wird ein Vorschlag an den Nutzer – und am System
geändert wird nur mit seinem Ja. Die Lernliste ist keine Regel und wird für Analysen nicht gelesen.

## Technik (nicht Teil des Systems)

- FootyStats: Der Key liegt in dieser Umgebung als `APIKEY`; Aufruf
  `FOOTYSTATS_KEY="$APIKEY" python3 spielbild/topf.py ID … --ordner ausgabe/DATUM`. Fehlt er: dem
  Nutzer sagen, dass er ihn in den Umgebungseinstellungen hinterlegen soll.
- API-Football (`v3.football.api-sports.io`) braucht hier keinen Schlüssel (der Proxy setzt ihn);
  Sportmonks nimmt `SPORTMONKS_API_TOKEN` aus der Umgebung.
- Schlüssel **nie** im Chat erfragen, ausgeben, loggen, in eine Datei schreiben oder committen.
- Ein `HTTP 417` ist das Stundenlimit von FootyStats – dann warten.
- `ausgabe/` wird nicht committet; `spielbild/protokoll.md` und `spielbild/lernliste.md` schon – nach
  jeder Ausgabe und jeder Auswertung. Saison-IDs und Namensvarianten: `spielbild/api_hinweise.md`.

Antworten auf Deutsch.
