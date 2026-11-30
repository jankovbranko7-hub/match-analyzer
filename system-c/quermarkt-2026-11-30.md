# Quermarkt-Test · Quoten gegeneinander lesen (30.11.2026)

Auftrag des Nutzers vom 30.11.2026: „Fable 5.2 sollte den Weg finden, den nicht alle mitgehen, sondern das gewisse Etwas.“
Forschung – **keine Regel, kein System geändert**; im Sports-Mole-Check bleiben Quoten für die Tippwahl ausgeschlossen.

**Idee.** Nicht Teams gegen die Quote lesen (das tun alle, und der Preis weiß es schon), sondern die Quoten gegeneinander: Die
Hauptmärkte (Sieg/Remis/Sieg, Über/Unter 2,5) sind am schärfsten bepreist. Aus ihnen folgt je Spiel ein Torbild (erwartete
Tore Heim und Gast) und daraus, was die Nebenmärkte kosten müssten. Gespielt würde nur, wo ein Nebenmarkt – oder ein einzelner
Anbieter – davon abweicht.

**Teil 1** (`werkzeuge/c_quer.py`, Lauf 30.11.2026; zweiter Lauf als Gegenprobe: gleich): 92.494 Ligaspiele, 46 Ligen, 2020/21
bis heute, FootyStats-Quoten (eine Quote je Markt), drei Zeiträume A1 | A2 | B.
**Teil 2** (`werkzeuge/c_quer_preis.py`, Lauf 30.11.2026, 22:41 `date`): **Probe** von 1.300 Spielen aus zwölf Ligen (2024/25
bis 2026/27) mit dem Quotenvergleich von 16 bis 30 Anbietern je Spiel (FootyStats `match`, Feld `odds_comparison`); scharfe
Linie = Pinnacle; Torbild-Eichung nur aus 56.111 Spielen der Jahre 2020/21–2023/24.

## Lesart (Claude)

1. **Die Hauptmärkte wissen mehr als die Nebenmärkte – in jedem Zeitraum.** Das Gewicht des Quer-Signals neben dem Preis des
   Nebenmarkts liegt in allen drei Zeiträumen über der Zufallsgrenze bei Über/Unter 1,5 (+0,24 | +0,34 | +0,74), Über/Unter 3,5
   (+0,44 | +0,39 | +0,39), Remis (+0,42 | +0,85 | +0,99), Tor in der 1. Halbzeit (+0,78 | +0,53 | +0,74) und Sieg zu null;
   bei „Beide treffen“ ist es positiv, aber für sich nicht gesichert (+0,16 | +0,20 | +0,22). Das ist kein Zufallsfund, sondern
   Bau des Marktes: Nebenmärkte werden gröber gepflegt.
2. **Zur einfachen Quote reicht das nur bis etwa null.** Bestes Ergebnis in Teil 1: „Unter 3,5“ im obersten Zehntel des
   Quer-Signals +3,0 % | −1,6 % | −1,3 %, zusammen +0,9 % (±1,6; 7.501 Wetten; Lücke +3,0, in allen drei Zeiträumen positiv).
   Blind kostet derselbe Markt −2,7 % bis −4,9 %. Märkte mit großer Marge (zu null, Sieg zu null, Unter 1,5, Über 3,5) bleiben
   auch im besten Zehntel tief im Minus.
3. **Mit dem besten Preis vieler Anbieter dreht es in der Probe ins Plus.** Nebenmärkte „Beide treffen“ und Über/Unter 1,5
   und 3,5, gespielt nur, wenn der beste Preis über dem fairen Preis aus dem Torbild der Pinnacle-Linie liegt (Ausreißer über
   8 % der Anbieter-Mitte ausgeschlossen): **+9,4 % | +7,9 %, zusammen +8,7 % (±7,6; 781 Wetten)**; Treffer 56,6 % bei fairen
   53,4 %. Davon „Unter 3,5“ +6,8 % | +7,9 % (309 Wetten, mittlere Quote 1,53) – derselbe Markt, der schon in Teil 1 als
   einziger um null lag. Nur mit hierzulande gängigen Anbietern (Unibet, Tipico, Betway, 888Sport, Betsson, bet365, bwin,
   Interwetten, Cashpoint): +5,3 % | +24,1 %, zusammen +11,9 % (±11,6; 373).
   Zum Vergleich in derselben Probe: Sieg/Remis/Sieg gegen Pinnacle etwa null (−1,0 % ±8,5), Doppelte Chance im Minus.
4. **Das ist ein Hinweis, kein Nachweis.** (a) 781 Wetten aus 1.300 Spielen; mehrere Wetten je Spiel hängen zusammen, die
   Schwankung ist also größer als angegeben. (b) Sechs Marktgruppen und mehrere Schwellen geprüft – eine davon sieht auch ohne
   Wirkung gut aus. (c) FootyStats nennt den Zeitpunkt der Quoten nicht; ob der beste Preis und die Pinnacle-Linie gleichzeitig
   galten, ist offen. (d) Anbieter begrenzen Kunden, die dauerhaft beste Preise nehmen; die deutsche Wettsteuer (5,3 %) frisst
   einen Teil. (e) In Teil 1 schrumpft die Zahl der abweichenden Spiele von Zeitraum zu Zeitraum – der Markt wird stimmiger.
5. **Wie es sich klären ließe** (nichts davon ist gestartet):
   - *Große Sammlung:* derselbe Test an 10.000 bis 15.000 Spielen statt 1.300 – ein Abruf je Spiel, rund 8 bis 10 Stunden
     FootyStats-Limit. Die Spielregel steht dann vorher fest (Punkt 3), geprüft wird in drei Zeiträumen.
   - *Probelauf nach vorn:* jeden Tag vor dem Anstoß die Spiele mit „Preis über fair“ samt Uhrzeit, Anbieter und Quote
     notieren und nach Abpfiff auswerten – nur so lässt sich klären, ob es die Preise am Schalter wirklich gab.

**Grenzen:** Torbild aus zwei unabhängigen Poisson-Verteilungen – grob, darum Eichung bzw. Rangfolge statt Rohwert. Quoten
aus dem FootyStats-Datenstrom. Rund 250 Zeilen in beiden Teilen – einzelne Sterne entstehen auch durch Zufall.

---

# Teil 1 · Ausgabe von `c_quer.py`

## Quermarkt-Test: Nebenmärkte gegen das Torbild der Hauptmärkte
- Spiele mit Quoten für Sieg/Remis/Sieg und Über/Unter 2,5: 92494 (A1 41228, A2 28799, B 22467)
- Torbild im Mittel: Tore gesamt 2.75 (tatsächlich 2.72) · Heim 1.53 (1.50) · Gast 1.22 (1.21)
- je Zeile: Ertrag je Einsatz (± 2 Standardfehler; Wetten) · Lücke Treffer − Markt, A1 | A2 | B

### 1 · Beide treffen

#### Beide treffen – Ja
- Spiele: 91128 · blind: -5.6 % (±0.9; 40537) · Lücke +0.5 | -5.8 % (±1.1; 28275) · Lücke +0.3 | -5.1 % (±1.2; 22316) · Lücke +0.7*
- Gewicht des Quer-Signals neben dem Markt (0 = weiß nichts Zusätzliches): +0.16 (±0.18) | +0.20 (±0.22) | +0.22 (±0.29)
  - unterstes Fünftel (Torbild am tiefsten unter dem Preis): -5.9 % (±2.0; 8108) · Lücke +0.3 | -6.6 % (±2.2; 6702) · Lücke -0.3 | -6.0 % (±2.0; 7754) · Lücke +0.1
  - 2. Fünftel: -6.3 % (±2.0; 8107) · Lücke -0.1 | -7.2 % (±2.3; 5988) · Lücke -0.5 | -5.7 % (±2.2; 6115) · Lücke +0.5
  - 3. Fünftel: -5.7 % (±2.0; 8107) · Lücke +0.2 | -6.4 % (±2.5; 5224) · Lücke +0.1 | -4.8 % (±2.9; 3741) · Lücke +0.9
  - 4. Fünftel: -6.0 % (±2.0; 8107) · Lücke +0.3 | -5.7 % (±2.5; 5183) · Lücke +0.5 | -3.5 % (±3.4; 2813) · Lücke +1.6
  - oberstes Fünftel (Torbild am höchsten über dem Preis): -4.0 % (±2.1; 8108) · Lücke +1.6* | -2.6 % (±2.6; 5178) · Lücke +2.2* | -3.1 % (±4.2; 1893) · Lücke +2.1
- Spielregel 1 – oberstes Zehntel: -4.4 % (±3.1; 4054) · Lücke +1.4 | -1.6 % (±3.7; 2678) · Lücke +2.8* | -2.6 % (±6.6; 792) · Lücke +2.7 → zusammen -3.2 % (±2.2; 7524) · Lücke +2.1*
- Spielregel 2 – Rechnung aus den früheren Zeiträumen sagt „Quote mindestens 3 % zu hoch“: A2: – (4) | B: – (18)

