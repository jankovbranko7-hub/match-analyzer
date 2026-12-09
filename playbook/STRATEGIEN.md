# Playbook – die 60 Strategien

Quelle: „The Ultimate Football Betting Playbook – 60 Proven Strategies to Beat the Bookies“ (PDF, 28 Seiten). Das PDF verweist eingangs auf den Dienst Inplayguru für viele der Strategien (Live-Statistik mit Alarm). Erzeugt von `playbook/katalog.py` aus `playbook/strategien.py` – nicht von Hand ändern.

Je Strategie steht zuerst, **was das PDF sagt** (sinngemäß auf Deutsch, Zahlen wie im PDF), dann **wie das Programm sie umsetzt**, **was offen bleibt** und **was der Test gegen die Vergangenheit ergab** (Stand 2026-12-09 22:07 UTC, 51874 Ligaspiele). Das PDF belegt keine seiner Aussagen mit Zahlen.

Von den 60 Strategien sind 35 vor dem Anpfiff prüfbar, 10 Live-Strategien mit nachbaubarem Teil, 1 eine reine Kombiwette und 14 mit diesen Daten nicht prüfbar.

## Festlegungen

Wo das PDF nur Worte benutzt, gilt im Programm eine Zahl. Sie wurde vor dem ersten Test gesetzt:

- „Starker / großer / dominanter Favorit“: Siegquote höchstens 1,50
- „Gute Form“: mindestens 2,00 Punkte pro Spiel in den letzten 5 Ligaspielen
- „Starker Angriff“ / „gute Torbilanz“: mindestens 1,50 Tore pro Spiel in den letzten 10 Ligaspielen (die Zahl nennt das PDF in Nr. 59)
- „Anfällige Abwehr“: mindestens 1,50 Gegentore pro Spiel in den letzten 10 Ligaspielen
- „Hohe Niederlage“: mit 3 oder mehr Toren Unterschied
- „Außenseiter“ ohne Zahl (Nr. 56): Siegquote mindestens 3,00
- „Oft“: Sieg mit Gegentor in mind. 4 von 10 · 2. Halbzeit verloren in mind. 5 von 10 · Muster der 1. Halbzeit in mind. 5 von 10 · Remis zur Pause und Sieg in mind. 3 von 10
- Schiedsrichter: mindestens 10 erfasste Spiele · Frühphase: Spieltag 1 bis 6 · Saisonende: höchstens 6 Restspiele · Europapokal „unter der Woche“: in den letzten 120 Stunden · „schnelles 2:0“: bis zur 25. Minute
- „Letzte 10 Spiele“: die letzten 10 Ligaspiele des Teams, heim und auswärts zusammen, über die Saisongrenze hinweg; wo das PDF nicht sagt, wessen Spiele gemeint sind, müssen beide Teams die Bedingung erfüllen

## Widersprüche im PDF

- **Nr. 25 gegen Nr. 55:** Nach einem Tor in den ersten 10 Minuten empfiehlt Nr. 25 Under 3.5/4.5, Nr. 55 Over 3.5/4.5.
- **Nr. 6 gegen Nr. 38:** Bekommt der Außenseiter Rot, empfiehlt Nr. 6 Over 1.5/2.5, Nr. 38 Under. Bekommt der Favorit Rot, nennt Nr. 6 BTTS, Nr. 38 Over.
- **Nr. 11 und Nr. 43** sind dieselbe Idee (Remis nach Quotenspanne) mit verschiedenen Spannen; **Nr. 3 und Nr. 41** dieselbe (Over 1.5 bei 9 von 10) mit verschiedenen Quotengrenzen; **Nr. 7 und Nr. 30** derselbe Auslöser (0:0 zur Pause, Heimfavorit) mit verschiedenen Linien.

## Tor-Strategien (1–10)

### 1. First Half Goal Machine

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Viele Ligen und Teams liefern verlässlich Tore in den ersten 45 Minuten; mit den richtigen Filtern Over 0.5 Tore in der 1. Halbzeit.

**PDF – so soll es gehen:**
- Quote für Over 0.5 Tore 1. HZ vor dem Spiel unter 1,35
- Historisch: 8/10+ Spiele mit Tor in der 1. HZ
- „Open play“-Ligen bevorzugen (Niederlande, Belgien, Skandinavien)

**PDF – Beispiel:** Ajax – PSV → Over 0.5 Tore 1. HZ  
**PDF – Tipp:** 2–3 Spiele mit hoher Trefferquote kombinieren.

**Umsetzung im Programm:** Quote Over 0.5 1. HZ < 1,35 und beide Teams je mind. 8 ihrer letzten 10 Ligaspiele mit Tor in der 1. HZ → Over 0.5 Tore 1. HZ. Zusätzlich als Kombi aus 2 und aus 3 Spielen desselben Tages. PDF-Ligen im Abo: Netherlands, Belgium, Norway, Sweden, Denmark.

**Offen / Einschränkung:** Das PDF sagt nicht, wessen 10 Spiele gemeint sind – Festlegung: beide Teams.

**Test:**
  - Over 0.5 Tore 1. HZ · alle Ligen: 5816 Wetten, 76,7 % Treffer, mittlere Quote 1,26, Gewinn je Wette -3,4 % (Bereich -4,7 % bis -2,0 %) – **nicht bestätigt**
  - Kombi: 2 Spiele · Kombiwette · alle Ligen: 2638 Wetten, 59,1 % Treffer, mittlere Quote 1,59, Gewinn je Wette -6,4 % (Bereich -9,4 % bis -3,5 %) – **nicht bestätigt**
  - Kombi: 3 Spiele · Kombiwette · alle Ligen: 1603 Wetten, 45,5 % Treffer, mittlere Quote 2,01, Gewinn je Wette -9,2 % (Bereich -14,2 % bis -4,3 %) – **nicht bestätigt**
  - Over 0.5 Tore 1. HZ · PDF-Ligen: 1407 Wetten, 78,3 % Treffer, mittlere Quote 1,25, Gewinn je Wette -2,4 % (Bereich -5,1 % bis +0,3 %) – **nicht bestätigt**

### 2. Late Goal Chase

*Live-Strategie – nur der nachbaubare Teil getestet (Trefferquote ohne Live-Quote)*

**PDF – Idee:** Spiele sehen oft späte Tore, vor allem wenn ein Team einem Ergebnis hinterherläuft: Over 0.5 Tore nach der 70. Minute.

**PDF – so soll es gehen:**
- Stand 0:0, 1:0 oder 0:1
- Viele Schüsse aufs Tor (8+ gesamt)
- Favorit führt noch nicht
- Quote für Over 0.5 Tore zu diesem Zeitpunkt meist 1,50–2,20

**PDF – Beispiel:** Liverpool 0:0 Aston Villa (70.) → Over 0.5 Tore  
**PDF – Tipp:** Am besten in Topligen mit Tiefe im Angriff.

**Umsetzung im Programm:** Stand nach 70 Minuten 0:0 oder der Außenseiter führt 1:0 → fällt danach noch ein Tor? Nur Trefferquote.

**Offen / Einschränkung:** Die Schüsse aufs Tor bis zur 70. Minute und die Live-Quote stehen nicht in den Daten – die Schuss-Bedingung ist ungeprüft.

**Test:**
  - noch ein Tor nach der 70. Minute · alle Ligen: 12675 Fälle, 53,3 % Treffer (alle Spiele: 55,7 %), nötige Quote 1,87 (vorsichtig 1,91); bei der PDF-Quote 1,50–2,20: -20,0 % bis +17,4 % je Wette

### 3. Over 1.5 Goals Banker

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Der „verlässlichste Markt“: Spiele finden, in denen mindestens 2 Tore fast sicher sind.

**PDF – so soll es gehen:**
- Quote Over 1.5 vor dem Spiel unter 1,30
- Trefferquote 90 %+ über die letzten 10 Spiele
- Gut für Systemwetten oder Kombis

**PDF – Beispiel:** Man City – Wolves → Over 1.5 Tore  
**PDF – Tipp:** Pokalfinals und Spiele mit geringer Intensität am Saisonende meiden.

**Umsetzung im Programm:** Quote Over 1.5 < 1,30 und beide Teams je mind. 9 ihrer letzten 10 Ligaspiele mit 2+ Toren → Over 1.5.

**Offen / Einschränkung:** Getestet werden nur Ligaspiele; „geringe Intensität am Saisonende“ ist nicht umgesetzt.

**Test:**
  - Over 1.5 · alle Ligen: 4124 Wetten, 81,7 % Treffer, mittlere Quote 1,17, Gewinn je Wette -5,0 % (Bereich -6,4 % bis -3,6 %) – **nicht bestätigt**

### 4. BTTS Banker

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Beide Teams treffen (BTTS) sei mit den richtigen Quotenfiltern vorhersagbar.

**PDF – so soll es gehen:**
- Quote zwischen 1,60 und 1,85 ist der „Sweet Spot“
- Teams mit starkem Angriff, aber anfälliger Abwehr
- Einseitige Spiele meiden, in denen der Außenseiter nicht trifft

**PDF – Beispiel:** Dortmund – Leverkusen → BTTS  
**PDF – Tipp:** Bundesliga und Eredivisie seien die besten BTTS-Ligen.

**Umsetzung im Programm:** Zwei Zeilen: (a) BTTS-Quote 1,60–1,85 und kein Favorit mit Quote ≤ 1,50; (b) zusätzlich beide Teams mit mind. 1,5 Toren und mind. 1,5 Gegentoren pro Spiel (letzte 10) → BTTS Ja. PDF-Ligen im Abo: Germany Bundesliga, Netherlands Eredivisie.

**Offen / Einschränkung:** „Stark“, „anfällig“ und „einseitig“ haben im PDF keine Zahl – siehe Festlegungen.

**Test:**
  - mit Angriff und Abwehr · BTTS Ja · alle Ligen: 271 Wetten, 59,0 % Treffer, mittlere Quote 1,67, Gewinn je Wette -1,4 % (Bereich -11,2 % bis +8,4 %) – **nicht bestätigt**
  - nur Quote · BTTS Ja · alle Ligen: 22014 Wetten, 54,3 % Treffer, mittlere Quote 1,73, Gewinn je Wette -6,5 % (Bereich -7,6 % bis -5,3 %) – **nicht bestätigt**
  - mit Angriff und Abwehr · BTTS Ja · PDF-Ligen: 22 Wetten, 45,5 % Treffer, mittlere Quote 1,68, Gewinn je Wette -24,6 % (Bereich -59,9 % bis +10,8 %) – **zu wenige Fälle**
  - nur Quote · BTTS Ja · PDF-Ligen: 645 Wetten, 53,6 % Treffer, mittlere Quote 1,68, Gewinn je Wette -9,5 % (Bereich -16,0 % bis -3,0 %) – **nicht bestätigt**

