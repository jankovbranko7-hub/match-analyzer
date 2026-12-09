# Das Buch – vollständig gelesen, Stück für Stück eingeordnet

Quelle: „Winning Soccer Bets with AI: Over 100 ChatGPT Prompts for Consistent Profits“ (PDF, 31 Seiten:
Einleitung, 8 Kapitel, Bonus-Teil mit den Prompts 1–100). Gelesen am 09.12.2026, jede Seite.

## Was das Buch ist – und was nicht

Das Buch ist eine **Sammlung von Fragen** an ChatGPT. Es enthält

- **kein System:** keine Regel, wann gewettet wird und wann nicht;
- **keinen Beleg:** keine einzige Auswertung, keine Trefferquote, kein Ertrag, kein Testzeitraum – „consistent
  profits“ steht im Titel und wird nirgends gezeigt;
- **keine Daten:** Es verrät nicht, woher ChatGPT die Zahlen nehmen soll. Ohne Datenquelle beantwortet ein
  Sprachmodell solche Fragen aus dem Gedächtnis – also mit veralteten oder erfundenen Zahlen.

Was sich daraus bauen lässt, ist deshalb genau das: Die **Fragen** des Buchs werden aus echten Daten
beantwortet (FootyStats), und die wenigen **Aussagen mit einer Zahl** werden als Regel gegen rund 66.000 Spiele
geprüft. Das Ergebnis steht in `PRUEFBERICHT.md`.

Drei Einordnungen kommen unten vor:

- **Datenblatt** – die Frage wird je Spiel aus den Daten beantwortet (`analyse.py`).
- **Geprüft** – die Aussage ist als Regel oder Befund gegen die Ergebnisse gerechnet (`backtest.py`).
- **Nicht baubar** – die Daten enthalten es nicht; das Programm schätzt es nicht.

## Kapitel für Kapitel