#### Beide treffen – Nein
- Spiele: 91128 · blind: -8.1 % (±1.0; 40537) · Lücke -0.5 | -8.1 % (±1.2; 28275) · Lücke -0.3 | -9.4 % (±1.4; 22316) · Lücke -0.7*
- Gewicht des Quer-Signals neben dem Markt (0 = weiß nichts Zusätzliches): +0.16 (±0.18) | +0.20 (±0.22) | +0.22 (±0.29)
  - unterstes Fünftel (Torbild am tiefsten unter dem Preis): -9.7 % (±2.1; 8108) · Lücke -1.6* | -11.4 % (±2.7; 5178) · Lücke -2.2* | -11.8 % (±4.5; 1893) · Lücke -2.1
  - 2. Fünftel: -7.6 % (±2.2; 8107) · Lücke -0.3 | -8.6 % (±2.7; 5183) · Lücke -0.5 | -11.0 % (±3.8; 2813) · Lücke -1.6
  - 3. Fünftel: -7.7 % (±2.2; 8107) · Lücke -0.2 | -7.7 % (±2.7; 5224) · Lücke -0.1 | -10.1 % (±3.3; 3741) · Lücke -0.9
  - 4. Fünftel: -7.2 % (±2.2; 8107) · Lücke +0.1 | -6.6 % (±2.6; 5988) · Lücke +0.5 | -9.3 % (±2.6; 6115) · Lücke -0.5
  - oberstes Fünftel (Torbild am höchsten über dem Preis): -8.2 % (±2.2; 8108) · Lücke -0.3 | -6.9 % (±2.5; 6702) · Lücke +0.3 | -8.1 % (±2.3; 7754) · Lücke -0.1
- Spielregel 1 – oberstes Zehntel: -7.1 % (±3.1; 4054) · Lücke +0.2 | -7.8 % (±3.5; 3421) · Lücke -0.1 | -9.3 % (±3.5; 3393) · Lücke -0.7 → zusammen -8.0 % (±1.9; 10868) · Lücke -0.2
- Spielregel 2 – Rechnung aus den früheren Zeiträumen sagt „Quote mindestens 3 % zu hoch“: A2: – (3) | B: – (12)

#### Beide treffen – Ja, nur Quote ab 2,00
- Spiele: 17415 · blind: -3.9 % (±2.3; 8725) · Lücke +2.0* | -4.1 % (±2.9; 5237) · Lücke +2.2* | -2.8 % (±3.7; 3453) · Lücke +2.6*
- Gewicht des Quer-Signals neben dem Markt (0 = weiß nichts Zusätzliches): +0.00 (±0.30) | -0.02 (±0.37) | +0.22 (±0.53)
  - unterstes Fünftel (Torbild am tiefsten unter dem Preis): -5.1 % (±5.1; 1745) · Lücke +1.6 | -1.9 % (±5.8; 1377) · Lücke +3.3* | -3.8 % (±5.8; 1387) · Lücke +2.2
  - 2. Fünftel: -0.1 % (±5.0; 1745) · Lücke +3.8* | -6.6 % (±5.9; 1292) · Lücke +0.9 | -3.9 % (±7.0; 931) · Lücke +2.0
  - 3. Fünftel: -5.7 % (±5.0; 1745) · Lücke +1.1 | -5.5 % (±6.7; 994) · Lücke +1.5 | +3.1 % (±9.0; 578) · Lücke +5.2*
  - 4. Fünftel: -3.5 % (±5.1; 1745) · Lücke +2.1 | -6.2 % (±8.0; 695) · Lücke +1.1 | -3.3 % (±12.6; 299) · Lücke +2.2
  - oberstes Fünftel (Torbild am höchsten über dem Preis): -5.2 % (±5.2; 1745) · Lücke +1.4 | -0.4 % (±7.3; 879) · Lücke +3.8* | -5.7 % (±13.7; 258) · Lücke +1.7
- Spielregel 1 – oberstes Zehntel: -3.8 % (±7.5; 873) · Lücke +2.1 | +1.7 % (±9.7; 508) · Lücke +4.7* | -7.4 % (±19.7; 123) · Lücke +1.4 → zusammen -2.3 % (±5.7; 1504) · Lücke +2.9*
- Spielregel 2 – Rechnung aus den früheren Zeiträumen sagt „Quote mindestens 3 % zu hoch“: A2: – (2) | B: – (25)

### 2 · Über/Unter 1,5 und 3,5 (aus dem Torbild von Über/Unter 2,5)

#### Über 1,5
- Spiele: 90463 · blind: -3.9 % (±0.6; 40328) · Lücke -0.6* | -4.9 % (±0.7; 27850) · Lücke -1.4* | -5.1 % (±0.7; 22285) · Lücke -1.4*
- Gewicht des Quer-Signals neben dem Markt (0 = weiß nichts Zusätzliches): +0.24 (±0.18)* | +0.34 (±0.17)* | +0.74 (±0.31)*
  - unterstes Fünftel (Torbild am tiefsten unter dem Preis): -4.3 % (±1.1; 8066) · Lücke -1.0* | -6.8 % (±1.2; 8229) · Lücke -2.9* | -6.4 % (±1.0; 10443) · Lücke -2.6*
  - 2. Fünftel: -4.1 % (±1.2; 8065) · Lücke -0.9 | -4.2 % (±1.5; 5141) · Lücke -0.8 | -5.3 % (±1.7; 4388) · Lücke -1.3*
  - 3. Fünftel: -4.4 % (±1.3; 8069) · Lücke -1.0* | -4.8 % (±1.4; 6621) · Lücke -1.3* | -2.9 % (±1.8; 4107) · Lücke +0.2
  - 4. Fünftel: -4.4 % (±1.3; 8063) · Lücke -0.9 | -4.1 % (±1.6; 4908) · Lücke -0.8 | -3.6 % (±2.3; 2517) · Lücke -0.4
  - oberstes Fünftel (Torbild am höchsten über dem Preis): -2.1 % (±1.3; 8065) · Lücke +0.8 | -2.2 % (±2.3; 2951) · Lücke +0.8 | -2.1 % (±4.1; 830) · Lücke +1.2
- Spielregel 1 – oberstes Zehntel: -1.2 % (±1.9; 4033) · Lücke +1.4 | -2.5 % (±3.0; 1948) · Lücke +0.6 | -1.1 % (±5.4; 469) · Lücke +1.8 → zusammen -1.6 % (±1.6; 6450) · Lücke +1.2*
- Spielregel 2 – Rechnung aus den früheren Zeiträumen sagt „Quote mindestens 3 % zu hoch“: A2: +2.8 % (±22.7; 121) · Lücke +6.2 | B: – (5)

#### Unter 1,5
- Spiele: 90463 · blind: -13.0 % (±1.5; 40328) · Lücke +0.6* | -11.6 % (±1.9; 27850) · Lücke +1.4* | -14.1 % (±2.2; 22285) · Lücke +1.4*
- Gewicht des Quer-Signals neben dem Markt (0 = weiß nichts Zusätzliches): +0.24 (±0.18)* | +0.34 (±0.17)* | +0.74 (±0.31)*
  - unterstes Fünftel (Torbild am tiefsten unter dem Preis): -15.5 % (±3.2; 8067) · Lücke -0.8 | -15.2 % (±5.4; 2951) · Lücke -0.8 | -23.2 % (±9.7; 830) · Lücke -1.2
  - 2. Fünftel: -11.3 % (±3.4; 8067) · Lücke +0.9 | -11.3 % (±4.4; 4910) · Lücke +0.8 | -12.7 % (±6.1; 2517) · Lücke +0.4
  - 3. Fünftel: -10.4 % (±3.4; 8063) · Lücke +1.0* | -10.6 % (±3.8; 6619) · Lücke +1.3* | -14.7 % (±4.7; 4107) · Lücke -0.2
  - 4. Fünftel: -12.2 % (±3.5; 8065) · Lücke +0.9 | -13.7 % (±4.4; 5141) · Lücke +0.8 | -12.1 % (±4.6; 4388) · Lücke +1.3*
  - oberstes Fünftel (Torbild am höchsten über dem Preis): -15.7 % (±3.7; 8066) · Lücke +1.0* | -10.1 % (±3.7; 8229) · Lücke +2.9* | -14.3 % (±3.4; 10443) · Lücke +2.6*
- Spielregel 1 – oberstes Zehntel: -15.5 % (±5.4; 4034) · Lücke +1.3* | -10.2 % (±4.9; 5059) · Lücke +3.2* | -13.5 % (±4.3; 6886) · Lücke +3.3* → zusammen -13.0 % (±2.8; 15979) · Lücke +2.8*
- Spielregel 2 – Rechnung aus den früheren Zeiträumen sagt „Quote mindestens 3 % zu hoch“: A2: – (5) | B: – (17)

