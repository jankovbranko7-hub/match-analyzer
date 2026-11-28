# Rückblick-Test an alten Spielen · 28.11.2026

Wunsch des Nutzers vom 28.11.2026 („Ok teste es“): prüfen, ob die Zahlenseite des Sports-Mole-Checks an vergangenen Spielen besser
ist als der Vergleichswert „der Tabellenhöhere gewinnt“. **Kein Teil des Tipp-Systems, keine Regel geändert.** Werkzeug:
`werkzeuge/rueckblick.py` (Lauf 28.11.2026, 23:06 `date`; Rohdaten: je Saison ein FS-Abruf `league-matches`).

## Was getestet wurde – und was nicht

- 12 Ligen × 4 abgeschlossene Spielzeiten (2022/23–2025/26), 17.452 Ligaspiele; ausgewertet 13.750 (beide Teams mit mindestens
  8 Saisonspielen vor dem Anpfiff). Jedes Spiel nur mit dem Wissen von **vor** seinem Anpfiff.
- **Nicht testbar:** Teamnews, Lage-Check, Zweitquelle, Regeln 7b/7c/7e und die Abwägung „sicherster Markt“ – also alles, was
  Sports Mole beiträgt. Getestet ist nur die Zahlenseite.
- **Annäherung:** Das System kennt keine Schwellen. Für den Test wurde „deutlich besser“ in drei feste Strengen übersetzt (mild /
  mittel / streng; vor dem Lauf festgelegt). „Letzte 6 alle Wettbewerbe“ ist hier gleich „letzte 6 Liga“ (FS führt nur Ligaspiele);
  die Gegnerstärke ist als „Punkte der letzten 6 über der Erwartung gegen obere/untere Tabellenhälfte“ gerechnet.
- **Ohne Quoten** (im System ausgeschlossen): Gemessen ist, wie oft etwas eintrifft – nicht, ob es sich lohnt. Favoriten treffen
  oft und zahlen wenig; eine hohe Trefferquote ist kein Gewinn.
- „Einfache Rechnung“ = Vergleichsmodell: Tor-Erwartung je Team aus Toren und xG der laufenden Saison, daraus die
  Wahrscheinlichkeit je Markt. Festwerte vor dem Lauf gesetzt, nichts nachträglich angepasst.

## Lesart (Claude)

1. **„Klarer Favorit“ nach 4b gewinnt in 60–68 % der Fälle** (je nach Strenge), gegenüber 48,9 % für „der Tabellenhöhere gewinnt“ in
   allen Spielen. Die Einstufung trennt also.
2. **Aber: Die Tabelle allein trennt besser.** Nimmt man gleich viele Spiele nur nach dem größten Tabellenabstand, gewinnt der
   Tabellenhöhere in 63–71 % – jeweils rund 3 Punkte mehr als der „klare Favorit“. Die einfache Rechnung kommt auf 67–77 %.
   Die Zusatzbedingungen „letzte 6“ und „Gegnerstärke“ haben die Auswahl in diesem Test nicht verbessert, sondern leicht verschlechtert.
3. **Die letzten 6 sagen fast nichts über die Saisonbilanz hinaus.** Gilt beides zugleich, verschiebt ein typischer Unterschied in
   den Punkten je Spiel der Saison die Heimsieg-Wahrscheinlichkeit um 15 Punkte, ein typischer Unterschied in den letzten 6 um 0,5.
   Bei den Tor-Märkten: Saison 4,5 bzw. 2,8 Punkte, letzte 6 1,1 bzw. 0,7. Das System gewichtet umgekehrt (Rang 2 vor Rang 3).
   Gegenprobe nur mit Spielen ab dem 17. Saisonspiel: gleiches Bild (15,6 gegen 0,5).
4. **Der Spielort wiegt schwer:** Ein „klarer Favorit“ (mittel) gewinnt daheim in 72 %, auswärts in 56,5 %. Im System ist der
   Spielort nur Gegenprobe.
