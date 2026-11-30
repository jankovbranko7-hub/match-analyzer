# System E · Verbesserungssuche · 30.11.2026 · Grundlage der Version 2.0

Auftrag des Nutzers vom 30.11.2026, nach Version 1.0: „Kannst du dein Wissen so einsetzen, um aus diesen Daten eine Perfektion
zu bauen.“ Frage der Suche: Lässt sich aus den Zahlen der FootyStats-Seite – und aus weiteren Zahlen derselben Daten (xG,
Schüsse aufs Tor, Stärke-Rangliste über mehrere Spielzeiten, Form, „Glück“ = Tore gegen xG) – etwas bauen, das die Quote schlägt?
Werkzeug: `werkzeuge/e_suche.py` (Lauf 30.11.2026, 10:01 `date`; Teil 4 als Gegenprobe ein zweites Mal: gleich). Daten:
FootyStats `league-matches`, 46 Vereinsligen des Abos, 2020/21 bis 30.11.2026: 64.172 Ligaspiele mit mindestens 5 Spielen je
Team am Spielort, davon 63.806 mit xG beider Teams.

**Aufbau (festgelegt vor dem Blick auf die Ergebnisse):** Drei Zeiträume – A1 = 2020/21–2022/23 (Suchen), A2 = 2023/24–2024/25
(erstes Nachprüfen), B = 2025/26–2026/27 (zweites Nachprüfen). Ein Befund zählt nur, wenn er in allen drei Zeiträumen in
dieselbe Richtung zeigt. Alle Team-Zahlen nur aus Spielen vor dem Spiel. „Markt“ = Wahrscheinlichkeit aus den Quoten ohne Marge;
Lücke = Treffer − Markt; Ertrag je Einsatz zu den FootyStats-Quoten; ± = 2 Standardfehler. Die Schwellen der Vermutungen in
Teil 3 wurden vor dem Lauf gesetzt und danach nicht verschoben; Teil 4 zeigt die Nachbarn nur zur Stabilität.

**Hinweis zur Unabhängigkeit:** Zeitraum B war aus der Prüfung der Version 1.0 schon für die PDF-Filter bekannt (unter anderem
„BTTS-Rang ≥ 65 %, Quote ≥ 1,80“: −1,1 % | −2,0 %). Die xG-Bedingungen waren dort nicht geprüft.

## Lesart (Claude)

1. **Die Quote lässt sich mit diesen Daten nicht schlagen.** Teil 2: Eine Rechnung „Ergebnis aus Markt plus Zahlen“ – erst nur
   mit den Zahlen der Seite, dann zusätzlich mit xG-Differenz, Schüssen aufs Tor, Stärke-Rangliste, Form und Glück – sagt in
   keinem der fünf Märkte besser voraus als der Markt allein. Der Log-Verlust ändert sich in der vierten Nachkommastelle und
   wechselt zwischen A2 und B das Vorzeichen; die Gewichte der Zahlen liegen nahe null und wechseln je Zeitraum das Vorzeichen.
   Die Wetten, die die Rechnung als „Quote zu hoch“ anzeigt, brachten zum Beispiel beim Heimsieg −0,2 % (A2) und −8,9 % (B).
2. **Preis-Karte (Teil 1):** Keine Zone liegt von sich aus im Plus. Je unwahrscheinlicher die Seite, desto teurer: Heimsieg bei
   Markt unter 20 % −15,6 % | −12,5 % | −15,0 %, Auswärtssieg −16,8 % | −20,2 % | −18,9 %, Über 3,5 −24,0 % | −18,6 % | −14,7 %.
   Am billigsten sind hohe Favoriten im Sieg-Markt (Heimsieg ab 80 %: −2,9 % | −2,0 % | +1,7 %) – das ist System C. „Beide
   treffen – Nein“ ist in jeder Zone teurer (−7 % bis −12 %) als „Ja“ (meist −3 % bis −7 %). In den Ligen mit kleiner Marge (Serie A,
   Premier League, La Liga, Bundesliga, Ligue 1: 5,9–6,0 %) sind Favoriten nicht billiger als anderswo.
3. **Was nicht hielt (Teil 3):**
   - *Pech und Glück gegen xG* („Teams mit Pech sind unterschätzt“): Heimteam mit Pech −3,9 % | −10,3 % | −11,0 %; gegen Teams mit
     Glück −14,7 % | −21,0 % | −22,7 %. Der Markt hat das eingepreist.
   - *Tore über oder unter xG* im Tor-Markt: −10,3 % | −12,8 % | −17,0 % und −7,2 % | −10,0 % | +0,7 %.
   - *xG-Summe hoch → Über 2,5:* +1,2 % (61 Wetten) | zu wenige | −27,7 %.
   - *Hohe Favoriten auswärts* (Markt ≥ 65 %): −0,1 % | −7,1 % | −5,1 %.
   - *Beide treffen – Nein bei schwachem Angriff:* +1,4 % | −3,6 % | −6,4 %.
4. **Was die Richtung hielt – Regel A.** „Beide treffen – Ja“ mit BTTS-Rang ≥ 65 %, schwächerem Angriff xG ≥ 1,20 und Quote
   ≥ 1,80: **+0,2 % | +5,9 % | +0,6 %**, zusammen +1,5 % (±5,1) aus 1.395 Wetten; Treffer 53,3 % gegen 48,9 % laut Markt (Lücke
   +4,4 ±2,7; in A1 und A2 über der Zufallsgrenze). Je Spielzeit: +0,9 · +1,5 · −1,5 · +5,3 · +6,4 · 0,0 · +2,2 %. Dahinter steht
   ein Muster, das auch ohne Filter in allen drei Zeiträumen sichtbar ist: „Ja“ trifft bei hoher Quote öfter, als die Quote sagt
   (blind ab Quote 2,00: Lücke +1,7 | +2,4 | +2,5, jeweils über der Zufallsgrenze; Ertrag trotzdem −4,5 % | −3,7 % | −3,1 %). Der
   BTTS-Rang und die xG-Bedingung heben diese Lücke so weit, dass die Marge etwa gedeckt ist.
   - Gegenprobe: derselbe Filter mit schwächerem Angriff **unter** 1,20 xG: −8,3 % | −0,6 % | −6,2 %.
   - Ohne xG (nur BTTS-Rang und Quote): −2,8 % | +1,6 % | −2,0 %. Ohne BTTS-Rang (nur xG und Quote): −4,0 % | −0,9 % | −1,6 %.
   - Mit Toren statt xG (schwächerer Angriff ≥ 1,20 Tore je Spiel): +2,5 % | −0,1 % | −12,5 % – xG ist die stabilere Zahl.
   - Die Zusätze der PDF-Prüfliste (Über-2,5-Rang ≥ 65 %; beide kassieren ≥ 1,50) verbessern nichts und machen die Zahl klein.
5. **Wie belastbar ist Regel A?** Nicht als Gewinn. Die Zufallsprobe gibt für den Ertrag −3,6 % bis +6,4 % (95 %); 72 % der Züge
   liegen im Plus. Mit den Nachbar-Schwellen liegt der Ertrag zwischen −5,4 % (xG ≥ 1,40; 321 Wetten) und +4,3 % (Quote ab 1,95;
   474 Wetten), meist zwischen −2 % und +2 %. 11 von 22 Ligen mit mindestens 25 Wetten lagen im Plus – so sieht „um die Null“
   aus. Regel A war eine von rund 30 vorab festgelegten Vermutungen; dass eine davon gut aussieht, ist auch ohne echte Wirkung
   wahrscheinlich. Belastbar ist: Sie kostet deutlich weniger als blindes Spielen (−5 %), und ihre Lücke zum Markt war in allen
   drei Zeiträumen positiv.
6. **Was die Richtung hielt – Regel B.** Das „starke Heimteam“ der PDFs (PPG daheim ≥ 2,00, Quote ≥ 1,80) zerfällt in zwei Gruppen:
   - xG-Differenz ≤ 0 („Schein-Stärke“): **−9,4 % | −15,0 % | −12,1 %** (2.090 Wetten) – in allen drei Zeiträumen klar schlecht.
   - xG-Differenz > 0: **−2,6 % | −0,1 % | −2,8 %** (3.736 Wetten), Lücke +1,3 | +1,9 | +1,7.
   Strengere Schwellen (≥ +0,25, ≥ +0,50) schwanken stärker (−5,1 % | +2,7 % | +6,0 % und −9,4 % | +3,9 % | +14,3 %) und sind
   nicht verlässlich besser. Beim starken Auswärtsteam hilft dieselbe Bedingung nicht: −6,3 % | −4,9 % | −10,9 %.
7. **Der Preis ist der Hebel.** Regel A braucht im Mittel Quote 1,88 für die Null und bekam 1,91. Jede 0,05 Quote sind dort rund
   2,6 % Ertrag. Wer regelmäßig 0,05 über der Listen-Quote spielt, liegt im Rückblick bei etwa +4 %, wer 0,05 darunter spielt,
   bei etwa −1 %. Daraus die Preis-Regel der Version 2.0.
8. **Folge – Version 2.0.** Gespielt werden nur Regel A (Kern, um die Null) und Regel B (zweite Wahl, leichtes Minus). Die Filter
   der Version 1.0, die klar Geld kosteten, laufen als Beobachtung weiter: Regel 1 ohne echte Stärke −12,4 %, Regel 2 −8,3 %,
   Regel 3 ohne Kern-Bedingung −5,5 %, Regel 5 −8,1 %. Regel 4 entfällt. Die Gegenrechnung mit den Funktionen der Tagesliste
   (`e_test.py`, Abschnitt 9, unten) findet dieselben 1.395 und 3.736 Wetten wie die Suche.

**Grenzen:** Quoten aus dem FootyStats-Datenstrom (Anbieter und Zeitpunkt nicht bekannt). xG-Werte sind Schätzungen des
Datenanbieters. Rund 250 Zeilen in drei Zeiträumen – einzelne Sterne entstehen auch durch Zufall. Was hier „hielt“, ist keine
Zusage für die Zukunft; das Tippbuch misst weiter.

---

## Verbesserungssuche System E
- Spiele mit mindestens 5 Spielen je Team am Spielort: 64172 (A1 29545, A2 20580, B 14047) · davon mit xG beider Teams (≥ 5 Spiele): 63806 · mit Schüssen aufs Tor: 63887

