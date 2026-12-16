# Spielbild – Daten, News, Bild, Gegenprüfung

**Das ist das System – das einzige** (Nutzer 06.12.2026: „Spielbild soll komplett alles Alte definitiv
ersetzen“). Das frühere System, seine Tabellen, Berichte und Auswertungen sind entfernt und werden
nicht mehr herangezogen: keine alten Analysen, keine alten Trefferquoten, keine früheren Fassungen –
auch nicht aus dem Verlauf des Repositorys. Jede Analyse entsteht neu aus dem Topf des Spiels.

Aus zwei Töpfen – **Daten** (FootyStats) und **News** (Sports Mole, Länderquellen je Team,
API-Football) – entsteht je Spiel ein Bild davon, wie das Spiel gespielt wird. Aus dem Bild werden die
sechs Märkte bewertet: **Heimsieg, Auswärtssieg, Over 2.5, Under 2.5, BTTS Ja, BTTS Nein**. Danach
wird gegengeprüft: die tragenden Zahlen, jede Meldung und das Bild selbst.

## Ein Chat, ein Spiel

Der Nutzer hat am 15.12.2026 entschieden: „Agent je Batch raus. Es muss eine neue Formulierung her. Da
ich ja je Spiel ein Chat nutzen werde.“ Und am 16.12.: „Ich möchte, dass alles auf einem eigenen Branch
läuft und dort alles neu aufgebaut wird. Einen eigenen Speicher, wo jeder einzelne Chat dann seinen Tipp
speichert.“ Seitdem gilt:

- **Eigener Branch.** Das System läuft im Branch `spielbild`. Jeder Chat wird auf diesem Branch
  gestartet; dort stehen die Regeln, die Skripte und der Tipp-Speicher.

- **Ein Chat bearbeitet ein Spiel** – vom Zuordnen bis zum Eintrag in den Tipp-Speicher. Batches und
  Batch-Nummern gibt es nicht mehr; das Spiel heißt nach seiner Paarung und seiner FootyStats-Kennung:
  „Heim – Gast (Spiel ID)“. Die Einträge von Batch 1 bis 4 behalten ihren Namen.
- **Ohne Agenten.** News und Gegenprüfung macht der Chat selbst, als eigene Schritte des Ablaufs. Es
  wird kein Agent gestartet – nicht für die News, nicht für die Prüfung, nicht für die Auswertung.
- **Jeder Chat fängt neu an.** Er kennt keinen anderen Chat. Was er braucht, baut er selbst: den Topf,
  die News, das Bild. Aus früheren Chats zählt nur, was im Tipp-Speicher und in der Lernliste steht –
  und das nur für die Auswertung und den Abgleich mit den Lehren auf Probe.
- **Jeder Chat speichert seinen Tipp** im Tipp-Speicher (`spielbild/tipps/`, eine Datei je Spiel) – immer
  eine der sechs Wettarten: Heimsieg, Auswärtssieg, Over 2.5, Under 2.5, BTTS Ja, BTTS Nein.
- Schickt der Nutzer in einem Chat doch mehrere Spiele, wird eines nach dem anderen vollständig
  bearbeitet – jedes mit eigenem Topf, eigener Analyse-Datei und eigener Datei im Tipp-Speicher.

## Ablauf je Spiel (immer in dieser Reihenfolge)

1. **Spiel exakt zuordnen.** `python3 spielbild/topf.py --liste DATUM [Liga oder Team]` zeigt die Spiele
   mit ihrer FootyStats-Kennung; fehlt eines, `--suche SAISON-ID Teil-Heim Teil-Gast`. Ein ähnlicher Name
   ist das falsche Spiel; eine Namensvariante desselben Klubs (`api_hinweise.md`) ist dasselbe Spiel.
2. **Topf bauen.** `FOOTYSTATS_KEY="$APIKEY" python3 spielbild/topf.py ID [ID …] --ordner ausgabe/DATUM`
   schreibt je Spiel eine `.md` (zum Lesen) und eine `.json` (für die Gegenprüfung).
   Zuerst die Abschnitte „Zuordnung“ und „Gegenproben“ lesen:
   - Weichen die zwei FootyStats-Lesungen voneinander ab → Topf neu bauen, bis beide gleich sind; erst
     dann wird analysiert. Bleibt eine Abweichung, steht sie mit Feld und beiden Werten in der Analyse,
     und der Tipp bekommt ⚠️.
   - Weicht FootyStats von der Tabelle bei API-Football ab → erst klären, welche Quelle stimmt, und es in
     der Analyse nennen. Meist ist ein Spiel in einer Quelle noch nicht verbucht.
   - Ist API-Football nicht zugeordnet, fehlt dieser Teil des News-Topfs. Dann steht in
     der Analyse „fehlt“, und Sports Mole und die Länderquellen tragen die News allein. Nie raten.
3. **News vervollständigen – im selben Chat.** Zwei Quellen gehören zu jedem Spiel (Nutzer 16.12.):
   **Sports Mole** – die Vorschau steht im Wortlaut im Topf – und **länderspezifische News je Team**:
   je Team mindestens eine Quelle aus seinem Land, in der Landessprache, per Websuche oder direktem
   Abruf, **mit dem Stand des Spieltags** (Tabelle am Ende des Topfs, aus `quellen.md`). Die Ausfälle
   laut API-Football stehen daneben im Topf. Ergebnis ist die **News-Liste** (Abschnitte „News
   recherchieren“ und „News-Liste“ unten), gespeichert als `news_<ID>.md` im Ordner des Topfs.
4. **Spielbild schreiben** – die sieben Fragen unten, jede mit Feld und Zahl aus dem Topf.
5. **Die sechs Märkte bewerten** – je Markt dafür und dagegen.
6. **Tipp abgeben, dann ⚠️ setzen.** Jedes Spielbild bekommt genau einen Tipp aus den sechs Wettarten
   – erst der Tipp nur aus dem Bild, dann das Warnsignal. Danach die **Abgabe-Liste** durchgehen
   (Abschnitt unten) und die Quote des Tipps als Anzeige darunter setzen.
7. **Gegenprüfung – im selben Chat** (Abschnitt unten): Sie bestätigt den Tipp nicht einfach, sie sucht
   Fehler und prüft, ob der Tipp dem gerecht wird, was aus Analyse und Spielbild entsteht. Der Vermerk
   steht in der Analyse.
8. **Ausgabe und Speichern** – erst, wenn Tipp und Prüfung feststehen, der Abgleich mit den Lehren auf
   Probe (Abschnitt „Auswerten und Lernen“); dann der Tipp im Chat, die vollständige Analyse als Datei
   und der Tipp im Tipp-Speicher (`spielbild/speicher.py neu …`, Abschnitt „Tipp-Speicher“).

Zu Beginn jedes Chats – vor der neuen Analyse – wird zuerst ausgewertet, was im Tipp-Speicher noch offen
und schon gespielt ist (Abschnitt „Auswerten und Lernen“).

Der Topf ist eine Momentaufnahme. Er wird am Spieltag gebaut; liegt zwischen Topf und Analyse mehr als
ein halber Tag, oder ist inzwischen ein Spiel eines der Teams gespielt, wird er neu gebaut. Amtliche
Aufstellungen gibt es erst rund eine Stunde vor Anpfiff – steht in der Analyse, ob sie schon da waren.

## Regeln der Präzision

- **Jede Zahl stammt aus dem Topf** und wird mit Zeile und Spalte genannt (z. B. „xG für zu Hause 1,13“).
  Keine Zahl aus dem Gedächtnis. Eigene Rechnungen (Summen, Differenzen) heißen „berechnet“.
- **Kein Wissen aus dem Gedächtnis** über Kader, Trainer, Transfers, Verletzungen, Tabellenstände.
  Es zählt nur, was im Topf steht oder was eine heute gelesene Quelle sagt.
- **Fehlt ein Feld, steht „fehlt“.** Nichts wird geschätzt.
- **Gesamt, zu Hause, auswärts, L10, L6, L5 sind Spalten**, keine eigene Regel. Die passende Spalte ist
  für das Heimteam „zu Hause“, für den Gast „auswärts“.
- **Keine Schwellen, keine festen Grenzwerte.** Die Gewichtung bleibt qualitativ und begründet.
- **Keine Backtests.** Es werden keine alten Spiele durchgerechnet, um Regeln oder Grenzwerte zu
  finden. Gelernt wird nur aus den eigenen Tipps dieses Systems, auf dem Weg im Abschnitt „Auswerten
  und Lernen“ – und am System geändert wird erst mit dem Ja des Nutzers.
- **Nichts Altes.** Frühere Analysen, Berichte und Daten werden nicht aufgerufen. Was über ein Team
  zählt, steht im heute gebauten Topf. Tipp-Speicher und Lernliste gehören zum System, werden aber
  nur beim Auswerten gelesen und für den Abgleich mit den Lehren auf Probe, wenn Tipp und Prüfung
  feststehen – nie, um Spielbild, Märkte, Tipp oder ⚠️ zu bilden.
