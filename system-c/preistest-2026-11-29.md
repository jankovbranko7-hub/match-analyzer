# Bester-Preis-Test · Was bringt der Quotenvergleich? (29.11.2026)

Auftrag des Nutzers vom 29.11.2026 („Ja“ auf die Frage, ob der OddAlerts-Schlüssel auf Quoten mehrerer Anbieter geprüft werden
soll). Forschung zu System C – **keine Regel, kein System geändert**; im Sports-Mole-Check bleiben Quoten und Odd Alerts
ausgeschlossen.

**Daten:** OddAlerts `odds/history` (Eröffnungs- und Schlussquote je Anbieter), zwölf Ligen, alle abgeschlossenen Spiele vom
01.07.2023 bis 29.11.2026: 14.579 Spiele, davon 14.521 mit Pinnacle-Schlussquote im Sieg-Markt. Anbieter: Pinnacle, Bet365,
William Hill, 1xBet (durchgehend), seit 2025 teils auch Kambi, Betano, FanDuel; die Betfair-Börse wurde nicht mitgezählt
(Kommission). „Weiche Anbieter“ = alle außer Pinnacle. Maßstab = Pinnacle-Schlussquote ohne Marge (Potenz-Umrechnung wie in
System C). Zeitraum A = Spiele bis 30.06.2025, B = danach (zum Nachprüfen). „±“ = 2 Standardfehler.
Aufruf: `python3 -I werkzeuge/c_preis_sammeln.py --cache <Ordner>` (rund 70 Minuten), dann
`python3 -I werkzeuge/c_preis_auswerten.py --cache <Ordner>`. Die Quoten-Rohdaten liegen nur im Cache, nicht im Repo.

## Lesart (Claude)

1. **Der beste Preis halbiert den Verlust beim blinden Wetten.** Sieg-Markt: Durchschnitt der weichen Anbieter −7,6 % / −7,9 %
   (A / B), bester weicher Preis −4,6 % / −4,0 %, bester Preis aller −3,5 % / −3,0 %. Über/Unter 2,5: −5,9 % / −5,5 % →
   −3,7 % / −2,8 % → −2,6 % / −2,0 %. Beide treffen: −6,8 % / −7,1 % → −4,7 % / −5,0 % → −3,1 % / −3,1 %. Das sind 3 bis 4
   Punkte allein durch den Vergleich – mehr, als irgendein geprüfter Analyse-Baustein gebracht hat. Im Minus bleibt es trotzdem.
2. **Nur wetten, wenn ein weicher Anbieter mehr zahlt als der faire Pinnacle-Schlusspreis:** Sieg-Markt +4,1 % (±3,9) in A,
   −1,0 % (±4,6) in B; Über/Unter 2,5 +2,8 % (±3,8) / +0,5 % (±4,7), bei mindestens 2 % Vorteil +3,9 % (±5,6) / +4,7 % (±7,6);
   Beide treffen −3,5 % / −3,7 %. Also: aus rund −5 % wird etwa null bis leicht plus; **im Nachprüf-Zeitraum nicht gesichert
   über null**. Solche Preise gibt es bei rund 20 % der Ausgänge im Sieg-Markt und 15 % bei Über/Unter.
3. **Klare Favoriten (Pinnacle mindestens 75 %):** Pinnacle +0,5 % / −0,8 %, Durchschnitt weich +0,6 % / −1,0 %, bester weicher
   Preis +2,3 % (±3,4) / +1,4 % (±4,8). Bestätigt „etwa null“ aus der Prüfung vom 28.11.; der beste Preis hebt es um rund 2
   Punkte – innerhalb der Schwankung.
4. **Früh zum Eröffnungspreis** (wenn er über dem fairen Pinnacle-Eröffnungspreis liegt): Über/Unter 2,5 +7,3 % (±3,3) in A und
   +2,2 % (±4,0) in B, Sieg-Markt +3,2 % (±3,4) / +0,5 % (±4,3), Beide treffen +5,9 % / −1,8 %. Die besten Zahlen des Tests,
   aber **mit Vorbehalt**: Die Daten sagen nicht, ob die Eröffnungspreise der Anbieter zur selben Zeit galten – ein früher Preis
   eines Anbieters lässt sich in Wirklichkeit oft nicht mit dem späteren Pinnacle-Preis vergleichen. Obergrenze, kein Nachweis.
5. **Wer den besten Preis hat:** 1xBet in 45 % der Fälle, Bet365 in 33 %, William Hill in 13 %.

