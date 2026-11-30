# System D · Prüfung der Auswahl „eine Wette je Spiel“ (Weg A) · 30.11.2026

Anlass: Wunsch des Nutzers vom 30.11.2026 („Ich möchte nicht je Paarung 3 Wetten abgeben“ – „Ja, Weg A“). Werkzeug:
`werkzeuge/d_test.py --cache <Ordner> --nur-auswahl` (Lauf 30.11.2026, 09:55 Uhr). Daten: dieselben Ligen und Spielzeiten wie die
Prüfung vom 29.11.2026, Stand 30.11.2026 (342 Spielzeiten, 100.494 abgeschlossene Spiele im Cache). Zeitraum A = 2020/21–2024/25,
B = 2025/26–2026/27. Kennzahlen wie in `pruefung-2026-11-29.md`.

## Lesart (Claude)

1. **Die Auswahl macht die Wetten nicht besser.** Ertrag je Einsatz: alle Wetten −5,7 % | −6,9 %, Weg A −5,3 % | −6,9 %. Der
   Unterschied in A (0,4 Punkte) liegt innerhalb der Schwankung, in B gibt es keinen.
2. **Sie senkt die Zahl der Wetten um rund 42 %** (A 78.456 → 45.709, B 22.743 → 13.169). Bei gleichem Minus je Einsatz sinkt
   damit der erwartete Verlust in Einheiten im selben Maß. Das ist der Nutzen von Weg A.
3. **Die Rangfolge hält ungefähr:** gezeigte Wetten nach Rang – Regel 3 −3,6 % | −5,1 % · Regel 5 Favorit −5,5 % | −7,8 % ·
   Regel 1 −6,9 % | −8,3 % · Regel 5 Außenseiter −11,0 % | −6,3 % (nur 368 Wetten in B). In B liegt Regel 5 Favorit kaum vor
   Regel 1; ein Grund, die Rangfolge zu ändern, ist das nicht.
4. **Andere Auswahlwege sind nicht besser:** niedrigste Quote je Spiel −5,5 % | −6,8 %, höchste Quote −6,6 % | −7,2 %.
5. **Kein Gewinnversprechen:** Auch mit Auswahl liegt das System im Rückblick im Minus.

## Ausgabe des Werkzeugs

### 10 · Eine Wette je Spiel (Weg A, Version 2.3): bringt die Auswahl etwas?
Je Spiel alle Wetten nach den Regeln 1, 3 und 5; Weg A zeigt davon nur die erste der Rangfolge Regel 3 → Regel 5 (1X Favorit) → Regel 1 → Regel 5 (1X Außenseiter).
- A 2020/21–2024/25: Spiele mit mindestens einer Wette 45709 · Wetten zusammen 78456 · Spiele mit 2 Wetten 19321 · mit 3 Wetten 6713
- B 2025/26–2026/27: Spiele mit mindestens einer Wette 13169 · Wetten zusammen 22743 · Spiele mit 2 Wetten 5596 · mit 3 Wetten 1989
- **alle Wetten nach den drei Regeln (wie bis Version 2.2 gezeigt)**
  - A 2020/21–2024/25: 78456 Wetten · Treffer 59.8 % · Markt 59.3 % · Lücke +0.5 (±0.3) * · mittlere Quote 1.66 · Ertrag -5.7 % (±0.6)
  - B 2025/26–2026/27: 22743 Wetten · Treffer 59.2 % · Markt 59.4 % · Lücke -0.2 (±0.6) · mittlere Quote 1.68 · Ertrag -6.9 % (±1.1)
- **Weg A – eine Wette je Spiel nach Rangfolge**
  - A 2020/21–2024/25: 45709 Wetten · Treffer 62.6 % · Markt 62.2 % · Lücke +0.4 (±0.4) · mittlere Quote 1.59 · Ertrag -5.3 % (±0.7)
  - B 2025/26–2026/27: 13169 Wetten · Treffer 62.2 % · Markt 62.6 % · Lücke -0.5 (±0.8) · mittlere Quote 1.61 · Ertrag -6.9 % (±1.4)
- **zum Vergleich: die bei Weg A NICHT gezeigten Wetten**
  - A 2020/21–2024/25: 32747 Wetten · Treffer 56.0 % · Markt 55.3 % · Lücke +0.6 (±0.5) * · mittlere Quote 1.75 · Ertrag -6.1 % (±1.0)
  - B 2025/26–2026/27: 9574 Wetten · Treffer 55.2 % · Markt 54.9 % · Lücke +0.2 (±1.0) · mittlere Quote 1.79 · Ertrag -6.8 % (±1.8)
