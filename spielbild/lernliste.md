# Lernliste

Hier steht, was die Fehlerforschung nach jedem Batch ergibt (Abschnitt „Auswerten und Lernen“ in
`SPIELBILD.md`). **Die Lernliste ist keine Regel.** Spielbild, Märkte, Tipp und ⚠️ entstehen ohne sie;
der Agent des Batches liest sie nicht. Erst wenn Tipp und Prüfung feststehen, wird jedes Spiel mit den
Lehren auf Probe abgeglichen. Wirksam wird eine Lehre erst, wenn der Nutzer einem Vorschlag zugestimmt
hat und sie in `SPIELBILD.md` steht.

## Fälle

Ein Eintrag je Tipp mit der Einordnung „Bild falsch“, „News“ oder „Glück“ (nicht bei „Bild richtig“ –
Pech lehrt nichts).

| Datum | Batch · Nr. | Spiel (ID) | Tipp | Ergebnis | Was das Bild sagte | Was das Spiel zeigte (xG, SoT) | Was im Topf dagegen stand oder fehlte | Lehre auf Probe |
|---|---|---|---|---|---|---|---|---|
| 06.12.2026 | Batch 1 · Nr. 1 | Troyes – Lyon (8548713) | Under 2.5 (mit ⚠️) | 1:2 – falsch | „Wenige Tore“: Lyon trifft auswärts kaum (0,67 Tore pro Spiel, Under 83 % in 6 Auswärtsspielen), Troyes verwertet schlecht | xG 1,8 : 1,22 (zusammen 3,02, berechnet), SoT 5 : 4 – drei Tore aus rund drei xG; beide Teams kamen etwa auf die xG ihrer passenden Spalte (1,77 und 1,12) | Stand im Topf und war als Dagegen und im ⚠️ genannt, wog zu leicht: xG beider in den passenden Spalten zusammen 2,89 am Ligaschnitt von 2,94 Toren; Troyes zu Hause 3,33 Tore beider Teams pro Spiel; Lyon kassiert auswärts unter den xG dagegen (1 bei 1,58, SoT gegen 5,67) und trifft unter den xG | Lehre 1 |
| 06.12.2026 | Batch 1 · Nr. 3 | Marseille – Nice (8548747) | Over 2.5 (mit ⚠️) | 1:0 – falsch | ~~Fall gestrichen am 07.12.2026~~ | FootyStats: xG 1,97 : 1,27 (zusammen 3,24, berechnet), SoT 5 : 4 – die Chancen waren da, ein Tor in der 90+4. Minute | Einordnung berichtigt auf „Bild richtig – Ergebnis gegen die Chancen“; die erste Einordnung stand auf den xG von API-Football (anderes Modell) | – (Lehre 2 gestrichen) |
| 08.12.2026 | Batch 3 · Nr. 4 | Roma – Sporting CP (8700614) | Over 2.5 (mit ⚠️) | 0:0 – falsch | „Roma hat zu Hause Ball und Chancen (xG für 2,33, Schüsse aufs Tor 8,5), Sporting trifft in jedem Spiel“ – ein offenes Spiel mit drei oder mehr Toren | xG 1,42 : 1,35 (zusammen 2,77, berechnet; Liga Ø Tore 3,34), SoT 3 : 4, Schüsse 13 : 13 – ein ausgeglichenes Spiel mit wenigen Schüssen aufs Tor; es lief der im Bild genannte andere Verlauf | Stand im Topf und fehlte in der Analyse: Romas Heimwert stand auf 2 Spielen, xG 3,02 gegen Slovan Bratislava und 1,64 gegen Real Madrid – ohne das eine Spiel liegt er am Liga Ø xG je Team (1,55). Genannt und zu leicht gewogen: 2 Spiele je Spalte, Roma trifft über seinen xG (2,4 bei 1,67), Sporting auswärts zweimal zu null | Lehre 3 |
| 08.12.2026 | Batch 4 · Nr. 1 | Blackburn Rovers – Norwich City (8566612) | Over 2.5 (mit ⚠️) | 2:2 – richtig (**Glück**) | „Chancen entstehen auf beiden Seiten“ (xG für 1,57 und 1,77), ein Spiel mit Toren auf beiden Seiten | xG 1,01 : 1,11 (zusammen 2,12, berechnet; Liga Ø Tore 2,85), SoT 4 : 3, Schüsse 7 : 9 – vier Tore aus sieben Schüssen aufs Tor; nach den Chancen der andere Verlauf (eng, höchstens zwei Tore) | Stand im Topf und war genannt (Dagegen, ⚠️): Blackburn lässt zu Hause wenige Schüsse aufs Tor zu (3,33), Over 3.5 zu Hause 11 %, Norwich dreimal 1:1 in Folge; gepaart mit den xG dagegen lag das Spiel nur leicht über dem Ligaschnitt | – (Glück; keine Lehre) |