### 5. BTTS & Win Combo

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Mehrwert durch die Kombination aus BTTS und Sieg eines Teams.

**PDF – so soll es gehen:**
- Starke Heimfavoriten, die oft ein Gegentor bekommen
- Quote vor dem Spiel meist 2,50–4,00
- Teams mit dem Muster „Sieg, aber nicht zu null“

**PDF – Beispiel:** PSG Sieg & BTTS gegen Lyon  
**PDF – Tipp:** Am besten mit dominanten Teams in nationalen Ligen.

**Umsetzung im Programm:** Heimfavorit mit Quote ≤ 1,50, der mind. 4 seiner letzten 10 Ligaspiele mit Gegentor gewonnen hat → Sieg & BTTS. Nur Trefferquote, gemessen an der PDF-Quote 2,50–4,00.

**Offen / Einschränkung:** Die Daten führen keine Quote für „Sieg & BTTS“.

**Test:**
  - Sieg & BTTS · alle Ligen: 1524 Fälle, 36,7 % Treffer, nötige Quote 2,73 (vorsichtig 2,92); bei der PDF-Quote 2,50–4,00: -8,3 % bis +46,7 % je Wette

### 6. Red Card Goal Exploitation

*mit diesen Daten nicht prüfbar*

**PDF – Idee:** Ein Platzverweis erhöht oft die Torzahl, weil sich das Spiel öffnet.

**PDF – so soll es gehen:**
- Außenseiter bekommt Rot: Over 1.5/2.5
- Favorit bekommt Rot: BTTS wird wahrscheinlicher
- Schnell einsteigen, sobald sich die Quoten nach der Roten Karte gesetzt haben

**PDF – Beispiel:** Chelsea (11) – Fulham (10) → Over 2.5 Tore  
**PDF – Tipp:** Späte Rote Karten (80.+) meiden.

**Umsetzung im Programm:** Nicht getestet.

**Offen / Einschränkung:** Die Minute der Roten Karte und Live-Quoten stehen nicht in den Daten. Widerspruch im PDF: Nr. 38 sagt bei Rot für den Außenseiter „Under“, Nr. 6 sagt „Over“.

### 7. 0-0 HT Escape (Second-Half Goal System)

*Live-Strategie – nur der nachbaubare Teil getestet (Trefferquote ohne Live-Quote)*

**PDF – Idee:** Viele „ruhige“ erste Halbzeiten explodieren in der zweiten.

**PDF – so soll es gehen:**
- 0:0 zur Pause mit 6+ Schüssen aufs Tor
- Favorit spielt zu Hause
- Quote für Over 0.5 Tore 2. HZ meist 1,30–1,60

**PDF – Beispiel:** Arsenal – Brighton (0:0 zur Pause) → Over 0.5 Tore 2. HZ  
**PDF – Tipp:** Ideal zum Bauen von Live-Kombis.

**Umsetzung im Programm:** 0:0 zur Pause und das Heimteam ist Favorit → fällt in der 2. HZ ein Tor? Nur Trefferquote, gemessen an 1,30–1,60.

**Offen / Einschränkung:** Schüsse aufs Tor zur Pause stehen nicht in den Daten – diese Bedingung ist ungeprüft.

**Test:**
  - Over 0.5 Tore 2. HZ · alle Ligen: 10446 Fälle, 75,7 % Treffer (alle Spiele: 78,5 %), nötige Quote 1,32 (vorsichtig 1,34); bei der PDF-Quote 1,30–1,60: -1,6 % bis +21,1 % je Wette

### 8. Asian Goals Handicap

*mit diesen Daten nicht prüfbar*

**PDF – Idee:** Asiatische Torlinien geben mehr Sicherheit als klassisches Over/Under.

**PDF – so soll es gehen:**
- Linien wie O2.25, O2.75 erstatten einen Teil des Einsatzes, wenn die Torzahl „auf halbem Weg“ landet
- Gut für Spiele mit unberechenbarer Torstreuung
- Sicherer als reine O2.5-Wetten

**PDF – Beispiel:** Bayern – Mainz → Over 2.75 Tore  
**PDF – Tipp:** Asiatische Linien immer mit dem O/U-Markt vergleichen.

**Umsetzung im Programm:** Nicht getestet.

**Offen / Einschränkung:** Das ist eine Wahl der Wettart, keine Auswahlregel für Spiele; die Daten führen keine asiatischen Torlinien. Sachlich: Over 2.25 verliert bei 2 Toren nur den halben Einsatz, Over 2.75 gewinnt bei 3 Toren nur halb – dafür ist die Quote entsprechend niedriger oder höher. Ein Vorteil entsteht dadurch nicht von selbst.

### 9. Team Goals Overs

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Einzelne Teams auf 2+ oder 3+ Tore spielen.

**PDF – so soll es gehen:**
- Starke Heimfavoriten in guter Form
- Hohe Angriffswerte (xG, Schüsse aufs Tor)
- Nützlich, wenn der O/U-Markt des Spiels riskant aussieht

**PDF – Beispiel:** Real Madrid Over 2.5 Teamtore gegen Getafe  
**PDF – Tipp:** In torarmen Ligen meiden (z. B. Ligue 1).

**Umsetzung im Programm:** Heimfavorit ≤ 1,50 mit mind. 2,0 Punkten pro Spiel (letzte 5) und mind. 1,5 Toren pro Spiel (letzte 10) → Team Over 1.5 und Team Over 2.5. Nur Trefferquote.

**Offen / Einschränkung:** Keine Quote für Teamtore in den Daten; xG und Schüsse sind durch Tore pro Spiel ersetzt. Der Tipp „torarme Ligen meiden“ ist nicht umgesetzt.

**Test:**
  - Team Over 1.5 Tore · alle Ligen: 2834 Fälle, 72,6 % Treffer, nötige Quote 1,38 (vorsichtig 1,41)
  - Team Over 2.5 Tore · alle Ligen: 2834 Fälle, 46,0 % Treffer, nötige Quote 2,17 (vorsichtig 2,27)

### 10. Underdog Early Goal Angle

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Kleinere Teams starten oft aggressiv und bauen dann ab.

**PDF – so soll es gehen:**
- Außenseiter Over 0.5 Tore in der 1. HZ
- Am besten in Lokalderbys oder gegen die „Big 6“ auswärts („vs ‚big 6‘ away“)
- Nach historischen Schnellstart-Mustern suchen

**PDF – Beispiel:** Everton trifft in der 1. HZ gegen Liverpool  
**PDF – Tipp:** Nicht über das ganze Spiel halten – nur Märkte der 1. HZ.

**Umsetzung im Programm:** Gegner eines Favoriten ≤ 1,50; der Außenseiter hat in mind. 5 seiner letzten 10 Ligaspiele in der 1. HZ getroffen → Außenseiter trifft in der 1. HZ. Zwei Zeilen: Außenseiter zu Hause und Außenseiter auswärts. Nur Trefferquote.

**Offen / Einschränkung:** Das PDF lässt offen, ob das große Team oder der Außenseiter auswärts spielt – deshalb beide Zeilen (die zweite kam nach der Gegenprüfung dazu). Derbys erkennt das Programm nicht; keine Quote für diesen Markt in den Daten.

**Test:**
  - Außenseiter auswärts · Team trifft in der 1. HZ · alle Ligen: 2228 Fälle, 33,1 % Treffer, nötige Quote 3,02 (vorsichtig 3,21)
  - Außenseiter zu Hause · Team trifft in der 1. HZ · alle Ligen: 532 Fälle, 35,5 % Treffer, nötige Quote 2,81 (vorsichtig 3,17)

## Ergebnis-Strategien (11–20)

### 11. Draw Predictor (Odds 2.8–3.5)

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Das Remis sei eines der „vorhersagbarsten“ Ergebnisse, wenn man nach der Quote filtert.

**PDF – so soll es gehen:**
- Remisquote vor dem Spiel zwischen 2,80 und 3,50 trifft „beständiger“
- Funktioniert gut in Ligen mit niedrigem Torschnitt (Frankreich, Portugal)
- Direkten Vergleich zur Bestätigung nutzen

**PDF – Beispiel:** Bologna – Torino → Remis  
**PDF – Tipp:** „Must-win“-Spiele am Saisonende meiden, weil die Teams auf Sieg spielen.

**Umsetzung im Programm:** Remisquote 2,80–3,50 → Remis. Dazu getrennt: nur Frankreich und Portugal. PDF-Ligen im Abo: France, Portugal.

**Offen / Einschränkung:** Die Bestätigung über den direkten Vergleich hat im PDF kein Maß und ist nicht umgesetzt, ebenso wenig der Tipp zu „Must-win“-Spielen.

**Test:**
  - Remis · alle Ligen: 26766 Wetten, 28,7 % Treffer, mittlere Quote 3,25, Gewinn je Wette -6,9 % (Bereich -8,6 % bis -5,1 %) – **nicht bestätigt**
  - Remis · PDF-Ligen: 2661 Wetten, 29,3 % Treffer, mittlere Quote 3,22, Gewinn je Wette -5,5 % (Bereich -11,0 % bis +0,1 %) – **nicht bestätigt**

### 12. Favourite Losing Comeback

*Live-Strategie – nur der nachbaubare Teil getestet (Trefferquote ohne Live-Quote)*

**PDF – Idee:** Große Teams drehen oft einen Rückstand, vor allem zu Hause.

**PDF – so soll es gehen:**
- Einstieg etwa in der 55.–65. Minute, wenn der Favorit zurückliegt
- Quote für das Comeback oft 2,50–5,00
- Auf hohen Ballbesitz und Schussübergewicht achten

**PDF – Beispiel:** Man City liegt in der 60. Minute 0:1 zurück → City Sieg  
**PDF – Tipp:** Am stärksten in Ligen, in denen Favoriten dominieren (Premier League, La Liga).