| Stelle | Aussage des Buchs | Einordnung |
|---|---|---|
| Einleitung | KI ersetzt Bauchgefühl; fünf Schritte: Prompts lernen, anwenden, deuten, kombinieren, anpassen | Keine prüfbare Aussage. |
| Kap. 1, xG | Viel xG, wenig Tore: Die Form ist Pech, das Team ist „fällig“ | **Geprüft** (Prüfbericht 7, Regel B10): Solche Teams treffen danach tatsächlich öfter als zuletzt – aber die Quoten enthalten das schon; die Wette verliert. |
| Kap. 1, Schüsse aufs Tor, Verwertung | zeigt, ob ein Angriff kaltschnäuzig oder verschwenderisch ist | **Datenblatt** (Schüsse, aufs Tor, Tore je Schuss aufs Tor). |
| Kap. 1, Ballbesitz | viel Ballbesitz ohne Durchschlagskraft ist anfällig für Konter | **Datenblatt** (Ballbesitz neben xG und Schüssen). Als Regel nicht prüfbar – das Buch nennt keine Schwelle. |
| Kap. 1, Spielstand | Teams spielen anders bei Führung, Remis, Rückstand | **Nicht baubar** (kein Spielverlauf je Minute außer den Toren). |
| Kap. 1, 1. gegen 2. Halbzeit | manche Teams starten stark, andere enden stark | **Datenblatt** (Tor 1. Halbzeit, Halbzeitstand, Tore 2. Halbzeit, Tore ab Minute 76). |
| Kap. 1, Ligen | Bundesliga hat mehr Tore als die Serie A | **Geprüft** (Prüfbericht 9): stimmt (3,21 gegen 2,59 Tore je Spiel) – und ist eingepreist. |
| Kap. 2, Prompt-Bau | genauer Rahmen, klares Wettziel, Datenpunkte, Zeitraum | Als Aufbau des Datenblatts übernommen. |
| Kap. 2, Warnzeichen / grünes Licht | wenig xG trotz Ballbesitz, fehlende Schlüsselspieler / viele Schüsse aufs Tor, starke 2. Halbzeit | **Datenblatt**; Schlüsselspieler **nicht baubar**. Keine Schwelle genannt, daher keine Regel. |
| Kap. 2, fünf Beispiel-Prompts | Tor 1. Halbzeit, spätes Tor, BTTS, Heimsieg, Remis | **Datenblatt**; als Regeln geprüft unter Kap. 5. |
| Kap. 3, Form und direkter Vergleich | letzte 10 Spiele, direkter Vergleich über fünf Saisons, Heim/Auswärts | **Datenblatt** (direkter Vergleich: Ligaspiele seit 2021). |
| Kap. 3, nach Europapokal | Leistung am Wochenende nach einem Europapokalspiel | **Geprüft** (B11, B11b): Beide Richtungen verlieren. |
| Kap. 3, Fitness und Sperren | Ausfälle verändern das Spiel | **Nicht baubar** – FootyStats führt keine Ausfälle. |
| Kap. 3, Liga-Trends | Tore, Zeitpunkt der Tore, Remis je Liga | **Geprüft** (Prüfbericht 9). |
| Kap. 3, Ausgang vorhersagen | Quoten mit Form vergleichen, Abweichungen finden | **Geprüft** (Prüfbericht 3 und 4): das Modell gegen die Quoten. |
| Kap. 4, Live-Wetten | späte Tore, Aufholjagden, Momentum, Formationswechsel, Rote Karte | **Nicht baubar** – keine Live-Daten, und die Tipps werden vor dem Spiel abgegeben. |
| Kap. 4, „Goal Escalator“ | nach 0:0 zur Pause schrittweise auf ein Tor setzen, zu 1,25 / 1,50 / 2,00 | **Geprüft, soweit möglich** (Prüfbericht 6): Nach 0:0 zur Pause fällt in 75,5 % noch ein Tor – 1,25 bräuchte 80 %. |
| Kap. 5, Heimsiege und Überraschungen | starke Heimform; Außenseiter mit Kontern | Heimfavorit **geprüft** (B6); Konterstärke **nicht baubar**. |
| Kap. 5, BTTS | beide treffen regelmäßig | **Geprüft** (B4, B5). |
| Kap. 5, Remis | Remisquote 3,00–3,50; ausgeglichen, torarm | **Geprüft** (B7, B7b). |
| Kap. 5, Tor in der 1. Halbzeit | Teams und Ligen mit 60–70 % | **Geprüft** (B8). |
| Kap. 5, Over/Under | Over 2.5 gegen obere Hälfte; Under-Ligen mit 65 % | **Geprüft** (B3, B9). |
| Kap. 5, #TOTP | Top-3-Teams mit 2+ Toren in 75 % der Spiele; Top-Teams gegen untere Hälfte | **Geprüft** (B1, B2). |
| Kap. 6, historische Daten | Heim/Auswärts über drei Saisons, Saisonende | **Datenblatt** für die laufende Saison; Vorsaison fließt ins Modell ein. |
| Kap. 6, Value | Quote höher als die wahre Wahrscheinlichkeit; xG gegen Tore; Favoriten über 2,00 | **Geprüft** (Prüfbericht 4; B10, B12). Das ist der richtige Grundgedanke – nur braucht er eine Wahrscheinlichkeit, die besser ist als die des Markts. |
| Kap. 6, Prompts kombinieren | mehrere Blickwinkel erhöhen die Sicherheit | **Geprüft** (Prüfbericht 5: Regel und Modell zusammen). |
| Kap. 6, Kombiwetten | wenige Beine, hohe Wahrscheinlichkeit | **Geprüft** (Prüfbericht 8): Dieselben Wetten verlieren einzeln 4,0 %, als Dreier-Kombi 11,1 %. |
| Kap. 7, Top-5-Ligen | Premier League schnell, La Liga torarm, Serie A ausgeglichen, Bundesliga torreich, Ligue 1 „weniger Tore“ | **Geprüft** (Prüfbericht 9). Ligue 1 hat in den Daten mehr Tore (2,84) als Serie A und La Liga – die Aussage stimmt so nicht. |
| Kap. 7, kleine Ligen | Skandinavien BTTS, Belgien, Österreich Over 2.5, Osteuropa Remis | **Geprüft** (Prüfbericht 9): überall Minus; in kleinen Ligen ist die Marge oft höher, nicht niedriger. Osteuropa hat nicht mehr Remis als der Schnitt. |
| Kap. 7, torreiche Ligen | Eredivisie, Schweiz, MLS, Portugal späte Tore | **Geprüft** (Prüfbericht 9): torreich stimmt, blind Over spielen verliert trotzdem. |
| Kap. 8, Zukunft | KI wird genauer, automatisiert, verwaltet die Bank | Keine prüfbare Aussage. |

## Die 100 Prompts

### Vor dem Spiel (1–25, 91–92)

| Nr. | Frage (kurz) | Im Programm |
|---|---|---|
| 1 | Direkter Vergleich, Form, Heim/Auswärts | Datenblatt |
| 2 | Form der letzten 5 Spiele | Datenblatt, Spalte „letzte 5“ |
| 3 | Verletzte und Gesperrte | Nicht baubar |
| 4 | Heimform gegen Auswärtsform | Datenblatt, Spalten „zu Hause“ / „auswärts“ |
| 5 | Sieg mit 1, 2, 3+ Toren Abstand | Datenblatt, Siegabstand laut Modell |
| 6 | Enge Spiele (ein Tor Unterschied) | Datenblatt |
| 7 | Chance auf zu null | Datenblatt (Anteil zu null) |
| 8 | Abwehr im Vergleich | Datenblatt (Gegentore, xG dagegen, zu null) |
| 9 | Angriffsstärke und erwartete Tore | Datenblatt (Tore, xG, erwartete Tore laut Modell) |
| 10 | BTTS | Datenblatt; geprüft: B4, B5 |
| 11 | Over/Under | Datenblatt; geprüft: B3, B9 |
| 12 | Rote Karte | Nicht baubar (kein Markt in den Daten) |
| 13 | Remis | Datenblatt; geprüft: B7, B7b |
| 14 | Halbzeitergebnis | Datenblatt (Halbzeitstand im Schnitt); geprüft: B8 |
| 15 | Tor in den ersten 15 Minuten | Datenblatt |
| 16 | Tore je Spiel | Datenblatt |
| 17 | Elfmeterschießen | Nicht baubar (in Ligaspielen ohne Belang) |
| 18 | Ballbesitz | Datenblatt |
| 19 | Schussgenauigkeit und Verwertung | Datenblatt |
| 20 | Torreiches Spiel | Datenblatt (Over 2.5 / 3.5, Modell) |
| 21 | Tiefe des Angriffs (Spielerform) | Nicht baubar (keine Spielerdaten) |
| 22 | Ecken | Datenblatt (Ecken je Spiel; keine Prognose) |
| 23 | Wetter | Nicht baubar |
| 24 | Halbzeitstand im Schnitt | Datenblatt |
| 25 | 1:0 zur Pause | Datenblatt (Halbzeitstand im Schnitt); kein eigener Markt |
| 91 | Tor in den ersten 10 Minuten | Datenblatt |
| 92 | Spiel gegen Pressing-Teams | Nicht baubar (keine Taktikdaten) |