### Teil 1 · Preis-Karte: Ertrag je Einsatz nach Markt und Wahrscheinlichkeit laut Markt
Jede Zeile: dieselbe Wette blind in allen Spielen der Zone. Zeigt, wo eine Wette am wenigsten kostet.
- **Heimsieg**
  - Markt 0–20 %: A1 -15.6 % (±9.9; 1904) · A2 -12.5 % (±12.3; 1308) · B -15.0 % (±14.8; 808)
  - Markt 20–30 %: A1 -10.8 % (±5.0; 3818) · A2 -8.7 % (±6.3; 2436) · B -11.8 % (±7.3; 1754)
  - Markt 30–40 %: A1 -9.0 % (±3.0; 6893) · A2 -8.0 % (±3.8; 4405) · B -9.5 % (±4.5; 3165)
  - Markt 40–50 %: A1 -5.5 % (±2.5; 7068) · A2 -8.5 % (±2.9; 5078) · B -2.8 % (±3.5; 3517)
  - Markt 50–60 %: A1 -4.4 % (±2.6; 4639) · A2 -4.4 % (±2.9; 3669) · B -6.5 % (±3.6; 2383)
  - Markt 60–70 %: A1 -2.0 % (±2.8; 2635) · A2 -4.7 % (±3.3; 1921) · B -4.8 % (±3.9; 1365)
  - Markt 70–80 %: A1 -2.5 % (±3.2; 1304) · A2 -3.7 % (±3.7; 997) · B -6.5 % (±4.7; 630)
  - Markt 80–100 %: A1 -2.9 % (±3.2; 686) · A2 -2.0 % (±3.5; 515) · B +1.7 % (±4.0; 311)
- **Remis**
  - Markt 0–20 %: A1 -18.7 % (±6.6; 3563) · A2 -13.3 % (±7.6; 2802) · B -11.5 % (±10.6; 1852)
  - Markt 20–30 %: A1 -8.4 % (±2.0; 22649) · A2 -6.0 % (±2.5; 15938) · B -8.8 % (±3.0; 10737)
  - Markt 30–40 %: A1 -1.5 % (±5.4; 2722) · A2 -5.3 % (±7.1; 1515) · B -8.5 % (±7.4; 1341)
- **Auswärtssieg**
  - Markt 0–20 %: A1 -16.8 % (±5.5; 6639) · A2 -20.2 % (±6.3; 4954) · B -18.9 % (±7.3; 3251)
  - Markt 20–30 %: A1 -13.6 % (±3.4; 8392) · A2 -11.6 % (±4.0; 6102) · B -12.6 % (±4.9; 4068)
  - Markt 30–40 %: A1 -7.3 % (±3.0; 7146) · A2 -6.3 % (±3.7; 4801) · B -9.2 % (±4.3; 3447)
  - Markt 40–50 %: A1 -4.5 % (±3.5; 3722) · A2 -6.3 % (±4.4; 2363) · B -4.2 % (±4.9; 1860)
  - Markt 50–60 %: A1 -1.7 % (±4.3; 1697) · A2 -6.4 % (±5.1; 1172) · B -9.7 % (±6.5; 722)
  - Markt 60–70 %: A1 -4.9 % (±5.0; 823) · A2 -8.2 % (±6.1; 565) · B -8.4 % (±7.5; 376)
  - Markt 70–80 %: A1 -2.4 % (±5.7; 400) · A2 -4.4 % (±7.0; 279) · B -0.1 % (±9.0; 151)
- **Über 2,5**
  - Markt 30–40 %: A1 -9.3 % (±4.0; 3374) · A2 -12.0 % (±5.4; 1850) · B -0.9 % (±6.7; 1337)
  - Markt 40–50 %: A1 -8.4 % (±1.9; 11169) · A2 -6.9 % (±2.4; 7151) · B -2.4 % (±3.1; 4410)
  - Markt 50–60 %: A1 -6.1 % (±1.7; 10719) · A2 -6.7 % (±1.9; 7886) · B -4.9 % (±2.5; 4873)
  - Markt 60–70 %: A1 -4.6 % (±2.5; 3331) · A2 -2.7 % (±2.7; 2775) · B -5.3 % (±2.9; 2470)
  - Markt 70–80 %: A1 -3.7 % (±4.9; 563) · A2 -1.2 % (±5.0; 512) · B -1.2 % (±4.6; 603)
- **Unter 2,5**
  - Markt 20–30 %: A1 -14.3 % (±12.0; 563) · A2 -20.6 % (±12.2; 512) · B -21.3 % (±11.3; 604)
  - Markt 30–40 %: A1 -10.5 % (±4.1; 3331) · A2 -14.0 % (±4.5; 2775) · B -10.2 % (±4.8; 2470)
  - Markt 40–50 %: A1 -7.0 % (±2.0; 10572) · A2 -6.0 % (±2.3; 7910) · B -7.4 % (±2.9; 4839)
  - Markt 50–60 %: A1 -4.7 % (±1.6; 11316) · A2 -7.0 % (±2.1; 7127) · B -8.7 % (±2.6; 4444)
  - Markt 60–70 %: A1 -5.3 % (±2.5; 3374) · A2 -4.3 % (±3.4; 1850) · B -9.8 % (±4.0; 1337)
- **Beide treffen – Ja**
  - Markt 30–40 %: A1 +1.0 % (±7.4; 1034) · A2 -3.5 % (±8.4; 772) · B -3.4 % (±10.7; 487)
  - Markt 40–50 %: A1 -6.0 % (±1.9; 10605) · A2 -4.4 % (±2.5; 6260) · B -3.9 % (±3.4; 3530)
  - Markt 50–60 %: A1 -5.3 % (±1.5; 13904) · A2 -5.6 % (±1.7; 9930) · B -5.6 % (±2.1; 6637)
  - Markt 60–70 %: A1 -7.0 % (±2.7; 3121) · A2 -4.9 % (±2.7; 2895) · B -5.8 % (±2.7; 2952)
- **Beide treffen – Nein**
  - Markt 30–40 %: A1 -7.1 % (±4.2; 3121) · A2 -10.7 % (±4.3; 2895) · B -9.8 % (±4.3; 2952)
  - Markt 40–50 %: A1 -8.4 % (±1.7; 13922) · A2 -7.7 % (±2.0; 9948) · B -9.5 % (±2.5; 6425)
  - Markt 50–60 %: A1 -7.8 % (±1.7; 10587) · A2 -10.2 % (±2.2; 6242) · B -9.9 % (±2.9; 3742)
  - Markt 60–70 %: A1 -11.8 % (±4.7; 1034) · A2 -9.4 % (±5.4; 772) · B -10.0 % (±6.7; 487)
- **Über 1,5**
  - Markt 60–70 %: A1 -4.3 % (±1.7; 6108) · A2 -5.4 % (±2.4; 3170) · B -3.7 % (±3.0; 2009)
  - Markt 70–80 %: A1 -4.1 % (±0.9; 15402) · A2 -5.2 % (±1.1; 10183) · B -5.9 % (±1.4; 6111)
  - Markt 80–100 %: A1 -3.1 % (±1.1; 6853) · A2 -3.5 % (±1.1; 6023) · B -5.1 % (±1.2; 5493)
- **Über 3,5**
  - Markt 0–20 %: A1 -24.0 % (±5.5; 3885) · A2 -18.6 % (±6.6; 2796) · B -14.7 % (±7.6; 2286)
  - Markt 20–30 %: A1 -15.4 % (±2.5; 13875) · A2 -11.6 % (±3.2; 8668) · B -14.4 % (±4.0; 5394)
  - Markt 30–40 %: A1 -11.1 % (±2.7; 8340) · A2 -11.7 % (±3.2; 5901) · B -12.9 % (±3.9; 4008)
  - Markt 40–50 %: A1 -7.4 % (±4.6; 2102) · A2 -6.6 % (±4.7; 1997) · B -11.7 % (±5.0; 1762)
  - Markt 50–60 %: A1 -16.3 % (±9.0; 408) · A2 +2.3 % (±10.0; 312) · B -0.3 % (±9.5; 345)
- **Unter 3,5**
  - Markt 40–50 %: A1 +3.4 % (±10.2; 390) · A2 -18.2 % (±11.3; 307) · B -12.7 % (±10.8; 346)
  - Markt 50–60 %: A1 -4.4 % (±3.7; 2120) · A2 -6.4 % (±3.7; 2002) · B -1.6 % (±4.0; 1761)
  - Markt 60–70 %: A1 -3.4 % (±1.5; 8340) · A2 -3.7 % (±1.8; 5901) · B -3.8 % (±2.2; 4008)
  - Markt 70–80 %: A1 -2.6 % (±0.9; 13875) · A2 -4.4 % (±1.2; 8668) · B -4.8 % (±1.5; 5394)
  - Markt 80–100 %: A1 -1.5 % (±1.4; 3885) · A2 -3.4 % (±1.7; 2796) · B -5.8 % (±1.9; 2286)
- **Marge je Liga** (Summe der Kehrwerte der Sieg-Quoten − 1, Mittel B) und Ertrag „Favorit blind“ (Sieg-Markt, Markt ≥ 60 %)
  - Ligen mit der kleinsten Marge: Italy Serie A 5.9 %, England Premier League 5.9 %, Spain La Liga 5.9 %, Germany Bundesliga 6.0 %, France Ligue 1 6.0 %, Netherlands Eredivisie 6.7 %, England Championship 6.8 %, Argentina Primera División 6.8 %
  - Ligen mit der größten Marge: Paraguay Division Profesional 10.3 %, Serbia SuperLiga 10.5 %, USA USL Championship 11.0 %, Lithuania A Lyga 11.5 %, Paraguay Division Intermedia 12.4 %
  - Drittel mit kleiner Marge, Heimsieg als Favorit (Markt ≥ 60 %): A1 -2.5 % (±2.9; 2020) · A2 -4.7 % (±3.4; 1462) · B -6.4 % (±4.3; 943)
  - Drittel mit kleiner Marge, Auswärtssieg als Favorit (Markt ≥ 60 %): A1 -3.6 % (±5.3; 626) · A2 -3.6 % (±6.9; 380) · B +1.6 % (±8.7; 227)
  - mittleres Drittel, Heimsieg als Favorit (Markt ≥ 60 %): A1 -2.1 % (±3.7; 1227) · A2 -2.4 % (±4.3; 920) · B -2.4 % (±5.2; 609)
  - mittleres Drittel, Auswärtssieg als Favorit (Markt ≥ 60 %): A1 -4.3 % (±7.2; 341) · A2 -10.1 % (±9.1; 224) · B -10.0 % (±11.9; 141)
  - Drittel mit großer Marge, Heimsieg als Favorit (Markt ≥ 60 %): A1 -2.1 % (±3.3; 1378) · A2 -4.4 % (±3.9; 1051) · B -3.5 % (±4.6; 754)
  - Drittel mit großer Marge, Auswärtssieg als Favorit (Markt ≥ 60 %): A1 -4.9 % (±6.4; 384) · A2 -8.4 % (±7.0; 333) · B -12.7 % (±8.7; 217)

