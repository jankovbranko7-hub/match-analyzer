# Regeln

**Das System ist `spielbild/SPIELBILD.md` – genau so, wie es dort steht, und nichts sonst.**
Der Nutzer hat am 06.12.2026 entschieden: „Spielbild soll komplett alles Alte definitiv ersetzen
und es soll keine alten Analyse-Berichte oder Daten mehr aufrufen.“

**Nichts Altes aufrufen.** Das frühere System (`SYSTEM.md`, `system/`, `scripts/`, `references/`,
`evals/`, `reports/`, `research_notes/`, der alte Änderungsverlauf) ist entfernt. Es wird nicht
wiederhergestellt, nicht aus dem Git-Verlauf gelesen und nicht als Vergleich, Maßstab oder Quelle
benutzt – keine alten Analysen, keine alten Trefferquoten, keine früheren Lesarten. Jede Analyse
entsteht neu aus dem heute gebauten Topf des Spiels und heute gelesenen Quellen. Tipp-Speicher und
Lernliste dieses Systems werden nur beim Auswerten gelesen und für den Abgleich mit den Lehren auf
Probe, wenn Tipp und Prüfung feststehen – nie, um Spielbild oder Tipp zu bilden.

**Eigener Branch `spielbild`** (Nutzer 16.12.: „Ich möchte, dass alles auf einem eigenen Branch läuft
und dort alles neu aufgebaut wird“): Das System lebt im Branch `spielbild` – Regeln, Skripte,
Tipp-Speicher, Lernliste. Jeder Chat arbeitet auf dem Stand dieses Branches und speichert dorthin. Nach
`main` geht nichts, solange der Nutzer es nicht verlangt. Steht in einem Chat diese Regel nicht im
Arbeitsverzeichnis (er wurde auf `main` gestartet), zuerst `git fetch origin spielbild` und auf diesem
Stand arbeiten – und dem Nutzer sagen, dass er Chats auf dem Branch `spielbild` starten soll.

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

**Eigener Tipp-Speicher** (Nutzer 16.12.: „Einen eigenen Speicher, wo jeder einzelne Chat dann seinen
Tipp speichert. Die Tipps wie Over, Under 2,5, BTTS Yes/No, Sieg Heim, Sieg auswärts“): Der Speicher ist
`spielbild/tipps/` – eine Datei je Spiel. Steht der Tipp nach der Gegenprüfung fest, speichert der Chat
ihn mit `spielbild/speicher.py neu …` und bringt die Datei sofort in den Branch `spielbild`. Gespeichert
wird immer genau eine der sechs Wettarten (Heimsieg, Auswärtssieg, Over 2.5, Under 2.5, BTTS Ja,
BTTS Nein), dazu Quote, ⚠️, Prüfung, Bild und Meldungen. Kein Chat überschreibt die Datei eines anderen.
Die 15 Tipps aus Batch 1 bis 4 bleiben als Archiv in `spielbild/protokoll.md`.

**Ausgabe – kurz und eindeutig:** Im Chat steht der Tipp in wenigen Zeilen – Spiel, Tipp mit einem
Satz, Quote (nötig) und Preis-Vermerk, ⚠️ Gefahr oder „freigegeben“, Gegenprüfung. Die vollständige
Analyse steht als Datei (`ausgabe/DATUM/Spiel-ID.md`).

**Quote, Abgabe-Liste, schlankere Prüfung** (Nutzer 09.12.: „Ja“ auf den Vorschlag): Unter jedem Tipp
und im Tipp-Speicher stehen die Quote aus dem Topf und die nötige Trefferquote (100 / Quote) – nur Anzeige,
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

**Sports Mole und Länder-News je Team – beide zu jedem Spiel** (Nutzer 16.12.: „Sports Mole und
länderspezifische News je Team, diese beiden rein“): Die Sports-Mole-Vorschau steht im Topf; findet das
Skript keine, wird einmal von Hand gesucht, sonst steht „Sports Mole: fehlt“. Für **jedes der beiden
Teams** wird mindestens eine Quelle aus seinem Land gelesen, in der Landessprache, mit dem Stand des
Spieltags (`spielbild/quellen.md`; im Europapokal das Land des jeweiligen Vereins). Fehlt die
Länderquelle für ein Team, steht „fehlt“, und ein Tipp, der an den News dieses Teams hängt, bekommt ⚠️.

**Nicht im System** (Nutzer 09.12. und 16.12.): Sportmonks, Trainerwechsel, Wetter, ein
Aufstellungs-Check kurz vor dem Anpfiff (die Tipps werden vorher abgegeben).

**Auswerten – je Spiel, sofort** (Nutzer 06.12.; seit 15.12. je Spiel statt je Batch): Zu Beginn jedes
Chats – vor der neuen Analyse – wird der neueste Stand des Branches `spielbild` geholt und jeder Tipp
ausgewertet, der im Speicher noch offen ist und dessen Spiel beendet ist (`spielbild/speicher.py liste
--offen`, `spielbild/ergebnis.py`, `spielbild/newscheck.py`, `spielbild/bilanz.py`), ohne dass der Nutzer
es sagen muss; das Ergebnis kommt in die Datei des Spiels (`speicher.py ergebnis …`). „Auswerten“
mit Zeitraum fasst den Speicher zusammen – nur Tipps dieses Systems. Die Trefferquote gilt den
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
- Schlüssel **nie** im Chat erfragen, ausgeben, loggen, in eine Datei schreiben oder committen.
- Ein `HTTP 417` ist das Stundenlimit von FootyStats – dann warten.
- `ausgabe/` wird nicht committet; `spielbild/tipps/` und `spielbild/lernliste.md` schon – nach
  jeder Ausgabe und jeder Auswertung. Saison-IDs und Namensvarianten: `spielbild/api_hinweise.md`.
- Speichern in den Branch: vor dem Auswerten und vor dem Speichern `git fetch origin spielbild` und den
  neuesten Stand übernehmen. Der Chat committet seine Datei auf seinem eigenen Arbeitsbranch, schiebt
  ihn hoch, öffnet einen Pull Request **mit dem Ziel `spielbild`** (nicht `main`) und mergt ihn. Erst
  dann ist der Tipp gespeichert – im Chat steht der Dateiname.
- Mergen: Einträge, die nur `spielbild/tipps/` und `spielbild/lernliste.md` betreffen, werden ohne
  Rückfrage in den Branch `spielbild` gemergt (Nutzer 16.12.: jeder Chat speichert seinen Tipp im
  Speicher; 06.12. zum Protokoll: „Ja darfst du“). Jede andere Änderung – am System, an Skripten, an
  diesen Regeln – wird nur auf das Ja des Nutzers hin gemergt, und nach `main` gar nichts ohne sein Ja.

Antworten auf Deutsch.