5. **Tor-Märkte sind aus diesen Zahlen kaum vorherzusagen.** Selbst wenn beide Teams in den letzten 6 klar zum selben Markt
   zeigen, trifft er in 52–62 % (Grundwerte 46–54 %). Die Anteile der letzten 6 wörtlich genommen sind schlechter als der bloße
   Liga-Durchschnitt (Fehlermaß 0,260 gegen 0,248); die Saisonwerte sind etwa so gut wie der Durchschnitt, die einfache Rechnung
   minimal besser.
6. **Zwei Regeln des Systems werden gestützt:** die feste Unter-2,5-Gegenangabe (Unter 2,5 mit einem Team mit mehrfach 3+ Toren:
   42,3 %, ohne: 50,5 %) und die Favoriten-Bedingung für Über 2,5 (59,6 % gegen 53,4 %). **Schwach gestützt:** der Ausschluss von
   Beide treffen – Ja beim klaren Favoriten (51,0 % gegen 53,8 % in allen Spielen; der Außenseiter trifft in 58,7 %).
7. **Die Ligen unterscheiden sich stark:** „klarer Favorit“ (mittel) gewinnt in der 2. Bundesliga in 42 % (110 Spiele), in
   Portugal, den Niederlanden und der Türkei in 71–73 %.
8. **Die einfache Rechnung ist brauchbar geordnet:** Nennt sie für einen Heimsieg 65 % oder mehr, traf er in 77–84 % (845 Spiele
   in vier Jahren, gut 6 % aller). Das sind hohe Favoriten – ohne Preis sagt das nichts über Gewinn.

**Was daraus nicht folgt:** dass das System schlecht tippt – sein eigentlicher Teil (Teamnews, Lage) ist nicht getestet. Und dass
eine der Zahlen Gewinn bringt – dafür bräuchte es den Vergleich mit Quoten.

**Mögliche einzelne Vorschläge (nur wenn der Nutzer es wünscht, einer nach dem anderen):** (a) für die Sieg-Richtung die
Saisonbilanz vor die letzten 6 stellen; (b) den Spielort vom Gegencheck zum eigenen Baustein machen; (c) Tor-Märkte nur noch als
Beobachtung führen. Keiner davon ist umgesetzt.

---

## Rückblick-Test · 12 Ligen × 4 Spielzeiten (2022/23–2025/26)
- Ligaspiele gesamt: 17452; ausgewertet (beide Teams mit mindestens 8 Saisonspielen vor dem Anpfiff): **13750**
- Grundwerte dieser Spiele: Heimsieg 44.3 % (6086 von 13750; ±0.8) · Remis 24.9 % (3423 von 13750; ±0.7) · Auswärtssieg 30.8 % (4241 von 13750; ±0.8)
- Über 2,5 53.2 % (7314 von 13750; ±0.9) · Beide treffen – Ja 53.8 % (7401 von 13750; ±0.9)
- In Klammern: Treffer von Spielen; ± = grobe Schwankungsbreite in Prozentpunkten (2 Standardfehler).

### 1 · „Der Tabellenhöhere gewinnt“ (Vergleichswert, Merkmal 10)
- alle Spiele: 48.9 % (6726 von 13750; ±0.9)
- nur Tabelle, Abstand ≥ 0.4 Punkte je Spiel: 56.6 % (4241 von 7488; ±1.1)
- nur Tabelle, Abstand ≥ 0.6 Punkte je Spiel: 60.5 % (3145 von 5195; ±1.4)
- nur Tabelle, Abstand ≥ 0.8 Punkte je Spiel: 64.3 % (2179 von 3387; ±1.6)

### 2 · „Klarer Favorit“ nach Schritt 4b (Tabelle, letzte 6, Gegnerstärke gleich gerichtet, Spielort nicht dagegen)
- **mild** – 3831 Spiele (27.9 % aller): Favorit gewinnt 59.8 % (2291 von 3831; ±1.6) · Remis 22.3 % (854 von 3831; ±1.3) · Favorit verliert 17.9 % (686 von 3831; ±1.2)
  - Favorit daheim: 67.8 % (1275 von 1881; ±2.2) · Favorit auswärts: 52.1 % (1016 von 1950; ±2.3)
  - zum Vergleich die 3831 Spiele mit dem größten Tabellenabstand (nur Tabelle): Tabellenhöherer gewinnt 63.3 % (2425 von 3831; ±1.6)
  - und die 3831 Spiele mit der höchsten Sieg-Wahrscheinlichkeit der einfachen Rechnung: Favorit gewinnt 66.8 % (2559 von 3831; ±1.5)
