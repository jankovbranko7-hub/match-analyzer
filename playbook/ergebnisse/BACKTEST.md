# Playbook – Test gegen die Vergangenheit

Stand: 2026-12-09 20:50 UTC. Quelle: FootyStats. 51873 beendete Ligaspiele aus 45 Ligen, Saisons ab 2023 (die Saisons 2021 und 2022 dienen nur als Vorlauf für Form, direkten Vergleich und Schiedsrichter). 1 Einheit je Wette. Erzeugt von `playbook/backtest.py` – nicht von Hand ändern.

**Lesen:** „Gewinn je Wette“ ist der Gewinn oder Verlust in Prozent des Einsatzes, über alle Wetten gemittelt; +2 % heißt: aus 100 Einheiten Einsatz wurden 102. „95-%-Bereich“ ist die Spanne, in der der wahre Wert mit hoher Sicherheit liegt – schließt sie null ein, kann der Gewinn Zufall sein. „1. Hälfte“ = Saisons 2023 und 2024, „2. Hälfte“ = Saisons 2025 und 2026.

**Einstufung** (vor dem ersten Test festgelegt): *bestätigt* = in beiden Hälften mindestens 100 Wetten und Gewinn, und der 95-%-Bereich liegt ganz über null · *Beobachtung* = in beiden Hälften Gewinn, aber der Bereich schließt null ein · *nicht bestätigt* = Verlust in mindestens einer Hälfte · *zu wenige Fälle* = in einer Hälfte unter 100 Wetten · *ohne Quote* = die Daten führen für diese Wettart keine Quote.

## Ergebnis in Kürze

- Zeilen mit Quote: 48 – bestätigt: 0, Beobachtung: 0, nicht bestätigt: 42, zu wenige Fälle: 6.
- Zeilen ohne Quote (nur Trefferquote): 46.
- Von den 60 Strategien sind 14 mit diesen Daten nicht prüfbar (Live-Statistik, Live-Quoten, Derbys, Rote Karten nach Minuten) – sie stehen in `STRATEGIEN.md`.

Bei so vielen geprüften Zeilen landet schon durch Zufall etwa eine von vierzig unter „bestätigt“. Deshalb zählt erst, was sich auch im Vorwärtstest hält (`playbook/protokoll.csv`).

## Maßstab: blind auf jedes Spiel

So schneidet ab, wer ohne jede Auswahl auf jedes Spiel dieselbe Wettart setzt. Das ist der Abzug des Buchmachers – eine Strategie muss besser sein als diese Zeile, um überhaupt etwas zu leisten, und über null, um Geld zu bringen.

| Wettart | Wetten | Trefferquote | mittlere Quote | Gewinn je Wette |
|---|---|---|---|---|
| Sieg – Heim | 51427 | 44,0 % | 2,50 | -7,7 % |
| Remis | 51428 | 25,8 % | 3,75 | -7,7 % |
| Sieg – Gast | 51427 | 30,2 % | 3,80 | -11,6 % |
| Doppelte Chance (Sieg oder Remis) – Heim | 50161 | 69,7 % | 1,37 | -8,1 % |
| Doppelte Chance (Sieg oder Remis) – Gast | 50201 | 56,0 % | 1,84 | -7,7 % |
| Doppelte Chance 12 (kein Remis) | 33429 | 74,0 % | 1,25 | -7,7 % |
| Over 0.5 | 47663 | 92,7 % | 1,04 | -3,5 % |
| Over 1.5 | 50343 | 75,4 % | 1,27 | -5,0 % |
| Over 2.5 | 51433 | 52,1 % | 1,86 | -5,8 % |
| Under 2.5 | 51433 | 47,9 % | 2,00 | -7,6 % |
| BTTS Ja | 50766 | 53,8 % | 1,78 | -5,5 % |
| Over 0.5 Tore 1. HZ | 50740 | 70,7 % | 1,36 | -4,2 % |
| Over 1.5 Tore 1. HZ | 50741 | 34,7 % | 2,72 | -8,4 % |
| Under 0.5 Tore 1. HZ | 50740 | 29,3 % | 3,05 | -13,7 % |
| Sieg zu null – Heim | 41788 | 23,4 % | 4,37 | -15,8 % |

