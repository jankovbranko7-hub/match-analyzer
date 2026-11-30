# Vier FootyStats-PDFs und die Tor-Sätze T1–T3 an alten Spielen · 30.11.2026

Auftrag des Nutzers vom 30.11.2026 (im Sports-Mole-Check, nach Version 1.7.2): vier PDFs ansehen – „Match Search – Finding
Value“, „Betting on BTTS“, „Over/Under 2.5 System“, „Match Feed – Understanding PPG, Form and Various Stats“ – und etwas finden,
das das System „definitiv“ verbessert. **Keine Regel geändert** – über jede Änderung entscheidet der Nutzer.

Werkzeug: `werkzeuge/b_torsaetze.py` (Lauf 30.11.2026, 21:29 `date`; zweiter Lauf als Gegenprobe: gleich). Daten: FootyStats
`league-matches`, 46 Vereinsligen, 2020/21 bis 30.11.2026 (Cache im Format von `e_daten.py`, Branch `system-e`): 63.291 Ligaspiele
mit mindestens 5 Spielen je Team am Spielort (mit xG und Schüssen aufs Tor). Drei Zeiträume: A1 2020/21–2022/23 · A2
2023/24–2024/25 · B 2025/26–2026/27. Quoten nur in dieser Prüfung, nicht für die Tippwahl.

## Lesart (Claude)

1. **Die vier PDFs sind schon geprüft – keine ihrer Regeln schlägt die Quote.**
   - „Over/Under 2.5 System“ (Mittel aus „Heimteam daheim über 2,5 %“ und „Gast auswärts über 2,5 %“ gegen die Quote): Prüfung
     System D vom 29.11. (Branch `system-d`, 94.077 Spiele) – Nachbau MLS 2021 −7,8 % statt der genannten +50,5 %; alle Ligen
     −6,5 % und −7,2 %, wie blindes Spielen. Die Zahlen des PDFs passen nicht zu seinen eigenen Beispielen (77 % Treffer bei
     mittlerer Gewinnquote 2,04). Im Sports-Mole-Check sind solche Tor-Profile seit 1.6 ohnehin kein Grund mehr.
   - „Match Search“, „Betting on BTTS“, „Match Feed“: Prüfung System E vom 30.11. (Branch `system-e`, 94.930 Spiele) – starkes
     Heimteam mit Quote ab 1,80: −5,4 % | −6,4 %; BTTS-Rang ab 65 % mit Quote ab 1,60: −3,9 % | −4,4 %; AVG Goals ab 3,50:
     −6,6 % | −12,2 %. Die Zahl der Seite weiß nichts, was die Quote nicht weiß.
   - Hier nachgeprüft (Abschnitt 5): Der Satz des BTTS-PDFs „Gegentore zählen mehr als Tore“ – beide kassieren am Spielort
     ≥ 1,50 je Spiel → „Ja“: **−7,1 %** (7.901 Wetten), schlechter als blindes Spielen (−5,3 %). BTTS-Rang ≥ 65 % → „Ja“: −4,5 %.
2. **Was sich für den Sports-Mole-Check belegen lässt: „Beide treffen – Nein“ ist der teurere der beiden Märkte.**
   - Blind in allen Spielen (Abschnitt 1): „Ja“ −5,5 % | −5,1 % | −5,1 % · „Nein“ −8,2 % | −9,0 % | −9,7 %. Zusammen −5,3 %
     (±0,7) gegen −8,7 % (±0,8) – 3,4 Punkte Abstand, in jedem der drei Zeiträume, weit über der Zufallsgrenze. „Ja“ trifft etwas
     öfter, als die Quote sagt (Lücke +0,6), „Nein“ etwas seltener (−0,6).
   - Wenn die Tor-Sätze des Systems den Markt tragen (Abschnitt 2): **„Ja“ bei T3 „trifft“ −3,2 %** (±2,4; 5.192 Wetten; Lücke
     +1,6, über der Zufallsgrenze; je Zeitraum −4,1 % | −1,0 % | −4,6 %) – der beste der vier Tor-Märkte. **„Nein“ bei T3 „trifft
     nicht“ −6,2 %** (±2,8; 4.503 Wetten; Lücke +0,3; −7,7 % | −4,0 % | −6,3 %) – der schlechteste. Über 2,5 −5,7 %, Unter 2,5 −4,1 %.
   - Je Spielzeit (Abschnitt 6) lag „Ja“ in 5 von 7 vor „Nein“, einmal gleich, einmal dahinter.
   - Der Abstand zwischen den beiden *ausgewählten* Gruppen (3,0 Punkte) liegt für sich knapp unter der Zufallsgrenze (±3,7);
     gesichert ist der Abstand der beiden Märkte insgesamt, und die Sätze drehen ihn nicht um.
   - Die Sätze selbst tragen ein wenig: T3 „trifft“ hebt die Lücke von „Ja“ von +0,6 auf +1,6; T3 „trifft nicht“ hebt die von
     „Nein“ von −0,6 auf +0,3. Die Gegenproben fallen entsprechend schlecht aus („Nein“, wenn T3 „trifft“ lautet: −11,4 %).
