# System D · Prüfung: Erkennt das System „sichere“ Wetten? · 30.11.2026

Anlass: Frage des Nutzers vom 30.11.2026, ob das System die Tipps auswählen kann, bei denen es „sich sicher ist“. Werkzeug:
`werkzeuge/d_test.py --cache <Ordner> --nur-sicher` (Lauf 30.11.2026, 10:02 Uhr). Daten wie `pruefung-weg-a-2026-11-30.md`
(100.494 abgeschlossene Spiele im Cache; A = 2020/21–2024/25, B = 2025/26–2026/27). Geprüft sind die nach Weg A gezeigten
Wetten. Nachtrag 30.11.2026, 10:58 Uhr: Der Nutzer wählte die Stufe „trifft oft“ als einzige gezeigte Auswahl (Version 2.4);
Punkt 6 und der letzte Block der Ausgabe zeigen die Stufe so, wie sie eingebaut ist.

## Lesart (Claude)

1. **Kein Merkmal erkennt Wetten, die gewinnen.** In keiner der rund 35 geprüften Gruppen liegt der Ertrag im Plus, in keiner
   liegt die Trefferquote in A und B klar über dem, was die Quote sagt. „Sicher“ im Sinn von Gewinn gibt es nicht.
2. **„Sicher“ im Sinn von „trifft oft“ gibt es** – das sind die Wetten mit kleiner Quote: bis 1,25 trafen 78–85 %, über 1,80 nur
   41–43 %. Der Ertrag je Einsatz wird dadurch nicht besser (bis 1,15: −5,8 % | −8,2 %).
3. **Zwei Zahlen der Regeln gehen mit mehr Treffern einher, ohne mehr zu kosten:**
   - Regel 5 (1X Favorit) mit xG-Abstand ab 1,0: Treffer rund 80 %, Quote rund 1,20, Ertrag −3,7 % | −4,2 % (Abstand 1,0–1,5);
     die Lücke zum Markt ist dort in A und B positiv (+2,2 und +2,4), in B aber innerhalb der Schwankung.
   - Regel 3 mit Combined ab 90 %: Treffer 74–76 %, Quote rund 1,30, Ertrag −3,3 % | −3,9 %.
   - Beide zusammen („trifft oft“): 3.679 und 1.667 Wetten, Treffer 77,8 % | 78,5 %, mittlere Quote 1,25 | 1,22, Ertrag
     −3,5 % | −4,7 % – etwas weniger Minus als Weg A im Ganzen (−5,3 % | −6,9 %), aber weiter Minus.
4. **Was nicht taugt:** großer „Vorteil laut Regel“ (kein Unterschied), mehrere Regeln im selben Spiel (Ertrag in B gleich),
   mehr Spiele am Spielort (kein klares Bild). Die Gruppe „Regel 3 und Regel 1 sagt Unter 2,5“ (−2,4 % | −2,5 %) ist bei so
   vielen geprüften Gruppen eher Zufall und hat keinen Grund in den Regeln.
5. **Vorsicht:** Bei 35 Gruppen fallen immer einige zufällig besser aus. Ein Vorschlag daraus muss sich im Tippbuch erst zeigen.

6. **Die Stufe „trifft oft“, wie in Version 2.4 eingebaut** (je Spiel: Regel 3 mit Combined ab 90 %, sonst Regel 5 als
   1X-Favorit mit xG-Abstand ab 1,0 – auch wenn Weg A dort eine andere Wette zeigen würde): 4.690 | 2.090 Wetten, Treffer
   78,7 % | 78,4 %, mittlere Quote 1,24 | 1,22, Ertrag −3,2 % | −5,2 %. Je Spielzeit zwischen −0,8 % und −7,9 %; keine im Plus,
   die laufende (2026/27) mit −7,9 % die schwächste. An Tagen mit einer Wette ging sie an 82 % | 78 % der Tage auf, an Tagen
   mit 4 bis 6 Wetten gingen nur an 29 % | 25 % der Tage alle auf.

## Ausgabe des Werkzeugs (Lauf 30.11.2026, 10:58 Uhr)

