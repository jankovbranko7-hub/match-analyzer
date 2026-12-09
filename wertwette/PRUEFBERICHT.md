# Prüfbericht „Wertwette“

Stand 2026-12-09. Erzeugt von `backtest.py` – diese Datei wird nicht von Hand geschrieben.

## Ergebnis in Kürze

- **Regeln des Buchs:** 14 von 14 liegen über alle Spiele im Minus; bestanden haben 0.
- **Modell (Wahrscheinlichkeit gegen Quote):** trifft in 6 von 6 Vergleichen schlechter als der Markt; von 65 geprüften Wertwetten-Varianten liegen 3 über alle Spiele im Plus, bestanden haben 0.
- **Bestanden (echte Wette möglich):** nichts.
- **Im Plus in beiden Zeiträumen:** 4 Varianten, davon 1 mit genug Wetten – siehe „Das Positive“.
- **Nach Höhe der Quote:** unter 1,30 kostet eine blinde Wette im Schnitt -4,3 %, ab 5,00 sind es -19,7 %.
- **Kombiwetten:** dieselben Wetten einzeln -4,0 %, als Dreier-Kombi -11,1 %.

## Das Positive

Von 93 geprüften Varianten lagen 4 in Entwicklung **und** Prüfung im Plus. Nur diese gibt `analyse.py --plus` als Tipp aus.

| Was | Wetten | Treffer | nötig | Ertrag Entwicklung (n) | Ertrag Prüfung (n) | Ertrag gesamt | Unsicherheit | Einordnung |
|---|---|---|---|---|---|---|---|---|
| B4 + Modell: Beide Teams trafen in mind. 80 % ihrer letzten 10 Spiele -> BTTS Ja – und das Modell sieht Wert | 2137 | 56,6 % | 55,4 % | +3,3 % (1263) | +0,4 % (874) | +2,1 % | ± 3,9 % | genug Wetten, nicht gesichert |
| B5 + Modell: Beide Teams trafen in jedem ihrer letzten 5 Spiele -> BTTS Ja – und das Modell sieht Wert | 591 | 57,0 % | 55,9 % | +3,3 % (348) | +0,4 % (243) | +2,1 % | ± 7,4 % | zu wenige Wetten – dünn |
| BTTS Ja, wenn das Modell mindestens 20 % Wert sieht | 353 | 43,1 % | 43,4 % | +0,4 % (154) | +0,7 % (199) | +0,6 % | ± 12,6 % | zu wenige Wetten – dünn |
| Over 1.5, wenn das Modell mindestens 20 % Wert sieht | 214 | 51,4 % | 48,6 % | +3,8 % (134) | +3,3 % (80) | +3,6 % | ± 15,1 % | zu wenige Wetten – dünn |

**Wie das zu lesen ist:** „Unsicherheit“ ist die Spanne, in der der wahre Ertrag ebenso gut liegen kann. Ist sie größer als der Ertrag, kann das Plus auch Zufall sein – und bei 93 Versuchen sind ein paar Zeilen im Plus auch dann zu erwarten, wenn nichts dahintersteckt. Ob das Plus hält, zeigt nur das Protokoll der kommenden Spiele.

## Grundlage

- 66468 beendete Ligaspiele aus 45 Ligen (FootyStats), Saisons ab 2022. Europapokal und Nations League zählen nicht mit (kein Ligabetrieb).
- **Entwicklung:** Saisons mit Beginn 2022, 2023, 2024 (43630 Spiele). **Prüfung:** Beginn ab 2025 (22838 Spiele).
- Jede Wette: 1 Einheit zur Quote aus den Daten. **Ertrag** = Gewinn je gesetzter Einheit. **nötig** = Trefferquote, ab der die Wetten bei ihren Quoten ohne Verlust wären. **Unsicherheit** = zwei Standardfehler des Ertrags.
- **BESTEHT** heißt: Ertrag in Entwicklung und Prüfung über null, mindestens 300 Wetten in der Prüfung, und der Ertrag über alles bleibt auch nach Abzug der Unsicherheit über null.
- Der Stand eines Teams vor einem Spiel enthält nur Spiele, deren Anstoß mindestens zwei Stunden zurückliegt (geprüft in `selbsttest.py`).
- Fehlende Halbzeitstände und unmögliche Quoten der Quelle gelten als „fehlt“ (`daten.saeubern`).
- Geprüft wurden 14 Regeln, 14 Verbindungen aus Regel und Modell und 65 Wertwetten-Varianten – zusammen 93. Bei so vielen Versuchen kann einer durch Zufall gut aussehen; die Schwelle ist dafür nicht verschärft.

## 1. Blind auf jeden Markt – das ist die Hürde

Wer ohne jede Auswahl immer denselben Markt spielt, verliert die Marge des Buchmachers. Jede Regel muss besser sein als diese Zeile – und besser als null.

