# Regeln

Auf diesem Branch (`bet-builder-matrix`) liegen zwei getrennte Programme. Welches gilt, entscheidet die
Anfrage des Nutzers:

- **Bet Builder / Zettel / „Matrix“ / Legs / REDO** → `matrix/MATRIX.md` (Abschnitt unten).
- **Spiele als Batch für Tipps** → `spielbild/SPIELBILD.md` (alle Regeln ab „Spielbild“ unten).

Die beiden teilen nichts: Die Matrix liest nichts aus `spielbild/` und umgekehrt; Protokolle, Lehren und
Zahlen des einen sind für das andere keine Quelle.

## Bet Builder Matrix

**Das Programm ist `matrix/MATRIX.md` – genau so, wie es dort steht.** Entstanden am 09.12.2026 aus der
Vorlage des Nutzers („The Bet Builder Matrix Suite – Football Edition“): „Daraus sollte dann ein System
entstehen, was funktioniert“, auf einem eigenen Branch, benannt nach dem Programm.

**Immer der ganze Ablauf** aus `MATRIX.md`: die fünf Fragen (Buchmacher, Legs, Mindest-Trefferquote,
Prop-Grenzen, Ziel-Quote) → Spiel finden → `matrix.py zettel` → `pruefung.py` (Gegenrechnung) → Ausgabe
des Zettels unverändert als normaler Text, nie im Codeblock → echte Quote aus der App (`matrix.py quote`)
→ auf Wunsch `redo` → kurz vor dem Anpfiff `aufstellung` → nach dem Spiel `auswerten`.

**Jede Zahl kommt aus dem Programm.** Keine Trefferquote, kein Spieler, keine Quote, keine Verletzung und
keine Einschätzung aus dem Gedächtnis. Fehlt etwas, steht „fehlt“. Besteht kein Zettel alle Filter, wird
das gesagt – nie wird ein Leg ergänzt, das die Filter nicht besteht, und nie eine Regel still gelockert.

**Zeigt die Gegenrechnung eine Abweichung, wird der Zettel nicht ausgegeben** – die Abweichung geht an
den Nutzer.

**Geändert wird nur, wenn der Nutzer es verlangt** – am Code, an `einstellungen.json`, an `MATRIX.md`.
Nach jeder Änderung am Code: `python3 -m unittest discover -s matrix/tests`.

**Protokoll:** `matrix/protokoll.json` und `matrix/protokoll.md` werden nach jeder Abgabe und jeder
Auswertung committet und gepusht (Branch `bet-builder-matrix`). Nach `main` wird nur auf das Ja des
Nutzers gemergt.

**Technik:** wie unten (FootyStats-Key als `APIKEY`, API-Football über den Proxy, Schlüssel nie ausgeben).
Sportmonks und Wetter sind in dieser Umgebung nicht erreichbar und nicht Teil des Programms.

## Spielbild

**Das System ist `spielbild/SPIELBILD.md` – genau so, wie es dort steht, und nichts sonst.**
Der Nutzer hat am 06.12.2026 entschieden: „Spielbild soll komplett alles Alte definitiv ersetzen
und es soll keine alten Analyse-Berichte oder Daten mehr aufrufen.“

**Nichts Altes aufrufen.** Das frühere System (`SYSTEM.md`, `system/`, `scripts/`, `references/`,
`evals/`, `reports/`, `research_notes/`, der alte Änderungsverlauf) ist entfernt. Es wird nicht
wiederhergestellt, nicht aus dem Git-Verlauf gelesen und nicht als Vergleich, Maßstab oder Quelle
benutzt – keine alten Analysen, keine alten Trefferquoten, keine früheren Lesarten. Jede Analyse
entsteht neu aus dem heute gebauten Topf des Spiels und heute gelesenen Quellen. Tipp-Protokoll und
Lernliste dieses Systems werden nur beim Auswerten gelesen und für den Abgleich mit den Lehren auf
Probe, wenn Tipp und Prüfung feststehen – nie, um Spielbild oder Tipp zu bilden.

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
1 Agent je Batch arbeiten“). `spielbild-pruefer` recherchiert erst die News für alle Spiele des Batches
(Auftrag A, vor der Analyse) und wird nach den Analysen fortgesetzt und prüft sie nacheinander
(Auftrag B). Nie ein Agent je Spiel, nie ein zweiter Agent daneben.

**Fest:** keine Schwellen, keine Backtests, keine Zahl und kein Wissen über Kader, Trainer oder
Verletzungen aus dem Gedächtnis; fehlt etwas, steht „fehlt“. Am System wird nur etwas geändert,
wenn der Nutzer es verlangt.

**Spiele kommen als Batch:** Ein Batch sind die Spiele, die der Nutzer in einer Nachricht schickt – so
viele, wie er schickt, meist fünf oder sechs (Nutzer 09.12.: „ich sende einfach Spiele 5-6 oder so auf
einmal“), in seiner Reihenfolge von 1 an nummeriert. Jedes Spiel heißt „Batch X · Nr. Y“ – nichts
vertauschen. Im Chat: Übersicht (Spiel | Tipp | Quote (nötig) | ⚠️ Gefahr | Prüfung) mit einem Tipp je
Spiel und die Liste der freigegebenen Tipps; die vollständige Analyse je Spiel als Datei.

