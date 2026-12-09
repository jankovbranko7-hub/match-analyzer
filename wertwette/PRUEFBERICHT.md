# Prüfbericht „Wertwette“

Stand 2026-12-09. Erzeugt von `backtest.py` – diese Datei wird nicht von Hand geschrieben.

## Ergebnis in Kürze

- **Regeln des Buchs:** 14 von 14 liegen über alle Spiele im Minus; bestanden haben 0.
- **Modell (Wahrscheinlichkeit gegen Quote):** trifft schlechter als der Markt; von 65 geprüften Wertwetten-Varianten bestehen 0.
- **Bestanden (echte Wette möglich):** nichts.
- **Auf Beobachtung (nur Papier):** kombi:B4
- **Was sicher gilt:** Je höher die Quote, desto teurer die Wette – unter 1,30 kostet sie im Schnitt -4,3 %, ab 5,00 sind es -19,7 %. Kombiwetten vervielfachen den Verlust.

## Grundlage

- 66468 beendete Ligaspiele aus 45 Ligen (FootyStats), Saisons ab 2022. Europapokal und Nations League zählen nicht mit (kein Ligabetrieb).
- **Entwicklung:** Saisons mit Beginn 2022, 2023, 2024 (43630 Spiele). **Prüfung:** Beginn 2025, 2026 (22838 Spiele).
- Jede Wette: 1 Einheit zur Quote aus den Daten. **Ertrag** = Gewinn je gesetzter Einheit. **nötig** = Trefferquote, ab der die Wetten bei ihren Quoten ohne Verlust wären. **Unsicherheit** = zwei Standardfehler des Ertrags.
- **BESTEHT** heißt: Ertrag in Entwicklung und Prüfung über null, mindestens 300 Wetten in der Prüfung, und der Ertrag über alles bleibt auch nach Abzug der Unsicherheit über null.
- Der Stand eines Teams vor einem Spiel enthält nur frühere Spiele (geprüft in `selbsttest.py`).

## 1. Blind auf jeden Markt – das ist die Hürde

Wer ohne jede Auswahl immer denselben Markt spielt, verliert die Marge des Buchmachers. Jede Regel muss besser sein als diese Zeile – und besser als null.

| Markt | Wetten | Treffer | nötig | Ertrag Entwicklung (n) | Ertrag Prüfung (n) | Ertrag gesamt | Unsicherheit | Urteil |
|---|---|---|---|---|---|---|---|---|
| Heimsieg | 65922 | 44,1 % | 47,1 % | -7,1 % (43224) | -8,0 % (22698) | -7,4 % | ± 0,9 % | fällt durch |
| Remis | 65923 | 25,7 % | 27,9 % | -7,8 % (43224) | -8,5 % (22699) | -8,0 % | ± 1,2 % | fällt durch |
| Auswärtssieg | 65922 | 30,2 % | 33,3 % | -11,5 % (43224) | -12,0 % (22698) | -11,7 % | ± 1,2 % | fällt durch |
| Over 1.5 | 64037 | 75,1 % | 79,1 % | -4,9 % (41487) | -5,2 % (22550) | -5,0 % | ± 0,4 % | fällt durch |
| Under 1.5 | 64047 | 24,9 % | 28,1 % | -11,5 % (41487) | -13,7 % (22560) | -12,3 % | ± 1,3 % | fällt durch |
| Over 2.5 | 65782 | 51,7 % | 54,9 % | -6,8 % (43056) | -4,7 % (22726) | -6,1 % | ± 0,7 % | fällt durch |
| Under 2.5 | 65782 | 48,3 % | 52,1 % | -7,1 % (43056) | -8,1 % (22726) | -7,4 % | ± 0,8 % | fällt durch |
| Over 3.5 | 64188 | 29,5 % | 33,6 % | -13,0 % (41618) | -12,4 % (22570) | -12,8 % | ± 1,1 % | fällt durch |
| Under 3.5 | 64191 | 70,5 % | 73,5 % | -3,8 % (41621) | -4,9 % (22570) | -4,2 % | ± 0,5 % | fällt durch |
| BTTS Ja | 64814 | 53,5 % | 56,7 % | -5,8 % (42232) | -5,2 % (22582) | -5,6 % | ± 0,7 % | fällt durch |
| BTTS Nein | 64814 | 46,5 % | 50,9 % | -8,0 % (42232) | -9,4 % (22582) | -8,5 % | ± 0,8 % | fällt durch |
| 1. Halbzeit Over 0.5 | 64460 | 70,4 % | 73,5 % | -4,0 % (41901) | -4,9 % (22559) | -4,3 % | ± 0,5 % | fällt durch |
| 1. Halbzeit Under 0.5 | 64460 | 29,6 % | 33,9 % | -13,1 % (41901) | -13,5 % (22559) | -13,2 % | ± 1,1 % | fällt durch |

Dieselben Wetten nach Höhe der Quote (alle Märkte zusammen):

