# Tipp-Protokoll

Hier steht jeder Tipp des Systems „Spielbild“ – eine Zeile je Spiel, eingetragen direkt nach der
Ausgabe des Batches, ergänzt bei der Auswertung des Batches (Abschnitt „Auswerten und Lernen“ in
`SPIELBILD.md`) – sie folgt, sobald alle Spiele beendet sind, spätestens vor dem nächsten Batch.
Das Protokoll ist die einzige Grundlage der Auswertung; der Ordner `ausgabe/` bleibt nicht erhalten.
Analysen lesen diese Datei nicht.

Spalten: **⚠️** = Grund des Warnzeichens oder „–“ (freigegeben). **Ergebnis** = Endstand, xG, Schüsse
aufs Tor (aus `spielbild/ergebnis.py`). **Einordnung** bei falschem Tipp: Bild richtig · Bild falsch ·
News · unklar; bei richtigem Tipp: Bild traf zu · Glück. „offen“ = noch nicht ausgewertet.

## 2026-12-06 · Batch 1

| Nr. | Spiel (ID) | Tipp | ⚠️ | Prüfung | Ergebnis | Tipp richtig | Einordnung |
|---|---|---|---|---|---|---|---|
| 1 | Troyes – Lyon (8548713) | Under 2.5 | knapper Tipp; steht auf Toren, nicht auf xG; nur 6 Auswärtsspiele Lyons | bestätigt mit Korrekturen · gerecht: ja | 1:2 · xG 1,8 : 1,22 · SoT 5 : 4 | **falsch** | Bild falsch → Lehre 1 |
| 2 | Rennes – Brest (8548721) | BTTS Ja | Brests Abwehr zuletzt echt stabil; Aufstellungen nicht amtlich; Prüfung fehlt | nicht abgeschlossen (Limit) | 4:3 · xG 2,11 : 1,17 · SoT 8 : 3 | richtig | Bild traf zu |
| 3 | Marseille – Nice (8548747) | Over 2.5 | Torprofil widersprüchlich; Marseille trifft über xG; BTTS Ja knapp dahinter | bestätigt mit Korrekturen · Markt gerecht, ⚠️ nachgesetzt | 1:0 · xG 1,97 : 1,27 · SoT 5 : 4 | **falsch** | Bild richtig – Ergebnis gegen die Chancen (am 07.12. berichtigt) |
| 4 | Schalke – Dortmund (8572550) | BTTS Nein | Schalke trifft unter seinen xG; nur 5 Heimspiele; Dortmund neu ohne Svensson | bestätigt mit Korrekturen · gerecht: ja | 0:1 · xG 1,43 : 1,4 · SoT 3 : 2 | richtig | Bild traf zu |
| 5 | Elversberg – Stuttgart (8572546) | Over 2.5 | Torprofil widersprüchlich (Stuttgart auswärts Over 50 %, L6 Under 67 %); Prüfung fehlt | nicht abgeschlossen (Limit) | 5:2 · xG 2,51 : 2,06 · SoT 10 : 4 | richtig | Bild traf zu |

Bild und tragende Zahlen (aus der Analyse, Stand vor dem Anpfiff):

