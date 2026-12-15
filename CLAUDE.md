# Regeln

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

**Ein Chat, ein Spiel – ohne Agenten** (Nutzer 15.12.: „Agent je Batch raus. Es muss eine neue
Formulierung her. Da ich ja je Spiel ein Chat nutzen werde.“): Jeder Chat bearbeitet ein Spiel, von
Anfang bis Ende, und fängt neu an – er kennt keinen anderen Chat. News und Gegenprüfung macht der Chat
selbst; es wird kein Agent gestartet, auch nicht für die Auswertung. Batches und Batch-Nummern gibt es
nicht mehr: Das Spiel heißt „Heim – Gast (Spiel FOOTYSTATS-ID)“. Schickt der Nutzer doch mehrere Spiele
in einem Chat, wird eines nach dem anderen vollständig bearbeitet.

**Immer der ganze Ablauf** aus `SPIELBILD.md`: Spiel zuordnen → Topf bauen (`spielbild/topf.py`) → News
vervollständigen (im selben Chat) → Spielbild → sechs Märkte (Heimsieg, Auswärtssieg, Over 2.5,
Under 2.5, BTTS Ja, BTTS Nein) → Tipp, dann ⚠️ → Gegenprüfung (im selben Chat) → Ausgabe.

**Zu jedem Spielbild ein präziser Tipp** (Nutzer 06.12.): immer genau eine der sechs Wettarten, nie
„keine Wette“. Ist das Bild knapp oder hat der Topf Lücken, wird trotzdem getippt – mit ⚠️ und Grund.

**Die Gegenprüfung bestätigt nicht nur** (Nutzer 06.12.; seit 15.12. ohne Agenten): Sie sucht Fehler.
Die tragenden Zahlen werden im Topf noch einmal nachgeschlagen, die tragenden Meldungen an der Quelle;
dann wird der stärkste Fall für die Gegenseite des Tipps und für den zweitbesten Markt aufgeschrieben
und geprüft, ob der abgegebene Tipp dem gerecht wird, was aus Analyse und Spielbild entsteht. Ist er es
nicht, wird der Tipp neu gewählt und noch einmal geprüft. Sie ist kein unabhängiger zweiter Blick mehr
– das steht so in `SPIELBILD.md` unter „Grenzen“.

**Fest:** keine Schwellen, keine Backtests, keine Zahl und kein Wissen über Kader, Trainer oder
Verletzungen aus dem Gedächtnis; fehlt etwas, steht „fehlt“. Am System wird nur etwas geändert,
wenn der Nutzer es verlangt.

**Ausgabe – kurz und eindeutig:** Im Chat steht der Tipp in wenigen Zeilen – Spiel, Tipp mit einem
Satz, Quote (nötig) und Preis-Vermerk, ⚠️ Gefahr oder „freigegeben“, Gegenprüfung. Die vollständige
Analyse steht als Datei (`ausgabe/DATUM/Spiel-ID.md`).

**Quote, Abgabe-Liste, schlankere Prüfung** (Nutzer 09.12.: „Ja“ auf den Vorschlag): Unter jedem Tipp
und im Protokoll stehen die Quote aus dem Topf und die nötige Trefferquote (100 / Quote) – nur Anzeige,
nie Grund für Tipp oder ⚠️; jede Auswertung nennt die Bilanz in Einheiten (1 Einheit je Tipp). Vor der
Prüfung wird die Abgabe-Liste aus `SPIELBILD.md` durchgegangen (xG gepaart, Tore gegen xG im Dagegen,
Vorrang begründet, „knapper Tipp“ im ⚠️). Die Gegenprüfung rechnet nicht jede Zahl nach: Das macht
`zahlencheck.py`; sie prüft die tragenden Zahlen auf Zeile, Spalte und Team.

**Vier Lesarten – eingeführt, nicht auf Probe** (Nutzer 09.12.: „Nicht auf Probe sondern einführen
jetzt“): Bei den sechs Märkten gelten die vier Lesarten aus `SPIELBILD.md` – jüngste Form der Abwehr
(L5), beide Abwehrreihen zuletzt dicht, Quoten auf zwei, drei Spielen sind kein Dafür, gepaarte xG
tragen Over oder Under nur klar ab vom Ligaschnitt. Qualitativ gelesen, ohne Grenzwert. Jede
Auswertung zählt je Lesart weiter mit; gestrichen wird nur mit dem Ja des Nutzers.

**Fünf Lesarten aus den Büchern, Preis-Vermerk, Bilanz aufgeschlüsselt** (Nutzer 09.12., zu drei
vorgelegten Wett-Ratgebern: „Führe alle Punkte ins vorhanden Spiel Bild System ein … bis auf Geld und
Auswahl“): Übernommen sind die Denkweisen, nie die Grenzwerte der Bücher. Vor dem Tipp gelten zusätzlich
die Lesarten 5 bis 9 aus `SPIELBILD.md` – BTTS und Over als zwei Fragen (Ergebnisbild), Schnitt ohne
das eine hohe Ergebnis, deutliche Niederlage mit oder ohne Stammkräfte, Rückkehrer nach langer Pause
zählt nicht sofort voll, geht es für ein Team noch um etwas. Qualitativ, ohne Grenzwert; jede
Auswertung zählt sie mit. Unter dem Tipp steht der Preis-Vermerk (gedeckt · knapp · nicht gedeckt ·
nicht lesbar) und, wo messbar, die Quotenbewegung – beides nur Anzeige wie die Quote. Jede Auswertung
zeigt die Bilanz je Wettart und je Liga (`spielbild/bilanz.py`, nur eigene Tipps); daraus wird keine
Auswahl von Ligen und kein Tipp. Geldregeln und Liga-Auswahl gehören nicht zum System.