3. **Folge für Version 1.7.2.** Die Regel von heute („Beide treffen – Ja“ nur beobachten, „Nein“ weiter spielen) nimmt den
   günstigeren der beiden Märkte aus dem Spiel und lässt den teureren drin. In dieselbe Richtung zeigen die eigenen Tipps (Ja 21
   von 34, Nein 7 von 17) und die Verbesserungssuche vom 28.11. (Tor-Flaute → „Nein“ −13 % | −14 %). **Vorschlag:** die Regel
   umdrehen – „Beide treffen – Nein“ nur beobachten, „Beide treffen – Ja“ bei „beide einig“ wieder spielen.
   **Nachtrag (30.11.2026, Entscheidung des Nutzers):** „Ne wir machen auch nein nur beobachten“ – seit **Version 1.7.3** werden
   beide Märkte nur beobachtet; gespielt werden bei „beide einig“ nur noch Heimsieg, Auswärtssieg, Über 2,5 und Unter 2,5.
4. **Was das nicht heißt.** Kein Markt lag im Plus; auch „Ja“ kostet im Rückblick rund 3 % je Einsatz. Der Vorschlag macht das
   Spielen billiger, nicht gewinnbringend. Ob „beide einig“ mit Teamnews und Kontrolle mehr weiß als die Zahlen-Seite allein,
   misst nur das Tippbuch (Merkmal 20).
5. **Am Rand:** „Ja“ bei T3 „trifft“ mit Quote ab 1,80: −2,2 % (Lücke +2,5, über der Zufallsgrenze; 1.914 Wetten). Das deckt
   sich mit Regel A von System E. Im Sports-Mole-Check wählt die Quote keinen Tipp – kein Vorschlag, nur vermerkt.

**Grenzen:** Nachbau nur der Zahlen-Seite der Tor-Märkte – ohne Teamnews, Lage, Gegenangaben, Kontrolle. „Klar über/unter“ ist
nach dem Wortlaut der Kurzregeln gebaut (Rundung, oberes/unteres Drittel am Spielort); die Bearbeiter lesen dieselben Zahlen,
urteilen aber von Hand. „Klarer Favorit“ nur als Näherung (drei von vier Bausteinen, Abstand 0,5). Quoten aus dem
FootyStats-Datenstrom (Anbieter und Zeitpunkt nicht bekannt). Rund 130 Zeilen – einzelne Sterne entstehen auch durch Zufall.

---

## Tor-Sätze T1–T3 an alten Spielen
- Spiele mit mindestens 5 Spielen je Team am Spielort (mit xG und Schüssen aufs Tor): 63291 (A1 28939, A2 20340, B 14012)
- T1: viele 2732 · wenige 2751 · T2: viele 2447 · wenige 2598 · T3: trifft 5306 · trifft nicht 4581

### 1 · Blind: jeder Markt in allen diesen Spielen
- **Über 2,5**
  - A1 2020/21–2022/23: 28754 · Treffer 50.1 % · Markt 50.4 % · Lücke -0.3 (±0.6) · Ertrag -7.3 % (±1.1)
  - A2 2023/24–2024/25: 20099 · Treffer 51.6 % · Markt 51.4 % · Lücke +0.2 (±0.7) · Ertrag -6.5 % (±1.3)
  - B 2025/26–2026/27: 13924 · Treffer 53.4 % · Markt 52.3 % · Lücke +1.1 (±0.8)* · Ertrag -3.8 % (±1.6)
  - zusammen: 62777 · Treffer 51.3 % · Markt 51.1 % · Lücke +0.1 (±0.4) · Ertrag -6.2 % (±0.7)