### 11 · Gibt es ein Merkmal, an dem das System „sichere“ Wetten erkennt?
Nur die nach Weg A gezeigten Wetten (eine je Spiel). „Sicher“ im Sinn von Gewinn hieße: Lücke deutlich über 0 und Ertrag nicht im Minus – in A und in B.
- Quote der gezeigten Wette
- **Quote über 1 bis 1.15**
  - A: 913 Wetten · Treffer 84.8 % · Markt 83.5 % · Lücke +1.3 (±2.5) · mittlere Quote 1.11 · Ertrag -5.8 % (±2.6)
  - B: 524 Wetten · Treffer 82.6 % · Markt 83.5 % · Lücke -0.9 (±3.2) · mittlere Quote 1.11 · Ertrag -8.2 % (±3.7)
- **Quote über 1.15 bis 1.25**
  - A: 3625 Wetten · Treffer 79.6 % · Markt 77.8 % · Lücke +1.8 (±1.4) * · mittlere Quote 1.21 · Ertrag -3.6 % (±1.6)
  - B: 1803 Wetten · Treffer 78.4 % · Markt 77.9 % · Lücke +0.6 (±2.0) · mittlere Quote 1.21 · Ertrag -5.1 % (±2.3)
- **Quote über 1.25 bis 1.35**
  - A: 8942 Wetten · Treffer 72.8 % · Markt 72.9 % · Lücke -0.1 (±0.9) · mittlere Quote 1.31 · Ertrag -4.8 % (±1.2)
  - B: 2659 Wetten · Treffer 70.8 % · Markt 72.3 % · Lücke -1.5 (±1.7) · mittlere Quote 1.31 · Ertrag -7.4 % (±2.3)
- **Quote über 1.35 bis 1.5**
  - A: 14235 Wetten · Treffer 67.8 % · Markt 67.2 % · Lücke +0.7 (±0.8) · mittlere Quote 1.42 · Ertrag -3.8 % (±1.1)
  - B: 3177 Wetten · Treffer 66.7 % · Markt 66.9 % · Lücke -0.2 (±1.7) · mittlere Quote 1.42 · Ertrag -5.6 % (±2.4)
- **Quote über 1.5 bis 1.8**
  - A: 7240 Wetten · Treffer 57.5 % · Markt 57.6 % · Lücke -0.1 (±1.2) · mittlere Quote 1.64 · Ertrag -5.9 % (±1.9)
  - B: 1793 Wetten · Treffer 56.2 % · Markt 57.7 % · Lücke -1.5 (±2.3) · mittlere Quote 1.64 · Ertrag -8.0 % (±3.8)
- **Quote über 1.8 bis 99**
  - A: 10739 Wetten · Treffer 43.0 % · Markt 42.9 % · Lücke +0.1 (±0.9) · mittlere Quote 2.20 · Ertrag -8.0 % (±2.1)
  - B: 3210 Wetten · Treffer 41.3 % · Markt 41.2 % · Lücke +0.2 (±1.7) · mittlere Quote 2.32 · Ertrag -8.1 % (±4.0)
- Regel 3 gezeigt: Combined %
- **Combined 0–70 %**
  - A: 1173 Wetten · Treffer 63.2 % · Markt 62.1 % · Lücke +1.1 (±2.8) · mittlere Quote 1.54 · Ertrag -3.2 % (±4.3)
  - B: 276 Wetten · Treffer 55.8 % · Markt 61.1 % · Lücke -5.3 (±5.9) · mittlere Quote 1.57 · Ertrag -12.9 % (±9.4)
- **Combined 70–80 %**
  - A: 9084 Wetten · Treffer 68.4 % · Markt 67.9 % · Lücke +0.5 (±1.0) · mittlere Quote 1.42 · Ertrag -3.4 % (±1.4)
  - B: 1945 Wetten · Treffer 68.2 % · Markt 67.9 % · Lücke +0.3 (±2.1) · mittlere Quote 1.41 · Ertrag -4.0 % (±3.0)