| Markt | Wetten | Treffer | nötig | Ertrag Entwicklung (n) | Ertrag Prüfung (n) | Ertrag gesamt | Unsicherheit | Urteil |
|---|---|---|---|---|---|---|---|---|
| Heimsieg | 65777 | 44,1 % | 47,1 % | -7,1 % (43155) | -8,0 % (22622) | -7,4 % | ± 0,9 % | fällt durch |
| Remis | 65778 | 25,7 % | 27,9 % | -7,7 % (43155) | -8,5 % (22623) | -8,0 % | ± 1,2 % | fällt durch |
| Auswärtssieg | 65777 | 30,2 % | 33,3 % | -11,4 % (43155) | -12,1 % (22622) | -11,7 % | ± 1,2 % | fällt durch |
| Over 1.5 | 63968 | 75,1 % | 79,1 % | -4,9 % (41466) | -5,2 % (22502) | -5,0 % | ± 0,4 % | fällt durch |
| Under 1.5 | 63978 | 24,9 % | 28,1 % | -11,5 % (41466) | -13,6 % (22512) | -12,2 % | ± 1,3 % | fällt durch |
| Over 2.5 | 65673 | 51,7 % | 54,9 % | -6,8 % (43047) | -4,7 % (22626) | -6,1 % | ± 0,7 % | fällt durch |
| Under 2.5 | 65673 | 48,3 % | 52,1 % | -7,0 % (43047) | -8,1 % (22626) | -7,4 % | ± 0,8 % | fällt durch |
| Over 3.5 | 64101 | 29,5 % | 33,6 % | -13,0 % (41597) | -12,3 % (22504) | -12,8 % | ± 1,1 % | fällt durch |
| Under 3.5 | 64104 | 70,5 % | 73,5 % | -3,8 % (41600) | -4,9 % (22504) | -4,2 % | ± 0,5 % | fällt durch |
| BTTS Ja | 64769 | 53,4 % | 56,7 % | -5,8 % (42231) | -5,2 % (22538) | -5,6 % | ± 0,7 % | fällt durch |
| BTTS Nein | 64769 | 46,6 % | 50,9 % | -8,0 % (42231) | -9,3 % (22538) | -8,5 % | ± 0,8 % | fällt durch |
| 1. Halbzeit Over 0.5 | 64311 | 70,5 % | 73,6 % | -3,7 % (41784) | -4,9 % (22527) | -4,1 % | ± 0,5 % | fällt durch |
| 1. Halbzeit Under 0.5 | 64311 | 29,5 % | 33,9 % | -13,5 % (41784) | -13,5 % (22527) | -13,5 % | ± 1,1 % | fällt durch |

Dieselben Wetten nach Höhe der Quote (alle Märkte zusammen):

| Quote | Wetten | Treffer | nötig | Ertrag Entwicklung (n) | Ertrag Prüfung (n) | Ertrag gesamt | Unsicherheit | Urteil |
|---|---|---|---|---|---|---|---|---|
| 1,00 bis unter 1,30 | 80381 | 78,9 % | 82,5 % | -3,8 % (48482) | -5,1 % (31899) | -4,3 % | ± 0,4 % | fällt durch |
| 1,30 bis unter 1,60 | 148891 | 67,2 % | 70,6 % | -4,5 % (98798) | -5,4 % (50093) | -4,8 % | ± 0,3 % | fällt durch |
| 1,60 bis unter 2,00 | 168374 | 52,6 % | 56,1 % | -6,4 % (113323) | -6,1 % (55051) | -6,3 % | ± 0,4 % | fällt durch |
| 2,00 bis unter 2,50 | 126092 | 42,3 % | 45,8 % | -7,4 % (81232) | -7,8 % (44860) | -7,6 % | ± 0,6 % | fällt durch |
| 2,50 bis unter 3,50 | 183553 | 30,2 % | 33,8 % | -10,6 % (119970) | -11,2 % (63583) | -10,8 % | ± 0,6 % | fällt durch |
| 3,50 bis unter 5,00 | 106859 | 22,4 % | 25,4 % | -12,1 % (70280) | -11,6 % (36579) | -12,0 % | ± 1,0 % | fällt durch |
| ab 5,00 | 28839 | 13,0 % | 15,9 % | -18,8 % (17633) | -21,0 % (11206) | -19,7 % | ± 2,6 % | fällt durch |

## 2. Die Regeln des Buchs

