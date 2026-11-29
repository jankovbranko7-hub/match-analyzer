# Markttest · drei vermutete Schwächen des Marktes (29.11.2026)

Auftrag des Nutzers vom 29.11.2026 („ja starte den Test“), nach einer Recherche, was Profis und Studien für eine gute
Spielanalyse nennen. Geprüft wurde an alten Spielen, **bevor** irgendetwas davon Regel wird. Forschung zu System C – **keine
Regel, kein System geändert**; der Sports-Mole-Check bleibt unberührt (dort weiter keine Quoten).

**Daten:** FootyStats `league-matches`, zwölf Ligen, Spielzeiten 2021/22 bis 2026/27 (bis 29.11.2026): 23.382 abgeschlossene
Spiele mit Quoten für Sieg/Remis/Sieg. Zeitraum A = 2021/22–2024/25 (17.550 Spiele), Zeitraum B = 2025/26–2026/27 (5.832 Spiele,
zum Nachprüfen). **Festgelegt vor dem Blick auf die Ergebnisse:** alle Grenzen (Serien 3/5 bzw. 6/9 Spiele; Glück = Tordifferenz
minus xG-Differenz je Spiel über die letzten 10 Ligaspiele der Saison, Fünftel-Grenzen nur aus Zeitraum A).
**Kennzahlen:** „Markt“ = Wahrscheinlichkeit aus den Quoten ohne Marge (Potenz-Umrechnung wie in System C); „Lücke“ = Treffer
minus Markt in Prozentpunkten (± 2 Standardfehler; * = größer als 2 Standardfehler); „Ertrag“ = Gewinn/Verlust je Einsatz zu
den FootyStats-Quoten (± 2 Standardfehler). Ein Befund zählt nur, wenn er in A **und** B in dieselbe Richtung zeigt.
Aufruf: `python3 -I werkzeuge/c_markttest.py --cache <Ordner>`.

## Lesart (Claude)

1. **Abschlussglück bringt nichts.** Teams mit viel Pech (Tore deutlich unter xG) gewinnen danach nicht öfter, als der Markt
   sagt (Lücke +1,0 in A, −0,9 in B); Teams mit viel Glück nicht seltener (−0,9 / +0,2). Der Markt hat das im Preis.
2. **Siegesserien sind nicht zu kurz quotiert.** Team mit 3+ Siegen in Folge: Lücke +0,5 / −1,5, Ertrag −6,0 % / −7,7 % – wie
   blind. Gegen das Serien-Team zu wetten ist schlechter (−16,8 % / −8,9 %). Die Aussage aus der Recherche bestätigt sich in
   diesen Daten nicht.
3. **Das Gegenteil zeigt sich schwach: Teams in Niederlagenserien werden überschätzt.** Team mit 3+ Niederlagen in Folge
   gewinnt seltener, als der Markt sagt – Lücke −2,6* in A und −4,4* in B (der einzige Befund, der in beiden Zeiträumen über
   der Schwankungsbreite liegt); Ertrag −17,6 % / −26,5 %. Auf den Gegner zu wetten bringt trotzdem keinen Gewinn (−3,0 % /
   −4,3 %); bei 5+ Niederlagen in Folge liegt der Gegner bei +1,0 % (±10,6) / +7,4 % (±20,1) – 441 und 122 Wetten, **innerhalb
   der Schwankung, kein Nachweis**. Lange ungeschlagene Teams (9+) liegen bei −0,1 % / −0,8 % – etwa null, ebenfalls nicht
   gesichert. „Serie gegen Chancen“ (Serie ohne passendes xG) bringt nichts (−6,4 % / −23,3 %).
4. **Heim gegen Auswärts ist kein eigener Vorteil.** Blind: Heimsieg −7,0 % / −7,7 %, Remis −7,3 % / −5,0 %, Auswärtssieg
   −11,6 % / −12,4 %. Der Unterschied kommt von den Außenseitern: je höher die Quote, desto größer der Verlust (Quote über 5:
   −19 % bis −32 %); bei Quoten unter 1,5 liegen Heim- und Auswärtssieg gleich nahe an null (−1,7 % / −1,9 % und −0,9 % /
   +1,4 %). Das bestätigt die Prüfung vom 28.11.: nur klare Favoriten sind annähernd fair bepreist.
