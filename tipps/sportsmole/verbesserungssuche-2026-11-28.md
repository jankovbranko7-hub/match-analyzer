# Verbesserungssuche für den Sports-Mole-Check 1.5 · 28.11.2026 (zweite, gründliche Fassung)

Wunsch des Nutzers vom 28.11.2026: (1) die bisherigen Tipps am Preis nachrechnen, (2) „tief graben“ nach Verbesserungen für 1.5.
Die erste Fassung (23:37) war zu dünn – sechs Kennzahlen, der Kern des Systems (Lage, Teamnews) blieb ungeprüft; der Nutzer hat
das zu Recht bemängelt. Diese Fassung ersetzt sie. **Es ist keine Regel geändert** – Befunde und Vorschläge; über jede Änderung
entscheidet der Nutzer, eine nach der anderen. Quoten (FootyStats) dienen nur der Auswertung; in keinen Tipp des
Sports-Mole-Checks ist eine Quote eingeflossen.

**Was geprüft wurde** (Läufe 28.11.2026, 23:34–23:52 `date`):
- Teil A – die 100 bisherigen Tipps am Preis, nach allen Merkmalen der Tageslisten (`werkzeuge/tipps_preis.py`).
- Teil B – Kennzahlen des Datenblatts, 4b-Näherung, Tor-Muster, Märkte, Saisonphase, Ligen: 15.467 Ligaspiele mit Quoten
  (`werkzeuge/b_suche.py`).
- Teil C – der Lage-Check: 45 zählbare Lage-Faktoren (Serien, Dringlichkeit, Trainerwechsel, Belastung mit Europapokal-Terminen,
  Aufsteiger, Form gegen Erwartung, Tor-Serien, Tor-Profile), Form-Zeiträume von 3 Spielen bis zur ganzen Saison, Gegenprobe auf
  zwei getrennten Zeiträumen und Liga für Liga (`werkzeuge/b_lage.py`).
- Teil D – Teamnews über die tatsächlichen Aufstellungen: 1.346 Spiele der Saison 2025/26 (Bundesliga, Premier League, La Liga,
  Serie A) mit Startelf, Wechseln, Torschützen und Positionen – neue Ausfälle von Stammspielern (Regel 7c), nach Position
  (Regel 7b), Torjäger, Rückkehrer (`werkzeuge/b_aufstellung.py`).
- Teil E – Feinsuche nach dem Nicht-Standardmäßigen (29.11.2026, Wunsch des Nutzers: „das gewisse Etwas, das minimal, aber
  ausschlaggebend ist“): 55 feine Signale aus Torminuten, Schüssen, Schüssen aufs Tor, Ecken, Fouls, Karten, Ballbesitz,
  gefährlichen Angriffen, xG, Schiedsrichter und Direktvergleich, dazu rund 60 Ja/Nein-Faktoren zu Ansporn (rechnerisch
  gerettet / abgestiegen / muss gewinnen), letztem Spiel, Glück und Pech, Anstoßzeit (`werkzeuge/b_fein.py`).
- Dazu ein Abgleich mit veröffentlichten Studien (Quellen am Ende der Kurzfassung).

**So ist jeder Faktor geprüft:** (1) Gewinnt das betroffene Team öfter oder seltener, als seine Saisonstärke erwarten lässt – ist
der Faktor also echt? (2) Öfter oder seltener, als der Markt erwartet – weiß die Quote es schon? (3) Hält es auf zwei getrennten
Zeiträumen (2022/23–2024/25 und 2025/26–2026/27)?

**Grenzen:** Nicht prüfbar bleibt, was Sports Mole in Worten weiß und sich nicht zählen lässt. In Teil D ist nur die Startelf zu
sehen, nicht der Grund (Verletzung, Sperre und Schonung sind nicht zu trennen); eine Saison in vier Ligen ist für kleine Effekte
knapp. Bei rund 100 geprüften Faktoren fallen einige allein durch Zufall auf – ernst genommen ist nur, was auf beiden Zeiträumen
in dieselbe Richtung zeigt. Der Zeitpunkt der FootyStats-Quoten vor dem Anpfiff ist nicht bekannt.

## Kurzfassung (Claude)

### 1 · Die 100 bisherigen Tipps am Preis
- 55 Treffer; der Markt hätte bei diesen Märkten 59 erwartet. Mit Einsatz 1: **−10,6 % je Einsatz** (±17 Punkte). Durch die Marge
  allein wären −5,1 % zu erwarten. Ein Zeichen, dass die Tipps den Markt schlagen, gibt es bisher nicht – aber auch keinen Beweis
  des Gegenteils.
- **„beide einig“ ohne Grenzfall:** 19 von 28 (Markt erwartete 16,3), +11 %. **„geteilt“ mit Grenzfall:** 9 von 24 (erwartet
  13,9), −36 %. Kennzeichnung und Grenzfall trennen also in die richtige Richtung.
- Tor-Tipps mit „beide einig“: 16 von 24 (erwartet 13,9). Die eigenen Tor-Tipps waren also nicht schlechter als die Sieg-Tipps –
  das spricht gegen meinen ersten Vorschlag, Tor-Märkte ganz auf Beobachtung zu setzen.
- Die Merkmale „Rang-2-Blöcke einig“, „neue Rang-1-Gegenangabe“ und „gegensätzliche Profile“ trennen bei 38 Tipps nichts Belastbares.

### 2 · Der Lage-Check an 15.467 Spielen – das wichtigste Ergebnis
**Fast alles, was der Lage-Check zählt, sagt über die Saisonzahlen hinaus nichts:**
- **Serien:** sieglos seit 4+ Spielen → Team gewinnt 30,1 % (nach Saisonstärke erwartet 30,0 %). Ungeschlagen seit 5+ → 50,4 %
  (erwartet 50,4 %). 3+ Siege in Folge → 51,6 % (erwartet 51,8 %). „Serie gegen Serie“ (ungeschlagen gegen sieglos) → 54,8 %
  (erwartet 58,5 %) – eher schwächer als gedacht.
- **Dringlichkeit:** Abstiegskampf im letzten Saisondrittel → 28,1 % (erwartet 27,7 %); gegen ein Team, für das es um nichts geht
  → 29,4 % (erwartet 27,8 %, Markt 30,1 %). Bestätigt die Regel „Dringlichkeit allein reicht nicht“.
- **Trainerwechsel:** erstes Spiel 34,0 % (erwartet 33,1 %), Spiele 2–4 32,8 % (erwartet 33,9 %). Kein Schub. (Stand der Forschung:
  der „Trainereffekt“ ist überwiegend Rückkehr zum Normalmaß.)
- **Belastung:** höchstens 3 Tage Pause → 41,6 % (erwartet 40,9 %); Europapokal in den 4 Tagen davor → 52,3 % (erwartet 52,4 %).
  Kein Nachteil messbar; nur „Europapokal davor und auswärts“ liegt leicht darunter (43,5 % gegen 45,3 %, nicht gesichert).
- **Kleine echte Effekte** (1 bis 3 Punkte): 3+ Niederlagen in Folge (26,4 % gegen 28,9 %), Aufsteiger auswärts (24,2 % gegen
  25,9 %), Heimserie ungeschlagen 5+ (56,3 % gegen 54,4 %, nur im ersten Zeitraum).

### 3 · Tor-Serien zeigen am Preis in die falsche Richtung
- **Tor-Flaute:** Ist ein Team seit 2+ Spielen ohne Tor, trifft „Beide treffen – Nein“ in 45,1 % / 43,5 % (zwei Zeiträume), der
  Markt erwartete 48,4 % / 47,4 % – **−13 % / −14 % je Einsatz**, in 10 von 12 Ligen im Minus. „Beide treffen – Ja“ liegt im selben
  Fall bei −0,2 % / +1,6 %.
- **Gegentor-Serien:** Kassieren beide Teams seit 6+ Spielen immer, trifft „Über 2,5“ in 52 % (Markt 55 %) – −11 % auf beiden Zeiträumen.
- **Tor-Profile:** Haben beide Teams in der Saison 65 %+ über 2,5, trifft „Über 2,5“ in 61 % / 60 % (Markt 62 % / 64 %) – −7 % / −12 %.
- **Torjäger fehlt:** „Beide treffen – Nein“ trifft dann in 40,8 % (Markt 46,1 %), −18 % (211 Spiele, eine Saison).
- Lesart: Solche Serien sind für jeden sichtbar, die Quote hat sie schon mehr als eingepreist. Als Grund für einen Tor-Tipp
  schaden sie eher. Zwei der drei Fehltipps von Schritt 2 am 28.11. (Elche – Atlético, Stuttgart – Frankfurt) ruhten auf solchen
  Flauten.

### 4 · Form und Stärke
- **Je länger der Zeitraum, desto besser:** letzte 3 schlechter als letzte 6, schlechter als 10, als 15, als die ganze Saison –
  bei Punkten wie bei der xG-Differenz. Die xG-Differenz der Saison ist die beste Einzelzahl; die letzten 6 bringen daneben fast
  nichts (Fehlermaß 0,6361 → 0,6354). Das gilt in allen zwölf Ligen.
- **„Heiß“ und „kalt“** (Punkte der letzten 6 gegen die Erwartung des Marktes): kein Gewicht neben dem Markt (+0,005). Auffällig
  nur „heiß gegen kalt“ (52 % statt 44 %, auf beiden Zeiträumen im Plus) – aber nur 250 Fälle; beobachten, nicht regeln.
- **Spielort:** Ein klarer Favorit gewinnt daheim in 71–73 % und liegt am Preis um null; auswärts 53–56 % und im Minus.
- **Saisonphase:** Bis zum 14. Saisonspiel gewinnt der klar Tabellenhöhere in 56 %, ab dem 22. in 62–64 %.

### 5 · Teamnews an den Aufstellungen (1.346 Spiele)
- **Ein oder zwei neue Ausfälle von Stammspielern ändern nichts Messbares** (37,2 % gegen erwartete 36,9 %; 37,9 % gegen 38,7 %).
- **Erst ab drei neuen Ausfällen wird es deutlich:** 35,5 % statt 41,4 % (Markt erwartete 40,1 %). Fehlen höchstens 70 % der
  Stammelf: 36,6 % statt 39,4 %.
- **Nach Position (Regel 7b):** Stammtorwart fehlt neu → kein Effekt (39,8 % gegen 38,6 %). Ein Abwehrspieler → kein Effekt. Zwei
  oder mehr Abwehrspieler → 35,9 % statt 41,3 %. Mittelfeld und Angriff: je etwa 3 Punkte weniger.
- **Für Tor-Märkte gibt die Position keine Richtung:** Fehlt Abwehr oder Torwart neu, trifft „Über 2,5“ in 52,7 % (Markt 52,5 %);
  fehlt ein Angreifer, trifft „Unter 2,5“ in 46,6 % (Markt 47,1 %). Die Logik „Abwehr fehlt → mehr Tore“ zeigt sich nicht.
- **Torjäger nicht in der Startelf:** Team gewinnt 35,6 % statt 38,7 %, schießt aber nicht weniger Tore (1,42 je Spiel).
- Vorsicht: eine Saison, vier Ligen, und „fehlt“ schließt Schonung ein.

### 6 · Wie sicher ist der „sicherste Markt“ überhaupt?
- Nur in 13 % aller Spiele gibt es einen Markt, den die Quote bei 70 % oder mehr sieht (fast immer ein Sieg-Markt); in 77 % der
  Spiele liegt auch der sicherste der sechs Märkte bei höchstens 65 %, meist um 57–62 %. Wer zu jedem gewählten Spiel einen Tipp
  macht, tippt also meist auf etwas, das in etwa 6 von 10 Fällen eintrifft – egal wie gut die Analyse ist. **Die Auswahl der
  Spiele bestimmt die Trefferquote stärker als die Analyse.**

### 7 · Was vorhersagt – und was nicht
- **Trägt:** Saisonstärke (xG-Differenz, Tordifferenz, Punkte je Spiel), Heimrecht, mehrere neue Ausfälle zugleich – und, besser
  als alles zusammen, der Markt.
- **Trägt nicht oder kaum:** Serien, letzte 3 bis 6 Spiele, Dringlichkeit, Trainerwechsel, Belastung, einzelne Ausfälle,
  Tor-Profile und Tor-Flauten.
- Das deckt sich mit der Forschung: Märkte sind schwer zu schlagen, Wetten auf Serien und „Momentum“ verlieren, der Trainereffekt
  ist überwiegend Rückkehr zum Normalmaß.

### 8 · Feinsuche: das Nicht-Standardmäßige (29.11.2026)
Gesucht: kleine Signale, die über Tabelle und Form hinausgehen. Maßstab: Es muss **neben der Quote** auf beiden Zeiträumen in
dieselbe Richtung zeigen. Von 55 Signalen und rund 60 Ja/Nein-Faktoren hat das **genau eines** geschafft.

