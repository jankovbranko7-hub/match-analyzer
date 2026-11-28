# Zahlen-Check (System C) · Version 1.0

Eigenes System von Claude, aufgebaut am 28.11.2026 mit ausdrücklicher Erlaubnis des Nutzers („du hast die Erlaubnis, dein eigenes
vollständiges System aufzubauen, mit allem, was du brauchst und was du hinzufügen möchtest“). Es steht **neben** dem
Sports-Mole-Check (System B, `SPORTSMOLE-CHECK.md`) und ändert dort nichts. Welches System gilt, bestimmt der Nutzer mit seinem
Auftrag: „Analyse …“ = Sports-Mole-Check wie bisher; „System C …“ oder „Zahlen-Check …“ = dieses System.

**Quoten:** System C verwendet Quoten (aus FootyStats) – ohne Preis lässt sich nicht prüfen, ob ein Tipp sich lohnt. Im
Sports-Mole-Check bleiben Quoten ausgeschlossen.

## Was die Prüfung ergeben hat (Grundlage aller Regeln)

Geprüft an zwölf Ligen, Spielzeiten 2021/22 bis heute, 18.205 Spiele mit Quoten; eingestellt auf 2022/23–2024/25, nachgeprüft auf
2025/26 und 2026/27 (`system-c/pruefung-2026-11-28.md`, Werkzeug `werkzeuge/c_test.py`):

1. **Der Markt sagt Spiele besser vorher als jede Rechnung, die ich aus Ergebnissen, Toren und xG bauen konnte.** Das beste
   Gewicht meiner Rechnung neben dem Markt ist praktisch null.
2. **Wo meine Rechnung und der Markt auseinanderliegen, hat der Markt recht.** Nach der Rechnung zu spielen verlor 9 bis 27 % je
   Einsatz – mehr als blindes Spielen.
3. **Blind spielen kostet 5 bis 12 % je Einsatz** (die Marge des Anbieters), bei hohen Quoten bis 26 %.
4. **Nur an einer Stelle ist der Preis annähernd fair:** Sieg hoher Favoriten (Markt nennt mindestens 75 %) bei kleiner Marge –
   im Rückblick +0,7 % (478 Wetten) und +1,4 % (203 Wetten) je Einsatz, Treffer 85 %. Das ist „etwa null“, kein Gewinn.
5. **Eine Regel mit nachgewiesenem Gewinn habe ich nicht gefunden.**

Dazu aus dem Rückblick-Test ohne Quoten (`tipps/sportsmole/rueckblick-2026-11-28.md`): Die letzten 6 Spiele sagen über die
Saisonbilanz hinaus fast nichts; Tor-Märkte sind aus Tabellen- und Formzahlen kaum vorherzusagen.

## Grundsätze

1. **Kein Gewinnversprechen.** System C sagt, wie wahrscheinlich etwas ist und was Spielen dort im Schnitt kostet. Wer spielt,
   spielt zur Unterhaltung; das System hält die Kosten so klein wie möglich und misst nach.
2. **Die beste Schätzung ist der Markt.** Die Wahrscheinlichkeit jedes Marktes wird aus den Quoten gerechnet, ohne die Marge des
   Anbieters (Potenz-Umrechnung – im Rückblick stimmte sie: genannt 77 %, eingetroffen 78 %).
3. **Der Preis entscheidet, nicht die Trefferquote.** „Preis“ = Markt-Wahrscheinlichkeit × Quote − 1: was ein Einsatz im Schnitt
   bringt, wenn der Markt recht hat. 0 % wäre ein fairer Preis; je weiter im Minus, desto teurer.
4. **Keine Richtung aus Form, Tabelle, Teamnews oder Lage.** Das alles steckt schon in der Quote; meine eigene Rechnung steht nur
   als zweite Meinung daneben und entscheidet nichts.
5. **Einfach und schnell:** ein Werkzeuglauf, eine Gegenprobe, Liste raus. Keine Agenten, keine Abwägung von Hand.
6. **Alles wird am Preis gemessen** – jeder gelistete Markt kommt mit Quote ins Tippbuch.
7. **Änderungen nur mit Nachweis:** erst an alten Spielen mit getrenntem Nachprüf-Teil testen, dann eine Änderung nach der anderen.