In den gespeicherten Quoten steckt im Mittel dieser Abzug (Summe der Kehrwerte aller Ausgänge minus 1): Sieg / Remis / Sieg 8,3 %, Over / Under 2.5 7,0 %, BTTS Ja / Nein 7,6 %. Bei einem Anbieter mit kleinerem Abzug fiele jede Zeile entsprechend besser aus – mehr nicht.

## Strategien mit Quote

| Nr. | Strategie | Wette | Ligen | Wetten | Trefferquote | mittlere Quote | Gewinn je Wette | 95-%-Bereich | 1. Hälfte | 2. Hälfte | Einstufung |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | First Half Goal Machine | Over 0.5 Tore 1. HZ | alle Ligen | 5851 | 76,6 % | 1,26 | -3,5 % | -4,8 % bis -2,1 % | -2,7 % (2794) | -4,2 % (3057) | nicht bestätigt |
| 1 | First Half Goal Machine · Kombi: 2 Spiele | Kombiwette | alle Ligen | 2656 | 58,9 % | 1,59 | -6,8 % | -9,7 % bis -3,8 % | -3,3 % (1254) | -9,8 % (1402) | nicht bestätigt |
| 1 | First Half Goal Machine · Kombi: 3 Spiele | Kombiwette | alle Ligen | 1612 | 45,7 % | 2,01 | -8,7 % | -13,6 % bis -3,8 % | -4,3 % (744) | -12,4 % (868) | nicht bestätigt |
| 1 | First Half Goal Machine | Over 0.5 Tore 1. HZ | PDF-Ligen | 1418 | 78,3 % | 1,25 | -2,5 % | -5,1 % bis +0,2 % | -2,2 % (654) | -2,7 % (764) | nicht bestätigt |
| 3 | Over 1.5 Goals Banker | Over 1.5 | alle Ligen | 4133 | 81,7 % | 1,17 | -5,0 % | -6,4 % bis -3,6 % | -4,5 % (2031) | -5,5 % (2102) | nicht bestätigt |
| 4 | BTTS Banker · mit Angriff und Abwehr | BTTS Ja | alle Ligen | 271 | 59,0 % | 1,67 | -1,4 % | -11,2 % bis +8,4 % | -5,2 % (157) | +3,7 % (114) | nicht bestätigt |
| 4 | BTTS Banker · nur Quote | BTTS Ja | alle Ligen | 22031 | 54,3 % | 1,73 | -6,4 % | -7,6 % bis -5,3 % | -7,5 % (12806) | -5,0 % (9225) | nicht bestätigt |
| 4 | BTTS Banker · mit Angriff und Abwehr | BTTS Ja | PDF-Ligen | 22 | 45,5 % | 1,68 | -24,6 % | -59,9 % bis +10,8 % | -17,2 % (16) | -44,3 % (6) | zu wenige Fälle |
| 4 | BTTS Banker · nur Quote | BTTS Ja | PDF-Ligen | 647 | 53,8 % | 1,68 | -9,3 % | -15,8 % bis -2,8 % | -9,9 % (467) | -7,7 % (180) | nicht bestätigt |
| 11 | Draw Predictor (Odds 2.8–3.5) | Remis | alle Ligen | 26790 | 28,7 % | 3,25 | -6,9 % | -8,7 % bis -5,1 % | -6,0 % (14847) | -8,0 % (11943) | nicht bestätigt |
| 11 | Draw Predictor (Odds 2.8–3.5) | Remis | PDF-Ligen | 2661 | 29,3 % | 3,22 | -5,5 % | -11,0 % bis +0,1 % | -5,8 % (1580) | -4,9 % (1081) | nicht bestätigt |
| 15 | Home Fortress System | Sieg | alle Ligen | 7610 | 57,9 % | 1,87 | -4,6 % | -6,7 % bis -2,6 % | -4,6 % (4291) | -4,6 % (3319) | nicht bestätigt |
| 15 | Home Fortress System | Sieg | PDF-Ligen | 807 | 56,3 % | 1,87 | -7,8 % | -14,2 % bis -1,5 % | -10,4 % (491) | -3,9 % (316) | nicht bestätigt |
| 16 | Away Day Fade | Doppelte Chance (Sieg oder Remis) | alle Ligen | 19988 | 74,4 % | 1,29 | -6,0 % | -6,8 % bis -5,2 % | -5,2 % (11141) | -7,0 % (8847) | nicht bestätigt |
| 17 | Market Overreaction Spotter | Sieg | alle Ligen | 3068 | 47,0 % | 2,03 | -8,7 % | -12,2 % bis -5,2 % | -9,5 % (1714) | -7,7 % (1354) | nicht bestätigt |
| 18 | Double Chance Safety Net | Doppelte Chance (Sieg oder Remis) | alle Ligen | 21507 | 59,4 % | 1,52 | -9,7 % | -10,7 % bis -8,7 % | -5,7 % (11021) | -14,0 % (10486) | nicht bestätigt |
| 19 | Lay the Draw (Refined LTD) | Doppelte Chance 12 (kein Remis) | alle Ligen | 2561 | 85,1 % | 1,12 | -4,7 % | -6,2 % bis -3,1 % | -4,8 % (2078) | -3,9 % (483) | nicht bestätigt |
| 41 | Low Odds Banker (O1.5 Goals Pre-Match) | Over 1.5 | alle Ligen | 1813 | 76,6 % | 1,25 | -4,6 % | -7,0 % bis -2,2 % | -4,7 % (1118) | -4,5 % (695) | nicht bestätigt |
| 41 | Low Odds Banker (O1.5 Goals Pre-Match) · Kombi: 3 Spiele | Kombiwette | alle Ligen | 347 | 44,7 % | 1,93 | -14,4 % | -24,5 % bis -4,3 % | -19,0 % (217) | -6,8 % (130) | nicht bestätigt |
| 41 | Low Odds Banker (O1.5 Goals Pre-Match) · Kombi: 4 Spiele | Kombiwette | alle Ligen | 204 | 32,8 % | 2,39 | -22,1 % | -37,5 % bis -6,8 % | -31,7 % (125) | -7,1 % (79) | zu wenige Fälle |
| 42 | Both Teams Score History Model | BTTS Ja | alle Ligen | 1656 | 56,3 % | 1,71 | -4,2 % | -8,3 % bis -0,2 % | -4,3 % (888) | -4,1 % (768) | nicht bestätigt |
| 42 | Both Teams Score History Model | BTTS Ja | PDF-Ligen | 204 | 52,5 % | 1,67 | -12,7 % | -24,1 % bis -1,2 % | -24,5 % (117) | +3,2 % (87) | zu wenige Fälle |
| 43 | Draw Odds Identifier | Remis | alle Ligen | 19825 | 28,6 % | 3,23 | -7,9 % | -9,9 % bis -5,8 % | -7,3 % (11138) | -8,6 % (8687) | nicht bestätigt |
| 43 | Draw Odds Identifier | Remis | PDF-Ligen | 697 | 31,9 % | 3,24 | +3,2 % | -8,1 % bis +14,4 % | +8,2 % (404) | -3,8 % (293) | nicht bestätigt |
| 44 | Underdog Value Play | Doppelte Chance (Sieg oder Remis) | alle Ligen | 571 | 31,9 % | 2,69 | -17,8 % | -28,2 % bis -7,4 % | -17,9 % (341) | -17,7 % (230) | nicht bestätigt |
| 45 | League-Specific Trends · Eredivisie | Over 2.5 | alle Ligen | 1061 | 61,7 % | 1,57 | -4,2 % | -8,9 % bis +0,4 % | -4,6 % (618) | -3,8 % (443) | nicht bestätigt |
| 45 | League-Specific Trends · Ligue 1 | Under 2.5 | alle Ligen | 1035 | 46,2 % | 2,12 | -5,1 % | -11,5 % bis +1,3 % | -6,9 % (612) | -2,6 % (423) | nicht bestätigt |
| 46 | Travel & Fatigue Factor · Europapokal, dann auswärts | Sieg | alle Ligen | 1247 | 25,9 % | 4,43 | -19,3 % | -28,2 % bis -10,4 % | -16,4 % (663) | -22,6 % (584) | nicht bestätigt |
| 46 | Travel & Fatigue Factor · unter 3 Tage Pause | Sieg | alle Ligen | 3237 | 30,2 % | 4,12 | -15,5 % | -20,9 % bis -10,1 % | -17,6 % (1800) | -12,8 % (1437) | nicht bestätigt |
| 47 | Form Streak Exploitation · 4+ Siege in Serie | Sieg | alle Ligen | 3032 | 53,4 % | 2,13 | -5,6 % | -9,3 % bis -2,0 % | -6,9 % (1645) | -4,1 % (1387) | nicht bestätigt |
| 47 | Form Streak Exploitation · gegen 4+ Niederlagen in Serie | Sieg | alle Ligen | 2757 | 47,3 % | 2,24 | -9,1 % | -13,1 % bis -5,0 % | -10,1 % (1556) | -7,8 % (1201) | nicht bestätigt |
| 48 | Head-to-Head Specialists | Sieg | alle Ligen | 5069 | 53,2 % | 2,01 | -7,4 % | -10,0 % bis -4,7 % | -4,7 % (2471) | -9,8 % (2598) | nicht bestätigt |
| 49 | Early Season Caution · Favorit auf Sieg (zum Vergleich) | Sieg | alle Ligen | 1498 | 74,0 % | 1,34 | -2,2 % | -5,2 % bis +0,8 % | -2,1 % (758) | -2,3 % (740) | nicht bestätigt |
| 49 | Early Season Caution · Over 1.5 statt Sieg | Over 1.5 | alle Ligen | 1441 | 82,2 % | 1,17 | -4,0 % | -6,3 % bis -1,6 % | -2,7 % (716) | -5,2 % (725) | nicht bestätigt |
| 50 | End-of-Season Motivation | Sieg | alle Ligen | 2804 | 41,3 % | 2,94 | -5,0 % | -9,9 % bis -0,1 % | -7,5 % (1680) | -1,3 % (1124) | nicht bestätigt |
| 52 | Over 0.5 Goals Acca | Over 0.5 | alle Ligen | 32401 | 93,4 % | 1,04 | -3,2 % | -3,5 % bis -2,9 % | -2,9 % (18269) | -3,5 % (14132) | nicht bestätigt |
| 52 | Over 0.5 Goals Acca · Kombi: 5 Spiele | Kombiwette | alle Ligen | 5952 | 71,0 % | 1,21 | -15,1 % | -16,5 % bis -13,7 % | -14,4 % (3356) | -16,1 % (2596) | nicht bestätigt |
| 52 | Over 0.5 Goals Acca · Kombi: 8 Spiele | Kombiwette | alle Ligen | 3525 | 58,4 % | 1,35 | -22,5 % | -24,7 % bis -20,3 % | -20,5 % (1977) | -25,0 % (1548) | nicht bestätigt |
| 54 | HT Over/Under Trap Exploitation · Angriffsteams | Over 1.5 Tore 1. HZ | alle Ligen | 3697 | 40,3 % | 2,39 | -6,1 % | -9,8 % bis -2,3 % | -2,1 % (1898) | -10,2 % (1799) | nicht bestätigt |
| 54 | HT Over/Under Trap Exploitation · defensive Teams | Under 0.5 Tore 1. HZ | alle Ligen | 1409 | 35,3 % | 2,63 | -9,2 % | -15,7 % bis -2,7 % | -12,4 % (737) | -5,6 % (672) | nicht bestätigt |
| 57 | Win to Nil System | Sieg zu null | alle Ligen | 1500 | 39,6 % | 2,31 | -11,6 % | -17,2 % bis -5,9 % | -11,7 % (874) | -11,4 % (626) | nicht bestätigt |
| 57 | Win to Nil System | Sieg zu null | PDF-Ligen | 103 | 40,8 % | 2,25 | -8,7 % | -30,2 % bis +12,9 % | -19,7 % (65) | +10,2 % (38) | zu wenige Fälle |
| 59 | Over 2.5 + BTTS Banker · Einzelmarkt | BTTS Ja | alle Ligen | 8270 | 59,7 % | 1,64 | -3,0 % | -4,7 % bis -1,2 % | -2,0 % (4369) | -4,1 % (3901) | nicht bestätigt |
| 59 | Over 2.5 + BTTS Banker · Einzelmarkt | Over 2.5 | alle Ligen | 8333 | 58,9 % | 1,67 | -3,9 % | -5,6 % bis -2,1 % | -4,2 % (4410) | -3,5 % (3923) | nicht bestätigt |
| 59 | Over 2.5 + BTTS Banker · Einzelmarkt | BTTS Ja | PDF-Ligen | 317 | 61,8 % | 1,53 | -6,1 % | -14,3 % bis +2,1 % | +1,5 % (173) | -15,3 % (144) | nicht bestätigt |
| 59 | Over 2.5 + BTTS Banker · Einzelmarkt | Over 2.5 | PDF-Ligen | 317 | 70,0 % | 1,47 | +2,2 % | -5,3 % bis +9,8 % | +5,4 % (173) | -1,6 % (144) | nicht bestätigt |
| 60 | The Hybrid Accumulator · Kombi: 3 Banker + 1 BTTS | Kombiwette | alle Ligen | 230 | 26,5 % | 3,41 | -9,8 % | -29,3 % bis +9,8 % | -9,1 % (139) | -10,8 % (91) | zu wenige Fälle |
| 60 | The Hybrid Accumulator · Kombi: 4 Banker + 2 BTTS | Kombiwette | alle Ligen | 88 | 8,0 % | 7,47 | -42,4 % | -83,7 % bis -1,2 % | -57,8 % (50) | -22,3 % (38) | zu wenige Fälle |