- **Unter 2,5**
  - A1 2020/21–2022/23: 28754 · Treffer 49.9 % · Markt 49.6 % · Lücke +0.3 (±0.6) · Ertrag -6.3 % (±1.1)
  - A2 2023/24–2024/25: 20099 · Treffer 48.4 % · Markt 48.6 % · Lücke -0.2 (±0.7) · Ertrag -7.7 % (±1.4)
  - B 2025/26–2026/27: 13924 · Treffer 46.6 % · Markt 47.7 % · Lücke -1.1 (±0.8)* · Ertrag -9.1 % (±1.7)
  - zusammen: 62777 · Treffer 48.7 % · Markt 48.9 % · Lücke -0.1 (±0.4) · Ertrag -7.4 % (±0.8)
- **Beide treffen – Ja**
  - A1 2020/21–2022/23: 28350 · Treffer 52.2 % · Markt 51.7 % · Lücke +0.5 (±0.6) · Ertrag -5.5 % (±1.1)
  - A2 2023/24–2024/25: 19805 · Treffer 53.3 % · Markt 52.5 % · Lücke +0.8 (±0.7)* · Ertrag -5.1 % (±1.3)
  - B 2025/26–2026/27: 13849 · Treffer 54.8 % · Markt 54.1 % · Lücke +0.7 (±0.8) · Ertrag -5.1 % (±1.5)
  - zusammen: 62004 · Treffer 53.1 % · Markt 52.5 % · Lücke +0.6 (±0.4)* · Ertrag -5.3 % (±0.7)
- **Beide treffen – Nein**
  - A1 2020/21–2022/23: 28350 · Treffer 47.8 % · Markt 48.3 % · Lücke -0.5 (±0.6) · Ertrag -8.2 % (±1.2)
  - A2 2023/24–2024/25: 19805 · Treffer 46.7 % · Markt 47.5 % · Lücke -0.8 (±0.7)* · Ertrag -9.0 % (±1.4)
  - B 2025/26–2026/27: 13849 · Treffer 45.2 % · Markt 45.9 % · Lücke -0.7 (±0.8) · Ertrag -9.7 % (±1.7)
  - zusammen: 62004 · Treffer 46.9 % · Markt 47.5 % · Lücke -0.6 (±0.4)* · Ertrag -8.7 % (±0.8)

### 2 · Der Markt, wenn die Tor-Sätze ihn tragen (Zahlen-Seite „zum Tipp“)
- **Über 2,5**
  - A1 2020/21–2022/23: 1017 · Treffer 56.6 % · Markt 56.4 % · Lücke +0.2 (±3.1) · Ertrag -6.0 % (±5.3)
  - A2 2023/24–2024/25: 766 · Treffer 59.4 % · Markt 58.2 % · Lücke +1.2 (±3.5) · Ertrag -4.3 % (±5.9)
  - B 2025/26–2026/27: 489 · Treffer 58.3 % · Markt 59.3 % · Lücke -1.1 (±4.3) · Ertrag -7.4 % (±7.3)
  - zusammen: 2272 · Treffer 57.9 % · Markt 57.7 % · Lücke +0.3 (±2.0) · Ertrag -5.7 % (±3.5)
- **Unter 2,5**
  - A1 2020/21–2022/23: 1092 · Treffer 50.7 % · Markt 50.5 % · Lücke +0.2 (±3.0) · Ertrag -6.1 % (±5.8)
  - A2 2023/24–2024/25: 762 · Treffer 52.8 % · Markt 50.4 % · Lücke +2.3 (±3.6) · Ertrag -1.7 % (±6.9)
  - B 2025/26–2026/27: 491 · Treffer 51.7 % · Markt 50.5 % · Lücke +1.2 (±4.4) · Ertrag -3.1 % (±8.7)
  - zusammen: 2345 · Treffer 51.6 % · Markt 50.5 % · Lücke +1.1 (±2.0) · Ertrag -4.1 % (±4.0)