- **Combined 80–90 %**
  - A: 7059 Wetten · Treffer 71.4 % · Markt 71.6 % · Lücke -0.2 (±1.1) · mittlere Quote 1.35 · Ertrag -3.9 % (±1.5)
  - B: 1958 Wetten · Treffer 71.3 % · Markt 72.6 % · Lücke -1.3 (±2.0) · mittlere Quote 1.33 · Ertrag -5.7 % (±2.7)
- **Combined 90–100 %**
  - A: 1710 Wetten · Treffer 73.6 % · Markt 73.3 % · Lücke +0.3 (±2.1) · mittlere Quote 1.32 · Ertrag -3.3 % (±2.8)
  - B: 709 Wetten · Treffer 76.0 % · Markt 76.2 % · Lücke -0.2 (±3.2) · mittlere Quote 1.27 · Ertrag -3.9 % (±4.1)
- Regel 3 gezeigt: Vorteil laut Regel
- **Vorteil 0–5 Punkte**
  - A: 8199 Wetten · Treffer 69.7 % · Markt 69.7 % · Lücke -0.0 (±1.0) · mittlere Quote 1.38 · Ertrag -3.9 % (±1.4)
  - B: 2151 Wetten · Treffer 70.0 % · Markt 71.2 % · Lücke -1.2 (±1.9) · mittlere Quote 1.35 · Ertrag -5.7 % (±2.7)
- **Vorteil 5–10 Punkte**
  - A: 6022 Wetten · Treffer 70.1 % · Markt 69.5 % · Lücke +0.7 (±1.2) · mittlere Quote 1.39 · Ertrag -3.0 % (±1.6)
  - B: 1471 Wetten · Treffer 70.4 % · Markt 70.8 % · Lücke -0.4 (±2.4) · mittlere Quote 1.36 · Ertrag -4.9 % (±3.3)
- **Vorteil 10–20 Punkte**
  - A: 4265 Wetten · Treffer 69.4 % · Markt 68.9 % · Lücke +0.5 (±1.4) · mittlere Quote 1.40 · Ertrag -3.3 % (±2.0)
  - B: 1121 Wetten · Treffer 69.2 % · Markt 69.7 % · Lücke -0.5 (±2.7) · mittlere Quote 1.39 · Ertrag -4.8 % (±3.8)
- **Vorteil 20–100 Punkte**
  - A: 540 Wetten · Treffer 66.1 % · Markt 67.9 % · Lücke -1.8 (±4.0) · mittlere Quote 1.42 · Ertrag -6.6 % (±5.8)
  - B: 145 Wetten · Treffer 67.6 % · Markt 66.9 % · Lücke +0.7 (±7.8) · mittlere Quote 1.44 · Ertrag -3.1 % (±11.2)
- Regel 5 (1X Favorit) gezeigt: xG-Abstand
- **xG-Abstand 0–0.5**
  - A: 2739 Wetten · Treffer 68.3 % · Markt 68.1 % · Lücke +0.1 (±1.8) · mittlere Quote 1.36 · Ertrag -7.1 % (±2.4)
  - B: 843 Wetten · Treffer 66.4 % · Markt 68.0 % · Lücke -1.6 (±3.2) · mittlere Quote 1.35 · Ertrag -10.3 % (±4.4)
- **xG-Abstand 0.5–1**
  - A: 4739 Wetten · Treffer 74.2 % · Markt 73.0 % · Lücke +1.2 (±1.3) · mittlere Quote 1.28 · Ertrag -5.3 % (±1.6)
  - B: 1561 Wetten · Treffer 72.5 % · Markt 72.8 % · Lücke -0.4 (±2.2) · mittlere Quote 1.27 · Ertrag -8.1 % (±2.9)
- **xG-Abstand 1–1.5**
  - A: 1697 Wetten · Treffer 80.7 % · Markt 78.5 % · Lücke +2.2 (±2.0) * · mittlere Quote 1.20 · Ertrag -3.7 % (±2.3)
  - B: 765 Wetten · Treffer 80.4 % · Markt 78.0 % · Lücke +2.4 (±3.0) · mittlere Quote 1.20 · Ertrag -4.2 % (±3.5)
