# Verbesserungssuche für den Sports-Mole-Check 1.5 · 28.11.2026

Wunsch des Nutzers vom 28.11.2026: (1) die bisherigen Tipps am Preis nachrechnen, (2) „tief graben“ nach Verbesserungen für 1.5.
**Es ist keine Regel geändert** – das hier sind Befunde und Vorschläge; über jede Änderung entscheidet der Nutzer, eine nach der
anderen. Werkzeuge: `werkzeuge/tipps_preis.py` (Teil A), `werkzeuge/b_suche.py` (Teil B); Lauf 28.11.2026, 23:34–23:36 `date`.
Quoten aus FootyStats, nur zur Auswertung – in keinen Tipp des Sports-Mole-Checks ist eine Quote eingeflossen.

## Kurzfassung (Claude)

**Teil A – die 100 bisherigen Tipps am Preis (20.–28.11.):**
- 55 Treffer; der Markt hätte bei diesen Märkten 59 erwartet. Ergebnis mit Einsatz 1: **−10,6 Einsätze (−10,6 % je Einsatz)**,
  Schwankungsbreite ±17 Punkte. Allein durch die Marge wären −5,1 % zu erwarten gewesen – der Unterschied dazu ist bei 100 Tipps
  Zufall oder nicht, das lässt sich noch nicht sagen. **Ein Zeichen, dass die Tipps den Markt schlagen, gibt es bisher nicht.**
- „beide einig“: 20 Treffer von 31 (Markt erwartete 18,2), +4,2 %. „geteilt“: 34 von 67 (erwartet 39,6), −16,9 %. Das stützt die
  Regel aus 1.4, nur „beide einig“ zu spielen – bei 31 Tipps aber nur als Richtung.
- **Grenzfall:** 10 Treffer von 27 (Markt erwartete 15,9), −39 %. Ohne Grenzfall: 45 von 73 (erwartet 43,1), ±0 %. Das ist der
  deutlichste Unterschied in den eigenen Tipps.
- 78 der 100 Tipps waren Tor-Märkte: 42 Treffer (erwartet 44,9), −8,8 Einsätze. 22 Sieg-Tipps: 13 Treffer (erwartet 14,0), −1,8.

**Teil B – was 15.467 alte Spiele über die Zahlenseite von 1.5 sagen:**
1. **Für die Sieg-Richtung zählen die Saisonwerte, nicht die letzten 6.** Am meisten sagt die xG-Differenz der Saison, dann die
   Tordifferenz, dann die Punkte je Spiel; die Punkte der letzten 6 sagen deutlich weniger und bringen neben den Saisonwerten
   nichts mehr (Gewicht −0,04 gegen +0,51 für die xG-Differenz). Das System gewichtet umgekehrt (Rang 2 vor Rang 3).
2. **Der Spielort entscheidet mit.** Ein „klarer Favorit“ nach 4b gewinnt daheim in 73 % / 71 % (Einstellen / Nachprüfen) und
   liegt am Preis bei +2,1 % / −0,2 %; auswärts gewinnt er in 56 % / 53 % und liegt bei −1,5 % / −7,8 %.
3. **Tor-Märkte lassen sich aus dem Datenblatt kaum vorhersagen.** Alle Tor-Zahlen zusammen verbessern die Vorhersage gegenüber
   dem bloßen Liga-Durchschnitt nur um ein halbes Prozent; der Markt ist viermal so weit. Die Tor-Muster der letzten 6 liegen am
   Preis bei −3 bis −5 %.
4. **In Spielen mit klarem Favoriten sind alle vier Tor-Märkte teuer** (−5 bis −8 %); Beide treffen – Ja ist dort der schlechteste
   (−8,2 %). Der Ausschluss aus 1.4 wird am Preis gestützt.
5. **Drei Märkte sind von Haus aus teurer:** Auswärtssieg (−12,3 % blind), Beide treffen – Nein (−8,7 %), Unter 2,5 (−7,8 %) –
   gegenüber Über 2,5 (−5,2 %), Beide treffen – Ja (−5,1 %), Heimsieg (−6,0 %).
6. **Die feste Unter-2,5-Gegenangabe hält auch am Preis** (Unter mit einem Team mit mehrfach 3+ Toren: −10,0 %, ohne: −6,0 %).
7. **Früh in der Saison trägt die Tabelle weniger:** Bei 6 bis 14 Saisonspielen gewinnt der klar Tabellenhöhere in 56 %, ab 22
   Spielen in 62–64 %.
8. **Die Ligen unterscheiden sich:** Einen hohen Favoriten (Markt ab 70 %) gibt es in Portugal, den Niederlanden und Schottland in
   21–25 % der Spiele, in Bundesliga und Premier League in 15 %, in 2. Bundesliga, Championship und League One nur in 2–4 %.
