# Sports-Mole-Check (System B) · Version 1.7.3

## ‼️ OBERSTE PRIORITÄT (Wunsch des Nutzers vom 26.11.2026)

1. **Claude hält sich immer und ohne Ausnahme an dieses System** – egal ob alter oder neuer Chat, alte oder
   neue Sitzung. Keine eigenen Abweichungen, Abkürzungen oder „Auslegungen“; eine mehrdeutige Antwort des
   Nutzers ist keine Erlaubnis für eine Abweichung – dann wird nachgefragt.
2. **Der Nutzer schickt die Spiele in Schritten zu je 5 Spielen.** Claude bearbeitet jeden Schritt vollständig
   nach dem System (jede Paarung einzeln, Prüfliste, Kontrollstufen 1–3) und schickt die Tipps mit dem
   Kontrollergebnis; erst danach kommt der nächste Schritt. **Alle 5 Tipps eines Schritts kommen zusammen**, fertig
   und geprüft vor dem **ersten Anstoß** dieser 5 Spiele (Wahl des Nutzers vom 27.11.2026, Variante a). Auf Wunsch des Nutzers
   läuft davor eine **Vorprüfung** (Abschnitt „Vorprüfung“, seit 28.11.2026) – die 5 Spiele wählt weiter der Nutzer.
3. **Prüfer: genau einer.** Für die unabhängige Kontrolle (Stufe 3) gibt es **einen** Prüfer; jeder weitere
   5er-Schritt geht per Weiterführung an **denselben** Prüfer (nur wenn das nicht geht, z. B. im neuen Chat, startet ein
   neuer). Zusätzlich nur: bei einem Grenzfall mit „Spielen: ja“ (seit 27.11.2026) **ein** neuer Prüfer für die kurze
   Grenzfall-Runde und eine weitere Runde, wenn der Nutzer „unabhängige Kontrolle“ schreibt. **Nie mehrere Prüfer gleichzeitig.**
4. **Variante B „drei Augenpaare“** (Wahl des Nutzers vom 27.11.2026): Je 5er-Schritt bearbeitet je Spiel **ein**
   Agent (`bearbeiter`, `.claude/agents/bearbeiter.md`) genau diese eine Paarung vollständig nach dem
   Entscheidungsweg 1–8. Die Agenten werden **frisch gestartet** – nur mit dem kurzen Auftrag und den Regel-Dateien,
   **ohne Kopie des Chats**; höchstens 5 gleichzeitig (ein Schritt). Danach liest **Claude selbst** jede Aussage gegen die
   Quellen (Stufe 1), dann prüft **ein** Prüfer alle 5 (Punkt 3); erst danach gehen die Tipps an den Nutzer. Für die
   Bearbeitung ersetzt das „erst eine Paarung, dann die nächste“: Jeder Agent bearbeitet genau eine Paarung einzeln.

(Anlass: 26.11.2026 – parallele Agenten und 5 Prüfer statt Ablauf nach System, Nutzungslimit erreicht, kein
Tipp vor Anpfiff.)

Vom Nutzer festgelegt am 20.11.2026. Ersetzt **alle** früheren Versionen des Forebet-Checks
(1 bis 3.1, archiviert in `archiv/`); von ihnen wird nichts mehr verwendet.
Version 1.0 am 20.11.2026; **Version 1.1** am selben Tag auf Wunsch des Nutzers: **Sports Mole und
FootyStats entscheiden gemeinsam.** Sports Mole liefert, was in keiner Statistik steht (Teamnews,
Trainer, Ausgangslage), FootyStats die harten Zahlen; beide kontrollieren sich gegenseitig. Jeder
Tipp wird gekennzeichnet: „beide einig“ oder „geteilt“. **Version 1.2** (20.11.2026, Wunsch des
Nutzers): fester **Lage-Check je Team** – worum es geht, wie dringend die Punkte sind, Serien
(letzter Sieg, letztes Tor), Schwächung, Besonderheiten; die Lage steht über den Saisonzahlen.
**Version 1.3** (21.11.2026, Wunsch des Nutzers): **Vorschau und Daten richtig lesen** – Pflicht-
**Datenblatt je Team** (neuer Schritt 3), jede Zahl mit Bezug, Teamnews nach dem Originalwort,
**automatischer Abgleich** Sports Mole ↔ FootyStats (`werkzeuge/abgleich.py`); **„We say“ wird
überhaupt nicht mehr verwendet** – weder als Grund noch zum Vergleich; **Fehlerprotokoll**
(`FEHLERPROTOKOLL.md`): jeder gefundene Fehler wird eingetragen, vor jeder Analyse gelesen und in
jeder Kontrolle Fehlerart für Fehlerart geprüft. Version 1.2 liegt in `archiv/SPORTSMOLE-CHECK-1.2.md`.
**Ergänzungen zu 1.3** (Wünsche des Nutzers): Regel 7b – Ausfälle nur mit belegter Position als Richtung
(22.11.); Platzverweise in der Auswertung gesondert mitzählen (24.11.); Abschnitt **Europapokal** (24.11.);
Merkmale-Zeile je Tipp (25.11.) mit zweitbestem Markt (26.11.); Regel 7c – nur neue Ausfälle/sichere Rückkehrer als
Rang-1-Grund (26.11.); **Oberste Priorität** mit 5er-Schritten, einem Prüfer und Variante B „drei Augenpaare“ (26./27.11.).
**Version 1.4** (27.11.2026, Wunsch des Nutzers nach der Auswertung aller Tipps vom 20.–26.11.): (1) Pflicht-Schritt
**Kräfteverhältnis** (Schritt 4b) mit Ausschlussregeln für Tor-Märkte bei klarem Favoriten; (2) **gespielt wird nur „beide
einig“** – „geteilt“ ist nur Beobachtung (Schritt 8); (3) **Vorrang Sieg-Markt**, wenn Lage und Kräfteverhältnis klar zum selben
Team zeigen (Schritt 7). Anlass und Zahlen: `tipps/sportsmole/analyse-2026-11-27.md`.
**Sparplan (27.11.2026, Wunsch des Nutzers – „mehr Spiele bei höchster Qualität“):** (1) **Datenblatt-Werkzeug**
`werkzeuge/datenblatt.py` ist Pflicht für die Zahlen (Schritt 2–4b); (2) Bearbeiter lesen `FEHLERPROTOKOLL-KURZ.md` statt der
Vollfassung; (3) **Grenzfall-Runde nur für Paarungen mit „Spielen: ja“**; (4) der Prüfer gleicht die Zahlen mit dem Werkzeug ab
und prüft vor allem Teamnews-Wortlaut, Regel 7c, Gegenangaben, Kräfteverhältnis und Abwägung.
**Sparplan 2 (29.11.2026, Wunsch des Nutzers: „prüfe vorher, ob sich das mit dem System einig ist im Ablauf, dann kannst du alle 3
einbauen“):** Drei Hebel, die keinen Tipp und keine Tippregel ändern. (1) **Anlage statt Abschreiben:** Die Werkzeuge schreiben
ihre Ausgaben selbst in Dateien neben der Tagesliste (`tipps/sportsmole/anlagen/JJJJ-MM-TT/<Nr>/`); der Abschnitt verweist darauf
und enthält die Urteile mit den Zahlen, auf die sie sich stützen. Anlage und Abschnitt zusammen sind der Eintrag der Tagesliste.
(2) **Kurzregeln** `REGELN-KURZ.md` für die Bearbeiter – alle Schritte 1–8 ohne Geschichte und Anlässe; maßgeblich bleibt diese
Datei, Claude und der Prüfer arbeiten weiter mit ihr; `werkzeuge/regelcheck.py` prüft, dass beide zusammenpassen. (3)
**Sammelaufruf** `werkzeuge/paket.py` in zwei Stufen – dieselben Werkzeuge in derselben Reihenfolge, mit Abbruch bei falscher
Zuordnung und allen Warnzeilen gesammelt am Anfang. Abschnitt „Sparplan 2“ unten.
**Version 1.4.1** (28.11.2026, Wunsch des Nutzers nach der Systemprüfung – „1–3 umsetzen“): Die Tippregeln von 1.4 bleiben; sie
werden eindeutiger und messbar. (1) **Feste Sätze** im Kräfteverhältnis (Schritt 4b: je Baustein „zeigt zu: Heim / Gast / keinem“)
und bei der Kennzeichnung (Schritt 8: je Seite „zeigt: zum Tipp / woandershin / nicht eindeutig“); (2) **Spielort** als Gegenprobe
in 4b; (3) **Spiele gegen unterklassige Pokalgegner** zählen nicht für die 3+-Tore-Regeln (4b und feste Unter-2,5-Gegenangabe);
(4) **Musterfälle** (`MUSTERFAELLE.md`) und **Vorlage** für den Abschnitt (`VORLAGE-ABSCHNITT.md`); (5) **Stichprobe von Hand** durch
den Prüfer (eine Paarung je Schritt); (6) **Schattentipp** und „Tabellenhöher“ in der Merkmale-Zeile, **Auswertung erst nach 50
gespielten Tipps**, Abschnitt „Änderungen am System“; (7) Werkzeuge: `datenblatt.py` prüft Regel 7c am letzten Pflichtspiel
(auch Europapokal) und gleicht SM ↔ FS in beide Richtungen ab; `tippanalyse.py` wertet 1.4 getrennt aus. Version 1.4 liegt in
`archiv/SPORTSMOLE-CHECK-1.4.md`.
**Ergänzung zu 1.4.1 – Vorprüfung** (28.11.2026, Wunsch des Nutzers: „Ja einbauen“): Vor der Spielauswahl zählt
`werkzeuge/vorpruefung.py` für alle Spiele einer Liga mit Vorschau die Zahlenseite; Claude nennt je Spiel, wohin die Zahlen zeigen;
der Nutzer wählt seine 5; Merkmal 13 hält fest, ob ein Spiel aus der Vorprüfung gewählt wurde (Abschnitt „Vorprüfung“).
**Version 1.5** (28.11.2026, Wunsch des Nutzers: „ich möchte, dass es im System eingebaut wird, und die Entscheidung, welcher Tipp
gespielt wird, triffst du“): Die **Zweitquelle Teamnews entscheidet mit.** (1) Für Ligen mit einer frei zugänglichen Länderquelle
holt `werkzeuge/teamnews2.py` deren Ausfall- und Sperrenliste; (2) **Regel 7e:** Ein Ausfall, eine Sperre oder ein fraglicher
Spieler gibt nur dann eine Richtung (Rang-1-Grund oder -Gegenangabe), wenn Sports Mole **und** die Länderquelle ihn führen –
sonst „nicht bestätigt – keine Richtung“; (3) eine nicht bestätigte Angabe, die gegen den Tipp spräche, macht den Tipp „geteilt“
→ „Spielen: nein“ (Schritt 8); (4) „Spielen: ja/nein“ entscheidet Claude nach diesen Regeln – die Entscheidung geht nicht an den
Nutzer zurück; (5) Merkmal 14 (Zweitquelle) und Merkmal 15 (Tipp und „Spielen“ ohne Zweitquelle) zum Messen. Version 1.4.1 liegt
in `archiv/SPORTSMOLE-CHECK-1.4.1.md` (Abschnitt „Zweitquelle Teamnews“).
**Version 1.6** (29.11.2026; der Nutzer hat nach seiner Wahl der Vorschläge 1–4, 12, 13 und von „Weg B“ die Entscheidung über den
Bau an Claude übertragen: „Du entscheidest“). Grundlage: die Verbesserungssuche an rund 15.000 alten Spielen
(`tipps/sportsmole/verbesserungssuche-2026-11-28.md`). (1) **Serien, Dringlichkeit, Trainerwechsel, Belastung und Besonderheit
geben allein keine Richtung** (Schritt 4); (2) **Tor-Serien und Tor-Profile sind kein Grund für einen Tor-Markt** (Schritt 6) –
die feste Unter-2,5-Gegenangabe und die Favoriten-Bedingung für Über 2,5 bleiben; (3) **Saison vor Form:** die Rangfolge ist
gedreht – Rang 2 = Saisonstärke und Chancen, Rang 3 = Form; in Schritt 4b ersetzen xG-Differenz und Tordifferenz der Saison die
beiden „letzte 6“-Bausteine; (4) **Spielbild der Tor-Märkte aus Chancen** mit drei festen Sätzen (Schritt 5); (5) **Kennzeichnung
nach Weg B:** Teamnews sind Einwand, nicht mehr nötiger Grund (Schritt 8) – jede bestätigte neue Änderung gegen den Tipp macht ihn
„geteilt“; (6) die Zweitquelle liest auch die **Teamseiten** der Länderquellen (Abschnitt „Zweitquelle Teamnews“); (7) Merkmale
16–18 zum Messen (Ballbesitz-Duell, Kennzeichnung nach 1.5, alte Gründe). **Im Europapokal bleibt die Zahlenseite wie in 1.5**
(Abschnitt „Europapokal“). Version 1.5 liegt in `archiv/SPORTSMOLE-CHECK-1.5.md`.
**Version 1.7** (29.11.2026, Wunsch des Nutzers: auf die Frage „Soll der Vorschau-Text in Ligen mit Länderquelle wegfallen, sodass
dort FootyStats und die Länderquelle allein entscheiden?“ – „ja“): **In Ligen mit Länderquelle wird der Vorschau-Text von Sports
Mole nicht mehr gelesen** (Bundesliga, La Liga, Serie A, Premier League, Champions League, Europa League). Über Ausfälle und
Sperren entscheidet dort die Länderquelle allein; Zahlen kommen weiter aus FootyStats, Formdaten aller Wettbewerbe und Tabelle
weiter von der Sports-Mole-Spielseite. In allen anderen Ligen bleibt alles wie in 1.6. Dazu (ebenfalls „ja“): „on the injury
list“ und „has not played since …“ gelten als „fehlt“. Abschnitt „Ohne Vorschau-Text“ unten; Grundlage Teil G der
Verbesserungssuche. Version 1.6 liegt in `archiv/SPORTSMOLE-CHECK-1.6.md`.
**Version 1.7.1** (30.11.2026, Wunsch des Nutzers: „Alle 6“ – die sechs Punkte aus Claudes Antwort auf die Frage, was von den
offenen Punkten eingeführt werden soll): **Kein Tipp und keine Tippregel ändert sich.** Fünf Klarstellungen offener Regelfragen
vom 29.11. und ein neues Merkmal zum Messen: (1) Kurzregel „Tor-Sätze T1–T3“ in `MUSTERFAELLE.md` an Schritt 5 angeglichen (für
„trifft“ genügt „am Schnitt“); (2) Wortliste: „confirmed absentees“ und „is unavailable“ = fehlt, „questionable“ = fraglich
(Schritt 3, Feld 5); (3) die „letzten 6“ der beiden 3+-Tore-Regeln sind die **letzten 6 aller Wettbewerbe** (Schritt 4b,
Schritt 6); (4) Regel 7c: Wer im letzten Pflichtspiel **ungenutzt auf der Bank** saß, ist „nicht neu“ (Schritt 5); (5) Merkmal
17: eine bestätigte neue Änderung gegen den Tipp heißt auch nach alter Lesart „geteilt“; (6) **Merkmal 20 „Quote“** – Claude
notiert nach der Kontrolle die Quote des Tipps, **nur zum Messen**; sie fließt in keinen Tipp ein, Bearbeiter und Prüfer sehen
sie nicht (Grundsatz 1, Abschnitt „Tagesliste“). Version 1.7 liegt in `archiv/SPORTSMOLE-CHECK-1.7.md`.
**Version 1.7.2** (30.11.2026, Wunsch des Nutzers: „Nur ja beobachten Nein bleibt normal drin auch für spielen wenn die Daten es
hergeben“): **„Beide treffen – Ja“ wird nur noch beobachtet.** Lautet der Tipp „Beide treffen – Ja“, heißt es immer
„Spielen: nein – nur Beobachtung (Beide treffen – Ja)“ – auch bei „beide einig“ (Schritt 8). **Sonst ändert sich nichts:** Der Tipp
wird wie bisher als sicherster der sechs Märkte bestimmt (kein Ausweichen auf einen anderen Markt), gekennzeichnet, kontrolliert
und ausgewertet; „Beide treffen – Nein“ und alle anderen Märkte werden wie bisher bei „beide einig“ gespielt. Version 1.7.1 liegt
in `archiv/SPORTSMOLE-CHECK-1.7.1.md`.
**Version 1.7.3** (30.11.2026, Wunsch des Nutzers: „Ne wir machen auch nein nur beobachten“ – nach der Prüfung der Tor-Sätze an
alten Spielen, `tipps/sportsmole/pdf-pruefung-2026-11-30.md`): **Auch „Beide treffen – Nein“ wird nur noch beobachtet.** Damit
wird kein Tipp auf „Beide treffen“ mehr gespielt – weder Ja noch Nein: „Spielen: nein – nur Beobachtung (Beide treffen – Ja)“
bzw. „Spielen: nein – nur Beobachtung (Beide treffen – Nein)“, auch bei „beide einig“ (Schritt 8). **Sonst ändert sich nichts:**
Der Tipp wird wie bisher als sicherster der sechs Märkte bestimmt (kein Ausweichen auf einen anderen Markt), gekennzeichnet,
kontrolliert und ausgewertet. Gespielt werden bei „beide einig“ nur noch Heimsieg, Auswärtssieg, Über 2,5 und Unter 2,5. Version
1.7.2 liegt in `archiv/SPORTSMOLE-CHECK-1.7.2.md`.
Je Paarung gibt es **immer genau einen Tipp**
aus sechs Märkten, den Claude **selbst** aus dem Gesamtbild bestimmt – ohne Rechenmodell, ohne
Schwellen, ohne Punkte (Wunsch des Nutzers vom 20.11.2026). Eigener Branch (`forebet-system`); getrennt von allen anderen Systemen.

## Verbindlichkeit (Wunsch des Nutzers vom 21.11.2026)

Dieses System und **alle seine Punkte** gelten **immer** und dürfen **nicht umgangen** werden:
Ablauf, Prüfliste „Sorgfalt“, Grundsätze, Rangfolge, Entscheidungsweg Schritt 1–8 in seiner
Reihenfolge, Regeln für den Tipp, Antwortaufbau, Tagesliste und Kontrollstufen.

