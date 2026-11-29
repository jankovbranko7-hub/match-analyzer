# Mindestquoten-Check (System D) · Version 1.0 – ARCHIV (ersetzt am 29.11.2026 durch Version 2.0 „Fünf-Regeln-System“, Wunsch des Nutzers)

Aufgebaut am 29.11.2026 auf Wunsch des Nutzers („forsche daraus ein komplett neues System aufzubauen auf diesen Daten“) aus fünf
Wettsystemen der FootyStats-Seite, die der Nutzer als PDF geschickt hat: Über/Unter 2,5 · Europa-League-Kater · Tore in der
1. Halbzeit · 0:0 zur Pause · Heim-xG-Vorteil. Es steht **neben** dem Sports-Mole-Check (System B) und dem Zahlen-Check (System C)
und ändert dort nichts. Welches System gilt, bestimmt der Nutzer mit seinem Auftrag: „System D …“ oder „Mindestquoten-Check …“ =
dieses System.

**Quoten:** System D verwendet Quoten (aus FootyStats). Im Sports-Mole-Check bleiben Quoten ausgeschlossen.

## Was die Prüfung ergeben hat (Grundlage aller Regeln)

Alle fünf PDF-Regeln wurden genau nachgespielt – an 94.029 Ligaspielen aus 46 Ligen, Spielzeiten 2020/21 bis 2026/27, mit den
Quoten von FootyStats; dazu je PDF der **Nachbau** derselben Liga und desselben Zeitraums (`system-d/pruefung-2026-11-29.md`,
Werkzeug `werkzeuge/d_test.py`). Zeitraum A (2020/21–2024/25) zum Einstellen, Zeitraum B (2025/26–2026/27) zum Nachprüfen.

1. **Keine der fünf Regeln bringt den Gewinn, den das PDF nennt – alle liegen im Minus.**
   - Über/Unter 2,5: PDF +50,5 % und +66,6 % (MLS) · Nachbau −7,8 % und +7,6 % · alle Ligen −6,5 % (A) und −7,2 % (B).
   - Tor in der 1. Halbzeit: PDF +28,0 % (Brasilien 2021) · Nachbau −20,3 % · alle Ligen −3,6 % und −5,1 %.
   - Heim-xG-Vorteil (1X): PDF +14,6 % · Nachbau −5,5 % · alle Ligen −6,0 % und −7,6 %.
   - Europa-League-Kater (auf den Gegner): PDF +25,7 % · Nachbau −10,4 % · alle Fälle −19,1 % und −17,1 %.
   - 0:0 zur Pause: Das PDF nennt keine Zahlen. Nach einem 0:0 fallen in 42 % der Spiele noch 2 oder mehr Tore (mit „AVG Goals“
     ab 2,50: 44–46 %) – nötig wäre eine Quote ab etwa 2,20–2,26.
2. **Die Zahl der PDFs („Combined %“) weiß nichts, was nicht schon in der Quote steckt.** Ihr bestes Gewicht neben dem Markt ist
   0,05; wo sie und der Markt auseinanderliegen, hat der Markt recht (PDF-Zahl 69 %, Markt 49 %, eingetroffen 50 %). Dasselbe gilt
   für den xG-Abstand und die „AVG Goals“. Die eigenen Zahlen stimmen mit den FootyStats-Werten überein (Korrelation 0,99) – es
   liegt nicht an einer anderen Rechnung.
3. **Die richtige Liga zu wählen trägt nicht:** Ligen, die in A im Plus lagen, lagen in B wieder im Minus.
4. **Der Grundgedanke der PDFs ist richtig, nur ihre Wahrscheinlichkeit ist falsch:** „Wette nur, wenn deine Wahrscheinlichkeit
   größer ist als die der Quote.“ Die Wahrscheinlichkeit, die im Rückblick stimmte, ist die des Marktes selbst (Quote ohne
   Marge), an alten Spielen nachgeeicht: Wer genau zu dieser fairen Quote gespielt hätte, läge bei −0,6 % bis +0,1 % (Zeitraum B)
   – also bei null.
5. **Die übliche Quote liegt im Mittel 7 bis 10 % unter der Quote, ab der sich Spielen nicht mehr gegen einen richtet.** Das ist
   die Marge des Anbieters. Eine Regel mit nachgewiesenem Gewinn zur üblichen Quote gibt es auch in diesen fünf Systemen nicht.

## Grundsätze

1. **Kein Gewinnversprechen.** System D sagt, ab welcher Quote eine Wette im Schnitt nichts mehr kostet. Darunter wird nicht gespielt.
2. **Gewettet wird nie auf eine Statistik, sondern nur auf einen Preis.** Keine Richtung aus „Combined %“, xG-Abstand, „AVG
   Goals“, Europapokal-Belastung, Form oder Tabelle – das alles ist geprüft und steckt in der Quote.