- **Quoten und Vorhersagen Dritter** (FootyStats-Potentiale, API-Football, „We say“ von Sports Mole)
  sind Gegenprobe, nie Grundlage. Weicht der Tipp deutlich vom Markt ab, steht in der Analyse, warum.
  Die Quote des Tipps und die nötige Trefferquote (100 / Quote, berechnet) stehen als **Anzeige** unter
  dem Tipp und im Tipp-Speicher (Nutzer 09.12.). Sie zeigen, was der Preis verlangt; sie ändern weder den
  Tipp noch das ⚠️ und sind keine Schwelle. Dasselbe gilt für den Preis-Vermerk und die Quotenbewegung
  (Abschnitt „Preis und Quotenbewegung“).

## Der Daten-Topf: was gelesen wird

Je Team in den Spalten gesamt / zu Hause / auswärts / L10 / L6 / L5 (`topf.py --felder` zeigt die
API-Felder dazu):

| Gruppe | Was sie über das Spiel sagt |
|---|---|
| Stärke und Ergebnisse | Punkte pro Spiel, Platz, Sieg-/Remis-/Niederlagenquote, Punkte je Halbzeit – wer ist stärker, und wie nah liegt das Remis |
| Angriff | Tore, xG, Schüsse, Schüsse aufs Tor, Spiele ohne eigenes Tor, Tore je Halbzeit, Angriffe, Ballbesitz, Ecken – wie viele und wie gute Chancen entstehen |
| Abwehr | Gegentore, xG dagegen, zugelassene Schüsse und Schüsse aufs Tor, Zu-null-Quote, Gegentore je Halbzeit |
| Torprofil der Spiele | Tore beider Teams, Over 1.5/2.5/3.5, Under 2.5, BTTS, Tore je Halbzeit |
| Spielverlauf | Erstes Tor, Stand zur Pause, BTTS und Sieg/Remis/Niederlage, zweite Halbzeit gewonnen, Tore nach Minuten |
| Härte | Karten, Fouls |

Dazu: die letzten zehn Ligaspiele je Team mit Gegner, Tabellenplatz des Gegners, Ergebnis, xG, Schüssen
und Ballbesitz; die Tabelle „Letzte Spiele nur in diesem Wettbewerb“ (L10 / L6 / L5, aus der Spielliste
berechnet: Tore, Gegentore, xG für und dagegen, Spiele zu null, ohne eigenes Tor, mit Over 2.5, mit BTTS);
alle Heim- und alle Auswärtsspiele der Saison mit Gegnerplatz und Ergebnis; die Bilanz gegen die obere und untere Tabellenhälfte; das Torniveau der Liga (laufende
Saison und Vorsaison) mit Ligaschnitt der Schüsse aufs Tor und der xG; die Tabelle; der direkte
Vergleich (nur Kontext). Führt FootyStats im Wettbewerb keinen Tabellenplatz (Europapokal), kommt der
Platz der Gegner aus der Tabelle von API-Football – die Quelle steht an der Spielliste und der Bilanz.

Seit dem 09.12.2026 dazu, je Team in denselben sechs Spalten: das **Ergebnisbild** (gezählt aus der
Spielliste, nur dieser Wettbewerb) – in wie vielen Spielen BTTS und Over 2.5 zusammenfielen, BTTS ohne
Over 2.5 (1:1), Over 2.5 ohne BTTS (eine Seite ohne Tor), keines von beiden; und Tore und Gegentore pro
Spiel mit dem höchsten Einzelwert und dem Schnitt **ohne dieses eine Spiel**. Unter der Tabelle steht das
**Restprogramm** (noch angesetzte Spiele im Wettbewerb); bei den Quoten die **Bewegung seit dem ersten
Topf**, wenn der Topf neu gebaut wurde.

Lesart: xG und Schüsse aufs Tor gehen Toren und Gegentoren vor. Der Angriff zeigt
sich schneller und beständiger als die Abwehr. Das Torniveau der Liga ist der Ausgangspunkt für
Over/Under. Punkte und Platz sind früh in der Saison stark vom Glück geprägt. Liegen Tore und xG eines
Teams deutlich auseinander, gleicht sich ein Teil davon eher aus. Werte auf wenigen Spielen sind unsicher.

## Der News-Topf: was gelesen wird

Im Topf stehen je Team: Ausfälle laut API-Football, das **Gewicht** jedes
Spielers (Position, Einsätze, Startelf, Ligaminuten und ihr Anteil, Tore, Vorlagen, Rang nach Minuten),
die 16 meistgenutzten Spieler, die Aufstellung (sobald vorhanden) mit den fehlenden Stammkräften,
Ruhetage, Spiele der letzten 14 und 30 Tage, die nächsten Spiele, die deutlichste Niederlage der
letzten sechs Spiele (alle Wettbewerbe) mit den Stammkräften, die damals nicht in der Startelf standen,
Stadion, Schiedsrichter und die Sports-Mole-Vorschau im Wortlaut. Trainerwechsel und Wetter gehören nicht zum System (Nutzer 09.12.):
Sie werden weder recherchiert noch ins Bild gelesen.

**Sports Mole und Länderquellen je Team – beide gehören zu jedem Spiel** (Nutzer 16.12.: „Sports Mole
und länderspezifische News je Team, diese beiden rein“). Sportmonks gehört nicht zum System (am 09.12.
entfernt; am 15.12. war mit „Sports monk“ Sports Mole gemeint).

- **Sports Mole:** `topf.py` sucht die Vorschau des Spiels und legt sie im Wortlaut in den Topf (Team
  News, mögliche Aufstellungen). Findet das Skript keine, wird die Vorschau einmal von Hand gesucht
  (sportsmole.co.uk, Websuche „<Heim> vs <Gast> preview Sports Mole“); gibt es keine, steht „Sports
  Mole: fehlt“ in der Analyse. Sports Mole ist eine Presse-Vorschau: „gemeldet“, nie „bestätigt“.
- **Länderquellen je Team:** für **jedes der beiden Teams** mindestens eine Quelle aus seinem Land, in
  der Landessprache – zuerst der Verein selbst (Mitteilung, Kaderliste, Pressekonferenz), dann die
  führende Zeitung des Landes (`quellen.md`). In Ligaspielen ist das Land beider Teams das des
  Wettbewerbs; im Europapokal hat jedes Team sein eigenes Land – dann gelten die Zeilen dieses Landes
  aus `quellen.md`. Konnte für ein Team keine Länderquelle gelesen werden, steht das als „fehlt“ in
  der Analyse, und ein Tipp, der an den News dieses Teams hängt, bekommt ⚠️.

### News recherchieren

Der Chat liest die Länderquellen selbst, nacheinander für beide Teams – nur das, was das Bild
verschieben kann:

1. Amtliche Kaderliste oder Mitteilung des Vereins und die neueste voraussichtliche (oder amtliche)
   Aufstellung – daraus: Ist jeder der elf meistgenutzten Spieler erklärt (Elf, Bank, fehlt, offen)?
2. Ausfälle und Rückkehrer unter den 16 meistgenutzten Spielern: bestätigt oder nicht, seit wann, **neu
   oder schon in den Daten**. Bei Rückkehrern: wie lange gefehlt, und stand der Spieler seither schon
   wieder in der Startelf (Lesart 8)?
3. Sperren, Rotation oder Schonung – nur, wenn eine Quelle sie nennt.
4. Worum es geht (Lesart 9) – nur, wenn Tabelle und Restprogramm im Topf es nahelegen: eine Quelle dazu,
   ob für ein Team noch etwas zu erreichen oder zu verlieren ist. Sonst „Lage: offen“.

Sparsam: je Team die Vereinsquelle und ein bis zwei Presse-Quellen; eine dritte nur, wenn sich die
ersten widersprechen. Sperrt eine Seite den Abruf, die nächste Quelle nehmen; was offen bleibt, heißt
„nicht prüfbar“. Nichts aus dem Gedächtnis. Kein Spielstand und kein Ergebnis des heutigen Spiels.

Die Datei `news_<FOOTYSTATS-ID>.md` enthält die News-Liste als Tabelle mit genau den Spaltenköpfen unten
(ein Skript liest sie nach dem Spiel), darunter die Aufstellungen mit Abgleich gegen die elf
meistgenutzten Spieler und die Zeile „nicht prüfbar“.

### News-Liste

Jede Meldung, die ins Bild einfließt, steht in der Analyse als Zeile:

| Team | Spieler / Thema | Aussage | Quelle, Datum, Adresse | Status | Erwartung | Gewicht |
|---|---|---|---|---|---|---|