### Im Spiel (26–50, 93–94)

Alle 27 Fragen brauchen Live-Daten (Ballbesitz, Schüsse, Momentum, Ecken, Karten im laufenden Spiel).
**Nicht baubar:** FootyStats liefert keine Live-Daten, und die Tipps werden vor dem Spiel abgegeben. Was sich
vor dem Spiel dazu sagen lässt, steht im Datenblatt: Tore in der 2. Halbzeit (32), eigene Tore und Gegentore ab
Minute 76 (27, 48, 49). Zum „Goal Escalator“ siehe Prüfbericht 6.

### Kombiwetten (51–70, 95–96)

Alle 22 Fragen bitten um fertige Kombis. **Geprüft** (Prüfbericht 8): Dieselben Wetten verlieren einzeln
4,0 %, als Dreier-Kombi 11,1 %. Das Programm baut deshalb keine Kombis.

### Bank und Risiko (71–90, 97–100)

| Nr. | Frage (kurz) | Im Programm |
|---|---|---|
| 71, 73, 77, 86, 99 | Einsatzhöhe, vorsichtige Strategie, 2–5 % je Wette | 1 Einheit = 2 % der Bank, fester Einsatz (`protokoll.py --bank`) |
| 72, 75 | Einsatz nach Gewinnserie, Wachstum | Die Einheit wird nur am Monatsanfang neu aus der Bank gerechnet |
| 74 | Einsatz nach Sicherheit des Tipps | Nicht übernommen: Solange kein Vorteil belegt ist, gibt es keinen Grund für höhere Einsätze |
| 76 | Erwartungswert, nur bei positivem Wert wetten | Kern des Programms: Wert laut Modell im Datenblatt; gewettet wird nur, was die Rückrechnung bestanden hat |
| 78, 81 | Kombis und Risiko | Keine Kombis (Prüfbericht 8) |
| 79, 100 | Eigenes Wettverhalten auswerten, Kennzahlen | `protokoll.py`: Trefferquote, nötige Trefferquote, Einheiten, Ertrag, größter Rückgang, längste Verlustserie |
| 80, 88, 97 | Verlustserie, Verlusten nicht nachjagen | Einsatz bleibt gleich; nie erhöhen, nie den Markt wechseln, um aufzuholen |
| 82, 83, 85, 87, 90 | Streuen, sichere gegen riskante Wetten | Prüfbericht 1: Je höher die Quote, desto teurer die Wette |
| 84 | Bester Zeitpunkt der Wette | Nicht baubar (keine Quotenverläufe) |
| 89, 98 | Unberechenbare Ligen, hohe Quoten | Prüfbericht 1 und 9: dort ist der Verlust am größten |

## Was das Buch für das Programm hergibt

1. Die **Fragen** sind brauchbar – als Datenblatt je Spiel, mit echten Zahlen statt Gedächtnis.
2. Der **Grundgedanke aus Kapitel 6** stimmt: Eine Wette lohnt nur, wenn die Quote höher ist, als es der wahren
   Wahrscheinlichkeit entspricht.
3. Die **Regeln** des Buchs erfüllen diesen Gedanken für sich allein nicht. Jede einzelne liegt im Minus.
4. **Das Positive:** Im Plus lag nur, was das Buch in Kapitel 6 „Prompts kombinieren“ nennt – eine BTTS-Regel
   (Kap. 5 und 7: beide Teams treffen regelmäßig) **zusammen** mit dem Wertgedanken (Kap. 6: die Quote muss
   höher sein, als es der Wahrscheinlichkeit entspricht). Das ist B4 + Modell und B5 + Modell; dazu zwei dünne
   Zeilen des Modells allein (BTTS Ja und Over 1.5 bei mindestens 20 % Wert). Gesichert ist keine davon –
   Zahlen im Prüfbericht, Abschnitt „Das Positive“.
5. **Kombis** und **hohe Quoten** – beides empfiehlt das Buch – sind genau die teuersten Wetten.