### Teil 2 · Wissen neben dem Markt (Rechnung: Ergebnis ~ Markt + Zahlen)
„Gewichte“: Einfluss je Zahl neben dem Markt (* = größer als 2 Standardfehler). „Kante“: Wetten, bei denen die Rechnung eine um so viel zu hohe Quote sieht – Ertrag zur FootyStats-Quote.
- **nur die Zahl der Seite** (Heimsieg; Spiele A1 28947, A2 20329, B 13933)
  - Gewichte A1: Markt 1.01 · PPG-Abstand am Spielort +0.007
  - Gewichte A2: Markt 0.98 · PPG-Abstand am Spielort +0.008
  - Gewichte B: Markt 1.01 · PPG-Abstand am Spielort -0.026
  - eingestellt auf A1, geprüft auf A2: Log-Verlust Markt allein 0.6291 → mit Zahlen 0.6291 (besser um 0.0000) · Kante >0 %: zu wenige (6) · Kante >3 %: zu wenige (0) · Kante >6 %: zu wenige (0)
  - eingestellt auf A1, geprüft auf B: Log-Verlust Markt allein 0.6321 → mit Zahlen 0.6321 (schlechter um 0.0000) · Kante >0 %: zu wenige (19) · Kante >3 %: zu wenige (5) · Kante >6 %: zu wenige (5)
  - eingestellt auf A1+A2, geprüft auf B: Log-Verlust Markt allein 0.6320 → mit Zahlen 0.6321 (schlechter um 0.0000) · Kante >0 %: zu wenige (13) · Kante >3 %: zu wenige (5) · Kante >6 %: zu wenige (5)
- **Zahl der Seite + Wissen (xG, Glück, Schüsse, Rangliste, Form)** (Heimsieg; Spiele A1 28690, A2 20295, B 13933)
  - Gewichte A1: Markt 0.92 · PPG-Abstand am Spielort +0.031 · PPG-Abstand Saison -0.058 · Tordifferenz +0.061 · xG-Differenz +0.042 · Glück -0.061 · Schüsse aufs Tor +0.019 · Rangliste +0.014 · letzte 5 +0.035*
  - Gewichte A2: Markt 0.80 · PPG-Abstand am Spielort +0.003 · PPG-Abstand Saison -0.014 · Tordifferenz +0.018 · xG-Differenz +0.202 · Glück +0.022 · Schüsse aufs Tor -0.070 · Rangliste +0.017 · letzte 5 +0.014
  - Gewichte B: Markt 0.91 · PPG-Abstand am Spielort -0.081* · PPG-Abstand Saison +0.103 · Tordifferenz -0.196 · xG-Differenz +0.169 · Glück +0.144 · Schüsse aufs Tor -0.034 · Rangliste -0.001 · letzte 5 +0.002
  - eingestellt auf A1, geprüft auf A2: Log-Verlust Markt allein 0.6289 → mit Zahlen 0.6286 (besser um 0.0003) · Kante >0 %: 898 Wetten, Ertrag -0.2 % (±6.7) · Kante >3 %: 92 Wetten, Ertrag -11.7 % (±24.4) · Kante >6 %: zu wenige (8)
  - eingestellt auf A1, geprüft auf B: Log-Verlust Markt allein 0.6321 → mit Zahlen 0.6326 (schlechter um 0.0006) · Kante >0 %: 770 Wetten, Ertrag -8.9 % (±6.7) · Kante >3 %: 79 Wetten, Ertrag -3.7 % (±24.9) · Kante >6 %: zu wenige (17)
  - eingestellt auf A1+A2, geprüft auf B: Log-Verlust Markt allein 0.6320 → mit Zahlen 0.6324 (schlechter um 0.0004) · Kante >0 %: 552 Wetten, Ertrag -5.3 % (±8.3) · Kante >3 %: 64 Wetten, Ertrag -10.0 % (±29.3) · Kante >6 %: zu wenige (12)
- **nur die Zahl der Seite** (Auswärtssieg; Spiele A1 28947, A2 20329, B 13933)
  - Gewichte A1: Markt 1.01 · PPG-Abstand am Spielort -0.021
  - Gewichte A2: Markt 0.97 · PPG-Abstand am Spielort -0.025
  - Gewichte B: Markt 1.00 · PPG-Abstand am Spielort +0.024
  - eingestellt auf A1, geprüft auf A2: Log-Verlust Markt allein 0.5597 → mit Zahlen 0.5597 (besser um 0.0000) · Kante >0 %: zu wenige (9) · Kante >3 %: zu wenige (0) · Kante >6 %: zu wenige (0)
  - eingestellt auf A1, geprüft auf B: Log-Verlust Markt allein 0.5664 → mit Zahlen 0.5664 (schlechter um 0.0001) · Kante >0 %: zu wenige (21) · Kante >3 %: zu wenige (4) · Kante >6 %: zu wenige (2)
  - eingestellt auf A1+A2, geprüft auf B: Log-Verlust Markt allein 0.5663 → mit Zahlen 0.5664 (schlechter um 0.0001) · Kante >0 %: zu wenige (15) · Kante >3 %: zu wenige (5) · Kante >6 %: zu wenige (4)
- **Zahl der Seite + Wissen (xG, Glück, Schüsse, Rangliste, Form)** (Auswärtssieg; Spiele A1 28690, A2 20295, B 13933)
  - Gewichte A1: Markt 0.88 · PPG-Abstand am Spielort -0.036 · PPG-Abstand Saison +0.105* · Tordifferenz -0.164 · xG-Differenz -0.006 · Glück +0.072 · Schüsse aufs Tor -0.024 · Rangliste -0.045 · letzte 5 -0.014
  - Gewichte A2: Markt 0.83 · PPG-Abstand am Spielort -0.035 · PPG-Abstand Saison +0.028 · Tordifferenz -0.044 · xG-Differenz -0.159 · Glück +0.001 · Schüsse aufs Tor +0.034 · Rangliste +0.012 · letzte 5 -0.005
  - Gewichte B: Markt 0.94 · PPG-Abstand am Spielort +0.068 · PPG-Abstand Saison -0.090 · Tordifferenz +0.018 · xG-Differenz -0.050 · Glück -0.010 · Schüsse aufs Tor +0.075 · Rangliste -0.025 · letzte 5 -0.009
  - eingestellt auf A1, geprüft auf A2: Log-Verlust Markt allein 0.5599 → mit Zahlen 0.5597 (besser um 0.0003) · Kante >0 %: 698 Wetten, Ertrag -2.5 % (±7.7) · Kante >3 %: 94 Wetten, Ertrag -17.3 % (±21.6) · Kante >6 %: zu wenige (10)
  - eingestellt auf A1, geprüft auf B: Log-Verlust Markt allein 0.5664 → mit Zahlen 0.5670 (schlechter um 0.0006) · Kante >0 %: 525 Wetten, Ertrag -6.7 % (±9.1) · Kante >3 %: 101 Wetten, Ertrag -11.2 % (±24.6) · Kante >6 %: zu wenige (19)
  - eingestellt auf A1+A2, geprüft auf B: Log-Verlust Markt allein 0.5663 → mit Zahlen 0.5669 (schlechter um 0.0006) · Kante >0 %: 415 Wetten, Ertrag -5.6 % (±11.5) · Kante >3 %: 81 Wetten, Ertrag -12.9 % (±30.3) · Kante >6 %: zu wenige (21)
- **nur die Zahl der Seite** (Remis; Spiele A1 28947, A2 20329, B 13933)
  - Gewichte A1: Markt 1.06 · PPG-Abstand am Spielort +0.012
  - Gewichte A2: Markt 0.88 · PPG-Abstand am Spielort +0.005
  - Gewichte B: Markt 0.83 · PPG-Abstand am Spielort -0.011
  - eingestellt auf A1, geprüft auf A2: Log-Verlust Markt allein 0.5645 → mit Zahlen 0.5645 (schlechter um 0.0000) · Kante >0 %: zu wenige (32) · Kante >3 %: zu wenige (1) · Kante >6 %: zu wenige (0)
  - eingestellt auf A1, geprüft auf B: Log-Verlust Markt allein 0.5611 → mit Zahlen 0.5611 (schlechter um 0.0000) · Kante >0 %: 65 Wetten, Ertrag -25.9 % (±35.4) · Kante >3 %: zu wenige (11) · Kante >6 %: zu wenige (4)
  - eingestellt auf A1+A2, geprüft auf B: Log-Verlust Markt allein 0.5610 → mit Zahlen 0.5610 (schlechter um 0.0000) · Kante >0 %: 87 Wetten, Ertrag +35.0 % (±119.6) · Kante >3 %: zu wenige (12) · Kante >6 %: zu wenige (6)
- **Zahl der Seite + Wissen (xG, Glück, Schüsse, Rangliste, Form)** (Remis; Spiele A1 28690, A2 20295, B 13933)
  - Gewichte A1: Markt 1.07 · PPG-Abstand am Spielort -0.001 · PPG-Abstand Saison -0.040 · Tordifferenz +0.099 · xG-Differenz -0.052 · Glück -0.007 · Schüsse aufs Tor +0.003 · Rangliste +0.026 · letzte 5 -0.027
  - Gewichte A2: Markt 0.86 · PPG-Abstand am Spielort +0.037 · PPG-Abstand Saison -0.016 · Tordifferenz +0.032 · xG-Differenz -0.061 · Glück -0.029 · Schüsse aufs Tor +0.044 · Rangliste -0.020 · letzte 5 -0.011
  - Gewichte B: Markt 0.81 · PPG-Abstand am Spielort +0.030 · PPG-Abstand Saison -0.037 · Tordifferenz +0.208 · xG-Differenz -0.138 · Glück -0.153 · Schüsse aufs Tor -0.038 · Rangliste +0.030 · letzte 5 +0.006
  - eingestellt auf A1, geprüft auf A2: Log-Verlust Markt allein 0.5645 → mit Zahlen 0.5647 (schlechter um 0.0002) · Kante >0 %: 469 Wetten, Ertrag -3.0 % (±14.3) · Kante >3 %: 60 Wetten, Ertrag +5.1 % (±44.1) · Kante >6 %: zu wenige (5)
  - eingestellt auf A1, geprüft auf B: Log-Verlust Markt allein 0.5611 → mit Zahlen 0.5614 (schlechter um 0.0002) · Kante >0 %: 327 Wetten, Ertrag +7.9 % (±34.8) · Kante >3 %: 56 Wetten, Ertrag -35.1 % (±35.2) · Kante >6 %: zu wenige (7)
  - eingestellt auf A1+A2, geprüft auf B: Log-Verlust Markt allein 0.5610 → mit Zahlen 0.5610 (schlechter um 0.0001) · Kante >0 %: 190 Wetten, Ertrag +20.8 % (±57.7) · Kante >3 %: zu wenige (21) · Kante >6 %: zu wenige (10)