- **Der eine Fund – das Ballbesitz-Duell:** Treffen zwei Teams aufeinander, die beide gewohnt sind, den Ball zu haben (Summe der
  Saison-Ballbesitzwerte in den obersten 10 %, ab 112 %), fällt „Über 2,5“ öfter, als der Markt erwartet: 62,5 % statt 58,0 %
  (2022/23), 63,7 % statt 59,4 %, 61,1 % statt 59,9 %, 67,3 % statt 59,9 % (2025/26). In der laufenden Saison ist es umgekehrt
  (56,5 % statt 67,7 %, nur 85 Spiele) – und der Markt setzt diese Spiele jetzt deutlich höher an als früher. Bei einer
  „Einbahnstraße“ (ein Team ab 58 % Ballbesitz, das andere höchstens 45 %) gibt es den Effekt nicht. Als Spielregel auf
  ungesehenen Spielen: +6,6 % je Einsatz bei 165 Wetten (±14) – zu wenig für eine Regel, genug für ein Beobachtungsmerkmal.
- **Was Tore erklärt – auch wenn die Quote es schon weiß** (nützlich fürs Spielbild, nicht für den Preis):
  - **Der Heim-Angriff gegen die Gast-Abwehr entscheidet über „Über 2,5“** (Stärke 9,0 / 6,3) – der Gast-Angriff gegen die
    Heim-Abwehr fast gar nicht (2,3 / 0,7).
  - **„Beide treffen“ hängt am schwächeren der beiden Angriffe** (5,7 / 5,2) – nicht an der Summe der Tore.
  - **Chancen zählen, nicht Tore:** Schüsse aufs Tor (13,5 / 6,7) und xG sagen mehr als die Zahl der Spiele über 2,5. Teams mit
    „zu vielen Toren für ihre Chancen“ überschätzt der Markt sogar leicht (neben der Quote −1,8 / −1,6; Anteil über 2,5 −1,3 / −2,0).
  - **Foul-reiche Paarungen** haben weniger Tore (−7,2 / −1,8) – eingepreist.
- **Was den Sieg erklärt:** Schüsse aufs Tor (für minus gegen) sind so stark wie die xG-Differenz; „trifft zuerst“ und die Tore der
  ersten Halbzeit sagen ebenfalls viel. 2022–2025 wusste das alles noch mehr als die Quote (Stärke neben der Quote 4 bis 5), seit
  2025/26 nicht mehr (unter 1,5): **Der Markt hat die Chancen-Zahlen inzwischen eingepreist.**
- **Ansporn – was auf dem Spiel steht** (letzte 8 Spieltage, rechnerisch geprüft): Team im Abstiegskampf 29,6 % / 31,2 % – der
  Markt erwartete 29,3 % / 31,2 %. Gegen ein Team, für das es um nichts mehr geht: uneinheitlich. Schon abgestiegene Teams,
  feststehende Meister, „für beide geht es um nichts“: nichts, was auf beiden Zeiträumen hält. **Zwei schwache Hinweise:** Teams
  im Titelrennen gewinnen öfter als erwartet (66,7 % statt 63,5 %; 71,6 % statt 61,7 %, zusammen 372 Spiele), und im Kellerduell
  fällt „Unter 2,5“ etwas öfter (55,9 % statt 51,5 %; 54,1 % statt 50,5 %, zusammen 296 Spiele) – beides unter der Schwelle.
- **Das letzte Spiel** (spätes Gegentor, Platzverweis, Kantersieg, verdient oder unverdient gewonnen): keine Wirkung.
- **Glück und Pech gegenüber xG:** vollständig eingepreist (Pech-Team gewinnt 29,8 %, Markt erwartete 30,1 %).
- **Schiedsrichter, Wochentag, Anstoßzeit, Monat:** nichts neben der Quote.
- **Direktvergleich:** Tore früherer Duelle und „Revanche“ sagen neben der Quote nichts (+1,5 / −0,2; 28,0 % statt 28,4 %) –
  das Verbot im System kostet nichts.

**Lesart:** Das „gewisse Etwas“ steckt in öffentlichen Zahlen kaum noch. Was früher ein Vorteil war (Chancen statt Ergebnisse),
kennt der Markt heute. Für das Spielbild bleibt aber Handfestes: auf Chancen statt auf Tore schauen, „Über“ am Heim-Angriff gegen
die Gast-Abwehr festmachen, „Beide treffen“ am schwächeren Angriff, und Ballbesitz-Duelle als eigenes Muster kennen.

## Vorschläge für 1.5 (keiner ist umgesetzt)

**Nachtrag 29.11.2026:** Die Vorschläge 1, 2, 3, 4, 12 und 13 sind mit „Weg B“ (Teamnews als Einwand) und den Teamseiten der
Zweitquelle (Teil F) als **Version 1.6** umgesetzt – der Nutzer wählte sie aus und übertrug die Entscheidung über den Bau an Claude
(„Du entscheidest“). Die Vorschläge 5–11 sind nicht umgesetzt. Im Europapokal bleibt die Zahlenseite wie in 1.5.

**Stark belegt** (Tausende Fälle, beide Zeiträume, alle Ligen):

| Nr. | Vorschlag | Beleg |
|---|---|---|
| 1 | **Serien sind kein Rang-1-Grund mehr** (sieglos, ungeschlagen, Siege/Niederlagen in Folge): im Lage-Check nennen, aber „keine Richtung über die Saisonzahlen hinaus“ | Kurzfassung 2 |
| 2 | **Tor-Flauten, Gegentor-Serien und Tor-Profile nicht als Grund für einen Tor-Markt** – sie bleiben im Datenblatt, tragen aber keinen Tipp auf Beide treffen – Nein, Unter oder Über | Kurzfassung 3 |
| 3 | **Saison vor Form:** für die Sieg-Richtung zählen xG-Differenz, Tordifferenz und Punkte je Spiel der Saison; die letzten 6 nur ergänzend. In Schritt 4b die zwei „letzte 6“-Bausteine durch „xG-Differenz der Saison“ und „Tordifferenz der Saison“ ersetzen | Kurzfassung 4; Teil B |
| 4 | **Trainerwechsel und Belastung wie Dringlichkeit behandeln:** allein keine Richtung | Kurzfassung 2 |

**Mittel belegt:**

| Nr. | Vorschlag | Beleg |
|---|---|---|
| 5 | **Spielort als eigener Baustein; Vorrang Sieg-Markt nur für Heim-Favoriten** | Kurzfassung 4 |
| 6 | **Teamnews nach Menge statt nach Einzelspieler:** Richtung erst, wenn beim selben Team 3 oder mehr Stammspieler neu fehlen (oder 2+ in der Abwehr); ein einzelner neuer Ausfall – auch Torwart oder Torjäger – gibt keine Richtung. Für Tor-Märkte gibt die Position keine Richtung | Kurzfassung 5 (eine Saison; lässt sich mit weiteren Spielzeiten härten) |
| 7 | **Aufsteiger auswärts** als feste Gegenangabe gegen einen Auswärtssieg des Aufsteigers | Kurzfassung 2 |

**Schwach belegt – weiter messen:**

| Nr. | Vorschlag | Beleg |
|---|---|---|
| 8 | **Grenzfall → immer „Spielen: nein“** | 27 eigene Tipps (Kurzfassung 1) |
| 9 | **Spielauswahl:** Spiele mit klarem Heim-Favoriten bevorzugen; Vorprüfung nach Saisonstärke und Heimrecht ordnen | Kurzfassung 6 |

**Messung und Ablauf (ändern keinen Tipp):**

| Nr. | Vorschlag | Zweck |
|---|---|---|
| 10 | **Preisbuch:** zu jedem Tipp nach der Kontrolle Quote und Markt-Wahrscheinlichkeit notieren (Bearbeiter und Prüfer sehen es nicht) | zeigt nach rund 100 Tipps, ob „Spielen: ja“ den Markt schlägt |
| 11 | **Ablauf:** Prüfer sofort nach dem letzten Bearbeiter starten, Liste sofort sichern, Weckruf setzen | Ausfall von Schritt 2 am 28.11. |

**Aus der Feinsuche (29.11.) – fürs Spielbild, keine Tippregel:**

| Nr. | Vorschlag | Beleg |
|---|---|---|
| 12 | **Spielbild der Tor-Märkte umstellen:** „trifft es?“ aus Chancen (xG, Schüsse aufs Tor) statt aus Toren und Über-Anteilen; „Über 2,5“ zuerst am Heim-Angriff gegen die Gast-Abwehr prüfen; „Beide treffen“ am schwächeren der beiden Angriffe | Kurzfassung 8 |
| 13 | **Neues Beobachtungsmerkmal „Ballbesitz-Duell“** (beide Teams ballbesitzstark) – nur mitschreiben und auswerten | Kurzfassung 8 (ein Fund von über 100 Prüfungen; in der laufenden Saison bisher nicht) |

**Zurückgenommen aus der ersten Fassung:** „Tor-Märkte nur noch als Beobachtung“ – die eigenen Tor-Tipps mit „beide einig“ waren
nicht schlechter (16 von 24). Der Befund bleibt, dass sich Tor-Märkte aus Zahlen kaum vorhersagen lassen; ein Verbot trägt er nicht.

**Was die Vorschläge leisten und was nicht:** Sie nehmen Gründe aus dem System, die nachweislich nichts tragen oder in die
falsche Richtung zeigen, und stellen die Zahlen nach vorn, die tragen. Das sollte Fehltipps aus Scheingründen verringern. Ob 1.5
damit Gewinn bringt, ist damit nicht gesagt – dafür müsste der Rest (was Sports Mole in Worten weiß, die Abwägung) mehr wissen
als die Quote. Das misst nur Vorschlag 10.