**Umsetzung im Programm:** Zwei Zeilen: (a) der Favorit (niedrigere Siegquote vor dem Spiel) liegt nach 60 Minuten zurück → gewinnt er noch? (b) dasselbe nur für starke Favoriten mit Quote ≤ 1,50 („big teams“). Nur Trefferquote, gemessen an 2,50–5,00. PDF-Ligen im Abo: England Premier League, Spain La Liga.

**Offen / Einschränkung:** Ballbesitz und Schüsse bis zur 60. Minute und die Live-Quote stehen nicht in den Daten. Zeile (b) kam nach dem ersten Testlauf dazu, um die für das PDF günstigere Lesart mitzuprüfen.

**Test:**
  - jeder Favorit · Sieg · alle Ligen: 11585 Fälle, 9,2 % Treffer, nötige Quote 10,82 (vorsichtig 11,45); bei der PDF-Quote 2,50–5,00: -76,9 % bis -53,8 % je Wette
  - starker Favorit · Sieg · alle Ligen: 972 Fälle, 20,5 % Treffer, nötige Quote 4,88 (vorsichtig 5,54); bei der PDF-Quote 2,50–5,00: -48,8 % bis +2,4 % je Wette
  - jeder Favorit · Sieg · PDF-Ligen: 537 Fälle, 12,3 % Treffer, nötige Quote 8,14 (vorsichtig 10,23); bei der PDF-Quote 2,50–5,00: -69,3 % bis -38,5 % je Wette
  - starker Favorit · Sieg · PDF-Ligen: 73 Fälle, 28,8 % Treffer, nötige Quote 3,48 (vorsichtig 5,09); bei der PDF-Quote 2,50–5,00: -28,1 % bis +43,8 % je Wette

### 13. Underdog Handicap Value (+1.5, +2.0)

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Außenseiter halten Spiele oft enger als erwartet.

**PDF – so soll es gehen:**
- +1.5/+2.0 Asian Handicap spielen
- Stark bei Mittelfeld gegen Top 4
- Der Außenseiter kassiert meist spät, deckt das Handicap aber trotzdem

**PDF – Beispiel:** Crystal Palace +1.5 gegen Arsenal  
**PDF – Tipp:** Perfekt in torarmen Ligen wie der Serie A.

**Umsetzung im Programm:** Gegner eines Favoriten ≤ 1,50 → Handicap +1.5 und +2.0. Nur Trefferquote (bei +2.0 mit „Einsatz zurück“). PDF-Ligen im Abo: Italy Serie A.

**Offen / Einschränkung:** Keine Handicap-Quoten in den Daten; „Mittelfeld gegen Top 4“ ist nicht als Bedingung umgesetzt.

**Test:**
  - Asian Handicap +1.5 · alle Ligen: 7676 Fälle, 52,9 % Treffer, nötige Quote 1,89 (vorsichtig 1,93)
  - Asian Handicap +2.0 · alle Ligen: 7676 Fälle, 66,5 % Treffer, nötige Quote 1,50 (vorsichtig 1,53)
  - Asian Handicap +1.5 · PDF-Ligen: 269 Fälle, 53,9 % Treffer, nötige Quote 1,86 (vorsichtig 2,09)
  - Asian Handicap +2.0 · PDF-Ligen: 269 Fälle, 69,0 % Treffer, nötige Quote 1,45 (vorsichtig 1,60)

### 14. Half-Time/Full-Time Flip

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Spiele, in denen der Führende zur Pause nicht immer gewinnt.

**PDF – so soll es gehen:**
- Teams mit schwachen zweiten Halbzeiten suchen
- HT/FT-„Flip“ (Team A zur Pause / Team B am Ende)
- Quote meist 15,0+

**PDF – Beispiel:** Southampton zur Pause / Gegner am Ende  
**PDF – Tipp:** Am besten bei sprunghaften Teams, die schnell starten, aber keine Tiefe haben.

**Umsetzung im Programm:** Team, das in mind. 5 seiner letzten 10 Ligaspiele die 2. HZ verloren hat → dieses Team führt zur Pause, der Gegner gewinnt. Nur Trefferquote, gemessen an 15,0.

**Offen / Einschränkung:** Keine HT/FT-Quoten in den Daten.

**Test:**
  - HT/FT: Team führt zur Pause, Gegner gewinnt · alle Ligen: 21967 Fälle, 3,1 % Treffer, nötige Quote 32,59 (vorsichtig 35,11); bei der PDF-Quote 15,00: -54,0 % je Wette

### 15. Home Fortress System

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Manche Teams sind zu Hause fast unschlagbar.

**PDF – so soll es gehen:**
- Klubs mit 70 %+ Heimsiegquote verfolgen
- Die Quoten seien in Kombis oft noch lohnend
- Mit Teamtor-Märkten kombinieren

**PDF – Beispiel:** Galatasaray Heimsieg  
**PDF – Tipp:** Türkei, Griechenland und Polen haben große „Heimfestungen“.

**Umsetzung im Programm:** Heimteam mit mind. 7 Siegen in den letzten 10 Heimspielen → Heimsieg. Dazu getrennt: nur Türkei, Griechenland, Polen. PDF-Ligen im Abo: Turkey, Greece, Poland.

**Offen / Einschränkung:** Das PDF nennt keinen Zeitraum für die 70 % – Festlegung: letzte 10 Heimspiele der Liga.

**Test:**
  - Sieg · alle Ligen: 7565 Wetten, 58,0 % Treffer, mittlere Quote 1,87, Gewinn je Wette -4,7 % (Bereich -6,7 % bis -2,6 %) – **nicht bestätigt**
  - Sieg · PDF-Ligen: 806 Wetten, 56,3 % Treffer, mittlere Quote 1,87, Gewinn je Wette -7,7 % (Bereich -14,1 % bis -1,4 %) – **nicht bestätigt**

### 16. Away Day Fade

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Manche Klubs spielen auswärts beständig unter ihrem Niveau.

**PDF – so soll es gehen:**
- Gegen schwache Auswärtsteams mit 20 % oder weniger Siegquote
- Heimsieg oder Remis spielen
- Mit Over 1.5 Teamtoren kombinieren

**PDF – Beispiel:** Everton zu Hause gegen Sheffield United  
**PDF – Tipp:** Reiseweg und kurze Pause für zusätzlichen Vorteil prüfen.

**Umsetzung im Programm:** Gast mit höchstens 2 Siegen in den letzten 10 Auswärtsspielen → Heimsieg oder Remis (1X); dazu Heimteam Over 1.5 Tore als Trefferquote.

**Offen / Einschränkung:** Reiseweg und kurze Pause (Tipp) sind nicht umgesetzt.

**Test:**
  - Doppelte Chance (Sieg oder Remis) · alle Ligen: 20024 Wetten, 74,5 % Treffer, mittlere Quote 1,29, Gewinn je Wette -6,0 % (Bereich -6,7 % bis -5,2 %) – **nicht bestätigt**
  - Team Over 1.5 Tore · alle Ligen: 20787 Fälle, 47,6 % Treffer, nötige Quote 2,10 (vorsichtig 2,13)

### 17. Market Overreaction Spotter

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Buchmacher korrigieren nach hohen Ergebnissen zu stark.

**PDF – so soll es gehen:**
- Ein Team verliert hoch → die Quote im nächsten Spiel ist aufgebläht
- Wert liegt beim Favoriten, der seine Form wiederfindet
- Gut für „Bounce-back“-Lagen

**PDF – Beispiel:** Chelsea verliert 0:4 → nächstes Spiel, Quote aufgebläht → Chelsea  
**PDF – Tipp:** Meiden, wenn Schlüsselspieler verletzt sind – dann ist es keine Überreaktion.

**Umsetzung im Programm:** Der Favorit des Spiels hat sein letztes Ligaspiel mit 3 oder mehr Toren Unterschied verloren → Sieg des Favoriten.

**Offen / Einschränkung:** Verletzungen kennt das Programm nicht.

**Test:**
  - Sieg · alle Ligen: 3067 Wetten, 47,0 % Treffer, mittlere Quote 2,03, Gewinn je Wette -8,7 % (Bereich -12,2 % bis -5,1 %) – **nicht bestätigt**

### 18. Double Chance Safety Net

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Weniger Risiko, weil zwei Ausgänge abgedeckt sind.

**PDF – so soll es gehen:**
- 1X oder X2 in umkämpften Spielen
- Gut in „außenseiterlastigen“ Spielen (underdog-heavy fixtures)
- Quoten von 1,25–1,70 sind gut für Kombis

**PDF – Beispiel:** Roma oder Remis (X2) auswärts bei Napoli  
**PDF – Tipp:** Sicherer als die Siegwette in engen Spielen.

**Umsetzung im Programm:** Doppelte Chance des Außenseiters (höhere Siegquote), wenn ihre Quote zwischen 1,25 und 1,70 liegt.

**Offen / Einschränkung:** Das PDF sagt nicht, welche Seite – nach dem Beispiel: die des Außenseiters.

**Test:**
  - Doppelte Chance (Sieg oder Remis) · alle Ligen: 21498 Wetten, 59,4 % Treffer, mittlere Quote 1,52, Gewinn je Wette -9,7 % (Bereich -10,7 % bis -8,7 %) – **nicht bestätigt**

### 19. Lay the Draw (Refined LTD)

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Klassische Strategie, „mit Daten verfeinert“: gegen das Remis wetten.

**PDF – so soll es gehen:**
- Remis vor dem Spiel „layen“, wenn der Favorit stark ist
- Ausstieg beim ersten Tor oder spät auscashen
- Am besten, wenn die Over-2.5-Quote vor dem Spiel kurz ist (< 1,60)

**PDF – Beispiel:** Barcelona – Villarreal → Lay Draw  
**PDF – Tipp:** Immer Ausstiegsregeln setzen – ein 0:0 nicht bis zum Ende laufen lassen.

**Umsetzung im Programm:** Favorit ≤ 1,50 und Over-2.5-Quote < 1,60 → „kein Remis“ (Doppelte Chance 12) bis zum Schlusspfiff.

**Offen / Einschränkung:** Der Ausstieg beim ersten Tor braucht eine Wettbörse und Live-Quoten – getestet ist nur die Wette ohne Ausstieg.

**Test:**
  - Doppelte Chance 12 (kein Remis) · alle Ligen: 2560 Wetten, 85,1 % Treffer, mittlere Quote 1,12, Gewinn je Wette -4,7 % (Bereich -6,2 % bis -3,1 %) – **nicht bestätigt**