9. **Keine der Auswahlen schlägt den Preis nachweisbar.** Die besten liegen um null (Heim-Favoriten), der Rest im Minus.

## Vorschläge für 1.5 (keiner ist umgesetzt; Reihenfolge = meine Empfehlung)

| Nr. | Vorschlag | Beleg | Wirkung |
|---|---|---|---|
| 1 | **Preisbuch:** zu jedem Tipp nach der Kontrolle Quote und Markt-Wahrscheinlichkeit notieren (neues Merkmal, von Claude eingetragen; Bearbeiter und Prüfer sehen es nicht) | Nur so zeigt sich, ob „Spielen: ja“ den Markt schlägt – nach rund 100 Tipps statt nach Hunderten | ändert keinen Tipp; reine Messung |
| 2 | **Grenzfall → immer „Spielen: nein“** | eigene Tipps: 10 von 27 (erwartet 15,9) gegen 45 von 73 (erwartet 43,1) – 27 Fälle, unter der 50er-Grenze | weniger gespielte Tipps; kein Tipp ändert sich |
| 3 | **Sieg-Richtung aus Saisonwerten:** in Schritt 4b statt „letzte 6 alle Wb.“ und „letzte 6 Liga“ die Bausteine „xG-Differenz der Saison“ und „Tordifferenz der Saison“ | 15.467 Spiele, auf ungesehenen Spielen nachgeprüft | andere Einstufung „klarer Favorit“; ändert Tipps |
| 4 | **Spielort als eigener Baustein; Vorrang Sieg-Markt nur für Heim-Favoriten** | Heim 73 %/71 % und um null am Preis, auswärts 56 %/53 % und im Minus | weniger Auswärtssieg-Tipps über den Vorrang |
| 5 | **Tor-Märkte nur noch als Beobachtung** („Spielen: ja“ nur bei Sieg-Märkten) | Tor-Märkte aus dem Datenblatt kaum vorhersagbar; Muster am Preis −3 bis −5 % | deutlich weniger gespielte Tipps |
| 6 | **Spielauswahl:** Vorprüfung nach Saison-Tordifferenz und Heimrecht ordnen; Ligen mit seltenen Favoriten (2. Bundesliga, Championship, League One) bewusst wählen oder meiden | Befunde 1, 2 und 8 | der Nutzer wählt weiter selbst |
| 7 | **Ablauf:** Prüfer sofort nach dem letzten Bearbeiter starten, Liste sofort sichern, Weckruf setzen | Ausfall von Schritt 2 am 28.11. | kein Tipp ändert sich |

**Was die Vorschläge nicht leisten:** Sie machen die Zahlenseite treffsicherer und das Spielen billiger. Ob der
Sports-Mole-Check Gewinn bringt, hängt daran, ob sein eigentlicher Teil – Teamnews, Lage, Abwägung – mehr weiß als die Quote.
Das ist an alten Spielen nicht prüfbar und nach 100 Tipps noch nicht zu sehen; Vorschlag 1 würde es messen.

---

# Teil A · Ausgabe von `tipps_preis.py`

## Die bisherigen Tipps des Sports-Mole-Checks am Preis
- ausgewertete Tipps in den Tageslisten: 100; mit Quote nachgerechnet: 100
- „Markt erwartete“ = so viele Treffer hätte man bei diesen Märkten erwartet, wenn die Quote recht hat. „Preis“ = was ein Einsatz im Schnitt bringt, wenn der Markt recht hat. ± = grobe Schwankungsbreite in Prozentpunkten.

### Alle Tipps
- 100 Tipps · Treffer 55 (Markt erwartete 59.0) · Gewinn/Verlust -10.56 Einsätze = -10.6 % je Einsatz (±17) · mittlere Quote 1.69 · Preis im Mittel -5.1 %

### Nach Version
- vor 1.4 (20.–27.11.): 90 Tipps · Treffer 49 (Markt erwartete 53.5) · Gewinn/Verlust -10.82 Einsätze = -12.0 % je Einsatz (±18) · mittlere Quote 1.67 · Preis im Mittel -4.9 %
- seit 1.4 (28.11.): 10 Tipps · Treffer 6 (Markt erwartete 5.4) · Gewinn/Verlust +0.26 Einsätze = +2.6 % je Einsatz (±55) · mittlere Quote 1.86 · Preis im Mittel -6.2 %

### Nach Kennzeichnung
- beide einig: 31 Tipps · Treffer 20 (Markt erwartete 18.2) · Gewinn/Verlust +1.30 Einsätze = +4.2 % je Einsatz (±30) · mittlere Quote 1.68 · Preis im Mittel -5.3 %
- geteilt: 67 Tipps · Treffer 34 (Markt erwartete 39.6) · Gewinn/Verlust -11.30 Einsätze = -16.9 % je Einsatz (±21) · mittlere Quote 1.69 · Preis im Mittel -4.9 %