#### Über 3,5
- Spiele: 90645 · blind: -14.4 % (±1.4; 40374) · Lücke -0.5* | -12.4 % (±1.7; 27968) · Lücke +0.2 | -12.4 % (±1.9; 22303) · Lücke +0.7*
- Gewicht des Quer-Signals neben dem Markt (0 = weiß nichts Zusätzliches): +0.44 (±0.17)* | +0.39 (±0.20)* | +0.39 (±0.34)*
  - unterstes Fünftel (Torbild am tiefsten unter dem Preis): -18.8 % (±3.0; 8075) · Lücke -2.5* | -17.1 % (±3.8; 4580) · Lücke -1.8* | -16.0 % (±6.5; 1615) · Lücke -1.9
  - 2. Fünftel: -15.4 % (±3.1; 8076) · Lücke -1.1* | -12.3 % (±4.0; 4579) · Lücke +0.1 | -10.1 % (±4.4; 3630) · Lücke +0.6
  - 3. Fünftel: -13.1 % (±3.1; 8084) · Lücke -0.2 | -13.0 % (±3.6; 5901) · Lücke -0.2 | -11.0 % (±3.9; 4794) · Lücke +0.7
  - 4. Fünftel: -12.2 % (±3.2; 8064) · Lücke +0.2 | -10.5 % (±4.0; 5134) · Lücke +1.0 | -13.8 % (±4.1; 4599) · Lücke -0.0
  - oberstes Fünftel (Torbild am höchsten über dem Preis): -12.8 % (±3.3; 8075) · Lücke +0.8 | -10.6 % (±3.4; 7774) · Lücke +1.4* | -12.8 % (±3.4; 7665) · Lücke +1.7*
- Spielregel 1 – oberstes Zehntel: -13.3 % (±4.7; 4039) · Lücke +0.8 | -10.6 % (±4.6; 4506) · Lücke +1.7* | -14.7 % (±4.9; 3968) · Lücke +1.7* → zusammen -12.7 % (±2.7; 12513) · Lücke +1.4*
- Spielregel 2 – Rechnung aus den früheren Zeiträumen sagt „Quote mindestens 3 % zu hoch“: A2: – (18) | B: – (16)

#### Unter 3,5
- Spiele: 90645 · blind: -2.7 % (±0.6; 40374) · Lücke +0.5* | -4.1 % (±0.8; 27968) · Lücke -0.2 | -4.9 % (±0.9; 22303) · Lücke -0.7*
- Gewicht des Quer-Signals neben dem Markt (0 = weiß nichts Zusätzliches): +0.44 (±0.17)* | +0.39 (±0.20)* | +0.39 (±0.34)*
  - unterstes Fünftel (Torbild am tiefsten unter dem Preis): -4.6 % (±1.3; 8075) · Lücke -0.8 | -5.4 % (±1.4; 7774) · Lücke -1.4* | -6.3 % (±1.4; 7665) · Lücke -1.7*
  - 2. Fünftel: -3.8 % (±1.4; 8078) · Lücke -0.2 | -5.0 % (±1.7; 5145) · Lücke -1.0 | -3.9 % (±1.9; 4607) · Lücke +0.0
  - 3. Fünftel: -3.4 % (±1.4; 8079) · Lücke +0.2 | -3.4 % (±1.7; 5890) · Lücke +0.2 | -5.2 % (±1.9; 4786) · Lücke -0.7
  - 4. Fünftel: -2.0 % (±1.4; 8067) · Lücke +1.1* | -4.1 % (±1.9; 4579) · Lücke -0.1 | -4.9 % (±2.3; 3630) · Lücke -0.6
  - oberstes Fünftel (Torbild am höchsten über dem Preis): +0.6 % (±1.4; 8075) · Lücke +2.5* | -1.7 % (±2.0; 4580) · Lücke +1.8* | -0.9 % (±3.4; 1615) · Lücke +1.9
- Spielregel 1 – oberstes Zehntel: +3.0 % (±2.1; 4038) · Lücke +3.8* | -1.6 % (±2.6; 2843) · Lücke +2.1* | -1.3 % (±5.6; 620) · Lücke +1.7 → zusammen +0.9 % (±1.6; 7501) · Lücke +3.0*
- Spielregel 2 – Rechnung aus den früheren Zeiträumen sagt „Quote mindestens 3 % zu hoch“: A2: -5.4 % (±10.0; 282) · Lücke +0.7 | B: – (38)

### 3 · Remis (aus Torzahl und Abstand)

#### Remis
- Spiele: 92494 · blind: -8.1 % (±1.6; 41228) · Lücke +0.6* | -6.9 % (±1.9; 28799) · Lücke +0.9* | -8.5 % (±2.2; 22467) · Lücke +0.7*
- Gewicht des Quer-Signals neben dem Markt (0 = weiß nichts Zusätzliches): +0.42 (±0.39)* | +0.85 (±0.31)* | +0.99 (±0.51)*
  - unterstes Fünftel (Torbild am tiefsten unter dem Preis): -5.1 % (±3.3; 8246) · Lücke +0.9 | -7.9 % (±4.6; 4266) · Lücke +0.1 | -10.2 % (±4.5; 4281) · Lücke -0.4
  - 2. Fünftel: -8.9 % (±3.3; 8245) · Lücke +0.1 | -5.6 % (±4.2; 5329) · Lücke +0.9 | -9.0 % (±4.7; 4265) · Lücke +0.1
  - 3. Fünftel: -8.2 % (±3.4; 8246) · Lücke +0.4 | -4.5 % (±4.0; 6153) · Lücke +1.4* | -10.8 % (±4.6; 4491) · Lücke -0.2
  - 4. Fünftel: -9.5 % (±3.5; 8245) · Lücke +0.2 | -9.3 % (±3.9; 6536) · Lücke +0.3 | -6.9 % (±4.7; 4609) · Lücke +1.3*
  - oberstes Fünftel (Torbild am höchsten über dem Preis): -8.8 % (±3.9; 8246) · Lücke +1.5* | -7.0 % (±4.5; 6515) · Lücke +1.7* | -6.0 % (±5.6; 4821) · Lücke +2.2*
- Spielregel 1 – oberstes Zehntel: -11.5 % (±5.8; 4123) · Lücke +1.3* | -5.9 % (±6.9; 3244) · Lücke +2.2* | -11.3 % (±8.3; 2548) · Lücke +1.2 → zusammen -9.6 % (±3.9; 9915) · Lücke +1.6*
- Spielregel 2 – Rechnung aus den früheren Zeiträumen sagt „Quote mindestens 3 % zu hoch“: A2: – (38) | B: +76.6 % (±170.3; 60) · Lücke +0.4

### 4 · Zu null und Sieg zu null

#### Heimteam zu null – Ja
- Spiele: 70296 · blind: -13.6 % (±1.5; 34787) · Lücke +0.4 | -13.6 % (±1.7; 25367) · Lücke +0.5 | -15.8 % (±2.6; 10142) · Lücke -0.3
- Gewicht des Quer-Signals neben dem Markt (0 = weiß nichts Zusätzliches): +0.40 (±0.16)* | +0.23 (±0.20)* | +0.40 (±0.41)
  - unterstes Fünftel (Torbild am tiefsten unter dem Preis): -16.2 % (±3.0; 6958) · Lücke -1.4* | -16.2 % (±4.5; 3125) · Lücke -1.5 | -18.3 % (±8.8; 742) · Lücke -1.9
  - 2. Fünftel: -14.1 % (±3.2; 6957) · Lücke -0.3 | -9.6 % (±4.0; 4279) · Lücke +1.2 | -17.5 % (±6.3; 1583) · Lücke -2.2
  - 3. Fünftel: -12.3 % (±3.2; 6957) · Lücke +0.9 | -11.2 % (±3.3; 6449) · Lücke +1.1 | -15.3 % (±5.0; 2572) · Lücke -0.2
  - 4. Fünftel: -14.8 % (±3.3; 6957) · Lücke +0.1 | -16.0 % (±3.4; 6516) · Lücke -0.2 | -15.1 % (±4.7; 3309) · Lücke +0.2
  - oberstes Fünftel (Torbild am höchsten über dem Preis): -10.7 % (±3.6; 6958) · Lücke +2.5* | -15.3 % (±4.3; 4998) · Lücke +1.2* | -15.4 % (±6.5; 1936) · Lücke +1.1
- Spielregel 1 – oberstes Zehntel: -12.9 % (±5.2; 3479) · Lücke +2.5* | -14.3 % (±6.5; 2363) · Lücke +1.9* | -20.9 % (±10.3; 713) · Lücke +0.5 → zusammen -14.3 % (±3.8; 6555) · Lücke +2.1*
- Spielregel 2 – Rechnung aus den früheren Zeiträumen sagt „Quote mindestens 3 % zu hoch“: A2: +6.0 % (±30.1; 79) · Lücke +5.5 | B: – (7)