| Quote | Wetten | Treffer | nötig | Ertrag Entwicklung (n) | Ertrag Prüfung (n) | Ertrag gesamt | Unsicherheit | Urteil |
|---|---|---|---|---|---|---|---|---|
| 1,00 bis unter 1,30 | 80511 | 78,9 % | 82,5 % | -3,9 % (48543) | -5,1 % (31968) | -4,3 % | ± 0,4 % | fällt durch |
| 1,30 bis unter 1,60 | 149200 | 67,2 % | 70,6 % | -4,6 % (98987) | -5,4 % (50213) | -4,9 % | ± 0,3 % | fällt durch |
| 1,60 bis unter 2,00 | 168579 | 52,6 % | 56,1 % | -6,4 % (113351) | -6,1 % (55228) | -6,3 % | ± 0,4 % | fällt durch |
| 2,00 bis unter 2,50 | 126386 | 42,3 % | 45,7 % | -7,3 % (81357) | -7,9 % (45029) | -7,5 % | ± 0,6 % | fällt durch |
| 2,50 bis unter 3,50 | 183812 | 30,2 % | 33,8 % | -10,6 % (120074) | -11,2 % (63738) | -10,8 % | ± 0,6 % | fällt durch |
| 3,50 bis unter 5,00 | 106975 | 22,4 % | 25,4 % | -12,1 % (70306) | -11,5 % (36669) | -11,9 % | ± 1,0 % | fällt durch |
| ab 5,00 | 28879 | 13,0 % | 15,9 % | -18,8 % (17645) | -21,2 % (11234) | -19,7 % | ± 2,6 % | fällt durch |

## 2. Die Regeln des Buchs

| Regel | Wetten | Treffer | nötig | Ertrag Entwicklung (n) | Ertrag Prüfung (n) | Ertrag gesamt | Unsicherheit | Urteil |
|---|---|---|---|---|---|---|---|---|
| **B1** #TOTP: Top-3-Team mit 2+ Toren in mind. 75 % der Spiele -> Sieg *(Kap. 5, #TOTP, Prompt 1)* | 1712 | 62,9 % | 65,7 % | -5,9 % (1100) | -5,9 % (612) | -5,9 % | ± 3,9 % | fällt durch |
| **B2** #TOTP: Top-3-Team gegen Team der unteren Tabellenhälfte -> Sieg *(Kap. 5, #TOTP, Prompt 3; Kap. 6, Akku-Prompt 3)* | 7803 | 61,0 % | 62,0 % | -0,7 % (5258) | -3,1 % (2545) | -1,5 % | ± 2,0 % | fällt durch |
| **B3** Over 2.5 in mind. 70 % der letzten 10 Spiele beider Teams -> Over 2.5 *(Kap. 6, Akku-Prompt 1)* | 2887 | 61,6 % | 64,4 % | -3,9 % (1789) | -5,4 % (1098) | -4,5 % | ± 2,9 % | fällt durch |
| **B4** Beide Teams trafen in mind. 80 % ihrer letzten 10 Spiele -> BTTS Ja *(Kap. 7, Serie A (Lesart: jedes Team für sich))* | 10835 | 57,4 % | 59,5 % | -3,2 % (7013) | -4,0 % (3822) | -3,5 % | ± 1,6 % | fällt durch |
| **B5** Beide Teams trafen in jedem ihrer letzten 5 Spiele -> BTTS Ja *(Kap. 5, BTTS, Prompt 3 (ohne „10+ Schüsse aufs Tor“, das kommt praktisch nie vor))* | 3095 | 58,2 % | 60,3 % | -2,6 % (1953) | -4,0 % (1142) | -3,1 % | ± 3,0 % | fällt durch |
| **B6** Heimfavorit mit Quote unter 1.80 -> Heimsieg *(Kap. 7, Ligue 1)* | 17737 | 64,5 % | 67,2 % | -4,0 % (11577) | -4,4 % (6160) | -4,1 % | ± 1,1 % | fällt durch |
| **B7** Remisquote zwischen 3.00 und 3.50 -> Remis *(Kap. 5, Draws, Prompt 1)* | 32395 | 28,4 % | 30,6 % | -6,5 % (21663) | -8,1 % (10732) | -7,0 % | ± 1,6 % | fällt durch |
| **B7b** wie B7, dazu ausgeglichene Quoten und zwei torarme Teams -> Remis *(Kap. 5, Draw Indicators (Lesart: Heim- und Gastquote höchstens 0.40 auseinander, beide Teams unter 2.5 Toren je Spiel))* | 862 | 28,2 % | 31,8 % | -10,9 % (636) | -12,1 % (226) | -11,2 % | ± 9,7 % | zu wenige Wetten |
| **B8** Tor in der 1. Halbzeit in mind. 70 % der Spiele beider Teams -> 1. Halbzeit Over 0.5 *(Kap. 7, Swiss Super League; Kap. 5, First-Half)* | 15059 | 73,0 % | 76,0 % | -3,6 % (9836) | -4,7 % (5223) | -4,0 % | ± 1,0 % | fällt durch |
| **B9** Under 2.5 in mind. 65 % der Spiele beider Teams -> Under 2.5 *(Kap. 5, Over/Under, Prompt 2 (Lesart: je Team statt je Liga))* | 1435 | 60,4 % | 64,8 % | -3,0 % (903) | -13,6 % (532) | -6,9 % | ± 4,0 % | fällt durch |
| **B10** Team mit deutlich mehr xG als Toren (letzte 10: mind. 3 Tore „zu wenig“) -> Sieg dieses Teams *(Kap. 1, xG; Kap. 6, Value, Prompt 1 (Lesart: Schwelle 3 Tore))* | 15836 | 33,0 % | 35,3 % | -6,2 % (10050) | -10,3 % (5786) | -7,7 % | ± 2,5 % | fällt durch |
| **B11** Gegner eines Teams, das höchstens 4 Tage zuvor im Europapokal spielte -> Sieg des ausgeruhten Teams *(Kap. 3, Prompt 3; Kap. 6; Kap. 7, Premier League (Lesart: 4 Tage))* | 3276 | 22,0 % | 25,2 % | -16,1 % (2061) | -22,2 % (1215) | -18,4 % | ± 6,6 % | fällt durch |
| **B11b** Team, das höchstens 4 Tage zuvor im Europapokal spielte -> Sieg dieses Teams *(Gegenprobe zu B11)* | 3276 | 55,2 % | 57,9 % | -8,5 % (2061) | -4,3 % (1215) | -7,0 % | ± 3,3 % | fällt durch |
| **B12** Favorit mit Quote über 2.00 -> Sieg des Favoriten *(Kap. 6, Value, Prompt 3)* | 30827 | 40,9 % | 43,8 % | -6,7 % (20137) | -5,9 % (10690) | -6,5 % | ± 1,3 % | fällt durch |