- **nur die Zahlen der Seite** (Über 2,5; Spiele A1 29301, A2 20326, B 13959)
  - Gewichte A1: Markt 0.99 · BTTS-Rang +0.026 · Über-2,5-Rang +0.014 · AVG Goals -0.007 · Gegentore Heim daheim -0.019 · Gegentore Gast auswärts +0.002
  - Gewichte A2: Markt 0.96 · BTTS-Rang -0.006 · Über-2,5-Rang +0.002 · AVG Goals +0.060 · Gegentore Heim daheim -0.047* · Gegentore Gast auswärts -0.028
  - Gewichte B: Markt 0.94 · BTTS-Rang +0.006 · Über-2,5-Rang -0.030 · AVG Goals +0.023 · Gegentore Heim daheim -0.028 · Gegentore Gast auswärts -0.017
  - eingestellt auf A1, geprüft auf A2: Log-Verlust Markt allein 0.6762 → mit Zahlen 0.6761 (besser um 0.0001) · Kante >0 %: zu wenige (8) · Kante >3 %: zu wenige (1) · Kante >6 %: zu wenige (0)
  - eingestellt auf A1, geprüft auf B: Log-Verlust Markt allein 0.6726 → mit Zahlen 0.6727 (schlechter um 0.0001) · Kante >0 %: 63 Wetten, Ertrag -18.6 % (±24.2) · Kante >3 %: zu wenige (13) · Kante >6 %: zu wenige (2)
  - eingestellt auf A1+A2, geprüft auf B: Log-Verlust Markt allein 0.6725 → mit Zahlen 0.6725 (schlechter um 0.0000) · Kante >0 %: 100 Wetten, Ertrag -18.6 % (±18.7) · Kante >3 %: zu wenige (13) · Kante >6 %: zu wenige (2)
- **Zahlen der Seite + Wissen (xG-Summe, schwächerer Angriff, Tore über xG, Stärke-Abstand)** (Über 2,5; Spiele A1 29025, A2 20292, B 13959)
  - Gewichte A1: Markt 0.98 · BTTS-Rang +0.026 · Über-2,5-Rang +0.013 · AVG Goals +0.001 · Gegentore Heim daheim -0.014 · Gegentore Gast auswärts +0.006 · xG-Summe +0.026 · Tore-Summe Saison -0.005 · schwächerer Angriff xG +0.004 · stärkere Abwehr xG -0.004 · Tore über xG -0.023 · Stärke-Abstand +0.006
  - Gewichte A2: Markt 0.91 · BTTS-Rang -0.005 · Über-2,5-Rang +0.004 · AVG Goals +0.043 · Gegentore Heim daheim -0.036 · Gegentore Gast auswärts -0.010 · xG-Summe +0.000 · Tore-Summe Saison -0.001 · schwächerer Angriff xG +0.041 · stärkere Abwehr xG +0.007 · Tore über xG -0.001 · Stärke-Abstand +0.026
  - Gewichte B: Markt 0.95 · BTTS-Rang +0.007 · Über-2,5-Rang -0.030 · AVG Goals +0.075 · Gegentore Heim daheim -0.050* · Gegentore Gast auswärts -0.043 · xG-Summe +0.004 · Tore-Summe Saison -0.020 · schwächerer Angriff xG -0.036 · stärkere Abwehr xG +0.030 · Tore über xG -0.025 · Stärke-Abstand +0.022
  - eingestellt auf A1, geprüft auf A2: Log-Verlust Markt allein 0.6761 → mit Zahlen 0.6763 (schlechter um 0.0002) · Kante >0 %: zu wenige (26) · Kante >3 %: zu wenige (2) · Kante >6 %: zu wenige (0)
  - eingestellt auf A1, geprüft auf B: Log-Verlust Markt allein 0.6726 → mit Zahlen 0.6725 (besser um 0.0002) · Kante >0 %: 269 Wetten, Ertrag -8.0 % (±11.1) · Kante >3 %: zu wenige (25) · Kante >6 %: zu wenige (8)
  - eingestellt auf A1+A2, geprüft auf B: Log-Verlust Markt allein 0.6726 → mit Zahlen 0.6724 (besser um 0.0002) · Kante >0 %: 362 Wetten, Ertrag -7.4 % (±9.8) · Kante >3 %: zu wenige (35) · Kante >6 %: zu wenige (6)
- **nur die Zahlen der Seite** (Beide treffen – Ja; Spiele A1 28811, A2 19971, B 13884)
  - Gewichte A1: Markt 0.86 · BTTS-Rang +0.027 · Über-2,5-Rang -0.007 · AVG Goals +0.016 · Gegentore Heim daheim -0.021 · Gegentore Gast auswärts -0.009
  - Gewichte A2: Markt 0.75 · BTTS-Rang +0.001 · Über-2,5-Rang -0.009 · AVG Goals +0.089* · Gegentore Heim daheim -0.028 · Gegentore Gast auswärts -0.021
  - Gewichte B: Markt 0.83 · BTTS-Rang +0.032 · Über-2,5-Rang -0.041 · AVG Goals +0.055 · Gegentore Heim daheim -0.044* · Gegentore Gast auswärts -0.017
  - eingestellt auf A1, geprüft auf A2: Log-Verlust Markt allein 0.6841 → mit Zahlen 0.6840 (besser um 0.0002) · Kante >0 %: zu wenige (16) · Kante >3 %: zu wenige (0) · Kante >6 %: zu wenige (0)
  - eingestellt auf A1, geprüft auf B: Log-Verlust Markt allein 0.6795 → mit Zahlen 0.6793 (besser um 0.0002) · Kante >0 %: 109 Wetten, Ertrag -6.1 % (±20.9) · Kante >3 %: zu wenige (24) · Kante >6 %: zu wenige (2)
  - eingestellt auf A1+A2, geprüft auf B: Log-Verlust Markt allein 0.6795 → mit Zahlen 0.6793 (besser um 0.0002) · Kante >0 %: 197 Wetten, Ertrag +2.5 % (±15.6) · Kante >3 %: zu wenige (37) · Kante >6 %: zu wenige (10)
- **Zahlen der Seite + Wissen (xG-Summe, schwächerer Angriff, Tore über xG, Stärke-Abstand)** (Beide treffen – Ja; Spiele A1 28579, A2 19956, B 13884)
  - Gewichte A1: Markt 0.81 · BTTS-Rang +0.023 · Über-2,5-Rang -0.008 · AVG Goals +0.027 · Gegentore Heim daheim -0.015 · Gegentore Gast auswärts -0.009 · xG-Summe +0.017 · Tore-Summe Saison -0.007 · schwächerer Angriff xG +0.024 · stärkere Abwehr xG +0.015 · Tore über xG -0.018 · Stärke-Abstand -0.003
  - Gewichte A2: Markt 0.71 · BTTS-Rang -0.003 · Über-2,5-Rang -0.008 · AVG Goals +0.086* · Gegentore Heim daheim -0.016 · Gegentore Gast auswärts -0.011 · xG-Summe -0.058 · Tore-Summe Saison -0.018 · schwächerer Angriff xG +0.079* · stärkere Abwehr xG +0.047 · Tore über xG +0.017 · Stärke-Abstand +0.021
  - Gewichte B: Markt 0.82 · BTTS-Rang +0.030 · Über-2,5-Rang -0.041 · AVG Goals +0.082 · Gegentore Heim daheim -0.058* · Gegentore Gast auswärts -0.035 · xG-Summe -0.007 · Tore-Summe Saison -0.015 · schwächerer Angriff xG +0.010 · stärkere Abwehr xG +0.055 · Tore über xG -0.013 · Stärke-Abstand +0.030
  - eingestellt auf A1, geprüft auf A2: Log-Verlust Markt allein 0.6841 → mit Zahlen 0.6845 (schlechter um 0.0003) · Kante >0 %: zu wenige (35) · Kante >3 %: zu wenige (1) · Kante >6 %: zu wenige (0)
  - eingestellt auf A1, geprüft auf B: Log-Verlust Markt allein 0.6795 → mit Zahlen 0.6792 (besser um 0.0003) · Kante >0 %: 460 Wetten, Ertrag +0.2 % (±9.7) · Kante >3 %: 64 Wetten, Ertrag -1.5 % (±28.7) · Kante >6 %: zu wenige (19)
  - eingestellt auf A1+A2, geprüft auf B: Log-Verlust Markt allein 0.6795 → mit Zahlen 0.6792 (besser um 0.0003) · Kante >0 %: 521 Wetten, Ertrag +1.7 % (±9.1) · Kante >3 %: 79 Wetten, Ertrag -7.3 % (±25.3) · Kante >6 %: zu wenige (19)