#### Heimteam zu null – Nein
- Spiele: 70296 · blind: -4.8 % (±0.7; 34787) · Lücke -0.4 | -5.1 % (±0.8; 25367) · Lücke -0.5 | -4.2 % (±1.3; 10142) · Lücke +0.3
- Gewicht des Quer-Signals neben dem Markt (0 = weiß nichts Zusätzliches): +0.40 (±0.16)* | +0.23 (±0.20)* | +0.40 (±0.41)
  - unterstes Fünftel (Torbild am tiefsten unter dem Preis): -7.5 % (±1.5; 6958) · Lücke -2.5* | -5.7 % (±1.7; 4998) · Lücke -1.2* | -6.1 % (±2.9; 1936) · Lücke -1.1
  - 2. Fünftel: -4.3 % (±1.5; 6957) · Lücke -0.1 | -4.0 % (±1.6; 6516) · Lücke +0.2 | -4.7 % (±2.2; 3309) · Lücke -0.2
  - 3. Fünftel: -5.7 % (±1.6; 6957) · Lücke -0.9 | -6.1 % (±1.7; 6449) · Lücke -1.1 | -4.5 % (±2.7; 2572) · Lücke +0.2
  - 4. Fünftel: -4.1 % (±1.6; 6957) · Lücke +0.3 | -6.3 % (±2.1; 4279) · Lücke -1.2 | -1.2 % (±3.5; 1583) · Lücke +2.2
  - oberstes Fünftel (Torbild am höchsten über dem Preis): -2.6 % (±1.7; 6958) · Lücke +1.4* | -2.8 % (±2.5; 3125) · Lücke +1.5 | -2.6 % (±5.3; 742) · Lücke +1.9
- Spielregel 1 – oberstes Zehntel: -2.6 % (±2.4; 3479) · Lücke +1.5 | -1.6 % (±3.7; 1496) · Lücke +2.4 | -1.4 % (±8.4; 301) · Lücke +2.8 → zusammen -2.2 % (±2.0; 5276) · Lücke +1.8*
- Spielregel 2 – Rechnung aus den früheren Zeiträumen sagt „Quote mindestens 3 % zu hoch“: A2: -2.4 % (±24.9; 48) · Lücke +2.0 | B: – (4)

#### Gast zu null – Ja
- Spiele: 66299 · blind: -18.2 % (±1.8; 30667) · Lücke +0.4 | -18.1 % (±2.0; 25347) · Lücke +1.2* | -21.7 % (±3.1; 10285) · Lücke +0.2
- Gewicht des Quer-Signals neben dem Markt (0 = weiß nichts Zusätzliches): +0.64 (±0.19)* | +0.39 (±0.22)* | +0.17 (±0.49)
  - unterstes Fünftel (Torbild am tiefsten unter dem Preis): -20.8 % (±3.7; 6134) · Lücke -1.5* | -17.3 % (±5.3; 2909) · Lücke +0.4 | -12.1 % (±11.8; 596) · Lücke +1.5
  - 2. Fünftel: -16.5 % (±3.8; 6133) · Lücke +0.2 | -20.1 % (±4.4; 4249) · Lücke -0.1 | -15.1 % (±7.6; 1388) · Lücke +0.5
  - 3. Fünftel: -21.2 % (±3.8; 6133) · Lücke -0.5 | -12.9 % (±4.1; 5734) · Lücke +1.6* | -23.8 % (±5.8; 2329) · Lücke -1.8*
  - 4. Fünftel: -16.4 % (±4.1; 6133) · Lücke +1.0 | -16.2 % (±4.1; 6107) · Lücke +1.6* | -19.6 % (±5.5; 3115) · Lücke +0.2
  - oberstes Fünftel (Torbild am höchsten über dem Preis): -16.1 % (±4.6; 6134) · Lücke +2.7* | -23.6 % (±4.5; 6348) · Lücke +1.6* | -27.4 % (±6.6; 2857) · Lücke +1.7*
- Spielregel 1 – oberstes Zehntel: -16.5 % (±6.9; 3067) · Lücke +3.0* | -25.3 % (±6.6; 3379) · Lücke +2.2* | -37.9 % (±9.7; 1334) · Lücke +1.5 → zusammen -24.0 % (±4.3; 7780) · Lücke +2.4*
- Spielregel 2 – Rechnung aus den früheren Zeiträumen sagt „Quote mindestens 3 % zu hoch“: A2: +3.6 % (±23.0; 154) · Lücke +5.6 | B: – (9)

#### Gast zu null – Nein
- Spiele: 66299 · blind: -3.7 % (±0.7; 30667) · Lücke -0.4 | -5.0 % (±0.7; 25347) · Lücke -1.2* | -3.8 % (±1.1; 10285) · Lücke -0.2
- Gewicht des Quer-Signals neben dem Markt (0 = weiß nichts Zusätzliches): +0.64 (±0.19)* | +0.39 (±0.22)* | +0.17 (±0.49)
  - unterstes Fünftel (Torbild am tiefsten unter dem Preis): -6.3 % (±1.3; 6134) · Lücke -2.7* | -4.7 % (±1.2; 6348) · Lücke -1.6* | -4.7 % (±1.7; 2857) · Lücke -1.7*
  - 2. Fünftel: -4.6 % (±1.4; 6133) · Lücke -1.0 | -5.6 % (±1.4; 6107) · Lücke -1.6* | -3.8 % (±1.9; 3115) · Lücke -0.2
  - 3. Fünftel: -3.0 % (±1.4; 6133) · Lücke +0.5 | -5.7 % (±1.5; 5734) · Lücke -1.6* | -1.5 % (±2.4; 2329) · Lücke +1.8*
  - 4. Fünftel: -3.9 % (±1.5; 6133) · Lücke -0.2 | -3.8 % (±1.7; 4249) · Lücke +0.1 | -4.9 % (±3.3; 1388) · Lücke -0.5
  - oberstes Fünftel (Torbild am höchsten über dem Preis): -0.8 % (±1.8; 6134) · Lücke +1.5* | -4.7 % (±2.2; 2909) · Lücke -0.4 | -6.3 % (±5.1; 596) · Lücke -1.5
- Spielregel 1 – oberstes Zehntel: +1.3 % (±2.9; 3067) · Lücke +2.5* | -3.5 % (±3.2; 1395) · Lücke +0.6 | -5.4 % (±8.0; 234) · Lücke -1.2 → zusammen -0.5 % (±2.2; 4696) · Lücke +1.7*
- Spielregel 2 – Rechnung aus den früheren Zeiträumen sagt „Quote mindestens 3 % zu hoch“: A2: +6.6 % (±14.2; 80) · Lücke +8.3 | B: – (4)

#### Heimsieg zu null (kein Gegenmarkt – „Markt“ mit pauschal 8 % Marge)
- Spiele: 78355 · blind: -16.4 % (±1.7; 37229) · Lücke -2.0* | -15.8 % (±2.2; 23124) · Lücke -1.8* | -15.9 % (±2.5; 18002) · Lücke -1.6*
- Gewicht des Quer-Signals neben dem Markt (0 = weiß nichts Zusätzliches): +0.58 (±0.16)* | +0.34 (±0.21)* | +0.71 (±0.33)*
  - unterstes Fünftel (Torbild am tiefsten unter dem Preis): -30.3 % (±4.2; 7446) · Lücke -4.4* | -23.5 % (±7.9; 2890) · Lücke -2.8* | -40.7 % (±9.5; 1634) · Lücke -4.0*
  - 2. Fünftel: -15.6 % (±3.9; 7446) · Lücke -1.9* | -21.2 % (±5.8; 3561) · Lücke -3.0* | -20.1 % (±7.5; 2739) · Lücke -2.6*
  - 3. Fünftel: -15.5 % (±3.7; 7445) · Lücke -2.3* | -15.6 % (±4.9; 4667) · Lücke -1.9* | -19.8 % (±5.6; 3642) · Lücke -2.8*
  - 4. Fünftel: -14.0 % (±3.6; 7446) · Lücke -1.5* | -15.1 % (±3.8; 6735) · Lücke -2.0* | -12.4 % (±4.3; 5582) · Lücke -1.3*
  - oberstes Fünftel (Torbild am höchsten über dem Preis): -6.7 % (±3.7; 7446) · Lücke +0.2 | -9.0 % (±4.1; 5271) · Lücke -0.2 | -5.5 % (±4.5; 4405) · Lücke +0.7
- Spielregel 1 – oberstes Zehntel: -2.7 % (±5.4; 3723) · Lücke +1.6* | -10.4 % (±6.3; 2191) · Lücke -0.6 | -2.8 % (±7.1; 1652) · Lücke +1.4 → zusammen -5.0 % (±3.6; 7566) · Lücke +0.9
- Spielregel 2 – Rechnung aus den früheren Zeiträumen sagt „Quote mindestens 3 % zu hoch“: A2: -4.8 % (±22.5; 192) · Lücke +1.9 | B: +17.6 % (±38.3; 59) · Lücke +7.3

