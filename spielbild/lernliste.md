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

## Lehren auf Probe

Je Lehre: die Lage (Feld, Spalte, Zahl oder Art der Meldung) und was dann richtig gewesen wäre.
„Wieder vorgelegen“ = spätere Spiele, in denen die Lage wieder vorlag, mit dem Ausgang: Tipp richtig
oder falsch, und hätte die Lehre richtig gelegen.

| Nr. | Lehre (Lage → was richtig gewesen wäre) | entstanden aus | wieder vorgelegen in – Tipp – Lehre | Bilanz der Lehre | Stand |
|---|---|---|---|---|---|
| 1 | **Lage:** Die xG beider Teams in den passenden Spalten (Heim „zu Hause“, Gast „auswärts“) liegen zusammen am Ligaschnitt der Tore oder darüber, und für Under 2.5 sprechen nur Torquoten (Under-Quote, Tore pro Spiel, Zu-null-Quote) eines Teams, das unter seinen xG trifft oder unter seinen xG dagegen kassiert. **→** Under 2.5 trägt dann nicht; richtig wäre der Markt gewesen, den die xG tragen (im Ausgangsfall Over 2.5 oder BTTS Ja). | Batch 1 · Nr. 1, 06.12.2026 | Batch 3 · Nr. 4, Roma – Sporting CP (8700614), 08.12.2026 – Tipp Over 2.5 (mit ⚠️) – Lehre spräche für Over 2.5, wie der Tipp – Ergebnis 0:0: Tipp falsch, **Lehre falsch** · Batch 4 · Nr. 3, Queens Park Rangers – Wolverhampton Wanderers (8566305), 08.12.2026 – Tipp BTTS Ja (mit ⚠️) – Lehre spräche für Over 2.5 oder BTTS Ja – Ergebnis 0:1: Tipp falsch, **Lehre falsch** · Batch 4 · Nr. 4, Swansea City – Bolton Wanderers (8566608), 08.12.2026 – Tipp Over 2.5 (mit ⚠️) – Lehre spräche für Over 2.5, wie der Tipp – Ergebnis 1:2: Tipp richtig, **Lehre richtig** | 1 Fall, 3 Proben: 1 richtig, 2 falsch (Endstände vom 08.12. nach API-Football, FootyStats-Gegenprobe steht aus) | auf Probe – lag zweimal falsch; über das Streichen wird entschieden, sobald die FootyStats-Spieldaten der beiden Spiele da sind (waren die Chancen da, war es Pech; sonst wird die Lehre gestrichen) |
| 2 | ~~Over 2.5 auf Torquoten eines Teams, das über seinen xG trifft, bei xG-Summe nur am Ligaschnitt → Over trägt nicht.~~ | Batch 1 · Nr. 3, 06.12.2026 | – | – | **gestrichen am 07.12.2026:** Der Ausgangsfall war nach den FootyStats-Daten Pech, kein falsches Bild. |

Auf Probe läuft damit nur Lehre 1.

Verwandt, aber nicht dieselbe Lage (zählt nicht als Probe): Batch 1 · Nr. 4, BTTS Nein richtig, obwohl
Schalke unter seinen xG trifft – dort lagen die xG der passenden Spalten zusammen unter dem Ligaschnitt,
und die Schüsse aufs Tor stützten den Tipp. Batch 1 · Nr. 5, Over 2.5 richtig auf den xG gegen die
jüngsten Torquoten – die Gegenrichtung derselben Lesart.

## Vorschläge an den Nutzer

| Datum | Vorschlag (welche Stelle in `SPIELBILD.md`, alter und neuer Wortlaut) | Fälle | Antwort des Nutzers |
|---|---|---|---|

Noch keine Vorschläge.
