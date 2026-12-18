# Playbook – Test gegen die Vergangenheit

Stand: 2026-12-09 22:07 UTC. Quelle: FootyStats. 51874 beendete Ligaspiele aus 45 Ligen, Saisons ab 2023 (die Saisons 2021 und 2022 dienen nur als Vorlauf für Form, direkten Vergleich und Schiedsrichter). 1 Einheit je Wette. Erzeugt von `playbook/backtest.py` – nicht von Hand ändern.

**Lesen:** „Gewinn je Wette“ ist der Gewinn oder Verlust in Prozent des Einsatzes, über alle Wetten gemittelt; +2 % heißt: aus 100 Einheiten Einsatz wurden 102. „95-%-Bereich“ ist die Spanne, in der der wahre Wert mit hoher Sicherheit liegt – schließt sie null ein, kann der Gewinn Zufall sein. „1. Hälfte“ = Saisons 2023 und 2024, „2. Hälfte“ = Saisons 2025 und 2026.

**Einstufung** (vor dem ersten Test festgelegt): *bestätigt* = in beiden Hälften mindestens 100 Wetten und Gewinn, und der 95-%-Bereich liegt ganz über null · *Beobachtung* = in beiden Hälften Gewinn, aber der Bereich schließt null ein · *nicht bestätigt* = Verlust in mindestens einer Hälfte · *zu wenige Fälle* = in einer Hälfte unter 100 Wetten · *ohne Quote* = die Daten führen für diese Wettart keine Quote.

## Ergebnis in Kürze

- Zeilen mit Quote: 48 – bestätigt: 0, Beobachtung: 0, nicht bestätigt: 42, zu wenige Fälle: 6.
- Zeilen ohne Quote (nur Trefferquote): 48.
- Von den 60 Strategien sind 14 mit diesen Daten nicht prüfbar (Live-Statistik, Live-Quoten, Derbys, Rote Karten nach Minuten) – sie stehen in `STRATEGIEN.md`.

Bei so vielen geprüften Zeilen landet schon durch Zufall etwa eine von vierzig unter „bestätigt“. Deshalb zählt erst, was sich auch im Vorwärtstest hält (`playbook/protokoll.csv`).

## Maßstab: blind auf jedes Spiel

So schneidet ab, wer ohne jede Auswahl auf jedes Spiel dieselbe Wettart setzt. Das ist der Abzug des Buchmachers – eine Strategie muss besser sein als diese Zeile, um überhaupt etwas zu leisten, und über null, um Geld zu bringen.

| Wettart | Wetten | Trefferquote | mittlere Quote | Gewinn je Wette |
|---|---|---|---|---|
| Sieg – Heim | 51394 | 44,0 % | 2,50 | -7,7 % |
| Remis | 51395 | 25,8 % | 3,75 | -7,7 % |
| Sieg – Gast | 51394 | 30,2 % | 3,80 | -11,7 % |
| Doppelte Chance (Sieg oder Remis) – Heim | 50129 | 69,7 % | 1,37 | -8,0 % |
| Doppelte Chance (Sieg oder Remis) – Gast | 50169 | 56,0 % | 1,84 | -7,7 % |
| Doppelte Chance 12 (kein Remis) | 33413 | 74,0 % | 1,25 | -7,7 % |
| Over 0.5 | 47582 | 92,8 % | 1,04 | -3,5 % |
| Over 1.5 | 50311 | 75,4 % | 1,27 | -5,0 % |
| Over 2.5 | 51400 | 52,1 % | 1,86 | -5,8 % |
| Under 2.5 | 51400 | 47,9 % | 2,00 | -7,6 % |
| BTTS Ja | 50734 | 53,8 % | 1,78 | -5,5 % |
| Over 0.5 Tore 1. HZ | 50692 | 70,8 % | 1,36 | -4,1 % |
| Over 1.5 Tore 1. HZ | 50693 | 34,7 % | 2,72 | -8,3 % |
| Under 0.5 Tore 1. HZ | 50692 | 29,2 % | 3,05 | -13,7 % |
| Sieg zu null – Heim | 41767 | 23,4 % | 4,37 | -15,8 % |

In den gespeicherten Quoten steckt im Mittel dieser Abzug (Summe der Kehrwerte aller Ausgänge minus 1): Sieg / Remis / Sieg 8,3 %, Over / Under 2.5 7,0 %, BTTS Ja / Nein 7,6 %. Bei einem Anbieter mit kleinerem Abzug fiele jede Zeile entsprechend besser aus – mehr nicht.

## Strategien mit Quote