**Erwartung** – was die Meldung für dieses Spiel sagt, in einem Wort: **fehlt** · **spielt** (Startelf)
· **Bank** · **offen**. Je Spieler eine Zeile (oder die Namen durch Komma getrennt, wenn Aussage, Status
und Erwartung für alle gleich sind). Mit dieser Spalte gleicht `newscheck.py` nach dem Spiel jede
Meldung mit der tatsächlichen Aufstellung ab.

**Status:**
- **bestätigt** – nur aus erster Hand (Nutzer 09.12.): Mitteilung oder amtliche Kaderliste des Vereins,
  Sperrliste oder Mitteilung von Liga oder Verband, oder die wörtlich zitierte Aussage des Trainers
  aus der Pressekonferenz vor diesem Spiel. Die Quelle wurde selbst gelesen, nennt ihr Datum und ist
  jünger als das letzte Spiel des Teams. **Ein Suchauszug bestätigt nie**; mehrere Presse-Vorschauen
  bestätigen auch zusammen nicht (sie schreiben voneinander ab), ebenso wenig die Datenanbieter.
- **gemeldet** – alles andere: Presse-Vorschauen, Suchauszüge, Datenanbieter, eine Quelle ohne Datum
  oder von vor dem letzten Spiel des Teams.
- **fraglich** – die Quelle selbst ist unsicher („doubtful“, „Questionable“, „Einsatz offen“).
- **widersprüchlich** – Quellen sagen Verschiedenes; beide nennen.

**Gewicht** kommt aus dem Kader-Teil des Topfs, nie aus dem Ruf eines Spielers.

### Wie News das Bild verschieben

- **Schon in den Daten oder neu?** Fehlt ein Spieler seit Wochen, haben die Teamfelder seinen Ausfall
  schon erlebt – er verschiebt das Bild nicht mehr. Es zählt der Ausfall, der **neu** ist: Der Spieler
  stand in den Spielen, aus denen die Zahlen stammen, auf dem Platz. „Seit“-Datum und Minuten vergleichen.
- **Wen trifft es?** Ein Stammspieler mit hohem Minutenanteil wiegt mehr als ein Ergänzungsspieler.
  Der Torschütze mit großem Anteil an den Toren trifft den Angriff, Torwart und Innenverteidiger die
  Abwehr, mehrere Ausfälle in derselben Reihe wiegen zusammen mehr.
- **Rückkehrer** zählen genauso wie Ausfälle – nach kurzer Pause. Nach langer Pause zählen sie nicht
  sofort voll (Lesart 8).
- **Voraussichtliche Aufstellung:** Jede offene Position („A oder B“) ist eine eigene Meldung. Ein
  Stammspieler, der laut Quelle auf der Bank beginnt, zählt wie ein Ausfall mit Status „fraglich“.
  Nie schreiben, die Stammelf spiele, solange eine Quelle einen Zweikampf nennt.
- **Belastung und Rotation:** wenige Ruhetage, viele Spiele in 14 Tagen, ein wichtiges Spiel in den
  nächsten Tagen (Europapokal, Pokal). Rotation ist eine Vermutung, solange keine Quelle sie nennt.
- **Lage in der Tabelle:** was für beide Teams auf dem Spiel steht – nur aus Tabelle, Restprogramm und
  Quellen. Geht es für ein Team um nichts mehr, steht das im Bild (Lesart 9).
- Eine Meldung mit Status „gemeldet“ oder „fraglich“ darf das Bild färben, aber keinen Tipp allein tragen.

## Das Spielbild: sieben Fragen

Jede Antwort mit Feld, Spalte und Zahl; zuerst die passende Spalte, dann das Gesamtbild als Gegenprobe.

1. **Wer hat das Spiel in der Hand?** Ballbesitz, Angriffe, Schüsse, xG für und dagegen, Punkte pro
   Spiel, Platz. Kommt die Stärke eines Teams vor allem aus der anderen Spalte, wiegt sie hier weniger.
2. **Woher kommen die Tore – und wie viele Chancen sind zu erwarten?** Angriff des Heimteams zu Hause
   gegen Abwehr des Gastes auswärts, und umgekehrt: xG, Schüsse aufs Tor (am Ligaschnitt), Tore gegen
   xG, Spiele ohne eigenes Tor, Zu-null-Quote.
3. **Wie laufen die Spiele der beiden ab?** Erstes Tor, Stand zur Pause, Tore nach Minuten, erste und
   zweite Halbzeit, BTTS und Sieg/Niederlage. Wer trifft früh, wer bricht spät ein, wer kommt zurück?
4. **Welches Torprofil haben ihre Spiele?** Over-, Under- und BTTS-Quoten beider Teams in der passenden
   Spalte, gemessen am Torniveau der Liga. Dazu das Ergebnisbild: Fallen BTTS und Over zusammen, oder
   enden die Spiele eher 1:1 oder eher einseitig (Lesart 5)?
5. **Was zeigt die Form – und gegen wen?** L10, L6, L5 und die Spielliste mit der Stärke der Gegner;
   Bilanz gegen obere und untere Tabellenhälfte. Ein Lauf gegen schwache Gegner ist kein Lauf. Steht
   ein Schnitt auf einem einzigen hohen Ergebnis (Lesart 6)? Fiel die deutlichste Niederlage mit oder
   ohne Stammkräfte (Lesart 7)?
6. **Was ändern die News?** Nach den Regeln oben: Welche der Antworten 1–5 verschiebt sich, in welche
   Richtung, und wie sicher ist die Meldung?
7. **Wie belastbar ist das alles?** Wenige Spiele je Spalte, Widersprüche zwischen Saison und Form,
   zwischen Toren und xG, fehlende Quellen, offene Aufstellung.

Daraus das **Spielbild in drei bis fünf Sätzen**: wer den Ball hat, wo die Chancen entstehen, wie das
Spiel am ehesten verläuft – und der wichtigste andere Verlauf, wenn es anders kommt.

## Die sechs Märkte

Drei Fragen mit je zwei Seiten. Jeder Markt bekommt **dafür**, **dagegen** und eine Einstufung:
**trägt** · **trägt mit Vorbehalt** · **trägt nicht**.

- **Heimsieg / Auswärtssieg:** Ist ein Team klar stärker – in der passenden Spalte, in xG und Schüssen
  und nicht nur in den Toren, auch gegen stärkere Gegner, und nach den News immer noch? Wie nah liegt
  das Remis (Remisquote, Punkte je Halbzeit, enge xG)?
- **Over 2.5 / Under 2.5:** Wie viele Chancen sind auf beiden Seiten zu erwarten (xG für des einen mit
  xG dagegen des anderen, je in der passenden Spalte)? Was sagt das Torprofil beider Teams, was das
  Torniveau der Liga? Stützt der Verlauf (frühe Tore, offene zweite Halbzeit) oder bremst er? Fehlt
  ein Torschütze oder ein Abwehrstamm?
- **BTTS Ja / BTTS Nein:** Trifft die schwächere Seite – xG, Schüsse aufs Tor und Spiele ohne eigenes
  Tor in ihrer Spalte gegen Zu-null-Quote und zugelassene Schüsse aufs Tor des Gegners? Hält die
  stärkere Seite die Null? BTTS Nein trägt, wenn eine Seite kaum zu Chancen kommt oder beide wenig
  zulassen; BTTS Ja, wenn beide Seiten in ihrer Spalte Chancen herausspielen und zulassen.

### Vier Lesarten aus den eigenen Tipps

Der Nutzer hat am 09.12.2026 verlangt, die vier Muster aus den ersten 15 Tipps (Batch 1, 3, 4) nicht
auf Probe zu führen, sondern einzuführen. Sie gelten bei der Bewertung der sechs Märkte, also **vor**
dem Tipp, und werden qualitativ gelesen – am Ligaschnitt gemessen, ohne festen Grenzwert.

1. **Jüngste Form der Abwehr.** Kassierte eine der beiden Abwehrreihen in den letzten fünf Spielen
   kaum (L5, Gegentore pro Spiel – klar unter dem, was ein Team der Liga im Schnitt kassiert:
   Liga Ø Tore geteilt durch 2, berechnet), steht das im Dagegen von Over 2.5 und BTTS Ja und wiegt
   so viel wie die Saisonspalte. Over 2.5 und BTTS Ja sind dann höchstens „trägt mit Vorbehalt“; wird
   einer von beiden trotzdem getippt, bekommt er ⚠️.
2. **Beide Abwehrreihen zuletzt dicht.** Kassierten beide Teams in den letzten fünf Spielen zusammen
   klar weniger als der Ligaschnitt der Tore (L5 Gegentore pro Spiel beider Teams addiert, berechnet,
   gegen Liga Ø Tore), ist das ein Dafür für Under 2.5 und BTTS Nein – auch wenn die Saisonspalten
   torreich sind –, und Over 2.5 trägt höchstens mit Vorbehalt.