#### Auswärtssieg zu null (kein Gegenmarkt – „Markt“ mit pauschal 8 % Marge)
- Spiele: 78731 · blind: -21.9 % (±2.1; 37208) · Lücke -2.3* | -23.3 % (±2.6; 23118) · Lücke -2.2* | -23.3 % (±3.0; 18405) · Lücke -2.2*
- Gewicht des Quer-Signals neben dem Markt (0 = weiß nichts Zusätzliches): +0.79 (±0.16)* | +0.56 (±0.24)* | +0.22 (±0.40)
  - unterstes Fünftel (Torbild am tiefsten unter dem Preis): -41.8 % (±4.8; 7442) · Lücke -4.5* | -44.3 % (±7.7; 3682) · Lücke -4.0* | -35.4 % (±12.1; 2032) · Lücke -1.9*
  - 2. Fünftel: -23.5 % (±4.9; 7441) · Lücke -3.1* | -28.3 % (±6.2; 4419) · Lücke -2.8* | -33.1 % (±7.1; 3670) · Lücke -3.3*
  - 3. Fünftel: -19.1 % (±4.5; 7442) · Lücke -2.2* | -23.6 % (±5.5; 4989) · Lücke -2.4* | -24.9 % (±6.2; 4151) · Lücke -2.6*
  - 4. Fünftel: -18.3 % (±4.3; 7441) · Lücke -2.0* | -14.1 % (±5.0; 5618) · Lücke -1.3* | -19.7 % (±5.3; 4901) · Lücke -2.3*
  - oberstes Fünftel (Torbild am höchsten über dem Preis): -6.9 % (±4.5; 7442) · Lücke +0.5 | -12.2 % (±5.4; 4410) · Lücke -0.9 | -9.8 % (±5.9; 3651) · Lücke -0.4
- Spielregel 1 – oberstes Zehntel: -5.0 % (±6.7; 3721) · Lücke +0.8 | -8.3 % (±9.3; 1678) · Lücke -0.4 | -13.8 % (±9.7; 1143) · Lücke -1.2 → zusammen -7.4 % (±4.8; 6542) · Lücke +0.1
- Spielregel 2 – Rechnung aus den früheren Zeiträumen sagt „Quote mindestens 3 % zu hoch“: A2: +0.3 % (±25.2; 257) · Lücke +0.8 | B: -24.6 % (±24.6; 87) · Lücke -2.3

### 5 · Tor in der 1. Halbzeit
- Anteil der Tore vor der Pause (aus A1 geschätzt): 0.440

#### 1. Halbzeit über 0,5
- Spiele: 90475 · blind: -4.2 % (±0.6; 39910) · Lücke -0.2 | -3.6 % (±0.7; 28271) · Lücke +0.2 | -4.7 % (±0.8; 22294) · Lücke -0.5
- Gewicht des Quer-Signals neben dem Markt (0 = weiß nichts Zusätzliches): +0.78 (±0.25)* | +0.53 (±0.35)* | +0.74 (±0.44)*
  - unterstes Fünftel (Torbild am tiefsten unter dem Preis): -6.8 % (±1.4; 7983) · Lücke -2.3* | -4.3 % (±1.7; 4971) · Lücke -0.5 | -6.2 % (±1.3; 8339) · Lücke -1.7*
  - 2. Fünftel: -4.0 % (±1.4; 7989) · Lücke -0.2 | -4.8 % (±1.6; 6301) · Lücke -0.8 | -3.6 % (±1.6; 5804) · Lücke +0.4
  - 3. Fünftel: -5.5 % (±1.4; 8031) · Lücke -1.1* | -2.5 % (±1.5; 6896) · Lücke +1.0 | -4.5 % (±2.1; 3910) · Lücke -0.2
  - 4. Fünftel: -2.4 % (±1.4; 7929) · Lücke +1.1* | -4.1 % (±1.6; 6186) · Lücke +0.0 | -3.7 % (±2.5; 2762) · Lücke +0.5
  - oberstes Fünftel (Torbild am höchsten über dem Preis): -2.4 % (±1.5; 7978) · Lücke +1.4* | -1.8 % (±2.1; 3917) · Lücke +1.8* | -3.6 % (±3.5; 1479) · Lücke +0.7
- Spielregel 1 – oberstes Zehntel: -2.5 % (±2.1; 3993) · Lücke +1.4 | -3.1 % (±3.3; 1639) · Lücke +0.9 | -7.2 % (±6.2; 498) · Lücke -1.7 → zusammen -3.0 % (±1.7; 6130) · Lücke +1.0
- Spielregel 2 – Rechnung aus den früheren Zeiträumen sagt „Quote mindestens 3 % zu hoch“: A2: – (28) | B: – (2)

#### 1. Halbzeit unter 0,5
- Spiele: 90475 · blind: -12.0 % (±1.4; 39910) · Lücke +0.2 | -13.8 % (±1.6; 28271) · Lücke -0.2 | -13.9 % (±1.8; 22294) · Lücke +0.5
- Gewicht des Quer-Signals neben dem Markt (0 = weiß nichts Zusätzliches): +0.78 (±0.25)* | +0.53 (±0.35)* | +0.74 (±0.44)*
  - unterstes Fünftel (Torbild am tiefsten unter dem Preis): -16.3 % (±2.9; 7983) · Lücke -1.4* | -17.4 % (±4.0; 3918) · Lücke -1.8* | -14.5 % (±6.5; 1479) · Lücke -0.7
  - 2. Fünftel: -15.2 % (±2.9; 8005) · Lücke -1.1* | -12.4 % (±3.4; 6199) · Lücke -0.0 | -14.7 % (±4.9; 2763) · Lücke -0.5
  - 3. Fünftel: -8.9 % (±3.0; 7959) · Lücke +1.2* | -15.7 % (±3.2; 6882) · Lücke -1.0 | -12.6 % (±4.3; 3909) · Lücke +0.2
  - 4. Fünftel: -12.3 % (±3.1; 7982) · Lücke +0.2 | -11.1 % (±3.5; 6301) · Lücke +0.8 | -16.2 % (±3.5; 5804) · Lücke -0.4
  - oberstes Fünftel (Torbild am höchsten über dem Preis): -7.1 % (±3.3; 7981) · Lücke +2.3* | -13.3 % (±4.1; 4971) · Lücke +0.5 | -12.5 % (±3.2; 8339) · Lücke +1.7*
- Spielregel 1 – oberstes Zehntel: -6.8 % (±4.7; 3995) · Lücke +2.6* | -13.2 % (±6.0; 2294) · Lücke +0.8 | -12.8 % (±4.6; 4292) · Lücke +1.9* → zusammen -10.6 % (±2.9; 10581) · Lücke +1.9*
- Spielregel 2 – Rechnung aus den früheren Zeiträumen sagt „Quote mindestens 3 % zu hoch“: A2: +18.2 % (±42.0; 49) · Lücke +11.1 | B: – (4)

---

# Teil 2 · Ausgabe von `c_quer_preis.py auswerten`

## Bester Preis vieler Anbieter gegen die scharfe Linie (Probe)
- Spiele in der Probe: 1300 · erste Hälfte bis 30.09.2025, zweite danach · Eichung des Torbilds aus 56111 Spielen (2020/21–2023/24)
- Spiele mit scharfer Sieg-Linie von Pinnacle: 1300 · mit Mitte aus mindestens 5 Anbietern: 1300

### 1 · Blind: jede Seite zum besten Preis und zur Mitte der Anbieter
- Sieg/Remis/Sieg: bester Preis +1.9 % (±5.6; 3900) · Treffer 33.3 % · fair 33.3 % · Mitte -9.3 % (±4.7; 3900) · Treffer 33.3 % · fair 33.3 %
- Doppelte Chance: bester Preis -4.1 % (±2.4; 3766) · Treffer 66.6 % · fair 66.7 % · Mitte -6.9 % (±2.4; 3766) · Treffer 66.6 % · fair 66.7 %
- Über/Unter 2,5: bester Preis +0.5 % (±4.3; 2454) · Treffer 50.0 % · fair 50.0 % · Mitte -5.7 % (±4.0; 2454) · Treffer 50.0 % · fair 50.0 %
- Über/Unter 1,5 und 3,5: bester Preis -4.0 % (±3.7; 4457) · Treffer 50.0 % · fair 50.0 % · Mitte -9.2 % (±3.4; 4457) · Treffer 50.0 % · fair 50.0 %
- Beide treffen: bester Preis -2.7 % (±4.1; 2418) · Treffer 50.0 % · fair 50.0 % · Mitte -6.6 % (±3.9; 2418) · Treffer 50.0 % · fair 50.0 %
- Zu null: bester Preis -15.8 % (±14.2; 192) · Treffer 50.0 % · fair 50.0 % · Mitte -16.6 % (±14.1; 192) · Treffer 50.0 % · fair 50.0 %