- **Beide treffen – Ja**
  - A1 2020/21–2022/23: 2345 · Treffer 55.0 % · Markt 53.9 % · Lücke +1.1 (±2.0) · Ertrag -4.1 % (±3.6)
  - A2 2023/24–2024/25: 1713 · Treffer 57.9 % · Markt 55.1 % · Lücke +2.9 (±2.4)* · Ertrag -1.0 % (±4.1)
  - B 2025/26–2026/27: 1134 · Treffer 57.8 % · Markt 56.9 % · Lücke +0.8 (±2.9) · Ertrag -4.6 % (±4.9)
  - zusammen: 5192 · Treffer 56.6 % · Markt 55.0 % · Lücke +1.6 (±1.4)* · Ertrag -3.2 % (±2.4)
- **Beide treffen – Nein**
  - A1 2020/21–2022/23: 2086 · Treffer 50.8 % · Markt 51.3 % · Lücke -0.5 (±2.2) · Ertrag -7.7 % (±4.0)
  - A2 2023/24–2024/25: 1441 · Treffer 52.3 % · Markt 50.8 % · Lücke +1.5 (±2.6) · Ertrag -4.0 % (±4.9)
  - B 2025/26–2026/27: 976 · Treffer 49.7 % · Markt 49.3 % · Lücke +0.4 (±3.2) · Ertrag -6.3 % (±6.2)
  - zusammen: 4503 · Treffer 51.0 % · Markt 50.7 % · Lücke +0.3 (±1.5) · Ertrag -6.2 % (±2.8)

### 3 · Beide treffen – genauer
- **Ja – T3 „trifft“, ohne „klaren Favoriten“ (Näherung 4b)**
  - A1 2020/21–2022/23: 2228 · Treffer 54.9 % · Markt 54.0 % · Lücke +0.9 (±2.1) · Ertrag -4.4 % (±3.7)
  - A2 2023/24–2024/25: 1656 · Treffer 58.1 % · Markt 55.1 % · Lücke +3.0 (±2.4)* · Ertrag -0.8 % (±4.2)
  - B 2025/26–2026/27: 1085 · Treffer 58.2 % · Markt 57.0 % · Lücke +1.2 (±3.0) · Ertrag -3.9 % (±5.1)
  - zusammen: 4969 · Treffer 56.7 % · Markt 55.0 % · Lücke +1.7 (±1.4)* · Ertrag -3.1 % (±2.4)
- **Ja – T3 „trifft“, mit „klarem Favoriten“ (Näherung; im System nicht erlaubt)**
  - A1 2020/21–2022/23: 117 · Treffer 57.3 % · Markt 53.3 % · Lücke +4.0 (±9.1) · Ertrag +2.2 % (±16.6)
  - A2 2023/24–2024/25: 57 · Treffer 52.6 % · Markt 53.9 % · Lücke -1.3 (±13.1) · Ertrag -8.8 % (±23.2)
  - B 2025/26–2026/27: 49 · Treffer 49.0 % · Markt 56.6 % · Lücke -7.6 (±14.0) · Ertrag -19.3 % (±23.9)
  - zusammen: 223 · Treffer 54.3 % · Markt 54.2 % · Lücke +0.1 (±6.6) · Ertrag -5.4 % (±11.8)
- **Ja – T3 „trifft“, Quote ab 1,80**
  - A1 2020/21–2022/23: 1009 · Treffer 49.1 % · Markt 47.8 % · Lücke +1.3 (±3.1) · Ertrag -4.5 % (±6.2)
  - A2 2023/24–2024/25: 614 · Treffer 52.4 % · Markt 47.9 % · Lücke +4.5 (±4.0)* · Ertrag +1.6 % (±7.9)
  - B 2025/26–2026/27: 291 · Treffer 49.1 % · Markt 46.9 % · Lücke +2.3 (±5.8) · Ertrag -2.6 % (±11.7)
  - zusammen: 1914 · Treffer 50.2 % · Markt 47.7 % · Lücke +2.5 (±2.3)* · Ertrag -2.2 % (±4.5)
