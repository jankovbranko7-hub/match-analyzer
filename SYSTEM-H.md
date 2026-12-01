# System H („Schattenmarkt“) · Version 0.2 – Probelauf nach vorn (Ecken-Märkte)

Eigenes Modell von Claude, gebaut am 01.12.2026 auf Wunsch des Nutzers („nicht im Netz nach Modellen suchen, sondern ein Modell
bauen, das es nicht im Netz gibt – etwas Eigenständiges“, auf den FootyStats-Daten). Steht neben allen anderen Systemen und
ändert dort nichts. Probe an alten Spielen: `system-h/probe-2026-12-01.md`. Seit 01.12.2026 (Wunsch des Nutzers: „erstelle das
Modell jetzt“) läuft der **Probelauf nach vorn** mit Tagesliste und Tippbuch; das System liegt auf dem Branch `system-h`.

## Gedanke

Der Hauptmarkt (Sieg, Über/Unter 2,5) ist nicht zu schlagen – das haben alle Prüfungen dieses Projekts gezeigt. Jedes Spiel hat
aber Märkte **im Schatten** des Hauptmarkts: Ecken, erste und zweite Halbzeit, Halbzeitstand. Dort sind die Preise gröber, und
FootyStats führt dazu Daten, die bisher kein System hier genutzt hat. Das Modell

1. liest aus dem scharfen Hauptmarkt, **wer das Spiel bestimmt und wie viel darin passiert**;
2. kennt je Team, **wie aus Druck Ecken werden** (Ecken für und gegen, Ecken je gefährlichem Angriff, Anteil vor der Pause),
   wie viel es vor und nach der Pause trifft und kassiert und **wie lange es in seinen Spielen führt oder zurückliegt**
   (aus den Torminuten) – wer zurückliegt, drückt, und wer drückt, holt Ecken;
3. liest die **Eckenleiter** (über 7,5 bis 11,5), den Ecken-Dreiweg und die Halbzeit-Märkte **gegeneinander** und gegen den
   Hauptmarkt;
4. startet beim Preis des Schattenmarkts selbst und lernt nur die Korrektur. Findet es nichts, bleibt der Markt stehen.

Daten: FootyStats `league-matches`, 46 Ligen, 2020/21 bis 30.11.2026, 94.108 Spiele, 118 Merkmale je Spiel – nur aus dem, was
vor dem Anstoß bekannt war. Gelernt an 2020/21–2024/25, geprüft an 2025/26 und 2026/27, die das Modell nie gesehen hat.

## Stand der Probe (01.12.2026) – ehrlich

- **Ecken, zur Quote im FootyStats-Feld: +3,7 % je Einsatz (±2,2; 11.217 Wetten)** – 2025/26 +3,8 %, 2026/27 +3,6 %; mit
  mindestens 2 % Vorteil +6,2 % (±3,2; 6.205). In 31 von 44 Ligen im Plus; große Ligen +4,7 %, übrige +3,5 %. Blind kosten
  dieselben Märkte 4 bis 11 %. Das ist das erste Ergebnis in diesem Projekt, das an ungesehenen Spielen über der Schwankung im
  Plus liegt.
  - Am stärksten: „Gast holt mehr Ecken“ +10,1 % (±7,6; 1.956) und „Heim holt mehr Ecken“ +6,6 % (±8,4; 785); „Ecken über 9,5“
    +2,9 % (±3,1; 4.843).
- **Halbzeit-Märkte:** nichts. Das Modell findet dort kaum Wetten, und die wenigen liegen um null.
- **Der Haken – die Quote.** Das Ecken-Feld von FootyStats liegt in 36 % der Spiele **über** dem besten Preis aller Anbieter,
  die FootyStats im Quotenvergleich nennt. Woher es stammt und von wann es ist, sagt FootyStats nicht.
- **Gegenprobe zu echten Anbieter-Preisen** (606 Spiele aus zwölf großen Ligen): bester Preis der genannten Anbieter −1,1 %
  (±6,9; 1.090 Wetten), mit mindestens 2 % Vorteil +2,6 % (±9,5; 658); 1xbet −0,2 %, Unibet −2,2 %, Pinnacle −10,8 %. Das ist
  „um null“ bei großer Schwankung – die Probe kann das Plus weder bestätigen noch widerlegen.