- **Nr. 1:** Zähes, lange enges Spiel, Lyon trifft auswärts kaum. Lyon auswärts Under 2.5 83 %, 0,67 Tore pro Spiel (xG 1,12, SoT 3,67); Troyes zu Hause xG dagegen 1,07. Dagegen: Troyes zu Hause 3,33 Tore beider Teams pro Spiel, Over 50 %, xG 1,77; Lyon auswärts xG dagegen 1,58.
- **Nr. 2:** Beide treffen, Sieger offen. Rennes zu Hause immer getroffen (xG 1,82, SoT 5,83), Brest auswärts immer getroffen (xG 1,48); Rennes zu null 17 %, 2,08 Gegentore pro Spiel, ohne Stammtorwart Samba. Dagegen: Brest SoT gegen 3,83 auswärts, L5 zu null 80 %.
- **Nr. 3:** Offenes Spiel mit Chancen auf beiden Seiten, Sieger offen. Marseille zu Hause Over 2.5 83 %, 4,33 Tore beider Teams pro Spiel, xG dagegen 2,01, SoT gegen 7; Nice auswärts xG 1,56, Over 60 %. Dagegen: Marseille L10 Over 40 %, zu Hause 2,5 Tore bei xG 1,5; Nice auswärts 2,4 Tore beider Teams pro Spiel; Nice ohne Diop.
- **Nr. 4:** Zähes Spiel, Schalke trifft nicht, Dortmund spät oder gar nicht. Schalke zu Hause ohne eigenes Tor 100 % (5 Spiele), SoT 2,6 (Liga 5,32); Dortmund auswärts SoT gegen 3,6, zu null 60 %. Dagegen: Schalke zu Hause xG 1,13; Dortmund L5 1,8 Gegentore pro Spiel, neu ohne Svensson und Ryerson.
- **Nr. 5:** Zwei hinten offene Teams, Chancen auf beiden Seiten. Elversberg Over 2.5 73 % (zu Hause 80 %, 4,2 Tore beider Teams pro Spiel), xG dagegen zu Hause 1,99; Stuttgart auswärts xG dagegen 2,21, SoT gegen 6,83, ohne Chabot. Dagegen: Stuttgart auswärts Over 50 %, L6 Under 67 %; Elversberg L6 ohne eigenes Tor 67 %.

Auswertung (06.12.2026, 21:50 UTC; Nr. 3 war bei FootyStats noch nicht als beendet geführt und bleibt offen):

- **Stand nach dem Nachtrag zu Nr. 3 (22:15 UTC):** 5 von 5 ausgewertet – 3 richtig, 2 falsch. Freigegebene Tipps (ohne ⚠️): keine, alle fünf trugen ein ⚠️.
- **Nr. 1 – falsch, Bild falsch.** Das Spiel hatte xG 1,8 : 1,22 (zusammen 3,02, berechnet), Schüsse aufs Tor 5 : 4, Tore in der 23., 49. und 71. Minute – drei Tore aus rund drei xG, kein Pech. Nicht zugetroffen hat der Satz „klarer ist: wenige Tore“ und „Lyon trifft auswärts in der 1. Halbzeit kaum“. Zugetroffen hat, was auf den xG stand: Troyes kam zu seinen Abschlüssen (xG 1,8 bei Heimwert 1,77, SoT 5 bei 5,17), Lyon zu etwa seinen xG (1,22 bei 1,12). Im Topf stand es dagegen und war genannt: xG beider in den passenden Spalten zusammen 2,89 am Ligaschnitt von 2,94 Toren, Troyes zu Hause 3,33 Tore beider Teams pro Spiel, Lyon kassiert auswärts unter den xG dagegen (1 bei 1,58, SoT gegen 5,67). Der Tipp folgte den Torquoten Lyons aus 6 Auswärtsspielen (Under 83 %) gegen die Lesart „xG gehen Toren vor“. Das ⚠️ nannte genau diesen Grund – es saß richtig.
- **Nr. 2 – richtig, Bild traf zu.** Beide trafen; Rennes hatte Ball und Abschlüsse (Ballbesitz 66 %, SoT 8, xG 2,11), Brest traf zuerst (23. Minute). Brest machte 3 Tore aus 3 Schüssen aufs Tor (xG 1,17).
- **Nr. 4 – richtig, Bild traf zu.** Zähes Spiel mit wenigen Schüssen aufs Tor (3 : 2) und einem Tor; Schalke blieb ohne Tor. Anders als im Bild fiel Dortmunds Tor früh (19. Minute), und Schalke hatte xG 1,43 aus 15 Schüssen – das Risiko, das das ⚠️ nannte, war da.
- **Nr. 5 – richtig, Bild traf zu.** Offenes Spiel auf beiden Seiten (xG 2,51 : 2,06, Schüsse 24 : 21); Elversberg traf früh (13., 19., 41.), Gegentore spät (74., 76.). Der Tipp stand auf den xG gegen die jüngsten Torquoten – die xG behielten recht.
- **Nr. 3 – falsch, Bild falsch** (Nachtrag 06.12.2026, 22:15 UTC; FootyStats führte das Spiel noch nicht als beendet, Endstand und Spieldaten deshalb von API-Football, Spiel 1552839 – die xG dort stammen aus einem anderen Modell als die im Topf; mit FootyStats nachzuprüfen, sobald das Spiel dort beendet ist). Endstand 1:0, das Tor in der 90+4. Minute; xG 1,96 : 0,88 (zusammen 2,84, berechnet), Schüsse aufs Tor 5 : 4, Schüsse 19 : 12. Nicht zugetroffen hat der Satz „offen in beide Richtungen“ und „Marseille lässt zu Hause so viel zu“: Nice kam nur auf xG 0,88 und 4 Schüsse aufs Tor, wo der Topf für Marseilles Heimspiele xG dagegen 2,01 und 7 Schüsse aufs Tor gegen zeigte. Dazu kam Abschlussschwäche: Marseille machte 1 Tor aus xG 1,96. Im Topf stand es dagegen: Marseille traf zu Hause weit über seinen xG (2,5 Tore bei xG 1,5), die xG der passenden Spalten lagen zusammen (3,06, berechnet) nur am Ligaschnitt von 2,94 Toren, Marseille L10 Over 2.5 40 %, Nice auswärts 2,4 Tore beider Teams pro Spiel, Nice ohne Diop; der Wert xG dagegen 2,01 stand auf 6 Heimspielen. Die erste Fassung der Analyse hatte das ohne ⚠️ gelassen; der Prüf-Agent hat es beanstandet, das ⚠️ wurde vor dem Anpfiff gesetzt und saß richtig.
- **Nr. 3 – Berichtigung (07.12.2026, 09:46 UTC, mit FootyStats nachgeprüft).** FootyStats führt das Spiel jetzt als beendet: 1:0, xG 1,97 : 1,27 (zusammen 3,24, berechnet), Schüsse aufs Tor 5 : 4, Schüsse 19 : 12. Die Einordnung vom 06.12. („Bild falsch“) stand auf den xG von API-Football (0,88 für Nice) – einem anderen Modell als dem des Topfs. Nach den xG des Topf-Modells hatte das Spiel die Chancen, die das Bild beschrieb (3,24 gegen 3,06 aus den passenden Spalten); gefallen ist ein Tor, in der 90+4. Minute. Neue Einordnung: **Bild richtig – Ergebnis gegen die Chancen.** Daraus wird nichts gelernt; Lehre 2 ist gestrichen. Festgehalten für die Auswertung: Spieldaten zur Einordnung nur von FootyStats nehmen – ist das Spiel dort noch nicht beendet, bleibt die Einordnung offen.