3. **Quoten auf zwei, drei Spielen.** Steht eine Over-, BTTS-, Zu-null- oder Ohne-eigenes-Tor-Quote
   der passenden Spalte auf so wenigen Spielen, dass ein einziges Spiel sie kippt (im Europapokal
   meist 2 bis 3), ist sie kein Dafür – auch nicht bei 100 % oder 0 %. Dann tragen die gepaarten xG,
   die Spalte „gesamt“ und L10; stützt den Tipp sonst nichts, bekommt er ⚠️.
4. **Gepaarte xG am Ligaschnitt.** Die xG tragen Over 2.5 oder Under 2.5 nur, wenn die gepaarten xG
   der passenden Spalten **klar** über oder klar unter dem Ligaschnitt liegen. Liegen sie nah am
   Ligaschnitt, tragen die xG keinen der beiden Märkte: Over 2.5 und Under 2.5 sind dann höchstens
   „trägt mit Vorbehalt“; wird einer von beiden getippt, bekommt er ⚠️.

**Welche L5 gilt** (Nutzer 09.12.): In Ligaspielen die Spalte L5 der Tabelle „Letzte Spiele nur in diesem
Wettbewerb“ – ohne Pokal und Europapokal. Im Europapokal und im Pokal liegen die Spiele des Wettbewerbs
Wochen auseinander; dort gilt die Spalte L5 der Teamfelder (`/lastx`, alle Wettbewerbe), und der Wert
aus dem Wettbewerb steht daneben. Zeigen die beiden Werte in verschiedene Richtungen, steht das in der
Zeile „Lesarten“.

Die Fälle, aus denen die Lesarten stammen, stehen in `spielbild/lernliste.md` (Abschnitt „Muster“).
Sie standen bei der Einführung auf 15 Spielen – deshalb zählt jede Auswertung je Lesart weiter mit, ob
sie vorlag und wie das Spiel ausging. Liegt eine Lesart über mehrere Auswertungen falsch, wird dem Nutzer
vorgeschlagen, sie zu streichen; gestrichen wird nur mit seinem Ja.

### Fünf Lesarten aus den Büchern

Der Nutzer hat am 09.12.2026 drei Wett-Ratgeber vorgelegt („The Ultimate Football Betting Playbook“,
„The Ultimate Guide to BTTS Betting“, „The Bet Builder Matrix Suite“) und verlangt, das Brauchbare
daraus einzuführen – alles bis auf Geldregeln und Liga-Auswahl. Übernommen sind die **Denkweisen, nicht
die Zahlen**: Die Grenzwerte der Bücher (BTTS 60 %, xG 1,5, Quotenfenster, „letzte 10 Spiele“ als
Trefferquote) sind dort nicht belegt und gelten hier nicht. Die Lesarten 5 bis 9 gelten wie die vier
oben **vor** dem Tipp, qualitativ, ohne Grenzwert. Sie stammen nicht aus eigenen Tipps; deshalb zählt
jede Auswertung auch sie mit (`spielbild/lernliste.md`, Abschnitt „Lesarten aus den Büchern“), und
gestrichen wird nur mit dem Ja des Nutzers.

5. **BTTS und Over sind zwei Fragen.** Das Ergebnisbild beider Teams in der passenden Spalte zeigt, wie
   ihre Spiele enden. Over 2.5 ohne BTTS (eine Seite ohne Tor – einseitige Spiele) ist ein Dafür für
   Over 2.5 und ein Dagegen für BTTS Ja; BTTS ohne Over 2.5 (1:1) ist ein Dafür für BTTS Ja und ein
   Dagegen für Over 2.5. Fallen beide in den Spielen beider Teams meist zusammen, stützt das eine das
   andere. Liegen ein Tor-Markt und ein BTTS-Markt nah beieinander, steht diese Zeile im Dafür und
   Dagegen und im Satz zum Vorrang. Zählwerte auf zwei, drei Spielen sind kein Dafür (Lesart 3).
6. **Schnitt ohne das eine Spiel.** Liegen Tore oder Gegentore pro Spiel einer tragenden Spalte
   deutlich über dem Wert „ohne dieses eine Spiel“, steht der Schnitt auf einem einzelnen hohen
   Ergebnis (Kantersieg, hohe Niederlage). Dann zählen der Wert ohne dieses Spiel, die xG der Spalte
   und L10; der Unterschied steht im Dagegen des Marktes, den der Schnitt stützt. Trägt der Tipp ohne
   dieses Spiel nicht mehr, bekommt er ⚠️.
7. **Deutliche Niederlage – mit oder ohne Stammkräfte?** Prägt eine deutliche Niederlage die jüngste
   Form eines Teams (L5, L6), zeigt der Topf, wer von den elf Spielern mit den meisten Ligaminuten
   damals nicht in der Startelf stand. Fehlten Stammkräfte, die heute laut News-Liste spielen, wiegt
   die Niederlage in der Form weniger; standen sie auf dem Platz, zählt sie voll; fehlten sie damals
   und fehlen heute wieder, zeigt das Spiel, wie das Team ohne sie aussieht. Der Wettbewerb steht in
   der Zeile: Ein Pokalspiel mit Rotation ist als solches zu lesen. Fehlt die Aufstellung von damals,
   steht „fehlt“ – vermutet wird nichts.
8. **Rückkehrer nach langer Pause.** Ein Spieler, der nach Wochen zurückkommt, zählt nicht sofort mit
   seinem Saisongewicht. Bis er wieder in der Startelf stand (Quelle; Einsätze und Minuten im
   Kader-Teil), färbt seine Rückkehr das Bild nur wie eine Meldung „fraglich“ – auch wenn die Rückkehr
   selbst bestätigt ist: Sie trägt keinen Tipp allein, und hängt der Tipp an ihm, bekommt er ⚠️. Die
   Spalten „Status“ und „Erwartung“ der News-Liste bleiben, was die Quelle sagt.
9. **Geht es für ein Team noch um etwas?** Aus Tabelle, Restprogramm und einer Quelle: Kann ein Team
   nichts mehr erreichen und nichts mehr verlieren (Platz steht fest, Weiterkommen oder Ausscheiden
   entschieden), oder entscheidet das Spiel für eine Seite alles? Das steht im Spielbild. Eine
   Siegwette auf ein Team, für das es um nichts mehr geht, hat das im Dagegen und bekommt ⚠️. Was ein
   Platz bedeutet, kommt aus einer Quelle, nie aus dem Gedächtnis; Rotation bleibt eine Vermutung,
   solange keine Quelle sie nennt. Ist die Lage für beide offen – der Normalfall bis weit in die
   Saison –, steht in der Zeile „Lesarten“ nur „Lage: offen“.

### Preis und Quotenbewegung – nur Anzeige

Die Bücher halten die eigene Einschätzung gegen den Preis. Das bleibt hier Anzeige (Nutzer 09.12.: die
Quote ist „nie Grund für Tipp oder ⚠️“), wird aber vollständiger gezeigt:

- **Preis-Vermerk.** Unter dem Tipp steht neben der nötigen Trefferquote, wie oft genau dieser Ausgang
  in den passenden Spalten eintrat: Heimsieg – Siegquote % des Heimteams zu Hause und Niederlagenquote %
  des Gastes auswärts; Auswärtssieg – umgekehrt; Over 2.5, Under 2.5, BTTS Ja – die jeweilige Quote
  beider Teams in ihrer Spalte; BTTS Nein – 100 − BTTS % (berechnet); dazu der Wert der Liga. Daraus
  ein Wort: **gedeckt** (die Spalten liegen über dem, was der Preis verlangt) · **knapp** · **nicht
  gedeckt** · **nicht lesbar** (die Spalten stehen auf zwei, drei Spielen, Lesart 3). Qualitativ, ohne
  Grenzwert. Der Vermerk ändert weder Tipp noch ⚠️; er steht im Tipp-Speicher, und die Bilanz wird nach
  ihm aufgeschlüsselt.
- **Quotenbewegung.** Eröffnungsquoten liefert keine der beiden Quellen. Gezeigt wird, was messbar ist:
  Wird der Topf neu gebaut, nennt er die Bewegung seit dem ersten Topf; nach dem Spiel nennt
  `ergebnis.py` die letzte Quote vor dem Anpfiff neben der Quote bei der Abgabe (gefallen = der Markt
  ging mit dem Tipp, gestiegen = gegen ihn). Beides ist Hinweis, nie Grund.

### Der Tipp

**Zu jedem Spielbild wird ein Tipp abgegeben – immer genau einer, immer eine der sechs Wettarten**
(Heimsieg, Auswärtssieg, Over 2.5, Under 2.5, BTTS Ja, BTTS Nein). „Keine Wette“ gibt es nicht
(Nutzer 06.12.). Der Tipp ist die Wette des Spiels: der Markt, den das Spielbild am klarsten trägt.