| Regel | Wetten | Treffer | nötig | Ertrag Entwicklung (n) | Ertrag Prüfung (n) | Ertrag gesamt | Unsicherheit | Urteil |
|---|---|---|---|---|---|---|---|---|
| **B1** #TOTP: Top-3-Team mit 2+ Toren in mind. 75 % der Spiele -> Sieg *(Kap. 5, #TOTP, Prompt 1)* | 1711 | 62,9 % | 65,7 % | -5,9 % (1099) | -5,9 % (612) | -5,9 % | ± 3,9 % | fällt durch |
| **B2** #TOTP: Top-3-Team gegen Team der unteren Tabellenhälfte -> Sieg *(Kap. 5, #TOTP, Prompt 3; Kap. 6, Akku-Prompt 3)* | 7796 | 60,9 % | 62,0 % | -0,7 % (5259) | -3,1 % (2537) | -1,5 % | ± 2,0 % | fällt durch |
| **B3** Over 2.5 in mind. 70 % der letzten 10 Spiele beider Teams -> Over 2.5 *(Kap. 6, Akku-Prompt 1)* | 2885 | 61,6 % | 64,4 % | -3,9 % (1789) | -5,4 % (1096) | -4,5 % | ± 2,9 % | fällt durch |
| **B4** Beide Teams trafen in mind. 80 % ihrer letzten 10 Spiele -> BTTS Ja *(Kap. 7, Serie A (Lesart: jedes Team für sich))* | 10826 | 57,4 % | 59,5 % | -3,2 % (7013) | -4,0 % (3813) | -3,5 % | ± 1,6 % | fällt durch |
| **B5** Beide Teams trafen in jedem ihrer letzten 5 Spiele -> BTTS Ja *(Kap. 5, BTTS, Prompt 3 (ohne „10+ Schüsse aufs Tor“, das kommt praktisch nie vor))* | 3094 | 58,2 % | 60,3 % | -2,6 % (1953) | -3,9 % (1141) | -3,1 % | ± 3,0 % | fällt durch |
| **B6** Heimfavorit mit Quote unter 1.80 -> Heimsieg *(Kap. 7, Ligue 1)* | 17660 | 64,5 % | 67,2 % | -3,9 % (11523) | -4,5 % (6137) | -4,1 % | ± 1,1 % | fällt durch |
| **B7** Remisquote zwischen 3.00 und 3.50 -> Remis *(Kap. 5, Draws, Prompt 1)* | 32332 | 28,4 % | 30,6 % | -6,5 % (21628) | -8,1 % (10704) | -7,0 % | ± 1,6 % | fällt durch |
| **B7b** wie B7, dazu ausgeglichene Quoten und zwei torarme Teams -> Remis *(Kap. 5, Draw Indicators (Lesart: Heim- und Gastquote höchstens 0.40 auseinander, beide Teams unter 2.5 Toren je Spiel))* | 859 | 28,2 % | 31,8 % | -10,7 % (634) | -13,0 % (225) | -11,3 % | ± 9,7 % | zu wenige Wetten |
| **B8** Tor in der 1. Halbzeit in mind. 70 % der Spiele beider Teams -> 1. Halbzeit Over 0.5 *(Kap. 7, Swiss Super League; Kap. 5, First-Half)* | 15106 | 73,0 % | 76,0 % | -3,5 % (9875) | -4,7 % (5231) | -3,9 % | ± 1,0 % | fällt durch |
| **B9** Under 2.5 in mind. 65 % der Spiele beider Teams -> Under 2.5 *(Kap. 5, Over/Under, Prompt 2 (Lesart: je Team statt je Liga))* | 1433 | 60,4 % | 64,8 % | -3,0 % (903) | -13,5 % (530) | -6,9 % | ± 4,0 % | fällt durch |
| **B10** Team mit deutlich mehr xG als Toren (letzte 10: mind. 3 Tore „zu wenig“), Gegner nicht -> Sieg dieses Teams *(Kap. 1, xG; Kap. 6, Value, Prompt 1 (Lesart: Schwelle 3 Tore; xG für alle 10 Spiele beider Teams vorhanden))* | 14098 | 32,7 % | 35,2 % | -7,4 % (8676) | -9,8 % (5422) | -8,3 % | ± 2,7 % | fällt durch |
| **B11** Gegner eines Teams, das höchstens 4,5 Tage zuvor im Europapokal spielte -> Sieg des ausgeruhten Teams *(Kap. 3, Prompt 3; Kap. 6; Kap. 7, Premier League (Lesart: 4,5 Tage))* | 3272 | 22,0 % | 25,2 % | -16,2 % (2059) | -22,1 % (1213) | -18,4 % | ± 6,6 % | fällt durch |
| **B11b** Team, das höchstens 4,5 Tage zuvor im Europapokal spielte -> Sieg dieses Teams *(Gegenprobe zu B11)* | 3272 | 55,2 % | 57,9 % | -8,5 % (2059) | -4,3 % (1213) | -6,9 % | ± 3,3 % | fällt durch |
| **B12** Favorit mit Quote über 2.00 -> Sieg des Favoriten *(Kap. 6, Value, Prompt 3)* | 30790 | 40,9 % | 43,8 % | -6,7 % (20131) | -5,9 % (10659) | -6,4 % | ± 1,3 % | fällt durch |

## 3. Das Modell gegen den Markt

Log-Verlust: je kleiner, desto besser trifft die Wahrscheinlichkeit. „Markt“ ist die Wahrscheinlichkeit aus den Quoten ohne Marge.

| Markt | Modell Entwicklung | Markt Entwicklung | Modell Prüfung | Markt Prüfung |
|---|---|---|---|---|
| 1X2 | 1,0135 | 1,0027 | 1,0201 | 1,0045 |
| Over/Under 2.5 | 0,6848 | 0,6770 | 0,6813 | 0,6725 |
| BTTS | 0,6888 | 0,6846 | 0,6840 | 0,6803 |

Trifft das Modell, was es sagt? (alle Saisons)


**Heimsieg**

| Modell sagt | Spiele | Modell im Schnitt | tatsächlich |
|---|---|---|---|
| 0–10 % | 140 | 8,2 % | 8,6 % |
| 10–20 % | 1493 | 16,1 % | 14,4 % |
| 20–30 % | 5535 | 25,9 % | 24,4 % |
| 30–40 % | 13325 | 35,5 % | 33,9 % |
| 40–50 % | 16821 | 44,9 % | 44,9 % |
| 50–60 % | 10723 | 54,4 % | 55,6 % |
| 60–70 % | 4382 | 64,1 % | 65,9 % |
| 70–80 % | 1392 | 74,2 % | 81,8 % |
| 80–90 % | 387 | 83,7 % | 86,8 % |

**Over 2.5**