- **Ja – T3 „trifft“, Quote unter 1,80**
  - A1 2020/21–2022/23: 1336 · Treffer 59.5 % · Markt 58.6 % · Lücke +0.9 (±2.7) · Ertrag -3.8 % (±4.4)
  - A2 2023/24–2024/25: 1099 · Treffer 61.0 % · Markt 59.0 % · Lücke +1.9 (±3.0) · Ertrag -2.5 % (±4.7)
  - B 2025/26–2026/27: 843 · Treffer 60.7 % · Markt 60.4 % · Lücke +0.3 (±3.3) · Ertrag -5.3 % (±5.3)
  - zusammen: 3278 · Treffer 60.3 % · Markt 59.2 % · Lücke +1.1 (±1.7) · Ertrag -3.8 % (±2.7)
- **Nein – T3 „trifft nicht“, ohne „klaren Favoriten“ (Näherung)**
  - A1 2020/21–2022/23: 847 · Treffer 49.0 % · Markt 49.8 % · Lücke -0.8 (±3.4) · Ertrag -9.0 % (±6.5)
  - A2 2023/24–2024/25: 597 · Treffer 50.9 % · Markt 49.6 % · Lücke +1.3 (±4.1) · Ertrag -4.8 % (±7.8)
  - B 2025/26–2026/27: 415 · Treffer 50.4 % · Markt 48.6 % · Lücke +1.8 (±4.9) · Ertrag -3.5 % (±9.6)
  - zusammen: 1859 · Treffer 49.9 % · Markt 49.5 % · Lücke +0.4 (±2.3) · Ertrag -6.4 % (±4.4)
- **Nein – T3 „trifft nicht“, mit „klarem Favoriten“ (Näherung)**
  - A1 2020/21–2022/23: 1239 · Treffer 52.0 % · Markt 52.3 % · Lücke -0.3 (±2.8) · Ertrag -6.8 % (±5.2)
  - A2 2023/24–2024/25: 844 · Treffer 53.3 % · Markt 51.7 % · Lücke +1.6 (±3.4) · Ertrag -3.4 % (±6.3)
  - B 2025/26–2026/27: 561 · Treffer 49.2 % · Markt 49.8 % · Lücke -0.6 (±4.2) · Ertrag -8.4 % (±8.0)
  - zusammen: 2644 · Treffer 51.8 % · Markt 51.6 % · Lücke +0.3 (±1.9) · Ertrag -6.0 % (±3.6)
- **Gegenprobe: Ja, wenn T3 „trifft nicht“ lautet**
  - A1 2020/21–2022/23: 2086 · Treffer 49.2 % · Markt 48.7 % · Lücke +0.5 (±2.2) · Ertrag -6.2 % (±4.2)
  - A2 2023/24–2024/25: 1441 · Treffer 47.7 % · Markt 49.2 % · Lücke -1.5 (±2.6) · Ertrag -9.8 % (±5.1)
  - B 2025/26–2026/27: 976 · Treffer 50.3 % · Markt 50.7 % · Lücke -0.4 (±3.2) · Ertrag -7.5 % (±6.0)
  - zusammen: 4503 · Treffer 49.0 % · Markt 49.3 % · Lücke -0.3 (±1.5) · Ertrag -7.6 % (±2.9)
- **Gegenprobe: Nein, wenn T3 „trifft“ lautet**
  - A1 2020/21–2022/23: 2345 · Treffer 45.0 % · Markt 46.1 % · Lücke -1.1 (±2.0) · Ertrag -9.7 % (±4.2)
  - A2 2023/24–2024/25: 1713 · Treffer 42.1 % · Markt 44.9 % · Lücke -2.9 (±2.4)* · Ertrag -14.1 % (±4.9)
  - B 2025/26–2026/27: 1134 · Treffer 42.2 % · Markt 43.1 % · Lücke -0.8 (±2.9) · Ertrag -10.8 % (±6.3)
  - zusammen: 5192 · Treffer 43.4 % · Markt 45.0 % · Lücke -1.6 (±1.4)* · Ertrag -11.4 % (±2.9)
- **Nein – schwächerer Angriff klar unter dem Schnitt (xG und Schüsse), Abwehr gegenüber egal**
  - A1 2020/21–2022/23: 10957 · Treffer 49.6 % · Markt 49.2 % · Lücke +0.4 (±0.9) · Ertrag -6.1 % (±1.8)
  - A2 2023/24–2024/25: 7670 · Treffer 49.4 % · Markt 48.7 % · Lücke +0.8 (±1.1) · Ertrag -5.7 % (±2.2)
  - B 2025/26–2026/27: 5199 · Treffer 47.5 % · Markt 47.2 % · Lücke +0.2 (±1.4) · Ertrag -7.3 % (±2.8)
  - zusammen: 23826 · Treffer 49.1 % · Markt 48.6 % · Lücke +0.5 (±0.6) · Ertrag -6.2 % (±1.3)