## 3. Das Modell gegen den Markt

Log-Verlust: je kleiner, desto besser trifft die Wahrscheinlichkeit. „Markt“ ist die Wahrscheinlichkeit aus den Quoten ohne Marge.

| Markt | Modell Entwicklung | Markt Entwicklung | Modell Prüfung | Markt Prüfung |
|---|---|---|---|---|
| 1X2 | 1,0135 | 1,0029 | 1,0201 | 1,0044 |
| Over/Under 2.5 | 0,6848 | 0,6770 | 0,6813 | 0,6724 |
| BTTS | 0,6888 | 0,6846 | 0,6840 | 0,6803 |

Trifft das Modell, was es sagt? (alle Saisons)


**Heimsieg**

| Modell sagt | Spiele | Modell im Schnitt | tatsächlich |
|---|---|---|---|
| 0–10 % | 140 | 8,2 % | 8,6 % |
| 10–20 % | 1493 | 16,1 % | 14,4 % |
| 20–30 % | 5536 | 25,9 % | 24,4 % |
| 30–40 % | 13320 | 35,5 % | 33,8 % |
| 40–50 % | 16813 | 44,9 % | 45,0 % |
| 50–60 % | 10734 | 54,4 % | 55,6 % |
| 60–70 % | 4385 | 64,1 % | 65,9 % |
| 70–80 % | 1389 | 74,2 % | 81,8 % |
| 80–90 % | 389 | 83,7 % | 86,4 % |

**Over 2.5**

| Modell sagt | Spiele | Modell im Schnitt | tatsächlich |
|---|---|---|---|
| 20–30 % | 365 | 27,8 % | 33,2 % |
| 30–40 % | 5761 | 36,6 % | 41,2 % |
| 40–50 % | 19782 | 45,5 % | 47,8 % |
| 50–60 % | 20118 | 54,5 % | 54,4 % |
| 60–70 % | 7183 | 63,7 % | 62,5 % |
| 70–80 % | 958 | 73,1 % | 71,0 % |

**BTTS Ja**

| Modell sagt | Spiele | Modell im Schnitt | tatsächlich |
|---|---|---|---|
| 30–40 % | 1868 | 37,6 % | 41,8 % |
| 40–50 % | 18463 | 46,2 % | 49,7 % |
| 50–60 % | 26975 | 54,5 % | 54,7 % |
| 60–70 % | 6673 | 63,1 % | 61,3 % |
| 70–80 % | 228 | 71,9 % | 64,5 % |

## 4. Wertwetten des Modells

Gewettet wird, wenn Modell-Wahrscheinlichkeit × Quote − 1 mindestens die Schwelle erreicht (beide Teams mit mindestens 6 Saisonspielen).

