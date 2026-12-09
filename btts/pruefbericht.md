# Prüfbericht BTTS-Check – Stand 09.12.2026

Was geprüft wurde, wie, und was dabei herauskam. Wiederholbar mit den Befehlen in `BTTS.md`.

## 1. Programm rechnet richtig

| Prüfung | Ergebnis |
|---|---|
| `selbsttest.py`: Schwellen an ihren Grenzen, Beispiele des Buchs, Zählen, Fenster, Heim/Auswärts, Playoffs, Bilanz | 97 Prüfungen, kein Fehler |
| Gegenprobe: 29 absichtlich eingebaute Fehler (verstellte Schwellen, „vor dem Anpfiff“ → „bis zum Anpfiff“, Heim und Auswärts vertauscht, Quote gerundet) | alle 29 vom Selbsttest erkannt |
| `selbsttest.py --api`: eigene Zählung gegen die Teamwerte von FootyStats (Spiele, Tore, Gegentore, BTTS, zu null, ohne eigenes Tor, Over 2.5 – gesamt, zu Hause, auswärts) in Bundesliga, Eredivisie, Premier League, Serie A, Ligue 1, Liga MX, MLS | 142 Teams, 2 982 Werte, 0 Abweichungen |
| Lauf an echten, schon gespielten Spielen (05./06.12.2026) | 223 Ligaspiele aus 38 Ligen bewertet, Ergebnisse stehen daneben |
| Lauf für kommende Spiele (11.–13.12.2026) mit Ausfall-Prüfung | 260 Ligaspiele, 10 Tipps; bei 2 Tipps keine Zuordnung zu API-Football, bei 6 meldet API-Football noch keine Ausfälle – dort steht „nicht geklärt“, keine Freigabe |
| Eintragen und Auswerten an einem Probe-Protokoll | Doppeleintrag, Nicht-Tipp und gespieltes Spiel werden abgelehnt; Gewinn/Verlust und ROI von Hand nachgerechnet |

## 2. Rückprüfung: Was hätten die Buchregeln gebracht?

`rueckpruefung.py`, alle Ligen des Abos, Saisons ab 2023: **50 251 beendete Ligaspiele mit Quote aus 45 Ligen**
(537 Playoff-/K.-o.-Spiele und 1 085 Spiele ohne Quote ausgelassen). Je Spiel dieselbe Bewertung wie im
Tagesbetrieb: nur Spiele vor dem Anpfiff, Fenster aus laufender und voriger Saison. Einsatz 1 Einheit auf BTTS
Ja zur Quote aus FootyStats. Die Schwellen wurden dafür nicht verändert.

| Gruppe | Spiele | Trefferquote (95-%-Bereich) | nötig | Ø-Quote | Gewinn/Verlust | ROI (95-%-Unsicherheit) |
|---|---|---|---|---|---|---|
| Alle Spiele – Vergleich | 50 251 | 53.9 % (53.4–54.3) | 57.0 % | 1.78 | −2 704 | −5.4 % (±0.8) |
| Alle Spiele mit Quote 1.60–2.20 – Vergleich | 38 253 | 52.3 % (51.8–52.8) | 55.3 % | 1.82 | −2 033 | −5.3 % (±0.9) |
| ✅ Tipp (kein Warnzeichen) | 570 | 60.0 % (55.9–63.9) | 58.9 % | 1.70 | +10.4 | **+1.8 % (±6.9)** |
| ⚠️ Tipp mit Warnzeichen | 1 990 | 55.9 % (53.7–58.1) | 57.7 % | 1.74 | −58.5 | −2.9 % (±3.8) |
| Tipps zusammen | 2 560 | 56.8 % (54.9–58.7) | 57.9 % | 1.73 | −48.2 | −1.9 % (±3.3) |
| 👀 Nur live (Statistik passt, Quote unter 1.60) – zur Quote vor dem Spiel | 2 652 | 64.9 % (63.1–66.7) | 67.9 % | 1.48 | −111.6 | −4.2 % (±2.7) |
| Statistik passt nicht, Quote im Fenster | 35 693 | 52.0 % (51.5–52.5) | 55.1 % | 1.83 | −1 984 | −5.6 % (±0.9) |

Tipps nach Zahl der Warnzeichen: keins +1.8 % (570) · eins +2.0 % (786) · zwei −2.2 % (708) · drei und mehr
−11.8 % (496).

**Lesart:**

- Die Regeln wirken auf die Trefferquote: In den Tipps ohne Warnzeichen trafen beide Teams in 60.0 % der
  Spiele, in allen Spielen desselben Quotenfensters in 52.3 %.
- Der Buchmacher weiß das auch: Die Quoten dieser Spiele sind niedriger, nötig sind 58.9 %. Übrig bleibt
  **ungefähr null** (+1.8 %, Unsicherheit ±6.9 Punkte) statt der −5.3 %, die blindes Wetten kostet.
- **Ein Gewinn ist damit nicht belegt.** Belegt ist nur: Die Tipps ohne Warnzeichen verlieren im Mittel nicht
  die Buchmacher-Marge. Tipps mit drei und mehr Warnzeichen liefen deutlich schlechter.
- Je Liga und je Saison sind die Zahlen zu klein für Aussagen (je Liga 8 bis 142 Tipps); sie stehen im
  vollständigen Bericht `ausgabe/btts/rueckpruefung.md`.