- **xG-Abstand 1.5–9**
  - A: 272 Wetten · Treffer 86.0 % · Markt 83.6 % · Lücke +2.5 (±4.4) · mittlere Quote 1.13 · Ertrag -3.6 % (±4.8)
  - B: 193 Wetten · Treffer 80.3 % · Markt 83.2 % · Lücke -2.9 (±5.3) · mittlere Quote 1.13 · Ertrag -10.1 % (±6.5)
- Zahl der Regeln, die im Spiel eine Wette anzeigen
- **1 Regel(n)**
  - A: 19675 Wetten · Treffer 54.8 % · Markt 54.7 % · Lücke +0.1 (±0.7) · mittlere Quote 1.81 · Ertrag -6.9 % (±1.3)
  - B: 5584 Wetten · Treffer 54.4 % · Markt 54.6 % · Lücke -0.1 (±1.3) · mittlere Quote 1.86 · Ertrag -7.6 % (±2.5)
- **2 Regel(n)**
  - A: 19321 Wetten · Treffer 68.4 % · Markt 67.7 % · Lücke +0.7 (±0.7) * · mittlere Quote 1.43 · Ertrag -4.4 % (±1.0)
  - B: 5596 Wetten · Treffer 68.0 % · Markt 68.3 % · Lücke -0.3 (±1.2) · mittlere Quote 1.43 · Ertrag -6.4 % (±1.8)
- **3 Regel(n)**
  - A: 6713 Wetten · Treffer 68.8 % · Markt 68.4 % · Lücke +0.4 (±1.1) · mittlere Quote 1.41 · Ertrag -3.4 % (±1.6)
  - B: 1989 Wetten · Treffer 67.4 % · Markt 69.2 % · Lücke -1.8 (±2.1) · mittlere Quote 1.39 · Ertrag -6.7 % (±2.9)
- Spiele am Spielort (das Team mit weniger Spielen)
- **0 bis unter 5 Spiele**
  - A: 476 Wetten · Treffer 67.0 % · Markt 68.9 % · Lücke -1.9 (±4.1) · mittlere Quote 1.38 · Ertrag -10.2 % (±6.0)
  - B: 205 Wetten · Treffer 69.8 % · Markt 69.7 % · Lücke +0.1 (±6.3) · mittlere Quote 1.34 · Ertrag -7.3 % (±8.8)
- **5 bis unter 8 Spiele**
  - A: 11074 Wetten · Treffer 63.0 % · Markt 62.8 % · Lücke +0.2 (±0.9) · mittlere Quote 1.58 · Ertrag -5.4 % (±1.5)
  - B: 3954 Wetten · Treffer 62.6 % · Markt 63.6 % · Lücke -1.0 (±1.5) · mittlere Quote 1.58 · Ertrag -7.4 % (±2.4)
- **8 bis unter 12 Spiele**
  - A: 14299 Wetten · Treffer 63.5 % · Markt 62.6 % · Lücke +0.9 (±0.8) * · mittlere Quote 1.58 · Ertrag -4.0 % (±1.3)
  - B: 3948 Wetten · Treffer 63.1 % · Markt 62.9 % · Lücke +0.2 (±1.5) · mittlere Quote 1.59 · Ertrag -5.9 % (±2.5)
- **12 bis unter 99 Spiele**
  - A: 19860 Wetten · Treffer 61.7 % · Markt 61.5 % · Lücke +0.2 (±0.7) · mittlere Quote 1.62 · Ertrag -6.2 % (±1.1)
  - B: 5062 Wetten · Treffer 60.8 % · Markt 61.4 % · Lücke -0.6 (±1.3) · mittlere Quote 1.65 · Ertrag -7.4 % (±2.3)
- Kombinationen
- **Regel 3 gezeigt, Combined ≥ 80 % und Vorteil ≥ 5 Punkte und ≥ 8 Spiele am Spielort**
  - A: 4689 Wetten · Treffer 71.0 % · Markt 71.1 % · Lücke -0.1 (±1.3) · mittlere Quote 1.36 · Ertrag -3.8 % (±1.8)
  - B: 1107 Wetten · Treffer 72.9 % · Markt 72.2 % · Lücke +0.7 (±2.7) · mittlere Quote 1.34 · Ertrag -3.3 % (±3.6)