- Für **jede** Paarung, ohne Ausnahme – auch bei vielen Spielen, Zeitdruck oder kurz vor Anpfiff.
- Kein Schritt wird ausgelassen, abgekürzt, zusammengelegt oder durch etwas anderes ersetzt.
- Nichts außerhalb des Systems fließt ein (keine Quoten, kein Rechenmodell, keine Direktvergleiche,
  keine Schwellen oder Punkte, kein „We say“, keine Vermutung ohne Quelle). Merkmal 20 (Quote, seit 1.7.1) wird erst nach der
  Kontrolle notiert und fließt nicht ein (Grundsatz 1).
- Kann ein Schritt nicht vollständig erledigt werden (Quelle fehlt, Seite nicht erreichbar), sagt
  Claude das dem Nutzer offen und vermerkt es in der Tagesliste – nie stillschweigend übergehen.
- Erst wenn die Prüfliste für alle 5 Paarungen eines Schritts erfüllt ist, gehen deren Tipps an den Nutzer.
  Ein Verstoß, der vorher auffällt, wird vor der Antwort behoben.
- Ausnahmen oder Änderungen nur auf ausdrücklichen Wunsch des Nutzers; Claude macht keine eigenen.

**Arbeitsweise je Paarung** (Wunsch des Nutzers vom 21.11.2026):

- **Jede Paarung einzeln, Schritt für Schritt** (Entscheidungsweg 1–8: Abrufen, Abgleich,
  Datenblatt, Lage, Kräfteverhältnis (4b, seit 1.4), Spielbild, Märkte, Tipp, Kennzeichnung): Je Paarung arbeitet **ein eigener Agent**
  (Oberste Priorität, Punkt 4) und geht den Entscheidungsweg für genau diese Paarung vollständig durch; ein
  Agent bearbeitet nie mehrere Paarungen (angeglichen am 27.11.2026).
- **5er-Schritte** (Wahl des Nutzers vom 27.11.2026, ersetzt die „Gruppen nach Anstoßzeit“ vom 21.11.2026):
  **Die 5 Tipps eines Schritts gehen erst zusammen an den Nutzer, wenn jede der 5 Paarungen fertig und geprüft ist**
  (Prüfliste, Kontrolldurchgang durch Claude, **automatische unabhängige Kontrolle** mit Korrekturen) – vor dem
  ersten Anstoß dieser 5 Spiele. Dann folgt der nächste Schritt.
- **Reicht die Zeit bis zum ersten Anstoß nicht**, sagt Claude das dem Nutzer gleich zu Beginn offen,
  statt abzukürzen (welche Spiele nicht mehr vollständig geschafft werden).

**Alles im Chat** (Wunsch des Nutzers vom 21.11.2026): Der Nutzer liest die Dateien nicht. Alles,
was er wissen muss, steht **vollständig im Chat**, handytauglich als Liste:

- je Paarung (Variante 1, Wahl des Nutzers vom 21.11.2026): **Anstoß, Paarung, Tipp mit
  Kennzeichnung, „Spielen: ja/nein“ (seit 1.4), das Kräfteverhältnis in einem Satz (seit 1.4), die Gründe und alle Gegenangaben – jede aus Rang 1–2 mit „dreht den Tipp: ja/nein,
  weil …“**. Datenblatt, Lage-Check und Spielbild stehen vollständig in der Tagesliste, nicht im Chat;
- Ergebnisse jeder Kontrolle mit jedem gefundenen Fehler und jeder Korrektur;
- jeder neue Eintrag ins Fehlerprotokoll und was daraus folgt;
- die Auswertung.

Ein PDF nur auf ausdrücklichen Wunsch. Tagesliste und Fehlerprotokoll bleiben als Ablage.

## Vorprüfung (Ergänzung zu 1.4.1, Wunsch des Nutzers vom 28.11.2026)

Zweck: mehr **gespielte** Tipps je Aufwand. Am 27.11. waren 9 von 10 Tipps „geteilt“ (nur Beobachtung); die Vorprüfung zeigt vor
der Auswahl, bei welchen Spielen wenigstens die Zahlenseite klar in eine Richtung zeigt.

- **Auslöser:** Der Nutzer schreibt „Vorprüfung <Liga oder Ligen> [Tag]“. Ohne diesen Wunsch gibt es keine Vorprüfung.
- **Ablauf:** Claude lässt `werkzeuge/vorpruefung.py "<Liga>" [Wochentag]` laufen – **ohne Agenten** – für alle Spiele der Liga mit
  Sports-Mole-Vorschau. Das Werkzeug zählt nur: die vier Bausteine aus Schritt 4b (seit 1.6 in nationalen Ligen Tabelle,
  xG-Differenz der Saison, Tordifferenz der Saison, Gegnerstärke; im Europapokal wie bisher Tabelle, letzte 6 alle Wb., letzte 6
  Liga, Gegnerstärke), den Spielort, die Paarung für die Tor-Märkte (Chancen am Spielort) und die Tor-Zahlen der letzten 6.
- **Im Chat je Spiel** (Liste, erst die Spiele mit Richtung): Anstoß, Paarung und **ein fester Satz „Zahlen zeigen zu: Heimsieg /
  Auswärtssieg / <Tor-Markt> / keinem – weil …“**. „Heimsieg/Auswärtssieg“ nur, wenn alle vier Bausteine zum selben Team zeigen
  und der Spielort nicht zum anderen (wie Schritt 4b). Ein Tor-Markt (seit 1.6) nur, wenn die festen Sätze aus Schritt 5 ihn tragen – Über 2,5:
  Heim-Angriff gegen Gast-Abwehr „viele Chancen“ und Gast-Angriff gegen Heim-Abwehr nicht „wenige“; Unter 2,5 umgekehrt; Beide
  treffen – Ja / Nein: schwächerer Angriff „trifft“ / „trifft nicht“. Im Europapokal wie bisher: nur, wenn alle Blöcke der letzten
  6 beider Teams deutlich zu diesem Markt zeigen. **Im Zweifel „keinem“.** Keine Schwellen, keine Punkte – der
  Halbsatz nennt die Zahlen. Jede Abweichung und jeder Hinweis des Werkzeugs wird mitgenannt.
- **Was die Vorprüfung nicht ist:** kein Tipp und keine Empfehlung zu spielen. Sie sieht **nur die Zahlenseite** – keine Teamnews,
  keine Lage, keine Regel 7c, keine Gegenangaben-Prüfung, keine Kontrolle. Ob auch die Teamnews-Seite passt („beide einig“),
  zeigt erst die volle Analyse; der Tipp dort kann ein anderer Markt sein als die Richtung der Vorprüfung. Claude sagt das bei
  jeder Vorprüfung dazu. **Seit 1.7.3** (1.7.2: nur Ja): Zeigen die Zahlen zu „Beide treffen – Ja“ oder „Beide treffen –
  Nein“, sagt Claude bei diesem Spiel dazu, dass ein Tipp auf diesen Markt nur beobachtet und nicht gespielt wird.
- **Auswahl:** Die 5 Spiele wählt der Nutzer – auch Spiele mit „keinem“ oder Spiele außerhalb der Vorprüfung. Danach läuft der
  Ablauf unten **unverändert und vollständig**.
- **Kein Anker:** Bearbeiter und Prüfer bekommen das Ergebnis der Vorprüfung **nicht** (weder im Auftrag noch in der Tagesliste, bis
  die Tipps fertig und geprüft sind). Erst danach trägt Claude Merkmal 13 ein.
- **Messen:** Merkmal 13 je Tipp („Vorprüfung: ja – Zahlen zeigten zu: … / nein“); `werkzeuge/tippanalyse.py` zählt getrennt,
  wie oft daraus „Spielen: ja“ wurde und wie die Tipps ausgingen. Die Vorprüfung ändert keine Tippregel.

## Zweitquelle Teamnews (seit Version 1.5 Teil der Entscheidung, Wunsch des Nutzers vom 28.11.2026)

Zweck: Für die Zahlen gibt es zwei Quellen, die sich gegenseitig prüfen (Grundsatz 4). Dasselbe gilt seit Version 1.5 für die
Teamnews: Sports Mole **und** eine frei zugängliche Liste des jeweiligen Landes. Test am 28.11. (Mainz – Union Berlin): 7 Ausfälle
in allen Quellen gleich; die deutsche Liste führte einen Spieler „seit gestern“, der bei Sports Mole fehlte; die englische
Sammelseite führte einen Spieler als gesperrt, den Sports Mole in der möglichen Startelf nennt.

- **Länderquellen** (frei zugänglich, ohne Schlüssel; Stand 28.11.2026 von hier erreichbar) – **sie entscheiden mit:**
  - Deutschland (Bundesliga): **LigaInsider** – Liste: Spieler, Art, Grund, „fehlt seit“. **Teamseite (seit 1.6):** „Gegen <Gegner>
    fehlen“, voraussichtliche Aufstellung mit „Letzte Aktualisierung“, Meldungen der letzten 7 Tage je Spieler.
  - Spanien (La Liga), dazu Champions League und Europa League: **FútbolFantasy** – Liste: Verletzte mit „desde“ (seit) und
    Einsatzchance. **Teamseite (seit 1.6):** „Sancionados“ (Sperren), „Estado físico“ (Verletzte mit Stufe der Rückkehr),
    „Apercibidos“ (Sperre droht, kein Ausfall), letzte Ereignisse mit Uhrzeit. Damit sind die **Sperren dort lesbar**: Eine Sperre
    zählt seit 1.6 wie jeder andere Ausfall nur, wenn Sports Mole und die Länderquelle sie beide führen (bis 1.5 zählte sie in
    diesen Wettbewerben mit Sports Mole allein). Meldet das Werkzeug den Abschnitt „Sancionados“ als nicht erkannt oder die
    Teamseite als nicht erreichbar, zählt eine Sperre aus Sports Mole wie bis 1.5.
  - Italien (Serie A): **Fantacalcio** – Liste: Infortunati (verletzt), Squalificati (gesperrt), Diffidati (Sperre droht, kein
    Ausfall). **Seite der wahrscheinlichen Aufstellungen (seit 1.6):** je Spiel Squalificati, Infortunati, „In dubbio“ (fraglich),
    „Ballottaggi“ (offene Plätze), wahrscheinliche Startelf, „Ultimo aggiornamento“.
  - England (Premier League): **offizielle Fantasy-Liste der Premier League** – Status, Position, Einsatzchance, Zeitpunkt der Meldung.
- **Sammelseite Sportsgambler** (englische Seite mit Listen für viele Ligen; im Test weniger verlässlich): wird mit angezeigt,
  ist aber **kein Beleg** – was nur sie zeigt, bestätigt nichts und widerlegt nichts. Für Frankreich, Niederlande, Portugal, Türkei,
  Schottland, Championship und 2. Bundesliga gibt es keine Länderquelle: Dort gilt **wie bisher nur Sports Mole** (Merkmal 14
  „nicht verfügbar“).
- Gesperrt für automatischen Abruf und darum nicht verwendet: kicker, L'Équipe, Transfermarkt, UEFA.com. Sperren werden nicht
  umgangen. Von allen Seiten werden **nur die Listen** gelesen – keine Quoten, Tipps, Vorhersagen, Direktvergleiche.
- **Ablauf:** Der Bearbeiter liest die Sports-Mole-Teamnews und ruft dann `werkzeuge/teamnews2.py "<Liga>" "<Heim>" "<Gast>"
  --spieler-heim "…" --spieler-gast "…"` auf (Namen = alle Spieler aus den Sports-Mole-Teamnews). Spieler, die nur die Länderquelle
  nennt, kommen mit in den Aufruf von `datenblatt.py` (Position, Einsatz im letzten Pflichtspiel). Findet das Werkzeug ein Team
  nicht eindeutig, nennt es die Teamnamen der Quelle – dann mit diesem Namen erneut aufrufen. Claude (Stufe 1) und der Prüfer
  (Stufe 3) rufen die Zweitquelle selbst neu ab.
- **Teamseiten (seit Version 1.6; Anlass: Probe vom 29.11.2026, Teil F der Verbesserungssuche – Kölns Torwart war am 28.11.
  „nur Sports Mole“, stand aber auf der LigaInsider-Teamseite als fraglich):** `teamnews2.py` zeigt je Team unter der Liste einen
  Block „Teamseite <Quelle>“ mit dem **Stand der Seite** (Datum, Uhrzeit; sonst Abrufzeit). Es gilt:
  - **Liste und Teamseite derselben Länderquelle zählen gleich.** Ein Spieler ist von der Länderquelle „geführt“, wenn er in ihrer
    Liste **oder** in einem Status-Abschnitt ihrer Teamseite steht („Gegen … fehlen“, „Sancionados“, „Estado físico“,
    „Squalificati“, „Infortunati“, „In dubbio“). Die Fundstelle („Liste“, „Teamseite“) und der Originalwortlaut stehen im Datenblatt.
    Den **Status** gibt das Statuswort der Zeile (Abschnitt „Statuswörter“ unten), nicht die Überschrift: Auch in der Tabelle
    „Gegen … fehlen“ heißt „Aufbautraining“ unklar und „angeschlagen“ fehlt oder fraglich (Wortlaut lesen). Das Werkzeug-Etikett
    „bestätigt“ heißt nur „Name in beiden Quellen“ – eine Rückkehr-Meldung oder die Sammelseite bestätigt keinen Ausfall.
  - **Nur die Sammelseite:** Eine Angabe, die außer Sports Mole nur die Sammelseite führt – oder die nur die Sammelseite führt –,
    gilt als nicht bestätigt und löst für sich nichts aus (kein Grund, keine Gegenangabe; „nicht eindeutig“ nur, wenn Sports Mole
    sie nennt und sie nach 7b/7c gegen den Tipp spräche – wie jede Angabe „nur Sports Mole“).
  - **Meldungen sind Text, kein Status.** Das Werkzeug führt Spieler, die nur in einer Schlagzeile oder einem Ereignis vorkommen,
    in der eigenen Zeile „nur über Meldung der Teamseite“. Der Bearbeiter liest die **jüngste** Meldung zum Spieler aus den letzten
    7 Tagen: Sagt ihr Wortlaut eindeutig „fehlt“, „fällt aus“, „gesperrt“ oder „fraglich/Einsatz offen“ **für dieses Spiel**, gilt
    der Spieler als geführt („bestätigt (Teamseite, Meldung: „…“, Alter)“); sonst „Meldung ohne Status – nicht bestätigt“. Eine
    Meldung zu einem früheren Spiel oder zu Training/Vertrag/Transfer ist kein Status. Im Zweifel: nicht bestätigt. („Vor 1
    Woche“ zählt noch zu den letzten 7 Tagen. Eine Meldung ohne Status ist für Merkmal 14 keine Abweichung.)
  - **Voraussichtliche Aufstellung, „Ballottaggi“, Einsatzchancen in Prozent:** nur zur Kenntnis – wie die mögliche Startelf von
    Sports Mole **nie** Grund oder Gegenangabe (Fehlerprotokoll, Lehre 17b). „Apercibidos“/„Diffidati“ sind kein Ausfall.
  - Zeigt die Teamseite schon das **gespielte** Spiel oder ein anderes Spiel, sagt das Werkzeug das – dann zählen nur Liste und
    Meldungen. Meldet es einen Abschnitt als „nicht erkannt“ oder die Seite als „nicht erreichbar“, wird das im Abschnitt
    vermerkt; es gilt dann die Liste allein (nichts umgehen).
  - **Letzter Blick:** Claude ruft die Zweitquelle in Stufe 1 ohnehin neu ab; steht dort eine **neuere** Meldung oder ein neuerer
    Stand als in der Analyse, wird die Teamnews-Seite (Schritt 8) neu gelesen – eine neue bestätigte Änderung gegen den Tipp macht
    ihn „geteilt“.
  - Offizielle Vereinsseiten werden nicht automatisch gelesen (jede anders, viele leer oder gesperrt); sie sind kein Teil der
    Regel 7e.
- **Einstufung je Spieler im Datenblatt (Feld 5):**
  - „**bestätigt**“ – Sports Mole und die Länderquelle führen den Spieler beide als nicht sicher verfügbar (fehlt, fraglich,
    gesperrt). Nennen sie einen verschiedenen Status, gilt der **schwächere** (fraglich vor fehlt/gesperrt); der Unterschied und
    ein anderer Grund (z. B. Sperre statt Verletzung) werden vermerkt.
  - „**nicht bestätigt – nur Sports Mole**“ bzw. „**nicht bestätigt – nur <Länderquelle>**“ – der Spieler steht nur in einer Quelle.
  - Rückkehrer: bestätigt, wenn Sports Mole klar „spielt/startet“ sagt (Regel 7c) **und** die Länderquelle ihn nicht mehr als
    Ausfall führt.
- **Wirkung:** Regel 7e (Schritt 5) – nur bestätigte Teamnews geben eine Richtung; Schritt 8 – eine nicht bestätigte Angabe gegen
  den Tipp macht ihn „geteilt“ → „Spielen: nein“.
- **Statuswörter der Quellen** bleiben im Original stehen: deutsch „Verletzung“ = fehlt, „angeschlagen“ = fehlt oder fraglich
  (Wortlaut lesen; im Zweifel fraglich), „Aufbautraining“ = unklar, „5. Gelbe Karte“/„Rote Karte“ = gesperrt; spanisch „baja“ = fehlt,
  „duda“ = fraglich, Einsatzchance 0 % = fehlt; italienisch „infortunato“ = verletzt, „squalificato“ = gesperrt, „diffidato“ = Sperre
  droht (kein Ausfall), „da valutare“/„in dubbio“ = fraglich; englisch „injured“ = fehlt, „doubtful“ = fraglich, „suspended“ = gesperrt.
- **Im Chat** je Paarung eine Zeile „Zweitquelle: bestätigt / weicht ab (wer, was) / nicht verfügbar“ – und die Entscheidung
  „Spielen: ja/nein“ steht fest dabei; sie wird nicht an den Nutzer zurückgegeben.