- **Zahlen der Seite + Wissen** (Unter 2,5; Spiele A1 29025, A2 20292, B 13959)
  - Gewichte A1: Markt 0.98 · BTTS-Rang -0.026 · Über-2,5-Rang -0.013 · AVG Goals -0.001 · Gegentore Heim daheim +0.014 · Gegentore Gast auswärts -0.006 · xG-Summe -0.026 · Tore-Summe Saison +0.005 · schwächerer Angriff xG -0.004 · stärkere Abwehr xG +0.004 · Tore über xG +0.023 · Stärke-Abstand -0.006
  - Gewichte A2: Markt 0.91 · BTTS-Rang +0.005 · Über-2,5-Rang -0.004 · AVG Goals -0.043 · Gegentore Heim daheim +0.036 · Gegentore Gast auswärts +0.010 · xG-Summe -0.000 · Tore-Summe Saison +0.001 · schwächerer Angriff xG -0.041 · stärkere Abwehr xG -0.007 · Tore über xG +0.001 · Stärke-Abstand -0.026
  - Gewichte B: Markt 0.95 · BTTS-Rang -0.007 · Über-2,5-Rang +0.030 · AVG Goals -0.075 · Gegentore Heim daheim +0.050* · Gegentore Gast auswärts +0.043 · xG-Summe -0.004 · Tore-Summe Saison +0.020 · schwächerer Angriff xG +0.036 · stärkere Abwehr xG -0.030 · Tore über xG +0.025 · Stärke-Abstand -0.022
  - eingestellt auf A1, geprüft auf A2: Log-Verlust Markt allein 0.6761 → mit Zahlen 0.6763 (schlechter um 0.0002) · Kante >0 %: 552 Wetten, Ertrag -2.2 % (±7.9) · Kante >3 %: zu wenige (39) · Kante >6 %: zu wenige (0)
  - eingestellt auf A1, geprüft auf B: Log-Verlust Markt allein 0.6726 → mit Zahlen 0.6725 (besser um 0.0002) · Kante >0 %: 125 Wetten, Ertrag +13.3 % (±16.6) · Kante >3 %: zu wenige (14) · Kante >6 %: zu wenige (2)
  - eingestellt auf A1+A2, geprüft auf B: Log-Verlust Markt allein 0.6726 → mit Zahlen 0.6724 (besser um 0.0002) · Kante >0 %: 90 Wetten, Ertrag +8.8 % (±20.4) · Kante >3 %: zu wenige (10) · Kante >6 %: zu wenige (2)
- **Zahlen der Seite + Wissen** (Beide treffen – Nein; Spiele A1 28579, A2 19956, B 13884)
  - Gewichte A1: Markt 0.81 · BTTS-Rang -0.023 · Über-2,5-Rang +0.008 · AVG Goals -0.027 · Gegentore Heim daheim +0.015 · Gegentore Gast auswärts +0.009 · xG-Summe -0.017 · Tore-Summe Saison +0.007 · schwächerer Angriff xG -0.024 · stärkere Abwehr xG -0.015 · Tore über xG +0.018 · Stärke-Abstand +0.003
  - Gewichte A2: Markt 0.71 · BTTS-Rang +0.003 · Über-2,5-Rang +0.008 · AVG Goals -0.086* · Gegentore Heim daheim +0.016 · Gegentore Gast auswärts +0.011 · xG-Summe +0.058 · Tore-Summe Saison +0.018 · schwächerer Angriff xG -0.079* · stärkere Abwehr xG -0.047 · Tore über xG -0.017 · Stärke-Abstand -0.021
  - Gewichte B: Markt 0.82 · BTTS-Rang -0.030 · Über-2,5-Rang +0.041 · AVG Goals -0.082 · Gegentore Heim daheim +0.058* · Gegentore Gast auswärts +0.035 · xG-Summe +0.007 · Tore-Summe Saison +0.015 · schwächerer Angriff xG -0.010 · stärkere Abwehr xG -0.055 · Tore über xG +0.013 · Stärke-Abstand -0.030
  - eingestellt auf A1, geprüft auf A2: Log-Verlust Markt allein 0.6841 → mit Zahlen 0.6845 (schlechter um 0.0003) · Kante >0 %: 237 Wetten, Ertrag -6.1 % (±14.1) · Kante >3 %: zu wenige (12) · Kante >6 %: zu wenige (1)
  - eingestellt auf A1, geprüft auf B: Log-Verlust Markt allein 0.6795 → mit Zahlen 0.6792 (besser um 0.0003) · Kante >0 %: 43 Wetten, Ertrag +6.7 % (±35.6) · Kante >3 %: zu wenige (4) · Kante >6 %: zu wenige (2)
  - eingestellt auf A1+A2, geprüft auf B: Log-Verlust Markt allein 0.6795 → mit Zahlen 0.6792 (besser um 0.0003) · Kante >0 %: zu wenige (29) · Kante >3 %: zu wenige (5) · Kante >6 %: zu wenige (2)

### Teil 3 · Einzelne Vermutungen als einfache Filter
**Sieg-Markt**
- **Heimteam mit Pech (Tore weit unter xG: Glück ≤ −0,5 je Spiel) – Heimsieg**
  - A1 2020/21–2022/23: 3511 · Treffer 36.1 % · Markt 34.6 % · Lücke +1.5 (±1.5) · Ertrag -3.9 % (±4.9)
  - A2 2023/24–2024/25: 2505 · Treffer 33.9 % · Markt 34.5 % · Lücke -0.6 (±1.8) · Ertrag -10.3 % (±5.6)
  - B 2025/26–2026/27: 1576 · Treffer 35.4 % · Markt 35.7 % · Lücke -0.3 (±2.3) · Ertrag -11.0 % (±6.9)
- **Gast mit Pech (Glück ≤ −0,5) – Auswärtssieg**
  - A1 2020/21–2022/23: 3422 · Treffer 22.6 % · Markt 22.9 % · Lücke -0.4 (±1.4) · Ertrag -13.9 % (±6.2)
  - A2 2023/24–2024/25: 2506 · Treffer 22.4 % · Markt 21.9 % · Lücke +0.5 (±1.6) · Ertrag -10.9 % (±8.2)
  - B 2025/26–2026/27: 1595 · Treffer 23.0 % · Markt 23.6 % · Lücke -0.6 (±2.0) · Ertrag -18.2 % (±8.5)
- **Heimteam mit Glück (Glück ≥ +0,5) – gegen das Heimteam: Auswärtssieg**
  - A1 2020/21–2022/23: 3476 · Treffer 21.7 % · Markt 21.4 % · Lücke +0.2 (±1.3) · Ertrag -14.7 % (±6.7)
  - A2 2023/24–2024/25: 2517 · Treffer 19.7 % · Markt 21.1 % · Lücke -1.4 (±1.5) · Ertrag -21.0 % (±7.7)
  - B 2025/26–2026/27: 1526 · Treffer 21.6 % · Markt 23.1 % · Lücke -1.4 (±2.1) · Ertrag -22.7 % (±8.8)
- **Gast mit Glück (Glück ≥ +0,5) – gegen den Gast: Heimsieg**
  - A1 2020/21–2022/23: 3518 · Treffer 32.2 % · Markt 32.0 % · Lücke +0.2 (±1.5) · Ertrag -11.2 % (±5.0)
  - A2 2023/24–2024/25: 2537 · Treffer 32.0 % · Markt 33.0 % · Lücke -1.0 (±1.8) · Ertrag -10.8 % (±6.2)
  - B 2025/26–2026/27: 1575 · Treffer 34.3 % · Markt 35.1 % · Lücke -0.8 (±2.3) · Ertrag -8.7 % (±7.5)
- **xG-Stärke: Heimteam xG-Differenz ≥ +0,5, Gast ≤ −0,3 – Heimsieg**
  - A1 2020/21–2022/23: 662 · Treffer 78.4 % · Markt 77.1 % · Lücke +1.3 (±3.2) · Ertrag -0.8 % (±4.2)
  - A2 2023/24–2024/25: 354 · Treffer 81.9 % · Markt 80.0 % · Lücke +1.9 (±4.1) · Ertrag +0.0 % (±5.2)
  - B 2025/26–2026/27: 346 · Treffer 78.3 % · Markt 77.1 % · Lücke +1.3 (±4.4) · Ertrag -1.6 % (±5.8)
- **… dasselbe und Quote ≥ 1,80**
  - A1 2020/21–2022/23: zu wenige (12)
  - A2 2023/24–2024/25: zu wenige (3)
  - B 2025/26–2026/27: zu wenige (7)
- **xG-Stärke: Gast xG-Differenz ≥ +0,5, Heimteam ≤ −0,3 – Auswärtssieg**
  - A1 2020/21–2022/23: 664 · Treffer 65.7 % · Markt 65.5 % · Lücke +0.2 (±3.6) · Ertrag -3.9 % (±5.7)
  - A2 2023/24–2024/25: 381 · Treffer 66.1 % · Markt 68.1 % · Lücke -1.9 (±4.6) · Ertrag -5.6 % (±7.4)
  - B 2025/26–2026/27: 340 · Treffer 61.5 % · Markt 63.5 % · Lücke -2.0 (±5.0) · Ertrag -7.6 % (±8.3)
- **Starkes Heimteam (PPG ≥ 2,00) UND xG-Differenz ≥ +0,5, Quote ≥ 1,80 – Heimsieg**
  - A1 2020/21–2022/23: 398 · Treffer 42.5 % · Markt 44.2 % · Lücke -1.8 (±4.9) · Ertrag -9.3 % (±10.9)
  - A2 2023/24–2024/25: 214 · Treffer 45.8 % · Markt 43.2 % · Lücke +2.6 (±6.7) · Ertrag +0.6 % (±15.7)
  - B 2025/26–2026/27: 209 · Treffer 49.8 % · Markt 43.8 % · Lücke +5.9 (±6.8) · Ertrag +5.7 % (±15.2)
- **Starkes Heimteam (PPG ≥ 2,00), aber xG-Differenz ≤ 0 („Schein-Stärke“), Quote ≥ 1,80 – Heimsieg**
  - A1 2020/21–2022/23: 923 · Treffer 37.6 % · Markt 38.5 % · Lücke -0.9 (±3.1) · Ertrag -9.8 % (±8.1)
  - A2 2023/24–2024/25: 810 · Treffer 36.4 % · Markt 39.2 % · Lücke -2.7 (±3.4) · Ertrag -14.4 % (±8.5)
  - B 2025/26–2026/27: 523 · Treffer 36.7 % · Markt 38.5 % · Lücke -1.8 (±4.2) · Ertrag -14.0 % (±10.3)
- **Hoher Favorit daheim (Markt ≥ 75 %) – Heimsieg**
  - A1 2020/21–2022/23: 1188 · Treffer 81.1 % · Markt 81.9 % · Lücke -0.7 (±2.2) · Ertrag -3.2 % (±2.7)
  - A2 2023/24–2024/25: 917 · Treffer 82.4 % · Markt 82.0 % · Lücke +0.5 (±2.5) · Ertrag -1.8 % (±3.0)
  - B 2025/26–2026/27: 552 · Treffer 83.2 % · Markt 82.3 % · Lücke +0.9 (±3.2) · Ertrag -1.5 % (±3.8)
- **Hoher Favorit auswärts (Markt ≥ 65 %) – Auswärtssieg**
  - A1 2020/21–2022/23: 873 · Treffer 75.0 % · Markt 73.1 % · Lücke +1.9 (±3.0) · Ertrag -0.1 % (±4.0)
  - A2 2023/24–2024/25: 613 · Treffer 70.3 % · Markt 73.2 % · Lücke -2.9 (±3.5) · Ertrag -7.1 % (±4.9)
  - B 2025/26–2026/27: 351 · Treffer 72.1 % · Markt 73.6 % · Lücke -1.5 (±4.6) · Ertrag -5.1 % (±6.4)