### 4 · Fünf große Ligen (Premier League, Bundesliga, La Liga, Serie A, Ligue 1)
- **Über 2,5**
  - A1 2020/21–2022/23: 140 · Treffer 62.1 % · Markt 59.9 % · Lücke +2.2 (±8.1) · Ertrag -1.8 % (±13.3)
  - A2 2023/24–2024/25: 115 · Treffer 61.7 % · Markt 63.4 % · Lücke -1.6 (±8.8) · Ertrag -8.0 % (±13.9)
  - B 2025/26–2026/27: 40 · Treffer 47.5 % · Markt 61.2 % · Lücke -13.7 (±15.2) · Ertrag -25.4 % (±25.1)
  - zusammen: 295 · Treffer 60.0 % · Markt 61.4 % · Lücke -1.4 (±5.6) · Ertrag -7.4 % (±9.0)
- **Unter 2,5**
  - A1 2020/21–2022/23: 182 · Treffer 51.6 % · Markt 49.0 % · Lücke +2.6 (±7.3) · Ertrag -0.9 % (±14.6)
  - A2 2023/24–2024/25: 115 · Treffer 49.6 % · Markt 50.9 % · Lücke -1.4 (±9.1) · Ertrag -8.4 % (±17.9)
  - B 2025/26–2026/27: 48 · Treffer 47.9 % · Markt 49.0 % · Lücke -1.1 (±14.2) · Ertrag -9.4 % (±27.9)
  - zusammen: 345 · Treffer 50.4 % · Markt 49.7 % · Lücke +0.8 (±5.3) · Ertrag -4.6 % (±10.5)
- **Beide treffen – Ja**
  - A1 2020/21–2022/23: 222 · Treffer 56.8 % · Markt 55.8 % · Lücke +1.0 (±6.6) · Ertrag -3.9 % (±11.4)
  - A2 2023/24–2024/25: 151 · Treffer 59.6 % · Markt 55.7 % · Lücke +3.9 (±8.0) · Ertrag +0.7 % (±13.7)
  - B 2025/26–2026/27: 70 · Treffer 61.4 % · Markt 59.3 % · Lücke +2.1 (±11.6) · Ertrag -0.8 % (±19.0)
  - zusammen: 443 · Treffer 58.5 % · Markt 56.3 % · Lücke +2.1 (±4.7) · Ertrag -1.8 % (±8.0)
- **Beide treffen – Nein**
  - A1 2020/21–2022/23: 371 · Treffer 49.9 % · Markt 52.3 % · Lücke -2.5 (±5.1) · Ertrag -10.6 % (±9.4)
  - A2 2023/24–2024/25: 226 · Treffer 50.4 % · Markt 51.4 % · Lücke -1.0 (±6.6) · Ertrag -7.4 % (±12.4)
  - B 2025/26–2026/27: 121 · Treffer 59.5 % · Markt 50.7 % · Lücke +8.8 (±9.0) · Ertrag +9.3 % (±16.7)
  - zusammen: 718 · Treffer 51.7 % · Markt 51.8 % · Lücke -0.1 (±3.7) · Ertrag -6.2 % (±6.9)

### 5 · Sätze der PDFs in denselben Spielen
- **PDF „Betting on BTTS“: beide kassieren am Spielort ≥ 1,50 je Spiel → Ja**
  - A1 2020/21–2022/23: 3483 · Treffer 55.5 % · Markt 55.7 % · Lücke -0.2 (±1.7) · Ertrag -6.2 % (±2.9)
  - A2 2023/24–2024/25: 2510 · Treffer 54.8 % · Markt 56.2 % · Lücke -1.3 (±2.0) · Ertrag -8.2 % (±3.4)
  - B 2025/26–2026/27: 1908 · Treffer 58.1 % · Markt 59.2 % · Lücke -1.1 (±2.2) · Ertrag -7.2 % (±3.7)
  - zusammen: 7901 · Treffer 55.9 % · Markt 56.7 % · Lücke -0.8 (±1.1) · Ertrag -7.1 % (±1.9)
