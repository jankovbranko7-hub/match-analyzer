# Lernliste

Hier steht, was die Fehlerforschung nach jeder Auswertung ergibt (Abschnitt „Auswerten und Lernen“ in
`SPIELBILD.md`). **Die Lernliste ist keine Regel.** Spielbild, Märkte, Tipp und ⚠️ entstehen ohne sie;
die Gegenprüfung liest sie nicht. Erst wenn Tipp und Prüfung feststehen, wird jedes Spiel mit den
Lehren auf Probe abgeglichen. Seit dem 16.12.2026 heißt ein Fall nach seinem Spiel („Spiel ID“), nicht
mehr nach Batch und Nummer. Wirksam wird eine Lehre erst, wenn der Nutzer einem Vorschlag zugestimmt
hat und sie in `SPIELBILD.md` steht.

## Fälle

Ein Eintrag je Tipp mit der Einordnung „Bild falsch“, „News“ oder „Glück“ (nicht bei „Bild richtig“ –
Pech lehrt nichts).

| Datum | Batch · Nr. | Spiel (ID) | Tipp | Ergebnis | Was das Bild sagte | Was das Spiel zeigte (xG, SoT) | Was im Topf dagegen stand oder fehlte | Lehre auf Probe |
|---|---|---|---|---|---|---|---|---|
| 06.12.2026 | Batch 1 · Nr. 1 | Troyes – Lyon (8548713) | Under 2.5 (mit ⚠️) | 1:2 – falsch | „Wenige Tore“: Lyon trifft auswärts kaum (0,67 Tore pro Spiel, Under 83 % in 6 Auswärtsspielen), Troyes verwertet schlecht | xG 1,8 : 1,22 (zusammen 3,02, berechnet), SoT 5 : 4 – drei Tore aus rund drei xG; beide Teams kamen etwa auf die xG ihrer passenden Spalte (1,77 und 1,12) | Stand im Topf und war als Dagegen und im ⚠️ genannt, wog zu leicht: xG beider in den passenden Spalten zusammen 2,89 am Ligaschnitt von 2,94 Toren; Troyes zu Hause 3,33 Tore beider Teams pro Spiel; Lyon kassiert auswärts unter den xG dagegen (1 bei 1,58, SoT gegen 5,67) und trifft unter den xG | Lehre 1 |
| 06.12.2026 | Batch 1 · Nr. 3 | Marseille – Nice (8548747) | Over 2.5 (mit ⚠️) | 1:0 – falsch | ~~Fall gestrichen am 07.12.2026~~ | FootyStats: xG 1,97 : 1,27 (zusammen 3,24, berechnet), SoT 5 : 4 – die Chancen waren da, ein Tor in der 90+4. Minute | Am 09.12.2026 mit der Zwei-Quellen-Regel auf „unklar“ gestellt (API-Football: xG zusammen 2,71, unter dem Ligaschnitt 2,94) – daraus wird weiter nichts gelernt. Am 07.12.: Einordnung berichtigt auf „Bild richtig – Ergebnis gegen die Chancen“; die erste Einordnung stand auf den xG von API-Football (anderes Modell) | – (Lehre 2 gestrichen) |
| 08.12.2026 | Batch 3 · Nr. 4 | Roma – Sporting CP (8700614) | Over 2.5 (mit ⚠️) | 0:0 – falsch | „Roma hat zu Hause Ball und Chancen (xG für 2,33, Schüsse aufs Tor 8,5), Sporting trifft in jedem Spiel“ – ein offenes Spiel mit drei oder mehr Toren | xG 1,42 : 1,35 (zusammen 2,77, berechnet; Liga Ø Tore 3,34), SoT 3 : 4, Schüsse 13 : 13 – ein ausgeglichenes Spiel mit wenigen Schüssen aufs Tor; es lief der im Bild genannte andere Verlauf | Stand im Topf und fehlte in der Analyse: Romas Heimwert stand auf 2 Spielen, xG 3,02 gegen Slovan Bratislava und 1,64 gegen Real Madrid – ohne das eine Spiel liegt er am Liga Ø xG je Team (1,55). Genannt und zu leicht gewogen: 2 Spiele je Spalte, Roma trifft über seinen xG (2,4 bei 1,67), Sporting auswärts zweimal zu null | Lehre 3 |
| 08.12.2026 | Batch 4 · Nr. 1 | Blackburn Rovers – Norwich City (8566612) | Over 2.5 (mit ⚠️) | 2:2 – richtig (**Glück**) | „Chancen entstehen auf beiden Seiten“ (xG für 1,57 und 1,77), ein Spiel mit Toren auf beiden Seiten | xG 1,01 : 1,11 (zusammen 2,12, berechnet; Liga Ø Tore 2,85), SoT 4 : 3, Schüsse 7 : 9 – vier Tore aus sieben Schüssen aufs Tor; nach den Chancen der andere Verlauf (eng, höchstens zwei Tore) | Stand im Topf und war genannt (Dagegen, ⚠️): Blackburn lässt zu Hause wenige Schüsse aufs Tor zu (3,33), Over 3.5 zu Hause 11 %, Norwich dreimal 1:1 in Folge; gepaart mit den xG dagegen lag das Spiel nur leicht über dem Ligaschnitt | – (Glück; keine Lehre) |
| 08.12.2026 | Batch 4 · Nr. 2 | Millwall – Sheffield United (8566306) | BTTS Ja (mit ⚠️) | 2:2 – richtig (**News falsch**, gefunden am 09.12.) | „Sheffield Uniteds Abwehr fehlt Tanganga gesperrt (bestätigt)“ – eine der tragenden Aussagen des Tipp-Satzes | Tanganga stand in der Startelf und spielte 90 Minuten (API-Football, Spiel 1563313); auch die als fraglich geführten Kitching und McGuinness begannen | Die Sperre stand auf The Star (nur Suchauszug) und Sports Mole vom 06.12., ohne Quelle von Verein oder Verband und ohne Meldung vom Spieltag; „Länge der Sperre“ war als nicht geprüft vermerkt und trotzdem „bestätigt“ gesetzt | Lehre 4 |