| Nr. | Strategie | Wette | Ligen | Wetten | Trefferquote | mittlere Quote | Gewinn je Wette | 95-%-Bereich | 1. Hälfte | 2. Hälfte | Einstufung |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | First Half Goal Machine | Over 0.5 Tore 1. HZ | alle Ligen | 5816 | 76,7 % | 1,26 | -3,4 % | -4,7 % bis -2,0 % | -2,5 % (2769) | -4,1 % (3047) | nicht bestätigt |
| 1 | First Half Goal Machine · Kombi: 2 Spiele | Kombiwette | alle Ligen | 2638 | 59,1 % | 1,59 | -6,4 % | -9,4 % bis -3,5 % | -2,8 % (1242) | -9,7 % (1396) | nicht bestätigt |
| 1 | First Half Goal Machine · Kombi: 3 Spiele | Kombiwette | alle Ligen | 1603 | 45,5 % | 2,01 | -9,2 % | -14,2 % bis -4,3 % | -4,9 % (736) | -13,0 % (867) | nicht bestätigt |
| 1 | First Half Goal Machine | Over 0.5 Tore 1. HZ | PDF-Ligen | 1407 | 78,3 % | 1,25 | -2,4 % | -5,1 % bis +0,3 % | -2,1 % (643) | -2,7 % (764) | nicht bestätigt |
| 3 | Over 1.5 Goals Banker | Over 1.5 | alle Ligen | 4124 | 81,7 % | 1,17 | -5,0 % | -6,4 % bis -3,6 % | -4,4 % (2028) | -5,6 % (2096) | nicht bestätigt |
| 4 | BTTS Banker · mit Angriff und Abwehr | BTTS Ja | alle Ligen | 271 | 59,0 % | 1,67 | -1,4 % | -11,2 % bis +8,4 % | -5,2 % (157) | +3,7 % (114) | nicht bestätigt |
| 4 | BTTS Banker · nur Quote | BTTS Ja | alle Ligen | 22014 | 54,3 % | 1,73 | -6,5 % | -7,6 % bis -5,3 % | -7,5 % (12794) | -5,0 % (9220) | nicht bestätigt |
| 4 | BTTS Banker · mit Angriff und Abwehr | BTTS Ja | PDF-Ligen | 22 | 45,5 % | 1,68 | -24,6 % | -59,9 % bis +10,8 % | -17,2 % (16) | -44,3 % (6) | zu wenige Fälle |
| 4 | BTTS Banker · nur Quote | BTTS Ja | PDF-Ligen | 645 | 53,6 % | 1,68 | -9,5 % | -16,0 % bis -3,0 % | -10,3 % (465) | -7,7 % (180) | nicht bestätigt |
| 11 | Draw Predictor (Odds 2.8–3.5) | Remis | alle Ligen | 26766 | 28,7 % | 3,25 | -6,9 % | -8,6 % bis -5,1 % | -6,0 % (14837) | -8,0 % (11929) | nicht bestätigt |
| 11 | Draw Predictor (Odds 2.8–3.5) | Remis | PDF-Ligen | 2661 | 29,3 % | 3,22 | -5,5 % | -11,0 % bis +0,1 % | -5,8 % (1580) | -4,9 % (1081) | nicht bestätigt |
| 15 | Home Fortress System | Sieg | alle Ligen | 7565 | 58,0 % | 1,87 | -4,7 % | -6,7 % bis -2,6 % | -4,7 % (4271) | -4,7 % (3294) | nicht bestätigt |
| 15 | Home Fortress System | Sieg | PDF-Ligen | 806 | 56,3 % | 1,87 | -7,7 % | -14,1 % bis -1,4 % | -10,2 % (490) | -3,9 % (316) | nicht bestätigt |
| 16 | Away Day Fade | Doppelte Chance (Sieg oder Remis) | alle Ligen | 20024 | 74,5 % | 1,29 | -6,0 % | -6,7 % bis -5,2 % | -5,2 % (11170) | -6,9 % (8854) | nicht bestätigt |
| 17 | Market Overreaction Spotter | Sieg | alle Ligen | 3067 | 47,0 % | 2,03 | -8,7 % | -12,2 % bis -5,1 % | -9,5 % (1714) | -7,6 % (1353) | nicht bestätigt |
| 18 | Double Chance Safety Net | Doppelte Chance (Sieg oder Remis) | alle Ligen | 21498 | 59,4 % | 1,52 | -9,7 % | -10,7 % bis -8,7 % | -5,7 % (11015) | -13,9 % (10483) | nicht bestätigt |
| 19 | Lay the Draw (Refined LTD) | Doppelte Chance 12 (kein Remis) | alle Ligen | 2560 | 85,1 % | 1,12 | -4,7 % | -6,2 % bis -3,1 % | -4,9 % (2077) | -3,9 % (483) | nicht bestätigt |
| 41 | Low Odds Banker (O1.5 Goals Pre-Match) | Over 1.5 | alle Ligen | 1811 | 76,7 % | 1,25 | -4,5 % | -6,9 % bis -2,1 % | -4,5 % (1116) | -4,5 % (695) | nicht bestätigt |
| 41 | Low Odds Banker (O1.5 Goals Pre-Match) · Kombi: 3 Spiele | Kombiwette | alle Ligen | 347 | 45,0 % | 1,93 | -13,9 % | -24,0 % bis -3,8 % | -18,1 % (217) | -6,8 % (130) | nicht bestätigt |
| 41 | Low Odds Banker (O1.5 Goals Pre-Match) · Kombi: 4 Spiele | Kombiwette | alle Ligen | 203 | 33,0 % | 2,39 | -21,8 % | -37,2 % bis -6,3 % | -31,1 % (124) | -7,1 % (79) | zu wenige Fälle |
| 42 | Both Teams Score History Model | BTTS Ja | alle Ligen | 1656 | 56,3 % | 1,71 | -4,2 % | -8,3 % bis -0,2 % | -4,3 % (888) | -4,1 % (768) | nicht bestätigt |
| 42 | Both Teams Score History Model | BTTS Ja | PDF-Ligen | 204 | 52,5 % | 1,67 | -12,7 % | -24,1 % bis -1,2 % | -24,5 % (117) | +3,2 % (87) | zu wenige Fälle |
| 43 | Draw Odds Identifier | Remis | alle Ligen | 19806 | 28,6 % | 3,23 | -7,8 % | -9,9 % bis -5,8 % | -7,3 % (11129) | -8,6 % (8677) | nicht bestätigt |
| 43 | Draw Odds Identifier | Remis | PDF-Ligen | 697 | 31,9 % | 3,24 | +3,2 % | -8,1 % bis +14,4 % | +8,2 % (404) | -3,8 % (293) | nicht bestätigt |
| 44 | Underdog Value Play | Doppelte Chance (Sieg oder Remis) | alle Ligen | 570 | 31,9 % | 2,69 | -17,7 % | -28,1 % bis -7,2 % | -17,9 % (341) | -17,3 % (229) | nicht bestätigt |
| 45 | League-Specific Trends · Eredivisie | Over 2.5 | alle Ligen | 1058 | 61,7 % | 1,57 | -4,3 % | -8,9 % bis +0,4 % | -4,8 % (616) | -3,5 % (442) | nicht bestätigt |
| 45 | League-Specific Trends · Ligue 1 | Under 2.5 | alle Ligen | 1035 | 46,2 % | 2,12 | -5,1 % | -11,5 % bis +1,3 % | -6,9 % (612) | -2,6 % (423) | nicht bestätigt |
| 46 | Travel & Fatigue Factor · Europapokal, dann auswärts | Sieg | alle Ligen | 1247 | 25,9 % | 4,43 | -19,3 % | -28,2 % bis -10,4 % | -16,4 % (663) | -22,6 % (584) | nicht bestätigt |
| 46 | Travel & Fatigue Factor · unter 3 Tage Pause | Sieg | alle Ligen | 3236 | 30,2 % | 4,12 | -15,4 % | -20,8 % bis -10,0 % | -17,6 % (1800) | -12,8 % (1436) | nicht bestätigt |
| 47 | Form Streak Exploitation · 4+ Siege in Serie | Sieg | alle Ligen | 3017 | 53,5 % | 2,13 | -5,5 % | -9,2 % bis -1,9 % | -6,7 % (1639) | -4,0 % (1378) | nicht bestätigt |
| 47 | Form Streak Exploitation · gegen 4+ Niederlagen in Serie | Sieg | alle Ligen | 2757 | 47,3 % | 2,24 | -9,1 % | -13,1 % bis -5,0 % | -10,1 % (1556) | -7,8 % (1201) | nicht bestätigt |
| 48 | Head-to-Head Specialists | Sieg | alle Ligen | 5064 | 53,3 % | 2,01 | -7,3 % | -10,0 % bis -4,6 % | -4,7 % (2469) | -9,8 % (2595) | nicht bestätigt |
| 49 | Early Season Caution · Favorit auf Sieg (zum Vergleich) | Sieg | alle Ligen | 1498 | 74,0 % | 1,34 | -2,2 % | -5,2 % bis +0,8 % | -2,1 % (758) | -2,3 % (740) | nicht bestätigt |
| 49 | Early Season Caution · Over 1.5 statt Sieg | Over 1.5 | alle Ligen | 1441 | 82,2 % | 1,17 | -4,0 % | -6,3 % bis -1,6 % | -2,7 % (716) | -5,2 % (725) | nicht bestätigt |
| 50 | End-of-Season Motivation | Sieg | alle Ligen | 2793 | 41,2 % | 2,94 | -4,9 % | -9,8 % bis +0,1 % | -8,2 % (1689) | +0,2 % (1104) | nicht bestätigt |
| 52 | Over 0.5 Goals Acca | Over 0.5 | alle Ligen | 32275 | 93,4 % | 1,04 | -3,2 % | -3,5 % bis -2,9 % | -3,0 % (18188) | -3,5 % (14087) | nicht bestätigt |
| 52 | Over 0.5 Goals Acca · Kombi: 5 Spiele | Kombiwette | alle Ligen | 5925 | 71,1 % | 1,20 | -15,1 % | -16,5 % bis -13,7 % | -14,3 % (3342) | -16,1 % (2583) | nicht bestätigt |
| 52 | Over 0.5 Goals Acca · Kombi: 8 Spiele | Kombiwette | alle Ligen | 3503 | 58,6 % | 1,35 | -22,3 % | -24,5 % bis -20,1 % | -20,5 % (1962) | -24,6 % (1541) | nicht bestätigt |
| 54 | HT Over/Under Trap Exploitation · Angriffsteams | Over 1.5 Tore 1. HZ | alle Ligen | 3669 | 40,4 % | 2,39 | -6,0 % | -9,7 % bis -2,2 % | -1,8 % (1878) | -10,3 % (1791) | nicht bestätigt |
| 54 | HT Over/Under Trap Exploitation · defensive Teams | Under 0.5 Tore 1. HZ | alle Ligen | 1355 | 34,7 % | 2,63 | -11,2 % | -17,7 % bis -4,6 % | -15,3 % (710) | -6,6 % (645) | nicht bestätigt |
| 57 | Win to Nil System | Sieg zu null | alle Ligen | 1491 | 39,8 % | 2,31 | -11,2 % | -16,9 % bis -5,5 % | -11,5 % (872) | -10,7 % (619) | nicht bestätigt |
| 57 | Win to Nil System | Sieg zu null | PDF-Ligen | 100 | 41,0 % | 2,25 | -7,9 % | -29,8 % bis +14,1 % | -18,4 % (64) | +10,9 % (36) | zu wenige Fälle |
| 59 | Over 2.5 + BTTS Banker · Einzelmarkt | BTTS Ja | alle Ligen | 8247 | 59,7 % | 1,64 | -3,0 % | -4,8 % bis -1,3 % | -2,0 % (4356) | -4,2 % (3891) | nicht bestätigt |
| 59 | Over 2.5 + BTTS Banker · Einzelmarkt | Over 2.5 | alle Ligen | 8310 | 58,8 % | 1,67 | -3,9 % | -5,7 % bis -2,1 % | -4,3 % (4397) | -3,5 % (3913) | nicht bestätigt |
| 59 | Over 2.5 + BTTS Banker · Einzelmarkt | BTTS Ja | PDF-Ligen | 317 | 61,8 % | 1,53 | -6,1 % | -14,3 % bis +2,1 % | +1,5 % (173) | -15,3 % (144) | nicht bestätigt |
| 59 | Over 2.5 + BTTS Banker · Einzelmarkt | Over 2.5 | PDF-Ligen | 317 | 70,0 % | 1,47 | +2,2 % | -5,3 % bis +9,8 % | +5,4 % (173) | -1,6 % (144) | nicht bestätigt |
| 60 | The Hybrid Accumulator · Kombi: 3 Banker + 1 BTTS | Kombiwette | alle Ligen | 230 | 26,5 % | 3,41 | -9,8 % | -29,3 % bis +9,8 % | -9,1 % (139) | -10,8 % (91) | zu wenige Fälle |
| 60 | The Hybrid Accumulator · Kombi: 4 Banker + 2 BTTS | Kombiwette | alle Ligen | 88 | 8,0 % | 7,47 | -42,4 % | -83,7 % bis -1,2 % | -57,8 % (50) | -22,3 % (38) | zu wenige Fälle |