- **Fällt eine Länderquelle aus** (gesperrt, Aufbau geändert, Team nicht gefunden), meldet das Werkzeug das. Dann gilt für diese
  Paarung wie bei Ligen ohne Länderquelle nur Sports Mole (Merkmal 14 „nicht verfügbar“); Claude sagt das im Chat dazu.
- **Messen:** Merkmal 14 (Ergebnis des Abgleichs) und Merkmal 15 (welcher Tipp und welches „Spielen“ es **ohne** Zweitquelle
  gewesen wäre); `werkzeuge/tippanalyse.py` zählt beides. Bericht an den Nutzer nach etwa 50 Tipps mit Länderquelle.

## Ohne Vorschau-Text – Ligen mit Länderquelle (seit Version 1.7, Wunsch des Nutzers vom 29.11.2026)

Zweck: weniger Fehler und weniger Limit. An 100 eigenen Tipps zeigte die Analyse mit Vorschau keinen Vorteil gegenüber der reinen
Zahl; an rund 15.000 alten Spielen trugen Lage, Serien, Dringlichkeit, Trainer und Belastung nichts über die Saisonzahlen hinaus;
10 der 25 gezählten Fehlerart-Nennungen entstanden beim Lesen der Vorschau. Was aus ihr trägt – Ausfälle und Sperren –, liefern
die Länderquellen genauer und aktueller.

- **Wo es gilt:** Bundesliga (LigaInsider), La Liga, Champions League und Europa League (FútbolFantasy), Serie A (Fantacalcio),
  Premier League (offizielle Fantasy-Liste). **Überall sonst** (auch Conference League, 2. Bundesliga, Championship, Frankreich,
  Niederlande, Portugal, Türkei, Schottland) bleibt der Weg **mit** Vorschau-Text unverändert wie in 1.6.
- **Was von Sports Mole bleibt:** die Übersicht (Paarung, Termin), die **Spielseite** (Formdaten aller Wettbewerbe mit
  Pokalspielen, letzte Ergebnisse), **Tabelle und Torschützen** – als Daten für den Abgleich und die Blöcke der letzten 6
  (`sm_spiel.py … --ohne-artikel`). Grundsatz 5 gilt weiter: nur Spiele mit Sports-Mole-Vorschau zu diesem Termin.
- **Was wegfällt:** der Vorschau-Artikel – Ausgangslage in Worten, Teamnews, mögliche Startelf. Er wird weder abgerufen noch
  gelesen noch als Grund verwendet.
- **Teamnews (Regel 7e in diesen Ligen): Die Länderquelle entscheidet allein.** Ein Spieler ist „geführt“, wenn er in ihrer Liste
  oder in einem Status-Abschnitt ihrer Teamseite steht oder die jüngste Meldung der letzten 7 Tage für dieses Spiel eindeutig
  „fehlt/fällt aus/gesperrt/fraglich“ sagt (Abschnitt „Zweitquelle Teamnews“, Teamseiten). Ein „nicht bestätigt“ gibt es hier
  nicht. Es gelten weiter: **7b** – Position belegt (FootyStats-Spielerdaten aus dem Datenblatt oder die Länderquelle selbst;
  sonst „Position nicht in der Quelle – keine Richtung“; „Midfielder“ ohne Rollenwort gibt für Tor-Märkte keine Richtung) und
  **7c** – neu (Einsatz im letzten Pflichtspiel laut FootyStats-Aufstellung). **Rückkehrer** geben in diesen Ligen keine
  Richtung (ohne Vorschau gibt es keine Aussage „startet sicher“). Die Sammelseite bleibt kein Beleg.
- **Unklarer Status:** Führt die Länderquelle einen **neuen** Spieler mit belegter Position, dessen Ausfall gegen den Tipp spräche
  (bei einem Sieg-Markt: beim Team, das gewinnen soll), mit einem Status, der weder „fehlt“ noch „fraglich“ noch „gesperrt“ ist
  („Aufbautraining“, Meldung ohne eindeutigen Wortlaut oder zu einem anderen Spiel), lautet die Teamnews-Seite „**nicht
  eindeutig**“ → „Spielen: nein – Teamnews unklar“. Ist der Spieler **nicht neu**, gibt er keine Richtung und ändert nichts; ein
  unklarer Spieler, dessen Ausfall nicht gegen den Tipp spräche, ändert ebenfalls nichts. (Das „nicht bestätigt“ aus 7e und der
  Satz „Meldung ohne Status – nicht bestätigt“ gelten nur im Weg mit Vorschau-Text; hier heißt es „unklar“.)
- **Regel 7c ohne Vorschau:** „neu“ entscheidet allein die FootyStats-Aufstellung des letzten Pflichtspiels (Startelf oder
  eingewechselt = spielte; ungenutzt auf der Bank oder nicht im Kader = „nicht neu“ – Klarstellung 1.7.1, Schritt 5). War das letzte
  Pflichtspiel ein nationales Pokalspiel (das Werkzeug warnt „ACHTUNG Regel 7c“) oder führt FootyStats den Spieler nicht und lässt
  sich sein Einsatz auch von Hand nicht belegen: **im Zweifel „neu“** (vorsichtige Seite – die Angabe kann nur stoppen, nie
  einen Tipp tragen).
- **Spieler nur in Meldungen:** Der Sammelaufruf übergibt auch Spieler, die nur in Meldungen der letzten 7 Tage vorkommen, ans
  Datenblatt (für den Einsatz im letzten Pflichtspiel). Sie sind Text, kein Status (Abschnitt „Zweitquelle Teamnews“).
- **Veralteter Stand:** Ist der Stand der Teamseite älter als das letzte Pflichtspiel des Teams, gilt ihr Status-Abschnitt nur
  zusammen mit der Liste und den Meldungen danach; das wird im Abschnitt vermerkt, und Claude ruft die Seite beim letzten Blick
  neu ab.
- **Position:** aus den FootyStats-Spielerdaten; aus der Länderquelle nur, wenn ihre Ausgabe sie nennt (die Premier-League-Liste
  tut das, LigaInsider nicht). Die Sammelseite ist auch für Positionen kein Beleg.
- **Nachreichen:** Fehlt dem Datenblatt ein Spieler, wird er mit `paket.py daten … --spieler-heim … --spieler-gast …` nachgereicht
  (alle Namen nennen); `teamnews.md` bleibt dabei unverändert.
- **Lage-Check (Schritt 4):** Fragen 1–3 aus Tabelle und Werkzeug; Frage 4 – Ausfälle laut Länderquelle, Belastung aus den
  Spieldaten; Trainerwechsel und Frage 5 (Besonderheit): „nicht erhoben – kein Vorschau-Text (1.7)“. Alles außer bestätigten
  neuen Änderungen gibt ohnehin keine Richtung (1.6). Datenblatt Feld 7: Trainer und Besonderheit „nicht erhoben“.
- **Schritt 8, Teamnews-Seite:** „zum Tipp“, wenn die Länderquelle keine neue Änderung (7b, 7c) gegen den Tipp führt;
  „woandershin“, wenn sie eine führt (auch wenn sie den Tipp nicht dreht); „nicht eindeutig“ nur beim unklaren Status oben. Die
  Zahlen-Seite ist unverändert.
- **Ablauf:** eine Stufe – `werkzeuge/paket.py holen …` holt Spielseite und Tabelle, den Abgleich, Liste und Teamseite der
  Länderquelle und übergibt die dort mit Status geführten Spieler selbst an `datenblatt.py` (strukturierte Liste, kein Lesen aus
  Fließtext). Die übergebenen Namen stehen in der Ausgabe; der Bearbeiter liest sie gegen `teamnews.md`. 
- **Fällt die Länderquelle aus** oder liefert sie ein Team nicht (das Werkzeug meldet „UNVOLLSTÄNDIG“): erst den Teamnamen der
  Quelle versuchen (`--tn-heim`/`--tn-gast`); bleibt sie aus, gilt für diese Paarung der Weg **mit** Vorschau-Text
  (`--mit-vorschau`, zwei Stufen, Regeln wie in Ligen ohne Länderquelle) – im Abschnitt und im Chat vermerken.
- **Unterklassige Pokalgegner:** Spielklasse laut Sports-Mole-Spielseite oder FootyStats; sonst „nicht in der Quelle“ (vorsichtige
  Seite, Schritt 4b).
- **Kontrollen unverändert:** Stufe 1 (Claude) und der Prüfer rufen die Länderquelle selbst neu ab („letzter Blick“).
- **Im Chat** je Paarung „Teamnews: Länderquelle allein (<Quelle>, Stand …)“; bei Rückfall „mit Vorschau – Länderquelle
  ausgefallen“.
- **Messen:** Merkmal 19 („Vorschau-Text gelesen: nein / ja – Liga ohne Länderquelle / ja – Länderquelle ausgefallen“); Merkmal
  14 lautet hier „Länderquelle allein“, Merkmal 15 „entfällt (1.7)“. `werkzeuge/tippanalyse.py` zählt beide Wege getrennt.

## Sparplan 2 – Anlage, Kurzregeln, Sammelaufruf (seit 29.11.2026)

Vor dem Einbau geprüft gegen den Ablauf dieses Systems (Wunsch des Nutzers). Ergebnis: Kein Schritt des Entscheidungswegs, keine
Kontrollstufe und keine Tippregel ändert sich; angepasst wurden nur drei Formulierungen („wörtlich übernehmen“, „Zuerst lesen“ der
Bearbeiter, Antwortaufbau Punkt 1–2).

- **Anlage statt Abschreiben.** Je Paarung gibt es einen Anlagen-Ordner `tipps/sportsmole/anlagen/JJJJ-MM-TT/<Nr>/` mit
  `abgleich.md`, `teamnews-listen.md`, `datenblatt.md`, `teamnews.md` – erzeugt vom Sammelaufruf, mit Uhrzeit und Aufruf im Kopf,
  nie von Hand geändert. Der Abschnitt in der Tagesliste nennt den Ordner und enthält: Schritt 1–2 kurz, Datenblatt Felder 5–7
  (Teamnews nach Originalwort, Abweichungen, weitere Fakten), Lage, feste Sätze mit ihren Zahlen, Spielbild, Märkte, Tipp,
  Kennzeichnung, Merkmale, Kontrolldurchgang. **Anlage und Abschnitt zusammen sind der Eintrag der Tagesliste**; beide werden
  committet und gepusht. Der Sports-Mole-Text (`sm.txt`) liegt nur im Arbeitsordner und kommt nicht ins Repo.
- **Was gleich bleibt:** „Lage-Check, Spielbild, Märkte und Tipp verwenden nur Angaben aus dem Datenblatt“ – das Datenblatt ist
  jetzt Anlage plus Felder 5–7. Claude (Stufe 1) liest jeden Satz des Abschnitts gegen Anlage und Quelle; der Prüfer ruft die
  Werkzeuge selbst neu auf und vergleicht mit der Anlage (eine abweichende Anlage ist ein Befund), die Stichprobe von Hand bleibt.
- **Kurzregeln.** Die Bearbeiter lesen `REGELN-KURZ.md`, `FEHLERPROTOKOLL-KURZ.md`, `VORLAGE-ABSCHNITT.md`, `MUSTERFAELLE.md` –
  keine alten Tageslisten mehr. **Maßgeblich bleibt diese Datei.** Jede Änderung hier wird **im selben Zug** in den Kurzregeln
  nachgezogen; danach läuft `python3 -I werkzeuge/regelcheck.py` (gleiche Version in allen Begleitdateien, alle festen Begriffe in
  beiden Dateien, Kurzregeln nicht älter als die Regeldatei) – vor jedem Commit einer Regeländerung und vor dem ersten Schritt
  jeder Sitzung. Meldet ein Bearbeiter eine unklare oder abweichende Stelle, wird sie sofort behoben und ins Fehlerprotokoll
  eingetragen.
- **Sammelaufruf.** `werkzeuge/paket.py holen …` (Stufe 1: Sports Mole, Abgleich, Listen und Teamseiten der Länderquelle) und
  `werkzeuge/paket.py daten … --spieler-heim … --spieler-gast …` (Stufe 2: Datenblatt und Zweitquelle mit Namensabgleich).
  Dazwischen liest der Bearbeiter die Teamnews und übergibt die Spielernamen selbst – das Werkzeug liest keine Namen aus dem
  Text. Stufe 1 **bricht ab**, wenn das offene FootyStats-Spiel fehlt, die Vorschau nicht in der Übersicht steht oder Tag und
  Anstoß nicht übereinstimmen; Stufe 2 läuft nur nach Stufe 1 derselben Paarung. Alle Warnzeilen der Werkzeuge stehen gesammelt
  am Anfang der Ausgabe; **jede** wird im Abschnitt geklärt. Die Einzelwerkzeuge bleiben für Rückfragen und für den Prüfer.
- **Im Auftrag an den Bearbeiter** nennt Claude: Paarung, Anstoß, FS-Saison, FS-Namen, SM-Teilnamen, Liga-Slug, Nummer, Datei des
  Abschnitts, Anlagen-Ordner und Arbeitsordner (im Europapokal dazu die drei Saisons).
- **Messen:** Claude vermerkt je Schritt in der Tagesliste die Länge der Abschnitte und den Verbrauch der Bearbeiter (Token laut
  Rückmeldung), damit sichtbar bleibt, was der Sparplan bringt.

## Ablauf eines Auftrags

Der Nutzer schickt die Spiele **in Schritten zu je 5** (Oberste Priorität, Punkt 2), z. B. fünf Paarungen der
League One. Schickt er mehr als 5 Spiele auf einmal, fragt Claude, welche 5 zuerst. Dann:

0. Claude liest zuerst das **Fehlerprotokoll** (`FEHLERPROTOKOLL.md`) und achtet beim Schreiben auf
   jede Fehlerart (seit 1.3, Wunsch des Nutzers vom 21.11.2026).
1. Claude sucht die 5 Paarungen in der Sports-Mole-Vorschau-Übersicht
   (`werkzeuge/sm_spiel.py tag "<Liga>" [Wochentag]`, Anstoß in deutscher Zeit).
2. Claude gleicht mit dem FootyStats-Spielplan ab (Anstoß, match_id); Spiele ohne Sports-Mole-Vorschau werden
   als „nicht bewertet (keine Vorschau)“ aufgeführt. Claude sagt mit Uhrzeit, ob die 5 bis zum ersten Anstoß fertig werden.
3. Claude startet je Paarung **einen frischen Agenten** (`bearbeiter`, ohne Kopie des Chats) und nennt ihm im Auftrag Paarung,
   Anstoß, Saison, Namen, Liga-Slug, Nummer, Datei des Abschnitts, Anlagen-Ordner und Arbeitsordner. Der Agent liest die
   Kurzregeln (seit Sparplan 2), holt mit dem **Sammelaufruf** `werkzeuge/paket.py holen …` die vier Sports-Mole-Teile, den
   automatischen Abgleich und die Listen und Teamseiten der **Zweitquelle Teamnews**, liest die Teamnews nach dem Originalwort und
   holt mit `werkzeuge/paket.py daten … --spieler-heim … --spieler-gast …` das **Datenblatt** (`datenblatt.py`, seit 27.11.2026
   Pflicht; im Europapokal zusätzlich `--ep`, `--liga-heim`, `--liga-gast`) und die Zweitquelle mit Namensabgleich
   (`teamnews2.py`, seit Version 1.5). Die Einzelwerkzeuge (`sm_spiel.py`, `abgleich.py`, `datenblatt.py`, `teamnews2.py`,
   `fs_spiel.py`) bleiben für Rückfragen. Dann geht er den Entscheidungsweg unten durch – je Paarung genau ein Tipp. Aufbau des
   Abschnitts: `VORLAGE-ABSCHNITT.md`; Einstufungen (Kräfteverhältnis, Tor-Sätze, Kennzeichnung) nach den festen Sätzen und den
   Musterfällen in `MUSTERFAELLE.md` (seit 1.4.1).
4. Claude fügt die 5 Abschnitte der Agenten in die Tagesliste ein und liest jeden selbst gegen die Quellen (Stufe 1), danach prüft **ein** Prüfer alle 5 (Stufe 3) –
   bei **einer** von Claude benannten Paarung zählt er die Zahlen von Hand nach (Stichprobe, seit 1.4.1);
   Korrekturen werden eingearbeitet; bei einem Grenzfall mit „Spielen: ja“ folgt danach die kurze Grenzfall-Runde (ein neuer
   Prüfer); Grenzfälle mit „Spielen: nein“ bekommen keine zweite Runde (seit 27.11.2026).
   Erst **nach** der Kontrolle trägt Claude Merkmal 13 (Vorprüfung) und – seit 1.6 – Merkmal 16 (Ballbesitz-Duell,
   `werkzeuge/ballbesitz.py <season_id> "<FS-Heim>" "<FS-Gast>"`) ein, seit 1.7.1 auch Merkmal 20 (Quote,
   `werkzeuge/quote.py <match_id> "<Markt>"` – vor dem Anstoß); Bearbeiter und Prüfer bekommen nichts davon.
5. Alle Tipps kommen mit dem vollständigen Antwortaufbau in die Tagesliste; im Chat steht je Paarung,
   was unter „Alles im Chat“ festgelegt ist (Variante 1), mit dem Kontrollergebnis, handytauglich als Liste statt
   breiter Tabellen.

## Sorgfalt – keine Fehler, nichts vergessen (Pflicht, Wunsch des Nutzers vom 20.11.2026)

Vor jeder Antwort mit Tipps geht Claude diese Prüfliste **vollständig** durch (Punkt 12 gehört
zur Auswertung nach Abpfiff und wird dort erledigt) und schreibt am Ende
der Tagesliste eine Zeile „Prüfliste erledigt“ mit den gefundenen und korrigierten Fehlern.

**Vollständigkeit**

1. Alle Paarungen der genannten Liga an dem Tag erfasst – Sports-Mole-Übersicht **und**
   FootyStats-Spielplan verglichen; jedes Spiel ohne Vorschau steht als „nicht bewertet“ in der Liste.
2. Je Paarung alle vier Sports-Mole-Teile (Übersicht, Artikel, Spielseite, Tabelle und Torschützen)
   und die FootyStats-Zahlen abgerufen; fehlt ein Teil, wird das genannt.