## Lehren auf Probe

Je Lehre: die Lage (Feld, Spalte, Zahl oder Art der Meldung) und was dann richtig gewesen wäre.
„Wieder vorgelegen“ = spätere Spiele, in denen die Lage wieder vorlag, mit dem Ausgang: Tipp richtig
oder falsch, und hätte die Lehre richtig gelegen.

| Nr. | Lehre (Lage → was richtig gewesen wäre) | entstanden aus | wieder vorgelegen in – Tipp – Lehre | Bilanz der Lehre | Stand |
|---|---|---|---|---|---|
| 1 | **Lage:** Die xG beider Teams in den passenden Spalten (Heim „zu Hause“, Gast „auswärts“) liegen zusammen am Ligaschnitt der Tore oder darüber, und für Under 2.5 sprechen nur Torquoten (Under-Quote, Tore pro Spiel, Zu-null-Quote) eines Teams, das unter seinen xG trifft oder unter seinen xG dagegen kassiert. **→** Under 2.5 trägt dann nicht; richtig wäre der Markt gewesen, den die xG tragen (im Ausgangsfall Over 2.5 oder BTTS Ja). | Batch 1 · Nr. 1, 06.12.2026 | Batch 3 · Nr. 4, Roma – Sporting CP (8700614), 08.12.2026 – Tipp Over 2.5 (mit ⚠️) – Lehre spräche für Over 2.5, wie der Tipp – Ergebnis 0:0 bei xG 1,42 : 1,35 (zusammen 2,77 unter dem Ligaschnitt der Tore von 3,34): Tipp falsch, **Lehre falsch** · Batch 4 · Nr. 3, Queens Park Rangers – Wolverhampton Wanderers (8566305), 08.12.2026 – Tipp BTTS Ja (mit ⚠️) – Lehre spräche für Over 2.5 oder BTTS Ja – Ergebnis 0:1 bei xG 1,38 : 1,34 und SoT 4 : 4: Tipp falsch gegen die Chancen – **zählt nicht gegen die Lehre** · Batch 4 · Nr. 4, Swansea City – Bolton Wanderers (8566608), 08.12.2026 – Tipp Over 2.5 (mit ⚠️) – Lehre spräche für Over 2.5, wie der Tipp – Ergebnis 1:2 bei xG 1,48 : 1,49: Tipp richtig, **Lehre richtig** | 1 Fall, 3 Proben: 1 richtig, 1 falsch, 1 ohne Aussage (Ergebnis gegen die Chancen) – Stand 09.12.2026 mit FootyStats-Spieldaten | auf Probe – nicht gestrichen: nur einmal falsch (Roma – Sporting CP), das zweite Spiel ging gegen die Chancen verloren. In allen drei Proben zeigte die Lehre auf denselben Markt wie der Tipp; gegen einen Tipp ist sie noch nicht geprüft. |
| 2 | ~~Over 2.5 auf Torquoten eines Teams, das über seinen xG trifft, bei xG-Summe nur am Ligaschnitt → Over trägt nicht.~~ | Batch 1 · Nr. 3, 06.12.2026 | – | – | **gestrichen am 07.12.2026:** Der Ausgangsfall war nach den FootyStats-Daten Pech, kein falsches Bild. |
| 3 | **Lage:** Der xG-Wert der passenden Spalte, auf dem ein Tor-Tipp steht (xG für oder xG dagegen), stammt aus nur 2 bis 3 Spielen, und eines davon liegt weit über den anderen; ohne dieses eine Spiel liegt der Wert am Liga Ø xG je Team. Daneben stützen den Tipp nur Torquoten (Over-Quote, Tore pro Spiel) eines Teams, das über seinen xG trifft. **→** Over 2.5 trägt dann nicht; richtig wäre im Ausgangsfall Under 2.5 oder BTTS Nein gewesen. | Batch 3 · Nr. 4, 08.12.2026 (Roma zu Hause xG 3,02 gegen Slovan Bratislava und 1,64 gegen Real Madrid, Spaltenwert 2,33) | – | 1 Fall, 0 Proben | auf Probe |
| 4 | **Lage:** Eine Sperre oder ein Ausfall, auf dem der Tipp-Satz steht, ist nur durch Presse-Vorschauen belegt (auch zwei), von denen eine nur als Suchauszug gelesen wurde oder älter als der Spieltag ist – ohne Quelle von Verein oder Verband, ohne amtlichen Kader. **→** Der Status ist „gemeldet“, nicht „bestätigt“; der Tipp-Satz darf nicht darauf stehen, und hängt der Tipp daran, bekommt er ⚠️. | Batch 4 · Nr. 2, 08.12.2026 (Tanganga, Sheffield United) | – | 1 Fall, 0 Proben | **am 09.12.2026 mit dem Ja des Nutzers als Regel eingeführt** („bestätigt“ nur aus erster Hand, `SPIELBILD.md`, Abschnitt „News-Liste“) – läuft nicht mehr auf Probe; `newscheck.py` zählt in jeder Auswertung je Status weiter mit |

