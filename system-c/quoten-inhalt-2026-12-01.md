# Was steckt in den Quoten? · 01.12.2026

Frage des Nutzers vom 01.12.2026: was in den Sieg-Quoten, in den Quoten für Über/Unter 2,5 und für „Beide treffen“ Ja/Nein
alles drinsteht. Werkzeug: `werkzeuge/c_inhalt.py` (Lauf 01.12.2026). Daten: FootyStats `league-matches`, 46 Ligen, 2020/21 bis
30.11.2026, 94.101 Spiele. Forschung – keine Regel, kein System geändert.

## Lesart (Claude)

1. **Preis.** Der Anbieter schlägt im Mittel 8,1 % (Sieg/Remis/Sieg), 6,9 % (Über/Unter 2,5) und 7,5 % (Beide treffen) auf. Die
   Marge zahlt vor allem die unwahrscheinliche Seite: Heimsieg bei unter 25 % kostet −12,7 %, bei über 70 % nur −3,0 %;
   Auswärtssieg −16,8 % gegen −3,0 %. „Beide treffen – Nein“ ist in jeder Lage teurer (−8,4 %) als „Ja“ (−5,5 %).
2. **Ehrlichkeit.** Die Quoten stimmen: Sagt der Markt 47 %, trifft es in 47 % ein – in allen drei Märkten, über die ganze
   Breite. Einzige sichtbare Schieflage: „Beide treffen – Ja“ fällt bei niedriger Markt-Wahrscheinlichkeit etwas öfter, als die
   Quote sagt (40 % → 43 %, 46 % → 48 %).
3. **Inhalt.** Die Sieg-Quote lässt sich zu 83–86 % aus öffentlichen Zahlen nachbauen, die Tor-Quote zu 71–75 %, „Beide treffen“
   zu 68 %. In der Sieg-Quote steckt vor allem die **langfristige Stärke** (Ranglisten über Jahre: allein 77 %); die Stärke der
   laufenden Saison fügt nur 0,5 Punkte hinzu, die **Form der letzten 5 Spiele nichts**. In den Tor-Quoten steckt das
   **Tor-Profil beider Teams** (allein 59–64 %) und das **Tor-Niveau der Liga** (allein 32–34 %); Stärke und Form fast nichts.
4. **Mehrwissen.** Der Rest der Quote (14–32 %) ist kein Rauschen, sondern echtes Wissen: Wo die Quote vom Nachbau abweicht,
   hat die Quote recht (Gewicht 0,95–0,98 bei Sieg und Über 2,5; 0,85 bei „Beide treffen“). Von dem, was die Quote über den
   Ausgang weiß, stecken 87 % (Sieg), 73 % (Über 2,5) und 65 % (Beide treffen) schon in den Zahlen. Was der Rest ist, zeigen
   diese Daten nicht – naheliegend sind Aufstellungen, Ausfälle, Kaderänderungen und das Geld gut informierter Wetter.
5. **Zusammenhang.** Die Remis-Quote ergibt sich zu 92 % aus Tor-Quote und Abstand der Sieg-Quoten, „Beide treffen“ zu 87 % aus
   Tor- und Sieg-Quoten. Sieg- und Tor-Quote selbst sind fast unabhängig (3 %).

---

## Was steckt in den Quoten?
- Spiele: 94101 · mit mindestens 5 Saisonspielen je Team: 79584 · gelernt an 61114 (2020/21–2024/25), gemessen an 18470 (2025/26–2026/27)

### 1 · Preis: die Marge und wer sie zahlt (Ertrag je Einsatz bei blindem Spielen, alle Spiele)
- Heimsieg: gesamt -7.7 % · nach Markt-Wahrscheinlichkeit: 0–25 %: -12.7 % (10371) · 25–40 %: -10.1 % (28384) · 40–55 %: -6.3 % (32136) · 55–70 %: -4.4 % (15503) · 70–100 %: -3.0 % (6358)
- Remis: gesamt -7.8 % · nach Markt-Wahrscheinlichkeit: 0–25 %: -10.6 % (36089) · 25–40 %: -6.0 % (56556) · 40–55 %: – · 55–70 %: – · 70–100 %: –
- Auswärtssieg: gesamt -10.9 % · nach Markt-Wahrscheinlichkeit: 0–25 %: -16.8 % (34257) · 25–40 %: -9.0 % (37575) · 40–55 %: -5.1 % (14684) · 55–70 %: -4.6 % (4617) · 70–100 %: -3.0 % (1619)
- Über 2,5: gesamt -6.4 % · nach Markt-Wahrscheinlichkeit: 0–25 %: – · 25–40 %: -7.5 % (9839) · 40–55 %: -6.8 % (52644) · 55–70 %: -5.4 % (27895) · 70–100 %: -4.1 % (2693)
- Unter 2,5: gesamt -6.9 % · nach Markt-Wahrscheinlichkeit: 0–25 %: -16.8 % (866) · 25–40 %: -10.1 % (14499) · 40–55 %: -6.0 % (53850) · 55–70 %: -6.7 % (23346) · 70–100 %: -3.7 % (584)
- Beide treffen – Ja: gesamt -5.5 % · nach Markt-Wahrscheinlichkeit: 0–25 %: – · 25–40 %: -2.8 % (3346) · 40–55 %: -5.4 % (54644) · 55–70 %: -6.1 % (33238) · 70–100 %: -7.4 % (647)
- Beide treffen – Nein: gesamt -8.4 % · nach Markt-Wahrscheinlichkeit: 0–25 %: – · 25–40 %: -8.3 % (13922) · 40–55 %: -8.3 % (65508) · 55–70 %: -9.1 % (12310) · 70–100 %: –
- Aufschlag des Anbieters (Summe der Kehrwerte minus 1): Sieg/Remis/Sieg 8.1 % · Über/Unter 2,5 6.9 % · Beide treffen 7.5 %