## Strategien ohne Quote in den Daten

Hier lässt sich nur sagen, wie oft die Wette aufging. „Nötige Quote“ ist die Quote, ab der sich die Wette bei dieser Trefferquote gerade trägt (1 / Trefferquote); „vorsichtig“ rechnet mit dem unteren Rand des 95-%-Bereichs. Liegt die Quote beim Buchmacher darunter, verliert die Wette auf Dauer. „Alle Spiele“ ist die Trefferquote derselben Wette ohne den Auslöser. „Bei PDF-Quote“ zeigt den Gewinn je Wette, wenn man die Quote bekäme, die das PDF als üblich nennt (unterer und oberer Rand).

| Nr. | Strategie | Wette | Ligen | Fälle | Trefferquote | 95-%-Bereich | 1. / 2. Hälfte | alle Spiele | nötige Quote (vorsichtig) | bei PDF-Quote |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | Late Goal Chase | noch ein Tor nach der 70. Minute | alle Ligen | 12675 | 53,3 % | 52,5 % bis 54,2 % | 53,0 % / 53,8 % | 55,7 % | 1,87 (1,91) | 1,50: -20,0 % · 2,20: +17,4 % |
| 5 | BTTS & Win Combo | Sieg & BTTS | alle Ligen | 1524 | 36,7 % | 34,3 % bis 39,1 % | 34,8 % / 38,9 % | – | 2,73 (2,92) | 2,50: -8,3 % · 4,00: +46,7 % |
| 7 | 0-0 HT Escape (Second-Half Goal System) | Over 0.5 Tore 2. HZ | alle Ligen | 10446 | 75,7 % | 74,8 % bis 76,5 % | 74,9 % / 76,6 % | 78,5 % | 1,32 (1,34) | 1,30: -1,6 % · 1,60: +21,1 % |
| 9 | Team Goals Overs | Team Over 1.5 Tore | alle Ligen | 2834 | 72,6 % | 70,9 % bis 74,2 % | 71,5 % / 74,0 % | – | 1,38 (1,41) | – |
| 9 | Team Goals Overs | Team Over 2.5 Tore | alle Ligen | 2834 | 46,0 % | 44,1 % bis 47,8 % | 44,8 % / 47,5 % | – | 2,17 (2,27) | – |
| 10 | Underdog Early Goal Angle · Außenseiter auswärts | Team trifft in der 1. HZ | alle Ligen | 2228 | 33,1 % | 31,2 % bis 35,1 % | 32,6 % / 33,6 % | – | 3,02 (3,21) | – |
| 10 | Underdog Early Goal Angle · Außenseiter zu Hause | Team trifft in der 1. HZ | alle Ligen | 532 | 35,5 % | 31,6 % bis 39,7 % | 39,1 % / 30,7 % | – | 2,81 (3,17) | – |
| 12 | Favourite Losing Comeback · jeder Favorit | Sieg | alle Ligen | 11585 | 9,2 % | 8,7 % bis 9,8 % | 9,2 % / 9,3 % | – | 10,82 (11,45) | 2,50: -76,9 % · 5,00: -53,8 % |
| 12 | Favourite Losing Comeback · starker Favorit | Sieg | alle Ligen | 972 | 20,5 % | 18,1 % bis 23,1 % | 20,7 % / 20,1 % | – | 4,88 (5,54) | 2,50: -48,8 % · 5,00: +2,4 % |
| 12 | Favourite Losing Comeback · jeder Favorit | Sieg | PDF-Ligen | 537 | 12,3 % | 9,8 % bis 15,3 % | 15,2 % / 8,1 % | – | 8,14 (10,23) | 2,50: -69,3 % · 5,00: -38,5 % |
| 12 | Favourite Losing Comeback · starker Favorit | Sieg | PDF-Ligen | 73 | 28,8 % | 19,7 % bis 40,0 % | 30,0 % / 26,1 % | – | 3,48 (5,09) | 2,50: -28,1 % · 5,00: +43,8 % |
| 13 | Underdog Handicap Value (+1.5, +2.0) | Asian Handicap +1.5 | alle Ligen | 7676 | 52,9 % | 51,8 % bis 54,1 % | 52,4 % / 53,6 % | – | 1,89 (1,93) | – |
| 13 | Underdog Handicap Value (+1.5, +2.0) | Asian Handicap +2.0 | alle Ligen | 7676 | 66,5 % (Einsatz zurück: 20,4 %) | 65,3 % bis 67,7 % | 66,7 % / 66,2 % | – | 1,50 (1,53) | – |
| 13 | Underdog Handicap Value (+1.5, +2.0) | Asian Handicap +1.5 | PDF-Ligen | 269 | 53,9 % | 47,9 % bis 59,8 % | 56,8 % / 50,4 % | – | 1,86 (2,09) | – |
| 13 | Underdog Handicap Value (+1.5, +2.0) | Asian Handicap +2.0 | PDF-Ligen | 269 | 69,0 % (Einsatz zurück: 21,9 %) | 62,5 % bis 74,9 % | 72,4 % / 64,9 % | – | 1,45 (1,60) | – |
| 14 | Half-Time/Full-Time Flip | HT/FT: Team führt zur Pause, Gegner gewinnt | alle Ligen | 21967 | 3,1 % | 2,8 % bis 3,3 % | 3,1 % / 3,0 % | – | 32,59 (35,11) | 15,00: -54,0 % |
| 16 | Away Day Fade | Team Over 1.5 Tore | alle Ligen | 20787 | 47,6 % | 46,9 % bis 48,3 % | 47,2 % / 48,1 % | – | 2,10 (2,13) | – |
| 22 | Corners-to-Goals Conversion | Over 0.5 Tore 2. HZ | alle Ligen | 9491 | 80,7 % | 79,9 % bis 81,5 % | 80,4 % / 81,2 % | 78,5 % | 1,24 (1,25) | – |
| 25 | Unders After Early Goal | Under 3.5 | alle Ligen | 10704 | 49,6 % | 48,7 % bis 50,5 % | 50,2 % / 48,9 % | 70,3 % | 2,02 (2,06) | – |
| 25 | Unders After Early Goal | Under 4.5 | alle Ligen | 10704 | 71,6 % | 70,7 % bis 72,4 % | 72,1 % / 70,9 % | 85,3 % | 1,40 (1,41) | – |
| 26 | Overreaction Odds Value | Under 4.5 | alle Ligen | 3319 | 53,8 % | 52,1 % bis 55,5 % | 53,7 % / 53,8 % | 85,3 % | 1,86 (1,92) | – |
| 30 | Second-Half Overload | Over 1.5 Tore 2. HZ | alle Ligen | 10446 | 41,8 % | 40,9 % bis 42,8 % | 40,9 % / 43,0 % | 45,3 % | 2,39 (2,45) | – |
| 31 | Early Corner Pressure | Over 4.5 Ecken 1. HZ | alle Ligen | 354 | 60,7 % | 55,6 % bis 65,7 % | 64,5 % / 54,5 % | – | 1,65 (1,80) | – |
| 31 | Early Corner Pressure | Over 4.5 Ecken 1. HZ | PDF-Ligen | 34 | 82,4 % | 66,5 % bis 91,7 % | 83,3 % / 75,0 % | – | 1,21 (1,50) | – |
| 33 | Asian Corners Handicap | Ecken-Handicap −2.5 | alle Ligen | 1020 | 66,1 % | 63,1 % bis 68,9 % | 69,7 % / 61,1 % | – | 1,51 (1,58) | – |
| 33 | Asian Corners Handicap | Ecken-Handicap −3.5 | alle Ligen | 1020 | 55,4 % | 52,3 % bis 58,4 % | 57,9 % / 52,0 % | – | 1,81 (1,91) | – |
| 35 | Referee Strictness Model | Over 4.5 Karten | alle Ligen | 2235 | 68,8 % | 66,9 % bis 70,7 % | 68,9 % / 68,7 % | 47,0 % | 1,45 (1,50) | – |
| 35 | Referee Strictness Model | Over 5.5 Karten | alle Ligen | 2235 | 54,0 % | 51,9 % bis 56,1 % | 55,1 % / 51,7 % | 31,7 % | 1,85 (1,93) | – |
| 35 | Referee Strictness Model | Over 4.5 Karten | PDF-Ligen | 186 | 65,6 % | 58,5 % bis 72,0 % | 64,9 % / 73,3 % | 47,0 % | 1,52 (1,71) | – |
| 35 | Referee Strictness Model | Over 5.5 Karten | PDF-Ligen | 186 | 48,4 % | 41,3 % bis 55,5 % | 47,4 % / 60,0 % | 31,7 % | 2,07 (2,42) | – |
| 36 | Underdog Fouls Strategy | Team bekommt die meisten Karten | alle Ligen | 6089 | 54,2 % | 52,9 % bis 55,4 % | 54,4 % / 53,9 % | – | 1,85 (1,89) | 1,80: -2,5 % · 2,20: +19,2 % |
| 39 | First 15 Minutes Card Alert | Over 4.5 Karten | alle Ligen | 6259 | 66,6 % | 65,4 % bis 67,7 % | 68,7 % / 63,9 % | 47,0 % | 1,50 (1,53) | – |
| 39 | First 15 Minutes Card Alert | Over 5.5 Karten | alle Ligen | 6259 | 48,9 % | 47,7 % bis 50,2 % | 50,6 % / 46,9 % | 31,7 % | 2,04 (2,10) | – |
| 39 | First 15 Minutes Card Alert | Over 4.5 Karten | PDF-Ligen | 469 | 77,4 % | 73,4 % bis 81,0 % | 79,9 % / 75,4 % | 47,0 % | 1,29 (1,36) | – |
| 39 | First 15 Minutes Card Alert | Over 5.5 Karten | PDF-Ligen | 469 | 63,1 % | 58,7 % bis 67,4 % | 63,2 % / 63,1 % | 31,7 % | 1,58 (1,70) | – |
| 44 | Underdog Value Play | Asian Handicap +1.0 | alle Ligen | 592 | 44,8 % (Einsatz zurück: 26,9 %) | 40,2 % bis 49,5 % | 43,9 % / 46,3 % | – | 2,23 (2,49) | – |
| 45 | League-Specific Trends · Brasilien Serie A | Over 4.5 Karten | alle Ligen | 1517 | 60,9 % | 58,4 % bis 63,3 % | 65,5 % / 56,3 % | 47,0 % | 1,64 (1,71) | – |
| 45 | League-Specific Trends · Brasilien Serie A | Over 5.5 Karten | alle Ligen | 1517 | 45,7 % | 43,2 % bis 48,2 % | 48,9 % / 42,5 % | 31,7 % | 2,19 (2,32) | – |
| 51 | Half-Time/Full-Time Value Play | HT/FT: Remis zur Pause, Team gewinnt | alle Ligen | 1459 | 21,3 % | 19,3 % bis 23,5 % | 21,2 % / 21,5 % | – | 4,69 (5,18) | 3,50: -25,4 % · 5,00: +6,6 % |
| 53 | Clean Sheet Fade | Team erzielt das nächste Tor (nach der Pause) | alle Ligen | 2614 | 65,0 % | 63,2 % bis 66,8 % | 65,1 % / 65,0 % | – | 1,54 (1,58) | – |
| 53 | Clean Sheet Fade | Team erzielt das nächste Tor (nach der Pause) | PDF-Ligen | 71 | 66,2 % | 54,6 % bis 76,1 % | 63,0 % / 72,0 % | – | 1,51 (1,83) | – |
| 55 | Early Goal, More Goals | Over 3.5 | alle Ligen | 10704 | 50,4 % | 49,5 % bis 51,3 % | 49,8 % / 51,1 % | 29,7 % | 1,98 (2,02) | – |
| 55 | Early Goal, More Goals | Over 4.5 | alle Ligen | 10704 | 28,4 % | 27,6 % bis 29,3 % | 27,9 % / 29,1 % | 14,7 % | 3,52 (3,62) | – |
| 56 | Underdog + BTTS Combo | Sieg & BTTS | alle Ligen | 9500 | 11,7 % | 11,0 % bis 12,3 % | 11,5 % / 11,9 % | – | 8,57 (9,06) | 4,00: -53,3 % · 6,00: -30,0 % |
| 58 | Penalty Spot Strategy | Elfmeter ja | alle Ligen | 15063 | 26,3 % | 25,6 % bis 27,0 % | 27,3 % / 23,8 % | – | 3,80 (3,90) | 2,50: -34,2 % |
| 58 | Penalty Spot Strategy | Elfmeter ja | PDF-Ligen | 413 | 27,8 % | 23,7 % bis 32,4 % | 27,8 % / – | – | 3,59 (4,21) | 2,50: -30,4 % |
| 59 | Over 2.5 + BTTS Banker | Over 2.5 & BTTS | alle Ligen | 8334 | 48,6 % | 47,5 % bis 49,7 % | 47,5 % / 49,8 % | – | 2,06 (2,10) | – |
| 59 | Over 2.5 + BTTS Banker | Over 2.5 & BTTS | PDF-Ligen | 317 | 55,2 % | 49,7 % bis 60,6 % | 56,6 % / 53,5 % | – | 1,81 (2,01) | – |