3. Je Paarung genau ein Tipp aus den sechs erlaubten Märkten; alle sechs Märkte geprüft.

**Richtigkeit**

4. Vorschau gehört zu diesem Termin (Datum, Spieltag, Stand der Aktualisierung geprüft).
5. Anstoß in deutscher Zeit, mit FootyStats abgeglichen.
6. Jede Zahl und jedes Ergebnis im Spielbild gegen die Quelle geprüft (Wortlaut der Vorschau,
   Spielseite, Tabelle, FootyStats); Formleisten in der richtigen Richtung gelesen (Artikel: alt → neu,
   Spielseite: neu → alt).
   - **6a:** Bei jeder Serie, jedem Trend und jeder Bilanz steht, ob sie **Liga oder alle
     Wettbewerbe** meint (seit 1.3 zusätzlich: gesamt / daheim / auswärts und Team oder Spiel). FootyStats-Trends („seit X Spielen …“) zählen oft nur die Liga – vor
     Verwendung mit den Ergebnislisten beider Quellen nachzählen (ergänzt am 20.11.2026).
   - **6b (seit 1.3):** Datenblatt je Team vollständig angelegt; **jede Angabe darin einmal gegen den
     Wortlaut der Quelle gelesen** (Zahlen aus `werkzeuge/datenblatt.py` gelten als nachgezählt – seit 27.11.2026; Aussagen
     des SM-Artikels weiter gegen den Wortlaut); `abgleich.py` gelaufen, jede „ABWEICHUNG“ geklärt und vermerkt;
     im Spielbild, in den Märkten und im Tipp steht nichts, was nicht im Datenblatt steht.
7. Jeder Ausfall, jede Sperre, jeder Rückkehrer dem **richtigen Team** zugeordnet – mit Status nach
   dem **Originalwort** der Vorschau (fehlt / fraglich / gesperrt / zurück, siehe Schritt 3).
   - **7a:** Lage-Check für **beide** Teams mit allen fünf Fragen gemacht (worum es geht,
     Dringlichkeit, Serien mit Datum des letzten Siegs und Tors, Schwächung, Besonderheit). **Seit 1.6:** Serien,
     Dringlichkeit, Trainerwechsel, Belastung und Besonderheit sind nirgends als Grund oder Gegenangabe verwendet – sie stehen
     mit dem Zusatz „keine Richtung (1.6)“ da (Schritt 4).
   - **7b (seit 22.11.2026):** Kein Ausfall ohne belegte Position ist als Grund oder Gegenangabe für
     mehr/weniger Tore oder Sieg/Niederlage verwendet; sonst steht „Position nicht in der Quelle –
     keine Richtung“.
   - **7c (seit 26.11.2026):** Als Rang-1-Grund oder -Gegenangabe nur Spieler, die neu fehlen (spielten im letzten
     Pflichtspiel laut FS-Aufstellung – Startelf oder eingewechselt; **ungenutzt auf der Bank zählt nicht als gespielt**,
     Klarstellung 1.7.1) oder sicher zurück sind (fehlten im letzten Spiel, Quelle sagt klar „spielt“);
     sonst im Datenblatt „nicht neu – keine Richtung“ (Schritt 5).
   - **7e (seit 1.5):** Zweitquelle Teamnews abgerufen (`teamnews2.py`); jeder Spieler im Datenblatt mit „bestätigt“ oder „nicht
     bestätigt – nur …“; als Rang-1-Grund oder -Gegenangabe nur bestätigte Angaben (wo es eine Länderquelle gibt); eine nicht
     bestätigte Angabe gegen den Tipp → „geteilt“, „Spielen: nein“ (Schritt 8); Ausfall der Quelle offen genannt.
   - **7d (seit 1.4):** Kräfteverhältnis (Schritt 4b) gemacht – Tabellenabstand, Gegnerstärke der letzten 6 je Team,
     Einstufung mit Begründung; die Ausschlussregeln bei „klarer Favorit“ beachtet. **Seit 1.4.1:** die vier Bausteine und der
     Spielort je mit dem festen Satz „zeigt zu: Heim / Gast / keinem – weil …“; „klarer Favorit“ nur, wenn alle vier Bausteine zum
     selben Team zeigen und der Spielort nicht zum anderen; Spiele gegen unterklassige Pokalgegner bei den 3+-Tore-Regeln nicht
     mitgezählt (Schritt 4b). **Seit 1.6:** in nationalen Ligen die Bausteine (a) Tabelle, (b) xG-Differenz der Saison,
     (c) Tordifferenz der Saison, (d) Gegnerstärke; im Europapokal wie in 1.5.
   - **7f (seit 1.6, nationale Ligen):** Die drei festen Sätze für die Tor-Märkte stehen da (Schritt 5), ihre Zahlen wörtlich aus
     dem Block „Saisonstärke und Chancen“ des Werkzeugs; kein Tor-Tipp ruht auf einer Tor-Serie oder einem Tor-Profil (Schritt 6);
     feste Unter-2,5-Gegenangabe und Favoriten-Bedingung für Über 2,5 sind geprüft – beide an den **letzten 6 aller
     Wettbewerbe** (Klarstellung 1.7.1).
8. Gegenseitiger Abgleich gemacht (letzte Ergebnisse, Tabellenplatz);
   Abweichungen vermerkt, nur übereinstimmende Angaben als Grund verwendet.
   - **8a:** Kennzeichnung „beide einig“ oder „geteilt“ gesetzt und bei „geteilt“ begründet – seit 1.4.1 mit den zwei festen
     Sätzen (Teamnews-Seite / Zahlen-Seite „zeigt: zum Tipp / woandershin / nicht eindeutig – weil …“); „beide einig“ nur, wenn
     beide „zum Tipp“ lauten (Schritt 8). **Seit 1.6:** Teamnews-Seite „zum Tipp“, wenn keine bestätigte neue Änderung und keine
     nicht bestätigte Angabe gegen den Tipp spricht (ein eigener Rang-1-Grund ist nicht nötig); Zahlen-Seite nach Rang 2.
   - **8b (seit 1.4):** „Spielen: ja“ nur bei „beide einig“, sonst „Spielen: nein – nur Beobachtung“ (Tagesliste und Chat).
     **Seit 1.7.3** (1.7.2: nur Ja): Lautet der Tipp „Beide treffen – Ja“ oder „Beide treffen – Nein“, steht auch bei „beide
     einig“ „Spielen: nein – nur Beobachtung (Beide treffen – Ja)“ bzw. „Spielen: nein – nur Beobachtung (Beide treffen – Nein)“;
     der Tipp selbst wurde deshalb nicht auf einen anderen Markt gelegt.
9. Tipp ist der sicherste der sechs Märkte (seit 1.4: unter den nach Schritt 4b erlaubten Märkten; Vorrang Sieg-Markt nach Schritt 7 geht vor) (gegen ihn spricht am wenigsten; bei den anderen
   Märkten kurz gesagt, warum mehr dagegen spricht). Tipp passt zur Begründung: Die genannten Gründe tragen genau diesen Markt; **alle**
   Angaben aus Rang 1–2, die gegen den Tipp sprechen, sind genannt (bestätigte neue Änderungen bei beiden Teams,
   Saison- und Chancen-Werte; seit 1.6 sind Serien, Trainerwechsel, Belastung und Dringlichkeit keine Gegenangaben mehr – sie
   stehen im Lage-Check); Richtung aus Rang 1–2, Rang 3 dreht sie
   nicht um. **Bei jeder Rang-1–2-Gegenangabe steht „dreht den Tipp: ja/nein, weil …“; bei „ja“
   ist der Markt neu gewählt** (seit 21.11.2026). **Seit 1.4:** Vorrang Sieg-Markt geprüft (Schritt 7), bei „klarer Favorit“
   kein Beide treffen – Ja und Über 2,5 nur mit der Favoriten-Bedingung (Schritt 4b).
10. Keine Quoten, kein Rechenmodell (weder Sports-Mole-Datenanalyse noch FootyStats-Vorab-Werte),
    **keine Direktvergleiche (H2H)**, keine Schwellen, keine Punkte, **kein „We say“** verwendet –
    auch nicht nebenbei in Datenblatt, Spielbild oder Gegenangaben. **Seit 1.7.1:** Die Quote für Merkmal 20 hat Claude erst
    **nach** Stufe 1 und Stufe 3 abgerufen; sie steht nur in der Merkmale-Zeile – nicht im Auftrag an Bearbeiter oder Prüfer,
    nicht in Gründen oder Gegenangaben, nicht im Chat bei den Tipps.

**Abschluss**

11. Tagesliste vollständig (alle Spalten, Gründe je Paarung, **Merkmale-Zeile je Tipp** – seit 25.11.2026; seit 1.4.1 mit den
    Punkten 1–12, also auch „Tabellenhöher“ und Schattentipp; seit 1.5 mit den Punkten 14 „Zweitquelle“ und 15 „ohne Zweitquelle“; Punkt 13 „Vorprüfung“ von Claude nach der Kontrolle
    ergänzt; seit 1.7.1 ebenso Punkt 20 „Quote“ – `werkzeuge/quote.py`, vor dem Anstoß), committet und auf den Arbeitsbranch
    **und** `forebet-system` gepusht.
12. **Nur bei der Auswertung:** nach Abpfiff alle Ergebnisse aus FootyStats eingetragen und ausgewertet – kein Spiel vergessen.
    Je Spiel auch Platzverweise aus FootyStats (`card_details`: Team, Minute, Spielstand) vermerken und
    gesondert mitzählen (Wunsch des Nutzers vom 24.11.2026) – nur zur Beobachtung, die Wertung bleibt.
13. Verbindlichkeit eingehalten: jeder Punkt des Systems für jede Paarung erfüllt, nichts
    umgangen; was nicht erledigt werden konnte, ist offen genannt (ergänzt am 21.11.2026).
14. **Fehlerprotokoll:** vor der Analyse gelesen (Claude und Prüfer die Vollfassung, Bearbeiter `FEHLERPROTOKOLL-KURZ.md`); jede Fehlerart gezielt geprüft; jeder in
    dieser Runde gefundene Fehler dort eingetragen (seit 1.3).
15. **Stichprobe von Hand (seit 1.4.1):** Im Auftrag an den Prüfer ist eine Paarung des Schritts als Stichprobe benannt (bevorzugt
    eine mit „Spielen: ja“, sonst wechselnd); ihr Ergebnis steht im Kontrollergebnis.

**Drei Kontrollstufen** (keine Garantie möglich, darum mehrfach geprüft):

- **Stufe 1 – Kontrolldurchgang (automatisch):** Nach der Analyse und vor der Antwort liest Claude **selbst**
  (nicht der Agent) jede Aussage der Tagesliste noch einmal gegen die Quelle (Vorschau, Spielseite, Tabelle,
  FootyStats; seit 27.11.2026 die Zahlen durch einen eigenen Lauf von `werkzeuge/datenblatt.py` und den Vergleich mit dem
  Datenblatt der Tagesliste) und geht die Prüfliste und jede Fehlerart des Fehlerprotokolls durch. Erst danach gehen die Tipps an den Nutzer.
- **Stufe 2 – Prüffrage des Nutzers:** Schreibt der Nutzer **„Kontrolle“**, prüft Claude alles
  von vorn: Quellen neu abrufen, jede Zahl, jedes Ergebnis, jede Zuordnung, jeden Tipp gegen die
  Gründe, jede Fehlerart des Fehlerprotokolls, den Entscheidungsweg Schritt 1–8 und bei jeder
  Paarung die Gegenangaben-Prüfung („dreht den Tipp: ja/nein, weil …“). Wird eine neue Gegenangabe
  aus Rang 1–2 gefunden, wird der Tipp **immer neu abgewogen** (vor Anpfiff; angeglichen an Stufe 3
  am 21.11.2026). Antwort: „keine Fehler gefunden“ oder jeder Fehler mit Korrektur; in der Tagesliste wird
  „Kontrolle (Uhrzeit): …“ vermerkt.
- **Stufe 3 – unabhängige Kontrolle (seit 20.11.2026; seit 21.11.2026 automatisch, Wunsch des
  Nutzers):** Nach jeder Analyse – je 5er-Schritt, nach Prüfliste und Kontrolldurchgang – startet Claude
  **von selbst, ohne Aufforderung**, einen zweiten, unabhängigen Prüfer. Der Prüfer ist der Projekt-Agent
  `pruefer` (`.claude/agents/pruefer.md`, fester Prüfauftrag); weitere 5er-Schritte gehen per
  Weiterführung an denselben Prüfer, geht das nicht (z. B. im neuen Chat oder nach einem Neustart), startet ein neuer
  (Wunsch des Nutzers vom 24.11.2026, angeglichen am 27.11.2026). Nie mehrere Prüfer gleichzeitig. **Zweite, kurze Runde für Grenzfälle** (eingeführt am 24.11.2026, Wunsch des
  Nutzers; seit 27.11.2026 nur für „Spielen: ja“): Nach den Korrekturen der ersten Runde prüft ein **neuer** Prüfer (Agent
  `pruefer`) nur die Paarungen mit „Spielen: ja“, die in Schritt 7 als **Grenzfall** vermerkt sind (zwei Märkte fast gleich stark), und dort nur die Tipp-Gründe,
  die Rang-1–2-Gegenangaben und den sichersten Markt. Gibt es in einem Schritt keinen Grenzfall mit „Spielen: ja“, entfällt sie.
  Ihr Ergebnis steht mit im Kontrollergebnis. Sie verbessert die Herleitung, nicht den Spielausgang. Erst nach seinem Bericht
  und den Korrekturen gehen die 5 Tipps des Schritts an den Nutzer, im Chat zusammen mit dem
  Kontrollergebnis (gefundene Fehler, Korrekturen, geänderte Tipps – oder „keine Fehler gefunden“).
  Schreibt der Nutzer zusätzlich **„unabhängige Kontrolle“**, folgt eine weitere Runde. Reicht die
  Zeit bis zum ersten Anstoß dafür nicht, sagt Claude das vorher offen. Je Spieltag wird vermerkt, was die
  Kontrolle gefunden hat (Erprobung von 1.3: findet sie über mehrere Spieltage nichts, was einen
  Tipp betrifft, kann der Nutzer entscheiden, sie seltener zu verlangen). Der Prüfer ist eine eigene Claude-Instanz, die
  die Analyse aus dem Gespräch nicht kennt. Er liest Regeln, Fehlerprotokoll und Tagesliste, ruft alle Quellen selbst neu
  ab (Sports Mole, FootyStats; die Zahlen gleicht er seit 27.11.2026 mit einem eigenen Lauf von `werkzeuge/datenblatt.py` ab, statt
  sie von Hand nachzuzählen – sein Schwerpunkt sind Teamnews-Wortlaut, Regel 7b/7c, Gegenangaben, Kräfteverhältnis und Abwägung;
  **Stichprobe von Hand, seit 1.4.1:** bei **einer** von Claude benannten Paarung je Schritt – bevorzugt eine mit „Spielen: ja“, sonst
  wechselnd – zählt der Prüfer die Zahlen des Datenblatts selbst aus den Rohdaten nach (FS-`league-matches`, SM-Spielseite), ohne das
  Werkzeug, damit ein Fehler des Werkzeugs nicht an Bearbeiter, Claude und Prüfer zugleich vorbeigeht; weicht etwas ab, ist das ein
  Werkzeugfehler: ins Fehlerprotokoll (M), dem Nutzer melden, alle 5 Paarungen des Schritts von Hand nachzählen;
  **seit Version 1.5** ruft der Prüfer bei jeder Paarung auch die Zweitquelle Teamnews selbst neu ab (`teamnews2.py`) und prüft
  „bestätigt / nicht bestätigt“ je Spieler, Regel 7e und die Folge für „Spielen: ja/nein“) und prüft Vollständigkeit, Anstoß, jede Aussage mit Teamzuordnung,
  den FootyStats-Abgleich und ob jeder Tipp regelkonform aus den Gründen folgt – **und ob der
  Entscheidungsweg je Paarung vollständig und in der vorgeschriebenen Reihenfolge eingehalten ist**
  (Schritt 1–8, Datenblatt je Team gegen die Quellen, Lage-Check mit fünf Fragen für beide Teams, Spielbild je Team mit „trifft es?
  kassiert es? gewinnt es?“, alle sechs Märkte mit Grund, Tipp, Kennzeichnung; ergänzt am 21.11.2026). Er ändert nichts;
  Claude trägt jeden gefundenen Fehler korrigiert ein und vermerkt in der Tagesliste
  „Unabhängige Kontrolle (Uhrzeit): …“. Ein Tipp wird neu bestimmt, wenn ein Fehler einen
  Tipp-Grund betrifft **oder eine neue Gegenangabe aus Rang 1–2 gefunden wird** – dann wird der
  Tipp **immer neu abgewogen** („dreht den Tipp: ja/nein, weil …“), solange das Spiel noch nicht
  angepfiffen ist (seit 21.11.2026). Der Prüfer prüft bei jeder Paarung gesondert, ob eine
  Rang-1–2-Gegenangabe den Tipp dreht.

Findet Claude später einen Fehler, wird er sofort offen benannt und in der Tagesliste mit Uhrzeit
korrigiert (vor Anpfiff: Tipp darf neu bestimmt werden, bei einer neuen Rang-1–2-Gegenangabe wird
er immer neu abgewogen; nach Anpfiff: Tipp bleibt, Fehler wird
vermerkt).

## Grundsätze

1. **Keine Quoten.** Quoten (auch der Quotenbereich der Sports-Mole-Spielseite), Buchmacher und
   Vorteil/fair werden weder abgerufen noch genannt noch als Begründung verwendet.
   **Einzige Ausnahme (seit 1.7.1, Wunsch des Nutzers vom 30.11.2026): Merkmal 20 „Quote“ – nur zum Messen.** Claude ruft die
   Quote des fertigen Tipps mit `werkzeuge/quote.py` aus FootyStats ab – erst **nach** Stufe 1 und Stufe 3, wenn Tipp,
   Kennzeichnung und „Spielen“ feststehen – und trägt sie in die Merkmale-Zeile ein. Sie ändert nichts mehr: kein Tipp, keine
   Kennzeichnung, kein „Spielen: ja/nein“ wird ihretwegen angefasst. Bearbeiter und Prüfer bekommen sie nicht und rufen das
   Werkzeug nicht auf (kein Anker); im Chat steht sie bei den Tipps nicht, sondern erst in der Auswertung (Gewinn/Verlust je
   Einsatz). Für alles andere gilt der Grundsatz unverändert – auch die Vorprüfung bleibt ohne Quoten.