## Strategien ohne Quote in den Daten

Hier lässt sich nur sagen, wie oft die Wette aufging. „Nötige Quote“ ist die Quote, ab der sich die Wette bei dieser Trefferquote gerade trägt (1 / Trefferquote); „vorsichtig“ rechnet mit dem unteren Rand des 95-%-Bereichs. Liegt die Quote beim Buchmacher darunter, verliert die Wette auf Dauer. „Alle Spiele“ ist die Trefferquote derselben Wette ohne den Auslöser. „Bei PDF-Quote“ zeigt den Gewinn je Wette, wenn man die Quote bekäme, die das PDF als üblich nennt (unterer und oberer Rand).

| Nr. | Strategie | Wette | Ligen | Fälle | Trefferquote | 95-%-Bereich | 1. / 2. Hälfte | alle Spiele | nötige Quote (vorsichtig) | bei PDF-Quote |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | Late Goal Chase | noch ein Tor nach der 70. Minute | alle Ligen | 12693 | 53,4 % | 52,5 % bis 54,3 % | 53,0 % / 53,9 % | 55,7 % | 1,87 (1,90) | 1,50: -19,9 % · 2,20: +17,5 % |
| 5 | BTTS & Win Combo | Sieg & BTTS | alle Ligen | 1529 | 36,8 % | 34,4 % bis 39,3 % | 34,8 % / 39,2 % | – | 2,72 (2,90) | 2,50: -7,9 % · 4,00: +47,3 % |
| 7 | 0-0 HT Escape (Second-Half Goal System) | Over 0.5 Tore 2. HZ | alle Ligen | 10472 | 75,7 % | 74,9 % bis 76,5 % | 75,0 % / 76,7 % | 78,6 % | 1,32 (1,34) | 1,30: -1,5 % · 1,60: +21,2 % |
| 9 | Team Goals Overs | Team Over 1.5 Tore | alle Ligen | 2838 | 72,6 % | 70,9 % bis 74,2 % | 71,5 % / 73,9 % | – | 1,38 (1,41) | – |
| 9 | Team Goals Overs | Team Over 2.5 Tore | alle Ligen | 2838 | 45,9 % | 44,1 % bis 47,8 % | 44,7 % / 47,5 % | – | 2,18 (2,27) | – |
| 10 | Underdog Early Goal Angle | Team trifft in der 1. HZ | alle Ligen | 534 | 35,6 % | 31,6 % bis 39,7 % | 39,3 % / 30,5 % | – | 2,81 (3,16) | – |
| 12 | Favourite Losing Comeback · jeder Favorit | Sieg | alle Ligen | 11592 | 9,3 % | 8,8 % bis 9,8 % | 9,2 % / 9,3 % | – | 10,78 (11,42) | 2,50: -76,8 % · 5,00: -53,6 % |
| 12 | Favourite Losing Comeback · starker Favorit | Sieg | alle Ligen | 972 | 20,5 % | 18,1 % bis 23,1 % | 20,7 % / 20,1 % | – | 4,88 (5,54) | 2,50: -48,8 % · 5,00: +2,4 % |
| 12 | Favourite Losing Comeback · jeder Favorit | Sieg | PDF-Ligen | 537 | 12,3 % | 9,8 % bis 15,3 % | 15,2 % / 8,1 % | – | 8,14 (10,23) | 2,50: -69,3 % · 5,00: -38,5 % |
| 12 | Favourite Losing Comeback · starker Favorit | Sieg | PDF-Ligen | 73 | 28,8 % | 19,7 % bis 40,0 % | 30,0 % / 26,1 % | – | 3,48 (5,09) | 2,50: -28,1 % · 5,00: +43,8 % |
| 13 | Underdog Handicap Value (+1.5, +2.0) | Asian Handicap +1.5 | alle Ligen | 7678 | 53,0 % | 51,8 % bis 54,1 % | 52,4 % / 53,6 % | – | 1,89 (1,93) | – |
| 13 | Underdog Handicap Value (+1.5, +2.0) | Asian Handicap +2.0 | alle Ligen | 7678 | 66,5 % (Einsatz zurück: 20,4 %) | 65,3 % bis 67,7 % | 66,8 % / 66,2 % | – | 1,50 (1,53) | – |
| 13 | Underdog Handicap Value (+1.5, +2.0) | Asian Handicap +1.5 | PDF-Ligen | 269 | 53,9 % | 47,9 % bis 59,8 % | 56,8 % / 50,4 % | – | 1,86 (2,09) | – |
| 13 | Underdog Handicap Value (+1.5, +2.0) | Asian Handicap +2.0 | PDF-Ligen | 269 | 69,0 % (Einsatz zurück: 21,9 %) | 62,5 % bis 74,9 % | 72,4 % / 64,9 % | – | 1,45 (1,60) | – |
| 14 | Half-Time/Full-Time Flip | HT/FT: Team führt zur Pause, Gegner gewinnt | alle Ligen | 22191 | 3,1 % | 2,9 % bis 3,3 % | 3,1 % / 3,0 % | – | 32,54 (35,04) | 15,00: -53,9 % |
| 16 | Away Day Fade | Team Over 1.5 Tore | alle Ligen | 20751 | 47,6 % | 47,0 % bis 48,3 % | 47,2 % / 48,2 % | – | 2,10 (2,13) | – |
| 22 | Corners-to-Goals Conversion | Over 0.5 Tore 2. HZ | alle Ligen | 9494 | 80,7 % | 79,9 % bis 81,5 % | 80,4 % / 81,2 % | 78,6 % | 1,24 (1,25) | – |
| 25 | Unders After Early Goal | Under 3.5 | alle Ligen | 10710 | 49,6 % | 48,7 % bis 50,5 % | 50,2 % / 48,9 % | 70,3 % | 2,02 (2,06) | – |
| 25 | Unders After Early Goal | Under 4.5 | alle Ligen | 10710 | 71,5 % | 70,7 % bis 72,4 % | 72,1 % / 70,8 % | 85,3 % | 1,40 (1,41) | – |
| 26 | Overreaction Odds Value | Under 4.5 | alle Ligen | 3319 | 53,8 % | 52,1 % bis 55,5 % | 53,7 % / 53,8 % | 85,3 % | 1,86 (1,92) | – |
| 30 | Second-Half Overload | Over 1.5 Tore 2. HZ | alle Ligen | 10472 | 41,9 % | 41,0 % bis 42,9 % | 41,0 % / 43,0 % | 45,3 % | 2,39 (2,44) | – |
| 31 | Early Corner Pressure | Over 4.5 Ecken 1. HZ | alle Ligen | 354 | 60,7 % | 55,6 % bis 65,7 % | 64,5 % / 54,5 % | – | 1,65 (1,80) | – |
| 33 | Asian Corners Handicap | Ecken-Handicap −2.5 | alle Ligen | 1020 | 66,1 % | 63,1 % bis 68,9 % | 69,7 % / 61,1 % | – | 1,51 (1,58) | – |
| 33 | Asian Corners Handicap | Ecken-Handicap −3.5 | alle Ligen | 1020 | 55,4 % | 52,3 % bis 58,4 % | 57,9 % / 52,0 % | – | 1,81 (1,91) | – |
| 35 | Referee Strictness Model | Over 4.5 Karten | alle Ligen | 2237 | 68,8 % | 66,9 % bis 70,7 % | 68,9 % / 68,8 % | 47,0 % | 1,45 (1,49) | – |
| 35 | Referee Strictness Model | Over 5.5 Karten | alle Ligen | 2237 | 54,0 % | 52,0 % bis 56,1 % | 55,1 % / 51,8 % | 31,7 % | 1,85 (1,92) | – |
| 35 | Referee Strictness Model | Over 4.5 Karten | PDF-Ligen | 186 | 65,6 % | 58,5 % bis 72,0 % | 64,9 % / 73,3 % | 47,0 % | 1,52 (1,71) | – |
| 35 | Referee Strictness Model | Over 5.5 Karten | PDF-Ligen | 186 | 48,4 % | 41,3 % bis 55,5 % | 47,4 % / 60,0 % | 31,7 % | 2,07 (2,42) | – |
| 36 | Underdog Fouls Strategy | Team bekommt die meisten Karten | alle Ligen | 6091 | 54,2 % | 52,9 % bis 55,4 % | 54,4 % / 53,9 % | – | 1,85 (1,89) | 1,80: -2,5 % · 2,20: +19,2 % |
| 39 | First 15 Minutes Card Alert | Over 4.5 Karten | alle Ligen | 6261 | 66,6 % | 65,4 % bis 67,7 % | 68,7 % / 63,9 % | 47,0 % | 1,50 (1,53) | – |
| 39 | First 15 Minutes Card Alert | Over 5.5 Karten | alle Ligen | 6261 | 48,9 % | 47,7 % bis 50,2 % | 50,6 % / 46,9 % | 31,7 % | 2,04 (2,10) | – |
| 39 | First 15 Minutes Card Alert | Over 4.5 Karten | PDF-Ligen | 469 | 77,4 % | 73,4 % bis 81,0 % | 79,9 % / 75,4 % | 47,0 % | 1,29 (1,36) | – |
| 39 | First 15 Minutes Card Alert | Over 5.5 Karten | PDF-Ligen | 469 | 63,1 % | 58,7 % bis 67,4 % | 63,2 % / 63,1 % | 31,7 % | 1,58 (1,70) | – |
| 44 | Underdog Value Play | Asian Handicap +1.0 | alle Ligen | 593 | 44,8 % (Einsatz zurück: 27,0 %) | 40,2 % bis 49,5 % | 43,9 % / 46,3 % | – | 2,23 (2,49) | – |
| 45 | League-Specific Trends · Brasilien Serie A | Over 4.5 Karten | alle Ligen | 1517 | 60,9 % | 58,4 % bis 63,3 % | 65,5 % / 56,3 % | 47,0 % | 1,64 (1,71) | – |
| 45 | League-Specific Trends · Brasilien Serie A | Over 5.5 Karten | alle Ligen | 1517 | 45,7 % | 43,2 % bis 48,2 % | 48,9 % / 42,5 % | 31,7 % | 2,19 (2,32) | – |
| 51 | Half-Time/Full-Time Value Play | HT/FT: Remis zur Pause, Team gewinnt | alle Ligen | 1480 | 21,4 % | 19,4 % bis 23,6 % | 21,2 % / 21,7 % | – | 4,67 (5,15) | 3,50: -25,0 % · 5,00: +7,1 % |
| 53 | Clean Sheet Fade | Team erzielt das nächste Tor (nach der Pause) | alle Ligen | 2616 | 65,1 % | 63,2 % bis 66,9 % | 65,1 % / 65,0 % | – | 1,54 (1,58) | – |
| 53 | Clean Sheet Fade | Team erzielt das nächste Tor (nach der Pause) | PDF-Ligen | 71 | 66,2 % | 54,6 % bis 76,1 % | 63,0 % / 72,0 % | – | 1,51 (1,83) | – |
| 55 | Early Goal, More Goals | Over 3.5 | alle Ligen | 10710 | 50,4 % | 49,5 % bis 51,3 % | 49,8 % / 51,1 % | 29,7 % | 1,98 (2,02) | – |
| 55 | Early Goal, More Goals | Over 4.5 | alle Ligen | 10710 | 28,5 % | 27,6 % bis 29,3 % | 27,9 % / 29,2 % | 14,7 % | 3,51 (3,62) | – |
| 56 | Underdog + BTTS Combo | Sieg & BTTS | alle Ligen | 9524 | 11,7 % | 11,0 % bis 12,3 % | 11,5 % / 11,8 % | – | 8,57 (9,06) | 4,00: -53,3 % · 6,00: -30,0 % |
| 58 | Penalty Spot Strategy | Elfmeter ja | alle Ligen | 15070 | 26,3 % | 25,6 % bis 27,0 % | 27,3 % / 23,8 % | – | 3,80 (3,90) | 2,50: -34,2 % |
| 58 | Penalty Spot Strategy | Elfmeter ja | PDF-Ligen | 413 | 27,8 % | 23,7 % bis 32,4 % | 27,8 % / – | – | 3,59 (4,21) | 2,50: -30,4 % |
| 59 | Over 2.5 + BTTS Banker | Over 2.5 & BTTS | alle Ligen | 8358 | 48,6 % | 47,5 % bis 49,7 % | 47,6 % / 49,8 % | – | 2,06 (2,10) | – |
| 59 | Over 2.5 + BTTS Banker | Over 2.5 & BTTS | PDF-Ligen | 317 | 55,2 % | 49,7 % bis 60,6 % | 56,6 % / 53,5 % | – | 1,81 (2,01) | – |