## Die drei Stufen

Je Spiel wird der wahrscheinlichere der beiden Sieg-Märkte (Heimsieg, Auswärtssieg) angesehen:

- **Stufe A – „fairer Preis“:** Der Markt nennt für den Sieg mindestens 75 % **und** der Preis ist nicht schlechter als −2 %.
  Rückblick: +0,7 % und +1,4 % je Einsatz (478 und 203 Wetten), Treffer 85 %. Ehrliche Erwartung: zwischen −2 % und 0.
- **Stufe B – „teurer Favorit“:** mindestens 75 %, aber der Preis ist schlechter als −2 %. Rückblick: −2,6 % und −2,2 %.
- **Stufe C – „nicht spielen“:** alles andere – alle Spiele ohne so hohen Favoriten und **alle Tor-Märkte** (Über/Unter 2,5,
  Beide treffen). Rückblick: −2 % bis −12 % je Einsatz, je nach Markt. Für Stufe C nennt die Liste nur zur Information den
  wahrscheinlichsten der sechs Märkte mit seiner Wahrscheinlichkeit.

In der laufenden Spielzeit waren bisher 60 von 1.399 Spielen Stufe A (etwa 4 %) und 53 Stufe B.

## Spielregeln (für den Fall, dass gespielt wird)

1. **Gespielt wird nur Stufe A.** Stufe B und C sind Beobachtung.
2. **Mindestquote:** die Quote der Liste. Zahlt der eigene Anbieter weniger, wird das Spiel nicht gespielt – dann ist der Preis
   schlechter als geprüft.
3. **Nur Einzelwetten.** Keine Kombiwetten (dort wird die Marge jedes Spiels miteinander malgenommen).
4. **Immer derselbe Einsatz:** eine Einheit = 1 % des Spielgeldes, das der Nutzer für sich festgelegt hat und verlieren kann.
   Nach Verlusten wird nicht erhöht, nach Gewinnen auch nicht.
5. **Monatsgrenze:** Sind in einem Kalendermonat 10 Einheiten verloren, ist bis zum Monatsende Pause.
6. Bei 85 % Trefferquote kommen trotzdem Serien vor: Im Schnitt geht etwa jeder siebte Tipp verloren, zwei Fehltipps in Folge
   sind normal. Ein Fehltipp kostet eine ganze Einheit, ein Treffer bringt nur etwa 0,2.

## Ablauf eines Auftrags

1. **Auslöser:** Der Nutzer schreibt „System C“ oder „Zahlen-Check“, auf Wunsch mit Tag (ohne Tag: heute). Die Quoten stehen in
   FootyStats meist erst ein bis zwei Tage vor dem Spiel vollständig.
2. Claude lässt `werkzeuge/c_tag.py liste --tag <JJJJ-MM-TT> --eintragen` laufen (zwölf Ligen), speichert die Liste unter
   `system-c/JJJJ-MM-TT.md` und macht die **Gegenprobe:** zweiter Lauf, Vergleich der Stufe-A- und -B-Spiele; Anstoßzeiten, jede
   Zeile „Hinweis“ (auffällige Marge, Team mit wenigen Spielen) gelesen; Uhrzeit mit `TZ=Europe/Berlin date`.
3. **Im Chat** (handytauglich, Liste): zuerst Stufe A, dann Stufe B, je Spiel Anstoß, Liga, Paarung, Markt, Markt-Wahrscheinlichkeit,
   Mindestquote, Preis; für Stufe C nur die Zahl der Spiele (die Einzelspiele auf Wunsch). Immer mit dem Satz, dass Stufe A im
   Rückblick etwa null brachte und kein Gewinn versprochen ist.
4. **Zeit:** Die Liste geht spätestens zwei Stunden vor dem ersten Anstoß raus. Auf Wunsch kurz vor dem Anstoß auffrischen: Hat
   sich die Quote geändert, gilt die neue Stufe.