### Nach Wettart
- Heimsieg: 16 Tipps · Treffer 10 (Markt erwartete 11.2) · Gewinn/Verlust -2.30 Einsätze = -14.4 % je Einsatz (±35) · mittlere Quote 1.46 · Preis im Mittel -3.2 %
- Auswärtssieg: 6 Tipps · Treffer 3 (Markt erwartete 2.8) · Gewinn/Verlust +0.51 Einsätze = +8.5 % je Einsatz (±89) · mittlere Quote 2.08 · Preis im Mittel -4.3 %
- Beide treffen – Ja: 31 Tipps · Treffer 19 (Markt erwartete 18.7) · Gewinn/Verlust -1.13 Einsätze = -3.6 % je Einsatz (±28) · mittlere Quote 1.58 · Preis im Mittel -5.2 %
- Beide treffen – Nein: 17 Tipps · Treffer 7 (Markt erwartete 7.9) · Gewinn/Verlust -3.19 Einsätze = -18.8 % je Einsatz (±48) · mittlere Quote 2.07 · Preis im Mittel -8.2 %
- Über 2,5: 20 Tipps · Treffer 11 (Markt erwartete 13.5) · Gewinn/Verlust -4.50 Einsätze = -22.5 % je Einsatz (±32) · mittlere Quote 1.45 · Preis im Mittel -3.8 %
- Unter 2,5: 10 Tipps · Treffer 5 (Markt erwartete 4.8) · Gewinn/Verlust +0.05 Einsätze = +0.5 % je Einsatz (±64) · mittlere Quote 2.00 · Preis im Mittel -5.1 %

### Grenzfall
- mit: 27 Tipps · Treffer 10 (Markt erwartete 15.9) · Gewinn/Verlust -10.53 Einsätze = -39.0 % je Einsatz (±32) · mittlere Quote 1.71 · Preis im Mittel -5.1 %
- ohne: 73 Tipps · Treffer 45 (Markt erwartete 43.1) · Gewinn/Verlust -0.03 Einsätze = -0.0 % je Einsatz (±19) · mittlere Quote 1.68 · Preis im Mittel -5.0 %

### Nach Quote des Tipps
- Quote 1.00–1.50: 34 Tipps · Treffer 22 (Markt erwartete 24.9) · Gewinn/Verlust -5.04 Einsätze = -14.8 % je Einsatz (±22) · mittlere Quote 1.33 · Preis im Mittel -3.1 %
- Quote 1.50–1.80: 34 Tipps · Treffer 19 (Markt erwartete 19.8) · Gewinn/Verlust -2.99 Einsätze = -8.8 % je Einsatz (±28) · mittlere Quote 1.63 · Preis im Mittel -5.2 %
- Quote 1.80–2.20: 20 Tipps · Treffer 9 (Markt erwartete 9.7) · Gewinn/Verlust -2.32 Einsätze = -11.6 % je Einsatz (±44) · mittlere Quote 1.94 · Preis im Mittel -6.3 %
- Quote 2.20–99.00: 12 Tipps · Treffer 5 (Markt erwartete 4.6) · Gewinn/Verlust -0.21 Einsätze = -1.7 % je Einsatz (±67) · mittlere Quote 2.45 · Preis im Mittel -7.9 %

### Vergleich an denselben Spielen
- zweitbester Markt des Systems: 38 Tipps · Treffer 27 (Markt erwartete 21.3) · Gewinn/Verlust +6.58 Einsätze = +17.3 % je Einsatz (±26) · mittlere Quote 1.83 · Preis im Mittel -5.0 %
- der Markt, den die Quote selbst am wahrscheinlichsten nannte: 100 Tipps · Treffer 62 (Markt erwartete 66.4) · Gewinn/Verlust -9.16 Einsätze = -9.2 % je Einsatz (±15) · mittlere Quote 1.47 · Preis im Mittel -3.9 %