- **PDF „Match Search“: BTTS-Rang ≥ 65 % → Ja**
  - A1 2020/21–2022/23: 4188 · Treffer 56.3 % · Markt 55.6 % · Lücke +0.7 (±1.5) · Ertrag -4.6 % (±2.6)
  - A2 2023/24–2024/25: 3020 · Treffer 57.8 % · Markt 56.7 % · Lücke +1.1 (±1.8) · Ertrag -3.9 % (±3.0)
  - B 2025/26–2026/27: 2697 · Treffer 59.4 % · Markt 58.9 % · Lücke +0.5 (±1.9) · Ertrag -4.9 % (±3.1)
  - zusammen: 9905 · Treffer 57.6 % · Markt 56.8 % · Lücke +0.8 (±1.0) · Ertrag -4.5 % (±1.7)
- **BTTS-Rang ≥ 65 % und T3 „trifft“ → Ja**
  - A1 2020/21–2022/23: 564 · Treffer 57.4 % · Markt 57.5 % · Lücke -0.0 (±4.1) · Ertrag -5.8 % (±6.9)
  - A2 2023/24–2024/25: 436 · Treffer 63.8 % · Markt 58.6 % · Lücke +5.1 (±4.7)* · Ertrag +3.0 % (±7.6)
  - B 2025/26–2026/27: 349 · Treffer 60.5 % · Markt 61.1 % · Lücke -0.7 (±5.2) · Ertrag -6.2 % (±8.2)
  - zusammen: 1349 · Treffer 60.3 % · Markt 58.8 % · Lücke +1.5 (±2.7) · Ertrag -3.1 % (±4.3)
- **BTTS-Rang unter 50 % und T3 „trifft“ → Ja**
  - A1 2020/21–2022/23: 603 · Treffer 52.9 % · Markt 50.3 % · Lücke +2.6 (±4.0) · Ertrag -1.1 % (±7.7)
  - A2 2023/24–2024/25: 433 · Treffer 54.3 % · Markt 51.1 % · Lücke +3.1 (±4.8) · Ertrag -0.4 % (±8.9)
  - B 2025/26–2026/27: 249 · Treffer 45.8 % · Markt 51.0 % · Lücke -5.2 (±6.3) · Ertrag -16.3 % (±11.8)
  - zusammen: 1285 · Treffer 52.0 % · Markt 50.7 % · Lücke +1.3 (±2.8) · Ertrag -3.8 % (±5.2)
- **BTTS-Rang ≤ 35 % → Nein**
  - A1 2020/21–2022/23: 2384 · Treffer 52.0 % · Markt 53.1 % · Lücke -1.1 (±2.0) · Ertrag -7.8 % (±3.7)
  - A2 2023/24–2024/25: 1643 · Treffer 53.9 % · Markt 52.3 % · Lücke +1.6 (±2.4) · Ertrag -4.0 % (±4.4)
  - B 2025/26–2026/27: 956 · Treffer 49.2 % · Markt 52.3 % · Lücke -3.1 (±3.2) · Ertrag -11.9 % (±5.9)
  - zusammen: 4983 · Treffer 52.1 % · Markt 52.7 % · Lücke -0.6 (±1.4) · Ertrag -7.3 % (±2.6)

### 6 · Je Spielzeit: Ertrag der vier Märkte, wenn die Sätze sie tragen
- Über 2,5: -4.3 % (289) · -14.0 % (354) · +0.2 % (374) · -5.5 % (421) · -2.8 % (345) · -9.9 % (336) · -1.9 % (153)
- Unter 2,5: -3.0 % (379) · -4.5 % (361) · -11.1 % (352) · +3.3 % (351) · -6.1 % (411) · -2.6 % (358) · -4.4 % (133)
- Beide treffen – Ja: -5.6 % (665) · -4.8 % (871) · -2.2 % (809) · -2.8 % (787) · +0.5 % (926) · -3.9 % (816) · -6.5 % (318)
- Beide treffen – Nein: -4.9 % (697) · -11.1 % (707) · -6.9 % (682) · -2.8 % (705) · -5.1 % (736) · -5.9 % (731) · -7.6 % (245)