| Markt, Schwelle | Wetten | Treffer | nötig | Ertrag Entwicklung (n) | Ertrag Prüfung (n) | Ertrag gesamt | Unsicherheit | Urteil |
|---|---|---|---|---|---|---|---|---|
| Heimsieg, ab +0,0 % | 18663 | 34,8 % | 37,4 % | -5,9 % (11923) | -11,0 % (6740) | -7,8 % | ± 2,1 % | fällt durch |
| Heimsieg, ab +5,0 % | 13058 | 31,7 % | 34,5 % | -6,9 % (8190) | -12,3 % (4868) | -8,9 % | ± 2,7 % | fällt durch |
| Heimsieg, ab +10,0 % | 9002 | 29,5 % | 31,7 % | -4,6 % (5531) | -12,6 % (3471) | -7,7 % | ± 3,5 % | fällt durch |
| Heimsieg, ab +15,0 % | 6223 | 27,0 % | 29,0 % | -2,8 % (3818) | -15,4 % (2405) | -7,6 % | ± 4,6 % | fällt durch |
| Heimsieg, ab +20,0 % | 4349 | 24,2 % | 26,7 % | -4,4 % (2668) | -17,0 % (1681) | -9,2 % | ± 5,9 % | fällt durch |
| Remis, ab +0,0 % | 6474 | 20,1 % | 21,2 % | -6,1 % (4829) | -6,1 % (1645) | -6,1 % | ± 4,9 % | fällt durch |
| Remis, ab +5,0 % | 3911 | 18,5 % | 19,3 % | -6,1 % (2855) | -1,2 % (1056) | -4,8 % | ± 6,7 % | fällt durch |
| Remis, ab +10,0 % | 2488 | 17,5 % | 17,7 % | -0,5 % (1795) | -4,9 % (693) | -1,8 % | ± 9,0 % | fällt durch |
| Remis, ab +15,0 % | 1666 | 15,8 % | 16,4 % | -2,4 % (1194) | -8,2 % (472) | -4,0 % | ± 11,4 % | fällt durch |
| Remis, ab +20,0 % | 1141 | 15,7 % | 15,4 % | +5,4 % (821) | -9,8 % (320) | +1,1 % | ± 14,5 % | fällt durch |
| Auswärtssieg, ab +0,0 % | 20484 | 23,3 % | 26,0 % | -11,4 % (13767) | -14,1 % (6717) | -12,3 % | ± 2,5 % | fällt durch |
| Auswärtssieg, ab +5,0 % | 15619 | 21,6 % | 24,2 % | -12,6 % (10457) | -14,3 % (5162) | -13,2 % | ± 3,0 % | fällt durch |
| Auswärtssieg, ab +10,0 % | 11782 | 19,5 % | 22,5 % | -14,6 % (7836) | -16,7 % (3946) | -15,3 % | ± 3,6 % | fällt durch |
| Auswärtssieg, ab +15,0 % | 8793 | 18,0 % | 21,0 % | -15,3 % (5830) | -19,1 % (2963) | -16,6 % | ± 4,4 % | fällt durch |
| Auswärtssieg, ab +20,0 % | 6588 | 16,5 % | 19,5 % | -16,3 % (4324) | -20,4 % (2264) | -17,7 % | ± 5,2 % | fällt durch |
| Over 1.5, ab +0,0 % | 9921 | 70,7 % | 73,9 % | -4,5 % (6121) | -4,0 % (3800) | -4,3 % | ± 1,3 % | fällt durch |
| Over 1.5, ab +5,0 % | 3067 | 66,8 % | 69,1 % | -4,6 % (1732) | -1,4 % (1335) | -3,2 % | ± 2,6 % | fällt durch |
| Over 1.5, ab +10,0 % | 956 | 61,7 % | 63,0 % | -3,3 % (404) | -1,0 % (552) | -2,0 % | ± 5,3 % | fällt durch |
| Over 1.5, ab +15,0 % | 401 | 55,9 % | 56,0 % | +1,3 % (157) | -2,5 % (244) | -1,0 % | ± 9,6 % | zu wenige Wetten |
| Over 1.5, ab +20,0 % | 214 | 51,4 % | 48,6 % | +3,8 % (134) | +3,3 % (80) | +3,6 % | ± 15,1 % | zu wenige Wetten |
| Under 1.5, ab +0,0 % | 14624 | 22,3 % | 25,3 % | -12,5 % (11079) | -16,3 % (3545) | -13,4 % | ± 2,8 % | fällt durch |
| Under 1.5, ab +5,0 % | 10536 | 21,4 % | 24,7 % | -13,4 % (8069) | -18,2 % (2467) | -14,6 % | ± 3,3 % | fällt durch |
| Under 1.5, ab +10,0 % | 7315 | 20,7 % | 24,0 % | -13,3 % (5623) | -18,9 % (1692) | -14,6 % | ± 4,1 % | fällt durch |
| Under 1.5, ab +15,0 % | 5027 | 19,6 % | 23,2 % | -14,8 % (3925) | -24,6 % (1102) | -16,9 % | ± 5,0 % | fällt durch |
| Under 1.5, ab +20,0 % | 3348 | 18,8 % | 22,4 % | -14,5 % (2628) | -30,4 % (720) | -17,9 % | ± 6,3 % | fällt durch |
| Over 2.5, ab +0,0 % | 14204 | 48,1 % | 50,6 % | -6,3 % (7738) | -3,8 % (6466) | -5,1 % | ± 1,7 % | fällt durch |
| Over 2.5, ab +5,0 % | 8460 | 45,7 % | 48,6 % | -8,0 % (4428) | -4,5 % (4032) | -6,3 % | ± 2,3 % | fällt durch |
| Over 2.5, ab +10,0 % | 4723 | 44,5 % | 46,4 % | -8,8 % (2377) | -0,1 % (2346) | -4,5 % | ± 3,2 % | fällt durch |
| Over 2.5, ab +15,0 % | 2543 | 41,1 % | 44,3 % | -12,7 % (1188) | -2,8 % (1355) | -7,5 % | ± 4,5 % | fällt durch |
| Over 2.5, ab +20,0 % | 1429 | 39,5 % | 42,2 % | -14,7 % (597) | -1,6 % (832) | -7,1 % | ± 6,2 % | fällt durch |
| Under 2.5, ab +0,0 % | 18054 | 45,1 % | 48,5 % | -6,3 % (13434) | -10,4 % (4620) | -7,3 % | ± 1,6 % | fällt durch |
| Under 2.5, ab +5,0 % | 11376 | 43,5 % | 46,9 % | -6,3 % (8540) | -12,2 % (2836) | -7,8 % | ± 2,0 % | fällt durch |
| Under 2.5, ab +10,0 % | 6733 | 41,9 % | 45,1 % | -6,5 % (5070) | -11,4 % (1663) | -7,7 % | ± 2,8 % | fällt durch |
| Under 2.5, ab +15,0 % | 3736 | 40,1 % | 42,8 % | -5,0 % (2798) | -13,1 % (938) | -7,0 % | ± 3,9 % | fällt durch |
| Under 2.5, ab +20,0 % | 2070 | 37,8 % | 40,4 % | -5,8 % (1496) | -12,5 % (574) | -7,6 % | ± 5,4 % | fällt durch |
| Over 3.5, ab +0,0 % | 12668 | 26,2 % | 30,0 % | -14,5 % (6975) | -13,0 % (5693) | -13,8 % | ± 2,7 % | fällt durch |
| Over 3.5, ab +5,0 % | 8924 | 25,3 % | 29,1 % | -15,2 % (4832) | -13,4 % (4092) | -14,4 % | ± 3,3 % | fällt durch |
| Over 3.5, ab +10,0 % | 6161 | 24,2 % | 28,0 % | -16,4 % (3274) | -13,1 % (2887) | -14,8 % | ± 4,0 % | fällt durch |
| Over 3.5, ab +15,0 % | 4136 | 22,7 % | 26,9 % | -18,2 % (2110) | -14,7 % (2026) | -16,5 % | ± 5,0 % | fällt durch |
| Over 3.5, ab +20,0 % | 2728 | 21,7 % | 25,7 % | -17,5 % (1313) | -14,6 % (1415) | -16,0 % | ± 6,4 % | fällt durch |
| Under 3.5, ab +0,0 % | 16586 | 66,0 % | 68,7 % | -3,9 % (12697) | -4,9 % (3889) | -4,1 % | ± 1,1 % | fällt durch |
| Under 3.5, ab +5,0 % | 7954 | 62,9 % | 65,2 % | -3,3 % (6049) | -5,3 % (1905) | -3,8 % | ± 1,7 % | fällt durch |
| Under 3.5, ab +10,0 % | 3489 | 60,0 % | 61,3 % | -0,9 % (2604) | -6,8 % (885) | -2,4 % | ± 2,8 % | fällt durch |
| Under 3.5, ab +15,0 % | 1527 | 56,4 % | 57,4 % | +0,9 % (1104) | -11,0 % (423) | -2,4 % | ± 4,5 % | fällt durch |
| Under 3.5, ab +20,0 % | 697 | 54,1 % | 53,8 % | +1,8 % (495) | -7,6 % (202) | -0,9 % | ± 7,1 % | zu wenige Wetten |
| BTTS Ja, ab +0,0 % | 10320 | 51,4 % | 52,6 % | -2,9 % (6194) | -1,0 % (4126) | -2,2 % | ± 1,9 % | fällt durch |
| BTTS Ja, ab +5,0 % | 4570 | 49,0 % | 50,3 % | -3,6 % (2693) | -0,5 % (1877) | -2,3 % | ± 3,0 % | fällt durch |
| BTTS Ja, ab +10,0 % | 1930 | 47,3 % | 47,8 % | -2,2 % (1064) | +0,7 % (866) | -0,9 % | ± 4,9 % | fällt durch |
| BTTS Ja, ab +15,0 % | 847 | 45,1 % | 45,7 % | +1,5 % (419) | -3,1 % (428) | -0,8 % | ± 7,7 % | fällt durch |
| BTTS Ja, ab +20,0 % | 356 | 43,0 % | 43,3 % | +0,4 % (154) | +0,5 % (202) | +0,5 % | ± 12,6 % | zu wenige Wetten |
| BTTS Nein, ab +0,0 % | 14200 | 44,4 % | 47,9 % | -6,5 % (10542) | -9,9 % (3658) | -7,4 % | ± 1,8 % | fällt durch |
| BTTS Nein, ab +5,0 % | 7325 | 43,7 % | 46,6 % | -5,7 % (5537) | -8,1 % (1788) | -6,3 % | ± 2,5 % | fällt durch |
| BTTS Nein, ab +10,0 % | 3405 | 42,0 % | 45,2 % | -5,3 % (2620) | -13,0 % (785) | -7,1 % | ± 3,8 % | fällt durch |
| BTTS Nein, ab +15,0 % | 1426 | 41,3 % | 43,8 % | -4,5 % (1084) | -8,8 % (342) | -5,5 % | ± 6,1 % | fällt durch |
| BTTS Nein, ab +20,0 % | 543 | 40,9 % | 42,0 % | -4,1 % (415) | +3,3 % (128) | -2,4 % | ± 10,3 % | zu wenige Wetten |
| 1. Halbzeit Over 0.5, ab +0,0 % | 9687 | 67,2 % | 70,1 % | -3,7 % (6301) | -4,9 % (3386) | -4,2 % | ± 1,4 % | fällt durch |
| 1. Halbzeit Over 0.5, ab +5,0 % | 2198 | 63,8 % | 67,3 % | -5,1 % (1345) | -5,6 % (853) | -5,3 % | ± 3,1 % | fällt durch |
| 1. Halbzeit Over 0.5, ab +10,0 % | 359 | 63,2 % | 64,3 % | -0,2 % (179) | -3,3 % (180) | -1,8 % | ± 8,0 % | zu wenige Wetten |
| 1. Halbzeit Over 0.5, ab +15,0 % | 60 | 55,0 % | 61,8 % | -7,1 % (13) | -11,8 % (47) | -10,8 % | ± 21,1 % | zu wenige Wetten |
| 1. Halbzeit Over 0.5, ab +20,0 % | 4 | 50,0 % | 56,7 % | +60,0 % (1) | -39,3 % (3) | -14,5 % | ± 99,1 % | zu wenige Wetten |
| 1. Halbzeit Under 0.5, ab +0,0 % | 9576 | 27,3 % | 31,1 % | -11,4 % (7016) | -18,3 % (2560) | -13,3 % | ± 2,9 % | fällt durch |
| 1. Halbzeit Under 0.5, ab +5,0 % | 5448 | 27,2 % | 30,3 % | -10,9 % (4114) | -15,6 % (1334) | -12,1 % | ± 4,0 % | fällt durch |
| 1. Halbzeit Under 0.5, ab +10,0 % | 2788 | 27,5 % | 29,4 % | -7,9 % (2169) | -14,5 % (619) | -9,4 % | ± 5,7 % | fällt durch |
| 1. Halbzeit Under 0.5, ab +15,0 % | 1435 | 28,6 % | 28,8 % | -5,3 % (1120) | -6,5 % (315) | -5,6 % | ± 8,2 % | fällt durch |
| 1. Halbzeit Under 0.5, ab +20,0 % | 742 | 32,3 % | 28,5 % | +6,4 % (581) | -0,7 % (161) | +4,9 % | ± 11,8 % | zu wenige Wetten |