## 2026-12-07 · Batch 2

Keine Tipps abgegeben. Die Analyse (Hibernian – Rangers, Sevilla FC – Málaga CF, Venezia – Sassuolo,
Fiorentina – Cagliari, Alverca – Moreirense FC) brach am Nutzungslimit ab, bevor Spielbild, Tipp und
Prüfung feststanden. Es wird nichts nachgetragen und nichts ausgewertet.

## 2026-12-08 · Batch 3

UEFA Champions League, alle Spiele 20:00 UTC. Die Töpfe enthalten nur die Champions-League-Spiele der
Saison (je Team 5 bis 7, je passender Spalte 2 bis 3); L10/L6/L5 stammen aus allen Wettbewerben.

| Nr. | Spiel (ID) | Tipp | ⚠️ | Prüfung | Ergebnis | Tipp richtig | Einordnung |
|---|---|---|---|---|---|---|---|
| 1 | Aston Villa – PSG (8700153) | Over 2.5 | Kader und Einsatzdaten fehlen im Topf; nur 2 Spiele je Spalte; PSG L5 Over 40 % | bestätigt mit Korrekturen · gerecht: ja | 1:1 (API-Football) | **falsch** | offen (FootyStats-Spieldaten fehlen) |
| 2 | AEK Athens – Galatasaray (8700774) | BTTS Ja | knapper Tipp; Galatasaray wenige SoT (3,5 auswärts) und Tore über xG; Koita gesperrt, Varga fraglich | bestätigt mit Korrekturen · gerecht: ja | 3:3 (API-Football) | richtig | offen (FootyStats-Spieldaten fehlen) |
| 3 | Napoli – Club Brugge (8700610) | Over 2.5 | Torprofil widersprüchlich (Napoli L5 Under 80 %); nur 2 Spiele je Spalte; Innenverteidigung offen | bestätigt · gerecht: ja | 2:1 (API-Football) | richtig | offen (FootyStats-Spieldaten fehlen) |
| 4 | Roma – Sporting CP (8700614) | Over 2.5 | Sporting auswärts Over 0 %, zu null 100 % (2 Spiele); Trainerwechsel Sporting; Wesley fehlt neu; Tore über xG | bestätigt mit Korrekturen · gerecht: ja · Lehre 1 liegt vor (spräche für Over 2.5) | 0:0 (API-Football) | **falsch** | offen (FootyStats-Spieldaten fehlen) |
| 5 | Manchester United – RB Leipzig (8700187) | Over 2.5 | – | bestätigt mit Korrekturen · gerecht: ja · kein ⚠️ regelgerecht | 1:1 (API-Football) | **falsch** | offen (FootyStats-Spieldaten fehlen) |