- **Weg A, gezeigte Wette ist Rang 1 (Regel 3)**
  - A 2020/21–2024/25: 19026 Wetten · Treffer 69.7 % · Markt 69.4 % · Lücke +0.3 (±0.7) · mittlere Quote 1.39 · Ertrag -3.6 % (±0.9)
  - B 2025/26–2026/27: 4888 Wetten · Treffer 69.9 % · Markt 70.6 % · Lücke -0.7 (±1.3) · mittlere Quote 1.37 · Ertrag -5.1 % (±1.8)
- **Weg A, gezeigte Wette ist Rang 2 (Regel 5, 1X ist Favorit)**
  - A 2020/21–2024/25: 9447 Wetten · Treffer 74.0 % · Markt 72.9 % · Lücke +1.1 (±0.9) * · mittlere Quote 1.29 · Ertrag -5.5 % (±1.2)
  - B 2025/26–2026/27: 3362 Wetten · Treffer 73.2 % · Markt 73.4 % · Lücke -0.2 (±1.5) · mittlere Quote 1.27 · Ertrag -7.8 % (±1.9)
- **Weg A, gezeigte Wette ist Rang 3 (Regel 1)**
  - A 2020/21–2024/25: 15977 Wetten · Treffer 48.1 % · Markt 47.8 % · Lücke +0.2 (±0.8) · mittlere Quote 2.02 · Ertrag -6.9 % (±1.6)
  - B 2025/26–2026/27: 4551 Wetten · Treffer 46.0 % · Markt 46.6 % · Lücke -0.6 (±1.4) · mittlere Quote 2.11 · Ertrag -8.3 % (±3.1)
- **Weg A, gezeigte Wette ist Rang 4 (Regel 5, 1X ist Außenseiter)**
  - A 2020/21–2024/25: 1259 Wetten · Treffer 55.0 % · Markt 56.7 % · Lücke -1.7 (±2.8) · mittlere Quote 1.63 · Ertrag -11.0 % (±4.6)
  - B 2025/26–2026/27: 368 Wetten · Treffer 58.4 % · Markt 56.7 % · Lücke +1.7 (±5.1) · mittlere Quote 1.62 · Ertrag -6.3 % (±8.4)
- **zum Vergleich Weg B – je Spiel die Wette mit der niedrigsten Quote**
  - A 2020/21–2024/25: 45709 Wetten · Treffer 64.1 % · Markt 63.5 % · Lücke +0.6 (±0.4) * · mittlere Quote 1.55 · Ertrag -5.5 % (±0.7)
  - B 2025/26–2026/27: 13169 Wetten · Treffer 64.0 % · Markt 64.1 % · Lücke -0.0 (±0.8) · mittlere Quote 1.56 · Ertrag -6.8 % (±1.3)
- **zum Vergleich Weg C – je Spiel die Wette mit der höchsten Quote**
  - A 2020/21–2024/25: 45709 Wetten · Treffer 52.6 % · Markt 52.4 % · Lücke +0.1 (±0.5) · mittlere Quote 1.86 · Ertrag -6.6 % (±0.9)
  - B 2025/26–2026/27: 13169 Wetten · Treffer 51.6 % · Markt 51.8 % · Lücke -0.2 (±0.8) · mittlere Quote 1.91 · Ertrag -7.2 % (±1.7)
- **nur Spiele mit 2 oder 3 Wetten: Weg A**
  - A 2020/21–2024/25: 26034 Wetten · Treffer 68.5 % · Markt 67.9 % · Lücke +0.6 (±0.6) * · mittlere Quote 1.43 · Ertrag -4.2 % (±0.8)
  - B 2025/26–2026/27: 7585 Wetten · Treffer 67.8 % · Markt 68.6 % · Lücke -0.7 (±1.0) · mittlere Quote 1.42 · Ertrag -6.5 % (±1.5)
- **nur Spiele mit 2 oder 3 Wetten: die nicht gezeigten**
  - A 2020/21–2024/25: 32747 Wetten · Treffer 56.0 % · Markt 55.3 % · Lücke +0.6 (±0.5) * · mittlere Quote 1.75 · Ertrag -6.1 % (±1.0)
  - B 2025/26–2026/27: 9574 Wetten · Treffer 55.2 % · Markt 54.9 % · Lücke +0.2 (±1.0) · mittlere Quote 1.79 · Ertrag -6.8 % (±1.8)