## 5. Buchregel und Modell zusammen

Nur die Spiele, in denen die Buchregel gilt **und** das Modell in derselben Wette Wert sieht („Combining Multiple Prompts“, Kap. 6).

| Regel | Wetten | Treffer | nötig | Ertrag Entwicklung (n) | Ertrag Prüfung (n) | Ertrag gesamt | Unsicherheit | Urteil |
|---|---|---|---|---|---|---|---|---|
| **B1** + Modell | 344 | 41,9 % | 49,3 % | -19,5 % (211) | -14,7 % (133) | -17,7 % | ± 11,5 % | zu wenige Wetten |
| **B2** + Modell | 1691 | 48,4 % | 48,7 % | +0,9 % (1097) | -0,9 % (594) | +0,3 % | ± 5,5 % | fällt durch |
| **B3** + Modell | 825 | 57,6 % | 60,1 % | -6,5 % (448) | -1,4 % (377) | -4,2 % | ± 5,8 % | fällt durch |
| **B4** + Modell | 2140 | 56,7 % | 55,4 % | +3,4 % (1264) | +0,8 % (876) | +2,3 % | ± 3,9 % | im Plus, aber nicht gesichert |
| **B5** + Modell | 591 | 57,0 % | 55,9 % | +3,3 % (348) | +0,4 % (243) | +2,1 % | ± 7,4 % | zu wenige Wetten |
| **B6** + Modell | 1339 | 59,7 % | 62,5 % | -3,5 % (867) | -6,5 % (472) | -4,5 % | ± 4,3 % | fällt durch |
| **B7** + Modell | 393 | 29,0 % | 29,8 % | -0,0 % (376) | -59,3 % (17) | -2,6 % | ± 15,4 % | zu wenige Wetten |
| **B7b** + Modell | 36 | 30,6 % | 30,1 % | +3,5 % (35) | -100,0 % (1) | +0,6 % | ± 51,3 % | zu wenige Wetten |
| **B8** + Modell | 3234 | 69,4 % | 72,4 % | -3,3 % (2129) | -6,2 % (1105) | -4,3 % | ± 2,2 % | fällt durch |
| **B9** + Modell | 542 | 54,2 % | 59,7 % | -3,5 % (388) | -23,7 % (154) | -9,2 % | ± 7,2 % | zu wenige Wetten |
| **B10** + Modell | 5718 | 25,1 % | 27,6 % | -7,2 % (3569) | -15,3 % (2149) | -10,2 % | ± 4,9 % | fällt durch |
| **B11** + Modell | 1178 | 18,4 % | 20,4 % | -9,3 % (767) | -23,0 % (411) | -14,1 % | ± 12,4 % | fällt durch |
| **B11b** + Modell | 588 | 37,2 % | 44,3 % | -14,9 % (352) | -17,5 % (236) | -16,0 % | ± 10,2 % | zu wenige Wetten |
| **B12** + Modell | 7870 | 40,6 % | 43,2 % | -4,1 % (5133) | -7,3 % (2737) | -5,2 % | ± 2,9 % | fällt durch |