Bild und tragende Zahlen (aus der Analyse, Stand vor dem Anpfiff; amtliche Aufstellungen noch offen):

- **Nr. 1:** PSG hat den Ball und trifft immer, lässt auswärts viel zu; Villa zu Hause gefährlich, aber nur gegen Fenerbahçe und Viking. PSG Over 2.5 gesamt 100 %, ohne eigenes Tor 0 %, auswärts xG 2,21 bei xG dagegen 2,03; Villa zu Hause Over 100 %, xG 2,39. Dagegen: PSG L5 Over 40 %, Tore über xG (4,4 bei 2,51), Kvaratskhelia und Doué fehlen (Gewicht fehlt).
- **Nr. 2:** Kein Team hat das Spiel in der Hand; Galatasaray trifft aus wenig in jedem Spiel, AEK trifft zu Hause. Galatasaray ohne eigenes Tor 0 % (auch L10), auswärts zu null 0 %, Gegentore 2,5; AEK zu Hause ohne eigenes Tor 0 %, xG 1,64. Dagegen: Galatasaray xG 1,05 bei 1,8 Toren, SoT auswärts 3,5; AEK zu Hause zu null 67 %.
- **Nr. 3:** Zwei Teams ohne viel Ball, beide lassen viel zu. Brugge Over 2.5 gesamt 100 % (L10 80 %), auswärts xG dagegen 3, SoT gegen 10,5; Napoli gesamt Over 80 %, zu null 0 %, zu Hause xG dagegen 2,42. Dagegen: Napoli L5 Under 80 %, 0,8 Tore pro Spiel.
- **Nr. 4:** Roma hat zu Hause Ball und Chancen und gibt Führungen her; Sporting trifft in jedem Spiel. Roma Over 2.5 gesamt 80 %, L10 90 %, xG zu Hause 2,33; Sporting auswärts xG dagegen 1,89, ohne eigenes Tor 0 %. Dagegen: Sporting auswärts zweimal zu null (vor dem Trainerwechsel), Tore beider über xG.
- **Nr. 5:** Torreiche Spiele in allen Spalten beider Teams, offenes Spiel. Beide Over 2.5 gesamt 80 %, L10 90 %, L6 100 %; L10 Gegentore 2,8 (United) und 2,2 (Leipzig); Leipzig auswärts SoT gegen 8,5, ohne eigenes Tor 0 %; United neu ohne Yoro, Martínez, Tielemans. Dagegen: Gegentore beider über xG dagegen – nach xG rund 3,3 bis 3,6 Tore.

Auswertung (08.12.2026, 22:30 UTC, vorläufig): FootyStats führte alle fünf Spiele noch ohne Endstand und
ohne Spieldaten. Endstände deshalb von API-Football (alle „FT“); die Einordnung bleibt offen, bis die
FootyStats-Spieldaten da sind (Spieldaten zur Einordnung nur von FootyStats).

- **Stand:** 5 von 5 mit Endstand – 2 richtig, 3 falsch. Freigegebene Tipps (ohne ⚠️): 0 von 1 richtig
  (Nr. 5). Tipps mit ⚠️: 2 von 4 richtig.