### Einzelne Tipps (Datei · Spiel · Tipp · Quote · Markt-Wahrscheinlichkeit · Ergebnis)
- 2026-11-20 · Troyes – Le Havre · Beide treffen – Nein · 2.10 · 44 % · 3:1 ❌
- 2026-11-20 · Barnsley – Sheffield Wednesday · Beide treffen – Ja · 1.44 · 67 % · 1:2 ✅
- 2026-11-21 · Aston Villa – Sunderland · Beide treffen – Ja · 1.71 · 56 % · 0:0 ❌
- 2026-11-21 · Chelsea – Leeds United · Unter 2,5 · 1.83 · 51 % · 1:4 ❌
- 2026-11-21 · Coventry City – Crystal Palace · Beide treffen – Nein · 2.38 · 40 % · 3:2 ❌
- 2026-11-21 · Tottenham – Ipswich Town · Beide treffen – Ja · 1.62 · 58 % · 2:0 ❌
- 2026-11-21 · Rayo Vallecano – Valencia · Über 2,5 · 2.00 · 47 % · 0:1 ❌
- 2026-11-21 · Sevilla – Real Betis · Beide treffen – Ja · 1.65 · 57 % · 1:1 ✅
- 2026-11-21 · Newcastle United – Arsenal · Beide treffen – Nein · 1.83 · 51 % · 2:2 ❌
- 2026-11-21b · Bayer Leverkusen – Paderborn · Beide treffen – Nein · 2.34 · 37 % · 4:0 ✅
- 2026-11-21b · Eintracht Frankfurt – Hoffenheim · Beide treffen – Ja · 1.28 · 76 % · 1:0 ❌
- 2026-11-21b · Elversberg – Freiburg · Beide treffen – Ja · 1.55 · 62 % · 0:1 ❌
- 2026-11-21b · Schalke 04 – Stuttgart · Beide treffen – Nein · 2.63 · 34 % · 0:0 ✅
- 2026-11-21b · Napoli – Torino · Beide treffen – Ja · 1.84 · 51 % · 1:0 ❌
- 2026-11-21c · Nice – PSG · Beide treffen – Ja · 1.44 · 66 % · 2:3 ✅
- 2026-11-21c · Lens – Toulouse · Über 2,5 · 1.73 · 53 % · 1:1 ❌
- 2026-11-21c · Lille – Lyon · Unter 2,5 · 1.72 · 56 % · 0:1 ✅
- 2026-11-21c · Monaco – Auxerre · Beide treffen – Ja · 1.80 · 52 % · 1:1 ✅
- 2026-11-21c · Strasbourg – Brest · Beide treffen – Ja · 1.65 · 57 % · 0:1 ❌
- 2026-11-22 · Burnley – Blackburn Rovers · Beide treffen – Ja · 1.65 · 57 % · 2:2 ✅
- 2026-11-22 · Hull City – Brighton · Beide treffen – Nein · 1.85 · 50 % · 2:0 ✅
- 2026-11-22 · Racing Santander – Real Sociedad · Über 2,5 · 1.40 · 70 % · 3:2 ✅
- 2026-11-22 · Liverpool – Manchester United · Unter 2,5 · 2.53 · 37 % · 4:0 ❌
- 2026-11-22 · CA Osasuna – Málaga CF · Beide treffen – Ja · 1.83 · 50 % · 1:0 ❌
- 2026-11-22 · Getafe CF – Atlético Madrid · Unter 2,5 · 1.76 · 55 % · 0:3 ❌
- 2026-11-22 · Atalanta – Inter · Über 2,5 · 1.41 · 70 % · 4:4 ✅
- 2026-11-22 · Chicago Fire – Charlotte FC · Über 2,5 · 1.30 · 73 % · 1:2 ✅
- 2026-11-23 · İstanbul Başakşehir – Çorum Belediyespor · Über 2,5 · 1.50 · 63 % · 4:2 ✅
- 2026-11-23 · Monza – Fiorentina · Über 2,5 · 1.57 · 61 % · 3:0 ✅
- 2026-11-23 · Brentford – Everton · Unter 2,5 · 1.87 · 51 % · 4:0 ❌
- 2026-11-23 · Levante – Elche · Unter 2,5 · 2.20 · 43 % · 1:1 ✅
- 2026-11-23 · St. Louis City – Los Angeles FC · Beide treffen – Ja · 1.50 · 64 % · 3:2 ✅
- 2026-11-24 · Galatasaray – Aston Villa · Über 2,5 · 1.53 · 63 % · 1:0 ❌
- 2026-11-24 · Bodø/Glimt – LASK · Über 2,5 · 1.24 · 79 % · 1:0 ❌
- 2026-11-24 · Arsenal – Borussia Dortmund · Beide treffen – Ja · 1.73 · 54 % · 1:1 ✅
- 2026-11-24 · Como – AEK Athen · Heimsieg · 1.19 · 82 % · 1:0 ✅
- 2026-11-24 · RB Leipzig – Lens · Über 2,5 · 1.30 · 75 % · 3:1 ✅
- 2026-11-24 · Feyenoord – Porto · Beide treffen – Ja · 1.55 · 61 % · 0:1 ❌
- 2026-11-24 · Real Madrid – PSV · Heimsieg · 1.12 · 88 % · 5:1 ✅
- 2026-11-24 · Slovan Bratislava – Real Betis · Über 2,5 · 1.32 · 72 % · 0:2 ❌
- 2026-11-24 · Man City – Napoli · Beide treffen – Ja · 1.56 · 61 % · 2:2 ✅
- 2026-11-24b · Bradford City – Barnsley · Heimsieg · 1.80 · 54 % · 3:0 ✅
- 2026-11-24b · Stevenage – Sheffield Wednesday · Beide treffen – Nein · 1.95 · 47 % · 0:0 ✅
- 2026-11-24b · Blackpool – Leicester City · Auswärtssieg · 2.12 · 45 % · 1:1 ❌
- 2026-11-24b · Bromley – Wycombe Wanderers · Beide treffen – Ja · 1.66 · 57 % · 1:1 ✅
- 2026-11-24c · Hibernian – Dundee · Über 2,5 · 1.64 · 58 % · 2:1 ✅
- 2026-11-24c · Rangers – Aberdeen · Heimsieg · 1.24 · 79 % · 3:2 ✅
- 2026-11-25 · Burnley – Birmingham City · Beide treffen – Ja · 1.59 · 61 % · 0:2 ❌
- 2026-11-25 · Watford – Blackburn Rovers · Unter 2,5 · 1.75 · 54 % · 0:1 ✅
- 2026-11-25 · Bolton – West Brom · Beide treffen – Ja · 1.70 · 56 % · 1:3 ✅
- 2026-11-25 · Stoke City – Millwall · Heimsieg · 2.05 · 45 % · 2:1 ✅
- 2026-11-25b · Slavia Prag – Villarreal · Über 2,5 · 1.60 · 60 % · 0:1 ❌
- 2026-11-25b · Sabah – FC Barcelona · Über 2,5 · 1.12 · 88 % · 1:4 ✅
- 2026-11-25b · Sporting CP – Manchester United · Heimsieg · 2.50 · 38 % · 2:2 ❌
- 2026-11-25b · Club Brügge – Liverpool · Über 2,5 · 1.34 · 73 % · 0:3 ✅
- 2026-11-25b · Schachtar Donezk – Fenerbahçe · Unter 2,5 · 2.16 · 44 % · 0:1 ✅
- 2026-11-25b · Atlético Madrid – Viking · Heimsieg · 1.13 · 87 % · 2:0 ✅
- 2026-11-25b · Paris Saint-Germain – AS Rom · Über 2,5 · 1.35 · 73 % · 2:2 ✅
- 2026-11-25b · Inter Mailand – VfB Stuttgart · Heimsieg · 1.41 · 69 % · 2:0 ✅
- 2026-11-25b · OSC Lille – FC Bayern München · Beide treffen – Ja · 1.75 · 53 % · 2:1 ✅
- 2026-11-26 · Olympiacos – AC Milan · Beide treffen – Nein · 2.20 · 42 % · 2:4 ❌
- 2026-11-26 · Celta Vigo – Bournemouth · Auswärtssieg · 1.95 · 49 % · 1:2 ✅
- 2026-11-26 · Dinamo Zagreb – Bayer Leverkusen · Über 2,5 · 1.44 · 66 % · 0:2 ❌
- 2026-11-26 · Salzburg – Ararat-Armenia · Über 2,5 · 1.25 · 77 % · 2:0 ❌
- 2026-11-26 · Beşiktaş – Hapoel Be'er Sheva · Heimsieg · 1.27 · 78 % · 2:1 ✅
- 2026-11-26 · Union SG – Lech Poznań · Heimsieg · 1.35 · 71 % · 2:2 ❌
- 2026-11-26 · Viktoria Plzeň – Benfica · Auswärtssieg · 1.46 · 67 % · 4:0 ❌
- 2026-11-26 · Marseille – Levski Sofia · Unter 2,5 · 2.22 · 42 % · 1:0 ✅
- 2026-11-26 · Hearts – Monaco (ECL) · Beide treffen – Ja · 1.66 · 56 % · 2:3 ✅
- 2026-11-26 · Saburtalo Tbilisi – Getafe (ECL) · Beide treffen – Nein · 1.58 · 60 % · 1:0 ✅
- 2026-11-26 · Ajax – Thun (ECL) · Heimsieg · 1.11 · 87 % · 4:0 ✅
- 2026-11-26 · Brighton – U Craiova (ECL) · Beide treffen – Nein · 1.50 · 63 % · 4:0 ✅
- 2026-11-26 · Torreense – Celtic · Beide treffen – Ja · 1.40 · 67 % · 1:2 ✅
- 2026-11-26 · Sparta Prag – AZ Alkmaar · Auswärtssieg · 2.40 · 40 % · 2:4 ✅
- 2026-11-26 · NEC Nijmegen – Rennes · Beide treffen – Ja · 1.40 · 69 % · 3:1 ✅
- 2026-11-26 · Sunderland – Jagiellonia Białystok · Beide treffen – Nein · 1.68 · 56 % · 1:1 ❌
- 2026-11-26 · Crystal Palace – Real Sociedad · Beide treffen – Ja · 1.40 · 68 % · 2:1 ✅
- 2026-11-26 · Lyon – Lillestrøm · Heimsieg · 1.22 · 81 % · 0:0 ❌
- 2026-11-26 · OFI Kreta – Anderlecht · Beide treffen – Nein · 2.25 · 41 % · 1:3 ❌
- 2026-11-26 · Ferencváros – Celje · Heimsieg · 1.40 · 70 % · 0:0 ❌
- 2026-11-27 · Werder Bremen – Borussia Mönchengladbach · Heimsieg · 1.66 · 57 % · 3:3 ❌
- 2026-11-27 · Venezia – Bologna · Auswärtssieg · 2.40 · 39 % · 0:0 ❌
- 2026-11-27 · Nottingham Forest – Chelsea · Unter 2,5 · 1.94 · 50 % · 3:2 ❌
- 2026-11-27 · Southampton – Middlesbrough · Beide treffen – Ja · 1.47 · 65 % · 2:0 ❌
- 2026-11-27 · Levante – Racing Santander · Beide treffen – Ja · 1.37 · 70 % · 1:3 ✅
- 2026-11-27 · Çaykur Rizespor – Kasımpaşa · Beide treffen – Ja · 1.57 · 60 % · 3:2 ✅
- 2026-11-27 · Alanyaspor – Konyaspor · Beide treffen – Nein · 1.83 · 50 % · 1:2 ❌
- 2026-11-27 · Groningen – Willem II · Über 2,5 · 1.41 · 69 % · 1:1 ❌
- 2026-11-27 · Brest – Paris FC · Beide treffen – Ja · 1.67 · 56 % · 1:0 ❌
- 2026-11-27 · Marítimo – Nacional · Beide treffen – Nein · 1.73 · 54 % · 1:2 ❌
- 2026-11-28 · Leeds United – Coventry City · Heimsieg · 1.38 · 69 % · 3:0 ✅
- 2026-11-28 · Manchester United – Brentford · Über 2,5 · 1.57 · 61 % · 0:4 ✅
- 2026-11-28 · Birmingham City – Bolton Wanderers · Heimsieg · 1.48 · 66 % · 2:4 ❌
- 2026-11-28 · Derby County – Watford · Beide treffen – Nein · 1.96 · 47 % · 0:0 ✅
- 2026-11-28 · Ipswich Town – Aston Villa · Beide treffen – Ja · 1.44 · 66 % · 2:2 ✅
- 2026-11-28 · 1. FC Köln – SV Elversberg · Beide treffen – Ja · 1.50 · 63 % · 5:0 ❌
- 2026-11-28 · Málaga CF – Athletic Bilbao · Beide treffen – Ja · 1.75 · 54 % · 3:4 ✅
- 2026-11-28 · Torino – Lazio · Auswärtssieg · 2.16 · 44 % · 1:2 ✅
- 2026-11-28 · Elche CF – Atlético Madrid · Beide treffen – Nein · 1.93 · 48 % · 2:3 ❌
- 2026-11-28 · VfB Stuttgart – Eintracht Frankfurt · Beide treffen – Nein · 3.40 · 25 % · 2:2 ❌