## 6. „Goal Escalator“ (Kap. 4)

Das Buch setzt nach einem 0:0 zur Pause schrittweise auf „noch ein Tor“ zu Live-Quoten von 1,25, 1,50 und 2,00. Live-Quoten liefert FootyStats nicht – ein Ertrag lässt sich also nicht rechnen. Rechnen lässt sich, wie oft nach torlosem Stand noch ein Tor fällt, und welche Quote dazu gerade ohne Verlust wäre:

| Torlos bis Minute | Spiele | noch ein Tor | Quote ohne Verlust |
|---|---|---|---|
| 45 | 19563 | 75,5 % | 1,32 |
| 60 | 12816 | 62,6 % | 1,60 |
| 70 | 9762 | 50,9 % | 1,97 |
| 75 | 8547 | 43,9 % | 2,28 |
| 80 | 7455 | 35,7 % | 2,80 |

Mit mindestens 5 Ecken in der 1. Halbzeit (das „viel los, aber kein Tor“ des Buchs): 76,8 % von 9165 Spielen; mit weniger Ecken: 74,6 % von 9681. Die Quote 1,25 braucht 80 %, 1,50 braucht 66,7 %, 2,00 braucht 50 %.

## 7. „Viel xG, wenig Tore – das Team ist fällig“ (Kap. 1)

