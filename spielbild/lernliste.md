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
| 06.12.2026 | Batch 1 · Nr. 3 | Marseille – Nice (8548747) | Over 2.5 (mit ⚠️) | 1:0 – falsch | „Offenes Spiel in beide Richtungen“: Marseille zu Hause Over 2.5 83 %, 4,33 Tore beider Teams pro Spiel, lässt zu Hause viel zu (xG dagegen 2,01, SoT gegen 7); Nice auswärts xG 1,56 | xG 1,96 : 0,88 (zusammen 2,84, berechnet; API-Football), SoT 5 : 4 – Nice kam kaum zu Chancen, Marseille machte 1 Tor aus xG 1,96 | Stand im Topf und war im ⚠️ genannt: Marseille traf zu Hause weit über seinen xG (2,5 Tore bei xG 1,5); xG der passenden Spalten zusammen 3,06 nur am Ligaschnitt von 2,94 Toren; Marseille L10 Over 40 %; xG dagegen 2,01 auf nur 6 Heimspielen; Nice ohne Diop | Lehre 2 |

## Lehren auf Probe

Je Lehre: die Lage (Feld, Spalte, Zahl oder Art der Meldung) und was dann richtig gewesen wäre.
„Wieder vorgelegen“ = spätere Spiele, in denen die Lage wieder vorlag, mit dem Ausgang: Tipp richtig
oder falsch, und hätte die Lehre richtig gelegen.

| Nr. | Lehre (Lage → was richtig gewesen wäre) | entstanden aus | wieder vorgelegen in – Tipp – Lehre | Bilanz der Lehre | Stand |
|---|---|---|---|---|---|
| 1 | **Lage:** Die xG beider Teams in den passenden Spalten (Heim „zu Hause“, Gast „auswärts“) liegen zusammen am Ligaschnitt der Tore oder darüber, und für Under 2.5 sprechen nur Torquoten (Under-Quote, Tore pro Spiel, Zu-null-Quote) eines Teams, das unter seinen xG trifft oder unter seinen xG dagegen kassiert. **→** Under 2.5 trägt dann nicht; richtig wäre der Markt gewesen, den die xG tragen (im Ausgangsfall Over 2.5 oder BTTS Ja). | Batch 1 · Nr. 1, 06.12.2026 | noch nicht | 1 Fall, 0 Proben | auf Probe |
| 2 | **Lage:** Für Over 2.5 sprechen vor allem Torquoten (Over-Quote, Tore beider Teams pro Spiel) eines Teams, das in der passenden Spalte deutlich über seinen xG trifft, und die xG beider Teams in den passenden Spalten liegen zusammen nur am Ligaschnitt der Tore; ein hoher Wert „xG dagegen“ steht nur auf wenigen Spielen. **→** Over 2.5 trägt dann nicht. | Batch 1 · Nr. 3, 06.12.2026 | noch nicht | 1 Fall, 0 Proben | auf Probe |

Lehre 1 und Lehre 2 sind zwei Seiten derselben Beobachtung: Liegen die xG der passenden Spalten
zusammen am Ligaschnitt, trägt weder ein Under noch ein Over, das nur auf Torquoten steht. Sie bleiben
getrennt, bis die Proben zeigen, ob beide tragen.

Verwandt, aber nicht dieselbe Lage (zählt nicht als Probe): Batch 1 · Nr. 4, BTTS Nein richtig, obwohl
Schalke unter seinen xG trifft – dort lagen die xG der passenden Spalten zusammen unter dem Ligaschnitt,
und die Schüsse aufs Tor stützten den Tipp. Batch 1 · Nr. 5, Over 2.5 richtig auf den xG gegen die
jüngsten Torquoten – die Gegenrichtung derselben Lesart.

## Vorschläge an den Nutzer

| Datum | Vorschlag (welche Stelle in `SPIELBILD.md`, alter und neuer Wortlaut) | Fälle | Antwort des Nutzers |
|---|---|---|---|

Noch keine Vorschläge.