| Modell sagt | Spiele | Modell im Schnitt | tatsächlich |
|---|---|---|---|
| 20–30 % | 363 | 27,7 % | 33,3 % |
| 30–40 % | 5761 | 36,6 % | 41,1 % |
| 40–50 % | 19780 | 45,5 % | 47,8 % |
| 50–60 % | 20124 | 54,5 % | 54,4 % |
| 60–70 % | 7179 | 63,7 % | 62,4 % |
| 70–80 % | 960 | 73,1 % | 71,1 % |

**BTTS Ja**

| Modell sagt | Spiele | Modell im Schnitt | tatsächlich |
|---|---|---|---|
| 30–40 % | 1870 | 37,6 % | 41,8 % |
| 40–50 % | 18456 | 46,2 % | 49,7 % |
| 50–60 % | 26978 | 54,5 % | 54,7 % |
| 60–70 % | 6675 | 63,1 % | 61,3 % |
| 70–80 % | 228 | 71,9 % | 64,5 % |

## 4. Wertwetten des Modells

Gewettet wird, wenn Modell-Wahrscheinlichkeit × Quote − 1 mindestens die Schwelle erreicht (beide Teams mit mindestens 6 Saisonspielen).

| Markt, Schwelle | Wetten | Treffer | nötig | Ertrag Entwicklung (n) | Ertrag Prüfung (n) | Ertrag gesamt | Unsicherheit | Urteil |
|---|---|---|---|---|---|---|---|---|
| Heimsieg, ab +0,0 % | 18635 | 34,9 % | 37,4 % | -5,9 % (11908) | -11,0 % (6727) | -7,7 % | ± 2,1 % | fällt durch |
| Heimsieg, ab +5,0 % | 13041 | 31,7 % | 34,5 % | -6,8 % (8177) | -12,3 % (4864) | -8,8 % | ± 2,7 % | fällt durch |
| Heimsieg, ab +10,0 % | 8992 | 29,5 % | 31,7 % | -4,3 % (5529) | -12,6 % (3463) | -7,5 % | ± 3,5 % | fällt durch |
| Heimsieg, ab +15,0 % | 6201 | 27,0 % | 29,0 % | -2,6 % (3804) | -15,4 % (2397) | -7,6 % | ± 4,6 % | fällt durch |
| Heimsieg, ab +20,0 % | 4341 | 24,2 % | 26,7 % | -4,2 % (2665) | -16,5 % (1676) | -8,9 % | ± 5,9 % | fällt durch |
| Remis, ab +0,0 % | 6461 | 20,1 % | 21,2 % | -6,1 % (4825) | -5,8 % (1636) | -6,0 % | ± 4,9 % | fällt durch |
| Remis, ab +5,0 % | 3900 | 18,6 % | 19,3 % | -6,2 % (2850) | -0,5 % (1050) | -4,7 % | ± 6,7 % | fällt durch |
| Remis, ab +10,0 % | 2481 | 17,6 % | 17,7 % | -0,6 % (1796) | -3,8 % (685) | -1,5 % | ± 9,0 % | fällt durch |
| Remis, ab +15,0 % | 1658 | 15,8 % | 16,4 % | -2,2 % (1191) | -8,3 % (467) | -3,9 % | ± 11,4 % | fällt durch |
| Remis, ab +20,0 % | 1143 | 15,7 % | 15,4 % | +5,2 % (823) | -5,7 % (320) | +2,1 % | ± 14,6 % | fällt durch |
| Auswärtssieg, ab +0,0 % | 20452 | 23,3 % | 26,0 % | -11,5 % (13759) | -14,0 % (6693) | -12,3 % | ± 2,5 % | fällt durch |
| Auswärtssieg, ab +5,0 % | 15578 | 21,5 % | 24,3 % | -12,7 % (10441) | -14,6 % (5137) | -13,3 % | ± 3,0 % | fällt durch |
| Auswärtssieg, ab +10,0 % | 11743 | 19,5 % | 22,5 % | -14,7 % (7825) | -16,6 % (3918) | -15,3 % | ± 3,6 % | fällt durch |
| Auswärtssieg, ab +15,0 % | 8791 | 18,0 % | 21,0 % | -15,4 % (5839) | -19,4 % (2952) | -16,7 % | ± 4,3 % | fällt durch |
| Auswärtssieg, ab +20,0 % | 6562 | 16,4 % | 19,5 % | -16,6 % (4315) | -20,4 % (2247) | -17,9 % | ± 5,2 % | fällt durch |
| Over 1.5, ab +0,0 % | 9913 | 70,7 % | 73,9 % | -4,5 % (6124) | -4,1 % (3789) | -4,4 % | ± 1,3 % | fällt durch |
| Over 1.5, ab +5,0 % | 3064 | 66,8 % | 69,1 % | -4,5 % (1734) | -1,5 % (1330) | -3,2 % | ± 2,6 % | fällt durch |
| Over 1.5, ab +10,0 % | 951 | 61,6 % | 63,0 % | -3,5 % (403) | -1,2 % (548) | -2,2 % | ± 5,3 % | fällt durch |
| Over 1.5, ab +15,0 % | 399 | 55,9 % | 56,0 % | +1,3 % (157) | -2,4 % (242) | -0,9 % | ± 9,6 % | zu wenige Wetten |
| Over 1.5, ab +20,0 % | 214 | 51,4 % | 48,6 % | +3,8 % (134) | +3,3 % (80) | +3,6 % | ± 15,1 % | zu wenige Wetten |
| Under 1.5, ab +0,0 % | 14618 | 22,3 % | 25,3 % | -12,5 % (11076) | -16,0 % (3542) | -13,4 % | ± 2,8 % | fällt durch |
| Under 1.5, ab +5,0 % | 10530 | 21,4 % | 24,7 % | -13,5 % (8067) | -18,3 % (2463) | -14,6 % | ± 3,3 % | fällt durch |
| Under 1.5, ab +10,0 % | 7316 | 20,7 % | 24,0 % | -13,2 % (5626) | -18,8 % (1690) | -14,5 % | ± 4,1 % | fällt durch |
| Under 1.5, ab +15,0 % | 5018 | 19,5 % | 23,2 % | -14,9 % (3920) | -24,8 % (1098) | -17,1 % | ± 5,0 % | fällt durch |
| Under 1.5, ab +20,0 % | 3349 | 18,8 % | 22,4 % | -14,4 % (2631) | -30,8 % (718) | -18,0 % | ± 6,3 % | fällt durch |
| Over 2.5, ab +0,0 % | 14170 | 48,2 % | 50,6 % | -6,3 % (7736) | -3,7 % (6434) | -5,1 % | ± 1,7 % | fällt durch |
| Over 2.5, ab +5,0 % | 8428 | 45,7 % | 48,6 % | -8,1 % (4427) | -4,5 % (4001) | -6,4 % | ± 2,3 % | fällt durch |
| Over 2.5, ab +10,0 % | 4705 | 44,5 % | 46,4 % | -9,0 % (2374) | +0,1 % (2331) | -4,5 % | ± 3,2 % | fällt durch |
| Over 2.5, ab +15,0 % | 2536 | 41,1 % | 44,3 % | -12,7 % (1190) | -2,7 % (1346) | -7,4 % | ± 4,5 % | fällt durch |
| Over 2.5, ab +20,0 % | 1424 | 39,5 % | 42,2 % | -14,7 % (597) | -1,3 % (827) | -7,0 % | ± 6,2 % | fällt durch |
| Under 2.5, ab +0,0 % | 18019 | 45,2 % | 48,5 % | -6,3 % (13425) | -10,1 % (4594) | -7,3 % | ± 1,6 % | fällt durch |
| Under 2.5, ab +5,0 % | 11353 | 43,5 % | 46,9 % | -6,3 % (8533) | -12,1 % (2820) | -7,7 % | ± 2,0 % | fällt durch |
| Under 2.5, ab +10,0 % | 6712 | 41,9 % | 45,1 % | -6,5 % (5062) | -11,5 % (1650) | -7,7 % | ± 2,8 % | fällt durch |
| Under 2.5, ab +15,0 % | 3734 | 40,3 % | 42,8 % | -4,8 % (2797) | -12,5 % (937) | -6,8 % | ± 3,9 % | fällt durch |
| Under 2.5, ab +20,0 % | 2065 | 38,0 % | 40,4 % | -5,6 % (1495) | -11,9 % (570) | -7,3 % | ± 5,5 % | fällt durch |
| Over 3.5, ab +0,0 % | 12656 | 26,2 % | 30,0 % | -14,4 % (6972) | -13,0 % (5684) | -13,8 % | ± 2,7 % | fällt durch |
| Over 3.5, ab +5,0 % | 8910 | 25,3 % | 29,1 % | -15,1 % (4831) | -13,4 % (4079) | -14,3 % | ± 3,3 % | fällt durch |
| Over 3.5, ab +10,0 % | 6147 | 24,2 % | 28,0 % | -16,3 % (3268) | -13,2 % (2879) | -14,8 % | ± 4,0 % | fällt durch |
| Over 3.5, ab +15,0 % | 4129 | 22,7 % | 26,9 % | -18,0 % (2109) | -14,6 % (2020) | -16,3 % | ± 5,0 % | fällt durch |
| Over 3.5, ab +20,0 % | 2722 | 21,7 % | 25,7 % | -17,6 % (1311) | -14,6 % (1411) | -16,1 % | ± 6,4 % | fällt durch |
| Under 3.5, ab +0,0 % | 16568 | 66,0 % | 68,7 % | -3,9 % (12691) | -4,9 % (3877) | -4,1 % | ± 1,1 % | fällt durch |
| Under 3.5, ab +5,0 % | 7942 | 62,9 % | 65,2 % | -3,4 % (6043) | -5,4 % (1899) | -3,9 % | ± 1,7 % | fällt durch |
| Under 3.5, ab +10,0 % | 3483 | 60,1 % | 61,3 % | -0,9 % (2604) | -6,4 % (879) | -2,3 % | ± 2,8 % | fällt durch |
| Under 3.5, ab +15,0 % | 1525 | 56,5 % | 57,4 % | +0,9 % (1107) | -10,9 % (418) | -2,3 % | ± 4,5 % | fällt durch |
| Under 3.5, ab +20,0 % | 691 | 54,4 % | 53,9 % | +2,1 % (494) | -6,3 % (197) | -0,3 % | ± 7,2 % | zu wenige Wetten |
| BTTS Ja, ab +0,0 % | 10309 | 51,4 % | 52,6 % | -2,9 % (6195) | -1,0 % (4114) | -2,1 % | ± 1,9 % | fällt durch |
| BTTS Ja, ab +5,0 % | 4558 | 49,0 % | 50,3 % | -3,6 % (2693) | -0,7 % (1865) | -2,4 % | ± 3,0 % | fällt durch |
| BTTS Ja, ab +10,0 % | 1927 | 47,3 % | 47,9 % | -2,2 % (1064) | +0,7 % (863) | -0,9 % | ± 4,9 % | fällt durch |
| BTTS Ja, ab +15,0 % | 845 | 45,1 % | 45,7 % | +1,3 % (420) | -3,0 % (425) | -0,8 % | ± 7,7 % | fällt durch |
| BTTS Ja, ab +20,0 % | 353 | 43,1 % | 43,4 % | +0,4 % (154) | +0,7 % (199) | +0,6 % | ± 12,6 % | zu wenige Wetten |
| BTTS Nein, ab +0,0 % | 14196 | 44,4 % | 47,9 % | -6,6 % (10545) | -9,9 % (3651) | -7,4 % | ± 1,8 % | fällt durch |
| BTTS Nein, ab +5,0 % | 7323 | 43,7 % | 46,6 % | -5,7 % (5535) | -8,0 % (1788) | -6,2 % | ± 2,5 % | fällt durch |
| BTTS Nein, ab +10,0 % | 3398 | 42,0 % | 45,2 % | -5,4 % (2618) | -12,8 % (780) | -7,1 % | ± 3,8 % | fällt durch |
| BTTS Nein, ab +15,0 % | 1425 | 41,3 % | 43,8 % | -4,6 % (1085) | -8,2 % (340) | -5,5 % | ± 6,1 % | fällt durch |
| BTTS Nein, ab +20,0 % | 541 | 40,9 % | 42,0 % | -4,1 % (415) | +3,2 % (126) | -2,4 % | ± 10,3 % | zu wenige Wetten |
| 1. Halbzeit Over 0.5, ab +0,0 % | 9733 | 67,3 % | 70,1 % | -3,6 % (6336) | -5,0 % (3397) | -4,1 % | ± 1,4 % | fällt durch |
| 1. Halbzeit Over 0.5, ab +5,0 % | 2199 | 63,8 % | 67,3 % | -5,1 % (1348) | -5,7 % (851) | -5,4 % | ± 3,1 % | fällt durch |
| 1. Halbzeit Over 0.5, ab +10,0 % | 357 | 63,0 % | 64,3 % | -1,0 % (179) | -3,1 % (178) | -2,1 % | ± 8,0 % | zu wenige Wetten |
| 1. Halbzeit Over 0.5, ab +15,0 % | 59 | 54,2 % | 61,9 % | -7,1 % (13) | -13,2 % (46) | -11,8 % | ± 21,4 % | zu wenige Wetten |
| 1. Halbzeit Over 0.5, ab +20,0 % | 4 | 50,0 % | 56,7 % | +60,0 % (1) | -39,3 % (3) | -14,5 % | ± 99,1 % | zu wenige Wetten |
| 1. Halbzeit Under 0.5, ab +0,0 % | 9422 | 26,6 % | 31,0 % | -13,6 % (6874) | -18,5 % (2548) | -14,9 % | ± 3,0 % | fällt durch |
| 1. Halbzeit Under 0.5, ab +5,0 % | 5316 | 25,9 % | 30,1 % | -14,2 % (3995) | -16,0 % (1321) | -14,6 % | ± 4,0 % | fällt durch |
| 1. Halbzeit Under 0.5, ab +10,0 % | 2679 | 25,2 % | 29,0 % | -14,0 % (2067) | -14,6 % (612) | -14,2 % | ± 5,8 % | fällt durch |
| 1. Halbzeit Under 0.5, ab +15,0 % | 1329 | 23,7 % | 27,8 % | -18,3 % (1015) | -6,2 % (314) | -15,4 % | ± 8,5 % | fällt durch |
| 1. Halbzeit Under 0.5, ab +20,0 % | 641 | 22,6 % | 26,4 % | -18,8 % (482) | -2,6 % (159) | -14,8 % | ± 12,8 % | zu wenige Wetten |