3. **Die Mindestquote** = faire Quote (1 geteilt durch die geeichte Markt-Wahrscheinlichkeit) mal 1,02 (Sicherheitsaufschlag),
   auf zwei Stellen aufgerundet.
4. **Einfach und schnell:** ein Werkzeuglauf, eine Gegenprobe, Liste raus. Keine Agenten, keine Abwägung von Hand.
5. **Alles wird gemessen** – jede gelistete Zeile kommt ins Tippbuch, auch wenn nicht gespielt wird.
6. **Änderungen nur mit Nachweis:** erst an alten Spielen mit getrenntem Nachprüf-Teil testen, dann eine Änderung nach der anderen.

## Die zwei Teile

**Teil 1 – vor dem Spiel** (Märkte der PDFs 1, 3 und 5). Je Spiel wird je Marktgruppe die wahrscheinlichere Seite gelistet, wenn
ihre geeichte Wahrscheinlichkeit zwischen 55 % und 90 % liegt:

- Über 2,5 oder Unter 2,5 Tore
- Tor in der 1. Halbzeit (Über 0,5 Tore 1. Halbzeit)
- Doppelte Chance 1X oder X2

Je Zeile: geeichte Markt-Wahrscheinlichkeit, **Mindestquote**, übliche Quote (FootyStats) und was Spielen zur üblichen Quote im
Schnitt kostet. Die Liste zeigt zuerst die Zeilen, die der Mindestquote am nächsten sind.

**Teil 2 – Pause** (PDF 4). Je Spiel steht vorab fest, ab welcher Quote die Wette „noch mindestens 2 Tore“ (Über 1,5 Tore) sich
lohnt, **falls es zur Halbzeit 0:0 steht**, und ab welcher Quote „asiatisch Über 1“ (Geld zurück bei genau einem Tor). Die
Wahrscheinlichkeit kommt aus der Vorab-Quote „2. Halbzeit über 1,5“, geeicht an 20.612 Spielen mit 0:0 zur Pause (nachgeprüft an
6.466): Nach einem 0:0 liegt sie rund 2,5 Punkte tiefer, als der Markt vor dem Spiel für die 2. Halbzeit nennt. Die „AVG Goals“
des PDFs sagen dasselbe schlechter voraus und bringen daneben nichts.

**Nicht übernommen** (geprüft, ohne Wert): die Wettregeln der PDFs 1, 3 und 5 als Tipp-Geber; der Europa-League-Kater in beiden
Richtungen (auf den Gegner −19,1 % und −17,1 %; auf das Europapokal-Team als Favorit etwa null bei EL/ECL, aber −3 % bis −4 % nach der
Champions League und von Spielzeit zu Spielzeit zwischen −7,5 % und +4,6 % – Zufall, kein Befund).

## Spielregeln

1. **Gespielt wird nur, wenn der eigene Anbieter mindestens die Mindestquote zahlt.** Sonst nicht – auch nicht „fast“.
2. **Vor dem Setzen auffrischen**, wenn die Liste älter als etwa sechs Stunden ist: Die Mindestquote folgt dem Markt.
3. **Vorsicht bei auffällig hohen Quoten:** Zahlt der eigene Anbieter mehr als 10 % über der Mindestquote, wird nicht gespielt,
   bevor die Liste aufgefrischt ist – meist steckt eine Neuigkeit (Ausfall, Aufstellung) oder ein Fehler dahinter.
4. **Pause:** nur bei genau 0:0 zur Halbzeit; nicht nach einem Platzverweis in der 1. Halbzeit (nicht gesondert geprüft).
5. **Nur Einzelwetten.** Keine Kombiwetten.
6. **Immer derselbe Einsatz:** eine Einheit = 1 % des Spielgeldes, das der Nutzer für sich festgelegt hat und verlieren kann.
7. **Monatsgrenze:** Sind in einem Kalendermonat 10 Einheiten verloren, ist bis zum Monatsende Pause.
8. Wer trotzdem zur üblichen Quote spielt, zahlt im Schnitt, was in der Spalte „kostet“ steht (im Rückblick −4 % bis −7 %).

## Ablauf eines Auftrags

1. **Auslöser:** Der Nutzer schreibt „System D“ oder „Mindestquoten-Check“, auf Wunsch mit Tag und Liga (ohne Tag: heute).
2. Claude lässt `werkzeuge/d_tag.py liste --cache <Ordner> --tag <JJJJ-MM-TT> [--liga …] --eintragen` laufen, speichert die Liste
   unter `system-d/JJJJ-MM-TT.md` und macht die **Gegenprobe:** zweiter Lauf, Vergleich der gezeigten Zeilen; Uhrzeit mit
   `TZ=Europe/Berlin date`.