Auf Probe laufen Lehre 1 und Lehre 3. Lehre 4 ist seit dem 09.12.2026 Regel.

Verwandt, aber nicht dieselbe Lage (zählt nicht als Probe): Batch 1 · Nr. 4, BTTS Nein richtig, obwohl
Schalke unter seinen xG trifft – dort lagen die xG der passenden Spalten zusammen unter dem Ligaschnitt,
und die Schüsse aufs Tor stützten den Tipp. Batch 1 · Nr. 5, Over 2.5 richtig auf den xG gegen die
jüngsten Torquoten – die Gegenrichtung derselben Lesart.

## Muster – am 09.12.2026 als Lesarten eingeführt

Am 09.12.2026 auf Wunsch des Nutzers gesucht: wiederkehrende Andeutungen in den Töpfen aller 15 Tipps
(Batch 1, 3, 4), gegen die Ergebnisse gehalten. Zuerst als „Muster auf Probe“ notiert; der Nutzer hat
am selben Tag verlangt: „Nicht auf Probe sondern einführen jetzt.“ M1 bis M4 stehen seitdem als die
vier Lesarten in `SPIELBILD.md` (Abschnitt „Vier Lesarten aus den eigenen Tipps“) und wirken auf die
Bewertung der Märkte und das ⚠️. Bei 15 Spielen und rund zehn geprüften Merkmalen kann ein solcher
Unterschied auch Zufall sein – deshalb zählt jede Auswertung in der Spalte „seither“ weiter mit: Lag
die Lage vor, und wie ging das Spiel aus. Liegt eine Lesart über mehrere Batches falsch, wird dem
Nutzer vorgeschlagen, sie zu streichen.