**Quote, Abgabe-Liste, schlankere Prüfung** (Nutzer 09.12.: „Ja“ auf den Vorschlag): Unter jedem Tipp
und im Protokoll stehen die Quote aus dem Topf und die nötige Trefferquote (100 / Quote) – nur Anzeige,
nie Grund für Tipp oder ⚠️; jede Auswertung nennt die Bilanz in Einheiten (1 Einheit je Tipp). Vor der
Prüfung wird die Abgabe-Liste aus `SPIELBILD.md` durchgegangen (xG gepaart, Tore gegen xG im Dagegen,
Vorrang begründet, „knapper Tipp“ im ⚠️). Der Prüf-Agent rechnet nicht mehr jede Zahl nach: Das macht
`zahlencheck.py`; er prüft die tragenden Zahlen auf Zeile, Spalte und Team.

**Vier Lesarten – eingeführt, nicht auf Probe** (Nutzer 09.12.: „Nicht auf Probe sondern einführen
jetzt“): Bei den sechs Märkten gelten die vier Lesarten aus `SPIELBILD.md` – jüngste Form der Abwehr
(L5), beide Abwehrreihen zuletzt dicht, Quoten auf zwei, drei Spielen sind kein Dafür, gepaarte xG
tragen Over oder Under nur klar ab vom Ligaschnitt. Qualitativ gelesen, ohne Grenzwert. Jede
Auswertung zählt je Lesart weiter mit; gestrichen wird nur mit dem Ja des Nutzers.

**News streng, Abgleich nach dem Spiel, zwei xG-Quellen** (Nutzer 09.12.: „Noch offen alles ja“):
„Bestätigt“ ist eine Meldung nur aus erster Hand (Verein, Verband, Trainer wörtlich aus der
Pressekonferenz vor dem Spiel), selbst gelesen und mit Datum – ein Suchauszug bestätigt nie. Jede
Meldung der News-Liste trägt eine Erwartung (fehlt · spielt · Bank · offen); `newscheck.py` gleicht sie
in jeder Auswertung mit der tatsächlichen Aufstellung ab, und eine falsche Meldung, auf der Bild oder
Tipp standen, wird als „News falsch“ erforscht – auch bei gewonnenem Tipp. „Bild richtig – Ergebnis
gegen die Chancen“ gilt nur, wenn die xG von FootyStats und API-Football es beide zeigen; sonst
„unklar“. Für die Lesarten zur jüngsten Form gilt in Ligaspielen L5 nur aus dem Wettbewerb.

**Nicht im System** (Nutzer 09.12.): Sportmonks, Trainerwechsel, Wetter, ein Aufstellungs-Check kurz vor
dem Anpfiff (die Tipps werden vorher abgegeben).

**Auswerten – je Batch, sofort** (Nutzer 06.12.): Jeder Tipp kommt nach der Ausgabe in
`spielbild/protokoll.md`. Sobald alle Spiele eines Batches beendet sind – spätestens vor dem nächsten
Batch –, wird er ausgewertet (`spielbild/ergebnis.py`, `spielbild/newscheck.py`), ohne dass der Nutzer
es sagen muss. „Auswerten“
mit Zeitraum fasst das Protokoll zusammen – nur Tipps dieses Systems. Die Trefferquote gilt den
freigegebenen Tipps (ohne ⚠️); die Tipps mit ⚠️ stehen getrennt daneben.

**Lernen aus Fehlern** (Nutzer 06.12.: „je Batch die falschen Tipps sofort erforschen, um zu sehen, ob
es beim nächsten Mal richtig lag“): Jeder falsche Tipp wird in der Auswertung sofort erforscht – was
zeigte das Spiel, welcher Satz des Bildes traf nicht zu, was stand im Topf dagegen – und eingeordnet:
Bild richtig (Pech) · Bild falsch · News. Aus „Bild falsch“ und „News“ entsteht eine **Lehre auf
Probe** in `spielbild/lernliste.md`. Liegt ihre Lage in einem späteren Spiel wieder vor, steht das als
Zeile neben dem Tipp (der Tipp bleibt, wie er aus dem Bild entsteht), und die nächste Auswertung
trägt ein, ob die Lehre richtig lag. Am System geändert wird nur mit dem Ja des Nutzers, auf einen
Vorschlag hin. Die Lernliste ist keine Regel: Spielbild, Tipp und ⚠️ entstehen ohne sie.

## Technik (nicht Teil des Systems)

- FootyStats: Der Key liegt in dieser Umgebung als `APIKEY`; Aufruf
  `FOOTYSTATS_KEY="$APIKEY" python3 spielbild/topf.py ID … --ordner ausgabe/DATUM`. Fehlt er: dem
  Nutzer sagen, dass er ihn in den Umgebungseinstellungen hinterlegen soll.
- API-Football (`v3.football.api-sports.io`) ist ein zweiter Datenanbieter neben FootyStats (eigenes Abo,
  hier als verbundener Dienst eingerichtet): braucht keinen Schlüssel, der Proxy setzt ihn. Fällt er
  weg, fehlen Ausfälle, Kader, Belastung, die zweite xG-Quelle und der Abgleich mit der Aufstellung.
- Schlüssel **nie** im Chat erfragen, ausgeben, loggen, in eine Datei schreiben oder committen.
- Ein `HTTP 417` ist das Stundenlimit von FootyStats – dann warten.
- `ausgabe/` wird nicht committet; `spielbild/protokoll.md` und `spielbild/lernliste.md` schon – nach
  jeder Ausgabe und jeder Auswertung. Saison-IDs und Namensvarianten: `spielbild/api_hinweise.md`.
- Mergen: Einträge, die nur `spielbild/protokoll.md` und `spielbild/lernliste.md` betreffen, dürfen ohne
  Rückfrage nach `main` gemergt werden (Nutzer 06.12.: „Ja darfst du“). Jede andere Änderung – am
  System, an Skripten, an diesen Regeln – wird nur auf das Ja des Nutzers hin gemergt.

Antworten auf Deutsch.