**Beide treffen**
- **BTTS-Rang ≥ 65 % – Ja, Quote ≥ 1,80**
  - A1 2020/21–2022/23: 1342 · Treffer 50.7 % · Markt 48.6 % · Lücke +2.1 (±2.7) · Ertrag -2.8 % (±5.3)
  - A2 2023/24–2024/25: 790 · Treffer 53.2 % · Markt 48.8 % · Lücke +4.3 (±3.5)* · Ertrag +1.6 % (±6.8)
  - B 2025/26–2026/27: 486 · Treffer 51.2 % · Markt 48.4 % · Lücke +2.8 (±4.5) · Ertrag -2.0 % (±8.7)
- **BTTS-Rang ≥ 65 % und schwächerer Angriff xG ≥ 1,20 – Ja, Quote ≥ 1,80**
  - A1 2020/21–2022/23: 808 · Treffer 52.6 % · Markt 48.9 % · Lücke +3.7 (±3.5)* · Ertrag +0.2 % (±6.7)
  - A2 2023/24–2024/25: 285 · Treffer 55.8 % · Markt 49.3 % · Lücke +6.5 (±5.9)* · Ertrag +5.9 % (±11.2)
  - B 2025/26–2026/27: 302 · Treffer 52.6 % · Markt 48.5 % · Lücke +4.1 (±5.7) · Ertrag +0.6 % (±11.0)
- **schwächerer Angriff xG ≥ 1,40 und beide Abwehren xG gegen ≥ 1,30 – Ja, Quote ≥ 1,70**
  - A1 2020/21–2022/23: 931 · Treffer 51.3 % · Markt 51.2 % · Lücke +0.2 (±3.3) · Ertrag -6.2 % (±6.0)
  - A2 2023/24–2024/25: 134 · Treffer 53.0 % · Markt 52.6 % · Lücke +0.4 (±8.6) · Ertrag -5.7 % (±15.4)
  - B 2025/26–2026/27: 487 · Treffer 46.4 % · Markt 51.3 % · Lücke -4.9 (±4.5)* · Ertrag -15.9 % (±8.2)
- **Ja blind, Quote ≥ 2,00**
  - A1 2020/21–2022/23: 6610 · Treffer 44.8 % · Markt 43.1 % · Lücke +1.7 (±1.2)* · Ertrag -4.5 % (±2.6)
  - A2 2023/24–2024/25: 3822 · Treffer 45.3 % · Markt 42.9 % · Lücke +2.4 (±1.6)* · Ertrag -3.7 % (±3.4)
  - B 2025/26–2026/27: 2140 · Treffer 44.9 % · Markt 42.4 % · Lücke +2.5 (±2.1)* · Ertrag -3.1 % (±4.7)
- **Ja blind, Quote 1,80–2,00**
  - A1 2020/21–2022/23: 9574 · Treffer 50.4 % · Markt 49.8 % · Lücke +0.6 (±1.0) · Ertrag -5.6 % (±1.9)
  - A2 2023/24–2024/25: 6248 · Treffer 51.2 % · Markt 49.9 % · Lücke +1.3 (±1.3)* · Ertrag -4.4 % (±2.4)
  - B 2025/26–2026/27: 3466 · Treffer 50.9 % · Markt 49.5 % · Lücke +1.4 (±1.7) · Ertrag -4.7 % (±3.2)
- **Nein blind, Quote ≥ 2,00**
  - A1 2020/21–2022/23: 11779 · Treffer 42.2 % · Markt 42.1 % · Lücke +0.1 (±0.9) · Ertrag -8.4 % (±2.0)
  - A2 2023/24–2024/25: 9254 · Treffer 42.1 % · Markt 41.7 % · Lücke +0.4 (±1.0) · Ertrag -8.0 % (±2.3)
  - B 2025/26–2026/27: 7200 · Treffer 39.6 % · Markt 40.0 % · Lücke -0.4 (±1.1) · Ertrag -10.5 % (±2.6)
- **Nein: ein Angriff schwach (xG ≤ 0,90) – Quote ≥ 1,70**
  - A1 2020/21–2022/23: 171 · Treffer 53.2 % · Markt 49.5 % · Lücke +3.7 (±7.6) · Ertrag +1.4 % (±14.7)
  - A2 2023/24–2024/25: 342 · Treffer 51.2 % · Markt 49.2 % · Lücke +1.9 (±5.4) · Ertrag -3.6 % (±10.3)
  - B 2025/26–2026/27: 44 · Treffer 50.0 % · Markt 49.6 % · Lücke +0.4 (±15.0) · Ertrag -6.4 % (±28.5)
**Tore**
- **AVG Goals ≥ 3,50 – Über 2,5, Quote ≥ 1,85**
  - A1 2020/21–2022/23: 84 · Treffer 48.8 % · Markt 47.7 % · Lücke +1.1 (±10.9) · Ertrag -3.8 % (±21.6)
  - A2 2023/24–2024/25: 57 · Treffer 45.6 % · Markt 47.8 % · Lücke -2.2 (±13.2) · Ertrag -10.7 % (±25.9)
  - B 2025/26–2026/27: 55 · Treffer 45.5 % · Markt 48.6 % · Lücke -3.1 (±13.5) · Ertrag -12.2 % (±26.0)
- **xG-Summe hoch (≥ 6,4 = je Team-Spiel 3,2) – Über 2,5, Quote ≥ 1,85**
  - A1 2020/21–2022/23: 61 · Treffer 50.8 % · Markt 47.8 % · Lücke +3.0 (±12.8) · Ertrag +1.2 % (±25.6)
  - A2 2023/24–2024/25: zu wenige (5)
  - B 2025/26–2026/27: 77 · Treffer 36.4 % · Markt 47.7 % · Lücke -11.3 (±11.4) · Ertrag -27.7 % (±21.9)
- **Tore weit über xG (≥ +1,0 in der Summe) – dagegen: Unter 2,5, Quote ≥ 1,85**
  - A1 2020/21–2022/23: 1102 · Treffer 37.9 % · Markt 38.0 % · Lücke -0.0 (±2.9) · Ertrag -10.3 % (±7.1)
  - A2 2023/24–2024/25: 2167 · Treffer 37.7 % · Markt 38.9 % · Lücke -1.2 (±2.1) · Ertrag -12.8 % (±4.9)
  - B 2025/26–2026/27: 448 · Treffer 31.7 % · Markt 32.1 % · Lücke -0.4 (±4.3) · Ertrag -17.0 % (±12.1)
- **Tore weit unter xG (≤ −1,0) – dafür: Über 2,5, Quote ≥ 1,85**
  - A1 2020/21–2022/23: 3115 · Treffer 42.0 % · Markt 41.5 % · Lücke +0.5 (±1.8) · Ertrag -7.2 % (±3.9)
  - A2 2023/24–2024/25: 549 · Treffer 40.1 % · Markt 40.9 % · Lücke -0.8 (±4.2) · Ertrag -10.0 % (±9.6)
  - B 2025/26–2026/27: 1870 · Treffer 44.2 % · Markt 40.3 % · Lücke +4.0 (±2.2)* · Ertrag +0.7 % (±5.3)
- **Über 1,5 als hoher Favorit (Markt ≥ 80 %)**
  - A1 2020/21–2022/23: 6853 · Treffer 83.0 % · Markt 83.7 % · Lücke -0.6 (±0.9) · Ertrag -3.1 % (±1.1)
  - A2 2023/24–2024/25: 6023 · Treffer 82.9 % · Markt 83.9 % · Lücke -0.9 (±0.9) · Ertrag -3.5 % (±1.1)
  - B 2025/26–2026/27: 5493 · Treffer 83.0 % · Markt 85.2 % · Lücke -2.2 (±1.0)* · Ertrag -5.1 % (±1.2)
- **Unter 3,5 als hoher Favorit (Markt ≥ 78 %)**
  - A1 2020/21–2022/23: 6045 · Treffer 81.6 % · Markt 81.3 % · Lücke +0.3 (±1.0) · Ertrag -2.2 % (±1.2)
  - A2 2023/24–2024/25: 3890 · Treffer 80.6 % · Markt 81.7 % · Lücke -1.0 (±1.2) · Ertrag -3.9 % (±1.5)
  - B 2025/26–2026/27: 3276 · Treffer 79.8 % · Markt 82.4 % · Lücke -2.6 (±1.3)* · Ertrag -6.1 % (±1.7)

### Teil 4 · Stabilität der Stellen, die in Teil 3 in allen drei Zeiträumen hielten
Festgelegt vor diesem Lauf: Die Kern-Regel bleibt bei den Zahlen aus Teil 3 (BTTS-Rang ≥ 65 %, schwächerer Angriff xG ≥ 1,20, Quote ≥ 1,80). Die Nachbarn zeigen nur, ob das Ergebnis an einer einzelnen Schwelle hängt.
- **Kern-Regel „Beide treffen – Ja“: BTTS-Rang ≥ 65 %, schwächerer Angriff xG ≥ 1,20, Quote ≥ 1,80**
  - wie festgelegt: A1 +0.2 % (±7; 808; Lücke +3.7*) · A2 +5.9 % (±11; 285; Lücke +6.5*) · B +0.6 % (±11; 302; Lücke +4.1) · **zusammen +1.5 % (±5.1; 1395; Lücke +4.4 ±2.7)**
  - je Spielzeit: 2020/21: +0.9 % (186) · 2021/22: +1.5 % (318) · 2022/23: -1.5 % (304) · 2023/24: +5.3 % (126) · 2024/25: +6.4 % (159) · 2025/26: +0.0 % (222) · 2026/27: +2.2 % (80)
  - je Liga (mindestens 25 Wetten): 22 Ligen, davon im Plus 11 · Brazil Serie A -2 % (141) · Portugal LigaPro -9 % (100) · Spain Segunda División +1 % (71) · Italy Serie B -7 % (66) · France Ligue 1 +8 % (61) · Argentina Primera División -1 % (61) · Spain La Liga +31 % (58) · Poland Ekstraklasa +5 % (56) · Chile Primera División -24 % (47) · England Championship -12 % (47) · England EFL League One -2 % (46) · Italy Serie A +3 % (37)
  - Zufallsprobe (4000-mal neu gezogen): Ertrag zusammen zwischen -3.6 % und +6.4 % (95 %); Anteil der Züge im Plus 72 %
  - Wetten je Jahr: rund 218 · mittlere Quote 1.91 · Treffer 53.3 % · nötige Quote für die Null 1.88