2. **Grundbasis ist Sports Mole** (seit Version 1.7 in Ligen mit Länderquelle ohne Teil 2, den Vorschau-Artikel – Abschnitt
   „Ohne Vorschau-Text“) – vier Teile, je Paarung von Claude selbst abgerufen
   (`werkzeuge/sm_spiel.py`):
   1. **Vorschau-Übersicht** (`sportsmole.co.uk/football/preview/`): Paarung finden.
   2. **Vorschau-Artikel:** Ausgangslage, Formleisten (Liga und alle Wettbewerbe), Teamnews
      (Ausfälle, Sperren, Rückkehrer, Wackelkandidaten), mögliche Aufstellungen, Stand. Der Absatz
      „We say“ wird nicht verwendet (seit 1.3; `sm_spiel.py` gibt ihn nicht mehr aus).
   3. **Spielseite „Match Guide“:** Formleisten, letztes Spiel, Tore und Top-Torschütze je Team,
      letzte 6 Ergebnisse je Team mit Spielstand. **Direktvergleiche und die Datenanalyse
      (Wahrscheinlichkeiten des Sports-Mole-Rechenmodells) werden nicht verwendet** – weder als
      Grund noch zum Vergleich.
   4. **Tabelle und Torschützenliste** der Liga.
3. **FootyStats entscheidet mit** (`werkzeuge/fs_spiel.py`) – die harten Zahlen: letzte 6 Spiele
   aller Wettbewerbe und letzte 6 Ligaspiele; Bilanz des Heimteams daheim und des Gastteams
   auswärts; Tore, Punkte pro Spiel, xG der bisherigen Spiele; Anteile über 2,5, beide treffen,
   zu null, ohne Tor; Trends (Serien). **Nicht verwendet** werden die Vorab-Werte
   (Vorab-xG, Torpotenzial) – das sind Modellwerte. **Seit 1.6** stehen vorn: Punkte, Tordifferenz, xG-Differenz, xG und
   Schüsse aufs Tor je Spiel der Saison – gesamt und am Spielort –, je mit dem Platz unter den Teams der Liga (gezählte Werte
   ausgetragener Spiele aus `datenblatt.py`, keine Vorab-Werte, kein Rechenmodell). Außerdem: Spielplan (Vollständigkeit),
   Anstoß, match_id und nach Abpfiff die Ergebnisse für die Auswertung.
4. **Gegenseitige Kontrolle:** Wo beide dieselben Daten haben (Ergebnisse, Tabelle), müssen sie
   übereinstimmen – seit 1.3 automatisch geprüft mit `werkzeuge/abgleich.py` (Tabellenplatz,
   Ligaspiele mit Heim/Auswärts und Spielstand, S-U-N und Tore der letzten 6 aller Wettbewerbe). Abweichungen werden vermerkt; als Grund wird nur
   verwendet, was beide gleich zeigen.
5. **Nur Spiele mit Sports-Mole-Vorschau** werden bewertet. Die Vorschau muss zu diesem Termin
   gehören (Datum, Spieltag); eine veraltete Vorschau (z. B. zu einem verlegten Termin) zählt nicht.
6. **Teamnews aus zwei Quellen** (seit Version 1.5; seit Version 1.7 gilt das nur noch in Ligen **ohne** Länderquelle und beim
   Rückfall – in Ligen mit Länderquelle entscheidet sie allein, Abschnitt „Ohne Vorschau-Text“): Wo es eine Länderquelle gibt (Abschnitt „Zweitquelle Teamnews“), müssen
   Sports Mole und die Länderquelle einen Ausfall, eine Sperre oder einen fraglichen Spieler beide führen, damit er als Grund
   oder Gegenangabe zählt (Regel 7e) – so wie bei den Zahlen nur zählt, was Sports Mole und FootyStats gleich zeigen.

## Rangfolge

| Rang | Information | Quelle |
|---|---|---|
| 1 | **Teamnews:** bestätigte neue Änderungen – Ausfälle, Sperren, fragliche Spieler, sichere Rückkehrer (Regeln 7b, 7c, 7e). Seit 1.6 wirkt Rang 1 als **Einwand** (Gegenangabe), ein eigener Rang-1-Grund für den Tipp ist nicht nötig. Der **Lage-Check** (Schritt 4: worum es geht, Dringlichkeit, Serien, Trainerwechsel, Belastung, Besonderheit) wird weiter erhoben und genannt, gibt aber **allein keine Richtung** | Sports Mole (Artikel, Tabelle) + Länderquelle für Teamnews (seit 1.5) + Ergebnislisten beider Quellen |
| 2 | **Saisonstärke und Chancen** (Liga, Saison; seit 1.6): Punkte, Tordifferenz und xG-Differenz je Spiel; xG und Schüsse aufs Tor für und gegen – gesamt und am Spielort; Bilanz daheim bzw. auswärts; dazu die Gegnerstärke der letzten 6 (Schritt 4b) | FootyStats (`datenblatt.py`) + Sports Mole (Tabelle) |
| 3 | **Form und Tor-Profile** (bis 1.5 Rang 2): letzte 6 aller Wettbewerbe und letzte 6 Ligaspiele mit Ergebnissen, Serien (trifft seit …, ohne Tor seit …, zu null), Anteile über 2,5 / beide treffen / zu null / ohne Tor; Torschützen | FootyStats + Sports Mole (Formleisten, Spielseite, Torschützen) |
| – | „We say“ | **nicht verwendet** (seit Version 1.3, Wunsch des Nutzers vom 21.11.2026) – weder als Grund noch zum Vergleich |
| – | Sports-Mole-Datenanalyse, FootyStats-Vorab-Werte | nicht verwendet (Rechenmodelle) |
| – | **Direktvergleiche (H2H)** – Bilanz, Ergebnisse, Ø Tore, Serien gegen diesen Gegner | **nicht verwendet** (Wunsch des Nutzers vom 20.11.2026) – weder als Grund noch als Gegenangabe |

**Seit 1.6 (nationale Ligen):** Was sich über viele Spiele zeigt, geht vor dem, was sich über wenige zeigt. An rund 15.000 Spielen
sagten die letzten 3 weniger als die letzten 6, diese weniger als 10, 15 und die ganze Saison; Serien, Dringlichkeit,
Trainerwechsel und Belastung sagten über die Saisonzahlen hinaus nichts. **Im Europapokal** gilt die Zahlenseite wie in 1.5
(Abschnitt unten).

Hinweis: Im Artikel stehen die Formleisten vom ältesten zum neuesten Spiel, auf der Spielseite
vom neuesten zum ältesten (letztes Spiel zuerst).

### Europapokal (Champions League, Europa League, Conference League) – Wunsch des Nutzers vom 24.11.2026

- **„Liga“** meint den Wettbewerb des Spiels (Ligaphase des Europapokals); daneben stehen die **Heimliga**
  (eigene FS-Saison) und die **letzten 6 aller Wettbewerbe**.
- **Zahlenseite wie in Version 1.5 – auch seit 1.6:** Die neue Rangfolge, die neuen 4b-Bausteine (xG-Differenz, Tordifferenz), die
  drei Tor-Sätze aus Schritt 5 und die Regel „Tor-Serien und Tor-Profile sind kein Grund“ (Schritt 6) gelten im Europapokal
  **nicht** – ihre Belege stammen aus zwölf nationalen Ligen, die Ligaphase hat zu wenige Spiele, und Saisonwerte verschiedener
  Ligen lassen sich nicht vergleichen. Dort bleibt es bei den zwei folgenden Punkten, bei den 4b-Bausteinen (b) letzte 6 alle Wb.
  und (c) letzte 6 Liga und bei der Zahlen-Seite nach 1.5 (kein Rang-2-Block gegen den Tipp). Der Werkzeug-Block „Saisonstärke und
  Chancen“ (Ligaphase, Heimliga je Team) steht im Datenblatt und zählt dort als Rang 3.
  **Aus 1.6 gelten auch im Europapokal:** Schritt 4 (Serien, Dringlichkeit, Trainerwechsel, Belastung, Besonderheit geben allein
  keine Richtung), die Teamnews-Seite nach Weg B (Schritt 8), der Vorrang Sieg-Markt in der neuen Fassung (Schritt 7), die
  Teamseiten der Zweitquelle und die Merkmale 17–18 (Merkmal 16 dort „nicht erhoben“).
- **Rang 2** = letzte 6 aller Wettbewerbe **+** alle Europapokal-Spiele der Ligaphase (auch Heim- und
  Auswärtswerte darin) **+** letzte 6 der Heimliga – im Datenblatt (Feld 4) **immer alle drei Blöcke** je Team.
- **Rang 3** = Saisonwerte der Heimliga am Spielort (daheim/auswärts).
- **Tabelle:** Ist die SM-Tabelle der Ligaphase nicht abrufbar, wird sie aus allen FS-Spielen der Ligaphase
  berechnet (Punkte, dann Tordifferenz, dann Tore; Hinweis, dass die UEFA-Reihenfolge abweichen kann).
  Grenzen: Platz 1–8 Achtelfinale, 9–24 Play-offs, ab 25 ausgeschieden; dazu der Heimliga-Platz.
- **Spielertore im Europapokal** nur aus der Ligaphase (FS-Zahlen enthalten die Qualifikation – kennzeichnen).
- Alle übrigen Regeln (Datenblatt, Lage-Check, Kräfteverhältnis 4b, Gegenangaben-Prüfung, 7b, Kennzeichnung, Spielen) gelten
  unverändert. **Datenblatt-Werkzeug im Europapokal:** `datenblatt.py <Europapokal-Saison> … --sm …` liefert die Ligaphase
  (Tabelle und Spiele ab 01.09., ohne Qualifikation) und die letzten 6 aller Wb.; den Block „letzte 6 der Heimliga“ liefert
  `kontext.py <team_id> <Heimliga-Saison>` je Team. 4b im Europapokal: Tabelle = Ligaphase **und** Heimliga-Platz.

## Entscheidungsweg je Paarung (immer in dieser Reihenfolge)

1. **Abrufen und prüfen:** Artikel (seit 1.7 nicht in Ligen mit Länderquelle), Spielseite, Tabelle und Torschützenliste holen; prüfen, dass die Vorschau zu diesem
   Termin gehört und wann sie zuletzt aktualisiert wurde.
2. **FootyStats holen und gegenseitig abgleichen:** Anstoß, letzte Ergebnisse, Tabellenplatz –
   mit `werkzeuge/abgleich.py` (seit 1.3); jede „ABWEICHUNG“ von Hand klären und vermerken; als
   Grund wird nur verwendet, was beide gleich zeigen (Grundsatz 4).
3. **Datenblatt je Team** (seit 1.3, Pflicht; Wunsch des Nutzers vom 21.11.2026: „Vorschau und
   Daten müssen richtig gelesen werden“). Vor jeder Bewertung werden die Fakten je Team in eine
   feste Form übertragen – **nur Fakten mit Quelle, noch keine Bewertung:**
   1. **Tabelle:** Platz, Punkte, Spiele; Abstand nach oben und unten, zum ersten Abstiegs- bzw.
      Relegationsplatz (aus `abgleich.py`, SM-Tabelle).
   2. **Letzte Spiele:** Sports-Mole-Formdaten, neuestes zuerst, je Spiel Wettbewerb und S/U/N
      (aus `sm_spiel.py`); FootyStats letzte 6 Ligaspiele mit Datum.
   3. **Letzter Sieg, letztes Tor:** Datum, Gegner, Ergebnis, Wettbewerb – mit Quelle.
   4. **Zahlen mit Bezug:** jede Zahl mit (a) Liga oder alle Wettbewerbe, (b) gesamt, daheim oder
      auswärts, (c) **Team oder Spiel** – z. B. „Rayo trifft daheim in 80 % seiner Spiele (Team)“
      ist etwas anderes als „in Rayo-Heimspielen treffen beide in 60 % (Spiel)“.
      **Seit 1.6 (nationale Ligen)** steht hier zuerst der Block **„Saisonstärke und Chancen“** des Werkzeugs (Rang 2): Punkte,
      Tordifferenz, xG-Differenz, xG und Schüsse aufs Tor je Spiel – gesamt und am Spielort –, je mit dem Platz unter den Teams
      der Liga, dazu der Liga-Schnitt und die „Paarung für die Tor-Märkte“; danach die Blöcke der letzten 6 (Rang 3).
      **Europapokal:** je Team immer alle drei Rang-2-Blöcke – letzte 6 aller Wb., alle Europapokal-Spiele,
      letzte 6 der Heimliga (Abschnitt „Europapokal“ unter „Rangfolge“).
   5. **Teamnews nach dem Originalwort** der Vorschau, getrennt in vier Listen, je Spieler mit dem
      englischen Wortlaut in Klammern:
      - **fehlt:** „ruled out“, „out“, „sidelined“ (auch „on the sidelines“ – ergänzt am 29.11.2026 als Schreibvariante),
        „will miss“, „injured“, „on the injury list“, „has not played since …“ (die letzten beiden ergänzt am 29.11.2026 auf
        Wunsch des Nutzers), „confirmed absentees“ (auch „confirmed absentee“), „is unavailable“ (auch „are unavailable“,
        „remains unavailable“ – beide ergänzt am 30.11.2026 auf Wunsch des Nutzers, Version 1.7.1; alle ohne Einschränkung –
        mit „expected to“, „likely“ davor: unklar)
      - **fraglich:** „doubt“, „doubtful“, „fitness test“, „touch and go“, „concern“, „assessed“,
        „could miss“, „uncertain“, „questionable“ (ergänzt am 30.11.2026, Version 1.7.1)
      - **gesperrt:** „suspended“, „banned“, „serving a ban“
      - **zurück:** „back“, „returns“, „available again“, „back in training“
      Passt kein Wort eindeutig: „unklar (Wortlaut: …)“ – nie zu „fehlt“ verschärfen.
      **Position je Ausfall** (seit 22.11.2026, Wunsch des Nutzers): Die Position steht nur dabei, wenn
      sie in der Quelle steht – SM-Artikel (z. B. „defensive duo“, „striker“), mögliche Startelf der
      SM-Vorschau oder FootyStats-Spielerdaten (`fs.sh league-players season_id=…`). Sonst:
      „Position nicht in der Quelle“. **Neu oder nicht** (seit 26.11.2026, Regel 7c): je Ausfall/Rückkehrer der Einsatz im
      letzten Pflichtspiel laut FS-Aufstellung (Startelf / eingewechselt / Bank / nicht im Kader) und „neu“ oder „nicht neu –
      keine Richtung“. **Zweitquelle** (seit Version 1.5, Regel 7e): je Spieler „bestätigt (<Länderquelle>: Statuswort im Original,
      seit wann; seit 1.6 mit Fundstelle Liste / Teamseite / Meldung)“ oder „nicht bestätigt – nur Sports Mole“; Spieler, die nur die Länderquelle nennt, stehen in einer eigenen Liste
      „nur <Länderquelle>“ mit Statuswort, „seit wann“, Position und Einsatz im letzten Pflichtspiel. Gibt es für die Liga keine
      Länderquelle oder fiel sie aus: „Zweitquelle nicht verfügbar – nur Sports Mole“.
   6. **Abweichungen** aus dem Abgleich (Schritt 2).
   7. **Weitere Fakten für den Lage-Check** (seit 21.11.2026): **Trainer** (seit wann, wie viele
      Spiele – steht die Zahl nicht in der Quelle: „nicht in der Quelle“), **Spiele kurz davor und
      danach** mit Datum und Wettbewerb (Belastung – nur mit Datum, sonst keine Belastung),
      **Besonderheit** (Derby, Kellerduell, Spitzenspiel, letztes Spiel vor einer Pause) – je mit Quelle.
   **Datenblatt-Werkzeug** (Pflicht seit 27.11.2026): Die Zahlen der Felder 1–4 (seit 1.6 mit dem Block „Saisonstärke und
   Chancen“), die Gegnerstärke für Schritt 4b, die Startelf des
   letzten Ligaspiels und die Regel-7c-Prüfung der Teamnews-Spieler kommen aus `werkzeuge/datenblatt.py` und werden **wörtlich
   übernommen** (nicht neu gezählt). **Seit Sparplan 2 (29.11.2026):** Die Ausgabe des Werkzeugs wird nicht mehr in den Abschnitt
   abgeschrieben – sie liegt als **Anlage** `datenblatt.md` neben der Tagesliste und ist dort das Datenblatt (Felder 1–4, 4b,
   Saisonstärke und Chancen, 7c-Hinweise). „Wörtlich übernommen“ heißt seitdem: Jede Zahl, auf die sich ein Satz des Abschnitts
   stützt, steht in diesem Satz genau so wie in der Anlage. Der Agent ergänzt den Teamnews-Status nach Originalwort (Feld 5), was das Werkzeug nicht
   kann (Aufstellungen nationaler Pokalspiele, Spieler ohne FS-Eintrag), und klärt jede gemeldete Abweichung. **Seit 1.4.1:** Das
   Werkzeug prüft Regel 7c am **letzten Pflichtspiel, das FS führt** (Liga und Europapokal; im Europapokal mit `--liga-heim`/
   `--liga-gast` auch die Heimliga) und warnt, wenn das neueste Spiel der SM-Formdaten ein nationales Pokalspiel war (dann 7c laut
   SM-Artikel prüfen). Es gleicht SM ↔ FS **in beide Richtungen** ab: Ein FS-Spiel, das in den SM-Formdaten fehlt, wird als
   Abweichung gemeldet und in den Block „letzte 6 alle Wb.“ aufgenommen. Jede Zeile „Abweichungen“ und „Hinweise zur Zuordnung“
   wird geklärt und vermerkt.
   **Wirkung:** Lage-Check, Spielbild, Märkte und Tipp (Schritt 4–8) verwenden **nur Angaben aus dem
   Datenblatt**; fehlt eine Angabe, wird sie zuerst mit Quelle ins Datenblatt eingetragen. Jede
   Angabe im Datenblatt wird einmal gegen den Wortlaut der Quelle gelesen (Prüfliste 6b). „We say“
   und Direktvergleiche kommen nie ins Datenblatt.
