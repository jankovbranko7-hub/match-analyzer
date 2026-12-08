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