- **Nachbarn der Kern-Regel** (eine Schwelle verändert, die anderen wie festgelegt)
  - schwächerer Angriff xG ≥ 1.00: A1 -2.1 % (±5; 1273; Lücke +2.4) · A2 +3.5 % (±7; 669; Lücke +5.2*) · B -1.3 % (±9; 456; Lücke +3.2) · **zusammen -0.4 % (±3.9; 2398; Lücke +3.4 ±2.0)**
  - schwächerer Angriff xG ≥ 1.10: A1 -2.0 % (±6; 1112; Lücke +2.5) · A2 +3.8 % (±8; 515; Lücke +5.4*) · B -1.5 % (±10; 398; Lücke +3.1) · **zusammen -0.4 % (±4.3; 2025; Lücke +3.3 ±2.2)**
  - schwächerer Angriff xG ≥ 1.30: A1 +0.5 % (±9; 458; Lücke +3.7) · A2 +6.3 % (±18; 114; Lücke +6.8) · B -10.1 % (±14; 178; Lücke -1.5) · **zusammen -1.1 % (±7.0; 750; Lücke +3.0 ±3.6)**
  - schwächerer Angriff xG ≥ 1.40: A1 +0.2 % (±13; 210; Lücke +3.7) · A2 zu wenige (26) · B -14.8 % (±21; 85; Lücke -3.9) · **zusammen -5.4 % (±10.6; 321; Lücke +0.8 ±5.6)**
  - BTTS-Rang ≥ 55 %: A1 -3.4 % (±4; 2763; Lücke +1.8) · A2 -1.6 % (±6; 989; Lücke +2.8) · B -1.9 % (±6; 1117; Lücke +2.8) · **zusammen -2.7 % (±2.8; 4869; Lücke +2.3 ±1.4)**
  - BTTS-Rang ≥ 60 %: A1 +0.0 % (±5; 1608; Lücke +3.6*) · A2 +1.2 % (±8; 576; Lücke +4.4*) · B -0.6 % (±7; 647; Lücke +3.5) · **zusammen +0.1 % (±3.6; 2831; Lücke +3.7 ±1.9)**
  - BTTS-Rang ≥ 70 %: A1 -2.3 % (±10; 394; Lücke +2.5) · A2 +2.6 % (±16; 136; Lücke +4.9) · B -2.2 % (±17; 133; Lücke +2.7) · **zusammen -1.3 % (±7.4; 663; Lücke +3.0 ±3.9)**
  - Quote ≥ 1.70: A1 -4.0 % (±5; 1341; Lücke +1.3) · A2 +3.3 % (±8; 528; Lücke +5.2*) · B -4.3 % (±7; 617; Lücke +1.2) · **zusammen -2.5 % (±3.7; 2486; Lücke +2.1 ±2.0)**
  - Quote ≥ 1.75: A1 -3.1 % (±6; 976; Lücke +1.8) · A2 +1.2 % (±10; 352; Lücke +3.9) · B -0.6 % (±9; 430; Lücke +3.3) · **zusammen -1.7 % (±4.5; 1758; Lücke +2.6 ±2.4)**
  - Quote ≥ 1.85: A1 -3.0 % (±9; 497; Lücke +1.9) · A2 +20.2 % (±15; 158; Lücke +13.8*) · B +0.8 % (±13; 215; Lücke +4.3) · **zusammen +2.2 % (±6.7; 870; Lücke +4.7 ±3.4)**
  - Quote ≥ 1.90: A1 -2.5 % (±10; 401; Lücke +2.1) · A2 +20.9 % (±17; 131; Lücke +14.0*) · B +6.9 % (±16; 147; Lücke +7.5) · **zusammen +4.0 % (±7.7; 679; Lücke +5.6 ±3.8)**
  - Quote 1,80 bis unter 1,95: A1 -0.9 % (±8; 521; Lücke +3.2) · A2 +0.5 % (±13; 196; Lücke +3.8) · B +1.9 % (±13; 204; Lücke +4.8) · **zusammen +0.0 % (±6.1; 921; Lücke +3.7 ±3.3)**
  - Quote ab 1,95: A1 +2.2 % (±12; 287; Lücke +4.7) · A2 +17.8 % (±21; 89; Lücke +12.3*) · B -2.1 % (±21; 98; Lücke +2.8) · **zusammen +4.3 % (±9.4; 474; Lücke +5.8 ±4.6)**
  - ohne BTTS-Rang (nur schwächerer Angriff xG ≥ 1,20, Quote ≥ 1,80): A1 -4.0 % (±2; 8702; Lücke +1.6*) · A2 -0.9 % (±4; 3033; Lücke +3.3*) · B -1.6 % (±3; 3546; Lücke +2.9*) · **zusammen -2.8 % (±1.6; 15281; Lücke +2.2 ±0.8)**
  - ohne xG (nur BTTS-Rang ≥ 65 %, Quote ≥ 1,80): A1 -2.8 % (±5; 1342; Lücke +2.1) · A2 +1.6 % (±7; 790; Lücke +4.3*) · B -2.0 % (±9; 486; Lücke +2.8) · **zusammen -1.3 % (±3.8; 2618; Lücke +2.9 ±1.9)**
  - Gegenprobe: BTTS-Rang ≥ 65 %, aber schwächerer Angriff xG UNTER 1,20: A1 -8.3 % (±9; 519; Lücke -0.9) · A2 -0.6 % (±9; 502; Lücke +3.3) · B -6.2 % (±14; 184; Lücke +0.7) · **zusammen -4.8 % (±5.6; 1205; Lücke +1.1 ±2.9)**
  - statt xG: schwächerer Angriff TORE je Spiel ≥ 1,20: A1 +2.5 % (±9; 440; Lücke +4.9*) · A2 -0.1 % (±11; 284; Lücke +3.4) · B -12.5 % (±16; 139; Lücke -2.8) · **zusammen -0.7 % (±6.5; 863; Lücke +3.2 ±3.4)**
  - Kern-Regel und zusätzlich Über-2,5-Rang ≥ 65 % (PDF): A1 +1.3 % (±13; 211; Lücke +4.4) · A2 +9.4 % (±22; 73; Lücke +8.3) · B -14.0 % (±24; 62; Lücke -3.3) · **zusammen +0.2 % (±10.2; 346; Lücke +3.8 ±5.4)**
  - Kern-Regel und beide kassieren am Spielort ≥ 1,50 (PDF): A1 -9.2 % (±18; 107; Lücke -1.0) · A2 zu wenige (27) · B zu wenige (25) · **zusammen -5.7 % (±14.9; 159; Lücke +0.8 ±7.9)**
  - Kern-Regel, jedes Team mindestens 10 Saisonspiele: A1 +0.3 % (±7; 802; Lücke +3.8*) · A2 +5.9 % (±11; 285; Lücke +6.5*) · B +2.0 % (±11; 298; Lücke +4.8) · **zusammen +1.8 % (±5.1; 1385; Lücke +4.5 ±2.7)**
- **Regel 1 (Starkes Heimteam, PPG daheim ≥ 2,00, Quote ≥ 1,80, ohne Widerspruch) nach xG-Differenz des Heimteams**
  - alle (mit xG-Daten): A1 -4.9 % (±5; 2550; Lücke +0.6) · A2 -5.8 % (±5; 1970; Lücke +0.0) · B -6.2 % (±6; 1306; Lücke +0.7) · **zusammen -5.5 % (±3.1; 5826; Lücke +0.4 ±1.3)**
  - xG-Differenz ≤ 0 („Schein-Stärke“): A1 -9.4 % (±8; 847; Lücke -0.8) · A2 -15.0 % (±9; 758; Lücke -3.0) · B -12.1 % (±11; 485; Lücke -1.0) · **zusammen -12.1 % (±5.3; 2090; Lücke -1.7 ±2.1)**
  - xG-Differenz > 0: A1 -2.6 % (±6; 1703; Lücke +1.3) · A2 -0.1 % (±7; 1212; Lücke +1.9) · B -2.8 % (±8; 821; Lücke +1.7) · **zusammen -1.8 % (±3.8; 3736; Lücke +1.6 ±1.6)**
  - xG-Differenz ≥ +0,25: A1 -5.1 % (±7; 820; Lücke +0.9) · A2 +2.7 % (±10; 487; Lücke +3.9) · B +6.0 % (±11; 401; Lücke +5.4*) · **zusammen -0.2 % (±5.3; 1708; Lücke +2.8 ±2.4)**
  - xG-Differenz ≥ +0,50: A1 -9.4 % (±13; 246; Lücke -2.2) · A2 +3.9 % (±21; 117; Lücke +3.7) · B +14.3 % (±18; 140; Lücke +9.4*) · **zusammen +0.3 % (±9.6; 503; Lücke +2.4 ±4.4)**
  - xG-Differenz > 0 und Gast xG-Differenz < 0: A1 -3.7 % (±10; 393; Lücke +0.7) · A2 +4.3 % (±14; 254; Lücke +3.2) · B -4.6 % (±15; 179; Lücke +0.3) · **zusammen -1.5 % (±7.3; 826; Lücke +1.4 ±3.5)**
  - xG-Differenz > 0, Quote 1,80 bis unter 2,20: A1 -2.5 % (±6; 1006; Lücke +1.3) · A2 -1.9 % (±7; 761; Lücke +1.6) · B +2.5 % (±9; 481; Lücke +4.0) · **zusammen -1.2 % (±4.1; 2248; Lücke +2.0 ±2.1)**
  - xG-Differenz > 0 je Spielzeit: 2020/21: +4.8 % (466) · 2021/22: -7.7 % (579) · 2022/23: -3.5 % (658) · 2023/24: -6.5 % (583) · 2024/25: +5.9 % (629) · 2025/26: +0.7 % (591) · 2026/27: -11.7 % (230)