- **mittel** – 2637 Spiele (19.2 % aller): Favorit gewinnt 64.1 % (1691 von 2637; ±1.9) · Remis 20.0 % (528 von 2637; ±1.6) · Favorit verliert 15.9 % (418 von 2637; ±1.4)
  - Favorit daheim: 72.0 % (932 von 1294; ±2.5) · Favorit auswärts: 56.5 % (759 von 1343; ±2.7)
  - zum Vergleich die 2637 Spiele mit dem größten Tabellenabstand (nur Tabelle): Tabellenhöherer gewinnt 66.6 % (1757 von 2637; ±1.8)
  - und die 2637 Spiele mit der höchsten Sieg-Wahrscheinlichkeit der einfachen Rechnung: Favorit gewinnt 70.5 % (1860 von 2637; ±1.8)
- **streng** – 1375 Spiele (10.0 % aller): Favorit gewinnt 68.1 % (936 von 1375; ±2.5) · Remis 17.8 % (245 von 1375; ±2.1) · Favorit verliert 14.1 % (194 von 1375; ±1.9)
  - Favorit daheim: 76.1 % (521 von 685; ±3.3) · Favorit auswärts: 60.1 % (415 von 690; ±3.7)
  - zum Vergleich die 1375 Spiele mit dem größten Tabellenabstand (nur Tabelle): Tabellenhöherer gewinnt 71.2 % (979 von 1375; ±2.4)
  - und die 1375 Spiele mit der höchsten Sieg-Wahrscheinlichkeit der einfachen Rechnung: Favorit gewinnt 77.3 % (1063 von 1375; ±2.3)
- je Spielzeit (Strenge mittel): 2022/23 64.1 % (426 von 665; ±3.7) · 2023/24 64.5 % (457 von 708; ±3.6) · 2024/25 66.2 % (422 von 637; ±3.7) · 2025/26 61.6 % (386 von 627; ±3.9)

### 3 · Ausschlüsse bei „klarer Favorit“ (Strenge mittel)
- Beide treffen – Ja: 51.0 % (1346 von 2637; ±1.9) – in allen Spielen 53.8 %
- Über 2,5: 57.2 % (1508 von 2637; ±1.9) – in allen Spielen 53.2 %
  - Favorit schoss in den letzten 6 mehrfach 3+ Tore: Über 2,5 59.6 % (960 von 1610; ±2.4)
  - Favorit schoss höchstens einmal 3+ Tore: Über 2,5 53.4 % (548 von 1027; ±3.1)
- Favorit bleibt zu null: 41.3 % (1089 von 2637; ±1.9) · Außenseiter trifft: 58.7 % (1548 von 2637; ±1.9)

### 4 · Feste Unter-2,5-Gegenangabe (ein Team mit mehrfach 3+ eigenen Toren in den letzten 6)
- mit: Unter 2,5 42.3 % (2616 von 6191; ±1.3)
- ohne: Unter 2,5 50.5 % (3820 von 7559; ±1.2)

### 5 · Tor-Märkte nach den letzten 6 beider Teams (wie Vorprüfung: alle Blöcke zeigen zum selben Markt)
- Über 2,5 – beide Teams 4+ von 6 über: 58.7 % (1344 von 2289; ±2.1)
- Über 2,5 – beide Teams 5+ von 6 über: 59.5 % (201 von 338; ±5.3)
- Unter 2,5 – beide Teams höchstens 2 von 6 über: 55.0 % (753 von 1368; ±2.7)
- Unter 2,5 – beide Teams höchstens 1 von 6 über: 58.8 % (80 von 136; ±8.4)
- Beide treffen – Ja – bei beiden Teams 4+ von 6: 56.8 % (1365 von 2405; ±2.0)
- Beide treffen – Ja – bei beiden Teams 5+ von 6: 61.8 % (209 von 338; ±5.3)
- Beide treffen – Nein – bei beiden Teams höchstens 2 von 6: 52.0 % (612 von 1178; ±2.9)
- Beide treffen – Nein – bei beiden Teams höchstens 1 von 6: 49.5 % (50 von 101; ±9.9)
- Grundwerte: Über 2,5 53.2 % · Unter 2,5 46.8 % · Beide treffen – Ja 53.8 % · Nein 46.2 %