4. **Lage-Check je Team** (Pflicht, nur Fakten, keine Vermutungen) – fünf Fragen:
   1. **Worum geht es?** Titel, Europa, Aufstieg, Abstieg oder nichts mehr – Platz und
      Punkteabstand nach oben und unten (Tabelle, Artikel).
   2. **Wie dringend sind die Punkte?** z. B. „3 Punkte hinter dem rettenden Platz“, „kann die
      Führung ausbauen“, „Mittelfeld ohne Druck“.
   3. **Serien:** letzter Sieg (Datum, wie viele Spiele her), letztes Tor, Spiele ohne Sieg / ohne
      Tor / ohne Gegentor / ohne Niederlage – aus den Ergebnislisten nachgezählt, mit Angabe Liga
      oder alle Wettbewerbe.
   4. **Schwächung:** wer genau fehlt (Torjäger, Stammtorwart, Abwehrkette, Kapitän), Sperren,
      Trainerwechsel (neuer Trainer – wie viele Spiele?), Belastung (Europapokal/Pokal unter der
      Woche, Reise).
   5. **Besonderheit:** Derby, Kellerduell, Spitzenspiel, letztes Spiel vor einer Pause u. Ä.
   **Wirkung (seit 1.6):** Der Lage-Check bleibt Pflicht – er beschreibt das Spiel und steht in der Tagesliste. Eine **Richtung**
   gibt aus Rang 1 aber nur noch eine **bestätigte neue Änderung** bei den Spielern (Frage 4: Ausfall, Sperre, fraglicher
   Spieler, sichere Rückkehr – Regeln 7b, 7c, 7e, Schritt 5). **Keine Richtung – weder als Grund noch als Gegenangabe – geben
   allein:** Serien (sieglos, ungeschlagen, Siege oder Niederlagen in Folge, ohne Tor, ohne Gegentor), die Dringlichkeit der
   Punkte, ein Trainerwechsel, die Belastung (Spiel unter der Woche, Reise) und die Besonderheit (Derby, Kellerduell,
   Spitzenspiel; auch ein gesperrter oder fehlender Trainer – die Regeln 7b/7c/7e meinen nur Spieler). Sie werden genannt mit dem festen Zusatz „**keine Richtung (1.6)**“. (Anlass: Verbesserungssuche vom
   28.11.2026 – sieglos seit 4+ Spielen: Team gewinnt 30,1 %, nach Saisonstärke erwartet 30,0 %; ungeschlagen seit 5+: 50,4 %
   gegen 50,4 %; Abstiegskampf im letzten Saisondrittel: 28,1 % gegen 27,7 %; erstes Spiel unter neuem Trainer: 34,0 % gegen
   33,1 %; höchstens 3 Tage Pause: 41,6 % gegen 40,9 % – je mehrere Hundert bis Tausende Spiele, zwei Zeiträume.)
   Bis Version 1.5 stand die Lage über den Saisonzahlen und konnte die Richtung drehen; das gilt nur noch für bestätigte neue
   Änderungen, die als Gegenangabe geprüft werden („dreht den Tipp: ja/nein, weil …“, Schritt 7).
4b. **Kräfteverhältnis** (Pflicht seit Version 1.4, Wunsch des Nutzers vom 27.11.2026; feste Sätze seit 1.4.1) – nach dem
   Lage-Check, vor dem Spielbild, nur Fakten aus dem Datenblatt (fehlt eine Angabe, wird sie zuerst mit Quelle eingetragen):
   1. **Vier Bausteine, je mit dem festen Satz „zeigt zu: Heim / Gast / keinem – weil …“** (die Fakten in einem Halbsatz):
      - **(a) Tabelle:** Platz, Punkte und Punkte je Spiel beider Teams und der Abstand zwischen ihnen (Liga; im Europapokal
        Ligaphase **und** Heimliga).
      - **(b) xG-Differenz je Spiel der Saison** beider Teams (Liga, mit dem Platz unter den Teams der Liga – aus dem Block
        „Saisonstärke und Chancen“ des Werkzeugs; seit 1.6). **Im Europapokal** wie bis 1.5: letzte 6 aller Wettbewerbe (S-U-N, Tore).
      - **(c) Tordifferenz je Spiel der Saison** beider Teams (Liga, mit Platz; seit 1.6). **Im Europapokal** wie bis 1.5: alle
        Spiele der Ligaphase **und** die letzten 6 der Heimliga (S-U-N, Tore) – zeigt einer der beiden Blöcke woandershin, lautet
        der Satz „keinem“.
      - **(d) Gegnerstärke der letzten 6** (alle Wettbewerbe) je Team: zu jedem Formspiel der aktuelle Tabellenplatz des Gegners
        (Pokalgegner aus anderen Ligen: Spielklasse laut Quelle, sonst „nicht in der Quelle“); daraus Ergebnisse, eigene Tore und
        Gegentore gegen Gegner aus der oberen und aus der unteren Tabellenhälfte.
      Ein Baustein zeigt zu dem Team, das darin **deutlich** besser dasteht. Liegen beide nah beieinander oder lässt sich der
      Baustein in beide Richtungen lesen, lautet der Satz „zeigt zu: keinem“ – **im Zweifel „keinem“**. Keine Schwellen, keine
      Punkte: Der Halbsatz nennt die Fakten, der Prüfer liest sie nach (Musterfälle: `MUSTERFAELLE.md`).
   2. **Spielort als Gegenprobe (seit 1.4.1):** Liga-Bilanz des Heimteams daheim und des Gastteams auswärts (Saison, aus
      dem Werkzeug) mit dem Satz „Spielort zeigt zu: Heim / Gast / keinem – weil …“ (hat ein Team
      am Spielort weniger als 5 Spiele: im Zweifel „keinem“).
   3. **Einstufung:** „**klarer Favorit: <Team>**“ nur, wenn **alle vier Bausteine (a–d) zum selben Team zeigen** und der
      **Spielort nicht zum anderen Team** zeigt; „**ausgeglichen**“, wenn kein Baustein zu einem Team zeigt (der Spielort ist kein
      Baustein – zeigt nur er zu einem Team, bleibt es bei „ausgeglichen“, sein Satz steht daneben); sonst „**nicht
      eindeutig**“. In der Tagesliste stehen die fünf Sätze und die Einstufung, im Chat ein Satz.
   **Wirkung bei „klarer Favorit“** (Anlass: Auswertung 20.–26.11. – in 19 von 21 verfehlten Tipps auf Beide treffen – Ja,
   Über 2,5 und Unter 2,5 blieb ein Team ohne Tor bzw. gewann ein Team deutlich):
   - **Beide treffen – Ja ist nicht erlaubt.**
   - **Über 2,5 nur**, wenn der Favorit in seinen letzten 6 (Bezug nennen) mehrfach **allein** 3 oder mehr Tore schoss (mit
     Spielständen) – der Tipp darf nicht davon abhängen, dass der Außenseiter trifft. (Diese Bedingung und die feste
     Unter-2,5-Gegenangabe bleiben in 1.6 unverändert, obwohl sie sich auf die letzten 6 stützen – sie haben sich bewährt.)
   - Bei **Unter 2,5** ist die feste Gegenangabe (3+ eigene Tore) für den Favoriten immer ausdrücklich zu nennen.
   **Welche „letzten 6“ (Klarstellung 1.7.1, Wunsch des Nutzers vom 30.11.2026):** Für die Favoriten-Bedingung und für die feste
   Unter-2,5-Gegenangabe (Schritt 6) zählen die **letzten 6 Spiele aller Wettbewerbe** (Block „letzte 6 alle Wb.“ der Anlage) –
   nicht die letzten 6 Ligaspiele. „Mehrfach“ heißt mindestens zweimal in diesen 6. Der Bezug wird weiter genannt („letzte 6
   alle Wb.“). Nur so ergibt die folgende Klausel zu Pokalgegnern einen Sinn; ein Spiel, das danach nicht zählt, wird nicht durch
   ein älteres ersetzt.
   **Unterklassige Pokalgegner (seit 1.4.1, Wunsch des Nutzers vom 28.11.2026):** Ein Spiel gegen einen Gegner, der laut Quelle
   (SM-Artikel, SM-Spielseite, FS) in einer **tieferen Spielklasse** spielt als das Team, zählt **nicht** für „Favorit schoss
   mehrfach allein 3+ Tore“ und **nicht** für die feste Unter-2,5-Gegenangabe (Schritt 6); es wird genannt mit „unterklassiger
   Gegner – zählt hier nicht“. Steht die Spielklasse des Pokalgegners nicht in der Quelle, gilt die vorsichtige Seite: Es zählt
   **nicht** für die Favoriten-Bedingung (Über 2,5), aber **weiter** für die Unter-2,5-Gegenangabe. Europapokal-Gegner sind nicht
   unterklassig. In den Blöcken der letzten 6 bleibt das Spiel stehen (mit dem Hinweis), nur für diese zwei Regeln zählt es nicht.
   Die Einstufung selbst ist kein Rang-Grund; sie schließt Märkte aus und gibt den Vorrang aus Schritt 7.
5. **Spielbild je Team** – drei Fragen: **Trifft es? Kassiert es? Gewinnt es?** Die Zahlen dazu
   kommen aus FootyStats (Rang 2–3), Sports Mole korrigiert mit den Teamnews (Rang 1): fehlt z. B.
   der Torjäger, zählt sein bisheriger Torschnitt weniger; fehlen Innenverteidiger, zählen die Gegentore mehr.
   **Tor-Märkte aus Chancen (seit 1.6, nationale Ligen):** „Trifft es?“ und „Kassiert es?“ werden aus den **Chancen der Saison am
   Spielort** beantwortet – xG und Schüsse aufs Tor je Spiel, für und gegen, mit dem Platz unter den Teams der Liga und dem
   Liga-Schnitt (Block „Saisonstärke und Chancen“ des Werkzeugs, Zeilen „Paarung für die Tor-Märkte“) – nicht mehr aus den Toren
   der letzten Spiele oder aus Über-/Beide-treffen-Anteilen. Dazu stehen **drei feste Sätze** (die Zahlen in einem Halbsatz):
   - **T1:** „Heim-Angriff gegen Gast-Abwehr zeigt zu: **vielen Chancen / wenigen Chancen / keinem** – weil …“ (Heimteam daheim:
     xG und Schüsse aufs Tor; Gastteam auswärts: xG gegen und Schüsse aufs Tor gegen).
   - **T2:** „Gast-Angriff gegen Heim-Abwehr zeigt zu: **vielen Chancen / wenigen Chancen / keinem** – weil …“ (umgekehrt).
   - **T3:** „Schwächerer Angriff (<Team>) zeigt zu: **trifft / trifft nicht / keinem** – weil …“ (das Team mit dem kleineren xG
     je Spiel der Saison gesamt – nennt das Werkzeug; gelesen werden dann seine Werte am Spielort gegen die Abwehr gegenüber.
     Nennt das Werkzeug „beide fast gleich“, muss der Satz für **beide** Angriffe gelten, sonst „keinem“).
   **Vergleichswert** ist der Liga-Schnitt derselben Lage aus dem Werkzeug: Heimteam-Werte gegen den Schnitt der Heimteams,
   Auswärtsteam-Werte gegen den Schnitt der Auswärtsteams (je für „xG“, „Schüsse aufs Tor“, „xG gegen“, „Schüsse aufs Tor gegen“).
   **Wann welcher Satz:** „viele Chancen“ nur, wenn der Angriff **klar über** und die Abwehr gegenüber **klar schlechter als** der
   Liga-Schnitt liegt (sie lässt mehr zu) und xG und Schüsse aufs Tor dasselbe zeigen; „wenige Chancen“ nur im umgekehrten Fall
   (Angriff klar unter, Abwehr gegenüber klar besser als der Schnitt). „trifft“ nur, wenn der schwächere Angriff am Spielort
   nicht unter dem Liga-Schnitt liegt (am Schnitt genügt) und die Abwehr gegenüber nicht klar besser als der Schnitt ist; „trifft nicht“ nur, wenn er
   klar unter dem Schnitt liegt und die Abwehr gegenüber klar besser als der Schnitt ist. Zeigen Angriff und Abwehr in
   verschiedene Richtungen, liegen die Werte nahe am Schnitt oder widersprechen sich xG und Schüsse aufs Tor: „**keinem**“ –
   **im Zweifel „keinem“**. **„Am Schnitt“:** Für den Vergleich werden xG-Werte auf eine Nachkommastelle und Schüsse aufs Tor auf
   ganze Zahlen gelesen; was danach gleich ist (1.83 gegen 1.84; 6.2 gegen 6.1), liegt „am Schnitt“ – weder darüber noch darunter.
   „Klar über/unter“ ist ein Wert erst, wenn auch sein Platz in der Liga das zeigt (oberes bzw. unteres Drittel). **Wenige Spiele
   am Spielort:** Hat ein Team dort weniger als 5 Spiele (das Werkzeug warnt), zählt sein
   Spielort-Wert nur, wenn sein **Gesamtwert der Saison** (in Klammern in der Werkzeug-Zeile, gegen den Schnitt „gesamt“) dasselbe
   zeigt; sonst „keinem“. Das ist eine Mindestanforderung an die Datenlage, keine Tipp-Schwelle. Keine Schwellen, keine Punkte: Der Halbsatz nennt die
   Werte mit Platz, der Prüfer liest sie nach.
   **Was die Sätze tragen** (für die Zahlen-Seite in Schritt 8): **Über 2,5** – T1 „viele Chancen“ und T2 nicht „wenige“;
   **Unter 2,5** – T1 „wenige Chancen“ und T2 nicht „viele“; **Beide treffen – Ja** – T3 „trifft“ und weder T1 noch T2 „wenige“;
   **Beide treffen – Nein** – T3 „trifft nicht“. (Anlass: Verbesserungssuche, Feinsuche – „Über 2,5“ hängt am Heim-Angriff gegen
   die Gast-Abwehr, kaum am Gast-Angriff; „Beide treffen“ am schwächeren der beiden Angriffe; Schüsse aufs Tor und xG sagen mehr
   als die Zahl der Spiele über 2,5.) **Im Europapokal** entfallen die drei Sätze; dort gilt das Spielbild nach 1.5.
   **Ausfälle geben nur mit belegter Position eine Richtung** (seit 22.11.2026, Wunsch des Nutzers):
   Ein Ausfall darf nur dann als Grund für mehr oder weniger Tore (oder für Sieg/Niederlage) dienen,
   wenn seine Position in der Quelle steht. Steht sie nicht dort, gilt: **„Position nicht in der
   Quelle – keine Richtung“**; der Ausfall wird genannt, aber weder als Grund noch als Gegenangabe
   gewichtet. (Anlass: Hull – Brighton, Osasuna – Málaga, Getafe – Atlético am 22.11.)
   **Mittelfeldspieler (Klarstellung 1.6):** Für einen **Sieg-Markt** zählt jeder bestätigte neue Ausfall mit belegter Position
   gegen sein Team. Für einen **Tor-Markt** gibt ein Mittelfeldspieler nur dann eine Richtung, wenn die Quelle seine Rolle nennt
   (Wortlaut wie „defensive midfielder“, „holding“, „playmaker“, „attacking midfielder“ oder die Aufzählung unter „defensive
   players“ / „attackers“ im Artikel); steht nur „Midfielder“ da: „Mittelfeld – für Tor-Märkte keine Richtung“.
   **Nur neue Änderungen sind Rang-1-Gründe** (seit 26.11.2026, Wunsch des Nutzers – Regel 7c): Ein Spieler zählt nur dann
   als Grund oder Gegenangabe aus Rang 1, wenn er (a) im **letzten Pflichtspiel noch spielte** (Startelf oder eingewechselt)
   und jetzt fehlt, gesperrt oder fraglich ist, oder (b) im **letzten Pflichtspiel fehlte** und jetzt **sicher zurück** ist
   (Quelle sagt klar, dass er spielt/startet – nicht „could“, „may“, „in contention“, „must vie“). Geprüft wird das über die
   FS-Aufstellungen des letzten Spiels (beide Wettbewerbe). Alle anderen Ausfälle/Rückkehrer stehen im Datenblatt mit
   „nicht neu – keine Richtung“, weil sie schon in den Zahlen der letzten Spiele stecken.
   **Ungenutzt auf der Bank (Klarstellung 1.7.1, Wunsch des Nutzers vom 30.11.2026):** Wer im letzten Pflichtspiel im Kader
   stand, aber **nicht eingesetzt** wurde, hat nicht „gespielt“ – fehlt er jetzt oder ist er fraglich: „**nicht neu – keine
   Richtung**“ (das letzte Spiel lief schon ohne ihn). Umgekehrt hat er auch nicht „gefehlt“ – als sicherer Rückkehrer zählt er
   nicht. Es zählt allein das letzte Pflichtspiel, nicht frühere Einsätze. (Anlass: Bernal und Balerdi am 29.11.; Test „Gewicht
   der Ausfälle“ an 3.867 Spielen – einzelne Ausfälle ändern am Preis des Marktes nichts Messbares.) (Anlass: Chaloupek, Ordóñez,
   Neuer/Davies, Bastoni, Pedrinho, Ueda/E. Mbappé am 25.11.)
   **Nur bestätigte Teamnews geben eine Richtung** (seit Version 1.5, Wunsch des Nutzers vom 28.11.2026 – Regel 7e): Gibt es für
   die Liga eine Länderquelle (Abschnitt „Zweitquelle Teamnews“), zählt ein Ausfall, eine Sperre oder ein fraglicher Spieler nur
   dann als Grund oder Gegenangabe aus Rang 1, wenn **Sports Mole und die Länderquelle ihn beide führen** („bestätigt“; bei
   verschiedenem Status gilt der schwächere). Steht er nur in einer der beiden Quellen: **„nicht bestätigt – keine Richtung“** – er
   wird genannt, aber weder als Grund noch als Gegenangabe gewichtet. Ein Rückkehrer zählt nur, wenn Sports Mole klar „spielt/startet“
   sagt (Regel 7c) und die Länderquelle ihn nicht mehr als Ausfall führt. Die Regeln 7b (Position belegt) und 7c (neu) gelten
   zusätzlich; „neu oder nicht“ entscheidet weiter die FS-Aufstellung, das „fehlt seit“ der Länderquelle steht daneben, ein
   Widerspruch wird vermerkt. Die Sammelseite ist kein Beleg. Ligen ohne Länderquelle und Paarungen, bei denen sie ausfiel:
   wie bisher nur Sports Mole. (Was nicht bestätigt ist, kann den Tipp trotzdem auf „Spielen: nein“ setzen – Schritt 8.)
   Bei einem Widerspruch geht eine **konkrete Nachricht aus Sports Mole** einer Zahl aus FootyStats
   vor (ein gesperrter Kapitän wiegt mehr als ein Saisonwert).