- **Regel 2 (Starkes Auswärtsteam, PPG auswärts ≥ 2,00, Quote ≥ 1,80, ohne Widerspruch) nach xG-Differenz des Gastes**
  - alle (mit xG-Daten): A1 -6.8 % (±8; 1111; Lücke -0.1) · A2 -6.1 % (±10; 716; Lücke +0.8) · B -14.1 % (±11; 449; Lücke -1.5) · **zusammen -8.0 % (±5.4; 2276; Lücke -0.1 ±2.0)**
  - xG-Differenz ≤ 0 („Schein-Stärke“): A1 -8.7 % (±19; 240; Lücke -0.2) · A2 -12.0 % (±28; 124; Lücke -1.3) · B -28.6 % (±27; 81; Lücke -4.4) · **zusammen -13.2 % (±13.6; 445; Lücke -1.3 ±4.3)**
  - xG-Differenz > 0: A1 -6.3 % (±9; 871; Lücke -0.1) · A2 -4.9 % (±10; 592; Lücke +1.2) · B -10.9 % (±12; 368; Lücke -0.9) · **zusammen -6.8 % (±5.8; 1831; Lücke +0.2 ±2.2)**
  - xG-Differenz > 0, Quote 1,80 bis unter 2,20: A1 -6.1 % (±10; 398; Lücke -0.6) · A2 -7.4 % (±13; 246; Lücke -1.0) · B -0.5 % (±16; 145; Lücke +2.9) · **zusammen -5.5 % (±7.0; 789; Lücke -0.1 ±3.6)**
  - xG-Differenz > 0, Quote unter 3,00: A1 -4.5 % (±8; 707; Lücke +0.3) · A2 -0.2 % (±10; 465; Lücke +2.2) · B -10.6 % (±12; 304; Lücke -1.2) · **zusammen -4.4 % (±5.7; 1476; Lücke +0.6 ±2.6)**
- **Regel 1 mit xG-Differenz > 0 nach Quote**
  - Quote 2,20 bis unter 3,00: A1 -3.6 % (±10; 560; Lücke +1.1) · A2 -3.5 % (±13; 354; Lücke +1.3) · B -12.6 % (±14; 269; Lücke -2.5) · **zusammen -5.6 % (±6.9; 1183; Lücke +0.3 ±2.8)**
  - Quote ab 3,00: A1 +0.8 % (±32; 137; Lücke +1.8) · A2 +26.7 % (±47; 97; Lücke +6.5) · B -1.6 % (±39; 71; Lücke +2.3) · **zusammen +8.5 % (±22.6; 305; Lücke +3.4 ±4.8)**
  - Quote unter 3,00: A1 -2.9 % (±5; 1566; Lücke +1.2) · A2 -2.4 % (±6; 1115; Lücke +1.5) · B -2.9 % (±8; 750; Lücke +1.7) · **zusammen -2.7 % (±3.6; 3431; Lücke +1.4 ±1.7)**
- **Heimfavorit mit xG-Stärke (jede Quote): Heimteam xG-Differenz ≥ a, Gast ≤ b – Heimsieg**
  - Heim ≥ +0.3, Gast ≤ +0.0: A1 -2.0 % (±3; 2868; Lücke +0.6) · A2 -4.0 % (±3; 1839; Lücke -0.5) · B -4.5 % (±4; 1359; Lücke -0.6) · **zusammen -3.2 % (±1.8; 6066; Lücke +0.0 ±1.2)**
  - Heim ≥ +0.5, Gast ≤ -0.3: A1 -0.8 % (±4; 662; Lücke +1.3) · A2 +0.0 % (±5; 354; Lücke +1.9) · B -1.6 % (±6; 346; Lücke +1.3) · **zusammen -0.8 % (±2.9; 1362; Lücke +1.5 ±2.2)**
  - Heim ≥ +0.5, Gast ≤ +0.0: A1 -1.7 % (±3; 1414; Lücke +0.6) · A2 -1.4 % (±4; 894; Lücke +0.9) · B -1.8 % (±5; 694; Lücke +1.1) · **zusammen -1.6 % (±2.2; 3002; Lücke +0.8 ±1.5)**
  - Heim ≥ +0.7, Gast ≤ -0.3: A1 -0.1 % (±5; 339; Lücke +1.6) · A2 +2.5 % (±6; 182; Lücke +3.8) · B -2.9 % (±7; 174; Lücke -0.1) · **zusammen -0.1 % (±3.4; 695; Lücke +1.7 ±2.8)**
  - Heim ≥ +0.7, Gast ≤ -0.5: A1 -2.6 % (±7; 150; Lücke -0.2) · A2 +0.8 % (±9; 63; Lücke +2.5) · B +2.5 % (±8; 83; Lücke +4.1) · **zusammen -0.4 % (±4.7; 296; Lücke +1.6 ±4.1)**
  - Heim ≥ +0,5, Gast ≤ −0,3, Quote ≥ 1,25: A1 -1.1 % (±7; 347; Lücke +1.3) · A2 +0.6 % (±10; 144; Lücke +2.6) · B -4.4 % (±10; 182; Lücke -0.6) · **zusammen -1.6 % (±4.9; 673; Lücke +1.1 ±3.5)**

## Gegenrechnung mit den Funktionen der Tagesliste (`e_test.py`, Abschnitt 9)
Gegenrechnung zu `e_suche.py` Teil 4: zwei getrennt geschriebene Rechnungen müssen dieselben Wetten finden.
- **Regel A · Beide treffen (Kern): BTTS-Rang ≥ 65 %, schwächerer Angriff xG ≥ 1,20, Quote ≥ 1,80**
  - A1 2020/21–2022/23: 808 Wetten · Treffer 52.6 % · Markt 48.9 % · Lücke +3.7 (±3.5) * · mittlere Quote 1.91 · Ertrag +0.2 % (±6.7)
  - A2 2023/24–2024/25: 285 Wetten · Treffer 55.8 % · Markt 49.3 % · Lücke +6.5 (±5.9) * · mittlere Quote 1.89 · Ertrag +5.9 % (±11.2)
  - B 2025/26–2026/27: 302 Wetten · Treffer 52.6 % · Markt 48.5 % · Lücke +4.1 (±5.7) · mittlere Quote 1.92 · Ertrag +0.6 % (±11.0)
  - zusammen: 1395 Wetten · Treffer 53.3 % · Markt 48.9 % · Lücke +4.4 (±2.7) * · mittlere Quote 1.91 · Ertrag +1.5 % (±5.1)
- **Regel B · Starkes Heimteam mit echter Stärke: PPG daheim ≥ 2,00, xG-Differenz > 0, Quote ≥ 1,80**
  - A1 2020/21–2022/23: 1703 Wetten · Treffer 44.6 % · Markt 43.3 % · Lücke +1.3 (±2.4) · mittlere Quote 2.30 · Ertrag -2.6 % (±5.6)
  - A2 2023/24–2024/25: 1212 Wetten · Treffer 45.7 % · Markt 43.8 % · Lücke +1.9 (±2.8) · mittlere Quote 2.27 · Ertrag -0.1 % (±6.9)
  - B 2025/26–2026/27: 821 Wetten · Treffer 44.6 % · Markt 42.8 % · Lücke +1.7 (±3.4) · mittlere Quote 2.30 · Ertrag -2.8 % (±7.9)
  - zusammen: 3736 Wetten · Treffer 44.9 % · Markt 43.4 % · Lücke +1.6 (±1.6) · mittlere Quote 2.29 · Ertrag -1.8 % (±3.8)
- **Beobachtung · Regel 1 ohne echte Stärke**
  - A1 2020/21–2022/23: 873 Wetten · Treffer 37.6 % · Markt 38.8 % · Lücke -1.3 (±3.2) · mittlere Quote 2.62 · Ertrag -10.6 % (±8.3)
  - A2 2023/24–2024/25: 762 Wetten · Treffer 37.0 % · Markt 39.7 % · Lücke -2.6 (±3.5) · mittlere Quote 2.60 · Ertrag -14.4 % (±8.7)
  - B 2025/26–2026/27: 487 Wetten · Treffer 37.8 % · Markt 38.9 % · Lücke -1.2 (±4.3) · mittlere Quote 2.59 · Ertrag -12.4 % (±10.6)
  - zusammen: 2122 Wetten · Treffer 37.4 % · Markt 39.1 % · Lücke -1.7 (±2.1) · mittlere Quote 2.61 · Ertrag -12.4 % (±5.2)
- **Beobachtung · Regel 2**
  - A1 2020/21–2022/23: 1121 Wetten · Treffer 37.8 % · Markt 38.1 % · Lücke -0.2 (±2.8) · mittlere Quote 2.81 · Ertrag -7.2 % (±7.8)
  - A2 2023/24–2024/25: 717 Wetten · Treffer 37.8 % · Markt 37.0 % · Lücke +0.8 (±3.5) · mittlere Quote 2.90 · Ertrag -6.3 % (±9.7)
  - B 2025/26–2026/27: 449 Wetten · Treffer 36.3 % · Markt 37.9 % · Lücke -1.5 (±4.5) · mittlere Quote 2.68 · Ertrag -14.1 % (±11.3)
  - zusammen: 2287 Wetten · Treffer 37.5 % · Markt 37.7 % · Lücke -0.2 (±2.0) · mittlere Quote 2.81 · Ertrag -8.3 % (±5.4)
- **Beobachtung · Regel 3 ohne Kern-Bedingung**
  - A1 2020/21–2022/23: 2286 Wetten · Treffer 54.5 % · Markt 54.2 % · Lücke +0.3 (±2.1) · mittlere Quote 1.74 · Ertrag -5.6 % (±3.6)
  - A2 2023/24–2024/25: 1770 Wetten · Treffer 54.5 % · Markt 53.9 % · Lücke +0.5 (±2.4) · mittlere Quote 1.75 · Ertrag -5.1 % (±4.2)
  - B 2025/26–2026/27: 1139 Wetten · Treffer 55.1 % · Markt 54.7 % · Lücke +0.4 (±2.9) · mittlere Quote 1.72 · Ertrag -5.7 % (±5.1)
  - zusammen: 5195 Wetten · Treffer 54.6 % · Markt 54.2 % · Lücke +0.4 (±1.4) · mittlere Quote 1.74 · Ertrag -5.5 % (±2.4)
- **Beobachtung · Regel 5**
  - A1 2020/21–2022/23: 84 Wetten · Treffer 48.8 % · Markt 47.7 % · Lücke +1.1 (±10.9) · mittlere Quote 1.98 · Ertrag -3.8 % (±21.6)
  - A2 2023/24–2024/25: 57 Wetten · Treffer 45.6 % · Markt 47.8 % · Lücke -2.2 (±13.2) · mittlere Quote 1.96 · Ertrag -10.7 % (±25.9)
  - B 2025/26–2026/27: 55 Wetten · Treffer 45.5 % · Markt 48.6 % · Lücke -3.1 (±13.5) · mittlere Quote 1.95 · Ertrag -12.2 % (±26.0)
  - zusammen: 196 Wetten · Treffer 46.9 % · Markt 48.0 % · Lücke -1.1 (±7.1) · mittlere Quote 1.97 · Ertrag -8.1 % (±14.0)