3. **Im Chat** (handytauglich, Liste): Teil 1 – je Zeile Anstoß, Liga, Paarung, Markt, Markt-Wahrscheinlichkeit, Mindestquote,
   übliche Quote, „kostet“. Teil 2 – je Spiel die zwei Pausen-Mindestquoten (bei vielen Spielen die der gewünschten Liga oder die
   Spiele, die der Nutzer nennt). Immer mit dem Satz: gespielt wird nur ab der Mindestquote, kein Gewinnversprechen.
4. **Meldet der Nutzer eine gespielte Wette** (Spiel, Markt, Quote), trägt Claude sie mit `d_tag.py gespielt` ein. Hilfreich ist
   auch die Quote, die sein Anbieter gezeigt hat, wenn sie **unter** der Mindestquote lag – so wird sichtbar, wie weit die
   Anbieter entfernt sind.
5. **Auswertung:** „Auswertung System D“ → `werkzeuge/d_tag.py auswertung --cache <Ordner>`, vollständig im Chat.
6. Tagesliste und Tippbuch werden committet und gepusht wie die Listen der anderen Systeme.

## Messen, Bericht, Abbruch

- **Tippbuch** (`system-d/tipps.jsonl`): jede gelistete Zeile mit Markt, Wahrscheinlichkeit, Mindestquote, üblicher Quote, später
  Ergebnis; gespielte Wetten mit der gemeldeten Quote; je Spiel die Pausen-Werte und ob es 0:0 zur Halbzeit stand.
- **Bericht an den Nutzer** nach je 300 ausgewerteten Zeilen von Teil 1 und nach je 50 gespielten Wetten: erwartete gegen
  eingetroffene Treffer; Ertrag zur Mindestquote (Erwartung etwa +2 %), zur üblichen Quote (Erwartung −4 % bis −7 %) und zu den
  gespielten Quoten.
- **Abbruch:** Liegen die Treffer nach 600 Zeilen um mehr als 3 Punkte unter den erwarteten, wird die Spielregel ausgesetzt und
  die Eichung neu geprüft.
- **Version 1.0 bleibt unverändert**, bis 600 Zeilen ausgewertet sind – außer bei einem Fehler im Werkzeug.

## Forschung – was vielleicht mehr bringen könnte (nichts davon ist Regel)

1. **Quoten mehrerer Anbieter:** Die Mindestquote wird nur erreicht, wenn ein Anbieter deutlich mehr zahlt als üblich. Wie oft das
   vorkommt, lässt sich mit den Daten von FootyStats nicht sagen – das Tippbuch misst es.
2. **Quoten während des Spiels:** Für die Pausen-Regel fehlen echte Halbzeit-Quoten. Jede Quote, die der Nutzer bei 0:0 zur Pause
   sieht und meldet, ist ein Messpunkt.
3. **Weitere Pausenstände** (1:0, 1:1) nach demselben Muster – nur mit Test.

## Grenzen

- Die Quoten kommen aus dem FootyStats-Datenstrom; welcher Anbieter und welcher Zeitpunkt, steht dort nicht.
- Das Feld „Doppelte Chance“ ist bei FootyStats seit 2025/26 in rund einem Drittel der Spiele falsch belegt. System D rechnet
  1X/X2 darum mit dem Preis aus Sieg- und Remis-Quote; echte Quoten der Doppelten Chance liegen meist rund 1,5 % höher.
- Geeicht sind 46 Vereinsligen des FootyStats-Abos. Pokal- und Europapokalspiele bewertet System D nicht.
- Die Mindestquote ist eine Schätzung mit Schwankung (im Rückblick ±1 bis ±1,5 Punkte Ertrag); der Aufschlag von 2 % ist dafür da.
- Wetten bleibt im Schnitt ein Verlustgeschäft; System D zeigt die Grenze, ab der es das nicht mehr ist, und misst nach.

## Werkzeuge und Dateien

- `werkzeuge/d_daten.py` – lädt alle Ligen des Abos schlank in einen Cache-Ordner außerhalb des Repos (`holen`, `stand`).
- `werkzeuge/d_test.py` – Prüfung der fünf PDF-Regeln, Preis-Karte, Eichung (Abschnitt 8 gibt die Festwerte aus).
- `werkzeuge/d_modell.py` – Rechenkern (Markt ohne Marge, Eichung, Mindestquote); Festwerte eingefroren.
- `werkzeuge/d_tag.py` – Tagesliste (`liste`), gespielte Wetten (`gespielt`), Auswertung (`auswertung`).
- `system-d/pruefung-2026-11-29.md` – Ergebnis der Prüfung · `system-d/JJJJ-MM-TT.md` – Tageslisten · `system-d/tipps.jsonl` – Tippbuch.
- Der Schlüssel bleibt in der Umgebung (`APIKEY`) und wird nie ausgegeben oder gespeichert.