- **Präzise** heißt: Der Tipp nennt die Wettart eindeutig (bei Siegwetten mit dem Namen des Teams) und
  in einem Satz, worauf er steht – die zwei bis vier tragenden Zahlen mit Feld und Spalte und, wenn
  sie den Tipp berührt, die tragende Meldung. Kein „eher“, kein „oder“, keine zweite Wette daneben.
- Dominiert kein Markt klar oder widersprechen sich die Signale, wird trotzdem getippt: der Markt mit
  dem meisten Dafür und dem wenigsten Dagegen. Dann steht in der Analyse, welcher Markt knapp dahinter
  liegt und warum, und der Tipp bekommt ⚠️.
- Stehen zwei Märkte gleich, steht in der Analyse, warum der eine vor dem anderen gewählt wird.
- Hat der Topf Lücken, an denen der Tipp hängt, wird trotzdem getippt – mit ⚠️ und der Lücke als Grund.
- Das ⚠️ ändert den Tipp nie: erst der Tipp aus dem Bild, dann das Warnsignal.

## Warnsignal ⚠️

Reihenfolge: erst den Tipp nur aus dem Spielbild wählen, dann das ⚠️ setzen. Nie einen Tipp wählen,
weil er kein ⚠️ hat. Das ⚠️ ändert nichts an der Wahl des Tipps.

Die Zeile `⚠️ **Gefahr:** …` steht direkt unter dem Tipp, mit Feld und Zahl – aber **nur**, wenn ein
echtes Warnsignal vorliegt, qualitativ gelesen, ohne feste Grenzwerte. Schwerpunkt ist die
Heim-Anfälligkeit.

- **Heimsieg** → ⚠️, wenn das Gastteam defensiv sehr stabil ist oder die Heim-Stärke nicht extrem ist.
- **Auswärtssieg** → ⚠️, wenn das Heimteam zu Hause klar anfällig ist (hohe Gegentore oder hohe xG
  dagegen zu Hause).
- **BTTS Ja / Over 2.5** → ⚠️, wenn eine Seite defensiv zu stabil ist oder das Torprofil
  widersprüchlich ist – und immer, wenn eine der beiden Abwehrreihen in den letzten fünf Spielen kaum
  kassierte (Lesart 1).
- **Over 2.5 / Under 2.5** → ⚠️, wenn die gepaarten xG der passenden Spalten nah am Ligaschnitt
  liegen (Lesart 4).
- **Under 2.5 / BTTS Nein** → ⚠️, wenn eine Seite offensiv zu stark ist oder das Torprofil
  widersprüchlich ist; bei BTTS Nein auch, wenn die Seite, die nicht treffen soll, in ihrer Spalte
  genug Schüsse aufs Tor und xG hat.
- **BTTS Ja** zusätzlich → ⚠️, wenn eine Seite in der passenden Spalte (oder zuletzt) wenige Schüsse
  aufs Tor hat oder der Gegner in seiner passenden Spalte wenige zulässt – gemessen am Ligaschnitt.
- **Seltener:** sehr enge xG-Differenz trotz leichtem Vorteil; widersprüchliche Form bei sonst klarem
  Bild; beide Teams sehr stark und das Spiel eng (Top-Spiel).
- **Für jede Wettart** → ⚠️, wenn
  - die Stärke eines Teams vor allem aus der anderen Spalte kommt (Gast stark nur zu Hause, Heimteam
    stark nur auswärts) – bei Torwetten sinngemäß: die torreichen oder torarmen Spiele eines Teams
    liegen vor allem in der anderen Spalte;
  - der Tipp auf der Seite steht, die nur die Tore und nicht die xG tragen (Siegwette gegen ein
    Team, das deutlich unter seinen xG trifft; Under oder BTTS Nein, obwohl ein Team unter seinen xG
    trifft; Over oder BTTS Ja, obwohl ein Team deutlich über seinen xG trifft oder unter seinen xG
    dagegen kassiert). Bei Over und BTTS Ja je Team in der passenden Spalte:
    - trifft es deutlich über seinen xG → ⚠️ nur, wenn die xG-Summen den Tipp ohne diesen
      Überschuss nicht tragen;
    - kassiert es deutlich unter seinen xG dagegen → die Schüsse aufs Tor gegen entscheiden, am
      Ligaschnitt: lässt es wenige zu, ist die Abwehr echt stabil → ⚠️; lässt es durchschnittlich
      viele oder mehr zu, war es Glück → kein ⚠️;
  - kein Markt klar dominiert oder die Signale sich widersprechen (knapper Tipp);
  - die zwei FootyStats-Lesungen in einem Feld abweichen, auf dem der Tipp steht;
  - die tragenden Werte nur auf wenigen Spielen stehen – auch: der Tipp wird sonst nur von einer
    Quote auf zwei, drei Spielen gestützt (Lesart 3);
  - der tragende Schnitt der Tore oder Gegentore auf einem einzigen hohen Ergebnis steht und der Tipp
    ohne dieses Spiel nicht trägt (Lesart 6);
  - der Tipp an einem Rückkehrer nach langer Pause hängt, der seither nicht in der Startelf stand
    (Lesart 8);
  - eine Siegwette auf einem Team steht, für das es laut Tabelle und Quelle um nichts mehr geht
    (Lesart 9);
  - der Tipp an einer Meldung hängt, die nur „gemeldet“, „fraglich“ oder „widersprüchlich“ ist;
  - ein neuer Ausfall mit hohem Gewicht die Seite trifft, auf der der Tipp steht;
  - ein Teil des Topfs fehlt, den der Tipp braucht (z. B. keine Ausfalldaten für ein Team);
  - die Gegenprüfung das Spielbild nicht bestätigt.

Kein ⚠️ bei klarer, sauberer Stärke-Differenz ohne Heim-Anfälligkeit, bei solider Heim-Abwehr des
Gegners und wenn weder die Teamfelder noch die News ein Risiko zeigen; dann steht in der Übersicht „–“.

**Freigegeben** ist ein Tipp ohne ⚠️. Ein Tipp mit ⚠️ bleibt der Tipp des Spiels – er ist nur nicht
freigegeben.

## Abgabe-Liste

Vier Punkte, die die Prüfung in den ersten Batches wiederholt korrigieren musste, die vier
Lesarten und die Lesarten aus den Büchern mit dem Preis-Vermerk (Nutzer 09.12.). Sie werden durchgegangen, wenn Tipp und ⚠️ stehen und bevor die Gegenprüfung beginnt:

1. **xG gepaart.** Over/Under und BTTS sind mit den xG für des einen und den xG dagegen des anderen
   begründet, je in der passenden Spalte, und gegen Liga Ø xG je Team gelesen – nie nur die xG für
   beider Teams addiert und gegen Liga Ø Tore gehalten.
2. **Tore gegen xG im Dagegen.** Trifft ein Team über seinen xG oder kassiert es unter seinen xG
   dagegen, und stützt dieser Torwert den Tipp, steht das in der Tabelle der sechs Märkte im Dagegen
   des getippten Marktes.
3. **Vorrang begründet.** Zu jedem Markt, der knapp hinter dem Tipp liegt, steht ein Satz mit Feld und
   Zahl, warum der Tipp davor liegt.
4. **„Knapper Tipp“ im ⚠️.** Heißt es in der Wahl „knapp“, „fast gleich“ oder „kein Markt dominiert“,
   steht „knapper Tipp“ im ⚠️.
5. **Vier Lesarten angewandt.** In der Analyse steht die Zeile „Lesarten“: L5 Gegentore pro Spiel
   beider Teams (in Ligaspielen aus „nur dieser Wettbewerb“) gegen den Ligaschnitt; welche Quoten der passenden Spalten nur auf zwei, drei Spielen
   stehen; die gepaarten xG gegen den Ligaschnitt (klar darüber · nah · klar darunter). Was daraus
   folgt, steht in der Tabelle der sechs Märkte und, wo verlangt, im ⚠️.
6. **Lesarten 5 bis 9 angewandt.** In der Zeile „Lesarten“ stehen zusätzlich: das Ergebnisbild beider
   Teams in der passenden Spalte (BTTS und Over · BTTS ohne Over · Over ohne BTTS · keines, mit der
   Zahl der Spiele); Tore und Gegentore pro Spiel mit und ohne das eine Spiel, wo sie den Tipp oder
   den zweitbesten Markt tragen; die deutlichste Niederlage beider Teams mit den Stammkräften, die
   damals fehlten; Rückkehrer nach langer Pause; die Lage (worum es für beide geht, mit Quelle – oder
   „offen“ oder „fehlt“). Was daraus folgt, steht in der Tabelle der sechs Märkte und im ⚠️.
7. **Preis-Vermerk gesetzt.** Unter der Quote des Tipps steht die Zeile „Preis“ mit den Quoten der
   passenden Spalten und dem Wort gedeckt · knapp · nicht gedeckt · nicht lesbar; ist der Topf neu
   gebaut, steht die Quotenbewegung in der Gegenprobe Markt.