5. **Auswertung:** Schreibt der Nutzer „Auswertung System C“, läuft `werkzeuge/c_tag.py auswertung`: je Stufe Treffer gegen die
   laut Markt erwarteten Treffer und Gewinn/Verlust in Einheiten, vollständig im Chat.
6. Tagesliste und Tippbuch werden committet und gepusht wie die Listen des Sports-Mole-Checks.

## Messen, Bericht, Abbruch

- **Tippbuch** (`system-c/tipps.jsonl`): jedes gelistete Spiel mit Markt, Markt-Wahrscheinlichkeit, Quote, Preis, Stufe, später
  Ergebnis und Treffer – auch Stufe B und C, damit sich prüfen lässt, ob die Wahrscheinlichkeiten weiter stimmen.
- **Bericht an den Nutzer** nach je 100 Stufe-A-Tipps mit Ergebnis. Erwartung: rund 85 Treffer, Ertrag um null; bei 100 Tipps
  schwankt der Ertrag um etwa ±8 Punkte – ein Plus oder Minus in dieser Größe ist Zufall, kein Befund.
- **Abbruch:** Liegt Stufe A nach 300 Tipps schlechter als −5 % je Einsatz, wird die Spielregel ausgesetzt und die Ursache gesucht
  (z. B. andere Quoten als geprüft).
- **Version 1.0 bleibt unverändert**, bis 300 Stufe-A-Tipps ausgewertet sind – außer bei einem Fehler im Werkzeug.

## Forschung – was vielleicht mehr bringen könnte (nichts davon ist Regel)

Jede Idee wird zuerst gegen den Preis getestet und nur mit Nachweis auf ungesehenen Spielen zur Regel:

1. **Bessere Quoten:** Jedes Prozent bessere Quote ist ein Prozent mehr Ertrag – der einzige sichere Hebel. Dafür bräuchte es die
   Quoten mehrerer Anbieter.
2. **Die Tipps des Sports-Mole-Checks am Preis messen:** je Tipp die Quote mitschreiben und nach 100 Tipps sehen, ob „Spielen: ja“
   den Markt schlägt. Nur auf Wunsch des Nutzers, weil der Sports-Mole-Check Quoten ausschließt.
3. **Neuigkeiten kurz vor dem Anpfiff** (Aufstellungen), bevor der Preis reagiert – nur mit Test.

## Grenzen

- Die Quoten kommen aus dem FootyStats-Datenstrom; welcher Anbieter und welcher Zeitpunkt, steht dort nicht. Der eigene Anbieter
  kann anders zahlen – darum die Mindestquote.
- Geprüft sind zwölf Ligen (Bundesliga, 2. Bundesliga, Premier League, Championship, League One, La Liga, Serie A, Ligue 1,
  Eredivisie, Liga Portugal, Süper Lig, Schottland Premiership) über gut vier Spielzeiten. Das ist viel, aber keine Garantie.
- Pokal- und Europapokalspiele bewertet System C nicht (nicht geprüft).
- Wetten bleibt ein Verlustgeschäft im Schnitt; System C macht es nur so billig wie möglich.

## Werkzeuge und Dateien

- `werkzeuge/c_modell.py` – Rechenkern (Teamstärken, Tor-Erwartung, Markt-Umrechnung).
- `werkzeuge/c_test.py` – Prüfung an alten Spielen (`--suche` stellt die Festwerte der Rechnung neu ein).
- `werkzeuge/c_tag.py` – Tagesliste (`liste`) und Auswertung (`auswertung`).
- `system-c/pruefung-2026-11-28.md` – Ergebnis der Prüfung · `system-c/JJJJ-MM-TT.md` – Tageslisten · `system-c/tipps.jsonl` – Tippbuch.
- Rohdaten (ein FootyStats-Abruf je Saison) liegen in einem Cache-Ordner außerhalb des Repos (`--cache`); der Schlüssel bleibt in
  der Umgebung (`APIKEY`) und wird nie ausgegeben oder gespeichert.