- **Regel 3 gezeigt und Regel 1 sagt Über 2,5 und Regel 5 zeigt an**
  - A: 4689 Wetten · Treffer 68.4 % · Markt 68.5 % · Lücke -0.1 (±1.4) · mittlere Quote 1.41 · Ertrag -4.1 % (±1.9)
  - B: 1452 Wetten · Treffer 65.8 % · Markt 68.8 % · Lücke -3.1 (±2.4) * · mittlere Quote 1.40 · Ertrag -8.4 % (±3.5)
- **Regel 3 gezeigt und Regel 1 sagt Über 2,5**
  - A: 9662 Wetten · Treffer 69.7 % · Markt 69.4 % · Lücke +0.3 (±0.9) · mittlere Quote 1.39 · Ertrag -3.5 % (±1.3)
  - B: 2628 Wetten · Treffer 68.2 % · Markt 69.9 % · Lücke -1.6 (±1.8) · mittlere Quote 1.38 · Ertrag -6.4 % (±2.5)
- **Regel 3 gezeigt und Regel 1 sagt Unter 2,5**
  - A: 4594 Wetten · Treffer 70.6 % · Markt 69.4 % · Lücke +1.2 (±1.4) · mittlere Quote 1.39 · Ertrag -2.4 % (±1.9)
  - B: 1099 Wetten · Treffer 72.7 % · Markt 71.7 % · Lücke +1.0 (±2.7) · mittlere Quote 1.35 · Ertrag -2.5 % (±3.6)
- **Regel 5 (1X Favorit) gezeigt, xG-Abstand ≥ 1,0 und ≥ 8 Spiele am Spielort**
  - A: 1298 Wetten · Treffer 82.0 % · Markt 79.5 % · Lücke +2.5 (±2.2) * · mittlere Quote 1.18 · Ertrag -3.6 % (±2.5)
  - B: 613 Wetten · Treffer 80.8 % · Markt 79.3 % · Lücke +1.5 (±3.2) · mittlere Quote 1.18 · Ertrag -5.2 % (±3.8)
- **Quote höchstens 1,20 (Markt rund 80 % und mehr)**
  - A: 2267 Wetten · Treffer 83.1 % · Markt 81.1 % · Lücke +2.0 (±1.6) * · mittlere Quote 1.15 · Ertrag -4.5 % (±1.8)
  - B: 1244 Wetten · Treffer 80.5 % · Markt 81.3 % · Lücke -0.7 (±2.2) · mittlere Quote 1.15 · Ertrag -7.4 % (±2.6)
- **Regel 1 oder 3 gezeigt, Vorteil ≥ 10 Punkte und Quote höchstens 1,35**
  - A: 1493 Wetten · Treffer 75.1 % · Markt 74.2 % · Lücke +0.9 (±2.3) · mittlere Quote 1.30 · Ertrag -2.2 % (±2.9)
  - B: 521 Wetten · Treffer 74.7 % · Markt 75.0 % · Lücke -0.4 (±3.8) · mittlere Quote 1.29 · Ertrag -4.1 % (±4.9)
- **Vorschlag „trifft oft“: Regel 3 mit Combined ≥ 90 % ODER Regel 5 (1X Favorit) mit xG-Abstand ≥ 1,0**
  - A: 3679 Wetten · Treffer 77.8 % · Markt 76.5 % · Lücke +1.3 (±1.4) · mittlere Quote 1.25 · Ertrag -3.5 % (±1.7)
  - B: 1667 Wetten · Treffer 78.5 % · Markt 77.8 % · Lücke +0.7 (±2.0) · mittlere Quote 1.22 · Ertrag -4.7 % (±2.5)