Die Liste ändert keinen Tipp und ist keine Schwelle. Sie stellt sicher, dass geschrieben steht, was
die Abschnitte oben schon verlangen.

## Gegenprüfung – im selben Chat

Bis Batch 4 prüfte ein Agent je Batch. Der Nutzer hat ihn am 15.12. gestrichen („Agent je Batch
raus“). Die Gegenprüfung macht der Chat jetzt selbst – als eigenen Schritt, nachdem Tipp, ⚠️ und
Abgabe-Liste stehen.

**Sie ist kein Bestätigen des Tipps (Nutzer 06.12.).** Sie sucht Fehler und prüft, ob der abgegebene
Tipp dem gerecht wird, was aus Analyse und Spielbild entsteht. Geprüft wird am Topf und an den Quellen,
nicht an der Erinnerung an die eigene Analyse: Jede tragende Zahl wird im Topf noch einmal
nachgeschlagen, jede tragende Meldung an ihrer Quelle.

1. **Identität.** Stimmen Heim, Gast, Datum, Anpfiff und Wettbewerb in Analyse und Topf überein? Sind
   API-Football im Topf demselben Spiel zugeordnet (gleiche Teams, gleiche Anstoßzeit)? Gehört die
   Sports-Mole-Vorschau zu genau diesem Spiel (Teams und Datum)?
   Steht bei der Zuordnung ein Hinweis, wird er nachgeprüft.
2. **Zahlen.** `python3 spielbild/zahlencheck.py ANALYSE.md ORDNER` listet die Zahlen der Analyse, die
   im Topf nicht vorkommen; jede gemeldete wird geklärt. Nicht jede Zahl wird einzeln nachgerechnet
   (Nutzer 09.12.) – nachgeschlagen werden die **tragenden Zahlen**: die des Spielbilds, des Tipp-Satzes
   und des Dafür und Dagegen beim Tipp und beim zweitbesten Markt. Richtige Zeile, richtige Spalte (zu
   Hause und auswärts nicht vertauscht), richtiges Team, richtige Einheit – das sieht das Skript nicht.
   Was „berechnet“ heißt, wird an diesen Stellen nachgerechnet. Die Zeilen „Quote des Tipps“ und „Preis“
   sind Anzeige: geprüft wird nur, ob die Quote beim getippten Markt steht und die Quoten der Zeile
   „Preis“ aus den passenden Spalten stammen.
3. **Ist der Topf noch frisch?** Ist er älter als ein halber Tag, oder hat eines der Teams seitdem
   gespielt, wird er neu gebaut und die Analyse an den neuen Zahlen geprüft.
4. **News.** Ist Sports Mole gelesen und für **jedes** Team mindestens eine Länderquelle – oder steht
   „fehlt“ da? Jede Zeile der News-Liste: Wurde die Quelle selbst gelesen, mit Datum? Trägt eine Meldung
   „bestätigt“, ohne aus erster Hand zu stammen (Verein, Verband, Trainer wörtlich; kein Suchauszug,
   kein Datenanbieter)? Stimmen Spieler, Team, Gewicht und „neu oder schon in den Daten“? Dann je Team
   **einmal** nach dem neuesten Stand suchen: amtliche Aufstellung, falls schon veröffentlicht, und eine
   neuere Meldung, die widerspricht (Rückkehr, neue Verletzung, Sperre).
5. **Vollständigkeit.** Ist jeder der elf meistgenutzten Spieler beider Teams erklärt (in der
   voraussichtlichen oder amtlichen Aufstellung oder in der News-Liste)? Fehlt eine Sperre, eine
   englische Woche? Ist ein Ausfall als „neu“ gewertet, obwohl der Spieler seit Wochen fehlt – oder
   umgekehrt?
6. **Die Gegenseite.** Für die Gegenseite des Tipps (Heimsieg – das Heimteam gewinnt nicht; Over – Under;
   BTTS Ja – BTTS Nein; und umgekehrt) und für den zweitbesten Markt wird der stärkste Fall
   aufgeschrieben, den der Topf hergibt, mit Feld und Zahl – so, als sollte er den Tipp schlagen. Dazu
   das **stärkste Gegenargument** gegen das Spielbild: passende Spalte gegen Gesamtbild, Tore gegen xG,
   wenige Spiele, Stärke der Gegner in der Form.
7. **Ist der Tipp gerecht?** Fünf Fragen, jede mit Ja oder Nein und der Stelle in der Analyse:
   - **a) Tipp gegen Spielbild.** Was sagen die Sätze des Spielbilds über den Sieger, über die Zahl der
     Tore, über das Tor der schwächeren Seite? Passt der Tipp dazu – oder beschreibt das Bild ein
     anderes Spiel als das, auf das getippt wird?
   - **b) Tipp gegen Analyse.** Ist der getippte Markt in der Tabelle der sechs Märkte der mit der
     stärksten Einstufung? Steht ein anderer gleich oder besser da, ohne Begründung? Stimmen Dafür und
     Dagegen der Tabelle mit der Prüfung je Feldgruppe überein?
   - **c) Tipp gegen die Gegenseite.** Hält der Tipp gegen den Fall aus Schritt 6? Ist der Fall der
     Gegenseite stärker als das Dafür des Tipps, ist der Tipp nicht gerecht.
   - **d) Begründung.** Nennt der Satz am Tipp die Zahlen, auf denen er wirklich steht, mit richtigem
     Feld und richtiger Spalte? Trägt er auch ohne die schwächste davon?
   - **e) Lesarten, Stärke und ⚠️.** Steht die Zeile „Lesarten“ mit richtigen Zahlen da, und folgen die
     Tabelle der sechs Märkte und das ⚠️ daraus (Lesarten 1 bis 9)? Passt die Sicherheit, mit der der
     Tipp dasteht, zu Einstufung und Dagegen? Fehlt ein ⚠️, oder wurde der Tipp gewählt, weil er keines hat?

Das Urteil: **bestätigt** · **bestätigt mit Korrekturen** · **nicht bestätigt** – dazu ausdrücklich
**Tipp gerecht: ja / nein** und bei „nein“ der Markt, der aus Analyse und Spielbild folgt. „Bestätigt“
nur, wenn nichts gefunden wurde **und** der Tipp gerecht ist. Ein falscher Wert, der Bild oder Tipp
nicht berührt, ist „bestätigt mit Korrekturen“. „Nicht bestätigt“, sobald eine der Fragen a bis c mit
Nein endet, der Tipp an einer unbelegten Meldung hängt oder der Topf veraltet ist.

- Korrekturen werden eingearbeitet; ändert eine davon das Bild, wird der Tipp neu gewählt.
- **Tipp nicht gerecht:** Die sechs Märkte werden neu durchgegangen, der Tipp wird auf den Markt
  geändert, der aus Bild und Analyse folgt, und der neue Tipp wird noch einmal geprüft. Ein Tipp steht
  am Ende immer da.
- Der Prüfvermerk steht in der Analyse: Urteil, Tipp gerecht, der stärkste Fall der Gegenseite, was
  korrigiert wurde, was nicht prüfbar war. Nichts wird behauptet, was nicht nachgesehen wurde.

## Ausgabe

**Im Chat** – kurz und eindeutig, ein Tipp:

```
Heim – Gast · Liga · Anpfiff
Tipp: Wettart (bei Siegwetten mit Team) – ein Satz, worauf er steht
Quote … · nötige Trefferquote … % · Preis: gedeckt / knapp / nicht gedeckt / nicht lesbar
⚠️ Gefahr: … – oder „freigegeben“ (kein ⚠️)
Gegenprüfung: bestätigt / bestätigt mit Korrekturen · Tipp gerecht: ja
Lehre auf Probe: … (nur wenn eine zutrifft)
```

Lässt sich das Spiel nicht zuordnen oder kein Topf bauen, gibt es kein Spielbild und damit keinen Tipp –
das steht mit Grund im Chat, es wird nichts geraten.

**Als Datei** (`ausgabe/DATUM/Spiel-ID.md`, DATUM = Tag des Spiels):