### 20. Momentum-Based HT Result

*mit diesen Daten nicht prüfbar*

**PDF – Idee:** Mit Live-Daten auf das Halbzeit-Ergebnis setzen.

**PDF – so soll es gehen:**
- Die ersten 20 Minuten beobachten: Ballbesitz, Schüsse, Ecken
- Halbzeit-Ergebnis live bei Quoten von 1,50–2,20 spielen
- Starke Favoriten drücken oft vor der Pause

**PDF – Beispiel:** Bayern dominiert früh gegen Freiburg → Bayern Halbzeit-Sieg  
**PDF – Tipp:** Spiele mit niedrigem Tempo meiden, in denen beide tief stehen.

**Umsetzung im Programm:** Nicht getestet.

**Offen / Einschränkung:** Braucht Live-Statistik der ersten 20 Minuten und Live-Quoten; das PDF nennt keine Schwelle für „dominiert“.

## Live-Strategien (21–30)

### 21. Shots on Target Alert

*mit diesen Daten nicht prüfbar*

**PDF – Idee:** Hohes Schussvolumen führe „fast immer“ zu Toren.

**PDF – so soll es gehen:**
- 8+ Schüsse aufs Tor zusammen bis zur 60.–65. Minute
- Stand 0:0, 1:0 oder 0:1
- Over 1.5 oder Over 2.5 live spielen

**PDF – Beispiel:** AC Milan – Napoli → 9 Schüsse aufs Tor bis zur 65. → Over 2.5 Tore  
**PDF – Tipp:** Am besten in Angriffsligen (Bundesliga, Eredivisie).

**Umsetzung im Programm:** Nicht getestet.

**Offen / Einschränkung:** Schüsse aufs Tor nach Minuten und Live-Quoten stehen nicht in den Daten.

### 22. Corners-to-Goals Conversion

*Live-Strategie – nur der nachbaubare Teil getestet (Trefferquote ohne Live-Quote)*

**PDF – Idee:** Starker Eckendruck kündige ein Tor an.

**PDF – so soll es gehen:**
- 7+ Ecken in der 1. HZ oder 12+ insgesamt bis zur 70. Minute
- Starker Favorit drückt
- Over 0.5 oder Over 1.5 live

**PDF – Beispiel:** Liverpool – Brentford → 9 Ecken in der 1. HZ → Over 0.5 Tore 1. HZ  
**PDF – Tipp:** Mit Ballbesitz bestätigen, dass ein Team dominiert.

**Umsetzung im Programm:** Näherung: 7 oder mehr Ecken in der 1. HZ → fällt in der 2. HZ ein Tor? Nur Trefferquote, verglichen mit allen Spielen.

**Offen / Einschränkung:** Ecken nach Minuten (12+ bis zur 70.) und Live-Quoten stehen nicht in den Daten; das Beispiel des PDF (Wette noch in der 1. HZ) lässt sich nicht nachbauen.

**Test:**
  - Over 0.5 Tore 2. HZ · alle Ligen: 9491 Fälle, 80,7 % Treffer (alle Spiele: 78,5 %), nötige Quote 1,24 (vorsichtig 1,25)

### 23. xG Overperformance Fade

*mit diesen Daten nicht prüfbar*

**PDF – Idee:** Teams, die über ihren xG treffen, fallen irgendwann zurück.

**PDF – so soll es gehen:**
- Ein Team hat 2 Tore aus weniger als 0,5 xG gemacht: Under 3.5 live
- Quote oft 1,60–1,90
- Der Markt überschätze weitere Tore

**PDF – Beispiel:** Leicester 2:0 mit xG 0,4 → Under 3.5 Tore  
**PDF – Tipp:** Am besten, wenn ein Außenseiter gegen einen Stärkeren führt.

**Umsetzung im Programm:** Nicht getestet.

**Offen / Einschränkung:** xG zum Zeitpunkt der Tore und Live-Quoten stehen nicht in den Daten.

### 24. Momentum Swing Model

*mit diesen Daten nicht prüfbar*

**PDF – Idee:** Druckphasen im Spiel sagen das nächste Tor voraus.

**PDF – so soll es gehen:**
- Angriffe und Schüsse aufs Tor in 10-Minuten-Abschnitten verfolgen
- „Nächstes Tor“ auf das dominierende Team
- Quote meist 1,70–2,20

**PDF – Beispiel:** Roma unter starkem Druck gegen Lazio → Roma nächstes Tor  
**PDF – Tipp:** Für Live-Trader, die den Spielfluss verfolgen.

**Umsetzung im Programm:** Nicht getestet.

**Offen / Einschränkung:** Braucht Live-Statistik in 10-Minuten-Abschnitten; keine Schwelle im PDF.

### 25. Unders After Early Goal

*Live-Strategie – nur der nachbaubare Teil getestet (Trefferquote ohne Live-Quote)*

**PDF – Idee:** Frühe Tore blähen die O/U-Märkte auf – der Wert liege dann bei Under.

**PDF – so soll es gehen:**
- Tor in den ersten 10 Minuten
- Wird das Tempo langsamer: Under 3.5 oder 4.5
- Märkte überkompensieren den „Torrausch“

**PDF – Beispiel:** PSG trifft in der 3. Minute → Under 3.5 live  
**PDF – Tipp:** Meiden, wenn beide Teams aggressiv bleiben.

**Umsetzung im Programm:** Erstes Tor bis zur 10. Minute → bleibt das Spiel bei höchstens 3 (Under 3.5) bzw. 4 Toren (Under 4.5)? Nur Trefferquote.

**Offen / Einschränkung:** Keine Live-Quote; „Tempo wird langsamer“ ist nicht messbar. Widerspruch im PDF: Nr. 55 empfiehlt in derselben Lage Over 3.5/4.5.

**Test:**
  - Under 3.5 · alle Ligen: 10704 Fälle, 49,6 % Treffer (alle Spiele: 70,3 %), nötige Quote 2,02 (vorsichtig 2,06)
  - Under 4.5 · alle Ligen: 10704 Fälle, 71,6 % Treffer (alle Spiele: 85,3 %), nötige Quote 1,40 (vorsichtig 1,41)

### 26. Overreaction Odds Value

*Live-Strategie – nur der nachbaubare Teil getestet (Trefferquote ohne Live-Quote)*

**PDF – Idee:** Buchmacher überreagieren auf plötzliche Wendungen.

**PDF – so soll es gehen:**
- Rote Karte, VAR-Entscheidung oder schnelle Tore lassen die Quoten ausschlagen
- Die Gegenseite spielen
- Besonders stark in Tormärkten

**PDF – Beispiel:** Schnelles 2:0 → Under 4.5 zu erhöhter Quote  
**PDF – Tipp:** Geduld – auf den Höhepunkt der Überreaktion warten.

**Umsetzung im Programm:** Nur das Beispiel: ein Team führt bis zur 25. Minute 2:0 → bleibt das Spiel bei höchstens 4 Toren? Nur Trefferquote.

**Offen / Einschränkung:** Keine Live-Quote; Rot und VAR sind nicht nachbaubar; „schnell“ hat im PDF keine Zahl.

**Test:**
  - Under 4.5 · alle Ligen: 3319 Fälle, 53,8 % Treffer (alle Spiele: 85,3 %), nötige Quote 1,86 (vorsichtig 1,92)

### 27. Possession Domination System

*mit diesen Daten nicht prüfbar*

**PDF – Idee:** Extremer Ballbesitz führe oft zu späten Toren.

**PDF – so soll es gehen:**
- Favorit hat bis zur 60. Minute 70 %+ Ballbesitz
- Stand unentschieden oder Rückstand
- Over 1.5/2.5 oder Favorit auf Sieg

**PDF – Beispiel:** Barcelona 75 % Ballbesitz, 0:0 → Barça Sieg  
**PDF – Tipp:** Mit Ecken und Schüssen aufs Tor bestätigen.

**Umsetzung im Programm:** Nicht getestet.

**Offen / Einschränkung:** Ballbesitz bis zur 60. Minute und Live-Quoten stehen nicht in den Daten.

### 28. Lack of Shots Fade

*mit diesen Daten nicht prüfbar*

**PDF – Idee:** Manche Spiele kommen nie in Fahrt – dann auf Under setzen.

**PDF – so soll es gehen:**
- Unter 4 Schüsse aufs Tor bis zur Pause
- Beide Teams mit wenig xG und langsamem Ballbesitz
- Under 1.5/2.5

**PDF – Beispiel:** Burnley – Sheffield United (3 Schüsse aufs Tor zur Pause) → Under 1.5 Tore  
**PDF – Tipp:** Stark in torarmen Ligen wie der Ligue 1.

**Umsetzung im Programm:** Nicht getestet.

**Offen / Einschränkung:** Schüsse aufs Tor zur Pause und Live-Quoten stehen nicht in den Daten.

### 29. High Tempo Match Goals

*mit diesen Daten nicht prüfbar*

**PDF – Idee:** Spiele mit offenem Schlagabtausch explodieren oft spät.

**PDF – so soll es gehen:**
- 20+ Schüsse insgesamt bis zur 60. Minute
- Mehrere Gelbe Karten = Intensität
- Over 2.5/3.5 live

**PDF – Beispiel:** Leeds – Leicester → 22 Schüsse in der 65. → Over 3.5 Tore  
**PDF – Tipp:** In offenen Angriffsligen (Championship, Eredivisie).

**Umsetzung im Programm:** Nicht getestet.

**Offen / Einschränkung:** Schüsse bis zur 60. Minute und Live-Quoten stehen nicht in den Daten.

### 30. Second-Half Overload

*Live-Strategie – nur der nachbaubare Teil getestet (Trefferquote ohne Live-Quote)*

**PDF – Idee:** Ruhige erste Halbzeiten kippen oft in explosive zweite.

**PDF – so soll es gehen:**
- 0:0 zur Pause, aber 8+ Schüsse aufs Tor
- Favorit zu Hause mit starker Bank
- Over 1.5 Tore in der 2. HZ

**PDF – Beispiel:** Inter – Torino (0:0 zur Pause, 9 Schüsse aufs Tor) → Over 1.5 Tore 2. HZ  
**PDF – Tipp:** Die Stärke der Bank ist entscheidend.