**Grenzen der Rückprüfung:** Die Quote ist die von FootyStats gespeicherte, nicht die des eigenen Buchmachers;
ob es die Schlussquote ist, ist ungeprüft. Handprüfung (Ausfälle, Spielweise), direkter Vergleich und alles
Live-Geschehen sind nicht enthalten – ob sie das Ergebnis verbessern, ist ungeprüft. Das Live-Verfahren des
Buchs lässt sich mit diesen Daten gar nicht nachprüfen.

## 3. Behauptungen des Buchs über Ligen – gemessen (BTTS-Anteil, Saisons ab 2023, ohne Playoffs)

| Liga | Buch | gemessen |
|---|---|---|
| Bundesliga | „60 %+“ (S. 8, 19) | 60.1 % (617/1026) |
| Eredivisie | „58 %+“ (S. 19) | 59.6 % (627/1052) |
| MLS | hoch (S. 8) | 60.7 % (1213/1997) |
| Schweiz Super League | torreich (S. 24, 25) | 62.3 % (483/775) |
| Belgien Pro League | „high-scoring“ (S. 19, 21) | 54.4 % (525/965) |
| Serie A | niedrig (S. 8) und „Best BTTS League“ (S. 19) | 50.2 % (642/1280) |
| Ligue 1 | meiden (S. 8, 19) | 54.4 % (563/1035) |
| La Liga | meiden (S. 19) | 54.1 % (698/1291) |
| J-League | niedrig (S. 8) | 51.5 % (640/1243) |

Die Angaben zu Bundesliga, Eredivisie, MLS und Schweiz stimmen; Belgien liegt im Mittelfeld; Ligue 1 und La
Liga liegen nicht unter dem Schnitt aller Ligen (53.9 %). Gerade in Bundesliga und Eredivisie liefen die Tipps
in der Rückprüfung schlecht (−20.7 % bei 57 und −14.6 % bei 75 Tipps) – bei so kleinen Zahlen kein Beweis, aber
im Einklang mit der Warnung des Buchs selbst (S. 28: dort sind die Quoten oft zu niedrig).

## 4. Unabhängige Gegenprüfung

Ein zweiter Agent hat das Buch zuerst selbst vollständig gelesen, eine eigene Zahlenliste gezogen und erst
danach System und Programm geprüft – ohne die Lesart des Erbauers zu kennen.

**Bestätigt:** alle Schwellen, Richtungen und Seitenangaben der Pflichtkriterien, Warnzeichen W1–W4 und W6,
Pluspunkte, Kombi-Merkmal, Einsatz und Handprüfung; die beschriebenen Widersprüche des Buchs; die
Rechenbeispiele. Alle 483 Spiele beider Tagesberichte mit eigenem Code aus den Einzelspielen nachgezählt
(Fenster, xG, Quote, Stufe, Warnzeichen): 0 Abweichungen. Rückprüfung vollständig nachgebaut: 0 Abweichungen,
kein Vorgriff auf spätere Spiele. Keine doppelten Spiele in 225 Saison-Dateien; abgesagte Spiele zählen nie
mit. Der API-Schlüssel steht in keiner Datei, keinem Speicher und keiner Fehlermeldung.

**Befunde und was daraus wurde** (kein Befund verfälschte einen Tipp oder eine Zahl):

| Befund | Erledigt |
|---|---|
| Playoff- und K.-o.-Spiele zählten als Ligaspiele | ausgeschlossen: zählen nicht in den Fenstern, werden nie getippt |
| Rückprüfung füllte Fenster aus allen Saisons, der Tagesbetrieb nur aus zweien | Rückprüfung rechnet jetzt genau wie der Tagesbetrieb; Zahlen oben sind die neuen |
| `eintragen` sperrte gespielte Spiele nur nach dem Status im Bericht | sperrt jetzt nach der Anstoßzeit |
| W5: Schwelle 1.0 für Heimspiele steht so nicht im Buch | als Festlegung gekennzeichnet, S. 11 ergänzt |
| Live-Karte: „30+ gefährliche Angriffe“ gilt laut Buch bis Minute 30–40, nicht bis zur Pause | berichtigt |
| vier weitere Widersprüche des Buchs fehlten (PSV–AZ, Einstieg bei 1.85, Quoten zwischen Fenster und roter Flagge, La Liga) | in `BTTS.md` Abschnitt 6 ergänzt |
| Selbsttest deckte 7 Stellen nicht ab | Tests ergänzt; alle 29 Probefehler werden erkannt |
| Ausfall-Bericht las sich wie eine Freigabe, wenn API-Football gar keine Daten hatte | steht jetzt „NICHT GEKLÄRT“; fragliche Verteidiger und Torhüter werden genannt |
| fehlende xG gaben kein Warnzeichen | eigenes Warnzeichen W8 |
| Speicher der Vorsaison konnte unvollständig sein | wird neu geladen, solange dort offene Spiele stehen |
| Handquote wurde vor dem Vergleich gerundet; Quote ≤ 1 wurde angenommen | nicht mehr gerundet; ungültige Quote wird abgelehnt |
| Warnzeichen bei „nur live“ nicht sichtbar | stehen im Bericht |
| Fenster haben keine Altersgrenze (z. B. J1 League bis Oktober 2025) | unverändert, in `BTTS.md` als Festlegung genannt |

**Nicht geprüft:** das Live-Verfahren (keine Live-Daten); ob die FootyStats-Quote die Schlussquote ist.