| Lage aus den letzten 10 Spielen | Fälle | Tore je Spiel zuletzt | xG je Spiel zuletzt | Tore im nächsten Spiel |
|---|---|---|---|---|
| Glück (Tore mind. 3 über den xG) | 18923 | 2,01 | 1,44 | 1,59 |
| Pech (xG mind. 3 Tore über den Toren) | 22945 | 0,88 | 1,38 | 1,23 |
| dazwischen | 50791 | 1,32 | 1,34 | 1,34 |

## 8. Kombiwetten (Kap. 6, Prompts 51–70)

Dieselben Wetten (Regel B6) einmal einzeln, einmal zu Dreier-Kombis je Tag gebündelt:

- einzeln: 16137 Wetten, Ertrag -4,1 %
- als Dreier-Kombi: 5379 Wetten, Treffer 26,8 %, Ertrag -11,9 % (Unsicherheit ± 4,1 %)

## 9. Ligen (Kap. 7)

Anteile über alle Saisons ab 2022; „Ertrag“ = blind immer diesen Markt in dieser Liga gespielt.

| Liga | Spiele | Tore je Spiel | Over 2.5 | Ertrag Over 2.5 | BTTS | Ertrag BTTS Ja | Remis | Ertrag Remis | Tor 1. Halbzeit | Tor ab Minute 76 |
|---|---|---|---|---|---|---|---|---|---|---|
| Argentina Primera División | 2560 | 2,12 | 36 % | -13,0 % | 44 % | -5,9 % | 32 % | -1,9 % | 62 % | 41 % |
| Austria 2. Liga | 1062 | 2,90 | 56 % | -6,2 % | 54 % | -11,8 % | 22 % | -19,1 % | 72 % | 49 % |
| Austria Bundesliga | 870 | 2,80 | 54 % | -6,0 % | 55 % | -6,5 % | 26 % | -5,3 % | 72 % | 50 % |
| Belgium Pro League | 1385 | 2,85 | 55 % | -7,7 % | 54 % | -8,0 % | 25 % | -7,0 % | 73 % | 51 % |
| Bolivia LFPB | 1396 | 3,02 | 58 % | -7,9 % | 57 % | -6,0 % | 23 % | -13,3 % | 73 % | 54 % |
| Brazil Serie A | 1900 | 2,50 | 47 % | -1,6 % | 51 % | +0,7 % | 27 % | -9,1 % | 70 % | 47 % |
| Bulgaria First League | 1267 | 2,40 | 44 % | -12,6 % | 43 % | -13,3 % | 25 % | -12,0 % | 66 % | 43 % |
| Chile Primera División | 1199 | 2,70 | 52 % | -2,1 % | 53 % | -6,0 % | 23 % | -19,7 % | 69 % | 51 % |
| Denmark Superliga | 874 | 2,96 | 57 % | -3,7 % | 60 % | -1,1 % | 27 % | +0,3 % | 73 % | 51 % |
| Ecuador Primera Categoría Serie A | 1343 | 2,48 | 45 % | -10,6 % | 50 % | -6,8 % | 27 % | -5,5 % | 68 % | 46 % |
| England Championship | 2464 | 2,57 | 49 % | -6,2 % | 53 % | -5,4 % | 26 % | -6,4 % | 70 % | 44 % |
| England EFL League One | 2432 | 2,60 | 50 % | -6,7 % | 51 % | -8,7 % | 25 % | -11,7 % | 70 % | 46 % |
| England Premier League | 1660 | 2,94 | 57 % | -5,1 % | 56 % | -4,3 % | 25 % | -2,7 % | 74 % | 51 % |
| France Ligue 1 | 1415 | 2,84 | 54 % | -4,9 % | 55 % | -3,7 % | 24 % | -9,2 % | 72 % | 49 % |
| France Ligue 2 | 1502 | 2,51 | 47 % | -4,5 % | 49 % | -8,1 % | 27 % | -10,9 % | 66 % | 45 % |
| Germany 2. Bundesliga | 1350 | 2,99 | 59 % | -4,4 % | 58 % | -8,9 % | 25 % | -7,2 % | 73 % | 50 % |
| Germany 3. Liga | 1680 | 2,98 | 58 % | -4,5 % | 60 % | -4,7 % | 24 % | -12,4 % | 75 % | 50 % |
| Germany Bundesliga | 1332 | 3,21 | 62 % | -2,2 % | 60 % | -3,8 % | 25 % | +2,8 % | 77 % | 54 % |
| Greece Super League | 1041 | 2,60 | 49 % | -3,5 % | 48 % | -4,2 % | 26 % | -6,4 % | 70 % | 47 % |
| Italy Serie A | 1661 | 2,59 | 48 % | -7,0 % | 50 % | -5,5 % | 27 % | -2,6 % | 69 % | 45 % |
| Italy Serie B | 1715 | 2,48 | 46 % | -4,4 % | 53 % | +0,7 % | 32 % | +3,0 % | 69 % | 46 % |
| Japan J1 League | 1549 | 2,56 | 48 % | -5,8 % | 51 % | -7,7 % | 27 % | -7,2 % | 64 % | 48 % |
| Mexico Liga MX | 1524 | 2,84 | 54 % | -4,3 % | 57 % | -2,4 % | 26 % | -7,2 % | 71 % | 50 % |
| Netherlands Eerste Divisie | 1698 | 3,13 | 61 % | -5,2 % | 59 % | -9,0 % | 22 % | -14,0 % | 78 % | 53 % |
| Netherlands Eredivisie | 1373 | 3,18 | 61 % | -4,2 % | 58 % | -4,2 % | 25 % | +6,6 % | 75 % | 55 % |
| Norway Eliteserien | 1192 | 3,16 | 62 % | -2,0 % | 58 % | -7,3 % | 21 % | -19,3 % | 75 % | 52 % |
| Paraguay Division Intermedia | 1200 | 2,48 | 44 % | -9,8 % | 50 % | -3,4 % | 28 % | -8,3 % | 53 % | 44 % |
| Paraguay Division Profesional | 1320 | 2,44 | 45 % | -9,1 % | 50 % | -1,8 % | 28 % | -5,8 % | 64 % | 47 % |
| Poland 1. Liga | 1389 | 2,74 | 53 % | -3,6 % | 56 % | -3,5 % | 27 % | -4,7 % | 72 % | 48 % |
| Poland Ekstraklasa | 1375 | 2,69 | 50 % | -8,6 % | 55 % | -4,7 % | 27 % | -7,5 % | 72 % | 48 % |
| Portugal Liga NOS | 1340 | 2,66 | 52 % | -2,7 % | 48 % | -6,6 % | 24 % | -13,6 % | 69 % | 49 % |
| Portugal LigaPro | 1340 | 2,51 | 47 % | -6,1 % | 52 % | -4,0 % | 28 % | -10,1 % | 69 % | 47 % |
| Republic of Ireland First Division | 888 | 2,84 | 54 % | -4,5 % | 54 % | -5,7 % | 25 % | -6,6 % | 72 % | 48 % |
| Republic of Ireland Premier Division | 901 | 2,52 | 48 % | -6,7 % | 51 % | -1,5 % | 28 % | -1,3 % | 69 % | 46 % |
| Saudi Arabia Professional League | 1282 | 2,93 | 56 % | -6,9 % | 55 % | -5,3 % | 22 % | -10,8 % | 73 % | 54 % |
| Scotland Premiership | 1013 | 2,89 | 57 % | +0,2 % | 52 % | -6,0 % | 23 % | -15,6 % | 76 % | 50 % |
| Serbia SuperLiga | 1309 | 2,69 | 51 % | -7,9 % | 50 % | -7,7 % | 24 % | -11,8 % | 70 % | 47 % |
| Spain La Liga | 1671 | 2,66 | 49 % | -5,7 % | 53 % | -0,3 % | 25 % | -11,1 % | 68 % | 48 % |
| Spain Segunda División | 2056 | 2,38 | 43 % | -7,4 % | 49 % | -4,3 % | 29 % | -7,8 % | 64 % | 46 % |
| Sweden Allsvenskan | 1200 | 2,80 | 53 % | -7,4 % | 52 % | -11,2 % | 23 % | -15,7 % | 70 % | 49 % |
| Switzerland Super League | 960 | 3,07 | 59 % | -6,6 % | 63 % | -2,8 % | 27 % | -0,8 % | 75 % | 53 % |
| Turkey 1. Lig | 1594 | 2,68 | 50 % | -11,9 % | 48 % | -11,8 % | 25 % | -11,8 % | 68 % | 50 % |
| Turkey Süper Lig | 1496 | 2,87 | 56 % | -6,1 % | 54 % | -5,8 % | 24 % | -8,0 % | 71 % | 52 % |
| USA MLS | 2607 | 3,02 | 60 % | -2,5 % | 60 % | -3,7 % | 26 % | -4,2 % | 74 % | 51 % |
| USA USL Championship | 2083 | 2,75 | 52 % | -9,4 % | 53 % | -9,3 % | 25 % | -13,0 % | 70 % | 48 % |