6. **Die sechs Märkte prüfen:** Heimsieg, Auswärtssieg, Beide treffen – Ja, Beide treffen – Nein,
   Über 2,5, Unter 2,5 – je kurz: was spricht dafür, was dagegen (nach Rangfolge gewichtet).
   **Je Markt zuerst Rang 1–2** (seit 1.6: bestätigte neue Änderungen; Saisonstärke und Chancen), **erst danach Rang 3**
   (Form der letzten 6, Serien, Tor-Profile); die Gegenangaben-Prüfung aus Schritt 7 gilt schon hier: Ein Markt, gegen den
   Rang 1–2 sprechen, wird nicht durch Rang 3 zum stärksten (seit 21.11.2026; im Europapokal Rangfolge nach 1.5).
   **Tor-Serien und Tor-Profile sind kein Grund für einen Tor-Markt (seit 1.6, nationale Ligen):** „ohne Tor seit …“, „kassiert
   seit …“, „x der letzten 6 über 2,5“, „beide treffen in x von 6“ und die Saison-Anteile über 2,5 / beide treffen / zu null /
   ohne Tor bleiben im Datenblatt und dürfen genannt werden („Rang 3 – kein Grund (1.6)“), tragen aber **keinen** Tipp auf Beide
   treffen – Ja/Nein, Über 2,5 oder Unter 2,5 und sind keine Gegenangabe. Die Richtung der Tor-Märkte kommt aus den drei Sätzen
   in Schritt 5. **Zwei Ausnahmen bleiben unverändert:** die feste Unter-2,5-Gegenangabe (nächster Absatz) und die
   Favoriten-Bedingung für Über 2,5 (Schritt 4b). (Anlass: Verbesserungssuche – ist ein Team seit 2+ Spielen ohne Tor, trifft
   „Beide treffen – Nein“ in 45,1 % / 43,5 %, erwartet waren 48,4 % / 47,4 %, in 10 von 12 Ligen im Minus; kassieren beide seit 6+
   Spielen immer, trifft „Über 2,5“ in 52 % statt 55 %; zwei der drei Fehltipps von Schritt 2 am 28.11. ruhten auf Tor-Flauten.)
   **Unter 2,5 – feste Gegenangabe** (Wunsch des Nutzers vom 24.11.2026): Bei jedem Unter-Markt wird
   ausdrücklich geprüft, ob eines der Teams in seinen letzten 6 Spielen (seit 1.7.1 festgelegt: **letzte 6 aller Wettbewerbe**,
   Schritt 4b; Bezug nennen) schon mehrfach
   allein 3 oder mehr Tore geschossen hat – mit Spielständen. Trifft das zu, ist es eine feste Gegenangabe
   (zu behandeln wie Rang 2 – auch seit 1.6) mit „dreht den Tipp: ja/nein, weil …“. (Anlass: Auswertung 24.11. – alle 5 Unter-Fehltipps hatten ein
   Team mit 3+ eigenen Toren.) Spiele gegen laut Quelle unterklassige Pokalgegner zählen dabei nicht mit (seit 1.4.1, Schritt 4b).
7. **Tipp:** Claude bestimmt **selbst** den **sichersten der sechs Märkte** (Kriterium siehe unten; seit 1.4 nur unter
   den nach Schritt 4b erlaubten Märkten, und der **Vorrang Sieg-Markt** unten geht vor)
   – ohne Rechenmodell, Schwellen oder Punkte. Seit 1.6 gibt **Rang 2** (Saisonstärke und Chancen) die Richtung, **Rang 1**
   (bestätigte neue Änderung) kann sie als Gegenangabe stoppen oder drehen, Rang 3 hilft
   bei der Wahl und dreht eine klare Richtung aus Rang 1–2 nicht um. Was dagegen spricht, wird
   genannt. **Es gibt immer genau einen Tipp.**
   **Trägt Rang 2 keinen Markt** (kein klarer Favorit, die Sieg-Bausteine zeigen zu keinem Team, T1–T3 lauten „keinem“), wird
   trotzdem der Markt gewählt, gegen den am wenigsten spricht. Bei dieser Wahl dürfen helfen: die Rang-2-Werte selbst (auch wenn
   ihr Satz „keinem“ lautet), eine bestätigte neue Änderung (Rang 1 – sie darf als Grund **genannt** werden, nötig ist sie nie)
   und Rang 3. Die Zahlen-Seite lautet dann „nicht eindeutig“ – der Tipp ist „geteilt“ (Musterfall 6).
   **Immer der sicherste der sechs Märkte** (Wunsch des Nutzers vom 20.11.2026): Claude wählt in
   jedem Spiel – ob „beide einig“ oder „geteilt“ – unter den sechs erlaubten Märkten den
   **sichersten, also den, gegen den am wenigsten spricht** (nach Rangfolge gewichtet). In der
   Begründung steht kurz, warum gegen die anderen Märkte mehr spricht. Es wird nie auf andere,
   „sicherere“ Wettarten ausgewichen (keine Doppelte Chance, kein Über 1,5, kein Unter 3,5 o. Ä.).
   **Gegenangaben-Prüfung** (Pflicht seit 21.11.2026, Wunsch des Nutzers): Erst die Richtung aus
   Rang 1–2 (seit 1.6: bestätigte neue Änderungen; Saisonstärke und Chancen), dann Rang 3 (Form, Serien, Tor-Profile). Für **jede** Gegenangabe
   aus Rang 1–2 steht ausdrücklich: **„dreht den Tipp: ja/nein, weil …“**. Bei „ja“ wird der Markt
   neu gewählt. Ein Tipp, der nur auf Rang 3 ruht, während Rang 1–2 dagegen sprechen, ist nicht
   erlaubt. (Anlass: Villa – Sunderland, Frankfurt – Hoffenheim, Elversberg – Freiburg am 21.11.)
   **Vorrang Sieg-Markt** (seit Version 1.4, Wunsch des Nutzers vom 27.11.2026; Fassung 1.6): Ist ein Team nach Schritt 4b
   „**klarer Favorit**“ und dreht keine Rang-1–2-Gegenangabe dessen Sieg („dreht den Tipp: ja/nein, weil …“), ist **der Sieg
   dieses Teams der Tipp** – vor jedem Tor-Markt. Dreht eine Gegenangabe den Sieg, gilt wieder „sicherster Markt“ unter Beachtung
   der Ausschlüsse aus Schritt 4b.
   (Bis 1.5 musste zusätzlich der Lage-Check zum selben Team zeigen – Serien und keine neue Schwächung; seit 1.6 geben Serien
   keine Richtung mehr, und eine bestätigte neue Schwächung des Favoriten wird als Rang-1-Gegenangabe geprüft. Ob der Tipp gespielt
   wird, entscheidet Schritt 8.)
8. **Kennzeichnung** (genau festgelegt am 21.11.2026; Fassung 1.6 – „Weg B“, Wahl des Nutzers in der Nacht zum 29.11.2026): Zwei Seiten, je
   ein fester Satz in der Tagesliste. „**beide einig**“ nur, wenn **beide Sätze „zum Tipp“** lauten; sonst „**geteilt**“ (welche
   Seite und warum, in einem Satz). Die Kennzeichnung ist keine Schwelle; sie entscheidet aber, ob gespielt wird.
   - „**Teamnews-Seite** (Rang 1 – Sports Mole + Länderquelle) zeigt: zum Tipp / woandershin (wohin) / nicht eindeutig – weil …“
     - „**zum Tipp**“, wenn **keine bestätigte neue Änderung** (Regeln 7b, 7c, 7e) **gegen den Tipp** spricht und es keine nicht
       bestätigte Angabe gibt, die dagegen spräche. Ein eigener Rang-1-Grund **für** den Tipp ist seit 1.6 **nicht mehr nötig**
       (Teamnews sind Einwand, nicht Grund); gibt es einen (z. B. neuer bestätigter Ausfall beim Gegner), wird er genannt.
     - „**woandershin**“, wenn eine **bestätigte neue Änderung gegen den Tipp** spricht – neuer Ausfall, neue Sperre oder neuer
       fraglicher Spieler mit belegter Position bei dem Team, das der Tipp braucht, oder eine sichere Rückkehr beim Gegner. Das
       gilt **auch dann, wenn sie den Tipp nicht dreht** („dreht den Tipp: nein“): Der Tipp bleibt, ist aber „geteilt“.
     - „**nicht eindeutig**“, wenn es eine **nicht bestätigte** Angabe gibt, die – wäre sie richtig – nach Regel 7b/7c eine
       Rang-1-Gegenangabe gegen den Tipp wäre (seit 1.5) → „**Spielen: nein – Teamnews nicht bestätigt**“. Nicht bestätigte
       Angaben ohne Bezug zum Tipp ändern nichts. In Ligen ohne Länderquelle zählt Sports Mole allein. Ein Rückkehrer, der
       nach Regel 7c **nicht sicher** zurück ist („could“, „in contention“, nur wieder im Kader), gibt keine Richtung und ändert
       den Satz nicht.
     - Serien, Dringlichkeit, Trainerwechsel, Belastung und Besonderheit ändern den Satz nicht (Schritt 4).
   - „**Zahlen-Seite** (Rang 2 – Saisonstärke und Chancen) zeigt: zum Tipp / woandershin (wohin) / nicht eindeutig – weil …“
     - **Sieg-Markt:** „zum Tipp“, wenn die drei Saison-Bausteine aus Schritt 4b – (a) Tabelle, (b) xG-Differenz, (c)
       Tordifferenz – **alle zu diesem Team** zeigen und weder (d) Gegnerstärke noch der Spielort zum anderen Team zeigt. Zeigt
       ein Baustein zum anderen Team: „woandershin“; sonst „nicht eindeutig“.
     - **Tor-Markt:** „zum Tipp“, wenn die festen Sätze T1–T3 aus Schritt 5 den Markt tragen (dort „Was die Sätze tragen“);
       tragen sie den Gegenmarkt: „woandershin“; sonst „nicht eindeutig“.
     - Rang 3 (Form der letzten 6, Serien, Tor-Profile) ändert den Satz nicht; was davon gegen den Tipp spricht, wird als
       „Rang 3 – dreht nicht“ genannt. Die feste Unter-2,5-Gegenangabe wird in Schritt 6/7 geprüft.
     - **Im Europapokal** wie in 1.5: „zum Tipp“, wenn kein Rang-2-Block (letzte 6 alle Wb., Ligaphase, letzte 6 Heimliga) gegen
       den Tipp zeigt.
   (Bis 1.5 hießen die Seiten „SM-Seite“ und „FS-Seite“, und die Teamnews-Seite brauchte einen eigenen Rang-1-Grund für den Tipp –
   eine neue Änderung, eine Serie oder eine Lage mit Bezug zum Markt. Wie der Tipp danach gekennzeichnet worden wäre, hält
   Merkmal 17 fest. Musterfälle: `MUSTERFAELLE.md`.)
   **Die Entscheidung „Spielen: ja/nein“ trifft Claude nach diesen Regeln** (Wunsch des Nutzers vom 28.11.2026); sie steht fest im
   Chat und wird nicht an den Nutzer zurückgegeben.
   **Spielen nur bei „beide einig“** (seit Version 1.4, Wunsch des Nutzers vom 27.11.2026): Jede Paarung bekommt weiter genau
   einen Tipp. „beide einig“ → **„Spielen: ja“**; „geteilt“ → **„Spielen: nein – nur Beobachtung“**. Die Auswertung zählt beide
   Gruppen getrennt.
   **„Beide treffen“ nur Beobachtung** (Ja seit Version 1.7.2, Nein seit Version 1.7.3 – Wünsche des Nutzers vom 30.11.2026):
   Lautet der Tipp „Beide treffen – Ja“ oder „Beide treffen – Nein“, wird er **nicht gespielt** – auch bei „beide einig“. Fester
   Wortlaut: „**Spielen: nein – nur Beobachtung (Beide treffen – Ja)**“ bzw. „**Spielen: nein – nur Beobachtung (Beide treffen –
   Nein)**“. Dabei gilt:
   - **Der Tipp bleibt, wie er ist.** Er wird nach Schritt 1–7 unverändert als sicherster der sechs Märkte bestimmt. Es wird
     **nicht** auf den zweitbesten Markt ausgewichen, um einen spielbaren Tipp zu bekommen; „Beide treffen – Ja“ und „Beide
     treffen – Nein“ bleiben zwei der sechs Märkte.
   - **Die Kennzeichnung bleibt, wie sie ist** („beide einig“ / „geteilt“ nach den zwei festen Sätzen). Die Regel ändert nur
     „Spielen“.
   - Ist der Tipp ohnehin „geteilt“, bleibt das bisherige Etikett („nur Beobachtung“, „Teamnews nicht bestätigt“, „Teamnews
     unklar“).
   - **Gespielt werden bei „beide einig“ nur noch** Heimsieg, Auswärtssieg, Über 2,5 und Unter 2,5 – dort unverändert
     „Spielen: ja“.
   - Kontrollen (Stufe 1–3), Merkmale, Merkmal 20 und Auswertung laufen für diese Tipps wie für jeden anderen. Die
     Grenzfall-Runde entfällt für sie wie für jedes „Spielen: nein“.
   - **Messen:** Aus Wettart (Merkmal 1), Kennzeichnung (2) und „Spielen“ (11) zählt `werkzeuge/tippanalyse.py` eigens, wie die
     Tipps „Beide treffen – Ja, beide einig“ und „Beide treffen – Nein, beide einig“ ausgehen, die nach Stand 1.7.1 gespielt
     worden wären – so lässt sich die Regel an denselben Spielen mit dem Stand davor vergleichen.

## Regeln für den Tipp

1. **Genau ein Tipp je Paarung**, deutlich als „Tipp“ markiert, mit Gründen, dem, was dagegen
   spricht, und der Kennzeichnung „beide einig“ oder „geteilt“. Der Tipp ist **immer der sicherste
   der sechs Märkte** – der, gegen den am wenigsten spricht (seit 1.4: unter den nach Schritt 4b erlaubten Märkten; Vorrang Sieg-Markt nach Schritt 7 geht vor). Die Kennzeichnung sagt, wie sicher
   er ist (beide einig = sicherer, geteilt = unsicherer); sie entscheidet nicht, ob ein Tipp bestimmt wird (immer genau
   einer), seit Version 1.4 aber, ob er **gespielt** wird (nur „beide einig“, Schritt 8; seit 1.7.3 wird ein Tipp auf „Beide treffen“
   – Ja wie Nein – nie gespielt, nur beobachtet).
2. **Erlaubte Märkte – nur diese sechs:** Heimsieg, Auswärtssieg, Beide treffen – Ja,
   Beide treffen – Nein, Über 2,5 Tore, Unter 2,5 Tore. Keine anderen Wettarten (kein Remis,
   keine Doppelte Chance, keine Ecken, keine anderen Torlinien).
3. Rang 3 dreht eine klare Angabe aus Rang 1–2 nicht um. (Die Ausschlüsse aus Schritt 4b widersprechen dem nicht: „klarer
   Favorit“ setzt voraus, dass alle vier Bausteine zum Favoriten zeigen; die Tabelle allein schließt nichts aus.)
4. Jede Aussage im Spielbild nennt ihre Quelle (Sports Mole: Artikel, Spielseite, Tabelle;
   FootyStats) und steht im Datenblatt (seit 1.3).
5. Kein Rechenmodell, keine Direktvergleiche (H2H), keine Schwellen, keine Punkte. Verboten ist das
   **Zählen von Gründen oder Häkchen als Entscheidungsregel** („7 von 10 Punkten erfüllt“).
   **Erlaubt und im Datenblatt Pflicht** sind Ergebniszählungen aus Formdaten („in 3 der letzten
   5 Ligaspiele ohne Tor“), klargestellt am 21.11.2026.

## Antwortaufbau je Paarung

**In der Tagesliste** genau in der Reihenfolge des Entscheidungswegs (angeglichen am 21.11.2026,
Version 1.3); **im Chat** nur Punkt 7 mit Anstoß und Paarung, dazu seit 1.4 der Satz aus 3b und „Spielen: ja/nein“ (Variante 1, siehe
„Alles im Chat“):

0. Verweis auf die **Anlage** (seit Sparplan 2: Werkzeug-Ausgaben stehen dort, nicht im Abschnitt)
1. Abgleich Sports Mole ↔ FootyStats (Ergebnis von `abgleich.py` laut Anlage, jede Warnzeile geklärt)
2. **Datenblatt je Team** (Felder 1–4 in der Anlage: Tabelle, letzte Spiele, letzter Sieg/Tor, Zahlen mit Bezug; im Abschnitt: Teamnews
   nach Originalwort)
3. **Lage-Check je Team** (fünf Fragen; seit 1.6 Serien, Dringlichkeit, Trainerwechsel, Belastung, Besonderheit mit „keine
   Richtung (1.6)“)