**Umsetzung im Programm:** 0:0 zur Pause und das Heimteam ist Favorit → fallen in der 2. HZ zwei oder mehr Tore? Nur Trefferquote.

**Offen / Einschränkung:** Schüsse aufs Tor zur Pause, Bankstärke und Live-Quoten stehen nicht in den Daten.

**Test:**
  - Over 1.5 Tore 2. HZ · alle Ligen: 10446 Fälle, 41,8 % Treffer (alle Spiele: 45,3 %), nötige Quote 2,39 (vorsichtig 2,45)

## Ecken & Karten (31–40)

### 31. Early Corner Pressure

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Starke Favoriten sammeln früh Ecken, wenn sie auf ein Tor drücken.

**PDF – so soll es gehen:**
- Großer Heimfavorit mit 65 %+ Ballbesitz (vor dem Spiel)
- Erste 15 Minuten → 2+ Ecken
- Over 4.5 Ecken in der 1. HZ

**PDF – Beispiel:** Liverpool – Bournemouth → 3 Ecken in den ersten 12 Minuten → Over 4.5 Ecken 1. HZ  
**PDF – Tipp:** Am besten in Premier League, Champions League, Eredivisie.

**Umsetzung im Programm:** Nur der Teil vor dem Spiel: Heimfavorit ≤ 1,50 mit mind. 65 % Ballbesitz im Schnitt (letzte 10, mind. 5 davon erfasst) → Over 4.5 Ecken 1. HZ. Nur Trefferquote. Dazu getrennt: Premier League und Eredivisie. PDF-Ligen im Abo: England Premier League, Netherlands Eredivisie.

**Offen / Einschränkung:** Die Ecken der ersten 15 Minuten und eine Quote für Ecken der 1. HZ stehen nicht in den Daten.

**Test:**
  - Over 4.5 Ecken 1. HZ · alle Ligen: 354 Fälle, 60,7 % Treffer, nötige Quote 1,65 (vorsichtig 1,80)
  - Over 4.5 Ecken 1. HZ · PDF-Ligen: 34 Fälle, 82,4 % Treffer, nötige Quote 1,21 (vorsichtig 1,50)

### 32. Second-Half Corner Surge

*mit diesen Daten nicht prüfbar*

**PDF – Idee:** Teams im Rückstand drücken auf späte Ecken.

**PDF – so soll es gehen:**
- Favorit liegt in der 60. Minute zurück oder spielt unentschieden
- Schon 5+ Ecken im Spiel
- Over 9.5 oder Over 10.5 Ecken

**PDF – Beispiel:** Chelsea liegt in der 60. Minute 0:1 zurück → schon 6 Ecken → Over 10.5  
**PDF – Tipp:** Mit Schussdaten bestätigen, dass Druck da ist.

**Umsetzung im Programm:** Nicht getestet.

**Offen / Einschränkung:** Ecken nach Minuten und Live-Quoten stehen nicht in den Daten.

### 33. Asian Corners Handicap

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Der Markt unterschätze, wie deutlich Favoriten bei Ecken dominieren.

**PDF – so soll es gehen:**
- Großer Favorit zu Hause gegen ein schwächeres Team
- Favorit hat historisch im Schnitt +3,5 Ecken
- Ecken-Handicap −2.5/−3.5

**PDF – Beispiel:** Man City −3.5 Ecken gegen Burnley  
**PDF – Tipp:** Langfristig ein Ansatz mit positivem Erwartungswert („EV+“).

**Umsetzung im Programm:** Heimfavorit ≤ 1,50 mit einem Eckenverhältnis von mind. +3,5 pro Spiel (letzte 10, mind. 5 davon mit erfassten Ecken) → Ecken-Handicap −2.5 und −3.5. Nur Trefferquote.

**Offen / Einschränkung:** Keine Quote für Ecken-Handicaps in den Daten.

**Test:**
  - Ecken-Handicap −2.5 · alle Ligen: 1020 Fälle, 66,1 % Treffer, nötige Quote 1,51 (vorsichtig 1,58)
  - Ecken-Handicap −3.5 · alle Ligen: 1020 Fälle, 55,4 % Treffer, nötige Quote 1,81 (vorsichtig 1,91)

### 34. Cards in Derby Matches

*mit diesen Daten nicht prüfbar*

**PDF – Idee:** Intensität und Rivalität bringen mehr Verwarnungen.

**PDF – so soll es gehen:**
- Lokalderbys (Madrid, Rom, Istanbul)
- Auf die Linie 4+ Karten achten
- Over Karten spielen

**PDF – Beispiel:** Roma – Lazio Over 4.5 Karten  
**PDF – Tipp:** Die Neigung des Schiedsrichters ist sehr wichtig.

**Umsetzung im Programm:** Nicht getestet.

**Offen / Einschränkung:** Die Daten kennzeichnen keine Derbys, und Kartenquoten fehlen.

### 35. Referee Strictness Model

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Manche Schiedsrichter zeigen im Schnitt viele Karten.

**PDF – so soll es gehen:**
- Schiedsrichter mit im Schnitt 5,5+ Gelben Karten
- Over 4.5/5.5 Karten
- Gut in Serie A und La Liga

**PDF – Beispiel:** La-Liga-Schiedsrichter Hernández Hernández → Over 5.5 Karten  
**PDF – Tipp:** Schiedsrichter-Daten plus Derby = „Goldgrube“.

**Umsetzung im Programm:** Schiedsrichter mit mind. 10 erfassten Spielen und im Schnitt mind. 5,5 Gelben → Over 4.5 und Over 5.5 Karten. Nur Trefferquote. Dazu getrennt: Serie A und La Liga. PDF-Ligen im Abo: Italy Serie A, Spain La Liga.

**Offen / Einschränkung:** Keine Kartenquoten in den Daten. Der Schiedsrichter steht bei FootyStats oft erst kurz vor dem Spiel fest. Gezählt wird die Kartenzahl der Quelle; Buchmacher zählen Gelb-Rot teils anders.

**Test:**
  - Over 4.5 Karten · alle Ligen: 2235 Fälle, 68,8 % Treffer (alle Spiele: 47,0 %), nötige Quote 1,45 (vorsichtig 1,50)
  - Over 5.5 Karten · alle Ligen: 2235 Fälle, 54,0 % Treffer (alle Spiele: 31,7 %), nötige Quote 1,85 (vorsichtig 1,93)
  - Over 4.5 Karten · PDF-Ligen: 186 Fälle, 65,6 % Treffer (alle Spiele: 47,0 %), nötige Quote 1,52 (vorsichtig 1,71)
  - Over 5.5 Karten · PDF-Ligen: 186 Fälle, 48,4 % Treffer (alle Spiele: 31,7 %), nötige Quote 2,07 (vorsichtig 2,42)

### 36. Underdog Fouls Strategy

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Außenseiter verteidigen tief und foulen mehr.

**PDF – so soll es gehen:**
- Auswärts-Außenseiter gegen ein dominantes Heimteam
- Der Außenseiter bekommt die meisten Karten
- Quote oft 1,80–2,20

**PDF – Beispiel:** Burnley – Man City → Burnley meiste Karten  
**PDF – Tipp:** Funktioniert gut mit „Karten-Handicap“-Märkten.

**Umsetzung im Programm:** Gast bei einem Heimfavoriten ≤ 1,50 → der Gast bekommt mehr Karten als das Heimteam. Nur Trefferquote, gemessen an 1,80–2,20.

**Offen / Einschränkung:** Keine Quote in den Daten; bei gleich vielen Karten zählt die Wette hier als verloren.

**Test:**
  - Team bekommt die meisten Karten · alle Ligen: 6089 Fälle, 54,2 % Treffer, nötige Quote 1,85 (vorsichtig 1,89); bei der PDF-Quote 1,80–2,20: -2,5 % bis +19,2 % je Wette

### 37. Corner-to-Card Correlation

*mit diesen Daten nicht prüfbar*

**PDF – Idee:** Druck über Ecken → Fouls → Karten.

**PDF – so soll es gehen:**
- 6+ Ecken gegen ein Team bis zur 50. Minute
- Dieses Team bekommt die nächste Karte

**PDF – Beispiel:** Arsenal schnürt Brentford ein → Brentford nächste Karte  
**PDF – Tipp:** Funktioniert in Premier League und Champions-League-Gruppenphase.

**Umsetzung im Programm:** Nicht getestet.

**Offen / Einschränkung:** Ecken und Karten nach Minuten und Live-Quoten stehen nicht in den Daten.

### 38. Red Card Goal Explosion

*mit diesen Daten nicht prüfbar*

**PDF – Idee:** Rote Karten verändern das Tempo eines Spiels drastisch.

**PDF – so soll es gehen:**
- Over Tore, wenn der Favorit Rot bekommt
- Under, wenn der Außenseiter Rot bekommt

**PDF – Beispiel:** PSG Rot in der 30. Minute → Over 2.5; Außenseiter Rot → Under 3.5  
**PDF – Tipp:** Schnell sein, die Quoten bewegen sich rasch.

**Umsetzung im Programm:** Nicht getestet.

**Offen / Einschränkung:** Die Minute der Roten Karte und Live-Quoten stehen nicht in den Daten. Widerspruch im PDF: Nr. 6 sagt bei Rot für den Außenseiter „Over 1.5/2.5“.

### 39. First 15 Minutes Card Alert

*Live-Strategie – nur der nachbaubare Teil getestet (Trefferquote ohne Live-Quote)*

**PDF – Idee:** Frühe Karten geben den Ton für ein hitziges Spiel vor.

**PDF – so soll es gehen:**
- Karte in den ersten 15 Minuten
- Over 4.5/5.5 Karten

**PDF – Beispiel:** Gelb in der 7. Minute → Over 5.5 Karten  
**PDF – Tipp:** Besonders stark in lateinamerikanischen Ligen (Argentinien, Brasilien).

**Umsetzung im Programm:** Näherung: Karte in den ersten 10 Minuten → enden 5+ (Over 4.5) bzw. 6+ Karten (Over 5.5)? Nur Trefferquote, verglichen mit allen Spielen. PDF-Ligen im Abo: Argentina, Brazil.

**Offen / Einschränkung:** Die Daten kennen nur das Fenster 0–10 Minuten, nicht 0–15; keine Kartenquoten.