---

# Teil B · Ausgabe von `b_suche.py`

## Verbesserungssuche für den Sports-Mole-Check 1.5 – Befunde aus alten Spielen
- Spiele mit Quoten, beide Teams mit mindestens 6 Saisonspielen: Einstellen 11024 · Nachprüfen 4443
- Alle Kennzahlen stammen aus der laufenden Saison vor dem jeweiligen Anpfiff. ± = grobe Schwankungsbreite.

### 1 · Sieg-Richtung: Welche Zahl des Datenblatts sagt am meisten? (Heimsieg ja/nein, Fehlermaß auf den Nachprüf-Spielen, kleiner = besser)
- nur Grundwert (immer der Heimsieg-Anteil): 0.6863
- Punkte je Spiel, Saison (Tabelle): 0.6437
- Tordifferenz je Spiel, Saison: 0.6370
- xG-Differenz je Spiel, Saison: 0.6362
- Punkte der letzten 6: 0.6623
- Tordifferenz der letzten 6: 0.6565
- Bilanz am Spielort (Heim daheim / Gast auswärts): 0.6604
- alle sechs zusammen: 0.6300
  - Gewicht je typischem Unterschied, wenn alle sechs zugleich gelten: Punkte je Spiel +0.18 · Tordifferenz je Spiel +0.08 · xG-Differenz je Spiel +0.51 · Punkte der letzten 6 -0.04 · Tordifferenz der letzten 6 +0.11 · Bilanz am Spielort +0.04