3b. **Kräfteverhältnis** (vier Bausteine und Spielort je mit dem festen Satz „zeigt zu: …“, Einstufung – seit 1.4, feste Sätze
    seit 1.4.1; Bausteine seit 1.6: Tabelle, xG-Differenz, Tordifferenz, Gegnerstärke)
4. Spielbild je Team: trifft es? kassiert es? gewinnt es? (mit Quelle, Teamnews eingearbeitet) – seit 1.6 in nationalen Ligen mit
   den drei festen Sätzen T1–T3 für die Tor-Märkte
5. Spielbild gesamt
6. Die sechs Märkte, je kurz dafür/dagegen
7. ✅ **Tipp** mit Gründen, Gegenangaben (jede aus Rang 1–2 mit „dreht den Tipp: ja/nein, weil …“)
   und „beide einig“ / „geteilt“ (mit den zwei festen Sätzen, seit 1.4.1) sowie „Spielen: ja“ / „Spielen: nein – nur
   Beobachtung“ (seit 1.4; seit 1.7.3 bei jedem Tipp auf „Beide treffen“: „Spielen: nein – nur Beobachtung (Beide treffen –
   Ja)“ bzw. „… (Beide treffen – Nein)“)
8. **Merkmale-Zeile** (Punkte 1–20; 13, 16 und 20 trägt Claude nach der Kontrolle ein)
Vorlage für den ganzen Abschnitt: `VORLAGE-ABSCHNITT.md` (seit 1.4.1).
(Kein „We say“ – seit Version 1.3 nicht mehr verwendet.)

## Tagesliste

Alle Tipps eines Tages kommen nach `tipps/sportsmole/JJJJ-MM-TT.md` (Anstoß, Paarung, Liga,
FootyStats-`match_id`, Tipp, „beide einig“/„geteilt“, seit 1.4 „Spielen ja/nein“) und werden dort nach Abpfiff mit
den Ergebnissen aus FootyStats ausgewertet: Treffer und Trefferquote, Treffer je Wettart,
**Treffer „beide einig“ gegenüber „geteilt“**; keine Einheiten, keine Quoten in Tabelle und Gründen (seit 1.7.1 nur Merkmal 20
und daraus in der Auswertung „Gewinn/Verlust je Einsatz“ der gespielten Tipps), kein „We say“
(ältere Listen behalten ihre We-say-Spalte als Verlauf, sie wird ab dem 21.11.2026 nicht mehr
ausgewertet). Tipps möglichst vor Anpfiff; Tipps
nach Anpfiff werden vermerkt.

**Merkmale je Tipp** (Wunsch des Nutzers vom 25.11.2026): Zu jedem Tipp steht in der Tagesliste nach Schritt 8 eine
feste Zeile „Merkmale“ – nur zur späteren Auswertung, sie **beeinflusst die Tippwahl nicht** (keine Punkte, keine
Schwellen):
1. Wettart (Heimsieg, Auswärtssieg, Beide treffen – Ja/Nein, Über/Unter 2,5).
2. Kennzeichnung: beide einig / geteilt; ob sie vor Anpfiff geändert wurde.
3. Grenzfall: ja / nein.
4. Tipp vor Anpfiff geändert: ja (ursprünglicher Tipp nennen) / nein.
5. Neue Rang-1-Gegenangabe gegen den Tipp (Spieler, der im letzten Spiel noch spielte und jetzt fehlt/fraglich ist,
   oder neue Lage): ja (wer) / nein.
6. Form-Blöcke einig (bis 1.5 „Rang-2-Blöcke einig“; die Schreibweise „Rang-2-Blöcke einig“ bleibt für das Werkzeug): zeigen alle Blöcke (letzte 6 alle Wb., letzte 6 Liga; im Europapokal zusätzlich alle CL-Spiele
   und letzte 6 Heimliga) zum Tipp – ja / nein (welcher nicht).
7. Gegensätzliche Profile (ein Team fast immer über, das andere fast immer unter 2,5 bzw. beide treffen): ja / nein.
8. Datenlage vollständig: ja / nein (z. B. Heimliga nicht in FS, ungeklärte Abweichung SM ↔ FS).
9. Zweitbester Markt: der Markt, gegen den nach dem Tipp am wenigsten spricht (ergänzt am 26.11.2026 auf Wunsch
   des Nutzers) – bei der Auswertung wird mitgezählt, ob er getroffen hätte; so lässt sich ohne Rückschau prüfen, ob ein
   Vorrang für Sieg / Beide treffen – Nein bei fast gleich starken Märkten mehr Treffer gebracht hätte.
10. Kräfteverhältnis: klarer Favorit (Team) / ausgeglichen / nicht eindeutig (seit 1.4); dazu seit 1.4.1 „Tabellenhöher: Heim /
    Gast“ (aus dem Werkzeug) – Vergleichswert für die Auswertung („der Tabellenhöhere gewinnt“).
11. Spielen: ja / nein (seit 1.4). Seit 1.7.3 bei jedem Tipp auf „Beide treffen“ (Ja oder Nein; 1.7.2: nur Ja) „nein“ – auch bei „beide
    einig“ (Schritt 8).
12. **Schattentipp** (seit 1.4.1): der Markt, der **ohne** die Ausschlüsse aus Schritt 4b und **ohne** den Vorrang Sieg-Markt der
    sicherste der sechs gewesen wäre – dazu „gleich“ oder „anders wegen 4b-Ausschluss“ bzw. „anders wegen Vorrang Sieg-Markt“. So
    lassen sich die Regeln von 1.4 an denselben Spielen mit dem Stand davor vergleichen und voneinander trennen.
13. **Vorprüfung** (seit 28.11.2026): „ja – Zahlen zeigten zu: Heimsieg / Auswärtssieg / <Tor-Markt> / keinem“, wenn der Nutzer das
    Spiel nach einer Vorprüfung gewählt hat; sonst „nein“. **Dieses Merkmal trägt Claude ein, nicht der Bearbeiter** – erst wenn die
    Tipps fertig und geprüft sind (Abschnitt „Vorprüfung“).
14. **Zweitquelle Teamnews** (seit 28.11.2026; seit Version 1.5 Teil der Entscheidung): „bestätigt“ (alle Sports-Mole-Angaben von der
    Länderquelle gedeckt, nichts Zusätzliches) / „weicht ab (wer, was) – Rang 1 betroffen: ja/nein“ / „nicht verfügbar“ (keine
    Länderquelle oder ausgefallen). „Rang 1 betroffen: ja“, wenn eine nicht bestätigte Angabe nach 7b/7c ein Rang-1-Grund oder eine
    Rang-1-Gegenangabe gewesen wäre.
15. **Ohne Zweitquelle** (seit Version 1.5): welcher Markt und welches „Spielen“ es nach den Regeln **ohne** Regel 7e gewesen wäre
    (nur Sports Mole, wie in 1.4.1) – „Tipp <Markt>, Spielen <ja/nein> – gleich“ oder „– anders“. So lässt sich an denselben
    Spielen messen, was die Zweitquelle verändert. (Seit 1.7.3 gilt auch hier: Wäre der Tipp ohne Zweitquelle „Beide treffen –
    Ja“ oder „Beide treffen – Nein“, lautet „Spielen“ in diesem Merkmal „nein“.)
16. **Ballbesitz-Duell** (seit Version 1.6; reines Beobachtungsmerkmal): „ja / nein (Summe … %)“ – ob beide Teams ballbesitzstark
    sind (Summe der Saison-Ballbesitzwerte ab 112 %). **Dieses Merkmal trägt Claude ein, nicht der Bearbeiter** – erst nach der
    Kontrolle, mit `werkzeuge/ballbesitz.py`; Bearbeiter und Prüfer sehen es nicht (kein Anker Richtung „Über 2,5“). Im
    Europapokal „nicht erhoben“. (Der eine Fund der Feinsuche; in der laufenden Saison bisher nicht bestätigt.)
17. **Kennzeichnung nach 1.5** (seit Version 1.6, Schatten): „beide einig / geteilt – weil …“ – wie **derselbe Tipp** nach den
    Regeln von Version 1.5 gekennzeichnet worden wäre: Die SM-Seite brauchte dort einen eigenen Rang-1-Grund für den Tipp (eine
    bestätigte neue Änderung, eine Serie oder eine Lage mit Bezug zum Markt), und kein Block der letzten 6 durfte gegen den Tipp
    zeigen (ein Block zeigt „gegen“ den Tipp nur, wenn er deutlich zum Gegenmarkt zeigt – ein ausgeglichener Block wie 3 von 6
    zählt nicht dagegen). **Klarstellung 1.7.1:** Spricht eine bestätigte neue Änderung **gegen** den Tipp (z. B. neue
    Schwächung beim Favoriten), lautet Merkmal 17 „geteilt“ – auch wenn sie den Tipp nicht dreht; so wurde es in 1.5 gehandhabt
    (Birmingham – Bolton, 28.11.). So lässt sich „Weg B“ an denselben Spielen mit der alten Lesart vergleichen.
18. **Alte Gründe** (seit Version 1.6, Schatten): „zeigten zu: <Markt> / zum Tipp / keinem – weil …“ – wohin die Gründe gezeigt
    hätten, die seit 1.6 keine Richtung mehr geben (Serien, Dringlichkeit, Trainerwechsel, Belastung, Tor-Flauten, Gegentor-Serien,
    Tor-Profile). So lässt sich messen, was ihr Wegfall verändert – getrennt nach Sieg-Märkten (Vorschläge 1, 3, 4) und
    Tor-Märkten (Vorschläge 2, 12).
19. **Vorschau-Text gelesen** (seit Version 1.7): „nein“ (Liga mit Länderquelle) / „ja – Liga ohne Länderquelle“ / „ja –
    Länderquelle ausgefallen“. In Ligen mit Länderquelle lautet Merkmal 14 „Länderquelle allein“ und Merkmal 15 „entfällt (1.7)“.
20. **Quote** (seit Version 1.7.1, Wunsch des Nutzers vom 30.11.2026; **nur zum Messen**): die Quote des Tipps aus FootyStats –
    „FS <Quote> · bester Preis <Quote> bei <Anbieter> · Mittel <Quote> aus <n> Anbietern · Markt <…> % · Stand TT.MM. HH:MM“
    oder „nicht erhoben (<Grund>)“. „Markt“ ist die Wahrscheinlichkeit, die der Markt dem Tipp gibt (FS-Quoten ohne Marge).
    **Dieses Merkmal trägt Claude ein, nicht der Bearbeiter** – mit `werkzeuge/quote.py <match_id> "<Markt>"`, erst **nach**
    Stufe 1 und Stufe 3, wenn Tipp, Kennzeichnung und „Spielen“ feststehen, und **vor dem Anstoß** (nach dem Anstoß meldet das
    Werkzeug „nach Anstoß“ – dann „nicht erhoben“). Für **jeden** Tipp, auch „Spielen: nein“. Bearbeiter und Prüfer sehen es
    nicht; es ändert nie einen Tipp, eine Kennzeichnung oder „Spielen“ und steht nicht im Chat bei den Tipps. So zeigt der
    Bericht nach 50 gespielten Tipps nicht nur die Trefferzahl, sondern auch, ob „Spielen: ja“ am Preis im Plus oder im Minus
    lag. Ältere Tipps ohne Merkmal 20 rechnet `werkzeuge/tipps_preis.py` mit den Quoten nach, die FootyStats heute führt.
Schreibweise (fest, damit `werkzeuge/tippanalyse.py` sie liest): „(10) Kräfteverhältnis: … ; Tabellenhöher: Heim · (11) Spielen: ja ·
(12) Schattentipp: Über 2,5 – anders wegen Vorrang Sieg-Markt · (13) Vorprüfung: ja – Zahlen zeigten zu: Heimsieg ·
(14) Zweitquelle: weicht ab (Mwene nur in LigaInsider, angeschlagen seit gestern) – Rang 1 betroffen: nein ·
(15) Ohne Zweitquelle: Tipp Heimsieg, Spielen ja – gleich · (16) Ballbesitz-Duell: nein (Summe 104.2 %) ·
(17) Kennzeichnung nach 1.5: geteilt – weil kein eigener Rang-1-Grund · (18) Alte Gründe: zeigten zu: Beide treffen – Nein – weil
Gast seit 3 Spielen ohne Tor · (19) Vorschau-Text gelesen: nein · (20) Quote: FS 1.95 · bester Preis 2.00 bei 1xbet · Mittel
1.94 aus 15 Anbietern · Markt 49 % · Stand 30.11. 09:10“; die Märkte immer mit ihren festen Namen (Heimsieg, Auswärtssieg,
Beide treffen – Ja, Beide treffen – Nein, Über 2,5, Unter 2,5).
Bei der Auswertung wird je Merkmal mitgezählt (Treffer mit/ohne Merkmal; seit 1.4 immer getrennt nach „Spielen: ja“ und „nein“); bei geänderten Tipps auch, ob der
ursprüngliche Tipp getroffen hätte; immer auch, ob der zweitbeste Markt und der Schattentipp getroffen hätten; seit 1.7.1 aus
Merkmal 20 der Gewinn oder Verlust je Einsatz (zum besten Preis und zum Mittel) und die laut Markt erwarteten Treffer; seit
1.7.2 bzw. 1.7.3 eigens die Tipps auf „Beide treffen“ (Ja, Nein) mit „beide einig“, die nur beobachtet wurden (Treffer und Preis). **Ausgewertet und dem
Nutzer berichtet wird, sobald 50 gespielte Tipps („Spielen: ja“) seit 1.4 ein Ergebnis haben** (seit 1.4.1; vorher „nach etwa 50
Tipps“ – das wären zu wenige gespielte gewesen); `werkzeuge/tippanalyse.py` zeigt den Zählerstand. Ob ein
Merkmal zum Aussortieren oder Kennzeichnen verwendet wird, entscheidet nur der Nutzer.

## Änderungen am System (seit 1.4.1, Wunsch des Nutzers vom 28.11.2026)

- **Eine Änderung nach der anderen:** Claude schlägt neue Tippregeln einzeln vor, damit sich ihre Wirkung trennen lässt.
- **Nicht aus zu wenigen Fällen:** Claude empfiehlt eine neue Tippregel erst, wenn etwa 50 Fälle dafür vorliegen, und sagt bei
  jeder Zahl dazu, wie viele Fälle dahinterstehen.
- **Messbar von Anfang an:** Jede neue Regel bekommt, wo es geht, eine Merkmale-Zeile, mit der sich an denselben Spielen
  vergleichen lässt, was mit und ohne die Regel getippt worden wäre (wie der Schattentipp).
- **Version 1.6 (29.11.2026)** kam als ein Paket, weil die Teile voneinander abhängen (Rangfolge, Kräfteverhältnis und
  Kennzeichnung müssen zusammenpassen); der Nutzer hat die Entscheidung dazu an Claude übertragen. Jede Regel darin ruht auf
  mehreren Hundert bis Tausenden alten Spielen; messbar bleibt sie über zwei getrennte Pakete (Sieg-Märkte: Vorschläge 1, 3, 4 ·
  Tor-Märkte: 2, 12) und die Merkmale 17–18. Danach gilt wieder: eine Änderung nach der anderen.
- **Version 1.7.1 (30.11.2026)** ändert keine Tippregel: fünf Klarstellungen und ein Merkmal zum Messen (Quote). Damit läuft der
  Zähler „50 gespielte Tipps nach 1.6“ unverändert weiter.
- **Version 1.7.2 (30.11.2026)** – „Beide treffen – Ja“ nur noch beobachten – ist eine **Entscheidung des Nutzers**, eine einzelne
  Änderung, die nur „Spielen“ betrifft (kein Tipp, keine Kennzeichnung ändert sich). Stand der eigenen Tipps bei der Einführung
  (alle bis 29.11. ausgewerteten Tipps, `werkzeuge/tippanalyse.py`): „Beide treffen – Ja“ 21 von 34 = 62 % (beide einig 8 von 13, geteilt 12 von 20) ·
  „Beide treffen – Nein“ 7 von 17 = 41 % (beide einig 2 von 4, geteilt 5 von 12). Claude hatte den Vorschlag „Beide treffen nur
  noch beobachten“ am 30.11. wegen dieser Zahlen und der wenigen Fälle zurückgenommen und dem Nutzer die Zahlen vor der
  Entscheidung genannt; die etwa 50 Fälle, ab denen Claude eine Regel empfiehlt, liegen nicht vor. Die Regel bleibt messbar
  (eigene Zeile in der Auswertung, Merkmal 20); die Zähler „50 gespielte Tipps“ laufen weiter, wachsen aber langsamer, weil
  Tipps auf „Beide treffen – Ja“ nicht mehr als gespielt zählen.
- **Version 1.7.3 (30.11.2026)** – auch „Beide treffen – Nein“ nur noch beobachten – ist wieder eine **Entscheidung des
  Nutzers** und betrifft nur „Spielen“. Grundlage: Prüfung der Tor-Sätze an 63.291 alten Spielen
  (`tipps/sportsmole/pdf-pruefung-2026-11-30.md`, `werkzeuge/b_torsaetze.py`): blind kostete „Beide treffen – Nein“ −8,7 % je
  Einsatz, „Ja“ −5,3 % (in allen drei Zeiträumen); wenn die Tor-Sätze den Markt tragen: „Nein“ −6,2 %, „Ja“ −3,2 %, Über 2,5
  −5,7 %, Unter 2,5 −4,1 %. Claude hatte danach vorgeschlagen, die Regel von 1.7.2 umzudrehen („Nein“ beobachten, „Ja“ wieder
  spielen); der Nutzer entschied, beide nur zu beobachten. Für „Nein“ ist die Regel durch die alten Spiele gedeckt; für „Ja“
  bleibt es bei der Entscheidung des Nutzers (dort der günstigste der vier Tor-Märkte, aber ebenfalls im Minus). Messbar über
  dieselben Zeilen der Auswertung. Die Zähler „50 gespielte Tipps“ wachsen nun noch langsamer: Bis 29.11. waren 51 von 108
  Tipps solche auf „Beide treffen“.
- Über jede Änderung entscheidet allein der Nutzer; Reparaturen an Werkzeugen (Zählfehler, Abruffehler) werden sofort gemeldet,
  ins Fehlerprotokoll eingetragen und behoben.
