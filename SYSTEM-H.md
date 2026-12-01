# System H („Schattenmarkt“) · Version 0.1 – Forschungsstand, noch kein Tipp-System

Eigenes Modell von Claude, gebaut am 01.12.2026 auf Wunsch des Nutzers („nicht im Netz nach Modellen suchen, sondern ein Modell
bauen, das es nicht im Netz gibt – etwas Eigenständiges“, auf den FootyStats-Daten). Steht neben allen anderen Systemen und
ändert dort nichts. Probe: `system-h/probe-2026-12-01.md`.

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
einem Anbieter wirklich zu holen gibt, ist offen. System H liefert in dieser Fassung **keine Tipps**.

## Wie es sich klären lässt (nichts davon ist gestartet)

- **Probelauf nach vorn:** vor jedem Spieltag je Ecken-Markt die Wahrscheinlichkeit des Modells und die Mindestquote ausgeben;
  der Nutzer vergleicht mit dem Preis seines Anbieters; nach Abpfiff auswerten. Nur das zeigt, ob es das Plus am Schalter gibt.
- **Größere Preis-Probe:** der Quotenvergleich einzelner Anbieter für 5.000 statt 606 Spiele (ein Abruf je Spiel).

## Werkzeuge

- `werkzeuge/h_daten.py holen --cache <Ordner>` – alle Ligen mit den erweiterten Feldern laden.
- `werkzeuge/h_schatten.py --cache <Ordner> [--preise <Ordner aus c_quer_preis.py sammeln>]` – Merkmale, Lernen, Probe.
  Braucht `lightgbm` und `scipy`.