**Test:**
  - Over 4.5 Karten · alle Ligen: 6259 Fälle, 66,6 % Treffer (alle Spiele: 47,0 %), nötige Quote 1,50 (vorsichtig 1,53)
  - Over 5.5 Karten · alle Ligen: 6259 Fälle, 48,9 % Treffer (alle Spiele: 31,7 %), nötige Quote 2,04 (vorsichtig 2,10)
  - Over 4.5 Karten · PDF-Ligen: 469 Fälle, 77,4 % Treffer (alle Spiele: 47,0 %), nötige Quote 1,29 (vorsichtig 1,36)
  - Over 5.5 Karten · PDF-Ligen: 469 Fälle, 63,1 % Treffer (alle Spiele: 31,7 %), nötige Quote 1,58 (vorsichtig 1,70)

### 40. Corners + Goals Combo

*mit diesen Daten nicht prüfbar*

**PDF – Idee:** Viele Ecken gehen oft mit späten Toren einher.

**PDF – so soll es gehen:**
- 10+ Ecken bis zur 70. Minute
- Spiel noch eng
- Kombi Over 2.5 Tore + Over 12.5 Ecken

**PDF – Beispiel:** Spurs – Leeds → 11 Ecken bis zur 70. → Kombi  
**PDF – Tipp:** Für Kombis geeignet.

**Umsetzung im Programm:** Nicht getestet.

**Offen / Einschränkung:** Ecken nach Minuten und Live-Quoten stehen nicht in den Daten.

## Statistik vor dem Spiel (41–50)

### 41. Low Odds Banker (O1.5 Goals Pre-Match)

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Spiele finden, in denen Over 1.5 historisch zu 85 %+ eintritt.

**PDF – so soll es gehen:**
- Letzte 10 Spiele prüfen → 9/10 mit Over 1.5
- Quote meist 1,20–1,35
- 3–4 Picks zu einer Kombi verbinden

**PDF – Beispiel:** Ajax – Feyenoord Over 1.5 Tore  
**PDF – Tipp:** Perfekt für stetiges Wachstum der Bankroll.

**Umsetzung im Programm:** Beide Teams je mind. 9 ihrer letzten 10 Ligaspiele mit 2+ Toren und Quote Over 1.5 zwischen 1,20 und 1,35 → Over 1.5. Zusätzlich als Kombi aus 3 und aus 4 Spielen desselben Tages.

**Offen / Einschränkung:** Festlegung: beide Teams.

**Test:**
  - Over 1.5 · alle Ligen: 1811 Wetten, 76,7 % Treffer, mittlere Quote 1,25, Gewinn je Wette -4,5 % (Bereich -6,9 % bis -2,1 %) – **nicht bestätigt**
  - Kombi: 3 Spiele · Kombiwette · alle Ligen: 347 Wetten, 45,0 % Treffer, mittlere Quote 1,93, Gewinn je Wette -13,9 % (Bereich -24,0 % bis -3,8 %) – **nicht bestätigt**
  - Kombi: 4 Spiele · Kombiwette · alle Ligen: 203 Wetten, 33,0 % Treffer, mittlere Quote 2,39, Gewinn je Wette -21,8 % (Bereich -37,2 % bis -6,3 %) – **zu wenige Fälle**

### 42. Both Teams Score History Model

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Manche Teams landen beständig bei BTTS.

**PDF – so soll es gehen:**
- Beide Seiten 70 %+ BTTS in den letzten 10 Spielen
- Quote um 1,60–1,90
- Am besten in Deutschland und den Niederlanden

**PDF – Beispiel:** Borussia Mönchengladbach – Stuttgart BTTS  
**PDF – Tipp:** In Pokalspielen mit rotierten Kadern meiden.

**Umsetzung im Programm:** Beide Teams je mind. 7 ihrer letzten 10 Ligaspiele mit BTTS und BTTS-Quote 1,60–1,90 → BTTS Ja. Dazu getrennt: Deutschland und Niederlande. PDF-Ligen im Abo: Germany, Netherlands.

**Test:**
  - BTTS Ja · alle Ligen: 1656 Wetten, 56,3 % Treffer, mittlere Quote 1,71, Gewinn je Wette -4,2 % (Bereich -8,3 % bis -0,2 %) – **nicht bestätigt**
  - BTTS Ja · PDF-Ligen: 204 Wetten, 52,5 % Treffer, mittlere Quote 1,67, Gewinn je Wette -12,7 % (Bereich -24,1 % bis -1,2 %) – **zu wenige Fälle**

### 43. Draw Odds Identifier

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Buchmacher „signalisieren“ wahrscheinliche Remis mit bestimmten Quoten.

**PDF – so soll es gehen:**
- Remisquote vor dem Spiel zwischen 3,00 und 3,40
- Remis spielen oder beide Teams „layen“
- „Sehr profitabel“ in Serie A und Ligue 1

**PDF – Beispiel:** Torino – Bologna (Remisquote 3,25)  
**PDF – Tipp:** Mit Spielen niedriger Torerwartung kombinieren.

**Umsetzung im Programm:** Remisquote 3,00–3,40 → Remis. Dazu getrennt: Serie A und Ligue 1. PDF-Ligen im Abo: Italy Serie A, France Ligue 1.

**Offen / Einschränkung:** „Niedrige Torerwartung“ hat im PDF keine Zahl und ist nicht umgesetzt.

**Test:**
  - Remis · alle Ligen: 19806 Wetten, 28,6 % Treffer, mittlere Quote 3,23, Gewinn je Wette -7,8 % (Bereich -9,9 % bis -5,8 %) – **nicht bestätigt**
  - Remis · PDF-Ligen: 697 Wetten, 31,9 % Treffer, mittlere Quote 3,24, Gewinn je Wette +3,2 % (Bereich -8,1 % bis +14,4 %) – **nicht bestätigt**

### 44. Underdog Value Play

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Große Außenseiter seien vom Markt oft zu hoch quotiert.

**PDF – so soll es gehen:**
- Außenseiterquote 5,00+, aber in den letzten 5 Spielen ungeschlagen
- Wert bei +0.5 oder +1.0 Asian Handicap suchen

**PDF – Beispiel:** Real Sociedad +1.0 gegen Barcelona  
**PDF – Tipp:** Auf Teams mit starker Auswärtsbilanz achten.

**Umsetzung im Programm:** Außenseiter mit Siegquote ≥ 5,00, der seine letzten 5 Ligaspiele nicht verloren hat → +0.5 (= Doppelte Chance, mit Quote) und +1.0 (nur Trefferquote, mit „Einsatz zurück“).

**Offen / Einschränkung:** Für +1.0 führen die Daten keine Quote. Der Tipp „starke Auswärtsbilanz“ ist nicht umgesetzt.

**Test:**
  - Asian Handicap +1.0 · alle Ligen: 592 Fälle, 44,8 % Treffer, nötige Quote 2,23 (vorsichtig 2,49)
  - Doppelte Chance (Sieg oder Remis) · alle Ligen: 570 Wetten, 31,9 % Treffer, mittlere Quote 2,69, Gewinn je Wette -17,7 % (Bereich -28,1 % bis -7,2 %) – **nicht bestätigt**

### 45. League-Specific Trends

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Andere Ligen, andere Torkultur.

**PDF – so soll es gehen:**
- Eredivisie → viele Over 2.5
- Ligue 1 → viele Under
- Brasilien Serie A → viele Karten

**PDF – Beispiel:** AZ Alkmaar – Utrecht Over 2.5 Tore  
**PDF – Tipp:** Auf höchstens 2–3 Ligen spezialisieren.

**Umsetzung im Programm:** Jedes Spiel der Eredivisie → Over 2.5; jedes Spiel der Ligue 1 → Under 2.5; jedes Spiel der brasilianischen Serie A → Over 4.5 und Over 5.5 Karten (nur Trefferquote).

**Offen / Einschränkung:** Das PDF nennt keine Linie – Over/Under 2.5 und Karten Over 4.5/5.5 sind Festlegungen. Dass eine Liga torreich ist, weiß auch der Buchmacher – der Test zeigt, ob in der Quote noch etwas übrig bleibt.

**Test:**
  - Brasilien Serie A · Over 4.5 Karten · alle Ligen: 1517 Fälle, 60,9 % Treffer (alle Spiele: 47,0 %), nötige Quote 1,64 (vorsichtig 1,71)
  - Brasilien Serie A · Over 5.5 Karten · alle Ligen: 1517 Fälle, 45,7 % Treffer (alle Spiele: 31,7 %), nötige Quote 2,19 (vorsichtig 2,32)
  - Eredivisie · Over 2.5 · alle Ligen: 1058 Wetten, 61,7 % Treffer, mittlere Quote 1,57, Gewinn je Wette -4,3 % (Bereich -8,9 % bis +0,4 %) – **nicht bestätigt**
  - Ligue 1 · Under 2.5 · alle Ligen: 1035 Wetten, 46,2 % Treffer, mittlere Quote 2,12, Gewinn je Wette -5,1 % (Bereich -11,5 % bis +1,3 %) – **nicht bestätigt**

### 46. Travel & Fatigue Factor

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Teams tun sich nach langen Reisen oder engem Spielplan schwer.

**PDF – so soll es gehen:**
- Gegen Teams mit weniger als 3 Tagen Pause
- Auf Europapokal unter der Woche → Auswärtsspiel am Wochenende achten

**PDF – Beispiel:** AC Milan nach Champions League in England → Mühe in der Serie A  
**PDF – Tipp:** Auch in Südamerika wichtig (lange Flüge).

**Umsetzung im Programm:** Zwei Zeilen: (a) ein Team hatte weniger als 72 Stunden Pause, der Gegner nicht → Sieg des Gegners; (b) der Gast hatte in den letzten 5 Tagen ein Europapokalspiel, das Heimteam nicht → Heimsieg.

**Offen / Einschränkung:** Nationale Pokalspiele kennt die Quelle nicht – die Pause kann in Wahrheit kürzer sein. Reisewege sind nicht umgesetzt.

**Test:**
  - Europapokal, dann auswärts · Sieg · alle Ligen: 1247 Wetten, 25,9 % Treffer, mittlere Quote 4,43, Gewinn je Wette -19,3 % (Bereich -28,2 % bis -10,4 %) – **nicht bestätigt**
  - unter 3 Tage Pause · Sieg · alle Ligen: 3236 Wetten, 30,2 % Treffer, mittlere Quote 4,12, Gewinn je Wette -15,4 % (Bereich -20,8 % bis -10,0 %) – **nicht bestätigt**