### 2 · Ehrlichkeit: Markt-Wahrscheinlichkeit gegen tatsächliche Häufigkeit (alle Spiele)
- Heimsieg (Markt sagt % → eingetroffen %): 17 → 17 · 30 → 29 · 39 → 39 · 47 → 47 · 58 → 57 · 75 → 74
- Remis (Markt sagt % → eingetroffen %): 14 → 15 · 22 → 22 · 25 → 26 · 27 → 28 · 29 → 30 · 31 → 32
- Auswärtssieg (Markt sagt % → eingetroffen %): 9 → 9 · 19 → 18 · 26 → 25 · 33 → 32 · 42 → 42 · 61 → 61
- Über 2,5 (Markt sagt % → eingetroffen %): 36 → 37 · 43 → 44 · 49 → 48 · 53 → 53 · 59 → 59 · 68 → 68
- Beide treffen – Ja (Markt sagt % → eingetroffen %): 40 → 43 · 46 → 48 · 51 → 51 · 54 → 55 · 58 → 58 · 65 → 64

### 3 · Inhalt: Wie viel der Quote lässt sich aus öffentlichen Zahlen nachbauen? (Anteil erklärt, gemessen am ungesehenen Zeitraum)
- **Heimsieg**: aus allen Zahlen zusammen erklärt 83 % (einfache Rechnung) bzw. 86 % (lernendes Modell)
  - Liga und Jahreszeit: allein 2 % · fehlt sie, sinkt das Ganze um 0.8 Punkte
  - langfristige Stärke (Ranglisten über Jahre): allein 77 % · fehlt sie, sinkt das Ganze um 7.2 Punkte
  - Stärke dieser Saison (Punkte, Tore, xG, Schüsse): allein 73 % · fehlt sie, sinkt das Ganze um 0.5 Punkte
  - Form der letzten 5 Spiele: allein 31 % · fehlt sie, sinkt das Ganze um 0.0 Punkte
  - Tor-Profil beider Teams (Tore, xG, Tor-Rechnung): allein 74 % · fehlt sie, sinkt das Ganze um 0.0 Punkte
  - Umstände (Ruhetage, Saisonphase): allein 0 % · fehlt sie, sinkt das Ganze um -0.0 Punkte
- **Auswärtssieg**: aus allen Zahlen zusammen erklärt 83 % (einfache Rechnung) bzw. 85 % (lernendes Modell)
  - Liga und Jahreszeit: allein 1 % · fehlt sie, sinkt das Ganze um 0.7 Punkte
  - langfristige Stärke (Ranglisten über Jahre): allein 76 % · fehlt sie, sinkt das Ganze um 7.2 Punkte
  - Stärke dieser Saison (Punkte, Tore, xG, Schüsse): allein 73 % · fehlt sie, sinkt das Ganze um 0.5 Punkte
  - Form der letzten 5 Spiele: allein 31 % · fehlt sie, sinkt das Ganze um 0.0 Punkte
  - Tor-Profil beider Teams (Tore, xG, Tor-Rechnung): allein 74 % · fehlt sie, sinkt das Ganze um 0.3 Punkte
  - Umstände (Ruhetage, Saisonphase): allein 0 % · fehlt sie, sinkt das Ganze um -0.0 Punkte
- **Über 2,5**: aus allen Zahlen zusammen erklärt 71 % (einfache Rechnung) bzw. 75 % (lernendes Modell)
  - Liga und Jahreszeit: allein 34 % · fehlt sie, sinkt das Ganze um 6.5 Punkte
  - langfristige Stärke (Ranglisten über Jahre): allein 7 % · fehlt sie, sinkt das Ganze um 1.5 Punkte
  - Stärke dieser Saison (Punkte, Tore, xG, Schüsse): allein -0 % · fehlt sie, sinkt das Ganze um 0.1 Punkte
  - Form der letzten 5 Spiele: allein -1 % · fehlt sie, sinkt das Ganze um -0.0 Punkte
  - Tor-Profil beider Teams (Tore, xG, Tor-Rechnung): allein 64 % · fehlt sie, sinkt das Ganze um 29.3 Punkte
  - Umstände (Ruhetage, Saisonphase): allein -2 % · fehlt sie, sinkt das Ganze um 0.4 Punkte