**News streng, Abgleich nach dem Spiel, zwei xG-Quellen** (Nutzer 09.12.: „Noch offen alles ja“):
„Bestätigt“ ist eine Meldung nur aus erster Hand (Verein, Verband, Trainer wörtlich aus der
Pressekonferenz vor dem Spiel), selbst gelesen und mit Datum – ein Suchauszug bestätigt nie. Jede
Meldung der News-Liste trägt eine Erwartung (fehlt · spielt · Bank · offen); `newscheck.py` gleicht sie
in jeder Auswertung mit der tatsächlichen Aufstellung ab, und eine falsche Meldung, auf der Bild oder
Tipp standen, wird als „News falsch“ erforscht – auch bei gewonnenem Tipp. „Bild richtig – Ergebnis
gegen die Chancen“ gilt nur, wenn die xG von FootyStats und API-Football es beide zeigen; sonst
„unklar“. Für die Lesarten zur jüngsten Form gilt in Ligaspielen L5 nur aus dem Wettbewerb.

**Sportmonks ist wieder Quelle** (Nutzer 15.12.: „Sportmonks einführen wieder als Quelle“; am 09.12.
entfernt): `topf.py` liest dort eine zweite Liste der Ausfälle – mit Art, Beginn und verpassten Spielen
– und eine voraussichtliche Aufstellung. Sportmonks ist ein Datenanbieter wie API-Football: seine
Meldungen sind „gemeldet“, nie „bestätigt“. Es deckt nur die Ligen des gebuchten Pakets ab; sonst steht
„nicht zugeordnet“.

**Nicht im System** (Nutzer 09.12.): Trainerwechsel, Wetter – auch nicht aus Sportmonks –, ein
Aufstellungs-Check kurz vor dem Anpfiff (die Tipps werden vorher abgegeben).

**Auswerten – je Spiel, sofort** (Nutzer 06.12.; seit 15.12. je Spiel statt je Batch): Der Tipp kommt
nach der Ausgabe in `spielbild/protokoll.md`, als eigener Abschnitt. Zu Beginn jedes Chats – vor der
neuen Analyse – wird der neueste Stand des Protokolls geholt und jeder Tipp ausgewertet, der noch offen
ist und dessen Spiel beendet ist (`spielbild/ergebnis.py`, `spielbild/newscheck.py`,
`spielbild/bilanz.py`), ohne dass der Nutzer es sagen muss. „Auswerten“
mit Zeitraum fasst das Protokoll zusammen – nur Tipps dieses Systems. Die Trefferquote gilt den
freigegebenen Tipps (ohne ⚠️); die Tipps mit ⚠️ stehen getrennt daneben.

**Lernen aus Fehlern** (Nutzer 06.12.: „je Batch die falschen Tipps sofort erforschen, um zu sehen, ob
es beim nächsten Mal richtig lag“ – seit 15.12. je Spiel): Jeder falsche Tipp wird in der Auswertung sofort erforscht – was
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
- Sportmonks (`api.sportmonks.com`): Der Zugang liegt in dieser Umgebung als `SPORTMONKS_API_TOKEN`;
  `topf.py` liest ihn selbst. Fehlt er oder ist das Paket abgelaufen, steht im Topf „nicht erreichbar“
  – dem Nutzer sagen, und ohne Sportmonks weiterarbeiten.
- Schlüssel **nie** im Chat erfragen, ausgeben, loggen, in eine Datei schreiben oder committen.
- Ein `HTTP 417` ist das Stundenlimit von FootyStats – dann warten.
- `ausgabe/` wird nicht committet; `spielbild/protokoll.md` und `spielbild/lernliste.md` schon – nach
  jeder Ausgabe und jeder Auswertung. Saison-IDs und Namensvarianten: `spielbild/api_hinweise.md`.
- Mehrere Chats schreiben in dasselbe Protokoll: vor dem Lesen und vor jedem Eintrag `main` neu holen
  (`git fetch origin main`) und den Eintrag auf diesem Stand machen. Lässt sich der Eintrag nicht
  einbringen, weil ein anderer Chat schneller war: neu holen, den eigenen Abschnitt noch einmal anfügen
  – nie den Abschnitt eines anderen Chats überschreiben.
- Mergen: Einträge, die nur `spielbild/protokoll.md` und `spielbild/lernliste.md` betreffen, dürfen ohne
  Rückfrage nach `main` gemergt werden (Nutzer 06.12.: „Ja darfst du“). Jede andere Änderung – am
  System, an Skripten, an diesen Regeln – wird nur auf das Ja des Nutzers hin gemergt.

Antworten auf Deutsch.
