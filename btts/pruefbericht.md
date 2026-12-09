# Prüfbericht BTTS-Check – Stand 09.12.2026

Was geprüft wurde, wie, und was dabei herauskam. Wiederholbar mit den Befehlen in `BTTS.md`.

## 1. Programm rechnet richtig

| Prüfung | Ergebnis |
|---|---|
| `selbsttest.py`: jede Schwelle an ihrer Grenze, Beispiele des Buchs, Zählen, Fenster, Bilanz | 75 Prüfungen, kein Fehler |
| Gegenprobe: 14 absichtlich verstellte Schwellen (z. B. 60 → 50 %, 1.60 → 1.55, „vor dem Anpfiff“ → „bis zum Anpfiff“) | alle 14 vom Selbsttest erkannt |
| `selbsttest.py --api`: eigene Zählung gegen die Teamwerte von FootyStats (Spiele, Tore, Gegentore, BTTS, zu null, ohne eigenes Tor, Over 2.5 – gesamt, zu Hause, auswärts) in Bundesliga, Eredivisie, Premier League | 56 Teams, 1 176 Werte, 0 Abweichungen |
| Lauf an echten Spielen (05./06.12.2026, schon gespielt) | 223 Ligaspiele aus 38 Ligen bewertet, Ergebnisse stehen daneben |
| Lauf für kommende Spiele (11.–13.12.2026) mit Ausfall-Prüfung | 260 Ligaspiele; Zuordnung zu API-Football gelang bei den geprüften Tipps bis auf ein Spiel (dort steht „von Hand prüfen“) |

## 2. Rückprüfung: Was hätten die Buchregeln gebracht?

`rueckpruefung.py`, alle Ligen des Abos, Saisons ab 2023: **50 766 beendete Ligaspiele mit Quote aus 45 Ligen**.
Je Spiel dieselbe Bewertung wie im Tagesbetrieb, nur aus Spielen vor dem Anpfiff. Einsatz 1 Einheit auf BTTS Ja
zur Quote aus FootyStats. Die Schwellen wurden dafür nicht verändert.

| Gruppe | Spiele | Trefferquote (95-%-Bereich) | nötig | Ø-Quote | Gewinn/Verlust | ROI (95-%-Unsicherheit) |
|---|---|---|---|---|---|---|
| Alle Spiele – Vergleich | 50 766 | 53.8 % (53.4–54.3) | 57.0 % | 1.78 | −2 774 | −5.5 % (±0.8) |
| Alle Spiele mit Quote 1.60–2.20 – Vergleich | 38 603 | 52.3 % (51.8–52.8) | 55.3 % | 1.82 | −2 093 | −5.4 % (±0.9) |
| ✅ Tipp (kein Warnzeichen) | 590 | 59.3 % (55.3–63.2) | 58.8 % | 1.71 | +3.4 | **+0.6 % (±6.8)** |
| ⚠️ Tipp mit Warnzeichen | 2 077 | 55.9 % (53.8–58.0) | 57.7 % | 1.74 | −62.0 | −3.0 % (±3.7) |
| Tipps zusammen | 2 667 | 56.7 % (54.8–58.5) | 57.9 % | 1.73 | −58.6 | −2.2 % (±3.3) |
| 👀 Nur live (Statistik passt, Quote unter 1.60) – zur Quote vor dem Spiel | 2 755 | 65.1 % (63.3–66.8) | 67.9 % | 1.48 | −110.0 | −4.0 % (±2.6) |
| Statistik passt nicht, Quote im Fenster | 35 936 | 51.9 % (51.4–52.4) | 55.1 % | 1.83 | −2 034 | −5.7 % (±0.9) |

Tipps nach Zahl der Warnzeichen: keins +0.6 % (590) · eins +1.5 % (831) · zwei −2.0 % (743) · drei und mehr
−11.7 % (503).

**Lesart:**

- Die Regeln wirken auf die Trefferquote: In den Tipps ohne Warnzeichen trafen beide Teams in 59.3 % der
  Spiele, in allen Spielen desselben Quotenfensters in 52.3 %.
- Der Buchmacher weiß das auch: Die Quoten dieser Spiele sind niedriger, nötig sind 58.8 %. Übrig bleibt
  **ungefähr null** (+0.6 %, Unsicherheit ±6.8 Punkte) statt der −5.4 %, die blindes Wetten kostet.
- **Ein Gewinn ist damit nicht belegt.** Belegt ist nur: Die Tipps ohne Warnzeichen verlieren im Mittel nicht
  die Buchmacher-Marge. Tipps mit drei und mehr Warnzeichen liefen deutlich schlechter.
- Je Liga und je Saison sind die Zahlen zu klein für Aussagen (je Liga 9 bis 155 Tipps); sie stehen im
  vollständigen Bericht `ausgabe/btts/rueckpruefung.md`.

**Grenzen der Rückprüfung:** Die Quote ist die von FootyStats gespeicherte, nicht die des eigenen Buchmachers.
Handprüfung (Ausfälle, Spielweise), direkter Vergleich und alles Live-Geschehen sind nicht enthalten – ob sie
das Ergebnis verbessern, ist ungeprüft. Das Live-Verfahren des Buchs lässt sich mit diesen Daten gar nicht
nachprüfen.

## 3. Behauptungen des Buchs über Ligen – gemessen (BTTS-Anteil, Saisons ab 2023)

| Liga | Buch | gemessen |
|---|---|---|
| Bundesliga | „60 %+“ (S. 8, 19) | 60.1 % (617/1026) |
| Eredivisie | „58 %+“ (S. 19) | 59.8 % (635/1061) |
| MLS | hoch (S. 8) | 60.4 % (1273/2109) |
| Schweiz Super League | torreich (S. 24, 25) | 62.3 % (483/775) |
| Belgien Pro League | „high-scoring“ (S. 19, 21) | 54.3 % (525/966) |
| Serie A | niedrig (S. 8) und „Best BTTS League“ (S. 19) | 50.2 % (642/1280) |
| Ligue 1 | meiden (S. 8, 19) | 54.4 % (563/1035) |
| La Liga | meiden (S. 19) | 54.1 % (698/1291) |
| J-League | niedrig (S. 8) | 51.5 % (640/1243) |

Die Angaben zu Bundesliga, Eredivisie, MLS und Schweiz stimmen; Belgien liegt im Mittelfeld; Ligue 1 und La
Liga liegen nicht unter dem Schnitt aller Ligen (53.8 %). Gerade in Bundesliga und Eredivisie liefen die Tipps
in der Rückprüfung schlecht (−20.7 % bei 57 und −11.1 % bei 76 Tipps) – bei so kleinen Zahlen kein Beweis, aber
im Einklang mit der Warnung des Buchs selbst (S. 28: dort sind die Quoten oft zu niedrig).

## 4. Unabhängige Gegenprüfung