### 47. Form Streak Exploitation

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Sieges- und Niederlagenserien tragen Schwung weiter.

**PDF – so soll es gehen:**
- Teams mit 4+ Siegen in Serie spielen
- Gegen Teams mit 4+ Niederlagen in Serie wetten
- Der Markt unterschätze psychologisches Momentum

**PDF – Beispiel:** Liverpool mit 5 Siegen in Serie → Sieg  
**PDF – Tipp:** Funktioniert besser zur Saisonmitte (15–30 Spiele gespielt).

**Umsetzung im Programm:** Zwei Zeilen: (a) Team mit 4+ Ligasiegen in Serie → Sieg; (b) Gegner eines Teams mit 4+ Liganiederlagen in Serie → Sieg. Trifft die Lage auf beide Teams zu, keine Wette.

**Offen / Einschränkung:** Die Einschränkung „Saisonmitte“ ist nicht umgesetzt.

**Test:**
  - 4+ Siege in Serie · Sieg · alle Ligen: 3017 Wetten, 53,5 % Treffer, mittlere Quote 2,13, Gewinn je Wette -5,5 % (Bereich -9,2 % bis -1,9 %) – **nicht bestätigt**
  - gegen 4+ Niederlagen in Serie · Sieg · alle Ligen: 2757 Wetten, 47,3 % Treffer, mittlere Quote 2,24, Gewinn je Wette -9,1 % (Bereich -13,1 % bis -5,0 %) – **nicht bestätigt**

### 48. Head-to-Head Specialists

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Manche Teams dominieren bestimmte Gegner.

**PDF – so soll es gehen:**
- Letzte 5 direkte Duelle → 4+ Siege einer Seite
- Dieses Team auf Sieg oder Asian Handicap

**PDF – Beispiel:** Real Madrid – Valencia (Dominanz Madrids)  
**PDF – Tipp:** Besonders nützlich in Derbys.

**Umsetzung im Programm:** Ein Team hat mind. 4 der letzten 5 direkten Ligaduelle gewonnen (Daten ab 2021) → Sieg dieses Teams.

**Offen / Einschränkung:** Nur Ligaduelle seit 2021; Paarungen mit weniger als 5 Duellen fallen heraus.

**Test:**
  - Sieg · alle Ligen: 5064 Wetten, 53,3 % Treffer, mittlere Quote 2,01, Gewinn je Wette -7,3 % (Bereich -10,0 % bis -4,6 %) – **nicht bestätigt**

### 49. Early Season Caution

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Die Märkte seien in den ersten 4–6 Wochen instabil.

**PDF – so soll es gehen:**
- In den ersten Runden kleiner setzen
- Auf Over-1.5-/BTTS-Banker konzentrieren
- Sich nicht auf „Form“ verlassen, die noch keine ist

**PDF – Beispiel:** 2. Spieltag Premier League → Arsenal Over 1.5 Tore statt Sieg  
**PDF – Tipp:** Auf stabile Daten warten, bevor voll gesetzt wird.

**Umsetzung im Programm:** Das Beispiel als Vergleich: Spieltag 1–6, Favorit ≤ 1,50 → einmal Sieg des Favoriten, einmal Over 1.5. Der Scanner markiert außerdem jedes Spiel der Spieltage 1–6.

**Offen / Einschränkung:** Im Kern eine Einsatzregel, keine Auswahlregel.

**Test:**
  - Favorit auf Sieg (zum Vergleich) · Sieg · alle Ligen: 1498 Wetten, 74,0 % Treffer, mittlere Quote 1,34, Gewinn je Wette -2,2 % (Bereich -5,2 % bis +0,8 %) – **nicht bestätigt**
  - Over 1.5 statt Sieg · Over 1.5 · alle Ligen: 1441 Wetten, 82,2 % Treffer, mittlere Quote 1,17, Gewinn je Wette -4,0 % (Bereich -6,3 % bis -1,6 %) – **nicht bestätigt**

### 50. End-of-Season Motivation

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Teams, für die es noch um etwas geht, spielen anders.

**PDF – so soll es gehen:**
- Teams im Kampf um Titel, Europa oder Klassenerhalt spielen
- Gegen Mittelfeldteams wetten, für die es um nichts mehr geht

**PDF – Beispiel:** Abstiegskampf: Nottingham Forest Sieg  
**PDF – Tipp:** Entscheidend im Mai in ganz Europa.

**Umsetzung im Programm:** Grobe Näherung: 1 bis 6 Restspiele, beide Teams mit mind. 10 Spielen, ein Team steht unter den ersten 4 oder den letzten 5, der Gegner im Mittelfeld (Platz 7 bis zum Platz direkt über den letzten 5) → Sieg des Teams, für das es um etwas geht.

**Offen / Einschränkung:** Wer rechnerisch noch etwas erreichen kann, wird nicht ausgerechnet. Restspiele = kleinste Zahl angesetzter Spiele eines Teams der Saison minus gespielte Spiele (Näherung). In Ligen mit geteilter Saison, Gruppen oder Playoffs stimmt die gerechnete Tabelle nicht genau.

**Test:**
  - Sieg · alle Ligen: 2793 Wetten, 41,2 % Treffer, mittlere Quote 2,94, Gewinn je Wette -4,9 % (Bereich -9,8 % bis +0,1 %) – **nicht bestätigt**

## Fortgeschrittene & Nischen (51–60)

### 51. Half-Time/Full-Time Value Play

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Spiele finden, in denen Favoriten langsam starten, aber stark enden.

**PDF – so soll es gehen:**
- Favorit spielt oft die 1. HZ unentschieden und gewinnt die 2.
- Remis/Sieg (HT/FT) spielen
- Quote 3,50–5,00

**PDF – Beispiel:** Man City Halbzeit Remis / Ende Sieg gegen Crystal Palace  
**PDF – Tipp:** In Ligen mit großen Heimfavoriten.

**Umsetzung im Programm:** Heimfavorit ≤ 1,50, der mind. 3 seiner letzten 10 Ligaspiele nach Remis zur Pause gewonnen hat → Remis zur Pause / Sieg am Ende. Nur Trefferquote, gemessen an 3,50–5,00.

**Offen / Einschränkung:** Keine HT/FT-Quoten in den Daten.

**Test:**
  - HT/FT: Remis zur Pause, Team gewinnt · alle Ligen: 1459 Fälle, 21,3 % Treffer, nötige Quote 4,69 (vorsichtig 5,18); bei der PDF-Quote 3,50–5,00: -25,4 % bis +6,6 % je Wette

### 52. Over 0.5 Goals Acca

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Einfach, aber wirkungsvoll – jedes Spiel der Kombi braucht nur ein Tor.

**PDF – so soll es gehen:**
- 5–8 Spiele mit 90 %+ Trefferquote für Over 0.5 wählen
- Die Quoten multiplizieren sich auf 2,00–3,00

**PDF – Beispiel:** Samstag Premier League → 8 Spiele Over 0.5 Tore  
**PDF – Tipp:** Bedeutungslose Spiele am Saisonende meiden.

**Umsetzung im Programm:** Beide Teams je mind. 9 ihrer letzten 10 Ligaspiele mit Tor und eine Over-0.5-Quote in den Daten → Over 0.5. Als Einzelwette und als Kombi aus 5 und aus 8 Spielen desselben Tages.

**Offen / Einschränkung:** Fast jedes Team erfüllt 90 % – die Bedingung filtert kaum. Die Gesamtquote 2,00–3,00 wird nicht erzwungen und im Test auch nicht erreicht (siehe mittlere Quote der Kombis). Der Tipp zu bedeutungslosen Spielen ist nicht umgesetzt.

**Test:**
  - Over 0.5 · alle Ligen: 32275 Wetten, 93,4 % Treffer, mittlere Quote 1,04, Gewinn je Wette -3,2 % (Bereich -3,5 % bis -2,9 %) – **nicht bestätigt**
  - Kombi: 5 Spiele · Kombiwette · alle Ligen: 5925 Wetten, 71,1 % Treffer, mittlere Quote 1,20, Gewinn je Wette -15,1 % (Bereich -16,5 % bis -13,7 %) – **nicht bestätigt**
  - Kombi: 8 Spiele · Kombiwette · alle Ligen: 3503 Wetten, 58,6 % Treffer, mittlere Quote 1,35, Gewinn je Wette -22,3 % (Bereich -24,5 % bis -20,1 %) – **nicht bestätigt**

### 53. Clean Sheet Fade

*Live-Strategie – nur der nachbaubare Teil getestet (Trefferquote ohne Live-Quote)*

**PDF – Idee:** Gegen schwache Abwehrreihen wetten, die zu lange standhalten.

**PDF – so soll es gehen:**
- Außenseiter ist zur Pause ohne Gegentor
- Favorit mit vielen Schüssen und viel Ballbesitz
- „Favorit erzielt das nächste Tor“

**PDF – Beispiel:** Bayern 0:0 gegen Bochum zur Pause → Bayern nächstes Tor  
**PDF – Tipp:** Funktioniert besonders in der Bundesliga.

**Umsetzung im Programm:** Favorit ≤ 1,50 hat zur Pause kein Tor erzielt → erzielt er das nächste Tor nach der Pause? (Fällt keines mehr, ist die Wette verloren.) Nur Trefferquote. PDF-Ligen im Abo: Germany Bundesliga.

**Offen / Einschränkung:** Schüsse und Ballbesitz zur Pause und Live-Quoten stehen nicht in den Daten.

**Test:**
  - Team erzielt das nächste Tor (nach der Pause) · alle Ligen: 2614 Fälle, 65,0 % Treffer, nötige Quote 1,54 (vorsichtig 1,58)
  - Team erzielt das nächste Tor (nach der Pause) · PDF-Ligen: 71 Fälle, 66,2 % Treffer, nötige Quote 1,51 (vorsichtig 1,83)

### 54. HT Over/Under Trap Exploitation

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Der Markt bepreise Halbzeit-Torlinien oft falsch.

**PDF – so soll es gehen:**
- Starke Angriffsteams → Over 1.5 Tore 1. HZ
- Defensive Teams → Under 0.5 Tore 1. HZ

**PDF – Beispiel:** PSV – Ajax → Over 1.5 Tore 1. HZ  
**PDF – Tipp:** Teamspezifische Statistik der 1. HZ nutzen.