**Grenzen (wichtig für die Praxis):** (a) Schlussquoten verschiedener Anbieter sind nicht zeitgleich erfasst; (b) weiche
Anbieter begrenzen Kunden, die dauerhaft die besten Preise nehmen; (c) in Deutschland fällt auf jeden Einsatz Wettsteuer an
(5,3 %), die viele Anbieter an den Kunden weitergeben – das frisst einen Vorteil von 2 bis 4 % vollständig auf; (d) nicht
jeder der Anbieter ist für jeden Kunden nutzbar; (e) rund 60 Zellen – einzelne Ausreißer entstehen durch Zufall, darum zählt
nur, was in A und B gleich ausfällt.

**Fazit:** Der Preis ist der stärkste Hebel, den dieses Projekt bisher gemessen hat (3 bis 4 Punkte), aber allein macht er aus
einem Verlust nur „etwa null“ – und nach Wettsteuer wieder ein Minus. Einen nachgewiesenen Gewinn zeigt auch dieser Test nicht.

## Vollständige Ausgabe

```
Spiele mit Pinnacle-Schlussquote (Sieg-Markt): 14521
Zeilen (Spiel × Markt × Ausgang): 96703 · A 60703 · B 36000
Anbieter je Zeile (weiche Anbieter): [(1, 8), (2, 11956), (3, 60738), (4, 14968), (5, 3046), (6, 5987)]

===== 1 · Blind wetten: Ertrag je nach Preis =====
Sieg/Remis/Sieg · A: Pinnacle -5.4 % (±2.0; 26061 Wetten, Treffer 33 %) | Schnitt weiche Anbieter -7.6 % (±1.9; 26061 Wetten, Treffer 33 %) | bester weicher Preis -4.6 % (±2.0; 26061 Wetten, Treffer 33 %) | bester Preis aller -3.5 % (±2.0; 26061 Wetten, Treffer 33 %)
Sieg/Remis/Sieg · B: Pinnacle -4.8 % (±2.4; 17502 Wetten, Treffer 33 %) | Schnitt weiche Anbieter -7.9 % (±2.3; 17502 Wetten, Treffer 33 %) | bester weicher Preis -4.0 % (±2.4; 17502 Wetten, Treffer 33 %) | bester Preis aller -3.0 % (±2.4; 17502 Wetten, Treffer 33 %)
Über/Unter 2,5 · A: Pinnacle -4.0 % (±1.5; 17290 Wetten, Treffer 50 %) | Schnitt weiche Anbieter -5.9 % (±1.5; 17290 Wetten, Treffer 50 %) | bester weicher Preis -3.7 % (±1.5; 17290 Wetten, Treffer 50 %) | bester Preis aller -2.6 % (±1.5; 17290 Wetten, Treffer 50 %)
Über/Unter 2,5 · B: Pinnacle -3.5 % (±1.9; 11572 Wetten, Treffer 50 %) | Schnitt weiche Anbieter -5.5 % (±1.8; 11572 Wetten, Treffer 50 %) | bester weicher Preis -2.8 % (±1.9; 11572 Wetten, Treffer 50 %) | bester Preis aller -2.0 % (±1.9; 11572 Wetten, Treffer 50 %)
Beide treffen · A: Pinnacle -3.8 % (±1.5; 17352 Wetten, Treffer 50 %) | Schnitt weiche Anbieter -6.8 % (±1.4; 17352 Wetten, Treffer 50 %) | bester weicher Preis -4.7 % (±1.5; 17352 Wetten, Treffer 50 %) | bester Preis aller -3.1 % (±1.5; 17352 Wetten, Treffer 50 %)
Beide treffen · B: Pinnacle -3.6 % (±2.4; 6926 Wetten, Treffer 50 %) | Schnitt weiche Anbieter -7.1 % (±2.3; 6926 Wetten, Treffer 50 %) | bester weicher Preis -5.0 % (±2.3; 6926 Wetten, Treffer 50 %) | bester Preis aller -3.1 % (±2.4; 6926 Wetten, Treffer 50 %)

===== 2 · Nur wetten, wenn der beste weiche Schlusspreis über dem fairen Pinnacle-Schlusspreis liegt =====
Sieg/Remis/Sieg · Vorteil ≥ 0 % · A: +4.1 % (±3.9; 5702 Wetten, Treffer 42 %) · Anteil 21.9 % der Ausgänge · erwartet +2.5 %
Sieg/Remis/Sieg · Vorteil ≥ 0 % · B: -1.0 % (±4.6; 3544 Wetten, Treffer 43 %) · Anteil 20.2 % der Ausgänge · erwartet +2.6 %
Sieg/Remis/Sieg · Vorteil ≥ 2 % · A: +5.2 % (±6.4; 2434 Wetten, Treffer 38 %) · Anteil 9.3 % der Ausgänge · erwartet +4.6 %
Sieg/Remis/Sieg · Vorteil ≥ 2 % · B: -1.6 % (±7.6; 1489 Wetten, Treffer 39 %) · Anteil 8.5 % der Ausgänge · erwartet +5.0 %
Sieg/Remis/Sieg · Vorteil ≥ 5 % · A: +3.8 % (±13.5; 676 Wetten, Treffer 33 %) · Anteil 2.6 % der Ausgänge · erwartet +8.3 %
Sieg/Remis/Sieg · Vorteil ≥ 5 % · B: +3.7 % (±14.7; 484 Wetten, Treffer 36 %) · Anteil 2.8 % der Ausgänge · erwartet +9.0 %
Über/Unter 2,5 · Vorteil ≥ 0 % · A: +2.8 % (±3.8; 2683 Wetten, Treffer 54 %) · Anteil 15.5 % der Ausgänge · erwartet +3.0 %
Über/Unter 2,5 · Vorteil ≥ 0 % · B: +0.5 % (±4.7; 1759 Wetten, Treffer 53 %) · Anteil 15.2 % der Ausgänge · erwartet +2.5 %
Über/Unter 2,5 · Vorteil ≥ 2 % · A: +3.9 % (±5.6; 1290 Wetten, Treffer 53 %) · Anteil 7.5 % der Ausgänge · erwartet +5.4 %
Über/Unter 2,5 · Vorteil ≥ 2 % · B: +4.7 % (±7.6; 708 Wetten, Treffer 54 %) · Anteil 6.1 % der Ausgänge · erwartet +5.0 %
Über/Unter 2,5 · Vorteil ≥ 5 % · A: +4.3 % (±9.2; 509 Wetten, Treffer 52 %) · Anteil 2.9 % der Ausgänge · erwartet +8.7 %
Über/Unter 2,5 · Vorteil ≥ 5 % · B: +13.0 % (±13.2; 256 Wetten, Treffer 55 %) · Anteil 2.2 % der Ausgänge · erwartet +8.2 %
Beide treffen · Vorteil ≥ 0 % · A: -3.5 % (±5.4; 1212 Wetten, Treffer 53 %) · Anteil 7.0 % der Ausgänge · erwartet +1.8 %
Beide treffen · Vorteil ≥ 0 % · B: -3.7 % (±10.3; 304 Wetten, Treffer 54 %) · Anteil 4.4 % der Ausgänge · erwartet +1.6 %
Beide treffen · Vorteil ≥ 2 % · A: -1.1 % (±10.1; 380 Wetten, Treffer 51 %) · Anteil 2.2 % der Ausgänge · erwartet +4.1 %
Beide treffen · Vorteil ≥ 2 % · B: -9.2 % (±20.1; 85 Wetten, Treffer 49 %) · Anteil 1.2 % der Ausgänge · erwartet +3.8 %
Beide treffen · Vorteil ≥ 5 % · A: -1.8 % (±23.1; 77 Wetten, Treffer 49 %) · Anteil 0.4 % der Ausgänge · erwartet +7.9 %
Beide treffen · Vorteil ≥ 5 % · B: zu wenige (16) · Anteil 0.2 % der Ausgänge · erwartet +7.0 %

===== 2b · dasselbe ohne Außenseiter (Quote höchstens 3,0) und ohne 1xBet =====
Sieg/Remis/Sieg · Vorteil ≥ 0 % · A: +3.4 % (±6.4; 941 Wetten, Treffer 57 %)
Sieg/Remis/Sieg · Vorteil ≥ 0 % · B: +0.2 % (±6.1; 1061 Wetten, Treffer 54 %)
Sieg/Remis/Sieg · Vorteil ≥ 2 % · A: +3.7 % (±11.1; 354 Wetten, Treffer 53 %)
Sieg/Remis/Sieg · Vorteil ≥ 2 % · B: +5.7 % (±9.9; 450 Wetten, Treffer 54 %)
Über/Unter 2,5 · Vorteil ≥ 0 % · A: +4.7 % (±5.4; 1246 Wetten, Treffer 56 %)
Über/Unter 2,5 · Vorteil ≥ 0 % · B: -1.5 % (±6.5; 884 Wetten, Treffer 53 %)
Über/Unter 2,5 · Vorteil ≥ 2 % · A: +6.0 % (±7.2; 712 Wetten, Treffer 56 %)
Über/Unter 2,5 · Vorteil ≥ 2 % · B: -2.1 % (±9.9; 384 Wetten, Treffer 52 %)
Beide treffen · Vorteil ≥ 0 % · A: -5.3 % (±6.4; 855 Wetten, Treffer 52 %)
Beide treffen · Vorteil ≥ 0 % · B: -6.1 % (±10.6; 287 Wetten, Treffer 53 %)
Beide treffen · Vorteil ≥ 2 % · A: -2.9 % (±12.3; 260 Wetten, Treffer 50 %)
Beide treffen · Vorteil ≥ 2 % · B: -9.2 % (±20.6; 81 Wetten, Treffer 49 %)

===== 3 · Klare Favoriten (Pinnacle ≥ 75 %, Sieg-Markt) =====
A: Pinnacle +0.5 % (±3.4; 730 Wetten, Treffer 83 %) | Schnitt weich +0.6 % (±3.4; 730 Wetten, Treffer 83 %) | bester weicher Preis +2.3 % (±3.4; 730 Wetten, Treffer 83 %)
B: Pinnacle -0.8 % (±4.7; 409 Wetten, Treffer 82 %) | Schnitt weich -1.0 % (±4.7; 409 Wetten, Treffer 82 %) | bester weicher Preis +1.4 % (±4.8; 409 Wetten, Treffer 82 %)

===== 4 · Zeitpunkt: zum Eröffnungspreis wetten, wenn er über dem fairen Pinnacle-ERÖFFNUNGSpreis liegt =====
Sieg/Remis/Sieg · Vorteil ≥ 0 % · A: +3.2 % (±3.4; 7625 Wetten, Treffer 41 %) · Abstand zur fairen Schlussquote +2.3 %
Sieg/Remis/Sieg · Vorteil ≥ 0 % · B: +0.5 % (±4.3; 5337 Wetten, Treffer 40 %) · Abstand zur fairen Schlussquote +2.8 %
Sieg/Remis/Sieg · Vorteil ≥ 2 % · A: +4.5 % (±4.6; 4733 Wetten, Treffer 39 %) · Abstand zur fairen Schlussquote +3.8 %
Sieg/Remis/Sieg · Vorteil ≥ 2 % · B: -1.4 % (±5.5; 3577 Wetten, Treffer 37 %) · Abstand zur fairen Schlussquote +4.4 %
Sieg/Remis/Sieg · Vorteil ≥ 5 % · A: +5.4 % (±6.9; 2491 Wetten, Treffer 36 %) · Abstand zur fairen Schlussquote +6.5 %
Sieg/Remis/Sieg · Vorteil ≥ 5 % · B: +1.4 % (±8.1; 2057 Wetten, Treffer 35 %) · Abstand zur fairen Schlussquote +6.8 %
Über/Unter 2,5 · Vorteil ≥ 0 % · A: +7.3 % (±3.3; 3448 Wetten, Treffer 56 %) · Abstand zur fairen Schlussquote +2.8 %
Über/Unter 2,5 · Vorteil ≥ 0 % · B: +2.2 % (±4.0; 2431 Wetten, Treffer 54 %) · Abstand zur fairen Schlussquote +1.5 %
Über/Unter 2,5 · Vorteil ≥ 2 % · A: +9.0 % (±4.6; 1872 Wetten, Treffer 56 %) · Abstand zur fairen Schlussquote +5.0 %
Über/Unter 2,5 · Vorteil ≥ 2 % · B: +2.8 % (±5.9; 1168 Wetten, Treffer 53 %) · Abstand zur fairen Schlussquote +3.2 %
Über/Unter 2,5 · Vorteil ≥ 5 % · A: +10.3 % (±6.9; 872 Wetten, Treffer 55 %) · Abstand zur fairen Schlussquote +8.2 %
Über/Unter 2,5 · Vorteil ≥ 5 % · B: +7.7 % (±10.4; 415 Wetten, Treffer 53 %) · Abstand zur fairen Schlussquote +6.4 %
Beide treffen · Vorteil ≥ 0 % · A: +5.9 % (±4.1; 2100 Wetten, Treffer 57 %) · Abstand zur fairen Schlussquote +2.8 %
Beide treffen · Vorteil ≥ 0 % · B: -1.8 % (±6.8; 773 Wetten, Treffer 53 %) · Abstand zur fairen Schlussquote +1.1 %
Beide treffen · Vorteil ≥ 2 % · A: +8.9 % (±5.9; 1080 Wetten, Treffer 57 %) · Abstand zur fairen Schlussquote +5.2 %
Beide treffen · Vorteil ≥ 2 % · B: -0.7 % (±10.0; 362 Wetten, Treffer 53 %) · Abstand zur fairen Schlussquote +3.2 %
Beide treffen · Vorteil ≥ 5 % · A: +16.9 % (±9.7; 417 Wetten, Treffer 59 %) · Abstand zur fairen Schlussquote +8.4 %
Beide treffen · Vorteil ≥ 5 % · B: -8.6 % (±17.4; 129 Wetten, Treffer 47 %) · Abstand zur fairen Schlussquote +6.8 %

===== 5 · Wer hat den besten weichen Schlusspreis? =====
[('1xBet', 43818), ('Bet365', 31634), ('WilliamHill', 12571), ('Kambi Group', 5607), ('Betano', 1824), ('FanDuel', 1249)]
bei Vorteil ≥ 2 %: [('1xBet', 3224), ('Bet365', 1681), ('WilliamHill', 833), ('Kambi Group', 284), ('Betano', 231), ('FanDuel', 133)]
```