## Nicht gewertete Fälle

Ausgelöste Wetten, die fehlten, weil die Quelle das Ergebnis der Wettart (z. B. Karten, Ecken, Elfmeter) oder die Quote nicht erfasst hat.

| Nr. | Wette | ohne Ergebnis | ohne Quote |
|---|---|---|---|
| 15 | Sieg | 0 | 52 |
| 16 | Doppelte Chance (Sieg oder Remis) | 0 | 763 |
| 19 | Doppelte Chance 12 (kein Remis) | 0 | 1678 |
| 31 | Over 4.5 Ecken 1. HZ | 15 | 0 |
| 33 | Ecken-Handicap −2.5 | 1 | 0 |
| 33 | Ecken-Handicap −3.5 | 1 | 0 |
| 35 | Over 4.5 Karten | 9 | 0 |
| 35 | Over 5.5 Karten | 9 | 0 |
| 36 | Team bekommt die meisten Karten | 20 | 0 |
| 44 | Doppelte Chance (Sieg oder Remis) | 0 | 22 |
| 45 · Brasilien Serie A | Over 4.5 Karten | 3 | 0 |
| 45 · Brasilien Serie A | Over 5.5 Karten | 3 | 0 |
| 46 · Europapokal, dann auswärts | Sieg | 0 | 2 |
| 46 · unter 3 Tage Pause | Sieg | 0 | 9 |
| 47 · 4+ Siege in Serie | Sieg | 0 | 15 |
| 47 · gegen 4+ Niederlagen in Serie | Sieg | 0 | 24 |
| 48 | Sieg | 0 | 17 |
| 49 · Over 1.5 statt Sieg | Over 1.5 | 0 | 57 |
| 50 | Sieg | 0 | 49 |
| 53 | Team erzielt das nächste Tor (nach der Pause) | 3 | 0 |
| 54 · Angriffsteams | Over 1.5 Tore 1. HZ | 0 | 38 |
| 54 · defensive Teams | Under 0.5 Tore 1. HZ | 0 | 86 |
| 57 | Sieg zu null | 0 | 366 |
| 58 | Elfmeter ja | 126 | 0 |
| 59 · Einzelmarkt | BTTS Ja | 0 | 88 |
| 59 · Einzelmarkt | Over 2.5 | 0 | 25 |

## Grenzen dieses Tests

- Die Quoten sind die, die FootyStats zum Spiel speichert. Welcher Buchmacher und welcher Zeitpunkt vor dem Anpfiff dahintersteht, sagt die Quelle nicht; die Quote, die man selbst bekommt, kann abweichen.
- Getestet ist, was in `STRATEGIEN.md` unter „Umsetzung“ steht. Wo das PDF nur Worte benutzt („stark“, „oft“), steht dort eine festgelegte Zahl – eine andere Zahl kann ein anderes Ergebnis geben.
- Bei Live-Strategien fehlen Live-Statistik und Live-Quote; geprüft ist nur, wie oft das Ereignis eintrat.
- Die Vergangenheit ist keine Zusage. Ein Gewinn, der sich nur in einer Hälfte zeigt, gilt hier nicht.