- **Beide treffen – Ja**: aus allen Zahlen zusammen erklärt 68 % (einfache Rechnung) bzw. 68 % (lernendes Modell)
  - Liga und Jahreszeit: allein 32 % · fehlt sie, sinkt das Ganze um 7.3 Punkte
  - langfristige Stärke (Ranglisten über Jahre): allein -1 % · fehlt sie, sinkt das Ganze um 2.0 Punkte
  - Stärke dieser Saison (Punkte, Tore, xG, Schüsse): allein -6 % · fehlt sie, sinkt das Ganze um 0.1 Punkte
  - Form der letzten 5 Spiele: allein -6 % · fehlt sie, sinkt das Ganze um 0.0 Punkte
  - Tor-Profil beider Teams (Tore, xG, Tor-Rechnung): allein 59 % · fehlt sie, sinkt das Ganze um 31.3 Punkte
  - Umstände (Ruhetage, Saisonphase): allein -7 % · fehlt sie, sinkt das Ganze um 0.2 Punkte

### 4 · Mehrwissen: Was die Quote über die Zahlen hinaus enthält – sagt es Ergebnisse voraus? (ungesehener Zeitraum)
- Heimsieg: Gewicht des Nachbaus 1.02 · Gewicht des Mehrwissens 0.95 (±0.12) – 1,00 hieße: voll zu glauben. Vorhersagegüte: ohne alles 0.6862 · Nachbau aus Zahlen 0.6373 · Quote 0.6302 → von dem, was die Quote weiß, steckt 87 % schon in den Zahlen
  - wo die Quote am weitesten vom Nachbau abweicht (je 5 % der Spiele): Quote höher – Nachbau 44 %, Quote 57 %, eingetroffen 54 % · Quote tiefer – Nachbau 50 %, Quote 38 %, eingetroffen 39 %
- Auswärtssieg: Gewicht des Nachbaus 1.00 · Gewicht des Mehrwissens 0.98 (±0.13) – 1,00 hieße: voll zu glauben. Vorhersagegüte: ohne alles 0.6140 · Nachbau aus Zahlen 0.5719 · Quote 0.5653 → von dem, was die Quote weiß, steckt 87 % schon in den Zahlen
  - wo die Quote am weitesten vom Nachbau abweicht (je 5 % der Spiele): Quote höher – Nachbau 25 %, Quote 36 %, eingetroffen 36 % · Quote tiefer – Nachbau 31 %, Quote 21 %, eingetroffen 20 %
- Über 2,5: Gewicht des Nachbaus 0.88 · Gewicht des Mehrwissens 0.98 (±0.14) – 1,00 hieße: voll zu glauben. Vorhersagegüte: ohne alles 0.6912 · Nachbau aus Zahlen 0.6777 · Quote 0.6727 → von dem, was die Quote weiß, steckt 73 % schon in den Zahlen
  - wo die Quote am weitesten vom Nachbau abweicht (je 5 % der Spiele): Quote höher – Nachbau 57 %, Quote 68 %, eingetroffen 69 % · Quote tiefer – Nachbau 49 %, Quote 39 %, eingetroffen 41 %
- Beide treffen – Ja: Gewicht des Nachbaus 0.82 · Gewicht des Mehrwissens 0.85 (±0.17) – 1,00 hieße: voll zu glauben. Vorhersagegüte: ohne alles 0.6884 · Nachbau aus Zahlen 0.6832 · Quote 0.6805 → von dem, was die Quote weiß, steckt 65 % schon in den Zahlen
  - wo die Quote am weitesten vom Nachbau abweicht (je 5 % der Spiele): Quote höher – Nachbau 55 %, Quote 64 %, eingetroffen 64 % · Quote tiefer – Nachbau 50 %, Quote 41 %, eingetroffen 45 %

### 5 · Wie hängen die drei Märkte aneinander? (alle Spiele mit allen Quoten)
- „Beide treffen“ aus der Tor-Quote allein: 40 % · aus Tor-Quote und Sieg-Quoten: 87 %
- Tor-Quote aus den Sieg-Quoten allein: 65 % · Remis-Quote aus Tor-Quote und Abstand der Sieg-Quoten: 92 %
- Sieg-Quote (Heim gegen Gast) aus der Tor-Quote allein: 3 %
  - ausgeglichenes Spiel (Sieg-Quoten nah beieinander): Markt sagt Über 2,5 48 %, Beide treffen 54 %, Remis 28 %
  - klarer Favorit: Markt sagt Über 2,5 56 %, Beide treffen 51 %, Remis 20 %