- **Nr. 1 – falsch** (1:1; Tore 35. und 88. Minute). **Nr. 4 – falsch** (0:0). **Nr. 5 – falsch** (1:1;
  Tore 33. und 63. Minute) – der einzige freigegebene Tipp. Fehlerforschung und Einordnung stehen aus.
- **Nr. 2 – richtig** (3:3, beide trafen). **Nr. 3 – richtig** (2:1, drittes Tor per Elfmeter in der 81. Minute).
- **Lehre 1** lag bei Nr. 4 vor und sprach für Over 2.5 – Endstand 0:0, die Lehre lag falsch.

## 2026-12-08 · Batch 4

Nr. 1 bis Nr. 4 England Championship (19:45 UTC), Nr. 5 UEFA Champions League (20:00 UTC). Sportmonks bei
keinem Spiel zugeordnet. Nr. 3: API-Football im ersten Topf nicht zugeordnet (Kurznamen), Topf mit Zuordnung
von Hand neu gebaut. Nr. 5: Teamfelder nur Champions League (2 Spiele je passender Spalte).

| Nr. | Spiel (ID) | Tipp | ⚠️ | Prüfung | Ergebnis | Tipp richtig | Einordnung |
|---|---|---|---|---|---|---|---|
| 1 | Blackburn Rovers – Norwich City (8566612) | Over 2.5 | knapper Tipp (BTTS Ja fast gleich); Blackburn zu Hause Gegentore unter xG dagegen (1,11 bei 1,59) bei SoT gegen 3,33, Over 3.5 zu Hause 11 %; Norwich L5 Over 40 %; Trainerbänke und Aufstellungen offen | bestätigt mit Korrekturen · gerecht: ja (knapp) | 2:2 (API-Football) | richtig | offen (FootyStats-Spieldaten fehlen) |
| 2 | Millwall – Sheffield United (8566306) | BTTS Ja | knapper Tipp; Millwall zu Hause BTTS 33 %, ohne eigenes Tor 44 % (L5 60 %); Sheffield United auswärts SoT 3,78; Kitching und McGuinness nur fraglich | bestätigt mit Korrekturen · gerecht: ja | 2:2 (API-Football) | richtig | offen (FootyStats-Spieldaten fehlen) |
| 3 | Queens Park Rangers – Wolverhampton Wanderers (8566305) | BTTS Ja | QPR zu Hause Gegentore unter xG dagegen (0,89 bei 1,14), SoT gegen 3,11; Wolves L10 Gegentore 0,6, zu null 40 %; QPR L5 1 Tor pro Spiel bei xG 1,76, gegen die obere Hälfte xG 1,28; Wolves-Angriff offen | bestätigt mit Korrekturen · gerecht: ja (auch blind Rang 1) · Lehre 1 liegt vor (spräche für Over 2.5 oder BTTS Ja) | 0:1 (API-Football) | **falsch** | offen (FootyStats-Spieldaten fehlen) |
| 4 | Swansea City – Bolton Wanderers (8566608) | Over 2.5 | knapper Tipp (Heimsieg Swansea dicht dahinter); Swansea zu Hause zu null 56 %, Gegentore 0,56, Over zu Hause 56 % gegen 90 % auswärts; Dalby (7 Tore) und Sheehan fehlen Bolton neu; neuer Trainer bei Swansea; xG nur am Ligaschnitt | bestätigt mit Korrekturen · gerecht: ja (knapp) · Lehre 1 liegt vor (spräche für Over 2.5) | 1:2 (API-Football) | richtig | offen (FootyStats-Spieldaten fehlen) |
| 5 | FC Barcelona – Manchester City (8700177) | Over 2.5 | knapper Tipp (BTTS Ja fast gleich); Top-Spiel; City L5 Over 40 %, 4 Remis; Lamine Yamal und Pedri fehlen neu; nur 2 Spiele je Spalte; Barcelona Tore über xG (3,6 bei 2,32) | bestätigt mit Korrekturen · gerecht: ja (knapp) | 2:1 (API-Football) | richtig | offen (FootyStats-Spieldaten fehlen) |

Kein Tipp freigegeben (alle fünf mit ⚠️).