## Nicht gewertete Fälle

Ausgelöste Wetten, die fehlten, weil die Quelle das Ergebnis der Wettart (z. B. Karten, Ecken, Elfmeter) oder die Quote nicht erfasst hat.

| Nr. | Wette | ohne Ergebnis | ohne Quote |
|---|---|---|---|
| 1 | Over 0.5 Tore 1. HZ | 2 | 0 |
| 2 | noch ein Tor nach der 70. Minute | 18 | 0 |
| 3 | Over 1.5 | 1 | 0 |
| 4 · nur Quote | BTTS Ja | 17 | 0 |
| 7 | Over 0.5 Tore 2. HZ | 13 | 0 |
| 9 | Team Over 1.5 Tore | 1 | 0 |
| 9 | Team Over 2.5 Tore | 1 | 0 |
| 10 · Außenseiter auswärts | Team trifft in der 1. HZ | 3 | 0 |
| 11 | Remis | 25 | 0 |
| 12 · jeder Favorit | Sieg | 7 | 0 |
| 13 | Asian Handicap +1.5 | 2 | 0 |
| 13 | Asian Handicap +2.0 | 2 | 0 |
| 14 | HT/FT: Team führt zur Pause, Gegner gewinnt | 9 | 0 |
| 15 | Sieg | 13 | 52 |
| 16 | Doppelte Chance (Sieg oder Remis) | 12 | 763 |
| 16 | Team Over 1.5 Tore | 12 | 0 |
| 17 | Sieg | 1 | 0 |
| 18 | Doppelte Chance (Sieg oder Remis) | 10 | 0 |
| 19 | Doppelte Chance 12 (kein Remis) | 1 | 1678 |
| 22 | Over 0.5 Tore 2. HZ | 3 | 0 |
| 25 | Under 3.5 | 6 | 0 |
| 25 | Under 4.5 | 6 | 0 |
| 30 | Over 1.5 Tore 2. HZ | 13 | 0 |
| 31 | Over 4.5 Ecken 1. HZ | 15 | 0 |
| 33 | Ecken-Handicap −2.5 | 1 | 0 |
| 33 | Ecken-Handicap −3.5 | 1 | 0 |
| 35 | Over 4.5 Karten | 11 | 0 |
| 35 | Over 5.5 Karten | 11 | 0 |
| 36 | Team bekommt die meisten Karten | 22 | 0 |
| 39 | Over 4.5 Karten | 2 | 0 |
| 39 | Over 5.5 Karten | 2 | 0 |
| 43 | Remis | 19 | 0 |
| 44 | Asian Handicap +1.0 | 2 | 0 |
| 44 | Doppelte Chance (Sieg oder Remis) | 2 | 22 |
| 45 · Brasilien Serie A | Over 4.5 Karten | 3 | 0 |
| 45 · Brasilien Serie A | Over 5.5 Karten | 3 | 0 |
| 45 · Eredivisie | Over 2.5 | 3 | 0 |
| 46 · Europapokal, dann auswärts | Sieg | 0 | 2 |
| 46 · unter 3 Tage Pause | Sieg | 1 | 9 |
| 47 · 4+ Siege in Serie | Sieg | 7 | 14 |
| 47 · gegen 4+ Niederlagen in Serie | Sieg | 0 | 24 |
| 48 | Sieg | 2 | 17 |
| 49 · Over 1.5 statt Sieg | Over 1.5 | 0 | 57 |
| 50 | Sieg | 0 | 51 |
| 51 | HT/FT: Remis zur Pause, Team gewinnt | 1 | 0 |
| 52 | Over 0.5 | 18 | 0 |
| 53 | Team erzielt das nächste Tor (nach der Pause) | 2 | 0 |
| 54 · Angriffsteams | Over 1.5 Tore 1. HZ | 4 | 35 |
| 54 · defensive Teams | Under 0.5 Tore 1. HZ | 2 | 57 |
| 55 | Over 3.5 | 6 | 0 |
| 55 | Over 4.5 | 6 | 0 |
| 56 | Sieg & BTTS | 9 | 0 |
| 57 | Sieg zu null | 0 | 364 |
| 58 | Elfmeter ja | 132 | 0 |
| 59 | Over 2.5 & BTTS | 9 | 0 |
| 59 · Einzelmarkt | BTTS Ja | 9 | 87 |
| 59 · Einzelmarkt | Over 2.5 | 9 | 24 |

## Grenzen dieses Tests

- Die Quoten sind die, die FootyStats zum Spiel speichert. Welcher Buchmacher und welcher Zeitpunkt vor dem Anpfiff dahintersteht, sagt die Quelle nicht; die Quote, die man selbst bekommt, kann abweichen.
- Getestet ist, was in `STRATEGIEN.md` unter „Umsetzung“ steht. Wo das PDF nur Worte benutzt („stark“, „oft“), steht dort eine festgelegte Zahl – eine andere Zahl kann ein anderes Ergebnis geben.
- Bei Live-Strategien fehlen Live-Statistik und Live-Quote; geprüft ist nur, wie oft das Ereignis eintrat.
- Die Vergangenheit ist keine Zusage. Ein Gewinn, der sich nur in einer Hälfte zeigt, gilt hier nicht.