### 6 · Was sagt Tore besser vorher: letzte 6 (Rang 2), Saison (Rang 3) oder die einfache Rechnung?
Fehlermaß (Brier, kleiner = besser; 0,25 = Münzwurf). „Grundwert“ = immer der bisherige Liga-Anteil.
- Über 2,5: Grundwert 0.2478 · letzte 6 0.2603 · Saison gesamt 0.2484 · Saison am Spielort 0.2552 · einfache Rechnung 0.2462
- Beide treffen – Ja: Grundwert 0.2487 · letzte 6 0.2634 · Saison gesamt 0.2513 · Saison am Spielort 0.2571 · einfache Rechnung 0.2477
- Sieg/Remis/Niederlage (Summe über drei Ausgänge; 0,667 = Raten): Grundwert 0.6503 · einfache Rechnung 0.5973

Wie stark verschiebt ein typischer Unterschied die Wahrscheinlichkeit, wenn beide Angaben zugleich gelten?
(Gemeinsame Schätzung über alle Spiele; Wert = Prozentpunkte je typischem Unterschied, d. h. je Standardabweichung.)
- Über 2,5: letzte 6 beider Teams +1.1 · Saison beider Teams +4.5
- Beide treffen – Ja: letzte 6 beider Teams +0.7 · Saison beider Teams +2.8
- Heimsieg: Punkte der letzten 6 (Heim minus Gast) +0.5 · Punkte je Spiel der Saison (Heim minus Gast) +15.0

### 7 · Einfache Rechnung: stimmt die genannte Wahrscheinlichkeit?
Je Markt: Spiele, in denen die Rechnung den Markt in dieser Spanne sah, und wie oft er eintraf.
- Heimsieg: 50–55 %: 55 % (1537) · 55–60 %: 61 % (1058) · 60–65 %: 68 % (672) · 65–70 %: 77 % (380) · 70–100 %: 84 % (465)
- Auswärtssieg: 50–55 %: 57 % (496) · 55–60 %: 60 % (260) · 60–65 %: 75 % (156) · 65–70 %: 75 % (91) · 70–100 %: 81 % (36)
- Über 2,5: 50–55 %: 55 % (3154) · 55–60 %: 60 % (2217) · 60–65 %: 63 % (1089) · 65–70 %: 63 % (322) · 70–100 %: 84 % (103)
- Unter 2,5: 50–55 %: 50 % (3203) · 55–60 %: 53 % (2273) · 60–65 %: 56 % (1010) · 65–70 %: 53 % (318) · 70–100 %: 70 % (61)
- Beide treffen – Ja: 50–55 %: 53 % (4330) · 55–60 %: 59 % (3003) · 60–65 %: 59 % (1063) · 65–70 %: 67 % (133) · 70–100 %: 67 % (6)
- Beide treffen – Nein: 50–55 %: 49 % (3475) · 55–60 %: 50 % (1406) · 60–65 %: 59 % (301) · 65–70 %: 61 % (31) · 70–100 %: 100 % (2)

### 8 · Je Liga: „klarer Favorit“ (mittel) gewinnt
- Bundesliga: 58.4 % (122 von 209; ±6.8)
- 2. Bundesliga: 41.8 % (46 von 110; ±9.4)
- Premier League: 62.9 % (168 von 267; ±5.9)
- Championship: 56.5 % (130 von 230; ±6.5)
- League One: 58.2 % (149 von 256; ±6.2)
- La Liga: 64.1 % (148 von 231; ±6.3)
- Serie A: 64.9 % (183 von 282; ±5.7)
- Ligue 1: 65.9 % (137 von 208; ±6.6)
- Eredivisie: 73.3 % (140 von 191; ±6.4)
- Liga Portugal: 73.4 % (196 von 267; ±5.4)
- Süper Lig: 71.5 % (163 von 228; ±6.0)
- Schottland Premiership: 69.0 % (109 von 158; ±7.4)