### 2 · Nur spielen, wenn der beste Preis über dem fairen Preis liegt – Bezug: Pinnacle
- **Sieg/Remis/Sieg**
  - Vorteil ≥ 0 %: 1. Hälfte -1.3 % (±11.9; 907) · Treffer 33.8 % · fair 37.7 % | 2. Hälfte -0.6 % (±12.3; 867) · Treffer 36.1 % · fair 39.1 % → zusammen -1.0 % (±8.5; 1774) · Treffer 34.9 % · fair 38.4 %
  - Vorteil ≥ 0 % · mit Deckel: 1. Hälfte -8.5 % (±12.0; 397) · Treffer 42.6 % · fair 45.1 % | 2. Hälfte -0.5 % (±12.3; 361) · Treffer 49.3 % · fair 48.7 % → zusammen -4.7 % (±8.6; 758) · Treffer 45.8 % · fair 46.9 %
  - Vorteil ≥ 2 %: 1. Hälfte +6.9 % (±16.4; 584) · Treffer 33.7 % · fair 36.8 % | 2. Hälfte -0.9 % (±16.2; 591) · Treffer 33.0 % · fair 37.7 % → zusammen +2.9 % (±11.6; 1175) · Treffer 33.4 % · fair 37.3 %
  - Vorteil ≥ 2 % · mit Deckel: 1. Hälfte +4.5 % (±19.1; 142) · Treffer 51.4 % · fair 47.3 % | 2. Hälfte +10.0 % (±18.6; 157) · Treffer 54.1 % · fair 50.4 % → zusammen +7.4 % (±13.4; 299) · Treffer 52.8 % · fair 48.9 %
  - Vorteil ≥ 5 %: 1. Hälfte +6.2 % (±22.8; 379) · Treffer 28.2 % · fair 35.2 % | 2. Hälfte -9.1 % (±22.5; 386) · Treffer 24.9 % · fair 35.3 % → zusammen -1.5 % (±16.0; 765) · Treffer 26.5 % · fair 35.2 %
  - Vorteil ≥ 5 % · mit Deckel: 1. Hälfte – (13) | 2. Hälfte – (20) → zusammen -5.0 % (±34.5; 33) · Treffer 51.5 % · fair 56.7 %
- **Doppelte Chance**
  - Vorteil ≥ 0 %: 1. Hälfte -2.9 % (±10.1; 233) · Treffer 64.8 % · fair 68.0 % | 2. Hälfte -2.6 % (±18.0; 80) · Treffer 62.5 % · fair 65.0 % → zusammen -2.8 % (±8.8; 313) · Treffer 64.2 % · fair 67.2 %
  - Vorteil ≥ 0 % · mit Deckel: 1. Hälfte +0.3 % (±10.2; 199) · Treffer 68.8 % · fair 70.3 % | 2. Hälfte -15.4 % (±19.4; 60) · Treffer 58.3 % · fair 68.2 % → zusammen -3.3 % (±9.1; 259) · Treffer 66.4 % · fair 69.8 %
  - Vorteil ≥ 2 %: 1. Hälfte -1.2 % (±15.8; 112) · Treffer 61.6 % · fair 65.6 % | 2. Hälfte -2.8 % (±31.3; 34) · Treffer 55.9 % · fair 61.1 % → zusammen -1.5 % (±14.1; 146) · Treffer 60.3 % · fair 64.6 %
  - Vorteil ≥ 2 % · mit Deckel: 1. Hälfte +4.5 % (±16.8; 82) · Treffer 68.3 % · fair 69.2 % | 2. Hälfte – (19) → zusammen -2.7 % (±15.6; 101) · Treffer 63.4 % · fair 68.2 %
  - Vorteil ≥ 5 %: 1. Hälfte -2.1 % (±29.8; 41) · Treffer 53.7 % · fair 60.2 % | 2. Hälfte – (12) → zusammen -3.1 % (±26.3; 53) · Treffer 52.8 % · fair 59.8 %
  - Vorteil ≥ 5 % · mit Deckel: 1. Hälfte – (20) | 2. Hälfte – (4) → zusammen – (24)
- **Über/Unter 2,5**
  - Vorteil ≥ 0 %: 1. Hälfte +7.5 % (±11.0; 432) · Treffer 50.9 % · fair 52.5 % | 2. Hälfte +2.6 % (±11.3; 322) · Treffer 52.5 % · fair 53.3 % → zusammen +5.4 % (±8.0; 754) · Treffer 51.6 % · fair 52.8 %
  - Vorteil ≥ 0 % · mit Deckel: 1. Hälfte +18.1 % (±13.3; 189) · Treffer 63.5 % · fair 54.6 % | 2. Hälfte +0.2 % (±12.7; 236) · Treffer 53.0 % · fair 54.4 % → zusammen +8.2 % (±9.3; 425) · Treffer 57.6 % · fair 54.5 %
  - Vorteil ≥ 2 %: 1. Hälfte +3.1 % (±15.6; 258) · Treffer 45.3 % · fair 52.8 % | 2. Hälfte -2.8 % (±16.3; 148) · Treffer 50.0 % · fair 53.5 % → zusammen +1.0 % (±11.6; 406) · Treffer 47.0 % · fair 53.1 %
  - Vorteil ≥ 2 % · mit Deckel: 1. Hälfte +32.1 % (±25.2; 48) · Treffer 70.8 % · fair 56.4 % | 2. Hälfte -0.7 % (±21.0; 86) · Treffer 52.3 % · fair 54.5 % → zusammen +11.0 % (±16.5; 134) · Treffer 59.0 % · fair 55.2 %
  - Vorteil ≥ 5 %: 1. Hälfte -2.6 % (±20.4; 176) · Treffer 38.6 % · fair 52.8 % | 2. Hälfte +10.3 % (±30.7; 45) · Treffer 55.6 % · fair 55.2 % → zusammen +0.0 % (±17.4; 221) · Treffer 42.1 % · fair 53.3 %
  - Vorteil ≥ 5 % · mit Deckel: 1. Hälfte – (9) | 2. Hälfte – (15) → zusammen – (24)
- **Über/Unter 1,5 und 3,5**
  - Vorteil ≥ 0 %: 1. Hälfte +5.1 % (±11.4; 512) · Treffer 49.4 % · fair 54.1 % | 2. Hälfte +15.8 % (±16.5; 272) · Treffer 54.8 % · fair 50.9 % → zusammen +8.9 % (±9.4; 784) · Treffer 51.3 % · fair 53.0 %
  - Vorteil ≥ 0 % · mit Deckel: 1. Hälfte +9.4 % (±12.4; 245) · Treffer 65.7 % · fair 61.8 % | 2. Hälfte +9.1 % (±14.4; 192) · Treffer 62.0 % · fair 58.7 % → zusammen +9.3 % (±9.4; 437) · Treffer 64.1 % · fair 60.5 %
  - Vorteil ≥ 2 %: 1. Hälfte +13.8 % (±17.2; 305) · Treffer 43.6 % · fair 52.4 % | 2. Hälfte +27.7 % (±27.6; 117) · Treffer 51.3 % · fair 44.4 % → zusammen +17.7 % (±14.6; 422) · Treffer 45.7 % · fair 50.2 %
  - Vorteil ≥ 2 % · mit Deckel: 1. Hälfte +20.0 % (±28.0; 84) · Treffer 59.5 % · fair 55.6 % | 2. Hälfte +9.8 % (±27.8; 67) · Treffer 55.2 % · fair 53.0 % → zusammen +15.5 % (±19.9; 151) · Treffer 57.6 % · fair 54.4 %
  - Vorteil ≥ 5 %: 1. Hälfte +18.3 % (±23.3; 182) · Treffer 41.8 % · fair 57.3 % | 2. Hälfte +53.6 % (±55.6; 38) · Treffer 52.6 % · fair 39.6 % → zusammen +24.4 % (±21.6; 220) · Treffer 43.6 % · fair 54.3 %
  - Vorteil ≥ 5 % · mit Deckel: 1. Hälfte – (16) | 2. Hälfte – (14) → zusammen +86.4 % (±60.9; 30) · Treffer 66.7 % · fair 46.1 %
- **Beide treffen**
  - Vorteil ≥ 0 %: 1. Hälfte +6.8 % (±15.2; 230) · Treffer 47.4 % · fair 46.0 % | 2. Hälfte +9.5 % (±14.9; 244) · Treffer 48.0 % · fair 44.5 % → zusammen +8.2 % (±10.6; 474) · Treffer 47.7 % · fair 45.2 %
  - Vorteil ≥ 0 % · mit Deckel: 1. Hälfte +9.4 % (±17.9; 168) · Treffer 48.2 % · fair 45.3 % | 2. Hälfte +6.6 % (±17.7; 176) · Treffer 46.0 % · fair 43.4 % → zusammen +8.0 % (±12.6; 344) · Treffer 47.1 % · fair 44.4 %
  - Vorteil ≥ 2 %: 1. Hälfte +8.8 % (±23.4; 106) · Treffer 46.2 % · fair 45.3 % | 2. Hälfte +19.0 % (±23.2; 110) · Treffer 50.0 % · fair 43.6 % → zusammen +14.0 % (±16.5; 216) · Treffer 48.1 % · fair 44.4 %
  - Vorteil ≥ 2 % · mit Deckel: 1. Hälfte +11.1 % (±31.1; 63) · Treffer 46.0 % · fair 44.2 % | 2. Hälfte +16.8 % (±32.2; 62) · Treffer 46.8 % · fair 40.7 % → zusammen +14.0 % (±22.4; 125) · Treffer 46.4 % · fair 42.5 %
  - Vorteil ≥ 5 %: 1. Hälfte +26.2 % (±38.6; 43) · Treffer 51.2 % · fair 44.8 % | 2. Hälfte +6.4 % (±43.5; 31) · Treffer 45.2 % · fair 44.7 % → zusammen +17.9 % (±29.0; 74) · Treffer 48.6 % · fair 44.8 %
  - Vorteil ≥ 5 % · mit Deckel: 1. Hälfte – (19) | 2. Hälfte – (8) → zusammen – (27)