## 5. Buchregel und Modell zusammen

Nur die Spiele, in denen die Buchregel gilt **und** das Modell in derselben Wette Wert sieht („Combining Multiple Prompts“, Kap. 6).

| Regel | Wetten | Treffer | nötig | Ertrag Entwicklung (n) | Ertrag Prüfung (n) | Ertrag gesamt | Unsicherheit | Urteil |
|---|---|---|---|---|---|---|---|---|
| **B1** + Modell | 344 | 41,6 % | 49,5 % | -21,9 % (211) | -14,7 % (133) | -19,1 % | ± 11,4 % | zu wenige Wetten |
| **B2** + Modell | 1697 | 48,6 % | 48,7 % | +1,4 % (1100) | -0,5 % (597) | +0,8 % | ± 5,5 % | fällt durch |
| **B3** + Modell | 824 | 57,5 % | 60,1 % | -6,5 % (448) | -1,7 % (376) | -4,3 % | ± 5,8 % | fällt durch |
| **B4** + Modell | 2137 | 56,6 % | 55,4 % | +3,3 % (1263) | +0,4 % (874) | +2,1 % | ± 3,9 % | im Plus, aber nicht gesichert |
| **B5** + Modell | 591 | 57,0 % | 55,9 % | +3,3 % (348) | +0,4 % (243) | +2,1 % | ± 7,4 % | zu wenige Wetten |
| **B6** + Modell | 1338 | 59,6 % | 62,5 % | -3,8 % (863) | -6,3 % (475) | -4,7 % | ± 4,3 % | fällt durch |
| **B7** + Modell | 393 | 29,0 % | 29,8 % | -0,0 % (376) | -59,3 % (17) | -2,6 % | ± 15,4 % | zu wenige Wetten |
| **B7b** + Modell | 36 | 30,6 % | 30,1 % | +3,5 % (35) | -100,0 % (1) | +0,6 % | ± 51,3 % | zu wenige Wetten |
| **B8** + Modell | 3252 | 69,5 % | 72,4 % | -3,1 % (2144) | -6,2 % (1108) | -4,1 % | ± 2,2 % | fällt durch |
| **B9** + Modell | 542 | 54,2 % | 59,7 % | -3,5 % (388) | -23,7 % (154) | -9,2 % | ± 7,2 % | zu wenige Wetten |
| **B10** + Modell | 5136 | 24,8 % | 27,7 % | -8,9 % (3096) | -15,1 % (2040) | -11,4 % | ± 5,1 % | fällt durch |
| **B11** + Modell | 1175 | 18,4 % | 20,4 % | -9,5 % (765) | -22,8 % (410) | -14,1 % | ± 12,5 % | fällt durch |
| **B11b** + Modell | 587 | 37,3 % | 44,4 % | -14,9 % (352) | -17,2 % (235) | -15,8 % | ± 10,2 % | zu wenige Wetten |
| **B12** + Modell | 7863 | 40,7 % | 43,2 % | -4,0 % (5129) | -7,0 % (2734) | -5,1 % | ± 2,9 % | fällt durch |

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
| Glück (Tore mind. 3 über den xG) | 17358 | 2,02 | 1,44 | 1,59 |
| Pech (xG mind. 3 Tore über den Toren) | 21335 | 0,88 | 1,38 | 1,24 |
| dazwischen | 47135 | 1,33 | 1,34 | 1,34 |