- **Stufe „trifft oft“, wie seit Version 2.4 eingebaut** (je Spiel: Regel 3 mit Combined ≥ 90 %, sonst Regel 5 als 1X-Favorit mit xG-Abstand ≥ 1,0 – auch wenn Weg A in dem Spiel eine andere Wette zeigen würde)
  - A: 4690 Wetten · Treffer 78.7 % · Markt 77.0 % · Lücke +1.8 (±1.2) * · mittlere Quote 1.24 · Ertrag -3.2 % (±1.5) · das sind 10 % der Spiele mit Wette
  - A, davon Regel 3: 1710 Wetten · Treffer 73.6 % · Markt 73.3 % · Lücke +0.3 (±2.1) · mittlere Quote 1.32 · Ertrag -3.3 % (±2.8)
  - A, davon Regel 5: 2980 Wetten · Treffer 81.7 % · Markt 79.1 % · Lücke +2.7 (±1.5) * · mittlere Quote 1.19 · Ertrag -3.1 % (±1.7)
  - A, Spielzeit 2020/21: 662 Wetten · Treffer 76.1 % · Markt 76.1 % · Lücke +0.0 (±3.3) · mittlere Quote 1.26 · Ertrag -4.7 % (±4.2)
  - A, Spielzeit 2021/22: 966 Wetten · Treffer 77.4 % · Markt 77.0 % · Lücke +0.5 (±2.7) · mittlere Quote 1.24 · Ertrag -4.9 % (±3.4)
  - A, Spielzeit 2022/23: 1183 Wetten · Treffer 79.5 % · Markt 77.4 % · Lücke +2.1 (±2.4) · mittlere Quote 1.22 · Ertrag -3.3 % (±2.9)
  - A, Spielzeit 2023/24: 905 Wetten · Treffer 80.3 % · Markt 76.7 % · Lücke +3.6 (±2.8) * · mittlere Quote 1.24 · Ertrag -0.8 % (±3.3)
  - A, Spielzeit 2024/25: 974 Wetten · Treffer 79.4 % · Markt 77.2 % · Lücke +2.1 (±2.7) · mittlere Quote 1.24 · Ertrag -2.6 % (±3.2)
  - B: 2090 Wetten · Treffer 78.4 % · Markt 78.0 % · Lücke +0.5 (±1.8) · mittlere Quote 1.22 · Ertrag -5.2 % (±2.2) · das sind 16 % der Spiele mit Wette
  - B, davon Regel 3: 709 Wetten · Treffer 76.0 % · Markt 76.2 % · Lücke -0.2 (±3.2) · mittlere Quote 1.27 · Ertrag -3.9 % (±4.1)
  - B, davon Regel 5: 1381 Wetten · Treffer 79.7 % · Markt 78.8 % · Lücke +0.8 (±2.2) · mittlere Quote 1.19 · Ertrag -5.8 % (±2.6)
  - B, Spielzeit 2025/26: 1317 Wetten · Treffer 79.5 % · Markt 77.7 % · Lücke +1.8 (±2.3) · mittlere Quote 1.22 · Ertrag -3.5 % (±2.7)
  - B, Spielzeit 2026/27: 773 Wetten · Treffer 76.6 % · Markt 78.3 % · Lücke -1.7 (±2.9) · mittlere Quote 1.21 · Ertrag -7.9 % (±3.7)
- **Stufe „trifft oft“: wie oft geht an einem Tag alles auf?** (alle Wetten eines Kalendertags zusammen betrachtet)
  - A, Tage mit 1 Wetten: 369 Tage · alle getroffen an 82 % der Tage · Tage im Plus 81 %
  - A, Tage mit 2–3 Wetten: 380 Tage · alle getroffen an 58 % der Tage · Tage im Plus 58 %
  - A, Tage mit 4–6 Wetten: 243 Tage · alle getroffen an 29 % der Tage · Tage im Plus 40 %
  - A, Tage mit 7–… Wetten: 203 Tage · alle getroffen an 10 % der Tage · Tage im Plus 46 %
  - B, Tage mit 1 Wetten: 126 Tage · alle getroffen an 78 % der Tage · Tage im Plus 78 %
  - B, Tage mit 2–3 Wetten: 114 Tage · alle getroffen an 68 % der Tage · Tage im Plus 68 %
  - B, Tage mit 4–6 Wetten: 79 Tage · alle getroffen an 25 % der Tage · Tage im Plus 37 %
  - B, Tage mit 7–… Wetten: 100 Tage · alle getroffen an 3 % der Tage · Tage im Plus 32 %