- nur die drei Saisonwerte zusammen (ohne letzte 6, ohne Spielort): 0.6295
- zum Vergleich der Markt: 0.6197

### 2 · Favoriten auswählen: gleich viele Spiele je Maßstab, nur Nachprüf-Spiele (Treffer und Ertrag am Preis)
- die 444 klarsten Spiele (10 %):
  - Tabelle (Punkte je Spiel): +0.9 % je Einsatz (444 Wetten, Treffer 73 %; ±6.2)
  - xG-Differenz der Saison: -4.7 % je Einsatz (444 Wetten, Treffer 72 %; ±5.8)
  - letzte 6 (Punkte): -6.1 % je Einsatz (444 Wetten, Treffer 64 %; ±7.1)
  - Tabelle + Spielort: +1.3 % je Einsatz (444 Wetten, Treffer 73 %; ±6.2)
  - alle sechs Kennzahlen: -3.4 % je Einsatz (444 Wetten, Treffer 75 %; ±5.5)
  - Markt: -3.9 % je Einsatz (444 Wetten, Treffer 77 %; ±5.1)
- die 888 klarsten Spiele (20 %):
  - Tabelle (Punkte je Spiel): -2.5 % je Einsatz (888 Wetten, Treffer 66 %; ±4.9)
  - xG-Differenz der Saison: -3.4 % je Einsatz (888 Wetten, Treffer 68 %; ±4.7)
  - letzte 6 (Punkte): -6.2 % je Einsatz (888 Wetten, Treffer 59 %; ±5.6)
  - Tabelle + Spielort: -3.3 % je Einsatz (888 Wetten, Treffer 66 %; ±4.9)
  - alle sechs Kennzahlen: -1.9 % je Einsatz (888 Wetten, Treffer 70 %; ±4.4)
  - Markt: -3.1 % je Einsatz (888 Wetten, Treffer 72 %; ±4.2)