**Quellen zum Stand der Forschung** (Zusammenfassungen und Auszüge gelesen, nicht die vollständigen Arbeiten):
- Markt-Effizienz und Favoriten: [Angelini / De Angelis / Singleton](https://cris.unibo.it/retrieve/8c5e3d3d-d36f-4279-b566-da91767d1a5c/information_efficiency_angelini_de_angelis_singleton.pdf) ·
  [Goddard / Asimakopoulos](https://www.stat.berkeley.edu/%7Ealdous/157/Papers/goddard.pdf) · [arXiv 1710.02824](https://pdf.arxiv.org/pdf/1710.02824)
- Serien und Momentum: [„Gambling on Momentum“, arXiv 2211.06052](https://www.arxiv.org/pdf/2211.06052) ·
  [Journal of Sports Economics 2014](https://ideas.repec.org/a/sae/jospec/v15y2014i6p636-649.html)
- Trainereffekt: [Flepp / Franck 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8670813) ·
  [Tinbergen-Papier](https://papers.tinbergen.nl/25054.pdf)
- Messen am Schlusskurs der Quote: [Karl Whelan](https://www.karlwhelan.com/?p=2595)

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

### Nach den Merkmalen der Tageslisten
- Rang-2-Blöcke einig: ja: 10 Tipps · Treffer 4 (Markt erwartete 5.9) · Gewinn/Verlust -3.51 Einsätze = -35.1 % je Einsatz (±53) · mittlere Quote 1.73 · Preis im Mittel -4.0 %
- Rang-2-Blöcke einig: nein: 28 Tipps · Treffer 14 (Markt erwartete 16.5) · Gewinn/Verlust -4.98 Einsätze = -17.8 % je Einsatz (±32) · mittlere Quote 1.69 · Preis im Mittel -5.5 %
- neue Rang-1-Gegenangabe: ja: 8 Tipps · Treffer 5 (Markt erwartete 4.8) · Gewinn/Verlust +0.36 Einsätze = +4.5 % je Einsatz (±60) · mittlere Quote 1.63 · Preis im Mittel -4.7 %
- neue Rang-1-Gegenangabe: nein: 30 Tipps · Treffer 13 (Markt erwartete 17.6) · Gewinn/Verlust -8.85 Einsätze = -29.5 % je Einsatz (±31) · mittlere Quote 1.72 · Preis im Mittel -5.2 %
- gegensätzliche Profile: ja: 5 Tipps · Treffer 4 (Markt erwartete 3.1) · Gewinn/Verlust +0.68 Einsätze = +13.6 % je Einsatz (±52) · mittlere Quote 1.62 · Preis im Mittel -4.2 %
- gegensätzliche Profile: nein: 32 Tipps · Treffer 13 (Markt erwartete 18.6) · Gewinn/Verlust -9.57 Einsätze = -29.9 % je Einsatz (±31) · mittlere Quote 1.73 · Preis im Mittel -5.2 %
- Tipp vor Anpfiff geändert: 4 Tipps · Treffer 1 (Markt erwartete 2.1) · Gewinn/Verlust -2.35 Einsätze = -58.8 % je Einsatz (±71) · mittlere Quote 1.88 · Preis im Mittel -5.7 %
- Europapokal (Champions/Europa/Conference League): 42 Tipps · Treffer 25 (Markt erwartete 27.0) · Gewinn/Verlust -3.34 Einsätze = -8.0 % je Einsatz (±25) · mittlere Quote 1.56 · Preis im Mittel -4.2 %

### Mit oder gegen den Markt getippt
- der Markt sah den getippten Ausgang bei mindestens 60 %: 47 Tipps · Treffer 29 (Markt erwartete 33.0) · Gewinn/Verlust -7.27 Einsätze = -15.5 % je Einsatz (±20) · mittlere Quote 1.39 · Preis im Mittel -3.5 %
- zwischen 50 und 60 %: 30 Tipps · Treffer 15 (Markt erwartete 16.3) · Gewinn/Verlust -4.31 Einsätze = -14.4 % je Einsatz (±31) · mittlere Quote 1.73 · Preis im Mittel -5.9 %
- unter 50 % (Tipp gegen die Markt-Meinung): 23 Tipps · Treffer 11 (Markt erwartete 9.7) · Gewinn/Verlust +1.02 Einsätze = +4.4 % je Einsatz (±46) · mittlere Quote 2.25 · Preis im Mittel -7.1 %
- Tipp = der Markt, den die Quote selbst am wahrscheinlichsten nannte: 41 Tipps · Treffer 25 (Markt erwartete 28.0) · Gewinn/Verlust -5.79 Einsätze = -14.1 % je Einsatz (±22) · mittlere Quote 1.43 · Preis im Mittel -3.7 %
- Tipp ≠ wahrscheinlichster Markt laut Quote: 59 Tipps · Treffer 30 (Markt erwartete 31.0) · Gewinn/Verlust -4.77 Einsätze = -8.1 % je Einsatz (±24) · mittlere Quote 1.87 · Preis im Mittel -6.0 %

### Tor-Märkte und Sieg-Märkte
- Sieg-Märkte: 22 Tipps · Treffer 13 (Markt erwartete 14.0) · Gewinn/Verlust -1.79 Einsätze = -8.1 % je Einsatz (±36) · mittlere Quote 1.63 · Preis im Mittel -3.5 %
- Tor-Märkte: 78 Tipps · Treffer 42 (Markt erwartete 44.9) · Gewinn/Verlust -8.77 Einsätze = -11.2 % je Einsatz (±19) · mittlere Quote 1.71 · Preis im Mittel -5.5 %
- Tor-Märkte, beide einig: 24 Tipps · Treffer 16 (Markt erwartete 13.9) · Gewinn/Verlust +2.69 Einsätze = +11.2 % je Einsatz (±34) · mittlere Quote 1.68 · Preis im Mittel -5.7 %
- Sieg-Märkte, beide einig: 7 Tipps · Treffer 4 (Markt erwartete 4.3) · Gewinn/Verlust -1.39 Einsätze = -19.9 % je Einsatz (±57) · mittlere Quote 1.70 · Preis im Mittel -4.2 %
- beide einig und kein Grenzfall: 28 Tipps · Treffer 19 (Markt erwartete 16.3) · Gewinn/Verlust +3.17 Einsätze = +11.3 % je Einsatz (±31) · mittlere Quote 1.70 · Preis im Mittel -5.4 %
- geteilt und kein Grenzfall: 43 Tipps · Treffer 25 (Markt erwartete 25.7) · Gewinn/Verlust -2.64 Einsätze = -6.1 % je Einsatz (±25) · mittlere Quote 1.67 · Preis im Mittel -4.8 %
- beide einig und Grenzfall: 3 Tipps · Treffer 1 (Markt erwartete 1.9) · Gewinn/Verlust -1.87 Einsätze = -62.3 % je Einsatz (±62) · mittlere Quote 1.57 · Preis im Mittel -4.7 %
- geteilt und Grenzfall: 24 Tipps · Treffer 9 (Markt erwartete 13.9) · Gewinn/Verlust -8.66 Einsätze = -36.1 % je Einsatz (±35) · mittlere Quote 1.73 · Preis im Mittel -5.1 %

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

---

# Teil C · Ausgabe von `b_lage.py`

## Verbesserungssuche 1.5 · Lage-Faktoren an alten Spielen
- 15467 Ligaspiele mit Quoten (zwölf Ligen, 2022/23 bis 28.11.2026), beide Teams mit mindestens 6 Saisonspielen.

Lesehilfe: „nach Saisonstärke erwartet“ zeigt, ob der Faktor über die Saisonzahlen hinaus etwas sagt; „Markt erwartete“ zeigt,
ob die Quote es schon weiß. ⚠ = der Unterschied zum Markt ist größer als die doppelte Zufallsschwankung.

### 1 · Serien (Liga, laufende Saison – wie im Lage-Check gezählt)
- sieglos seit 4 oder mehr Ligaspielen: 5802 Fälle · Team gewinnt 30.1 % · nach Saisonstärke erwartet 30.0 % · Markt erwartete 30.5 % · Einsatz auf das Team -11.3 % · auf den Gegner -6.0 %
- sieglos seit 6 oder mehr: 2895 Fälle · Team gewinnt 28.2 % · nach Saisonstärke erwartet 28.1 % · Markt erwartete 28.7 % · Einsatz auf das Team -12.9 % · auf den Gegner -6.0 %
- ungeschlagen seit 5 oder mehr: 4188 Fälle · Team gewinnt 50.4 % · nach Saisonstärke erwartet 50.4 % · Markt erwartete 50.1 % · Einsatz auf das Team -6.4 % · auf den Gegner -21.4 %
- ungeschlagen seit 8 oder mehr: 1782 Fälle · Team gewinnt 58.5 % · nach Saisonstärke erwartet 56.4 % · Markt erwartete 56.4 % · Einsatz auf das Team -2.2 % · auf den Gegner -29.8 %
- 3 oder mehr Siege in Folge: 2212 Fälle · Team gewinnt 51.6 % · nach Saisonstärke erwartet 51.8 % · Markt erwartete 51.4 % · Einsatz auf das Team -5.7 % · auf den Gegner -16.9 %
- 5 oder mehr Siege in Folge: 659 Fälle · Team gewinnt 60.1 % · nach Saisonstärke erwartet 59.9 % · Markt erwartete 59.1 % · Einsatz auf das Team -4.3 % · auf den Gegner -28.5 %
- 3 oder mehr Niederlagen in Folge: 1973 Fälle · Team gewinnt 26.4 % · nach Saisonstärke erwartet 28.9 % · Markt erwartete 29.5 % · Einsatz auf das Team -19.2 % · auf den Gegner -3.6 % ⚠ weicht vom Markt ab
- 4 oder mehr Niederlagen in Folge: 893 Fälle · Team gewinnt 25.0 % · nach Saisonstärke erwartet 27.1 % · Markt erwartete 27.7 % · Einsatz auf das Team -20.5 % · auf den Gegner -6.3 %
- Heimteam daheim ungeschlagen seit 5 oder mehr: 2828 Fälle · Team gewinnt 56.3 % · nach Saisonstärke erwartet 54.4 % · Markt erwartete 54.5 % · Einsatz auf das Team -0.1 % · auf den Gegner -22.1 % ⚠ weicht vom Markt ab
- Heimteam daheim sieglos seit 4 oder mehr: 1897 Fälle · Team gewinnt 33.4 % · nach Saisonstärke erwartet 35.7 % · Markt erwartete 35.5 % · Einsatz auf das Team -12.2 % · auf den Gegner -0.1 % ⚠ weicht vom Markt ab
- Gast auswärts sieglos seit 5 oder mehr: 2720 Fälle · Team gewinnt 22.6 % · nach Saisonstärke erwartet 23.1 % · Markt erwartete 23.8 % · Einsatz auf das Team -14.5 % · auf den Gegner -5.9 %
- Gast auswärts 3 oder mehr Siege in Folge: 742 Fälle · Team gewinnt 47.8 % · nach Saisonstärke erwartet 47.1 % · Markt erwartete 46.9 % · Einsatz auf das Team -5.5 % · auf den Gegner -11.1 %
- letztes Spiel mit 3 oder mehr Toren Unterschied verloren: 2401 Fälle · Team gewinnt 32.5 % · nach Saisonstärke erwartet 33.0 % · Markt erwartete 33.9 % · Einsatz auf das Team -12.9 % · auf den Gegner -5.4 %
- letztes Spiel mit 3 oder mehr Toren Unterschied gewonnen: 2421 Fälle · Team gewinnt 45.9 % · nach Saisonstärke erwartet 45.7 % · Markt erwartete 45.6 % · Einsatz auf das Team -8.1 % · auf den Gegner -14.9 %
- Serie gegen Serie: Team ungeschlagen seit 5+, Gegner sieglos seit 4+: 761 Fälle · Team gewinnt 54.8 % · nach Saisonstärke erwartet 58.5 % · Markt erwartete 57.6 % · Einsatz auf das Team -9.3 % · auf den Gegner -22.4 %

### 2 · Dringlichkeit der Punkte (letztes Saisondrittel)
- Team im Abstiegskampf (höchstens 3 Punkte über dem Strich): 3599 Fälle · Team gewinnt 28.1 % · nach Saisonstärke erwartet 27.7 % · Markt erwartete 28.5 % · Einsatz auf das Team -10.3 % · auf den Gegner -6.4 %
- Team im Abstiegskampf gegen Team, für das es um nichts geht: 415 Fälle · Team gewinnt 29.4 % · nach Saisonstärke erwartet 27.8 % · Markt erwartete 30.1 % · Einsatz auf das Team -7.7 % · auf den Gegner +2.0 %
- Team, für das es um nichts geht (8+ Punkte von Abstieg und Platz 6): 1419 Fälle · Team gewinnt 33.6 % · nach Saisonstärke erwartet 34.8 % · Markt erwartete 33.4 % · Einsatz auf das Team -5.1 % · auf den Gegner -5.3 %
- Team unter den ersten 3 im letzten Saisondrittel: 1637 Fälle · Team gewinnt 59.9 % · nach Saisonstärke erwartet 57.2 % · Markt erwartete 58.2 % · Einsatz auf das Team -0.1 % · auf den Gegner -16.9 %
- Abstiegskampf in den letzten 5 Spielen der Saison: 1429 Fälle · Team gewinnt 30.7 % · nach Saisonstärke erwartet 28.2 % · Markt erwartete 29.7 % · Einsatz auf das Team -4.7 % · auf den Gegner -7.2 %
- Abstiegskampf daheim (letztes Saisondrittel): 1820 Fälle · Team gewinnt 33.8 % · nach Saisonstärke erwartet 34.2 % · Markt erwartete 34.5 % · Einsatz auf das Team -9.3 % · auf den Gegner -6.7 %

### 3 · Trainerwechsel in der laufenden Saison (wo FS die Trainer führt)
- 1. Spiel unter dem neuen Trainer: 809 Fälle · Team gewinnt 34.0 % · nach Saisonstärke erwartet 33.1 % · Markt erwartete 34.4 % · Einsatz auf das Team -10.7 % · auf den Gegner -10.8 %
- 2. bis 4. Spiel unter dem neuen Trainer: 2126 Fälle · Team gewinnt 32.8 % · nach Saisonstärke erwartet 33.9 % · Markt erwartete 34.8 % · Einsatz auf das Team -15.1 % · auf den Gegner -5.8 %
- 5. bis 10. Spiel unter dem neuen Trainer: 3982 Fälle · Team gewinnt 36.0 % · nach Saisonstärke erwartet 35.3 % · Markt erwartete 36.0 % · Einsatz auf das Team -7.9 % · auf den Gegner -8.4 %

### 4 · Belastung (Ruhetage aus Liga- und Europapokalspielen; nationale Pokalspiele führt FS nicht)
- höchstens 3 Tage seit dem letzten Spiel: 4931 Fälle · Team gewinnt 41.6 % · nach Saisonstärke erwartet 40.9 % · Markt erwartete 41.0 % · Einsatz auf das Team -6.2 % · auf den Gegner -15.2 %
- höchstens 3 Tage Pause, Gegner mindestens 6: 1053 Fälle · Team gewinnt 54.5 % · nach Saisonstärke erwartet 52.1 % · Markt erwartete 52.4 % · Einsatz auf das Team -2.1 % · auf den Gegner -24.5 %
- Europapokal in den 4 Tagen davor: 1787 Fälle · Team gewinnt 52.3 % · nach Saisonstärke erwartet 52.4 % · Markt erwartete 53.0 % · Einsatz auf das Team -7.4 % · auf den Gegner -13.4 %
- Europapokal davor, Gegner ohne Europapokal davor: 1485 Fälle · Team gewinnt 55.8 % · nach Saisonstärke erwartet 55.4 % · Markt erwartete 56.1 % · Einsatz auf das Team -5.3 % · auf den Gegner -12.5 %
- Europapokal davor und auswärts: 857 Fälle · Team gewinnt 43.5 % · nach Saisonstärke erwartet 45.3 % · Markt erwartete 45.7 % · Einsatz auf das Team -11.9 % · auf den Gegner -4.5 %
- Europapokal in den 4 Tagen danach: 1479 Fälle · Team gewinnt 55.7 % · nach Saisonstärke erwartet 54.2 % · Markt erwartete 55.2 % · Einsatz auf das Team -3.5 % · auf den Gegner -5.7 %
- Europapokal davor UND danach: 520 Fälle · Team gewinnt 53.5 % · nach Saisonstärke erwartet 54.4 % · Markt erwartete 54.2 % · Einsatz auf das Team -4.3 % · auf den Gegner -7.3 %
- mindestens 10 Tage Pause (z. B. nach Länderspielpause): 4714 Fälle · Team gewinnt 36.6 % · nach Saisonstärke erwartet 37.4 % · Markt erwartete 37.5 % · Einsatz auf das Team -12.0 % · auf den Gegner -9.6 %

### 5 · Aufsteiger und Tabellenlage
- Aufsteiger (erste Saison in der Liga), daheim: 2891 Fälle · Team gewinnt 39.3 % · nach Saisonstärke erwartet 39.0 % · Markt erwartete 38.6 % · Einsatz auf das Team -5.8 % · auf den Gegner -11.2 %
- Aufsteiger, auswärts: 2882 Fälle · Team gewinnt 24.2 % · nach Saisonstärke erwartet 25.9 % · Markt erwartete 26.4 % · Einsatz auf das Team -20.8 % · auf den Gegner -2.2 % ⚠ weicht vom Markt ab
- Tabellenführer: 1305 Fälle · Team gewinnt 63.8 % · nach Saisonstärke erwartet 63.7 % · Markt erwartete 62.4 % · Einsatz auf das Team -0.6 % · auf den Gegner -21.9 %
- Tabellenletzter: 1711 Fälle · Team gewinnt 22.2 % · nach Saisonstärke erwartet 22.8 % · Markt erwartete 23.9 % · Einsatz auf das Team -17.5 % · auf den Gegner -2.8 %
- Spitzenspiel: beide unter den ersten 4 – Heimteam: 522 Fälle · Team gewinnt 43.7 % · nach Saisonstärke erwartet 44.4 % · Markt erwartete 44.4 % · Einsatz auf das Team -9.2 % · auf den Gegner -13.8 %

### 6 · Wie viele letzte Spiele sollen zählen? (Heimsieg ja/nein, Fehlermaß auf den Nachprüf-Spielen, kleiner = besser)
(nur Spiele, in denen beide Teams mindestens 15 Saisonspiele hatten: Einstellen 7900, Nachprüfen 2627)
- Grundwert: 0.6860
- letzte 3: Punkte 0.6738 · xG-Differenz 0.6624
- letzte 6: Punkte 0.6639 · xG-Differenz 0.6494
- letzte 10: Punkte 0.6524 · xG-Differenz 0.6414
- letzte 15: Punkte 0.6439 · xG-Differenz 0.6379
- ganze Saison: Punkte 0.6370 · xG-Differenz 0.6361
- Saison-xG-Differenz + xG-Differenz der letzten 6: 0.6354
- Markt: 0.6182

### 7 · „Heiß“ oder „kalt“: Form gegen die Erwartung (Punkte der letzten 6 minus die Punkte, die der Markt in diesen Spielen erwartete)
- heiß: in den letzten 6 mindestens 4 Punkte mehr als erwartet: 2788 Fälle · Team gewinnt 41.4 % · nach Saisonstärke erwartet 42.2 % · Markt erwartete 41.1 % · Einsatz auf das Team -8.2 % · auf den Gegner -11.1 %
- sehr heiß: mindestens 6 Punkte mehr als erwartet: 614 Fälle · Team gewinnt 39.4 % · nach Saisonstärke erwartet 41.6 % · Markt erwartete 39.9 % · Einsatz auf das Team -11.2 % · auf den Gegner -15.2 %
- kalt: mindestens 4 Punkte weniger als erwartet: 2735 Fälle · Team gewinnt 35.7 % · nach Saisonstärke erwartet 34.9 % · Markt erwartete 36.0 % · Einsatz auf das Team -9.2 % · auf den Gegner -5.4 %
- sehr kalt: mindestens 6 Punkte weniger als erwartet: 491 Fälle · Team gewinnt 34.4 % · nach Saisonstärke erwartet 36.5 % · Markt erwartete 38.1 % · Einsatz auf das Team -20.6 % · auf den Gegner -8.8 %
- heiß gegen kalt (Team +4, Gegner −4): 250 Fälle · Team gewinnt 52.0 % · nach Saisonstärke erwartet 45.3 % · Markt erwartete 43.5 % · Einsatz auf das Team +13.2 % · auf den Gegner -15.5 % ⚠ weicht vom Markt ab
- Gewicht der Form neben dem Markt (Heimsieg; 0 = der Markt weiß schon alles): +0.005 je Punkt Unterschied je Spiel (Markt-Gewicht 1.02)

### 8 · Tor-Serien und Tor-Märkte (eingetroffen · vom Markt erwartet · Ertrag)
- ein Team seit 2+ Spielen ohne Tor → Beide treffen – Nein: 2194 Fälle · eingetroffen 44.7 % · Markt erwartete 48.1 % · -13.5 % je Einsatz (2194 Wetten, Treffer 45 %; ±4.2) ⚠ weicht vom Markt ab
- ein Team seit 3+ Spielen ohne Tor → Beide treffen – Nein: 659 Fälle · eingetroffen 45.2 % · Markt erwartete 49.0 % · -13.4 % je Einsatz (659 Wetten, Treffer 45 %; ±7.5)
- ein Team seit 3+ Spielen ohne Tor → Unter 2,5: 659 Fälle · eingetroffen 46.0 % · Markt erwartete 49.9 % · -13.9 % je Einsatz (659 Wetten, Treffer 46 %; ±7.4) ⚠ weicht vom Markt ab
- beide Teams treffen seit 6+ Spielen immer → Beide treffen – Ja: 618 Fälle · eingetroffen 59.1 % · Markt erwartete 57.5 % · -2.2 % je Einsatz (618 Wetten, Treffer 59 %; ±6.7)
- beide Teams kassieren seit 6+ Spielen immer → Beide treffen – Ja: 515 Fälle · eingetroffen 56.1 % · Markt erwartete 56.4 % · -6.5 % je Einsatz (515 Wetten, Treffer 56 %; ±7.4)
- beide Teams kassieren seit 6+ Spielen immer → Über 2,5: 515 Fälle · eingetroffen 52.2 % · Markt erwartete 55.0 % · -10.7 % je Einsatz (515 Wetten, Treffer 52 %; ±7.7)
- ein Team seit 3+ Spielen zu null → Beide treffen – Nein: 679 Fälle · eingetroffen 45.7 % · Markt erwartete 48.0 % · -11.5 % je Einsatz (679 Wetten, Treffer 46 %; ±7.5)
- ein Team seit 3+ Spielen zu null → Unter 2,5: 679 Fälle · eingetroffen 46.1 % · Markt erwartete 47.3 % · -9.4 % je Einsatz (679 Wetten, Treffer 46 %; ±7.7)
- Heimteam trifft seit 8+ Spielen, Gast kassiert seit 8+ Spielen → Über 2,5: 183 Fälle · eingetroffen 66.1 % · Markt erwartete 64.0 % · -1.3 % je Einsatz (183 Wetten, Treffer 66 %; ±10.8)
- gegensätzliche Profile (ein Team 5+ von 6 über, das andere höchstens 1 von 6) → Über 2,5: 395 Fälle · eingetroffen 54.2 % · Markt erwartete 52.4 % · -2.0 % je Einsatz (395 Wetten, Treffer 54 %; ±9.3)
- Europapokal davor bei einem Team → Über 2,5: 1636 Fälle · eingetroffen 57.3 % · Markt erwartete 57.3 % · -4.8 % je Einsatz (1636 Wetten, Treffer 57 %; ±4.2)
- letztes Saisondrittel, für beide geht es um nichts → Über 2,5: 121 Fälle · eingetroffen 56.2 % · Markt erwartete 49.6 % · +5.7 % je Einsatz (121 Wetten, Treffer 56 %; ±17.2)
- letzte 3 Spieltage der Saison → Über 2,5: 1324 Fälle · eingetroffen 60.6 % · Markt erwartete 56.7 % · +1.4 % je Einsatz (1324 Wetten, Treffer 61 %; ±4.6) ⚠ weicht vom Markt ab
- Gewicht neben dem Markt für Über 2,5: letzte 6 beider Teams +0.088 · Saison beider Teams -0.281 (Markt-Gewicht 1.07; 0 = der Markt weiß es schon)
- Gewicht neben dem Markt für Beide treffen – Ja: letzte 6 beider Teams +0.027 · Saison beider Teams +0.042 (Markt-Gewicht 0.88; 0 = der Markt weiß es schon)

### 9 · Gegenprobe der auffälligen Befunde: hält es auf beiden Zeiträumen? (Einstellen 2022/23–2024/25 | Nachprüfen 2025/26–2026/27)
Je Zeile: eingetroffen / vom Markt erwartet / Ertrag. Nur was auf BEIDEN Zeiträumen in dieselbe Richtung zeigt, ist ernst zu nehmen.
- Beide treffen – Ja, wenn ein Team seit 2+ Spielen ohne Tor ist: 54.9 % / 51.6 % / -0.2 % je Einsatz (1576 Wetten, Treffer 55 %; ±4.6) | 56.5 % / 52.6 % / +1.6 % je Einsatz (618 Wetten, Treffer 56 %; ±7.3)
- Beide treffen – Nein im selben Fall: 45.1 % / 48.4 % / -13.2 % je Einsatz (1576 Wetten, Treffer 45 %; ±4.9) | 43.5 % / 47.4 % / -14.3 % je Einsatz (618 Wetten, Treffer 44 %; ±8.0)
- Über 2,5, wenn ein Team seit 2+ Spielen ohne Tor ist: 53.3 % / 50.5 % / -1.1 % je Einsatz (1576 Wetten, Treffer 53 %; ±4.8) | 56.6 % / 51.0 % / +6.4 % je Einsatz (618 Wetten, Treffer 57 %; ±7.7)
- Sieg des Teams, das seit 2+ Spielen ohne Tor ist: 33.0 % / 32.2 % / -7.1 % je Einsatz (1635 Wetten, Treffer 33 %; ±7.9) | 24.7 % / 30.3 % / -30.8 % je Einsatz (643 Wetten, Treffer 25 %; ±11.0)
- Über 2,5 an den letzten 3 Spieltagen der Saison: 61.6 % / 56.2 % / +4.1 % je Einsatz (1002 Wetten, Treffer 62 %; ±5.4) | 57.5 % / 58.2 % / -6.8 % je Einsatz (322 Wetten, Treffer 57 %; ±9.2)
- Beide treffen – Ja an den letzten 3 Spieltagen: 58.7 % / 55.7 % / -0.2 % je Einsatz (1002 Wetten, Treffer 59 %; ±5.4) | 61.5 % / 58.2 % / -0.7 % je Einsatz (322 Wetten, Treffer 61 %; ±8.9)
- Sieg gegen ein Team mit 3+ Niederlagen in Folge: 45.5 % / 45.6 % / -4.0 % je Einsatz (1440 Wetten, Treffer 45 %; ±6.3) | 47.7 % / 46.7 % / -2.6 % je Einsatz (533 Wetten, Treffer 48 %; ±10.0)
- Sieg des Heimteams, das daheim seit 5+ ungeschlagen ist: 57.4 % / 54.7 % / +2.1 % je Einsatz (2073 Wetten, Treffer 57 %; ±4.8) | 53.4 % / 53.7 % / -6.1 % je Einsatz (755 Wetten, Treffer 53 %; ±7.3)
- Sieg gegen ein Heimteam, das daheim seit 4+ sieglos ist: 40.3 % / 38.5 % / +0.5 % je Einsatz (1363 Wetten, Treffer 40 %; ±7.5) | 42.1 % / 39.4 % / -1.8 % je Einsatz (534 Wetten, Treffer 42 %; ±11.1)
- Sieg gegen einen Aufsteiger, der auswärts spielt: 50.9 % / 49.7 % / -1.9 % je Einsatz (2058 Wetten, Treffer 51 %; ±4.8) | 49.5 % / 48.8 % / -2.8 % je Einsatz (824 Wetten, Treffer 50 %; ±7.5)
- Sieg des „heißen“ Teams gegen ein „kaltes“ (+4 / −4 Punkte gegen die Erwartung): 51.1 % / 43.7 % / +10.6 % je Einsatz (180 Wetten, Treffer 51 %; ±19.0) | 54.3 % / 43.1 % / +19.9 % je Einsatz (70 Wetten, Treffer 54 %; ±30.0)
- Sieg gegen ein „sehr kaltes“ Team (−6 Punkte gegen die Erwartung): 38.7 % / 37.7 % / -1.9 % je Einsatz (367 Wetten, Treffer 39 %; ±16.2) | 29.0 % / 37.6 % / -29.3 % je Einsatz (124 Wetten, Treffer 29 %; ±23.3)
- Sieg des Teams mit höchstens 3 Tagen Pause gegen ausgeruhten Gegner: 54.9 % / 53.4 % / -3.0 % je Einsatz (723 Wetten, Treffer 55 %; ±7.5) | 53.6 % / 50.2 % / -0.1 % je Einsatz (330 Wetten, Treffer 54 %; ±11.7)
- Sieg des Tabellenführers: 64.1 % / 63.1 % / -1.0 % je Einsatz (918 Wetten, Treffer 64 %; ±5.5) | 63.3 % / 60.8 % / +0.2 % je Einsatz (387 Wetten, Treffer 63 %; ±8.7)
- Sieg eines Teams unter den ersten 3 im letzten Saisondrittel: 61.2 % / 58.5 % / +1.5 % je Einsatz (1240 Wetten, Treffer 61 %; ±5.3) | 55.7 % / 57.3 % / -5.0 % je Einsatz (397 Wetten, Treffer 56 %; ±9.7)
- Über 2,5, wenn beide Teams seit 6+ Spielen immer kassieren: 52.4 % / 54.9 % / -10.7 % je Einsatz (347 Wetten, Treffer 52 %; ±9.3) | 51.8 % / 55.3 % / -10.9 % je Einsatz (168 Wetten, Treffer 52 %; ±13.6)
- Unter 2,5, wenn beide Teams seit 6+ Spielen immer kassieren: 47.6 % / 45.1 % / -2.9 % je Einsatz (347 Wetten, Treffer 48 %; ±11.4) | 48.2 % / 44.7 % / +0.5 % je Einsatz (168 Wetten, Treffer 48 %; ±16.5)

### 10 · Tor-Profile: Überschätzt der Markt „Tor-Teams“ und „Minimalisten“? (Einstellen | Nachprüfen)
- Über 2,5, wenn beide Teams in der Saison mindestens 65 % über 2,5 haben: 60.8 % / 61.8 % / -6.5 % je Einsatz (627 Wetten, Treffer 61 %; ±6.1) | 59.6 % / 63.6 % / -11.6 % je Einsatz (265 Wetten, Treffer 60 %; ±9.2)
- Unter 2,5 im selben Fall: 39.2 % / 38.2 % / -6.8 % je Einsatz (627 Wetten, Treffer 39 %; ±9.6) | 40.4 % / 36.4 % / -2.9 % je Einsatz (265 Wetten, Treffer 40 %; ±15.0)
- Unter 2,5, wenn beide Teams in der Saison höchstens 40 % über 2,5 haben: 57.4 % / 56.5 % / -4.2 % je Einsatz (455 Wetten, Treffer 57 %; ±7.8) | 55.4 % / 55.5 % / -5.6 % je Einsatz (166 Wetten, Treffer 55 %; ±13.3)
- Über 2,5 im selben Fall: 42.6 % / 43.5 % / -10.0 % je Einsatz (455 Wetten, Treffer 43 %; ±9.9) | 44.6 % / 44.5 % / -6.7 % je Einsatz (166 Wetten, Treffer 45 %; ±16.4)
- Beide treffen – Ja, wenn bei beiden Teams in der Saison mindestens 65 % beide trafen: 58.1 % / 58.9 % / -6.9 % je Einsatz (470 Wetten, Treffer 58 %; ±7.4) | 60.2 % / 60.0 % / -5.0 % je Einsatz (254 Wetten, Treffer 60 %; ±9.8)
- Beide treffen – Nein, wenn bei beiden höchstens 40 %: 51.1 % / 51.5 % / -7.2 % je Einsatz (415 Wetten, Treffer 51 %; ±9.0) | 47.2 % / 51.2 % / -13.7 % je Einsatz (123 Wetten, Treffer 47 %; ±16.7)
- Beide treffen – Ja im selben Fall (höchstens 40 %): 48.9 % / 48.5 % / -6.2 % je Einsatz (415 Wetten, Treffer 49 %; ±9.5) | 52.8 % / 48.8 % / +1.4 % je Einsatz (123 Wetten, Treffer 53 %; ±17.6)
- Über 2,5, wenn beide in den letzten 6 mindestens 5-mal über lagen: 60.3 % / 61.3 % / -6.1 % je Einsatz (277 Wetten, Treffer 60 %; ±9.3) | 57.6 % / 62.9 % / -11.8 % je Einsatz (125 Wetten, Treffer 58 %; ±13.9)
- Unter 2,5, wenn beide in den letzten 6 höchstens 1-mal über lagen: 62.0 % / 55.7 % / +5.5 % je Einsatz (121 Wetten, Treffer 62 %; ±15.2) | 41.4 % / 53.8 % / -23.8 % je Einsatz (29 Wetten, Treffer 41 %; ±34.7)

### 11 · Hält das Wichtigste in jeder Liga? (alle Spielzeiten)
Je Liga: (a) Fehlermaß Heimsieg mit Saison-xG-Differenz gegen Punkte der letzten 6 – kleiner = besser; (b) Beide treffen – Nein nach Tor-Flaute (2+ Spiele ohne Tor): eingetroffen / Markt erwartete / Ertrag
- Bundesliga: (a) Saison 0.6194 gegen letzte 6 0.6534 · (b) 42 % / 44 % / -12 % (110 Spiele)
- 2. Bundesliga: (a) Saison 0.6619 gegen letzte 6 0.6849 · (b) 47 % / 40 % / +5 % (116 Spiele)
- Premier League: (a) Saison 0.6279 gegen letzte 6 0.6563 · (b) 47 % / 45 % / -4 % (176 Spiele)
- Championship: (a) Saison 0.6550 gegen letzte 6 0.6711 · (b) 44 % / 49 % / -18 % (291 Spiele)
- League One: (a) Saison 0.6545 gegen letzte 6 0.6666 · (b) 45 % / 48 % / -13 % (337 Spiele)
- La Liga: (a) Saison 0.6347 gegen letzte 6 0.6572 · (b) 45 % / 53 % / -20 % (191 Spiele)
- Serie A: (a) Saison 0.6112 gegen letzte 6 0.6373 · (b) 45 % / 52 % / -18 % (214 Spiele)
- Ligue 1: (a) Saison 0.6255 gegen letzte 6 0.6497 · (b) 46 % / 48 % / -11 % (174 Spiele)
- Eredivisie: (a) Saison 0.6088 gegen letzte 6 0.6435 · (b) 38 % / 44 % / -19 % (122 Spiele)
- Liga Portugal: (a) Saison 0.5782 gegen letzte 6 0.6266 · (b) 45 % / 52 % / -19 % (176 Spiele)
- Süper Lig: (a) Saison 0.6174 gegen letzte 6 0.6576 · (b) 44 % / 46 % / -12 % (156 Spiele)
- Schottland Premiership: (a) Saison 0.5956 gegen letzte 6 0.6386 · (b) 47 % / 49 % / -11 % (131 Spiele)

---

# Teil D · Ausgabe von `b_aufstellung.py`

## Verbesserungssuche 1.5 · Teamnews an alten Spielen (Aufstellungen)
- Spiele mit vollständigen Aufstellungen: 1346; ausgewertete Team-Einsätze (ab dem 7. Saisonspiel): 1965
- „Stammspieler“ = stand in mindestens 60 % der bisherigen Saisonspiele in der Startelf. „fehlt neu“ = Stammspieler, startete im
  letzten Ligaspiel, steht heute nicht in der Startelf (Verletzung, Sperre oder Schonung – der Grund ist nicht zu sehen).

### 1 · Neue Ausfälle von Stammspielern (Regel 7c)
- kein Stammspieler fehlt neu: 506 Fälle · Team gewinnt 36.4 % · nach Saisonstärke erwartet 35.9 % · Markt erwartete 36.5 % · Tore 1.39 : 1.33 · Einsatz auf das Team -10.5 % · auf den Gegner -12.2 %
- genau 1 Stammspieler fehlt neu: 712 Fälle · Team gewinnt 37.2 % · nach Saisonstärke erwartet 36.9 % · Markt erwartete 37.2 % · Tore 1.35 : 1.39 · Einsatz auf das Team -7.6 % · auf den Gegner -15.3 %
- 2 Stammspieler fehlen neu: 443 Fälle · Team gewinnt 37.9 % · nach Saisonstärke erwartet 38.7 % · Markt erwartete 38.5 % · Tore 1.37 : 1.34 · Einsatz auf das Team -12.4 % · auf den Gegner -13.0 %
- 3 oder mehr fehlen neu: 304 Fälle · Team gewinnt 35.5 % · nach Saisonstärke erwartet 41.4 % · Markt erwartete 40.1 % · Tore 1.38 : 1.43 · Einsatz auf das Team -20.8 % · auf den Gegner +1.1 % ◆ weicht von der Saisonstärke ab
- 2+ fehlen neu, beim Gegner keiner: 171 Fälle · Team gewinnt 36.8 % · nach Saisonstärke erwartet 40.6 % · Markt erwartete 38.7 % · Tore 1.30 : 1.51 · Einsatz auf das Team -16.2 % · auf den Gegner -8.9 %

### 2 · Wie vollständig ist die Stammelf?
- alle Stammspieler in der Startelf: 179 Fälle · Team gewinnt 38.0 % · nach Saisonstärke erwartet 38.1 % · Markt erwartete 39.2 % · Tore 1.54 : 1.31 · Einsatz auf das Team -9.7 % · auf den Gegner -11.4 %
- höchstens 70 % der Stammspieler in der Startelf: 686 Fälle · Team gewinnt 36.6 % · nach Saisonstärke erwartet 39.4 % · Markt erwartete 38.5 % · Tore 1.42 : 1.44 · Einsatz auf das Team -14.0 % · auf den Gegner -3.1 %
- 5 oder mehr Wechsel in der Startelf gegenüber dem letzten Spiel: 497 Fälle · Team gewinnt 37.6 % · nach Saisonstärke erwartet 39.7 % · Markt erwartete 38.4 % · Tore 1.46 : 1.45 · Einsatz auf das Team -13.5 % · auf den Gegner -17.8 %
- keine Änderung der Startelf: 68 Fälle · Team gewinnt 36.8 % · nach Saisonstärke erwartet 34.5 % · Markt erwartete 34.4 % · Tore 1.22 : 1.31 · Einsatz auf das Team -7.0 % · auf den Gegner -2.3 %

### 3 · Der wichtigste Torschütze (mindestens 3 Tore und ein Viertel der Teamtore)
- Torjäger steht in der Startelf: 608 Fälle · Team gewinnt 36.8 % · nach Saisonstärke erwartet 36.2 % · Markt erwartete 36.8 % · Tore 1.37 : 1.33 · Einsatz auf das Team -8.5 % · auf den Gegner -14.5 %
- Torjäger steht nicht in der Startelf: 222 Fälle · Team gewinnt 35.6 % · nach Saisonstärke erwartet 38.7 % · Markt erwartete 37.4 % · Tore 1.42 : 1.44 · Einsatz auf das Team -13.7 % · auf den Gegner -3.2 %
- Torjäger fehlt neu (startete zuletzt): 104 Fälle · Team gewinnt 37.5 % · nach Saisonstärke erwartet 39.2 % · Markt erwartete 37.0 % · Tore 1.43 : 1.42 · Einsatz auf das Team -10.3 % · auf den Gegner -10.8 %

### 4 · Rückkehrer (Stammspieler, im letzten Spiel nicht dabei, heute in der Startelf)
- 1 Rückkehrer: 501 Fälle · Team gewinnt 34.1 % · nach Saisonstärke erwartet 38.1 % · Markt erwartete 38.3 % · Tore 1.34 : 1.40 · Einsatz auf das Team -21.0 % · auf den Gegner -11.0 % ⚠ weicht vom Markt ab
- 2 oder mehr Rückkehrer: 122 Fälle · Team gewinnt 44.3 % · nach Saisonstärke erwartet 41.1 % · Markt erwartete 39.9 % · Tore 1.48 : 1.23 · Einsatz auf das Team +5.2 % · auf den Gegner -31.3 %

### 5 · Neue Ausfälle nach Position (Regel 7b)
- Stammtorwart fehlt neu: 128 Fälle · Team gewinnt 39.8 % · nach Saisonstärke erwartet 38.6 % · Markt erwartete 38.6 % · Tore 1.43 : 1.32 · Einsatz auf das Team -1.9 % · auf den Gegner -7.5 %
- 1 Abwehr-Stammspieler fehlt neu: 698 Fälle · Team gewinnt 37.2 % · nach Saisonstärke erwartet 38.3 % · Markt erwartete 37.9 % · Tore 1.32 : 1.32 · Einsatz auf das Team -10.7 % · auf den Gegner -13.2 %
- 2+ Abwehr-Stammspieler fehlen neu: 167 Fälle · Team gewinnt 35.9 % · nach Saisonstärke erwartet 41.3 % · Markt erwartete 40.4 % · Tore 1.40 : 1.43 · Einsatz auf das Team -20.6 % · auf den Gegner -5.5 %
- 1+ Mittelfeld-Stammspieler fehlt neu: 717 Fälle · Team gewinnt 35.3 % · nach Saisonstärke erwartet 38.1 % · Markt erwartete 37.9 % · Tore 1.35 : 1.44 · Einsatz auf das Team -16.6 % · auf den Gegner -7.5 %
- 1+ Angriffs-Stammspieler fehlt neu: 586 Fälle · Team gewinnt 36.5 % · nach Saisonstärke erwartet 39.8 % · Markt erwartete 39.1 % · Tore 1.38 : 1.42 · Einsatz auf das Team -14.7 % · auf den Gegner -4.5 %

### 6 · Tor-Märkte und Aufstellung (eingetroffen · vom Markt erwartet · Ertrag)
- bei einem Team fehlt der Torjäger → Beide treffen – Nein: 211 Spiele · eingetroffen 40.8 % · Markt erwartete 46.1 % · Ertrag -17.9 %
- bei einem Team fehlt der Torjäger → Unter 2,5: 211 Spiele · eingetroffen 44.5 % · Markt erwartete 47.5 % · Ertrag -12.4 %
- bei einem Team fehlen 2+ Stammspieler neu → Über 2,5: 579 Spiele · eingetroffen 53.9 % · Markt erwartete 53.1 % · Ertrag -4.0 %
- bei einem Team fehlen 2+ Stammspieler neu → Beide treffen – Ja: 579 Spiele · eingetroffen 55.6 % · Markt erwartete 53.8 % · Ertrag -2.9 %
- beide Teams mit voller Stammelf → Über 2,5: nur 12 Fälle – zu wenige
- bei einem Team fehlen 1+ Abwehr-Stammspieler oder der Stammtorwart neu → Über 2,5: 679 Spiele · eingetroffen 52.7 % · Markt erwartete 52.5 % · Ertrag -4.5 %
- bei einem Team fehlen 1+ Abwehr-Stammspieler oder der Stammtorwart neu → Beide treffen – Ja: 679 Spiele · eingetroffen 54.3 % · Markt erwartete 53.8 % · Ertrag -5.1 %
- bei einem Team fehlt 1+ Angriffs-Stammspieler neu → Unter 2,5: 487 Spiele · eingetroffen 46.6 % · Markt erwartete 47.1 % · Ertrag -7.9 %

---

# Teil E · Ausgabe von `b_fein.py`

## Feinsuche: das Nicht-Standardmäßige an alten Spielen
- 15467 Ligaspiele mit Quoten (zwölf Ligen, 2022/23 bis 28.11.2026), beide Teams mit mindestens 6 Saisonspielen.
- Zwei getrennte Zeiträume: I = 2022/23–2024/25, II = 2025/26–2026/27. Zahlen in Klammern = Stärke des Zusammenhangs
  (ab etwa 2 klar über der Zufallsschwankung; das Vorzeichen zeigt die Richtung).

### 1 · Warum ergibt die Paarung viele oder wenige Tore? (alle Signale)

**Ziel: Über 2,5** – je Signal: allein (I / II) · neben der Quote (I / II)
- ★ Ballbesitz beider Teams zusammen (zwei Ballbesitz-Teams?): allein +11.4 / +6.8 · neben der Quote +3.9 / +2.4
- Tore über xG (beide Teams, Saison) – „zu viele Tore für die Chancen“: allein +7.7 / +3.1 · neben der Quote -1.8 / -1.6
- Anteil über 2,5 (beide Teams): allein +10.9 / +4.7 · neben der Quote -1.3 / -2.0
- Anteil zu null (beide Teams): allein +0.0 / +1.7 · neben der Quote +1.1 / +2.2
- Tore beider Teams (für + gegen), Saison: allein +12.4 / +5.6 · neben der Quote -1.1 / -2.0
- Angriff trifft auf Abwehr: Heim-xG + Gast-xG-gegen: allein +9.0 / +6.3 · neben der Quote +1.8 / +0.9
- Chancenqualität: xG je Schuss (beide Teams): allein +4.3 / +1.0 · neben der Quote +1.2 / +0.9
- Ungleichheit: Abstand im Ballbesitz: allein +7.5 / +3.6 · neben der Quote +1.2 / +0.8
- wer zuerst trifft, gewinnt? Anteil „traf zuerst“ (beide Teams): allein +5.3 / +4.1 · neben der Quote +0.8 / +1.5
- Tore über xG, letzte 6: allein +6.3 / +0.8 · neben der Quote -0.6 / -2.3
- Schiedsrichter: Tore je Spiel bisher: allein +6.1 / +5.0 · neben der Quote +0.6 / +2.4
- Anteil Remis (beide Teams): allein -3.8 / -0.7 · neben der Quote +0.6 / +1.2
- Anteil über 3,5 (beide Teams): allein +11.4 / +5.4 · neben der Quote -0.5 / -0.9
- Anteil Spiele „beide treffen“ (beide Teams): allein +7.0 / +2.2 · neben der Quote -0.4 / -1.6
- Saisonphase: verbleibende Spiele: allein -3.0 / -1.1 · neben der Quote -1.3 / -0.3
- Angriff trifft auf Abwehr: Gast-xG + Heim-xG-gegen: allein +2.3 / +0.7 · neben der Quote -0.3 / -1.8
- späte Tore (ab 76.) in Spielen beider Teams: allein +7.4 / +3.5 · neben der Quote -0.2 / -1.2
- Anteil 0:0 (beide Teams): allein -5.9 / -1.3 · neben der Quote +0.2 / +1.4
- Platzverweise beider Teams: allein -1.0 / -0.6 · neben der Quote +0.4 / +0.2
- Ungleichheit: Abstand der Punkte je Spiel: allein +6.7 / +3.6 · neben der Quote -1.3 / -0.1
- xG beider Teams (für + gegen), Saison: allein +9.2 / +6.5 · neben der Quote +1.2 / -1.1
- xG beider Teams, letzte 6: allein +8.1 / +6.4 · neben der Quote +0.9 / -0.2
- Schüsse beider Teams (für + gegen): allein +4.0 / +5.7 · neben der Quote +0.2 / -1.0
- Schüsse aufs Tor beider Teams (für + gegen): allein +13.5 / +6.7 · neben der Quote +1.6 / -0.5
- Ecken beider Teams (für + gegen): allein +5.6 / +3.2 · neben der Quote +1.9 / -0.4
- Fouls beider Teams: allein -7.2 / -1.8 · neben der Quote -1.9 / +1.6
- Gelbe Karten beider Teams: allein -4.4 / -1.7 · neben der Quote -0.2 / +0.3
- gefährliche Angriffe beider Teams (für + gegen): allein +8.1 / +2.6 · neben der Quote +2.7 / -1.0
- Tore der ersten Halbzeit in Spielen beider Teams: allein +9.0 / +6.1 · neben der Quote -1.7 / +0.4
- die schwächere der beiden Tor-Erwartungen (wer trifft eher nicht?): allein +1.5 / +2.2 · neben der Quote +1.0 / -0.4
- Anteil ohne eigenes Tor (beide Teams): allein -9.7 / -4.3 · neben der Quote -0.7 / +0.1
- Schiedsrichter: Gelbe Karten je Spiel bisher: allein -3.4 / -0.0 · neben der Quote -0.5 / +1.3
- Direktvergleich: Tore je Spiel in früheren Duellen: allein +7.5 / +3.2 · neben der Quote +1.5 / -0.2

**Ziel: Beide treffen – Ja** – je Signal: allein (I / II) · neben der Quote (I / II)
- Ballbesitz beider Teams zusammen (zwei Ballbesitz-Teams?): allein +3.7 / +4.6 · neben der Quote +1.6 / +2.6
- Saisonphase: verbleibende Spiele: allein -1.9 / -1.6 · neben der Quote -1.4 / -1.3
- Chancenqualität: xG je Schuss (beide Teams): allein +2.6 / +0.7 · neben der Quote +1.2 / +1.4
- gefährliche Angriffe beider Teams (für + gegen): allein +4.1 / +3.8 · neben der Quote +1.4 / +1.2
- Ungleichheit: Abstand der Punkte je Spiel: allein -3.2 / -2.4 · neben der Quote -1.0 / -1.4
- Anteil über 3,5 (beide Teams): allein +6.6 / +4.8 · neben der Quote +0.7 / +0.7
- Schüsse beider Teams (für + gegen): allein +1.4 / +4.1 · neben der Quote -0.7 / -1.1
- wer zuerst trifft, gewinnt? Anteil „traf zuerst“ (beide Teams): allein +1.3 / +2.5 · neben der Quote +0.7 / +1.5
- Schiedsrichter: Tore je Spiel bisher: allein +3.9 / +3.9 · neben der Quote +0.7 / +1.3
- Tore über xG, letzte 6: allein +2.8 / +1.3 · neben der Quote -0.8 / -0.6
- Schiedsrichter: Gelbe Karten je Spiel bisher: allein -1.3 / -0.9 · neben der Quote +0.9 / +0.5
- Tore über xG (beide Teams, Saison) – „zu viele Tore für die Chancen“: allein +5.1 / +3.3 · neben der Quote +0.6 / +0.4
- Angriff trifft auf Abwehr: Gast-xG + Heim-xG-gegen: allein +3.3 / +3.7 · neben der Quote -1.6 / -0.3
- xG beider Teams, letzte 6: allein +4.9 / +5.0 · neben der Quote +1.1 / +0.3
- Ecken beider Teams (für + gegen): allein +2.2 / +2.9 · neben der Quote -0.4 / -0.3
- Anteil ohne eigenes Tor (beide Teams): allein -4.3 / -4.8 · neben der Quote -0.3 / -2.2
- Anteil über 2,5 (beide Teams): allein +6.2 / +4.9 · neben der Quote +0.2 / +0.7
- Tore beider Teams (für + gegen), Saison: allein +7.3 / +5.0 · neben der Quote +0.8 / +0.2
- die schwächere der beiden Tor-Erwartungen (wer trifft eher nicht?): allein +5.7 / +5.2 · neben der Quote +0.5 / +0.2
- Schüsse aufs Tor beider Teams (für + gegen): allein +8.1 / +4.9 · neben der Quote +1.8 / +0.2
- Angriff trifft auf Abwehr: Heim-xG + Gast-xG-gegen: allein +2.3 / +1.9 · neben der Quote +1.8 / +0.0
- xG beider Teams (für + gegen), Saison: allein +4.5 / +5.1 · neben der Quote +0.3 / -0.3
- Fouls beider Teams: allein -2.6 / -3.6 · neben der Quote +0.5 / -1.1
- Gelbe Karten beider Teams: allein -0.4 / -1.6 · neben der Quote +1.0 / -0.6
- Platzverweise beider Teams: allein +0.0 / -0.7 · neben der Quote +0.8 / -0.1
- späte Tore (ab 76.) in Spielen beider Teams: allein +3.8 / +3.0 · neben der Quote +0.5 / -0.3
- Tore der ersten Halbzeit in Spielen beider Teams: allein +5.3 / +4.2 · neben der Quote -0.2 / +0.3
- Anteil Spiele „beide treffen“ (beide Teams): allein +6.3 / +3.5 · neben der Quote +0.9 / -0.1
- Anteil 0:0 (beide Teams): allein -2.5 / -2.2 · neben der Quote +0.3 / -0.3
- Anteil zu null (beide Teams): allein -3.2 / +0.4 · neben der Quote -0.5 / +2.1
- Anteil Remis (beide Teams): allein -0.5 / -1.6 · neben der Quote +0.5 / -0.7
- Ungleichheit: Abstand im Ballbesitz: allein -1.3 / -1.6 · neben der Quote +0.7 / -0.7
- Direktvergleich: Tore je Spiel in früheren Duellen: allein +3.2 / +1.0 · neben der Quote +0.9 / -0.7

### 2 · Wer gewinnt? (alle Signale; positiv = spricht für das Heimteam)

**Ziel: Heimsieg** – je Signal: allein (I / II) · neben der Quote (I / II)
- Schüsse aufs Tor (für − gegen): allein +32.7 / +19.8 · neben der Quote +5.0 / +1.3
- trifft zuerst (Anteil): allein +27.0 / +16.1 · neben der Quote +3.7 / +1.2
- erste Halbzeit: Tore für − gegen: allein +27.8 / +17.6 · neben der Quote +1.2 / +2.0
- Tordifferenz, Saison: allein +31.8 / +19.2 · neben der Quote +1.9 / +1.0
- xG-Differenz, Saison: allein +32.7 / +19.7 · neben der Quote +4.8 / +0.7
- Schüsse (für − gegen): allein +31.5 / +18.9 · neben der Quote +4.2 / +0.4
- Torwart-/Abwehrglück: xG-gegen minus Gegentore, Saison: allein +13.8 / +7.3 · neben der Quote +0.3 / +1.0
- gefährliche Angriffe (für − gegen): allein +29.9 / +17.6 · neben der Quote +3.3 / +0.3
- Chancenverwertung: Tore je Schuss aufs Tor: allein +11.8 / +6.8 · neben der Quote -2.3 / -0.2
- Abschlussglück: Tore minus xG, Saison: allein +19.6 / +9.4 · neben der Quote -1.3 / -0.2
- Pech: Punkte nach xG minus echte Punkte, letzte 6: allein -12.9 / -6.6 · neben der Quote +0.2 / +1.4
- Direktvergleich: Tordifferenz im letzten Duell: allein +15.9 / +9.1 · neben der Quote -0.2 / -0.2
- Punkte gegen die Markt-Erwartung, Saison: allein +12.6 / +6.1 · neben der Quote +0.2 / +0.2
- Pech: Punkte nach xG minus echte Punkte, Saison: allein -20.0 / -10.7 · neben der Quote +0.7 / +0.1
- Punkte je Spiel, Saison: allein +31.1 / +18.3 · neben der Quote +1.6 / +0.1
- Punkte gegen die Markt-Erwartung, letzte 6: allein +6.5 / +2.9 · neben der Quote +1.0 / -1.2
- Ecken (für − gegen): allein +28.8 / +15.6 · neben der Quote +2.8 / -0.9
- Ballbesitz: allein +28.6 / +16.3 · neben der Quote +2.7 / -0.3
- Fouls: allein -9.8 / -5.0 · neben der Quote -0.6 / +0.0
- Gelbe Karten: allein -12.6 / -4.5 · neben der Quote -1.7 / +0.2
- späte Tore (ab 76.): für − gegen: allein +23.1 / +11.0 · neben der Quote +0.3 / -1.6
- dreht Rückstände (Punkte je Spiel nach 0:1): allein +19.4 / +10.8 · neben der Quote -0.2 / +0.5

**Ziel: Auswärtssieg** – je Signal: allein (I / II) · neben der Quote (I / II)
- späte Tore (ab 76.): für − gegen: allein -21.6 / -10.6 · neben der Quote +1.1 / +1.7
- erste Halbzeit: Tore für − gegen: allein -28.1 / -16.3 · neben der Quote -2.9 / -0.5
- Fouls: allein +8.6 / +4.4 · neben der Quote -0.5 / -0.4
- Pech: Punkte nach xG minus echte Punkte, Saison: allein +19.7 / +10.1 · neben der Quote -0.3 / -0.5
- dreht Rückstände (Punkte je Spiel nach 0:1): allein -19.9 / -10.1 · neben der Quote -1.1 / -0.3
- trifft zuerst (Anteil): allein -25.5 / -15.0 · neben der Quote -2.2 / -0.3
- Torwart-/Abwehrglück: xG-gegen minus Gegentore, Saison: allein -12.4 / -6.2 · neben der Quote +0.7 / +0.1
- Chancenverwertung: Tore je Schuss aufs Tor: allein -12.7 / -6.7 · neben der Quote +0.8 / +0.1
- Ballbesitz: allein -27.2 / -16.0 · neben der Quote -1.1 / -0.1
- Abschlussglück: Tore minus xG, Saison: allein -20.1 / -9.4 · neben der Quote -0.1 / -0.2
- Punkte gegen die Markt-Erwartung, letzte 6: allein -5.1 / -3.6 · neben der Quote +0.0 / +0.3
- xG-Differenz, Saison: allein -31.9 / -18.6 · neben der Quote -4.0 / +0.4
- Tordifferenz, Saison: allein -31.1 / -18.2 · neben der Quote -1.7 / +0.2
- Punkte je Spiel, Saison: allein -30.4 / -17.2 · neben der Quote -1.7 / +0.9
- Pech: Punkte nach xG minus echte Punkte, letzte 6: allein +12.0 / +7.8 · neben der Quote -0.6 / +0.2
- Punkte gegen die Markt-Erwartung, Saison: allein -12.1 / -4.8 · neben der Quote -0.1 / +1.0
- Schüsse aufs Tor (für − gegen): allein -31.7 / -18.6 · neben der Quote -3.8 / +0.1
- Schüsse (für − gegen): allein -30.7 / -17.8 · neben der Quote -3.6 / +0.6
- Ecken (für − gegen): allein -28.1 / -15.1 · neben der Quote -2.5 / +0.9
- gefährliche Angriffe (für − gegen): allein -29.1 / -16.8 · neben der Quote -2.7 / +0.1
- Gelbe Karten: allein +12.5 / +3.4 · neben der Quote +1.7 / -1.3
- Direktvergleich: Tordifferenz im letzten Duell: allein -15.8 / -8.2 · neben der Quote -0.2 / +1.2

### 3 · Funde: Signale, die NEBEN der Quote auf beiden Zeiträumen halten (★)
- Über 2,5 ← Ballbesitz beider Teams zusammen (zwei Ballbesitz-Teams?): neben der Quote +3.9 / +2.4

### 4 · Ansporn: Was steht auf dem Spiel? (letzte 8 Spieltage; eingetroffen / Markt erwartete / Ertrag (Fälle), Zeitraum I | II)
★ = weicht auf beiden Zeiträumen in dieselbe Richtung vom Markt ab.
- Sieg des Teams im Abstiegskampf (höchstens 3 Punkte über dem Strich): 29.6 % / 29.3 % / -6.0 % (1508) | 31.2 % / 31.2 % / -12.8 % (532)
- … gegen ein Team, für das es rechnerisch um nichts mehr geht: 34.4 % / 35.7 % / -10.1 % (122) | 42.6 % / 35.2 % / +21.0 % (47)
- … daheim gegen ein solches Team: 39.7 % / 43.1 % / -17.8 % (58) | zu wenige (22)
- Sieg des Teams, für das es um nichts mehr geht (rechnerisch gerettet, Platz 6 außer Reichweite): 31.0 % / 32.1 % / -9.5 % (596) | 33.7 % / 31.7 % / +3.8 % (184)
- Sieg GEGEN ein Team, für das es um nichts mehr geht: 43.6 % / 43.5 % / -4.9 % (596) | 44.6 % / 44.0 % / -1.9 % (184)
- Sieg des rechnerisch schon abgestiegenen Teams: 18.9 % / 20.0 % / -13.5 % (180) | 20.6 % / 21.0 % / -17.8 % (68)
- Sieg gegen ein schon abgestiegenes Team: 61.7 % / 59.6 % / +1.1 % (180) | 48.5 % / 58.4 % / -22.6 % (68)
- Sieg des Teams im Titelrennen (Platz 1–2, höchstens 3 Punkte Abstand): 66.7 % / 63.5 % / +4.3 % (291) | 71.6 % / 61.7 % / +15.1 % (81)
- Sieg des schon feststehenden Meisters: 54.2 % / 63.3 % / -14.7 % (59) | zu wenige (25)
- Kellerduell: beide im Abstiegskampf – Heimsieg: 35.1 % / 43.5 % / -24.7 % (211) | 44.7 % / 43.4 % / -5.0 % (85)
- Kellerduell: beide im Abstiegskampf – Unter 2,5: 55.9 % / 51.5 % / +2.4 % (211) | 54.1 % / 50.5 % / +1.5 % (85)
- für beide geht es um nichts mehr – Über 2,5: 56.8 % / 53.4 % / +1.2 % (95) | zu wenige (28)
- für mindestens ein Team geht es um nichts mehr – Über 2,5: 58.5 % / 55.4 % / +0.4 % (501) | 57.1 % / 56.7 % / -6.0 % (156)
- ein Team schon abgestiegen – Über 2,5: 64.4 % / 59.6 % / +2.9 % (174) | 50.0 % / 58.8 % / -18.9 % (66)
- ein Team im Abstiegskampf – Beide treffen – Nein: 46.9 % / 47.4 % / -7.9 % (1297) | 48.1 % / 44.9 % / -1.8 % (447)
- letzter Spieltag – Über 2,5: 64.1 % / 58.6 % / +4.3 % (345) | 60.8 % / 60.3 % / -6.6 % (102)
- letzte 3 Spieltage – Über 2,5: 61.6 % / 56.1 % / +4.1 % (1056) | 57.4 % / 58.1 % / -6.8 % (338)
- erste Saisonhälfte, Spieltage 7–10 – Über 2,5: 53.5 % / 53.7 % / -6.2 % (1673) | 55.3 % / 55.5 % / -4.3 % (1116)

### 5 · Was im letzten Spiel geschah (Zeitraum I | II)
- Sieg des Teams, das zuletzt durch ein spätes Gegentor (ab 85.) Punkte verlor: 37.9 % / 36.5 % / -3.4 % (1584) | 40.4 % / 37.4 % / +2.6 % (678)
- Sieg des Teams, das zuletzt durch ein spätes Tor Punkte gewann: 39.5 % / 38.3 % / -3.4 % (1588) | 41.1 % / 39.1 % / -3.3 % (676)
- Sieg des Teams, das zuletzt einen Platzverweis hatte: 36.5 % / 37.1 % / -10.1 % (1949) | 40.4 % / 36.7 % / -0.3 % (712)
- Sieg des Teams, das zuletzt klar besser war (xG +1,0) und trotzdem verlor: 41.4 % / 40.2 % / -6.5 % (348) | 42.9 % / 40.9 % / -3.5 % (205)
- Sieg GEGEN das Team, das zuletzt klar schlechter war (xG −1,0) und trotzdem gewann: 39.6 % / 39.6 % / -11.4 % (346) | 35.3 % / 39.7 % / -17.0 % (204)
- Sieg des Teams, das zuletzt 3+ Tore schoss: 43.7 % / 43.1 % / -6.3 % (3702) | 41.4 % / 42.9 % / -11.2 % (1504)
- Sieg des Teams, das zuletzt 3+ Tore kassierte: 34.9 % / 35.7 % / -9.4 % (3681) | 34.4 % / 35.7 % / -14.1 % (1504)
- Über 2,5, wenn ein Team zuletzt 0:0 spielte: 52.5 % / 51.5 % / -4.6 % (1338) | 53.9 % / 51.5 % / +0.1 % (540)
- Über 2,5, wenn beide Teams zuletzt 3+ Tore kassierten: 52.2 % / 53.3 % / -7.4 % (324) | 53.6 % / 54.2 % / -7.6 % (140)
- Beide treffen – Ja, wenn beide Teams zuletzt 3+ Tore schossen: 55.4 % / 55.8 % / -6.9 % (307) | 57.9 % / 58.3 % / -6.1 % (133)

### 6 · Glück und Pech gegenüber den Chancen (xG) – Zeitraum I | II
- Sieg des Teams mit viel Pech (nach xG mindestens 5 Punkte mehr verdient): 29.8 % / 30.1 % / -9.9 % (5052) | 30.6 % / 31.3 % / -14.4 % (1833)
- Sieg des Teams mit viel Glück (mindestens 5 Punkte mehr als verdient): 50.0 % / 49.4 % / -4.9 % (4736) | 47.8 % / 48.1 % / -5.8 % (1588)
- Pech-Team gegen Glück-Team (+4 / −4): 23.8 % / 22.2 % / -6.3 % (1687) | 22.6 % / 24.2 % / -20.1 % (553)
- Unter 2,5, wenn beide Teams deutlich mehr Tore als Chancen hatten (je +0,5 je Spiel): 39.4 % / 38.6 % / -8.0 % (753) | 42.6 % / 32.3 % / +8.9 % (54)
- Über 2,5, wenn beide Teams deutlich weniger Tore als Chancen hatten (je −0,5): 46.8 % / 45.9 % / -5.3 % (139) | 53.2 % / 48.6 % / +5.2 % (141)
- Beide treffen – Ja, wenn beide Teams viele Chancen zulassen (xG-gegen je 1,6+): 53.7 % / 56.3 % / -9.2 % (287) | 56.0 % / 59.4 % / -10.8 % (341)
- Beide treffen – Nein, wenn ein Team kaum Chancen hat (xG unter 0,9): 51.0 % / 51.1 % / -6.7 % (357) | zu wenige (24)

### 7 · Anstoß, Schiedsrichter, Direktvergleich (Zeitraum I | II)
- Über 2,5 am Freitag oder Montag: 51.4 % / 51.7 % / -7.3 % (1517) | 55.0 % / 52.1 % / +1.4 % (604)
- Über 2,5 unter der Woche (Dienstag bis Donnerstag): 51.5 % / 51.6 % / -6.5 % (1545) | 49.9 % / 51.7 % / -8.0 % (527)
- Über 2,5 bei frühem Anstoß (vor 13 Uhr Weltzeit): 55.0 % / 54.7 % / -5.4 % (1405) | 53.9 % / 54.8 % / -6.0 % (623)
- Über 2,5 bei spätem Anstoß (ab 19 Uhr Weltzeit): 50.4 % / 52.3 % / -9.9 % (2399) | 52.0 % / 53.0 % / -6.2 % (1057)
- Über 2,5 im August/September: 50.6 % / 52.0 % / -8.1 % (401) | 51.5 % / 52.8 % / -6.1 % (169)
- Über 2,5 im Dezember/Januar: 52.7 % / 52.5 % / -5.8 % (2519) | 52.0 % / 51.0 % / -2.0 % (952)
- Über 2,5 bei Schiedsrichter mit 3,2+ Toren je Spiel: 56.4 % / 57.0 % / -6.3 % (1059) | 62.3 % / 59.0 % / -0.2 % (302)
- Unter 2,5 bei Schiedsrichter mit höchstens 2,4 Toren je Spiel: 51.5 % / 50.5 % / -4.9 % (1616) | 54.3 % / 50.7 % / +3.7 % (376)
- Über 2,5, wenn frühere Duelle im Schnitt 3,5+ Tore hatten: 58.7 % / 57.4 % / -3.4 % (1788) | 59.7 % / 59.0 % / -3.6 % (683)
- Unter 2,5, wenn frühere Duelle im Schnitt höchstens 1,5 Tore hatten: 52.6 % / 51.3 % / -3.7 % (815) | 49.5 % / 52.1 % / -8.5 % (200)
- Sieg des Teams, das das letzte Duell mit 2+ Toren Unterschied verlor („Revanche“): 28.0 % / 28.4 % / -10.8 % (3620) | 28.5 % / 29.4 % / -16.2 % (1385)

### 8 · Der Fund genauer: Ballbesitz-Duell und Über 2,5 (eingetroffen / Markt erwartete / Ertrag (Fälle; Abweichung vom Markt))
- „Ballbesitz-Duell“ = Summe der Saison-Ballbesitzwerte beider Teams in den obersten 10 % (ab 112 %, Schwelle aus Zeitraum I)
  - 2022/23: 62.5 % / 58.0 % / +3.1 % (355; +1.8)
  - 2023/24: 63.7 % / 59.4 % / +1.5 % (375; +1.7)
  - 2024/25: 61.1 % / 59.9 % / -4.6 % (375; +0.5)
  - 2025/26: 67.3 % / 59.9 % / +9.4 % (339; +2.8)
  - 2026/27: 56.5 % / 67.7 % / -18.7 % (85; -2.3)
  - Bundesliga: 77.8 % / 70.9 % / +6.7 % (126; +1.7)
  - 2. Bundesliga: 64.6 % / 60.6 % / +2.2 % (48; +0.6)
  - Premier League: 67.5 % / 61.7 % / +5.4 % (169; +1.6)
  - Championship: 57.9 % / 52.5 % / +4.6 % (171; +1.4)
  - League One: 54.7 % / 54.0 % / -3.5 % (148; +0.2)
  - La Liga: 61.5 % / 62.6 % / -7.2 % (148; -0.3)
  - Serie A: 47.5 % / 49.1 % / -6.8 % (120; -0.4)
  - Ligue 1: 60.9 % / 62.5 % / -7.3 % (128; -0.4)
  - Eredivisie: 71.4 % / 66.6 % / +2.9 % (119; +1.1)
  - Liga Portugal: 62.4 % / 55.3 % / +8.0 % (125; +1.6)
  - Süper Lig: 58.8 % / 61.1 % / -8.5 % (68; -0.4)
  - Schottland Premiership: 71.7 % / 63.0 % / +9.1 % (159; +2.3)
- beide Teams je mindestens 52 % Ballbesitz: I 57.4 % / 55.6 % / -2.8 % (1403; +1.4) | II 62.5 % / 58.5 % / +3.4 % (550; +2.0)
- beide je mindestens 54 %: I 58.9 % / 56.9 % / -2.6 % (669; +1.1) | II 62.3 % / 58.8 % / +3.8 % (292; +1.3)
- Einbahnstraße: ein Team ab 58 %, das andere höchstens 45 %: I 58.4 % / 59.7 % / -7.5 % (683; -0.7) | II 58.4 % / 59.4 % / -6.3 % (226; -0.3)
- Sauberer Test: „Quote + Ballbesitz“ nur auf Zeitraum I eingestellt, dann als Spielregel „Über 2,5, wenn mindestens 2 % Vorteil“:
  - Zeitraum I (eingestellt): +2.8 % je Einsatz (287 Wetten, Treffer 62 %; ±9.8)
  - Zeitraum II (ungesehen): +6.6 % je Einsatz (165 Wetten, Treffer 62 %; ±13.6)

# Teil F · Team-Seiten: mehr oder aktuellere Infos je Team? (Probe vom 29.11.2026, 00:16–00:25 Uhr)

Auftrag des Nutzers (28.11.2026): „Finde heraus ob du auf Team Seiten je Team mehr Infos oder aktuelle Infos je Team erhältst.“
Probe von Hand (ein Abruf je Seite, gleiche Kennung wie `teamnews2.py`, nichts umgangen); **nichts am System geändert**.

## Kurz
- **Ja – aber nicht bei Sports Mole selbst und nicht einheitlich bei den Vereinen.** Den größten Zugewinn bringen die
  **Teamseiten der Quellen, die das System schon nutzt** (LigaInsider, FútbolFantasy, Fantacalcio): Sie führen mehr als die
  Listen, die `teamnews2.py` heute liest, und tragen einen Zeitstempel.
- Ob das die Trefferquote hebt, ist **nicht belegt** (Team-Seiten haben kein Archiv, an alten Spielen nicht prüfbar).

## Was jede Seitenart liefert
- **Sports Mole, Teamseite** (`/football/<team>/` mit News, Squad, Injury News): nichts Neues gegenüber der Vorschau. „Injury
  News“ Köln: jüngster Eintrag 7 Tage alt und über Bayern; „News“: fast nur Transfergerüchte; „Squad“ nennt als Trainer Lukas
  Kwasniok, die Vorschau und der Verein René Wagner – die Seite ist veraltet.
- **LigaInsider, Teamseite** (`/<verein>/<nr>/`, dazu `/verein/news/`): voraussichtliche Aufstellung mit „Letzte Aktualisierung“
  (Dortmund: 27.11.2026 15:49), Tabelle „Gegen <Gegner> fehlen“ (Spieler, Grund, fehlt seit), „Aktuelle Themen des Vereins“,
  Meldungen je Spieler mit Alter („Schwäbe-Einsatz gegen Elversberg weiterhin fraglich – vor 3 Tagen“, „Lochoshvili fällt gegen
  Elversberg aus – vor 2 Tagen“, „Ache noch keine Option für die Startelf“), Spielplan mit Pokal.
- **FútbolFantasy, Teamseite** (`/laliga/equipos/<team>`): „Sancionados“ (Barcelona: Fermín López, Rot, 1/2) – **die Sperren, die
  `teamnews2.py` bisher nicht lesen kann**; „Estado físico de la plantilla“ (seit wann, Stufe der Rückkehr, „Baja confirmada
  para la jornada 14“); Ereignis-Protokoll mit Uhrzeit („28/11 18:20 Convocatoria disponible“, „18:22 Rodri recuperado“,
  „15:04 Abdelkarim pasa de duda a baja“); Meldungen bis 23:42 Uhr am Vorabend.
- **Fantacalcio, wahrscheinliche Aufstellungen** (`/probabili-formazioni-serie-a`): je Spiel Startelf mit Einsatzchance je
  Spieler, Bank, „Ballottaggi“, „Squalificati“, „Diffidati“, „Infortunati“ mit Grund und Rückkehr, „In dubbio“, Stand je Spiel
  (Torino–Lazio: 28.11.2026 17:17, Anstoß 18:00).
- **Offizielle Vereinsseiten** (23 Vereine probiert): brauchbar mit lesbarem Text u. a. fc.de (Personal-Update 24.11.,
  Pressekonferenz 26.11. mit Wortlaut des Trainers, Startelf), elchecf.es (Trainer-Vorschau, „Parte médico“), realmadrid.com
  (Convocatoria, Partes médicos), sslazio.it (Convocati), juventus.com (Bollettino medico), inter.it, liverpoolfc.com („team
  news“ mit Trainerzitaten), mancity.com (Pressekonferenz), malagacf.com, sv07elversberg.de, bvb.de. Nur leere Hülle:
  eintracht.de, rbleipzig.com, chelseafc.com; vfb.de nur Navigation. Gesperrt (403): atleticodemadrid.com, athletic-club.eus,
  manutd.com, ein Einzelartikel bei elchecf.es; fcbayern.com Zeitüberschreitung. Jede Seite ist anders aufgebaut – kein
  einheitliches Werkzeug möglich; Sperren-Übersichten fehlen dort; Vereine schreiben, was sie schreiben wollen.
- **Liga-Seiten** (bundesliga.com, premierleague.com, laliga.com, legaseriea.it): Tabelle, Spielplan, Videos – keine Teamnews.

## Gegenprobe am 28.11. (Schritt 2)
- Köln, Marvin Schwäbe (Tor, Kapitän): in der Tagesliste „fraglich – nur Sports Mole, nicht bestätigt“. Die LigaInsider-
  **Teamseite** und fc.de (Pressekonferenz 26.11.: „müssen wir abwarten … wissen dann Samstag Bescheid“) führten ihn; nur die
  LigaInsider-**Liste** nicht. Er spielte.
- Köln, Alessio Castro-Montes: „nur LigaInsider“; fc.de meldete die Wadenverletzung am 24.11.
- Köln, Luka Lochoshvili: LigaInsider-Meldung „fällt aus“ (2 Tage vor dem Spiel) – er saß laut LigaInsider auf der Bank. Auch
  diese Seiten irren.
- Elche, Thomas Lemar: „nur FútbolFantasy“; elchecf.es führt „Parte médico | Thomas Lemar“ (Artikel selbst gesperrt).
- Köln, Spiele danach: Tagesliste nennt 05.12. Augsburg; LigaInsider und fc.de zeigen davor das Pokal-Achtelfinale am 01.12.
  (in den FootyStats-Ligadaten nicht enthalten).

## Vorschlag (nicht umgesetzt – nur auf ausdrücklichen Wunsch)
- `teamnews2.py` liest zusätzlich die Teamseiten derselben Länderquellen (Sperren Spanien, „Gegen X fehlen“ und Meldungen
  Deutschland, wahrscheinliche Aufstellung/„In dubbio“ Italien) und gibt den Stand (Datum, Uhrzeit) aus.
- Offizielle Vereinsseite nur als dritte Stimme von Hand, wenn Sports Mole und Länderquelle sich widersprechen.
- Passt zu Weg B (Teamnews als Einwand): ein „letzter Blick“ kurz vor dem Senden; und die einzige Teamnews-Angabe, die an alten
  Spielen etwas zeigte (3+ neue Ausfälle bei Stammspielern, Teil D), wird damit vor dem Anstoß zählbar.

# Teil G · Limit, Nutzen der Vorschau, „nur FootyStats?“, weitere Bausteine (29.11.2026, Fragen des Nutzers)

**Nichts am System geändert** – nur Messung und Vorschläge; der Nutzer entscheidet.

## Wohin das Limit geht (gemessen am 28./29.11.)
- Je Bearbeiter: Endstand 177.000–213.000 Token Kontext, 22–31 Werkzeugaufrufe, 8–11 Minuten (6 Läufe).
- Ein Bearbeiter liest vor dem ersten Schritt rund 134.000 Zeichen Regeln (Regeldatei 88.000, Kurz-Fehlerprotokoll 12.000, Vorlage
  9.000, Musterfälle 15.000, Auftrag 10.000) und dazu einen alten Abschnitt (rund 40.000).
- Ein fertiger Abschnitt je Spiel hat 34.000–47.000 Zeichen; die Tagesliste vom 28.11. (10 Spiele) 415.000 Zeichen. Davon sind je
  Spiel rund 25.000 Zeichen Werkzeug-Ausgaben, die „wörtlich übernommen“, also abgeschrieben werden (`datenblatt.py` 15.000,
  `teamnews2.py` 10.000) – Claude (Stufe 1) und der Prüfer lesen alles noch einmal.
- Von 10 Analysen am 28.11. wurde 1 gespielt („Spielen: ja“), 9 waren nur Beobachtung.

## Nutzen der Sports-Mole-Vorschau – was sich belegen lässt
- An denselben 100 Spielen: Tipps des Systems 55 Treffer (Markt erwartete 59,0; −10,6 % je Einsatz). Der Markt, den die Quote aus
  FootyStats selbst am wahrscheinlichsten nannte – ohne jede Analyse: 62 Treffer (erwartet 66,4; −9,2 %). Kein Vorteil der Analyse
  mit Vorschau gegenüber der reinen Zahl, bei ±15 bis ±17 Punkten Schwankung.
- Einziger Hinweis für die Vorschau-Seite: „beide einig“ (brauchte bis 1.5 einen eigenen Teamnews-/Lage-Grund) 20 von 31 (erwartet
  18,2), „geteilt“ 34 von 67 (erwartet 39,6) – nicht gesichert (±30).
- Die Bausteine der Vorschau einzeln an rund 15.000 Spielen (Teile C–E): Lage, Serien, Dringlichkeit, Trainer, Belastung – nichts
  über die Saisonzahlen hinaus; einzelne neue Ausfälle – nichts; drei oder mehr neue Ausfälle – deutlich (35,5 % statt 41,4 %).
- Sports Mole „We say“ in den alten Listen: 4 von 11 (Sieger/Remis).
- Kosten der Vorschau: Fehlerarten F (Status falsch gelesen), G (Fehler der Quelle übernommen), E (Vermutung) – 10 der 25 im
  Fehlerprotokoll benannten Fehlerart-Nennungen; dazu der Lese- und Schreibaufwand.
- Andere Vorschau-Seiten: kein Archiv, nicht prüfbar; sie schöpfen aus denselben öffentlichen Angaben.

## Erreichbarkeit weiterer Datenquellen (ein Abruf je Seite, nichts umgangen)
- Erreichbar: football-data.co.uk (kostenlose CSV je Liga mit Eröffnungs- und Schlussquoten mehrerer Anbieter, xG, Schüssen),
  OpenLigaDB (Bundesliga-Spielplan und Ergebnisse), Open-Meteo (Wetter), The Odds API und Sportmonks (Startseiten; Daten nur mit
  Schlüssel).
- Nicht erreichbar: FBref, Sofascore, WhoScored, Opta Analyst, API-Football-Dokumentation (403), ClubElo (503), FotMob (404).
- Verzeichnis der Claude-Konnektoren durchsucht (Fußball, Sportdaten, Quoten): kein passender Konnektor gefunden (die Suche deckt
  nur einen Teil ab).

## Nachtrag: Sparplan 2 gebaut und nachgemessen (29.11.2026)
- Gebaut (Wunsch des Nutzers nach Prüfung gegen den Ablauf): Anlage statt Abschreiben, Kurzregeln (`REGELN-KURZ.md`), Sammelaufruf
  (`werkzeuge/paket.py`), dazu `werkzeuge/regelcheck.py`.
- Ein Probelauf (Freiburg – Leipzig): 153.485 Token statt 177.000–213.000; Abschnitt 24.955 statt 34.000–47.000 Zeichen;
  Werkzeugaufrufe und Dauer etwa gleich. Die Schätzung „etwa doppelt so viele Spiele“ ist nicht bestätigt.