5. **Keine der drei Schwächen ist ein nachgewiesener Vorteil.** Was bleibt: (a) Außenseiter und Teams in Niederlagenserien
   meiden; (b) zwei Beobachtungs-Kandidaten ohne Nachweis – Gegner eines Teams mit 5+ Niederlagen in Folge, Team mit 9+ Spielen
   ungeschlagen. (c) Nicht prüfbar mit diesen Daten: der beste Preis mehrerer Anbieter (in einer Studie rund 5 Punkte Ertrag)
   und Kadertiefe/Gewicht der Ausfälle.

**Grenzen:** Rund 40 Zellen in zwei Zeiträumen – einzelne Sterne entstehen auch durch Zufall. Die Quoten sind die von FootyStats
gespeicherten (Zeitpunkt nicht bekannt), nicht der beste Preis. Serien und Glück zählen nur Ligaspiele der laufenden Saison.

## Vollständige Ausgabe

```
Spiele mit 1X2-Quoten: 23382 (A 17550, B 5832)

================ 2 · HEIM / REMIS / AUSWÄRTS (blind) ================

Blind Heimsieg
  A 2021/22–2024/25: 17550 Wetten · Treffer 44.0 % · Markt 44.2 % · Lücke -0.3 (±0.7) · Ertrag -7.0 % (±1.9)
  B 2025/26–2026/27: 5832 Wetten · Treffer 43.7 % · Markt 44.1 % · Lücke -0.4 (±1.2) · Ertrag -7.7 % (±3.1)

Blind Remis
  A 2021/22–2024/25: 17550 Wetten · Treffer 25.0 % · Markt 24.5 % · Lücke +0.5 (±0.6) · Ertrag -7.3 % (±2.5)
  B 2025/26–2026/27: 5832 Wetten · Treffer 25.4 % · Markt 24.3 % · Lücke +1.1 (±1.1) · Ertrag -5.0 % (±4.4)

Blind Auswärtssieg
  A 2021/22–2024/25: 17550 Wetten · Treffer 31.0 % · Markt 31.3 % · Lücke -0.3 (±0.7) · Ertrag -11.6 % (±2.4)
  B 2025/26–2026/27: 5832 Wetten · Treffer 30.8 % · Markt 31.5 % · Lücke -0.7 (±1.1) · Ertrag -12.4 % (±4.0)

Heimsieg, Quote 1.0–1.5
  A 2021/22–2024/25: 2239 Wetten · Treffer 76.0 % · Markt 75.4 % · Lücke +0.6 (±1.8) · Ertrag -1.7 % (±2.4)
  B 2025/26–2026/27: 743 Wetten · Treffer 75.2 % · Markt 74.9 % · Lücke +0.3 (±3.1) · Ertrag -1.9 % (±4.2)

Auswärtssieg, Quote 1.0–1.5
  A 2021/22–2024/25: 716 Wetten · Treffer 74.3 % · Markt 72.9 % · Lücke +1.4 (±3.3) · Ertrag -0.9 % (±4.4)
  B 2025/26–2026/27: 218 Wetten · Treffer 75.7 % · Markt 72.8 % · Lücke +2.9 (±6.0) · Ertrag +1.4 % (±7.9)

Heimsieg, Quote 1.5–2.0
  A 2021/22–2024/25: 4358 Wetten · Treffer 55.8 % · Markt 55.4 % · Lücke +0.4 (±1.5) · Ertrag -3.3 % (±2.6)
  B 2025/26–2026/27: 1458 Wetten · Treffer 54.0 % · Markt 55.3 % · Lücke -1.2 (±2.6) · Ertrag -6.2 % (±4.6)

Auswärtssieg, Quote 1.5–2.0
  A 2021/22–2024/25: 1722 Wetten · Treffer 56.3 % · Markt 55.1 % · Lücke +1.2 (±2.4) · Ertrag -1.6 % (±4.2)
  B 2025/26–2026/27: 579 Wetten · Treffer 54.6 % · Markt 55.7 % · Lücke -1.1 (±4.1) · Ertrag -5.9 % (±7.2)

Heimsieg, Quote 2.0–3.0
  A 2021/22–2024/25: 6981 Wetten · Treffer 39.6 % · Markt 39.9 % · Lücke -0.3 (±1.2) · Ertrag -6.6 % (±2.8)
  B 2025/26–2026/27: 2301 Wetten · Treffer 40.5 % · Markt 39.7 % · Lücke +0.8 (±2.0) · Ertrag -4.0 % (±4.9)

Auswärtssieg, Quote 2.0–3.0
  A 2021/22–2024/25: 5444 Wetten · Treffer 39.3 % · Markt 38.0 % · Lücke +1.2 (±1.3) · Ertrag -3.1 % (±3.3)
  B 2025/26–2026/27: 1894 Wetten · Treffer 37.7 % · Markt 38.2 % · Lücke -0.5 (±2.2) · Ertrag -7.5 % (±5.5)

Heimsieg, Quote 3.0–5.0
  A 2021/22–2024/25: 2833 Wetten · Treffer 24.2 % · Markt 25.6 % · Lücke -1.5 (±1.6) · Ertrag -13.2 % (±5.8)
  B 2025/26–2026/27: 949 Wetten · Treffer 24.1 % · Markt 25.9 % · Lücke -1.8 (±2.8) · Ertrag -14.0 % (±10.0)

Auswärtssieg, Quote 3.0–5.0
  A 2021/22–2024/25: 6163 Wetten · Treffer 22.8 % · Markt 25.0 % · Lücke -2.2 (±1.1) * · Ertrag -16.7 % (±3.9)
  B 2025/26–2026/27: 2047 Wetten · Treffer 23.7 % · Markt 24.7 % · Lücke -1.0 (±1.9) · Ertrag -12.2 % (±7.0)

Heimsieg, Quote 5.0–99
  A 2021/22–2024/25: 1139 Wetten · Treffer 11.8 % · Markt 12.7 % · Lücke -0.9 (±2.0) · Ertrag -19.2 % (±13.7)
  B 2025/26–2026/27: 381 Wetten · Treffer 10.8 % · Markt 13.1 % · Lücke -2.3 (±3.4) · Ertrag -31.6 % (±20.9)

Auswärtssieg, Quote 5.0–99
  A 2021/22–2024/25: 3505 Wetten · Treffer 11.3 % · Markt 11.7 % · Lücke -0.4 (±1.1) · Ertrag -22.8 % (±7.8)
  B 2025/26–2026/27: 1094 Wetten · Treffer 10.8 % · Markt 11.8 % · Lücke -1.0 (±1.9) · Ertrag -27.1 % (±13.5)

================ 1 · SERIEN (Liga, laufende Saison, vor dem Spiel) ================

Siegesserie ≥ 3: auf das Serien-Team
  A 2021/22–2024/25: 2322 Wetten · Treffer 52.3 % · Markt 51.8 % · Lücke +0.5 (±1.9) · Ertrag -6.0 % (±4.3)
  B 2025/26–2026/27: 697 Wetten · Treffer 49.9 % · Markt 51.4 % · Lücke -1.5 (±3.5) · Ertrag -7.7 % (±8.6)

Siegesserie ≥ 3: auf den Gegner
  A 2021/22–2024/25: 2322 Wetten · Treffer 24.6 % · Markt 26.2 % · Lücke -1.5 (±1.7) · Ertrag -16.8 % (±7.9)
  B 2025/26–2026/27: 697 Wetten · Treffer 27.1 % · Markt 26.6 % · Lücke +0.5 (±3.1) · Ertrag -8.9 % (±14.9)

Siegesserie ≥ 5: auf das Serien-Team
  A 2021/22–2024/25: 660 Wetten · Treffer 61.2 % · Markt 60.3 % · Lücke +0.9 (±3.5) · Ertrag -3.0 % (±7.0)
  B 2025/26–2026/27: 169 Wetten · Treffer 59.2 % · Markt 57.8 % · Lücke +1.4 (±7.0) · Ertrag -5.3 % (±13.6)

Siegesserie ≥ 5: auf den Gegner
  A 2021/22–2024/25: 660 Wetten · Treffer 16.7 % · Markt 19.9 % · Lücke -3.2 (±2.9) * · Ertrag -26.9 % (±16.1)
  B 2025/26–2026/27: 169 Wetten · Treffer 24.3 % · Markt 22.1 % · Lücke +2.2 (±5.9) · Ertrag -16.2 % (±28.6)

Niederlagenserie ≥ 3: auf das Serien-Team
  A 2021/22–2024/25: 2146 Wetten · Treffer 27.4 % · Markt 30.0 % · Lücke -2.6 (±1.9) * · Ertrag -17.6 % (±6.8)
  B 2025/26–2026/27: 622 Wetten · Treffer 24.6 % · Markt 29.0 % · Lücke -4.4 (±3.5) * · Ertrag -26.5 % (±11.8)

Niederlagenserie ≥ 3: auf den Gegner
  A 2021/22–2024/25: 2146 Wetten · Treffer 45.9 % · Markt 45.2 % · Lücke +0.7 (±2.0) · Ertrag -3.0 % (±5.2)
  B 2025/26–2026/27: 622 Wetten · Treffer 46.6 % · Markt 46.5 % · Lücke +0.1 (±3.8) · Ertrag -4.3 % (±9.2)

Niederlagenserie ≥ 5: auf das Serien-Team
  A 2021/22–2024/25: 441 Wetten · Treffer 21.8 % · Markt 27.0 % · Lücke -5.2 (±4.0) * · Ertrag -30.3 % (±14.9)
  B 2025/26–2026/27: 122 Wetten · Treffer 17.2 % · Markt 24.6 % · Lücke -7.4 (±7.5) · Ertrag -40.1 % (±28.0)

Niederlagenserie ≥ 5: auf den Gegner
  A 2021/22–2024/25: 441 Wetten · Treffer 51.5 % · Markt 48.6 % · Lücke +2.8 (±4.5) · Ertrag +1.0 % (±10.6)
  B 2025/26–2026/27: 122 Wetten · Treffer 55.7 % · Markt 52.3 % · Lücke +3.4 (±8.4) · Ertrag +7.4 % (±20.1)

ungeschlagen ≥ 6: auf das Serien-Team
  A 2021/22–2024/25: 3031 Wetten · Treffer 54.0 % · Markt 52.1 % · Lücke +1.9 (±1.7) * · Ertrag -2.7 % (±3.8)
  B 2025/26–2026/27: 837 Wetten · Treffer 50.3 % · Markt 52.9 % · Lücke -2.6 (±3.2) · Ertrag -10.8 % (±7.1)

ungeschlagen ≥ 6: auf den Gegner
  A 2021/22–2024/25: 3031 Wetten · Treffer 22.9 % · Markt 25.6 % · Lücke -2.7 (±1.5) * · Ertrag -22.8 % (±6.5)
  B 2025/26–2026/27: 837 Wetten · Treffer 25.1 % · Markt 25.3 % · Lücke -0.2 (±2.8) · Ertrag -13.0 % (±13.0)

ungeschlagen ≥ 9: auf das Serien-Team
  A 2021/22–2024/25: 1375 Wetten · Treffer 59.7 % · Markt 57.2 % · Lücke +2.5 (±2.5) * · Ertrag -0.1 % (±5.2)
  B 2025/26–2026/27: 329 Wetten · Treffer 60.8 % · Markt 59.6 % · Lücke +1.2 (±5.0) · Ertrag -0.8 % (±10.2)

ungeschlagen ≥ 9: auf den Gegner
  A 2021/22–2024/25: 1375 Wetten · Treffer 17.5 % · Markt 21.6 % · Lücke -4.1 (±2.1) * · Ertrag -33.4 % (±9.7)
  B 2025/26–2026/27: 329 Wetten · Treffer 17.0 % · Markt 20.0 % · Lücke -2.9 (±4.2) · Ertrag -22.9 % (±22.8)

sieglos ≥ 6: auf das Serien-Team
  A 2021/22–2024/25: 2734 Wetten · Treffer 28.3 % · Markt 28.6 % · Lücke -0.3 (±1.7) · Ertrag -11.5 % (±6.3)
  B 2025/26–2026/27: 894 Wetten · Treffer 26.7 % · Markt 28.5 % · Lücke -1.8 (±2.9) · Ertrag -19.0 % (±10.3)

sieglos ≥ 6: auf den Gegner
  A 2021/22–2024/25: 2734 Wetten · Treffer 46.7 % · Markt 46.5 % · Lücke +0.2 (±1.8) · Ertrag -5.5 % (±4.3)
  B 2025/26–2026/27: 894 Wetten · Treffer 46.5 % · Markt 47.0 % · Lücke -0.4 (±3.1) · Ertrag -7.3 % (±7.4)

sieglos ≥ 9: auf das Serien-Team
  A 2021/22–2024/25: 939 Wetten · Treffer 25.2 % · Markt 26.1 % · Lücke -0.9 (±2.7) · Ertrag -15.7 % (±11.0)
  B 2025/26–2026/27: 309 Wetten · Treffer 20.7 % · Markt 24.3 % · Lücke -3.6 (±4.7) · Ertrag -32.8 % (±16.3)

sieglos ≥ 9: auf den Gegner
  A 2021/22–2024/25: 939 Wetten · Treffer 49.9 % · Markt 49.5 % · Lücke +0.5 (±3.1) · Ertrag -4.2 % (±6.9)
  B 2025/26–2026/27: 309 Wetten · Treffer 55.0 % · Markt 52.2 % · Lücke +2.9 (±5.3) · Ertrag +3.4 % (±12.1)

Serie gegen Chancen (Siegesserie ≥3 ohne xG-Plus → Gegner; Niederlagenserie ≥3 ohne xG-Minus → Team)
  A 2021/22–2024/25: 678 Wetten · Treffer 34.2 % · Markt 35.5 % · Lücke -1.3 (±3.5) · Ertrag -6.4 % (±12.1)
  B 2025/26–2026/27: 247 Wetten · Treffer 31.2 % · Markt 36.1 % · Lücke -4.9 (±5.8) · Ertrag -23.3 % (±16.4)

================ 3 · ABSCHLUSSGLÜCK (letzte 10 Ligaspiele der Saison, mind. 8 mit xG) ================
Grenzen aus Zeitraum A: unteres Fünftel ≤ -0.48, oberes Fünftel ≥ +0.48 (Tordifferenz minus xG-Differenz je Spiel)

Pech-Team (unteres Fünftel): auf das Team
  A 2021/22–2024/25: 5547 Wetten · Treffer 31.8 % · Markt 30.9 % · Lücke +1.0 (±1.2) · Ertrag -7.4 % (±4.3)
  B 2025/26–2026/27: 1583 Wetten · Treffer 31.1 % · Markt 32.0 % · Lücke -0.9 (±2.2) · Ertrag -14.1 % (±7.6)

Pech-Team: auf den Gegner
  A 2021/22–2024/25: 5547 Wetten · Treffer 43.7 % · Markt 44.4 % · Lücke -0.8 (±1.2) · Ertrag -7.3 % (±3.2)
  B 2025/26–2026/27: 1583 Wetten · Treffer 43.8 % · Markt 43.2 % · Lücke +0.6 (±2.3) · Ertrag -5.1 % (±6.1)

Glück-Team (oberes Fünftel): auf das Team
  A 2021/22–2024/25: 5554 Wetten · Treffer 45.3 % · Markt 46.2 % · Lücke -0.9 (±1.2) · Ertrag -8.9 % (±3.2)
  B 2025/26–2026/27: 1499 Wetten · Treffer 46.0 % · Markt 45.9 % · Lücke +0.2 (±2.4) · Ertrag -5.6 % (±6.3)

Glück-Team: auf den Gegner
  A 2021/22–2024/25: 5554 Wetten · Treffer 30.4 % · Markt 30.4 % · Lücke +0.0 (±1.1) · Ertrag -10.1 % (±4.6)
  B 2025/26–2026/27: 1499 Wetten · Treffer 31.4 % · Markt 30.9 % · Lücke +0.4 (±2.2) · Ertrag -7.5 % (±8.8)

Pech-Team gegen Glück-Team: auf das Pech-Team
  A 2021/22–2024/25: 1092 Wetten · Treffer 24.5 % · Markt 23.8 % · Lücke +0.7 (±2.4) · Ertrag -14.9 % (±10.7)
  B 2025/26–2026/27: 290 Wetten · Treffer 25.9 % · Markt 25.1 % · Lücke +0.7 (±4.8) · Ertrag -6.6 % (±23.6)

(* = Lücke größer als 2 Standardfehler; ein Befund zählt nur, wenn er in A und B in dieselbe Richtung zeigt)
```
