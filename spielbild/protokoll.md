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
| 1 | Troyes – Lyon (8548713) | Under 2.5 | knapper Tipp; steht auf Toren, nicht auf xG; nur 6 Auswärtsspiele Lyons | bestätigt mit Korrekturen · gerecht: ja | offen | offen | offen |
| 2 | Rennes – Brest (8548721) | BTTS Ja | Brests Abwehr zuletzt echt stabil; Aufstellungen nicht amtlich; Prüfung fehlt | nicht abgeschlossen (Limit) | offen | offen | offen |
| 3 | Marseille – Nice (8548747) | Over 2.5 | Torprofil widersprüchlich; Marseille trifft über xG; BTTS Ja knapp dahinter | bestätigt mit Korrekturen · Markt gerecht, ⚠️ nachgesetzt | offen | offen | offen |
| 4 | Schalke – Dortmund (8572550) | BTTS Nein | Schalke trifft unter seinen xG; nur 5 Heimspiele; Dortmund neu ohne Svensson | bestätigt mit Korrekturen · gerecht: ja | offen | offen | offen |
| 5 | Elversberg – Stuttgart (8572546) | Over 2.5 | Torprofil widersprüchlich (Stuttgart auswärts Over 50 %, L6 Under 67 %); Prüfung fehlt | nicht abgeschlossen (Limit) | offen | offen | offen |

Bild und tragende Zahlen (aus der Analyse, Stand vor dem Anpfiff):

- **Nr. 1:** Zähes, lange enges Spiel, Lyon trifft auswärts kaum. Lyon auswärts Under 2.5 83 %, 0,67 Tore pro Spiel (xG 1,12, SoT 3,67); Troyes zu Hause xG dagegen 1,07. Dagegen: Troyes zu Hause 3,33 Tore beider Teams pro Spiel, Over 50 %, xG 1,77; Lyon auswärts xG dagegen 1,58.
- **Nr. 2:** Beide treffen, Sieger offen. Rennes zu Hause immer getroffen (xG 1,82, SoT 5,83), Brest auswärts immer getroffen (xG 1,48); Rennes zu null 17 %, 2,08 Gegentore pro Spiel, ohne Stammtorwart Samba. Dagegen: Brest SoT gegen 3,83 auswärts, L5 zu null 80 %.
- **Nr. 3:** Offenes Spiel mit Chancen auf beiden Seiten, Sieger offen. Marseille zu Hause Over 2.5 83 %, 4,33 Tore beider Teams pro Spiel, xG dagegen 2,01, SoT gegen 7; Nice auswärts xG 1,56, Over 60 %. Dagegen: Marseille L10 Over 40 %, zu Hause 2,5 Tore bei xG 1,5; Nice auswärts 2,4 Tore beider Teams pro Spiel; Nice ohne Diop.
- **Nr. 4:** Zähes Spiel, Schalke trifft nicht, Dortmund spät oder gar nicht. Schalke zu Hause ohne eigenes Tor 100 % (5 Spiele), SoT 2,6 (Liga 5,32); Dortmund auswärts SoT gegen 3,6, zu null 60 %. Dagegen: Schalke zu Hause xG 1,13; Dortmund L5 1,8 Gegentore pro Spiel, neu ohne Svensson und Ryerson.
- **Nr. 5:** Zwei hinten offene Teams, Chancen auf beiden Seiten. Elversberg Over 2.5 73 % (zu Hause 80 %, 4,2 Tore beider Teams pro Spiel), xG dagegen zu Hause 1,99; Stuttgart auswärts xG dagegen 2,21, SoT gegen 6,83, ohne Chabot. Dagegen: Stuttgart auswärts Over 50 %, L6 Under 67 %; Elversberg L6 ohne eigenes Tor 67 %.