## 8. Kombiwetten (Kap. 6, Prompts 51–70)

Dieselben Wetten (Regel B6) einmal einzeln, einmal zu Dreier-Kombis je Tag gebündelt:

- einzeln: 16047 Wetten, Ertrag -4,0 %
- als Dreier-Kombi: 5349 Wetten, Treffer 27,0 %, Ertrag -11,1 % (Unsicherheit ± 4,2 %)

## 9. Ligen (Kap. 7)

Anteile über alle Saisons ab 2022; „Ertrag“ = blind immer diesen Markt in dieser Liga gespielt.

| Liga | Spiele | Tore je Spiel | Over 2.5 | Ertrag Over 2.5 | BTTS | Ertrag BTTS Ja | Remis | Ertrag Remis | Tor 1. Halbzeit | Tor ab Minute 76 |
|---|---|---|---|---|---|---|---|---|---|---|
| Argentina Primera División | 2560 | 2,12 | 36 % | -13,0 % | 44 % | -5,9 % | 32 % | -1,8 % | 62 % | 41 % |
| Austria 2. Liga | 1062 | 2,90 | 56 % | -6,2 % | 54 % | -11,8 % | 22 % | -18,8 % | 72 % | 49 % |
| Austria Bundesliga | 870 | 2,80 | 54 % | -6,6 % | 55 % | -6,5 % | 26 % | -5,2 % | 72 % | 50 % |
| Belgium Pro League | 1385 | 2,85 | 55 % | -7,8 % | 54 % | -8,0 % | 25 % | -7,1 % | 73 % | 51 % |
| Bolivia LFPB | 1396 | 3,02 | 58 % | -7,9 % | 57 % | -6,1 % | 23 % | -13,0 % | 73 % | 54 % |
| Brazil Serie A | 1900 | 2,50 | 47 % | -1,5 % | 51 % | +0,8 % | 27 % | -9,2 % | 70 % | 47 % |
| Bulgaria First League | 1267 | 2,40 | 44 % | -12,5 % | 43 % | -13,2 % | 25 % | -11,9 % | 66 % | 43 % |
| Chile Primera División | 1199 | 2,70 | 52 % | -2,1 % | 53 % | -5,9 % | 23 % | -19,7 % | 70 % | 51 % |
| Denmark Superliga | 874 | 2,96 | 57 % | -3,7 % | 60 % | -1,1 % | 27 % | +0,3 % | 73 % | 51 % |
| Ecuador Primera Categoría Serie A | 1343 | 2,48 | 45 % | -10,4 % | 50 % | -7,0 % | 27 % | -5,6 % | 68 % | 46 % |
| England Championship | 2464 | 2,57 | 49 % | -6,2 % | 53 % | -5,4 % | 26 % | -6,4 % | 70 % | 44 % |
| England EFL League One | 2432 | 2,60 | 50 % | -6,8 % | 51 % | -8,8 % | 25 % | -11,6 % | 70 % | 46 % |
| England Premier League | 1660 | 2,94 | 57 % | -5,1 % | 56 % | -4,3 % | 25 % | -2,6 % | 74 % | 51 % |
| France Ligue 1 | 1415 | 2,84 | 54 % | -4,8 % | 55 % | -3,7 % | 24 % | -9,3 % | 72 % | 49 % |
| France Ligue 2 | 1502 | 2,51 | 47 % | -4,4 % | 49 % | -8,1 % | 27 % | -10,8 % | 66 % | 45 % |
| Germany 2. Bundesliga | 1350 | 2,99 | 59 % | -4,4 % | 58 % | -8,9 % | 25 % | -7,2 % | 73 % | 50 % |
| Germany 3. Liga | 1680 | 2,98 | 58 % | -4,4 % | 60 % | -4,7 % | 24 % | -12,5 % | 75 % | 50 % |
| Germany Bundesliga | 1332 | 3,21 | 62 % | -2,2 % | 60 % | -3,8 % | 25 % | +2,8 % | 77 % | 54 % |
| Greece Super League | 1041 | 2,60 | 49 % | -3,4 % | 48 % | -4,2 % | 26 % | -6,0 % | 70 % | 47 % |
| Italy Serie A | 1661 | 2,59 | 48 % | -6,8 % | 50 % | -5,5 % | 27 % | -2,5 % | 69 % | 45 % |
| Italy Serie B | 1715 | 2,48 | 46 % | -4,5 % | 53 % | +0,7 % | 32 % | +3,1 % | 69 % | 46 % |
| Japan J1 League | 1549 | 2,56 | 48 % | -5,7 % | 51 % | -7,7 % | 27 % | -7,1 % | 64 % | 48 % |
| Mexico Liga MX | 1524 | 2,84 | 54 % | -4,3 % | 57 % | -2,4 % | 26 % | -7,2 % | 71 % | 50 % |
| Netherlands Eerste Divisie | 1698 | 3,13 | 61 % | -5,3 % | 59 % | -9,0 % | 22 % | -13,8 % | 78 % | 53 % |
| Netherlands Eredivisie | 1373 | 3,18 | 61 % | -4,2 % | 58 % | -4,2 % | 25 % | +6,7 % | 75 % | 55 % |
| Norway Eliteserien | 1192 | 3,16 | 62 % | -2,5 % | 58 % | -7,3 % | 21 % | -19,3 % | 75 % | 52 % |
| Paraguay Division Intermedia | 1200 | 2,48 | 44 % | -9,6 % | 50 % | -3,5 % | 28 % | -8,7 % | 65 % | 44 % |
| Paraguay Division Profesional | 1320 | 2,44 | 45 % | -9,0 % | 50 % | -1,8 % | 28 % | -5,8 % | 64 % | 47 % |
| Poland 1. Liga | 1389 | 2,74 | 53 % | -3,6 % | 56 % | -3,5 % | 27 % | -5,0 % | 72 % | 48 % |
| Poland Ekstraklasa | 1375 | 2,69 | 50 % | -8,6 % | 55 % | -4,7 % | 27 % | -7,4 % | 72 % | 48 % |
| Portugal Liga NOS | 1340 | 2,66 | 52 % | -2,8 % | 48 % | -6,6 % | 24 % | -13,7 % | 69 % | 49 % |
| Portugal LigaPro | 1340 | 2,51 | 47 % | -6,1 % | 52 % | -4,0 % | 28 % | -10,3 % | 69 % | 47 % |
| Republic of Ireland First Division | 888 | 2,84 | 54 % | -4,5 % | 54 % | -5,5 % | 25 % | -7,0 % | 72 % | 48 % |
| Republic of Ireland Premier Division | 901 | 2,52 | 48 % | -6,6 % | 51 % | -1,5 % | 28 % | -1,2 % | 69 % | 46 % |
| Saudi Arabia Professional League | 1282 | 2,93 | 56 % | -7,1 % | 55 % | -5,3 % | 22 % | -10,9 % | 73 % | 54 % |
| Scotland Premiership | 1013 | 2,89 | 57 % | +0,1 % | 52 % | -6,0 % | 23 % | -15,1 % | 76 % | 50 % |
| Serbia SuperLiga | 1309 | 2,69 | 51 % | -7,6 % | 50 % | -7,7 % | 24 % | -11,9 % | 70 % | 47 % |
| Spain La Liga | 1671 | 2,66 | 49 % | -5,8 % | 53 % | -0,3 % | 25 % | -11,1 % | 68 % | 48 % |
| Spain Segunda División | 2056 | 2,38 | 43 % | -7,4 % | 49 % | -4,3 % | 29 % | -7,9 % | 64 % | 46 % |
| Sweden Allsvenskan | 1200 | 2,80 | 53 % | -7,4 % | 52 % | -11,1 % | 23 % | -15,8 % | 70 % | 49 % |
| Switzerland Super League | 960 | 3,07 | 59 % | -6,5 % | 63 % | -2,8 % | 27 % | -0,5 % | 75 % | 53 % |
| Turkey 1. Lig | 1594 | 2,68 | 50 % | -11,9 % | 48 % | -11,7 % | 25 % | -11,8 % | 69 % | 50 % |
| Turkey Süper Lig | 1496 | 2,87 | 56 % | -6,2 % | 54 % | -5,8 % | 24 % | -7,8 % | 73 % | 52 % |
| USA MLS | 2607 | 3,02 | 60 % | -2,6 % | 60 % | -3,7 % | 26 % | -4,1 % | 74 % | 51 % |
| USA USL Championship | 2083 | 2,75 | 52 % | -9,4 % | 53 % | -9,2 % | 25 % | -12,8 % | 71 % | 48 % |