- **Zu null**
  - Vorteil ≥ 0 %: 1. Hälfte – (9) | 2. Hälfte – (0) → zusammen – (9)
  - Vorteil ≥ 0 % · mit Deckel: 1. Hälfte – (8) | 2. Hälfte – (0) → zusammen – (8)
  - Vorteil ≥ 2 %: 1. Hälfte – (2) | 2. Hälfte – (0) → zusammen – (2)
  - Vorteil ≥ 2 % · mit Deckel: 1. Hälfte – (1) | 2. Hälfte – (0) → zusammen – (1)
  - Vorteil ≥ 5 %: 1. Hälfte – (1) | 2. Hälfte – (0) → zusammen – (1)
  - Vorteil ≥ 5 % · mit Deckel: 1. Hälfte – (0) | 2. Hälfte – (0) → zusammen – (0)

### 2 · Nur spielen, wenn der beste Preis über dem fairen Preis liegt – Bezug: Mitte
- **Sieg/Remis/Sieg**
  - Vorteil ≥ 0 %: 1. Hälfte +0.5 % (±12.0; 853) · Treffer 35.8 % · fair 38.4 % | 2. Hälfte +5.0 % (±12.6; 854) · Treffer 38.3 % · fair 39.7 % → zusammen +2.7 % (±8.7; 1707) · Treffer 37.0 % · fair 39.1 %
  - Vorteil ≥ 0 % · mit Deckel: 1. Hälfte +1.5 % (±12.5; 302) · Treffer 52.3 % · fair 50.8 % | 2. Hälfte +4.5 % (±11.6; 298) · Treffer 57.7 % · fair 54.9 % → zusammen +3.0 % (±8.5; 600) · Treffer 55.0 % · fair 52.8 %
  - Vorteil ≥ 2 %: 1. Hälfte +2.9 % (±17.6; 515) · Treffer 30.9 % · fair 35.7 % | 2. Hälfte +1.6 % (±18.0; 529) · Treffer 32.3 % · fair 37.4 % → zusammen +2.2 % (±12.6; 1044) · Treffer 31.6 % · fair 36.6 %
  - Vorteil ≥ 2 % · mit Deckel: 1. Hälfte +11.8 % (±25.8; 54) · Treffer 63.0 % · fair 58.4 % | 2. Hälfte -5.3 % (±19.0; 80) · Treffer 58.8 % · fair 61.7 % → zusammen +1.6 % (±15.5; 134) · Treffer 60.4 % · fair 60.4 %
  - Vorteil ≥ 5 %: 1. Hälfte +0.6 % (±23.1; 356) · Treffer 26.1 % · fair 34.5 % | 2. Hälfte -3.9 % (±25.2; 341) · Treffer 24.3 % · fair 33.8 % → zusammen -1.6 % (±17.1; 697) · Treffer 25.3 % · fair 34.2 %
  - Vorteil ≥ 5 % · mit Deckel: 1. Hälfte – (0) | 2. Hälfte – (2) → zusammen – (2)
- **Doppelte Chance**
  - Vorteil ≥ 0 %: 1. Hälfte -3.5 % (±12.0; 169) · Treffer 63.9 % · fair 67.7 % | 2. Hälfte -0.6 % (±25.4; 44) · Treffer 61.4 % · fair 62.9 % → zusammen -2.9 % (±10.9; 213) · Treffer 63.4 % · fair 66.8 %
  - Vorteil ≥ 0 % · mit Deckel: 1. Hälfte +0.9 % (±12.4; 134) · Treffer 69.4 % · fair 70.8 % | 2. Hälfte – (26) → zusammen -4.0 % (±11.6; 160) · Treffer 66.2 % · fair 70.1 %
  - Vorteil ≥ 2 %: 1. Hälfte -7.8 % (±20.0; 77) · Treffer 55.8 % · fair 63.1 % | 2. Hälfte – (20) → zusammen -1.5 % (±18.0; 97) · Treffer 58.8 % · fair 62.8 %
  - Vorteil ≥ 2 % · mit Deckel: 1. Hälfte +2.2 % (±23.0; 47) · Treffer 66.0 % · fair 67.9 % | 2. Hälfte – (7) → zusammen -0.0 % (±21.5; 54) · Treffer 64.8 % · fair 67.9 %
  - Vorteil ≥ 5 %: 1. Hälfte – (28) | 2. Hälfte – (10) → zusammen +5.8 % (±32.4; 38) · Treffer 55.3 % · fair 58.5 %
  - Vorteil ≥ 5 % · mit Deckel: 1. Hälfte – (9) | 2. Hälfte – (2) → zusammen – (11)
- **Über/Unter 2,5**
  - Vorteil ≥ 0 %: 1. Hälfte +2.7 % (±11.4; 410) · Treffer 48.3 % · fair 52.3 % | 2. Hälfte -2.1 % (±11.9; 274) · Treffer 51.1 % · fair 53.5 % → zusammen +0.8 % (±8.3; 684) · Treffer 49.4 % · fair 52.8 %
  - Vorteil ≥ 0 % · mit Deckel: 1. Hälfte +12.2 % (±14.5; 158) · Treffer 61.4 % · fair 54.8 % | 2. Hälfte -5.4 % (±13.7; 181) · Treffer 51.9 % · fair 55.2 % → zusammen +2.8 % (±10.0; 339) · Treffer 56.3 % · fair 55.0 %
  - Vorteil ≥ 2 %: 1. Hälfte -2.9 % (±16.1; 246) · Treffer 41.9 % · fair 52.4 % | 2. Hälfte +3.0 % (±19.1; 109) · Treffer 52.3 % · fair 53.1 % → zusammen -1.1 % (±12.6; 355) · Treffer 45.1 % · fair 52.6 %
  - Vorteil ≥ 2 % · mit Deckel: 1. Hälfte – (21) | 2. Hälfte +15.6 % (±33.7; 31) · Treffer 61.3 % · fair 56.0 % → zusammen +18.2 % (±24.4; 52) · Treffer 65.4 % · fair 57.2 %
  - Vorteil ≥ 5 %: 1. Hälfte -11.8 % (±20.7; 172) · Treffer 33.7 % · fair 52.5 % | 2. Hälfte – (27) → zusammen -10.1 % (±18.6; 199) · Treffer 36.2 % · fair 52.8 %
  - Vorteil ≥ 5 % · mit Deckel: 1. Hälfte – (0) | 2. Hälfte – (1) → zusammen – (1)
- **Über/Unter 1,5 und 3,5**
  - Vorteil ≥ 0 %: 1. Hälfte +3.2 % (±12.1; 458) · Treffer 47.6 % · fair 54.1 % | 2. Hälfte -0.6 % (±15.9; 228) · Treffer 50.0 % · fair 51.1 % → zusammen +1.9 % (±9.7; 686) · Treffer 48.4 % · fair 53.1 %
  - Vorteil ≥ 0 % · mit Deckel: 1. Hälfte +7.8 % (±13.7; 194) · Treffer 65.5 % · fair 62.8 % | 2. Hälfte -1.7 % (±15.1; 146) · Treffer 59.6 % · fair 60.3 % → zusammen +3.7 % (±10.2; 340) · Treffer 62.9 % · fair 61.8 %
  - Vorteil ≥ 2 %: 1. Hälfte +12.2 % (±18.5; 260) · Treffer 43.1 % · fair 53.7 % | 2. Hälfte +12.1 % (±30.6; 91) · Treffer 45.1 % · fair 45.1 % → zusammen +12.2 % (±15.8; 351) · Treffer 43.6 % · fair 51.5 %
  - Vorteil ≥ 2 % · mit Deckel: 1. Hälfte +28.0 % (±37.0; 49) · Treffer 65.3 % · fair 58.2 % | 2. Hälfte -6.9 % (±31.9; 39) · Treffer 51.3 % · fair 56.1 % → zusammen +12.5 % (±25.3; 88) · Treffer 59.1 % · fair 57.3 %
  - Vorteil ≥ 5 %: 1. Hälfte +13.5 % (±23.4; 171) · Treffer 40.9 % · fair 59.0 % | 2. Hälfte – (23) → zusammen +18.4 % (±22.3; 194) · Treffer 42.3 % · fair 56.8 %
  - Vorteil ≥ 5 % · mit Deckel: 1. Hälfte – (8) | 2. Hälfte – (4) → zusammen – (12)