| Nr. | Lage | Stand nach 15 Tipps | seither |
|---|---|---|---|
| M1 | Tor-Tipp (Over 2.5 oder BTTS Ja), und mindestens eine der beiden Abwehrreihen kassierte in den letzten fünf Spielen kaum (Spalte L5, Gegentore pro Spiel; in den Fällen höchstens 0,8) | Lage lag vor: 8 Tipps, 4 richtig (falsch: Marseille – Nice, Aston Villa – PSG, Roma – Sporting CP, Queens Park Rangers – Wolverhampton). Lage lag nicht vor: 5 Tipps, 4 richtig | – |
| M2 | Beide Abwehrreihen kassierten in den letzten fünf Spielen zusammen wenig (L5 Gegentore pro Spiel beider Teams addiert; in den Fällen höchstens 2,2) | Lage lag vor: 7 Spiele, 4 davon mit höchstens zwei Toren. Lage lag nicht vor: 8 Spiele, 2 davon mit höchstens zwei Toren | – |
| M3 | Europapokal: Over 2.5 steht in der passenden Spalte eines Teams bei 100 % – auf nur 2 Spielen | 6 Spiele (Aston Villa – PSG, AEK Athens – Galatasaray, Napoli – Club Brugge, Roma – Sporting CP, Manchester United – RB Leipzig, FC Barcelona – Manchester City): 3 endeten mit höchstens zwei Toren, alle drei waren Over-Tipps; bei 100 % in den Spalten beider Teams (Aston Villa – PSG, Manchester United – RB Leipzig) beide. Berichtigt am 09.12.2026: AEK Athens – Galatasaray (3:3) fehlte in der ersten Zählung | – |
| M4 | Die gepaarten xG der passenden Spalten liegen klar über oder unter dem Ligaschnitt der Tore (in den Fällen mindestens 0,3) | 6 Spiele: in 5 lag auch die Chancenzahl des Spiels (xG) auf derselben Seite des Ligaschnitts. Nah am Ligaschnitt: 9 Spiele, in 4 stimmte die Seite | – |

Geprüft und ohne Unterschied: jeder einzelne ⚠️-Grund und die Zahl der ⚠️-Gründe, Liga gegen
Champions League, Quote des Tipps, Tipp gleich Marktfavorit, blinder Rang 1 des Prüfers gleich Tipp,
Over- und BTTS-Quoten der letzten fünf Spiele, „Ohne eigenes Tor 0 %“ in der passenden Spalte.

## Lesarten aus den Büchern – am 09.12.2026 eingeführt

Der Nutzer hat am 09.12.2026 drei Wett-Ratgeber vorgelegt und verlangt, das Brauchbare daraus
einzuführen. L5 bis L9 stehen seitdem als Lesarten 5 bis 9 in `SPIELBILD.md` (Abschnitt „Fünf Lesarten
aus den Büchern“). Sie stammen nicht aus eigenen Tipps und sind in den Büchern nicht belegt – deshalb
zählt jede Auswertung in der Spalte „seither“ mit: Lag die Lage vor, was folgte daraus in der Analyse,
und wie ging das Spiel aus. Liegt eine Lesart über mehrere Batches falsch, wird dem Nutzer
vorgeschlagen, sie zu streichen.

| Nr. | Lage | seither |
|---|---|---|
| L5 | Ergebnisbild der passenden Spalten: Spiele eines Teams enden auffällig oft einseitig (Over 2.5 ohne BTTS) oder 1:1 (BTTS ohne Over 2.5), und Tor-Markt und BTTS-Markt lagen nah beieinander | – |
| L6 | Tore oder Gegentore pro Spiel einer tragenden Spalte liegen deutlich über dem Wert ohne das eine Spiel | – |
| L7 | Eine deutliche Niederlage prägt L5 oder L6 eines Teams; Stammkräfte fehlten damals und spielen heute (oder umgekehrt) | – |
| L8 | Rückkehrer nach langer Pause, der seither nicht in der Startelf stand, berührt die Seite des Tipps | – |
| L9 | Für ein Team geht es laut Tabelle und Quelle um nichts mehr | – |

Daneben als Anzeige (keine Lesart): Preis-Vermerk (gedeckt · knapp · nicht gedeckt · nicht lesbar) –
die Bilanz je Vermerk rechnet `spielbild/bilanz.py`; Quote nach der Abgabe (gefallen · gestiegen ·
gleich) – zählt `spielbild/ergebnis.py` je Batch.

## Vorschläge an den Nutzer

| Datum | Vorschlag (welche Stelle in `SPIELBILD.md`, alter und neuer Wortlaut) | Fälle | Antwort des Nutzers |
|---|---|---|---|

Noch keine Vorschläge.