### 3 · „Klarer Favorit“ wie in Schritt 4b (Näherung: Tabelle ≥ 0,6 Punkte je Spiel, letzte 6 ≥ 6 Punkte mit gleicher Torrichtung, Spielort nicht dagegen) – am Preis
- Einstellen: alle +0.2 % je Einsatz (2065 Wetten, Treffer 64 %; ±3.6) · Favorit daheim +2.1 % je Einsatz (1006 Wetten, Treffer 73 %; ±4.2) · Favorit auswärts -1.5 % je Einsatz (1059 Wetten, Treffer 56 %; ±5.7)
- Nachprüfen: alle -4.2 % je Einsatz (857 Wetten, Treffer 61 %; ±5.6) · Favorit daheim -0.2 % je Einsatz (407 Wetten, Treffer 71 %; ±6.8) · Favorit auswärts -7.8 % je Einsatz (450 Wetten, Treffer 53 %; ±8.7)
- in diesen Spielen: Beide treffen – Ja -8.2 % je Einsatz (2922 Wetten, Treffer 51 %; ±3.4) · Beide treffen – Nein -4.8 % je Einsatz (2922 Wetten, Treffer 49 %; ±3.6)
  Über 2,5 -6.8 % je Einsatz (2922 Wetten, Treffer 57 %; ±3.1) · Unter 2,5 -6.7 % je Einsatz (2922 Wetten, Treffer 43 %; ±4.1)
  Über 2,5, wenn der Favorit mehrfach 3+ Tore schoss: -6.5 % je Einsatz (1757 Wetten, Treffer 60 %; ±3.8)

### 4 · Tor-Märkte: Welche Zahl sagt am meisten? (Fehlermaß auf den Nachprüf-Spielen, kleiner = besser)
- Über 2,5: Grundwert 0.6896 · letzte 6 (Anteil beider Teams) 0.6894 · Saison (Anteil beider Teams) 0.6875 · Tore je Spiel der Saison (beide Teams) 0.6869 · xG je Spiel der Saison (beide Teams) 0.6867 · alle vier 0.6858 · Markt 0.6762
- Beide treffen – Ja: Grundwert 0.6884 · letzte 6 (Anteil beider Teams) 0.6876 · Saison (Anteil beider Teams) 0.6869 · Tore je Spiel der Saison (beide Teams) 0.6856 · xG je Spiel der Saison (beide Teams) 0.6860 · alle vier 0.6848 · Markt 0.6808

### 5 · Tor-Muster der letzten 6 am Preis (alle Spiele)
- Über 2,5 – beide Teams 4+ von 6 über: -5.2 % je Einsatz (2666 Wetten, Treffer 58 %; ±3.2)
- Unter 2,5 – beide Teams höchstens 2 von 6 über: -3.2 % je Einsatz (1481 Wetten, Treffer 55 %; ±4.6)
- Beide treffen – Ja – bei beiden 4+ von 6: -4.9 % je Einsatz (2754 Wetten, Treffer 57 %; ±3.2)
- Beide treffen – Nein – bei beiden höchstens 2 von 6: -4.8 % je Einsatz (1309 Wetten, Treffer 51 %; ±5.2)
- Unter 2,5 – kein Team mit mehrfach 3+ Toren (feste Gegenangabe greift nicht): -6.0 % je Einsatz (8434 Wetten, Treffer 50 %; ±2.1)
- Unter 2,5 – ein Team mit mehrfach 3+ Toren (Gegenangabe greift): -10.0 % je Einsatz (7033 Wetten, Treffer 42 %; ±2.6)