## Lehren auf Probe

Je Lehre: die Lage (Feld, Spalte, Zahl oder Art der Meldung) und was dann richtig gewesen wäre.
„Wieder vorgelegen“ = spätere Spiele, in denen die Lage wieder vorlag, mit dem Ausgang: Tipp richtig
oder falsch, und hätte die Lehre richtig gelegen.

| Nr. | Lehre (Lage → was richtig gewesen wäre) | entstanden aus | wieder vorgelegen in – Tipp – Lehre | Bilanz der Lehre | Stand |
|---|---|---|---|---|---|
| 1 | **Lage:** Die xG beider Teams in den passenden Spalten (Heim „zu Hause“, Gast „auswärts“) liegen zusammen am Ligaschnitt der Tore oder darüber, und für Under 2.5 sprechen nur Torquoten (Under-Quote, Tore pro Spiel, Zu-null-Quote) eines Teams, das unter seinen xG trifft oder unter seinen xG dagegen kassiert. **→** Under 2.5 trägt dann nicht; richtig wäre der Markt gewesen, den die xG tragen (im Ausgangsfall Over 2.5 oder BTTS Ja). | Batch 1 · Nr. 1, 06.12.2026 | Batch 3 · Nr. 4, Roma – Sporting CP (8700614), 08.12.2026 – Tipp Over 2.5 (mit ⚠️) – Lehre spräche für Over 2.5, wie der Tipp – Ergebnis 0:0 bei xG 1,42 : 1,35 (zusammen 2,77 unter dem Ligaschnitt der Tore von 3,34): Tipp falsch, **Lehre falsch** · Batch 4 · Nr. 3, Queens Park Rangers – Wolverhampton Wanderers (8566305), 08.12.2026 – Tipp BTTS Ja (mit ⚠️) – Lehre spräche für Over 2.5 oder BTTS Ja – Ergebnis 0:1 bei xG 1,38 : 1,34 und SoT 4 : 4: Tipp falsch gegen die Chancen – **zählt nicht gegen die Lehre** · Batch 4 · Nr. 4, Swansea City – Bolton Wanderers (8566608), 08.12.2026 – Tipp Over 2.5 (mit ⚠️) – Lehre spräche für Over 2.5, wie der Tipp – Ergebnis 1:2 bei xG 1,48 : 1,49: Tipp richtig, **Lehre richtig** | 1 Fall, 3 Proben: 1 richtig, 1 falsch, 1 ohne Aussage (Ergebnis gegen die Chancen) – Stand 09.12.2026 mit FootyStats-Spieldaten | auf Probe – nicht gestrichen: nur einmal falsch (Roma – Sporting CP), das zweite Spiel ging gegen die Chancen verloren. In allen drei Proben zeigte die Lehre auf denselben Markt wie der Tipp; gegen einen Tipp ist sie noch nicht geprüft. |
| 2 | ~~Over 2.5 auf Torquoten eines Teams, das über seinen xG trifft, bei xG-Summe nur am Ligaschnitt → Over trägt nicht.~~ | Batch 1 · Nr. 3, 06.12.2026 | – | – | **gestrichen am 07.12.2026:** Der Ausgangsfall war nach den FootyStats-Daten Pech, kein falsches Bild. |
| 3 | **Lage:** Der xG-Wert der passenden Spalte, auf dem ein Tor-Tipp steht (xG für oder xG dagegen), stammt aus nur 2 bis 3 Spielen, und eines davon liegt weit über den anderen; ohne dieses eine Spiel liegt der Wert am Liga Ø xG je Team. Daneben stützen den Tipp nur Torquoten (Over-Quote, Tore pro Spiel) eines Teams, das über seinen xG trifft. **→** Over 2.5 trägt dann nicht; richtig wäre im Ausgangsfall Under 2.5 oder BTTS Nein gewesen. | Batch 3 · Nr. 4, 08.12.2026 (Roma zu Hause xG 3,02 gegen Slovan Bratislava und 1,64 gegen Real Madrid, Spaltenwert 2,33) | – | 1 Fall, 0 Proben | auf Probe |

Auf Probe laufen Lehre 1 und Lehre 3.

Verwandt, aber nicht dieselbe Lage (zählt nicht als Probe): Batch 1 · Nr. 4, BTTS Nein richtig, obwohl
Schalke unter seinen xG trifft – dort lagen die xG der passenden Spalten zusammen unter dem Ligaschnitt,
und die Schüsse aufs Tor stützten den Tipp. Batch 1 · Nr. 5, Over 2.5 richtig auf den xG gegen die
jüngsten Torquoten – die Gegenrichtung derselben Lesart.

## Vorschläge an den Nutzer

| Datum | Vorschlag (welche Stelle in `SPIELBILD.md`, alter und neuer Wortlaut) | Fälle | Antwort des Nutzers |
|---|---|---|---|

Noch keine Vorschläge.
