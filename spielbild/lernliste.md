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

Noch keine Fälle.

## Lehren auf Probe

Je Lehre: die Lage (Feld, Spalte, Zahl oder Art der Meldung) und was dann richtig gewesen wäre.
„Wieder vorgelegen“ = spätere Spiele, in denen die Lage wieder vorlag, mit dem Ausgang: Tipp richtig
oder falsch, und hätte die Lehre richtig gelegen.

| Nr. | Lehre (Lage → was richtig gewesen wäre) | entstanden aus | wieder vorgelegen in – Tipp – Lehre | Bilanz der Lehre | Stand |
|---|---|---|---|---|---|

Noch keine Lehren.

## Vorschläge an den Nutzer

| Datum | Vorschlag (welche Stelle in `SPIELBILD.md`, alter und neuer Wortlaut) | Fälle | Antwort des Nutzers |
|---|---|---|---|

Noch keine Vorschläge.