```
## Heim – Gast (Spiel FOOTYSTATS-ID)
Liga · Anpfiff · Stand des Topfs · Aufstellungen: amtlich / noch offen
Quellen: FootyStats ✓ · API-Football ✓/fehlt · Sports Mole ✓/fehlt · Länderquellen Heim: … · Gast: …

News-Liste (Tabelle)
Prüfung je Feldgruppe – Stärke, Angriff, Abwehr, Torprofil, Spielverlauf, Form und Gegner, News,
  Belastbarkeit – jeweils dafür / dagegen mit Feld und Zahl
Spielbild (drei bis fünf Sätze)
Lesarten: L5 Gegentore pro Spiel Heim / Gast (nur dieser Wettbewerb; Europapokal: /lastx) gegen Ligaschnitt · Quoten auf wenigen Spielen: … ·
  gepaarte xG … gegen Liga Ø … (klar darüber / nah / klar darunter) – Rechnungen heißen „berechnet“
  Ergebnisbild Heim zu Hause / Gast auswärts (BTTS und Over · BTTS ohne Over · Over ohne BTTS · keines) ·
  Schnitt ohne das eine Spiel: … · deutlichste Niederlage Heim / Gast: … · Rückkehrer: … · Lage: …
Die sechs Märkte (Tabelle: Markt | dafür | dagegen | Einstufung)
**Tipp:** Wettart (bei Siegwetten mit Team) – ein Satz mit den tragenden Zahlen
⚠️ **Gefahr:** … (nur bei echtem Warnsignal, mit Feld und Zahl)
Quote des Tipps: … · nötige Trefferquote … % (berechnet: 100 / Quote) – nur Anzeige
Preis: passende Spalten Heim … % · Gast … % · Liga … % – gedeckt / knapp / nicht gedeckt / nicht lesbar – nur Anzeige
Gegenprobe Markt: Quote und was sie sagt; bei Abweichung der Grund; Quotenbewegung seit dem ersten Topf,
  wenn er neu gebaut wurde
Prüfvermerk: Urteil der Gegenprüfung · Tipp gerecht: ja / nein · der stärkste Fall der Gegenseite ·
  was korrigiert wurde
Lehre auf Probe: … (nur wenn eine zutrifft; ändert den Tipp nicht)
```

Die Überschrift mit „(Spiel FOOTYSTATS-ID)“ bleibt wörtlich so – `zahlencheck.py` liest sie.

## Auswerten und Lernen

Der Nutzer hat am 06.12. entschieden, dass das System aus seinen Fehlern lernt: Die falschen Tipps
werden **sofort** erforscht, und beim nächsten Mal wird nachgesehen, ob die Lehre richtig lag.
Am System selbst wird nur mit seiner Freigabe geändert.

**Tipp-Speicher** (Nutzer 16.12.: „Einen eigenen Speicher, wo jeder einzelne Chat dann seinen Tipp
speichert“). Der Speicher ist der Ordner `spielbild/tipps/` im Branch `spielbild` – **eine Datei je
Spiel**, `DATUM_ID_Heim-Gast.md` (DATUM = Tag des Spiels, UTC). Weil jeder Chat nur seine eigene Datei
schreibt, kommen sich Chats nicht in die Quere.

- **Speichern:** Stehen Tipp und Gegenprüfung fest, legt der Chat den Tipp ab:
  `python3 spielbild/speicher.py neu ausgabe/DATUM/ID_….json --tipp "…" --preis … --pruefung "…"
  [--warnung "…"] --bild "…" --meldung "Team | Spieler | Erwartung | Status" …`. Spiel, Liga, Anpfiff,
  Quote des Tipps und das Spiel bei API-Football liest das Skript aus dem Topf – nichts wird abgetippt.
- **Was drinsteht:** Spiel mit FootyStats-ID, Datum, Anpfiff, Liga, **Tipp – genau eine der sechs
  Wettarten** (Heimsieg, Auswärtssieg, Over 2.5, Under 2.5, BTTS Ja, BTTS Nein; bei Siegwetten mit dem
  Team), Quote mit nötiger Trefferquote und Preis-Vermerk, ⚠️ mit Grund (oder „–“ = freigegeben),
  Prüfung; dazu das Bild in einem Satz mit den tragenden Zahlen und dem wichtigsten Dagegen und die
  **Meldungen**, auf denen Bild oder Tipp stehen („Team | Spieler | Erwartung | Status“). Ergebnis, „Tipp
  richtig“ und Einordnung stehen bis zur Auswertung auf „offen“.
- **Nichts überschreiben:** Steht zu einem Spiel schon eine Datei im Speicher, schreibt das Skript
  nicht. Der eigene Tipp wird nur vor dem Anpfiff ersetzt (`--ersetzen`), nie der eines anderen Chats.
- **In den Branch:** Die Datei wird committet und sofort in den Branch `spielbild` gebracht – der Tipp
  ist erst gespeichert, wenn er dort steht. Der Ordner `ausgabe/` bleibt nicht erhalten; was die
  Auswertung braucht, steht deshalb in der Datei des Speichers.
- **Lesen:** `python3 spielbild/speicher.py liste` zeigt alle Tipps, `liste --offen` die noch nicht
  ausgewerteten – mit den fertigen Aufrufen für `ergebnis.py` und `newscheck.py`.
- Die 15 Tipps aus Batch 1 bis 4 stehen weiter in `spielbild/protokoll.md` (Archiv, wird nicht mehr
  fortgeschrieben); die Bilanz zählt Speicher und Archiv zusammen.

Analysen lesen den Speicher nicht: Er wird nur beim Auswerten gelesen und für den Abgleich mit den
Lehren auf Probe.

**Auswerten – je Spiel, sofort.** Ein Tipp wird ausgewertet, sobald sein Spiel beendet ist, ohne dass
der Nutzer es sagen muss: Zu Beginn jedes Chats – vor der neuen Analyse – wird der neueste Stand des
Branches `spielbild` geholt und jeder Tipp ausgewertet, der im Speicher noch „offen“ ist und dessen Spiel
beendet ist (`speicher.py liste --offen`). Ein Chat nur zum Auswerten geht genauso („auswerten“).
`FOOTYSTATS_KEY="$APIKEY" python3 spielbild/ergebnis.py --ordner ausgabe/DATUM ID="Tipp"@Quote …` holt je
Spiel Endstand, Tore nach Minuten, xG, Schüsse, Schüsse aufs Tor, Ballbesitz, Elfmetertore und
Platzverweise und sagt, ob der Tipp richtig war; dazu die xG von API-Football als zweite Quelle (ohne
Ordner: `ID,af=SPIEL="Tipp"@Quote` mit der Kennung aus dem Speicher). `python3 spielbild/newscheck.py
ausgabe/DATUM` gleicht die News-Liste und die Ausfall-Liste von API-Football mit den tatsächlichen
Aufstellungen ab (ohne Ordner: `--af SPIEL "Team | Spieler | Erwartung | Status" …` mit den
Meldungen aus dem Speicher – der Normalfall, weil der Ordner `ausgabe/` des anderen Chats nicht da ist).
Ergebnis, „Tipp richtig“ und Einordnung kommen in die Datei des Spiels
(`speicher.py ergebnis ID --ergebnis "…" --richtig ja|nein --einordnung "…" --text "…"`); im Chat steht die
Auswertung als Tabelle (Spiel | Tipp | Ergebnis | richtig? | Einordnung | Lehre auf Probe).
Sagt der Nutzer „auswerten“ mit einem Zeitraum, wird dieser Zeitraum aus dem Speicher zusammengefasst
– nur Tipps dieses Systems. Die Trefferquote gilt den **freigegebenen Tipps** (ohne ⚠️); die Tipps
mit ⚠️ werden getrennt daneben ausgewiesen – sie zeigen, ob die Warnzeichen richtig sitzen.

**Bilanz in Einheiten** (Nutzer 09.12.). Zu jeder Auswertung gehört die Bilanz bei 1 Einheit je Tipp:
richtig = Quote − 1, falsch = −1, mit der Quote aus dem Speicher; für die ausgewerteten Spiele und gesamt, freigegebene
Tipps und Tipps mit ⚠️ getrennt. `ergebnis.py` rechnet sie, wenn die Quote mitgegeben wird
(`ID="Tipp"@Quote`). Nennt der Nutzer die Quote, die er tatsächlich bekommen hat, zählt diese. Die
Bilanz ist Anzeige – aus ihr wird kein Tipp und keine Schwelle.

**Bilanz aufgeschlüsselt** (Nutzer 09.12.). `FOOTYSTATS_KEY="$APIKEY" python3 spielbild/bilanz.py
[--von DATUM --bis DATUM]` liest den Speicher (und das Archiv der Batches 1 bis 4) und zeigt Tipps, Treffer, nötige Trefferquote und Bilanz
gesamt, freigegeben und mit ⚠️, je Wettart, je Liga, je Team (bei mehr als einem Tipp) und je
Preis-Vermerk. Die Tabellen je Wettart und je Liga stehen in jeder Auswertung im Chat, über alle
bisherigen Tipps; „auswerten“ mit Zeitraum zeigt sie für den Zeitraum. Gezählt werden nur Tipps dieses
Systems – es wird kein altes Spiel nachgerechnet. Auch das ist Anzeige: Wenige Tipps je Zeile sagen
wenig, und aus einer Zeile wird weder ein Tipp noch eine Auswahl von Ligen.

**Quote nach der Abgabe.** `ergebnis.py` zeigt je Tipp die letzte Quote vor dem Anpfiff neben der Quote
bei der Abgabe und zählt, wie oft sie gefallen oder gestiegen ist. Der Stand steht in der
Auswertung; er ist Anzeige.