### 6 · Was kostet welcher Markt? Preis im Mittel (wenn der Markt recht hat) und tatsächlicher Ertrag bei blindem Spielen
- Heimsieg: Preis -5.9 % · tatsächlich -6.0 % je Einsatz (15467 Wetten, Treffer 44 %; ±2.0)
- Auswärtssieg: Preis -9.0 % · tatsächlich -12.3 % je Einsatz (15467 Wetten, Treffer 31 %; ±2.5)
- Über 2,5: Preis -5.8 % · tatsächlich -5.2 % je Einsatz (15467 Wetten, Treffer 53 %; ±1.5)
- Unter 2,5: Preis -7.1 % · tatsächlich -7.8 % je Einsatz (15467 Wetten, Treffer 47 %; ±1.6)
- Beide treffen – Ja: Preis -6.2 % · tatsächlich -5.1 % je Einsatz (15467 Wetten, Treffer 54 %; ±1.4)
- Beide treffen – Nein: Preis -7.6 % · tatsächlich -8.7 % je Einsatz (15467 Wetten, Treffer 46 %; ±1.6)

### 7 · Ab wann trägt die Tabelle? „Der Tabellenhöhere gewinnt“ nach Zahl der Saisonspiele (Spiele mit Abstand ≥ 0,6 Punkte je Spiel)
- 6 bis 9 Saisonspiele: 56.3 % (620 von 1101)
- 10 bis 14 Saisonspiele: 56.0 % (619 von 1105)
- 15 bis 21 Saisonspiele: 59.4 % (776 von 1307)
- 22 bis 29 Saisonspiele: 63.9 % (860 von 1346)
- 30 bis … Saisonspiele: 62.0 % (719 von 1160)

### 8 · Ligen: Wie oft gibt es einen hohen Favoriten, und wie oft gewinnt der Tabellenhöhere?
- Bundesliga: Favorit ab 70 % laut Markt in 15 % der Spiele · Tabellenhöherer gewinnt 50 % · Remis 26 %
- 2. Bundesliga: Favorit ab 70 % laut Markt in 2 % der Spiele · Tabellenhöherer gewinnt 44 % · Remis 25 %
- Premier League: Favorit ab 70 % laut Markt in 15 % der Spiele · Tabellenhöherer gewinnt 51 % · Remis 23 %
- Championship: Favorit ab 70 % laut Markt in 4 % der Spiele · Tabellenhöherer gewinnt 44 % · Remis 26 %
- League One: Favorit ab 70 % laut Markt in 3 % der Spiele · Tabellenhöherer gewinnt 47 % · Remis 25 %
- La Liga: Favorit ab 70 % laut Markt in 12 % der Spiele · Tabellenhöherer gewinnt 49 % · Remis 26 %
- Serie A: Favorit ab 70 % laut Markt in 11 % der Spiele · Tabellenhöherer gewinnt 53 % · Remis 26 %
- Ligue 1: Favorit ab 70 % laut Markt in 12 % der Spiele · Tabellenhöherer gewinnt 50 % · Remis 23 %
- Eredivisie: Favorit ab 70 % laut Markt in 22 % der Spiele · Tabellenhöherer gewinnt 51 % · Remis 26 %
- Liga Portugal: Favorit ab 70 % laut Markt in 25 % der Spiele · Tabellenhöherer gewinnt 54 % · Remis 24 %
- Süper Lig: Favorit ab 70 % laut Markt in 12 % der Spiele · Tabellenhöherer gewinnt 49 % · Remis 24 %
- Schottland Premiership: Favorit ab 70 % laut Markt in 21 % der Spiele · Tabellenhöherer gewinnt 53 % · Remis 22 %

### 9 · Remis-Risiko bei Sieg-Tipps: Wie oft endet es unentschieden, je nach Markt-Wahrscheinlichkeit des Favoriten?
- Favorit 40–50 %: Favorit gewinnt 46 % · Remis 27 % · Favorit verliert 26 % (5487 Spiele)
- Favorit 50–60 %: Favorit gewinnt 55 % · Remis 26 % · Favorit verliert 19 % (3397 Spiele)
- Favorit 60–70 %: Favorit gewinnt 64 % · Remis 21 % · Favorit verliert 15 % (2007 Spiele)
- Favorit 70–80 %: Favorit gewinnt 74 % · Remis 17 % · Favorit verliert 8 % (1155 Spiele)
- Favorit 80–100 %: Favorit gewinnt 85 % · Remis 9 % · Favorit verliert 6 % (611 Spiele)