Bild und tragende Zahlen (aus der Analyse, Stand vor dem Anpfiff; amtliche Aufstellungen noch offen):

- **Nr. 1:** Norwich hat auswärts Ball und bessere xG (1,77 bei 1,35 dagegen), Blackburn gewinnt zu Hause trotzdem meist (6 von 9) und trifft dort immer. Over 2.5 in beiden passenden Spalten 78 %; xG für 1,57 und 1,77. Dagegen: Blackburns Heimspiele meist genau drei Tore (Tore beider Teams 2,78, Over 3.5 11 %), Norwich dreimal 1:1 in Folge; Norwich ohne Cheftrainer und Mattsson, Blackburn mit Interimstrainern.
- **Nr. 2:** Kein Team hat das Spiel in der Hand; Millwall in der Krise (L10 7 Niederlagen), zu Hause aber mit Chancen (xG 1,55, SoT 4,78); Sheffield United trifft seit zehn Spielen immer. Sheffield United BTTS auswärts 78 %, Millwall L10 zu null 0 %; Tanganga (Rang 2) fehlt Sheffields Abwehr gesperrt. Dagegen: Millwall zu Hause BTTS 33 %, in 6 von 9 Heimspielen traf nur ein Team.
- **Nr. 3:** Zwei Ballbesitz-Teams; BTTS in beiden passenden Spalten 67 %, ohne eigenes Tor und zu null je 22 %, xG für 1,92 und 1,73; QPR fehlen vier Verteidiger (drei bestätigt). Dagegen: beide lassen wenige SoT zu, Wolves' Abwehr in Form, QPR gegen die obere Hälfte 2-4-4.
- **Nr. 4:** Swansea zu Hause dicht (5 Gegentore in 9, aber xG dagegen 1,31), Bolton auswärts offen (Tore beider Teams 3,44); seit Swanseas Trainerwechsel 4 Spiele, alle Over. Over 2.5 Bolton auswärts 67 %, L10 70 % und 80 %, Bolton auswärts Gegentore 1,78. Dagegen: Swansea zu Hause Tore beider Teams 2,33; News sprechen eher für den Heimsieg.
- **Nr. 5:** Barcelona hat Ball und Spiel, Over 2.5 100 % in allen Spalten, L10 3,2 Tore pro Spiel; City trifft in der Champions League immer, Over gesamt 80 %. Dagegen: gepaart mit den xG dagegen (1,05 und 0,76) nur Torniveau der Liga; City zuletzt 1:1, 2:0, 2:2, 2:2, 1:1.

Auswertung (08.12.2026, 22:30 UTC, vorläufig): FootyStats führte alle fünf Spiele noch ohne Endstand und
ohne Spieldaten. Endstände deshalb von API-Football (alle „FT“); die Einordnung bleibt offen, bis die
FootyStats-Spieldaten da sind.

- **Stand:** 5 von 5 mit Endstand – 4 richtig, 1 falsch. Freigegebene Tipps (ohne ⚠️): keine. Tipps mit
  ⚠️: 4 von 5 richtig.
- **Nr. 3 – falsch** (0:1; Tor in der 81. Minute) – der im Bild genannte andere Verlauf („der Gast gewinnt
  ohne Gegentor“). Fehlerforschung und Einordnung stehen aus.
- **Nr. 1 – richtig** (2:2; 0:2 nach 50 Minuten, Blackburn glich in der 70. und 72. Minute aus).
  **Nr. 2 – richtig** (2:2; Millwall führte 2:0, Sheffield United traf in der 84. und 90. Minute – der
  Verlauf lief umgekehrt zum Bild). **Nr. 4 – richtig** (1:2; Bolton gewann ohne Sheehan und Dalby, das
  dritte Tor fiel per Elfmeter in der 88. Minute – das Bild sah Swansea vorn). **Nr. 5 – richtig** (2:1).
  Ob „Bild traf zu“ oder „Glück“, wird mit den FootyStats-Spieldaten eingeordnet.
- **Lehre 1** lag bei Nr. 3 vor (sprach für Over 2.5 oder BTTS Ja – Endstand 0:1, die Lehre lag falsch)
  und bei Nr. 4 (sprach für Over 2.5 – Endstand 1:2, die Lehre lag richtig).