**Folge:** Das Modell hat in den Ecken-Märkten etwas gefunden, das die Quote im Datensatz nicht weiß. Ob es dieses Plus bei
einem Anbieter wirklich zu holen gibt, ist offen – das klärt der Probelauf. **Kein Gewinnversprechen**; das steht bei jeder
Liste dabei.

## Ablauf (Version 0.2)

**Auslöser:** Der Nutzer schreibt „System H …“, „Schattenmarkt …“ oder „Ecken-Liste [Tage] [Ligen]“.

1. **Vorbereiten** (einmal je Sitzung, rund 5 Minuten): `pip install lightgbm scipy`, dann
   `python3 -I werkzeuge/h_daten.py holen --cache <Ordner>` (323 Abrufe; der Cache liegt außerhalb des Repos).
2. **Tagesliste:** `python3 -I werkzeuge/h_tag.py liste --cache <Ordner> --tage 3 [--ligen …] --eintragen`
   - holt die laufenden Spielzeiten frisch (rund 50 Abrufe) und rechnet alle Spiele der nächsten Tage durch;
   - **Kandidat** ist jede Ecken-Wette, bei der das Modell zur Quote im FootyStats-Feld mindestens 2 % Vorteil sieht
     (über/unter 8,5 · 9,5 · 10,5, „Heim holt mehr Ecken“, „Gast holt mehr Ecken“);
   - je Kandidat: Wahrscheinlichkeit laut Modell, **Mindestquote** (= 1,02 ÷ Wahrscheinlichkeit, aufgerundet), Quote im Feld
     und die Preise echter Anbieter aus dem Quotenvergleich des Spiels (ein Abruf je Spiel mit Kandidaten);
   - „**spielbar**“ heißt: Ein genannter Anbieter zahlt mindestens die Mindestquote. Liegt der beste Preis mehr als 25 % über
     dem Feld, steht „Preis auffällig hoch – prüfen“ dabei (oft ein Datenfehler).
3. **Im Chat:** die Liste als Listen je Spiel, zuerst die „spielbaren“; dazu der Satz „Probelauf, kein Gewinnversprechen“ und
   die Regel für den Nutzer: **nur spielen, wenn der eigene Anbieter mindestens die Mindestquote zahlt.**
4. **Ablage:** `system-h/JJJJ-MM-TT.md` und Tippbuch `system-h/tipps.jsonl` (jeder Kandidat einmal, mit Uhrzeit, Feld-Quote
   und allen echten Preisen); committen und auf `system-h` pushen.
5. **Auswertung:** `python3 -I werkzeuge/h_tag.py auswertung --cache <Ordner>` – Ertrag zur Feld-Quote, zum besten echten
   Preis (nur „spielbar“) und je Anbieter. Im Chat vollständig nennen. Belastbar wird es ab einigen hundert Wetten;
   Maßstab aus der Probe: +6,2 % zur Feld-Quote.

**Fest in dieser Fassung:** Schwelle 2 % Vorteil; fünf Ecken-Märkte; Endmodell `system-h/modell/` (gelernt an allen Spielen bis
30.11.2026, Rundenzahl wie in der Probe). Geändert wird erst nach der Auswertung von mindestens 300 Kandidaten – dann mit neuer
Versionsnummer und neu abgelegtem Modell (`h_schatten.py --cache <Ordner> --speichern system-h/modell`).

**Was die Liste nicht ist:** kein Tipp des Sports-Mole-Checks und keine Empfehlung zu spielen. Halbzeit-Märkte sind nicht
dabei (dort fand die Probe nichts).

## Werkzeuge

- `werkzeuge/h_daten.py holen --cache <Ordner>` – alle Ligen mit den erweiterten Feldern laden.
- `werkzeuge/h_schatten.py --cache <Ordner> [--preise <Ordner aus c_quer_preis.py sammeln>]` – Merkmale, Lernen, Probe;
  mit `--speichern <Ordner>` das Endmodell ablegen. Braucht `lightgbm` und `scipy`.
- `werkzeuge/h_tag.py liste|auswertung --cache <Ordner>` – Tagesliste, Tippbuch, Auswertung des Probelaufs.