**Umsetzung im Programm:** Zwei Zeilen: (a) beide Teams je mind. 5 ihrer letzten 10 Ligaspiele mit 2+ Toren in der 1. HZ → Over 1.5 1. HZ; (b) beide je mind. 5 von 10 mit 0:0 zur Pause → Under 0.5 1. HZ.

**Offen / Einschränkung:** Das PDF nennt keine Zahl.

**Test:**
  - Angriffsteams · Over 1.5 Tore 1. HZ · alle Ligen: 3669 Wetten, 40,4 % Treffer, mittlere Quote 2,39, Gewinn je Wette -6,0 % (Bereich -9,7 % bis -2,2 %) – **nicht bestätigt**
  - defensive Teams · Under 0.5 Tore 1. HZ · alle Ligen: 1355 Wetten, 34,7 % Treffer, mittlere Quote 2,63, Gewinn je Wette -11,2 % (Bereich -17,7 % bis -4,6 %) – **nicht bestätigt**

### 55. Early Goal, More Goals

*Live-Strategie – nur der nachbaubare Teil getestet (Trefferquote ohne Live-Quote)*

**PDF – Idee:** „Tore bringen Tore“ – Spiele mit frühem Tor explodieren.

**PDF – so soll es gehen:**
- Tor in den ersten 10 Minuten
- Over 3.5/4.5 live

**PDF – Beispiel:** Leeds 1:0 nach 5 Minuten → Over 3.5  
**PDF – Tipp:** Stark in offenen Angriffsligen.

**Umsetzung im Programm:** Erstes Tor bis zur 10. Minute → fallen 4+ (Over 3.5) bzw. 5+ Tore (Over 4.5)? Nur Trefferquote.

**Offen / Einschränkung:** Keine Live-Quote. Widerspruch im PDF: Nr. 25 empfiehlt in derselben Lage Under 3.5/4.5 – beide zugleich können nicht lohnen.

**Test:**
  - Over 3.5 · alle Ligen: 10704 Fälle, 50,4 % Treffer (alle Spiele: 29,7 %), nötige Quote 1,98 (vorsichtig 2,02)
  - Over 4.5 · alle Ligen: 10704 Fälle, 28,4 % Treffer (alle Spiele: 14,7 %), nötige Quote 3,52 (vorsichtig 3,62)

### 56. Underdog + BTTS Combo

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Die Quote erhöhen, indem man eine Überraschung mit Toren kombiniert.

**PDF – so soll es gehen:**
- Außenseiter mit guter Torbilanz
- Außenseiter-Sieg + BTTS

**PDF – Beispiel:** Atalanta Sieg + BTTS gegen Juventus  
**PDF – Tipp:** Quote oft 4,00–6,00.

**Umsetzung im Programm:** Außenseiter mit Siegquote ≥ 3,00 und mind. 1,5 Toren pro Spiel (letzte 10) → Sieg des Außenseiters & BTTS. Nur Trefferquote, gemessen an 4,00–6,00.

**Offen / Einschränkung:** Keine Quote für diese Kombi in den Daten.

**Test:**
  - Sieg & BTTS · alle Ligen: 9500 Fälle, 11,7 % Treffer, nötige Quote 8,57 (vorsichtig 9,06); bei der PDF-Quote 4,00–6,00: -53,3 % bis -30,0 % je Wette

### 57. Win to Nil System

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Starke Favoriten überrollen schwache Teams ohne Gegentor.

**PDF – so soll es gehen:**
- Favorit zu Hause gegen einen Abstiegskandidaten
- „Win to Nil“ (Sieg zu null)

**PDF – Beispiel:** Real Madrid Sieg zu null gegen Cádiz  
**PDF – Tipp:** Am besten in La Liga und Ligue 1.

**Umsetzung im Programm:** Heimfavorit ≤ 1,50 gegen einen Gast, der unter den letzten drei der Tabelle steht (mind. 8 Spiele gespielt) → Heimsieg zu null. Dazu getrennt: La Liga und Ligue 1. PDF-Ligen im Abo: Spain La Liga, France Ligue 1.

**Offen / Einschränkung:** „Abstiegskandidat“ = unter den letzten drei der gerechneten Tabelle; bei Ligen mit Gruppen oder Playoffs stimmt sie nicht genau.

**Test:**
  - Sieg zu null · alle Ligen: 1491 Wetten, 39,8 % Treffer, mittlere Quote 2,31, Gewinn je Wette -11,2 % (Bereich -16,9 % bis -5,5 %) – **nicht bestätigt**
  - Sieg zu null · PDF-Ligen: 100 Wetten, 41,0 % Treffer, mittlere Quote 2,25, Gewinn je Wette -7,9 % (Bereich -29,8 % bis +14,1 %) – **zu wenige Fälle**

### 58. Penalty Spot Strategy

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Bei manchen Teams und Schiedsrichtern gibt es häufiger Elfmeter.

**PDF – so soll es gehen:**
- Teams mit Dribblern (Typ Neymar, Salah)
- Schiedsrichter mit im Schnitt 0,3+ Elfmetern pro Spiel
- „Elfmeter ja“ spielen

**PDF – Beispiel:** PSG – Marseille Elfmeter ja @ 2,50  
**PDF – Tipp:** Hervorragend in der Serie A.

**Umsetzung im Programm:** Schiedsrichter mit mind. 10 erfassten Spielen und im Schnitt mind. 0,3 Elfmetern → Elfmeter ja. Nur Trefferquote, gemessen an 2,50. Dazu getrennt: Serie A. PDF-Ligen im Abo: Italy Serie A.

**Offen / Einschränkung:** Dribbler kennt das Programm nicht; keine Quote in den Daten. Der Schiedsrichter steht bei FootyStats oft erst kurz vor dem Spiel fest.

**Test:**
  - Elfmeter ja · alle Ligen: 15063 Fälle, 26,3 % Treffer, nötige Quote 3,80 (vorsichtig 3,90); bei der PDF-Quote 2,50: -34,2 % je Wette
  - Elfmeter ja · PDF-Ligen: 413 Fälle, 27,8 % Treffer, nötige Quote 3,59 (vorsichtig 4,21); bei der PDF-Quote 2,50: -30,4 % je Wette

### 59. Over 2.5 + BTTS Banker

*vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet*

**PDF – Idee:** Spiele mit Toren beider Teams und hoher Torzahl.

**PDF – so soll es gehen:**
- Beide Teams im Schnitt 1,5+ Tore pro Spiel
- Over 2.5 & BTTS

**PDF – Beispiel:** Dortmund – Leverkusen Over 2.5 & BTTS  
**PDF – Tipp:** Die Bundesliga sei dafür perfekt.

**Umsetzung im Programm:** Beide Teams mit mind. 1,5 eigenen Toren pro Spiel (letzte 10) → Over 2.5 & BTTS (nur Trefferquote); dazu Over 2.5 und BTTS einzeln mit Quote. PDF-Ligen im Abo: Germany Bundesliga.

**Offen / Einschränkung:** Keine Quote für die Kombi in den Daten.

**Test:**
  - Over 2.5 & BTTS · alle Ligen: 8334 Fälle, 48,6 % Treffer, nötige Quote 2,06 (vorsichtig 2,10)
  - Einzelmarkt · BTTS Ja · alle Ligen: 8247 Wetten, 59,7 % Treffer, mittlere Quote 1,64, Gewinn je Wette -3,0 % (Bereich -4,8 % bis -1,3 %) – **nicht bestätigt**
  - Einzelmarkt · Over 2.5 · alle Ligen: 8310 Wetten, 58,8 % Treffer, mittlere Quote 1,67, Gewinn je Wette -3,9 % (Bereich -5,7 % bis -2,1 %) – **nicht bestätigt**
  - Over 2.5 & BTTS · PDF-Ligen: 317 Fälle, 55,2 % Treffer, nötige Quote 1,81 (vorsichtig 2,01)
  - Einzelmarkt · BTTS Ja · PDF-Ligen: 317 Wetten, 61,8 % Treffer, mittlere Quote 1,53, Gewinn je Wette -6,1 % (Bereich -14,3 % bis +2,1 %) – **nicht bestätigt**
  - Einzelmarkt · Over 2.5 · PDF-Ligen: 317 Wetten, 70,0 % Treffer, mittlere Quote 1,47, Gewinn je Wette +2,2 % (Bereich -5,3 % bis +9,8 %) – **nicht bestätigt**

### 60. The Hybrid Accumulator

*Kombiwette – aus den Wetten anderer Strategien nachgebaut*

**PDF – Idee:** Risikoarme und lohnende Picks in einer Kombi mischen.

**PDF – so soll es gehen:**
- Basis: 3–4 Over-1.5-/Over-0.5-Banker
- Dazu: 1–2 BTTS/Over 2.5 bei 1,70–2,00
- Die Quote landet bei 5,00+

**PDF – Beispiel:** Kombi aus Premier League + Eredivisie + Serie A  
**PDF – Tipp:** Balance aus Sicherheit und Gewinnpotenzial.

**Umsetzung im Programm:** Kombi je Tag aus 3 Bankern nach Nr. 41 + 1 BTTS nach Nr. 42 und aus 4 Bankern + 2 BTTS. Die BTTS-Quote liegt dabei zwischen 1,70 und 1,90 (Nr. 42 lässt 1,60–1,90 zu, Nr. 60 verlangt 1,70–2,00).

**Offen / Einschränkung:** Das PDF sagt nicht, wie die Picks gewählt werden – genommen sind die Regeln aus Nr. 41 und Nr. 42. Die Gesamtquote 5,00+ wird nicht erzwungen: 3 Banker + 1 BTTS bleiben darunter, 4 Banker + 2 BTTS liegen darüber (siehe mittlere Quote im Test).

**Test:**
  - Kombi: 3 Banker + 1 BTTS · Kombiwette · alle Ligen: 230 Wetten, 26,5 % Treffer, mittlere Quote 3,41, Gewinn je Wette -9,8 % (Bereich -29,3 % bis +9,8 %) – **zu wenige Fälle**
  - Kombi: 4 Banker + 2 BTTS · Kombiwette · alle Ligen: 88 Wetten, 8,0 % Treffer, mittlere Quote 7,47, Gewinn je Wette -42,4 % (Bereich -83,7 % bis -1,2 %) – **zu wenige Fälle**