**Lesarten mitzählen.** Wie die vier Lesarten zählt jede Auswertung auch die Lesarten 5 bis 9 mit: Lag
die Lage vor, was folgte daraus in der Analyse, und wie ging das Spiel aus (`spielbild/lernliste.md`).

**Fehlerforschung – sofort, zu jedem falschen Tipp.** In derselben Auswertung, mit Feld und Zahl:

1. **Was zeigte das Spiel?** xG, Schüsse aufs Tor, Tore nach Minuten, Elfmeter, Platzverweise – xG und
   Schüsse aufs Tor gehen dem Endstand vor, wie in der Analyse. Die xG stehen aus **zwei Quellen** da
   (FootyStats und API-Football); sie rechnen verschieden und weichen oft ab.
2. **Welcher Satz des Bildes traf nicht zu?** Sieger, Zahl der Chancen, Tor der schwächeren Seite,
   Verlauf – gegen das Bild und die tragenden Zahlen aus dem Speicher (und die Analyse, solange die
   Datei noch da ist).
3. **Was stand im Topf dagegen?** War es als Dagegen genannt und wog zu leicht, stand es im Topf und
   fehlte in der Analyse, oder konnte der Topf es nicht zeigen?
4. **Einordnung** – genau eine:
   - **Bild richtig – Ergebnis gegen die Chancen.** Das Spiel lief, wie das Bild sagte (z. B. Under
     getippt, wenige xG und wenige Schüsse aufs Tor, trotzdem drei Tore; Elfmeter, früher
     Platzverweis, Eigentor). Daraus wird nichts gelernt. **Nur, wenn beide xG-Quellen es zeigen**
     (Nutzer 09.12.); widersprechen sie sich in dem Punkt, auf dem das Bild stand (wer vorn lag, viele
     oder wenige Chancen), ist die Einordnung „unklar“. Fehlt die zweite Quelle, steht „eine xG-Quelle“
     dabei.
   - **Bild falsch.** Das Spiel war ein anderes als das beschriebene (z. B. Under getippt, aber viele
     xG und viele Schüsse aufs Tor auf beiden Seiten).
   - **News.** Eine Meldung war falsch, fehlte oder kam zu spät (z. B. ein Ausfall erst mit der
     amtlichen Aufstellung), und sie hat das Spiel geprägt.
   - **unklar**, wenn es sich nicht sauber trennen lässt – dann wird nichts daraus gelernt.
5. **Lehre auf Probe** – bei „Bild falsch“ und „News“ ein prüfbarer Satz: in welcher **Lage** (Feld,
   Spalte, Zahl aus dem Topf oder Art der Meldung) welcher Markt oder welches ⚠️ richtig gewesen wäre.
   Ohne festen Grenzwert, aber so genau, dass man beim nächsten Spiel entscheiden kann, ob die Lage
   wieder vorliegt.

Ein **richtiger** Tipp bekommt „Bild traf zu“ oder „Glück“ (Tipp gewonnen, obwohl das Spiel anders lief
als das Bild); „Glück“ wird wie ein falscher Tipp erforscht. Auch bei richtigen Tipps stehen beide
xG-Quellen in der Datei des Spiels.

**News gegen Aufstellung – bei jedem Tipp, ob richtig oder falsch** (Nutzer 09.12.). `newscheck.py`
zeigt je Meldung, ob die Erwartung zutraf. Jede Meldung „trifft nicht zu“, auf der Bild oder Tipp
standen, steht als „News falsch“ in der Datei des Spiels und wird wie ein falscher Tipp erforscht (welche Quelle,
welcher Status, was hätte ihn verhindert) – auch wenn der Tipp gewonnen hat. Die Auswertung zählt je
Status mit, wie oft die Erwartung zutraf (bestätigt · gemeldet · fraglich · API-Football). Die Fehlerforschung macht der Chat
selbst, ohne Agenten.

**Lernliste.** Fälle und Lehren auf Probe stehen in `spielbild/lernliste.md`. **Die Lernliste ist
keine Regel.** Spielbild, Märkte, Tipp, ⚠️ und die Gegenprüfung entstehen ohne sie.

**Beim nächsten Mal: Lag die Lehre richtig?** Wenn Tipp und Prüfung eines neuen Spiels feststehen –
nie vorher –, wird es mit den Lehren auf Probe abgeglichen. Liegt die Lage einer Lehre wieder
vor, steht in der Analyse und im Chat die Zeile „Lehre auf Probe (aus Batch X · Nr. Y oder Spiel ID):
… – sie spräche für …“. Der Tipp wird dadurch nicht geändert und bekommt dadurch kein ⚠️. Bei der
Auswertung dieses Spiels wird bei der Lehre eingetragen: Tipp richtig oder falsch, und hätte die
Lehre richtig gelegen. So zeigt sich Spiel für Spiel, ob eine Lehre trägt oder nur ein Einzelfall war.

**Vorschlag an den Nutzer.** Hat sich eine Lehre bewährt – zusammen mindestens drei Fälle aus
verschiedenen Batches oder Chats, in denen sie richtig lag, und die Gegenbeispiele wiegen sie nicht auf –, wird
daraus ein Vorschlag: welche Stelle in `SPIELBILD.md` sich ändern soll (Lesart, Spielbild-Frage,
⚠️-Regel), mit altem und neuem Wortlaut und allen Fällen und Gegenbeispielen. **Geändert wird nur mit
dem Ja des Nutzers**; die Änderung steht dann mit den Fällen im Änderungsverlauf. Lag eine Lehre
mehrfach falsch, wird sie gestrichen – mit Vermerk. Lehnt der Nutzer ab, steht das bei der Lehre, und
sie wird nicht erneut vorgeschlagen, solange keine neuen Fälle dazukommen. Aus einem Vorschlag wird
nie ein fester Grenzwert.

## Grenzen

- **Präzise heißt hier:** das richtige Spiel, jede Zahl belegt, jede Meldung an der Quelle geprüft,
  das Bild gegengeprüft. Es heißt nicht, dass das Ergebnis sicher ist.
- **Die Gegenprüfung ist kein unabhängiger zweiter Blick mehr.** Seit dem 16.12.2026 prüft der Chat
  seine eigene Analyse; bis dahin tat es ein Agent, der die Analyse nicht kannte. Fehler in Zeile,
  Spalte, Team und Quelle findet die Prüfung weiter; einen Denkfehler im Bild übersieht derselbe Chat
  eher. Dagegen stehen Schritt 6 (der stärkste Fall der Gegenseite) und das Nachschlagen am Topf.
- **Aufstellungen:** Die Tipps werden vor der amtlichen Aufstellung abgegeben (Nutzer 09.12.). Jede
  Analyse steht deshalb auf gemeldeten Ausfällen und voraussichtlichen Aufstellungen, nie auf der
  amtlichen Elf – „Aufstellungen: noch offen“ ist der Normalfall.
- **API-Football** meldet Ausfälle in kleinen Ligen lückenhaft. „Keine gemeldet“ heißt nicht „alle fit“.
- **Länderquellen:** Manche Seiten sperren den direkten Abruf (kicker, L'Équipe, Transfermarkt);
  dann bleibt die Websuche. Was nicht gelesen werden konnte, steht als „fehlt“ in der Analyse.
- **L10/L6/L5** der Teamfelder aus `/lastx` zählen alle Wettbewerbe; die gezählten Zeilen, die Spielliste
  und die Tabelle „Letzte Spiele nur in diesem Wettbewerb“ nur den Wettbewerb des Spiels.
- **xG sind keine Messung:** FootyStats und API-Football wichen in den Spielen vom 08.12.2026 im Mittel
  um 0,4 xG je Team ab, in 3 von 10 Spielen lag eine andere Seite vorn. Analyse und Tipp stehen auf
  FootyStats; die Auswertung liest beide.
- **Europapokal und Pokal:** Die Saisonspalten enthalten dort nur die Spiele dieses Wettbewerbs, oft
  nur wenige. Spalten ohne Spiele sind „fehlt“; das Bild steht dann auf wenigen Spielen.
- **Lesarten 5 bis 9** stammen aus Ratgebern, nicht aus eigenen Tipps, und sind dort nicht belegt. Ob
  sie tragen, zeigt nur das Mitzählen in den Auswertungen.
- **Quoten:** Eröffnungsquoten liefert weder FootyStats noch API-Football; Die Bewegung ist nur zwischen
  zwei Töpfen und zwischen Abgabe und Anpfiff messbar.
- **Deutlichste Niederlage:** verglichen wird mit den elf Spielern, die **heute** die meisten Ligaminuten
  haben; wer erst später Stammspieler wurde, erscheint für ein frühes Spiel als „nicht in der Startelf“.
- **Spiel nicht in der Tagesliste:** `/todays-matches` ist unvollständig. Dann
  `topf.py --suche SAISON-ID Teil-Heim Teil-Gast`; Saison-IDs und Namensvarianten in `api_hinweise.md`.