- **Beide treffen**
  - Vorteil ≥ 0 %: 1. Hälfte +8.0 % (±16.2; 205) · Treffer 47.3 % · fair 45.2 % | 2. Hälfte +8.3 % (±15.4; 228) · Treffer 47.4 % · fair 44.5 % → zusammen +8.1 % (±11.2; 433) · Treffer 47.3 % · fair 44.8 %
  - Vorteil ≥ 0 % · mit Deckel: 1. Hälfte +14.2 % (±20.4; 134) · Treffer 49.3 % · fair 44.0 % | 2. Hälfte +8.3 % (±19.5; 149) · Treffer 46.3 % · fair 43.0 % → zusammen +11.1 % (±14.1; 283) · Treffer 47.7 % · fair 43.5 %
  - Vorteil ≥ 2 %: 1. Hälfte +12.5 % (±26.0; 91) · Treffer 46.2 % · fair 44.1 % | 2. Hälfte +14.2 % (±24.5; 97) · Treffer 48.5 % · fair 43.5 % → zusammen +13.4 % (±17.9; 188) · Treffer 47.3 % · fair 43.8 %
  - Vorteil ≥ 2 % · mit Deckel: 1. Hälfte +28.8 % (±40.4; 42) · Treffer 50.0 % · fair 41.7 % | 2. Hälfte +17.3 % (±37.0; 46) · Treffer 47.8 % · fair 40.7 % → zusammen +22.8 % (±27.4; 88) · Treffer 48.9 % · fair 41.2 %
  - Vorteil ≥ 5 %: 1. Hälfte +33.6 % (±44.9; 35) · Treffer 51.4 % · fair 43.4 % | 2. Hälfte – (24) → zusammen +21.4 % (±34.0; 59) · Treffer 47.5 % · fair 43.3 %
  - Vorteil ≥ 5 % · mit Deckel: 1. Hälfte – (12) | 2. Hälfte – (4) → zusammen – (16)
- **Zu null**
  - Vorteil ≥ 0 %: 1. Hälfte – (3) | 2. Hälfte – (0) → zusammen – (3)
  - Vorteil ≥ 0 % · mit Deckel: 1. Hälfte – (2) | 2. Hälfte – (0) → zusammen – (2)
  - Vorteil ≥ 2 %: 1. Hälfte – (2) | 2. Hälfte – (0) → zusammen – (2)
  - Vorteil ≥ 2 % · mit Deckel: 1. Hälfte – (1) | 2. Hälfte – (0) → zusammen – (1)
  - Vorteil ≥ 5 %: 1. Hälfte – (1) | 2. Hälfte – (0) → zusammen – (1)
  - Vorteil ≥ 5 % · mit Deckel: 1. Hälfte – (0) | 2. Hälfte – (0) → zusammen – (0)

### 3 · Wer den besten Preis hatte (Bezug Pinnacle, Vorteil ≥ 2 %)
- 1xbet 14 % · CloudBet 13 % · Unibet 12 % · Planetwin365 10 % · MansionBet 7 % · 188Bet 5 % · NordicBet 5 % · Dafabet 4 % · Tipico 4 % · Betway 3 %

### 4 · Nebenmärkte über das Torbild, Vorteil ≥ 0 %, mit Deckel – alle Anbieter außer Pinnacle und Betfair
- alle sechs Seiten: 1. Hälfte +9.4 % (±10.3; 413) · Treffer 58.6 % · fair 55.1 % | 2. Hälfte +7.9 % (±11.3; 368) · Treffer 54.3 % · fair 51.4 % → zusammen +8.7 % (±7.6; 781) · Treffer 56.6 % · fair 53.4 % · mittlere Quote 2.10
- Unter 3,5: 1. Hälfte +6.8 % (±10.2; 181) · Treffer 72.4 % · fair 68.5 % | 2. Hälfte +7.9 % (±12.8; 128) · Treffer 70.3 % · fair 66.6 % → zusammen +7.2 % (±8.0; 309) · Treffer 71.5 % · fair 67.7 % · mittlere Quote 1.53
- Beide treffen – Nein: 1. Hälfte +3.0 % (±19.7; 142) · Treffer 44.4 % · fair 44.6 % | 2. Hälfte +2.0 % (±19.6; 149) · Treffer 43.0 % · fair 42.6 % → zusammen +2.5 % (±13.9; 291) · Treffer 43.6 % · fair 43.6 % · mittlere Quote 2.39
- Beide treffen – Ja: 1. Hälfte – (26) | 2. Hälfte – (27) → zusammen +38.2 % (±27.8; 53) · Treffer 66.0 % · fair 48.8 % · mittlere Quote 2.10
- Unter 1,5: 1. Hälfte +17.9 % (±59.0; 36) · Treffer 33.3 % · fair 30.6 % | 2. Hälfte -2.3 % (±52.8; 34) · Treffer 29.4 % · fair 30.6 % → zusammen +8.1 % (±39.8; 70) · Treffer 31.4 % · fair 30.6 % · mittlere Quote 3.49
- Über 3,5: 1. Hälfte – (14) | 2. Hälfte – (18) → zusammen +30.0 % (±51.7; 32) · Treffer 46.9 % · fair 42.5 % · mittlere Quote 2.58
- Über 1,5: 1. Hälfte – (14) | 2. Hälfte – (12) → zusammen – (26) · mittlere Quote 1.33
- Über/Unter 2,5 von Pinnacle: 1. Hälfte +10.3 % (±12.7; 260) · Treffer 60.0 % · fair 56.0 % | 2. Hälfte +8.6 % (±11.6; 354) · Treffer 54.5 % · fair 51.4 % → zusammen +9.3 % (±8.6; 614) · Treffer 56.8 % · fair 53.3 % · mittlere Quote 2.10
- Über/Unter 2,5 aus der Mitte: 1. Hälfte +8.0 % (±17.8; 153) · Treffer 56.2 % · fair 53.6 % | 2. Hälfte – (14) → zusammen +6.6 % (±16.9; 167) · Treffer 55.7 % · fair 53.5 % · mittlere Quote 2.09
- bester Preis bei: 1xbet 33 % · Unibet 17 % · Tipico 10 % · 188Bet 8 % · 10Bet 5 % · NordicBet 5 % · Betway 4 % · Dafabet 3 %

### 4 · Nebenmärkte über das Torbild, Vorteil ≥ 0 %, mit Deckel – nur 888Sport, Betsson, Betway, Cashpoint, Interwetten, Tipico, Unibet, bet365, bwin
- alle sechs Seiten: 1. Hälfte +5.3 % (±14.2; 243) · Treffer 53.1 % · fair 52.4 % | 2. Hälfte +24.1 % (±20.0; 130) · Treffer 60.8 % · fair 51.5 % → zusammen +11.9 % (±11.6; 373) · Treffer 55.8 % · fair 52.1 % · mittlere Quote 2.15
- Unter 3,5: 1. Hälfte +1.7 % (±15.1; 85) · Treffer 69.4 % · fair 69.1 % | 2. Hälfte +19.3 % (±19.8; 43) · Treffer 79.1 % · fair 67.9 % → zusammen +7.6 % (±12.1; 128) · Treffer 72.7 % · fair 68.7 % · mittlere Quote 1.51
- Beide treffen – Nein: 1. Hälfte +2.4 % (±22.8; 107) · Treffer 43.9 % · fair 44.3 % | 2. Hälfte +13.2 % (±35.4; 50) · Treffer 46.0 % · fair 42.2 % → zusammen +5.8 % (±19.2; 157) · Treffer 44.6 % · fair 43.6 % · mittlere Quote 2.39
- Beide treffen – Ja: 1. Hälfte – (18) | 2. Hälfte – (12) → zusammen +4.3 % (±38.9; 30) · Treffer 50.0 % · fair 49.0 % · mittlere Quote 2.11
- Unter 1,5: 1. Hälfte – (24) | 2. Hälfte – (11) → zusammen +23.6 % (±55.8; 35) · Treffer 37.1 % · fair 32.1 % · mittlere Quote 3.32
- Über 3,5: 1. Hälfte – (6) | 2. Hälfte – (9) → zusammen – (15) · mittlere Quote 2.97
- Über 1,5: 1. Hälfte – (3) | 2. Hälfte – (5) → zusammen – (8) · mittlere Quote 1.28
- Über/Unter 2,5 von Pinnacle: 1. Hälfte +7.0 % (±17.8; 152) · Treffer 55.3 % · fair 53.9 % | 2. Hälfte +23.0 % (±20.0; 129) · Treffer 60.5 % · fair 51.6 % → zusammen +14.4 % (±13.3; 281) · Treffer 57.7 % · fair 52.8 % · mittlere Quote 2.13
- Über/Unter 2,5 aus der Mitte: 1. Hälfte +2.4 % (±23.4; 91) · Treffer 49.5 % · fair 49.9 % | 2. Hälfte – (1) → zusammen +4.3 % (±23.4; 92) · Treffer 50.0 % · fair 49.7 % · mittlere Quote 2.22
- bester Preis bei: Unibet 43 % · Tipico 25 % · Betway 13 % · 888Sport 9 % · Betsson 7 % · bet365 3 % · bwin 2 %
