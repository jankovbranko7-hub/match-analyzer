# Tipp-Protokoll

Hier steht jeder Tipp des Systems „Spielbild“ – eine Zeile je Spiel, eingetragen direkt nach der
Ausgabe, ergänzt bei der Auswertung (Abschnitt „Auswerten und Lernen“ in `SPIELBILD.md`) – sie folgt,
sobald das Spiel beendet ist, spätestens zu Beginn des nächsten Chats.
Das Protokoll ist die einzige Grundlage der Auswertung; der Ordner `ausgabe/` bleibt nicht erhalten.
Analysen lesen diese Datei nicht.

Spalten: **Quote (nötig)** = Quote des Tipps aus dem Topf zum Zeitpunkt der Analyse und die nötige
Trefferquote (100 / Quote, berechnet) – nur Anzeige, seit 09.12.2026; für Batch 1, 3 und 4 aus den Töpfen
nachgetragen. **Bilanz** = 1 Einheit je Tipp, richtig = Quote − 1, falsch = −1. **⚠️** = Grund des Warnzeichens oder „–“ (freigegeben). **Ergebnis** = Endstand, xG, Schüsse
aufs Tor (aus `spielbild/ergebnis.py`). **Einordnung** bei falschem Tipp: Bild richtig · Bild falsch ·
News · unklar; bei richtigem Tipp: Bild traf zu · Glück. „offen“ = noch nicht ausgewertet.

Seit dem 09.12.2026 (nach Batch 4) haben neue Tabellen zusätzlich die Spalte **Liga** nach „Spiel (ID)“,
und in **Quote (nötig)** steht hinter der nötigen Trefferquote der Preis-Vermerk („1,91 (52 %) · gedeckt“
– gedeckt · knapp · nicht gedeckt · nicht lesbar; nur Anzeige). `spielbild/bilanz.py` liest diese Datei und
schlüsselt die Bilanz je Wettart, Liga, Team und Preis-Vermerk auf; für ältere Zeilen holt es die Liga
über die FootyStats-Kennung. Die Spaltenköpfe „Spiel (ID)“, „Tipp“, „Quote (nötig)“, „⚠️“ und „Tipp
richtig“ bleiben wörtlich so – das Skript liest sie.

**Seit dem 15.12.2026: ein Chat, ein Spiel.** Jedes Spiel bekommt einen eigenen Abschnitt, eingefügt vor
„Stand über alle Tipps“ – vorher den neuesten Stand dieser Datei holen, andere Chats tragen auch ein.
Die Überschrift bleibt wörtlich in dieser Form (das Skript liest sie), DATUM = Tag des Spiels:

```
## 2026-12-19 · Spiel 8572550 – Heim – Gast

| Spiel (ID) | Liga | Tipp | Quote (nötig) | ⚠️ | Prüfung | Ergebnis | Tipp richtig | Einordnung |
|---|---|---|---|---|---|---|---|---|
| Heim – Gast (8572550) | Liga | Tipp | 1,91 (52 %) · gedeckt | Grund oder – | bestätigt · gerecht: ja | offen | offen | offen |

- **Bild und tragende Zahlen:** …
- **Meldungen:** API-Football SPIEL · Team | Spieler | Erwartung | Status · …
- **Auswertung (Datum):** … (bei der Auswertung ergänzt)
```

## 2026-12-06 · Batch 1

| Nr. | Spiel (ID) | Tipp | Quote (nötig) | ⚠️ | Prüfung | Ergebnis | Tipp richtig | Einordnung |
|---|---|---|---|---|---|---|---|---|
| 1 | Troyes – Lyon (8548713) | Under 2.5 | 1,91 (52 %) | knapper Tipp; steht auf Toren, nicht auf xG; nur 6 Auswärtsspiele Lyons | bestätigt mit Korrekturen · gerecht: ja | 1:2 · xG 1,8 : 1,22 · SoT 5 : 4 | **falsch** | Bild falsch → Lehre 1 |
| 2 | Rennes – Brest (8548721) | BTTS Ja | 1,5 (67 %) | Brests Abwehr zuletzt echt stabil; Aufstellungen nicht amtlich; Prüfung fehlt | nicht abgeschlossen (Limit) | 4:3 · xG 2,11 : 1,17 · SoT 8 : 3 | richtig | Bild traf zu |
| 3 | Marseille – Nice (8548747) | Over 2.5 | 1,61 (62 %) | Torprofil widersprüchlich; Marseille trifft über xG; BTTS Ja knapp dahinter | bestätigt mit Korrekturen · Markt gerecht, ⚠️ nachgesetzt | 1:0 · xG 1,97 : 1,27 · SoT 5 : 4 | **falsch** | unklar (am 09.12. berichtigt: die zwei xG-Quellen widersprechen sich; vorher „Bild richtig – Ergebnis gegen die Chancen“) |
| 4 | Schalke – Dortmund (8572550) | BTTS Nein | 2,2 (45 %) | Schalke trifft unter seinen xG; nur 5 Heimspiele; Dortmund neu ohne Svensson | bestätigt mit Korrekturen · gerecht: ja | 0:1 · xG 1,43 : 1,4 · SoT 3 : 2 | richtig | Bild traf zu |
| 5 | Elversberg – Stuttgart (8572546) | Over 2.5 | 1,32 (76 %) | Torprofil widersprüchlich (Stuttgart auswärts Over 50 %, L6 Under 67 %); Prüfung fehlt | nicht abgeschlossen (Limit) | 5:2 · xG 2,51 : 2,06 · SoT 10 : 4 | richtig | Bild traf zu |

Bild und tragende Zahlen (aus der Analyse, Stand vor dem Anpfiff):

- **Nr. 1:** Zähes, lange enges Spiel, Lyon trifft auswärts kaum. Lyon auswärts Under 2.5 83 %, 0,67 Tore pro Spiel (xG 1,12, SoT 3,67); Troyes zu Hause xG dagegen 1,07. Dagegen: Troyes zu Hause 3,33 Tore beider Teams pro Spiel, Over 50 %, xG 1,77; Lyon auswärts xG dagegen 1,58.
- **Nr. 2:** Beide treffen, Sieger offen. Rennes zu Hause immer getroffen (xG 1,82, SoT 5,83), Brest auswärts immer getroffen (xG 1,48); Rennes zu null 17 %, 2,08 Gegentore pro Spiel, ohne Stammtorwart Samba. Dagegen: Brest SoT gegen 3,83 auswärts, L5 zu null 80 %.
- **Nr. 3:** Offenes Spiel mit Chancen auf beiden Seiten, Sieger offen. Marseille zu Hause Over 2.5 83 %, 4,33 Tore beider Teams pro Spiel, xG dagegen 2,01, SoT gegen 7; Nice auswärts xG 1,56, Over 60 %. Dagegen: Marseille L10 Over 40 %, zu Hause 2,5 Tore bei xG 1,5; Nice auswärts 2,4 Tore beider Teams pro Spiel; Nice ohne Diop.
- **Nr. 4:** Zähes Spiel, Schalke trifft nicht, Dortmund spät oder gar nicht. Schalke zu Hause ohne eigenes Tor 100 % (5 Spiele), SoT 2,6 (Liga 5,32); Dortmund auswärts SoT gegen 3,6, zu null 60 %. Dagegen: Schalke zu Hause xG 1,13; Dortmund L5 1,8 Gegentore pro Spiel, neu ohne Svensson und Ryerson.
- **Nr. 5:** Zwei hinten offene Teams, Chancen auf beiden Seiten. Elversberg Over 2.5 73 % (zu Hause 80 %, 4,2 Tore beider Teams pro Spiel), xG dagegen zu Hause 1,99; Stuttgart auswärts xG dagegen 2,21, SoT gegen 6,83, ohne Chabot. Dagegen: Stuttgart auswärts Over 50 %, L6 Under 67 %; Elversberg L6 ohne eigenes Tor 67 %.

Auswertung (06.12.2026, 21:50 UTC; Nr. 3 war bei FootyStats noch nicht als beendet geführt und bleibt offen):

- **Stand nach dem Nachtrag zu Nr. 3 (22:15 UTC):** 5 von 5 ausgewertet – 3 richtig, 2 falsch. Freigegebene Tipps (ohne ⚠️): keine, alle fünf trugen ein ⚠️.
- **Bilanz (1 Einheit je Tipp, am 09.12.2026 nachgetragen):** +0,02 – alle fünf mit ⚠️.
- **Nr. 1 – falsch, Bild falsch.** Das Spiel hatte xG 1,8 : 1,22 (zusammen 3,02, berechnet), Schüsse aufs Tor 5 : 4, Tore in der 23., 49. und 71. Minute – drei Tore aus rund drei xG, kein Pech. Nicht zugetroffen hat der Satz „klarer ist: wenige Tore“ und „Lyon trifft auswärts in der 1. Halbzeit kaum“. Zugetroffen hat, was auf den xG stand: Troyes kam zu seinen Abschlüssen (xG 1,8 bei Heimwert 1,77, SoT 5 bei 5,17), Lyon zu etwa seinen xG (1,22 bei 1,12). Im Topf stand es dagegen und war genannt: xG beider in den passenden Spalten zusammen 2,89 am Ligaschnitt von 2,94 Toren, Troyes zu Hause 3,33 Tore beider Teams pro Spiel, Lyon kassiert auswärts unter den xG dagegen (1 bei 1,58, SoT gegen 5,67). Der Tipp folgte den Torquoten Lyons aus 6 Auswärtsspielen (Under 83 %) gegen die Lesart „xG gehen Toren vor“. Das ⚠️ nannte genau diesen Grund – es saß richtig.
- **Nr. 2 – richtig, Bild traf zu.** Beide trafen; Rennes hatte Ball und Abschlüsse (Ballbesitz 66 %, SoT 8, xG 2,11), Brest traf zuerst (23. Minute). Brest machte 3 Tore aus 3 Schüssen aufs Tor (xG 1,17).
- **Nr. 4 – richtig, Bild traf zu.** Zähes Spiel mit wenigen Schüssen aufs Tor (3 : 2) und einem Tor; Schalke blieb ohne Tor. Anders als im Bild fiel Dortmunds Tor früh (19. Minute), und Schalke hatte xG 1,43 aus 15 Schüssen – das Risiko, das das ⚠️ nannte, war da.
- **Nr. 5 – richtig, Bild traf zu.** Offenes Spiel auf beiden Seiten (xG 2,51 : 2,06, Schüsse 24 : 21); Elversberg traf früh (13., 19., 41.), Gegentore spät (74., 76.). Der Tipp stand auf den xG gegen die jüngsten Torquoten – die xG behielten recht.
- **Nr. 3 – falsch, Bild falsch** (Nachtrag 06.12.2026, 22:15 UTC; FootyStats führte das Spiel noch nicht als beendet, Endstand und Spieldaten deshalb von API-Football, Spiel 1552839 – die xG dort stammen aus einem anderen Modell als die im Topf; mit FootyStats nachzuprüfen, sobald das Spiel dort beendet ist). Endstand 1:0, das Tor in der 90+4. Minute; xG 1,96 : 0,88 (zusammen 2,84, berechnet), Schüsse aufs Tor 5 : 4, Schüsse 19 : 12. Nicht zugetroffen hat der Satz „offen in beide Richtungen“ und „Marseille lässt zu Hause so viel zu“: Nice kam nur auf xG 0,88 und 4 Schüsse aufs Tor, wo der Topf für Marseilles Heimspiele xG dagegen 2,01 und 7 Schüsse aufs Tor gegen zeigte. Dazu kam Abschlussschwäche: Marseille machte 1 Tor aus xG 1,96. Im Topf stand es dagegen: Marseille traf zu Hause weit über seinen xG (2,5 Tore bei xG 1,5), die xG der passenden Spalten lagen zusammen (3,06, berechnet) nur am Ligaschnitt von 2,94 Toren, Marseille L10 Over 2.5 40 %, Nice auswärts 2,4 Tore beider Teams pro Spiel, Nice ohne Diop; der Wert xG dagegen 2,01 stand auf 6 Heimspielen. Die erste Fassung der Analyse hatte das ohne ⚠️ gelassen; der Prüf-Agent hat es beanstandet, das ⚠️ wurde vor dem Anpfiff gesetzt und saß richtig.
- **Nr. 3 – Berichtigung (07.12.2026, 09:46 UTC, mit FootyStats nachgeprüft).** FootyStats führt das Spiel jetzt als beendet: 1:0, xG 1,97 : 1,27 (zusammen 3,24, berechnet), Schüsse aufs Tor 5 : 4, Schüsse 19 : 12. Die Einordnung vom 06.12. („Bild falsch“) stand auf den xG von API-Football (0,88 für Nice) – einem anderen Modell als dem des Topfs. Nach den xG des Topf-Modells hatte das Spiel die Chancen, die das Bild beschrieb (3,24 gegen 3,06 aus den passenden Spalten); gefallen ist ein Tor, in der 90+4. Minute. Neue Einordnung: **Bild richtig – Ergebnis gegen die Chancen.** Daraus wird nichts gelernt; Lehre 2 ist gestrichen. Festgehalten für die Auswertung: Spieldaten zur Einordnung nur von FootyStats nehmen – ist das Spiel dort noch nicht beendet, bleibt die Einordnung offen.
- **Nr. 3 – zweite Berichtigung (09.12.2026, Regel „Pech nur, wenn beide xG-Quellen es zeigen“).** FootyStats: xG 1,97 : 1,27 (zusammen 3,24, berechnet) – über dem Ligaschnitt von 2,94 Toren. API-Football (Spiel 1552839): xG 1,89 : 0,82 (zusammen 2,71, berechnet) – darunter. Die beiden Quellen widersprechen sich genau in dem Punkt, auf dem der Tipp stand (viele Chancen): Einordnung **unklar**. Gelernt wird daraus nichts; Lehre 2 bleibt gestrichen.

## 2026-12-07 · Batch 2

Keine Tipps abgegeben. Die Analyse (Hibernian – Rangers, Sevilla FC – Málaga CF, Venezia – Sassuolo,
Fiorentina – Cagliari, Alverca – Moreirense FC) brach am Nutzungslimit ab, bevor Spielbild, Tipp und
Prüfung feststanden. Es wird nichts nachgetragen und nichts ausgewertet.

## 2026-12-08 · Batch 3

UEFA Champions League, alle Spiele 20:00 UTC. Die Töpfe enthalten nur die Champions-League-Spiele der
Saison (je Team 5 bis 7, je passender Spalte 2 bis 3); L10/L6/L5 stammen aus allen Wettbewerben.

| Nr. | Spiel (ID) | Tipp | Quote (nötig) | ⚠️ | Prüfung | Ergebnis | Tipp richtig | Einordnung |
|---|---|---|---|---|---|---|---|---|
| 1 | Aston Villa – PSG (8700153) | Over 2.5 | 1,46 (68 %) | Kader und Einsatzdaten fehlen im Topf; nur 2 Spiele je Spalte; PSG L5 Over 40 % | bestätigt mit Korrekturen · gerecht: ja | 1:1 · xG 2,25 : 1,26 · SoT 7 : 1 | **falsch** | Bild richtig – Ergebnis gegen die Chancen |
| 2 | AEK Athens – Galatasaray (8700774) | BTTS Ja | 1,45 (69 %) | knapper Tipp; Galatasaray wenige SoT (3,5 auswärts) und Tore über xG; Koita gesperrt, Varga fraglich | bestätigt mit Korrekturen · gerecht: ja | 3:3 · xG 1,5 : 2,29 · SoT 5 : 6 | richtig | Bild traf zu |
| 3 | Napoli – Club Brugge (8700610) | Over 2.5 | 1,38 (72 %) | Torprofil widersprüchlich (Napoli L5 Under 80 %); nur 2 Spiele je Spalte; Innenverteidigung offen | bestätigt · gerecht: ja | 2:1 · xG 1,9 : 2,15 · SoT 7 : 7 | richtig | Bild traf zu |
| 4 | Roma – Sporting CP (8700614) | Over 2.5 | 1,39 (72 %) | Sporting auswärts Over 0 %, zu null 100 % (2 Spiele); Trainerwechsel Sporting; Wesley fehlt neu; Tore über xG | bestätigt mit Korrekturen · gerecht: ja · Lehre 1 liegt vor (spräche für Over 2.5) | 0:0 · xG 1,42 : 1,35 · SoT 3 : 4 | **falsch** | Bild falsch → Lehre 3 |
| 5 | Manchester United – RB Leipzig (8700187) | Over 2.5 | 1,29 (78 %) | – | bestätigt mit Korrekturen · gerecht: ja · kein ⚠️ regelgerecht | 1:1 · xG 1,08 : 2,75 · SoT 5 : 7 | **falsch** | Bild richtig – Ergebnis gegen die Chancen |

Bild und tragende Zahlen (aus der Analyse, Stand vor dem Anpfiff; amtliche Aufstellungen noch offen):

- **Nr. 1:** PSG hat den Ball und trifft immer, lässt auswärts viel zu; Villa zu Hause gefährlich, aber nur gegen Fenerbahçe und Viking. PSG Over 2.5 gesamt 100 %, ohne eigenes Tor 0 %, auswärts xG 2,21 bei xG dagegen 2,03; Villa zu Hause Over 100 %, xG 2,39. Dagegen: PSG L5 Over 40 %, Tore über xG (4,4 bei 2,51), Kvaratskhelia und Doué fehlen (Gewicht fehlt).
- **Nr. 2:** Kein Team hat das Spiel in der Hand; Galatasaray trifft aus wenig in jedem Spiel, AEK trifft zu Hause. Galatasaray ohne eigenes Tor 0 % (auch L10), auswärts zu null 0 %, Gegentore 2,5; AEK zu Hause ohne eigenes Tor 0 %, xG 1,64. Dagegen: Galatasaray xG 1,05 bei 1,8 Toren, SoT auswärts 3,5; AEK zu Hause zu null 67 %.
- **Nr. 3:** Zwei Teams ohne viel Ball, beide lassen viel zu. Brugge Over 2.5 gesamt 100 % (L10 80 %), auswärts xG dagegen 3, SoT gegen 10,5; Napoli gesamt Over 80 %, zu null 0 %, zu Hause xG dagegen 2,42. Dagegen: Napoli L5 Under 80 %, 0,8 Tore pro Spiel.
- **Nr. 4:** Roma hat zu Hause Ball und Chancen und gibt Führungen her; Sporting trifft in jedem Spiel. Roma Over 2.5 gesamt 80 %, L10 90 %, xG zu Hause 2,33; Sporting auswärts xG dagegen 1,89, ohne eigenes Tor 0 %. Dagegen: Sporting auswärts zweimal zu null (vor dem Trainerwechsel), Tore beider über xG.
- **Nr. 5:** Torreiche Spiele in allen Spalten beider Teams, offenes Spiel. Beide Over 2.5 gesamt 80 %, L10 90 %, L6 100 %; L10 Gegentore 2,8 (United) und 2,2 (Leipzig); Leipzig auswärts SoT gegen 8,5, ohne eigenes Tor 0 %; United neu ohne Yoro, Martínez, Tielemans. Dagegen: Gegentore beider über xG dagegen – nach xG rund 3,3 bis 3,6 Tore.

Auswertung (09.12.2026, 06:05 UTC, mit den Spieldaten von FootyStats; die Endstände stimmen mit den am
08.12. von API-Football übernommenen überein):

- **Stand:** 2 von 5 richtig. Freigegebene Tipps (ohne ⚠️): 0 von 1 richtig (Nr. 5). Tipps mit ⚠️:
  2 von 4 richtig.
- **Bilanz (1 Einheit je Tipp):** −2,17 – freigegeben −1 (1 Tipp), mit ⚠️ −1,17 (4 Tipps).
- **Nr. 1 – falsch · Bild richtig – Ergebnis gegen die Chancen.** Spiel: xG 2,25 : 1,26 (zusammen 3,51 –
  berechnet), Schüsse 20 : 13, Schüsse aufs Tor 7 : 1, Tore in der 35. und 88. Minute. Die Chancen für drei
  Tore waren da, vor allem bei Villa (1 Tor aus 7 Schüssen aufs Tor) – wie das Bild sagte: PSG lässt
  auswärts viel zu, Villa ist zu Hause gefährlich. Nicht zugetroffen hat der Satz zu PSGs Angriff
  (1 Schuss aufs Tor, xG 1,26 gegen 2,21 der Spalte) und der Verlauf (Villa führte, nicht PSG). Im Topf
  dagegen und genannt: PSG L5 Over 2.5 40 %, Kvaratskhelia und Doué fehlten (Gewicht fehlte). Keine Lehre.
- **Nr. 4 – falsch · Bild falsch.** Spiel: xG 1,42 : 1,35 (zusammen 2,77 – berechnet; Liga Ø Tore 3,34),
  Schüsse 13 : 13, Schüsse aufs Tor 3 : 4, kein Elfmeter, kein Platzverweis. Nicht zugetroffen: „Roma hat zu
  Hause die Chancen (xG für 2,33, Schüsse aufs Tor 8,5)“ – Roma kam auf 1,42 und 3; es lief der im Bild
  genannte andere Verlauf (Sporting verteidigt wie in Lens und Donezk). Im Topf dagegen: Romas Heimwert
  stand auf 2 Spielen – xG 3,02 gegen Slovan Bratislava und 1,64 gegen Real Madrid; ohne das eine Spiel
  liegt er am Liga Ø xG je Team (1,55). „2 Spiele je Spalte“ stand im ⚠️, das eine Spiel als Träger des
  Werts war nicht benannt. Die Over-Quoten (gesamt 80 %, L10 90 %) standen auf Toren über den xG (2,4 bei
  1,67) – genannt. Wesley fehlte neu (genannt; ob das den Angriff prägte, zeigen die Spieldaten nicht).
  → Lehre 3 in der Lernliste.
- **Nr. 5 – falsch · Bild richtig – Ergebnis gegen die Chancen.** Spiel: xG 1,08 : 2,75 (zusammen 3,83 –
  berechnet), Schüsse 8 : 28, Schüsse aufs Tor 5 : 7, Tore in der 33. und 63. Minute. Ein offenes Spiel,
  wie beschrieben; Leipzig hatte allein Chancen für fast drei Tore und traf einmal. Anders als im Bild
  führte United. Keine Lehre. Der einzige freigegebene Tipp.
- **Nr. 2 – richtig · Bild traf zu** (xG 1,5 : 2,29, Schüsse aufs Tor 5 : 6; beide trafen dreimal, AEK einmal
  per Elfmeter; Platzverweis AEK in der 90+8. Minute nach allen Toren). **Nr. 3 – richtig · Bild traf zu**
  (xG 1,9 : 2,15, Schüsse aufs Tor 7 : 7; drittes Tor per Elfmeter in der 81. Minute).
- **Lehre 1** lag bei Nr. 4 vor und sprach für Over 2.5. Das Spiel hatte weniger Chancen, als die Spalten
  erwarten ließen (xG 2,77 unter dem Ligaschnitt der Tore), Under 2.5 trug: Die Lehre lag falsch.

## 2026-12-08 · Batch 4

Nr. 1 bis Nr. 4 England Championship (19:45 UTC), Nr. 5 UEFA Champions League (20:00 UTC). Sportmonks bei
keinem Spiel zugeordnet. Nr. 3: API-Football im ersten Topf nicht zugeordnet (Kurznamen), Topf mit Zuordnung
von Hand neu gebaut. Nr. 5: Teamfelder nur Champions League (2 Spiele je passender Spalte).

| Nr. | Spiel (ID) | Tipp | Quote (nötig) | ⚠️ | Prüfung | Ergebnis | Tipp richtig | Einordnung |
|---|---|---|---|---|---|---|---|---|
| 1 | Blackburn Rovers – Norwich City (8566612) | Over 2.5 | 1,69 (59 %) | knapper Tipp (BTTS Ja fast gleich); Blackburn zu Hause Gegentore unter xG dagegen (1,11 bei 1,59) bei SoT gegen 3,33, Over 3.5 zu Hause 11 %; Norwich L5 Over 40 %; Trainerbänke und Aufstellungen offen | bestätigt mit Korrekturen · gerecht: ja (knapp) | 2:2 · xG 1,01 : 1,11 · SoT 4 : 3 | richtig | Glück (Fall in der Lernliste) |
| 2 | Millwall – Sheffield United (8566306) | BTTS Ja | 1,7 (59 %) | knapper Tipp; Millwall zu Hause BTTS 33 %, ohne eigenes Tor 44 % (L5 60 %); Sheffield United auswärts SoT 3,78; Kitching und McGuinness nur fraglich | bestätigt mit Korrekturen · gerecht: ja | 2:2 · xG 0,81 : 2,01 · SoT 2 : 7 | richtig | Bild traf zu (Verlauf anders) |
| 3 | Queens Park Rangers – Wolverhampton Wanderers (8566305) | BTTS Ja | 1,67 (60 %) | QPR zu Hause Gegentore unter xG dagegen (0,89 bei 1,14), SoT gegen 3,11; Wolves L10 Gegentore 0,6, zu null 40 %; QPR L5 1 Tor pro Spiel bei xG 1,76, gegen die obere Hälfte xG 1,28; Wolves-Angriff offen | bestätigt mit Korrekturen · gerecht: ja (auch blind Rang 1) · Lehre 1 liegt vor (spräche für Over 2.5 oder BTTS Ja) | 0:1 · xG 1,38 : 1,34 · SoT 4 : 4 | **falsch** | Bild richtig – Ergebnis gegen die Chancen |
| 4 | Swansea City – Bolton Wanderers (8566608) | Over 2.5 | 1,63 (61 %) | knapper Tipp (Heimsieg Swansea dicht dahinter); Swansea zu Hause zu null 56 %, Gegentore 0,56, Over zu Hause 56 % gegen 90 % auswärts; Dalby (7 Tore) und Sheehan fehlen Bolton neu; neuer Trainer bei Swansea; xG nur am Ligaschnitt | bestätigt mit Korrekturen · gerecht: ja (knapp) · Lehre 1 liegt vor (spräche für Over 2.5) | 1:2 · xG 1,48 : 1,49 · SoT 2 : 6 | richtig | Bild traf zu (Verlauf anders) |
| 5 | FC Barcelona – Manchester City (8700177) | Over 2.5 | 1,29 (78 %) | knapper Tipp (BTTS Ja fast gleich); Top-Spiel; City L5 Over 40 %, 4 Remis; Lamine Yamal und Pedri fehlen neu; nur 2 Spiele je Spalte; Barcelona Tore über xG (3,6 bei 2,32) | bestätigt mit Korrekturen · gerecht: ja (knapp) | 2:1 · xG 1,64 : 1,22 · SoT 6 : 6 | richtig | Bild traf zu |

Kein Tipp freigegeben (alle fünf mit ⚠️).

Bild und tragende Zahlen (aus der Analyse, Stand vor dem Anpfiff; amtliche Aufstellungen noch offen):

- **Nr. 1:** Norwich hat auswärts Ball und bessere xG (1,77 bei 1,35 dagegen), Blackburn gewinnt zu Hause trotzdem meist (6 von 9) und trifft dort immer. Over 2.5 in beiden passenden Spalten 78 %; xG für 1,57 und 1,77. Dagegen: Blackburns Heimspiele meist genau drei Tore (Tore beider Teams 2,78, Over 3.5 11 %), Norwich dreimal 1:1 in Folge; Norwich ohne Cheftrainer und Mattsson, Blackburn mit Interimstrainern.
- **Nr. 2:** Kein Team hat das Spiel in der Hand; Millwall in der Krise (L10 7 Niederlagen), zu Hause aber mit Chancen (xG 1,55, SoT 4,78); Sheffield United trifft seit zehn Spielen immer. Sheffield United BTTS auswärts 78 %, Millwall L10 zu null 0 %; Tanganga (Rang 2) fehlt Sheffields Abwehr gesperrt. Dagegen: Millwall zu Hause BTTS 33 %, in 6 von 9 Heimspielen traf nur ein Team.
- **Nr. 3:** Zwei Ballbesitz-Teams; BTTS in beiden passenden Spalten 67 %, ohne eigenes Tor und zu null je 22 %, xG für 1,92 und 1,73; QPR fehlen vier Verteidiger (drei bestätigt). Dagegen: beide lassen wenige SoT zu, Wolves' Abwehr in Form, QPR gegen die obere Hälfte 2-4-4.
- **Nr. 4:** Swansea zu Hause dicht (5 Gegentore in 9, aber xG dagegen 1,31), Bolton auswärts offen (Tore beider Teams 3,44); seit Swanseas Trainerwechsel 4 Spiele, alle Over. Over 2.5 Bolton auswärts 67 %, L10 70 % und 80 %, Bolton auswärts Gegentore 1,78. Dagegen: Swansea zu Hause Tore beider Teams 2,33; News sprechen eher für den Heimsieg.
- **Nr. 5:** Barcelona hat Ball und Spiel, Over 2.5 100 % in allen Spalten, L10 3,2 Tore pro Spiel; City trifft in der Champions League immer, Over gesamt 80 %. Dagegen: gepaart mit den xG dagegen (1,05 und 0,76) nur Torniveau der Liga; City zuletzt 1:1, 2:0, 2:2, 2:2, 1:1.

Auswertung (09.12.2026, 06:05 UTC, mit den Spieldaten von FootyStats; die Endstände stimmen mit den am
08.12. von API-Football übernommenen überein):

- **Stand:** 4 von 5 richtig. Freigegebene Tipps (ohne ⚠️): keine. Tipps mit ⚠️: 4 von 5 richtig.
- **Bilanz (1 Einheit je Tipp):** +1,31 – alle fünf mit ⚠️.
- **Nr. 3 – falsch · Bild richtig – Ergebnis gegen die Chancen.** Spiel: xG 1,38 : 1,34, Schüsse 12 : 12,
  Schüsse aufs Tor 4 : 4, Tor in der 81. Minute. Ein enges Spiel mit Chancen für beide, wie beschrieben;
  Queens Park Rangers blieb mit xG 1,38 und 4 Schüssen aufs Tor ohne Tor. Eingetreten ist der im Bild
  genannte andere Verlauf (der Gast gewinnt ohne Gegentor). Queens Park Rangers’ xG lag beim Wert gegen
  die obere Tabellenhälfte (1,28), nicht beim Heimwert (1,92) – das stand im Dagegen und im ⚠️. Keine Lehre.
- **Nr. 1 – richtig · Glück.** Spiel: xG 1,01 : 1,11 (zusammen 2,12 – berechnet; Liga Ø Tore 2,85), Schüsse
  7 : 9, Schüsse aufs Tor 4 : 3 – vier Tore aus sieben Schüssen aufs Tor. Das Bild sagte „Chancen entstehen
  auf beiden Seiten“ (xG für 1,57 und 1,77); das Spiel hatte wenige. Nach den Chancen lief der andere
  Verlauf (eng, höchstens zwei Tore). Im Topf dagegen, genannt und im ⚠️: Blackburn lässt zu Hause wenige
  Schüsse aufs Tor zu (3,33), Over 3.5 zu Hause 11 %, Norwich dreimal 1:1 in Folge. Fall in der Lernliste;
  aus „Glück“ entsteht keine Lehre.
- **Nr. 2 – richtig · Bild traf zu (Verlauf anders).** Spiel: xG 0,81 : 2,01, Schüsse aufs Tor 2 : 7,
  Ballbesitz 39 : 61 %. Beide trafen, wie getippt, und Sheffield United hatte die Chancen dafür. Anders als
  im Bild hatte Sheffield United Ball und Spiel; Millwall traf zweimal aus zwei Schüssen aufs Tor und blieb
  unter seinen Heimwerten (xG für 1,55, Schüsse aufs Tor 4,78); Sheffield United traf erst in der 84. und
  90+3. Minute.
  **Nachtrag 09.12.2026 – News falsch:** Der Tipp-Satz nannte „Tanganga fehlt gesperrt (bestätigt)“. Laut
  Aufstellung und Einsatzdaten von API-Football (Spiel 1563313) stand Tanganga in der Startelf und spielte
  90 Minuten. Die Sperre stand auf zwei Presse-Quellen (The Star als Suchauszug, Sports Mole vom 06.12.),
  nicht auf einer Quelle von Verein oder Verband; die Länge der Sperre war als „nicht geprüft“ vermerkt.
  Der Tipp ging trotzdem auf. Gefunden beim Abgleich aller News vom 08.12. mit den Aufstellungen → Lehre 4.
- **Nr. 4 – richtig · Bild traf zu (Verlauf anders).** Spiel: xG 1,48 : 1,49 (zusammen 2,97 – berechnet),
  Schüsse aufs Tor 2 : 6, Ballbesitz 69 : 31 %. Die Chancen für drei Tore waren da. Anders als im Bild
  gewann Bolton; Swansea traf nur per Elfmeter in der 88. Minute – „Swansea trifft mehrfach“ traf nicht zu.
- **Nr. 5 – richtig · Bild traf zu** (xG 1,64 : 1,22, Schüsse aufs Tor 6 : 6, Ballbesitz 58 : 42 %).
- **Lehre 1** lag bei Nr. 3 vor (sprach für Over 2.5 oder BTTS Ja): Der Tipp BTTS Ja verlor gegen die
  Chancen – das zählt nicht gegen die Lehre. Bei Nr. 4 (sprach für Over 2.5) lag sie richtig.

## Stand über alle Tipps

Wird mit jeder Auswertung fortgeschrieben (`spielbild/bilanz.py` rechnet ihn aus dem Protokoll). Stand 09.12.2026, nach Batch 1, 3 und 4:

- **Alle Tipps:** 15, davon 9 richtig · Bilanz −0,84 Einheiten.
- **Freigegebene Tipps (ohne ⚠️):** 1, davon 0 richtig · Bilanz −1.
- **Tipps mit ⚠️:** 14, davon 9 richtig · Bilanz +0,16.

**Nachtrag 09.12.2026 – zweite xG-Quelle.** Seit dem 09.12. liest die Auswertung die xG aus zwei Quellen
(FootyStats und API-Football); „Bild richtig – Ergebnis gegen die Chancen“ gilt nur, wenn beide es zeigen.
Die sechs falschen Tipps und der Glückstreffer nachgeprüft (Summen berechnet):

| Batch · Nr. | Spiel | Tipp | xG FootyStats (Summe) | xG API-Football (Summe) | Liga Ø Tore | Einordnung bisher | Einordnung jetzt |
|---|---|---|---|---|---|---|---|
| 1 · 1 | Troyes – Lyon | Under 2.5 | 1,8 : 1,22 (3,02) | 1,57 : 1,55 (3,12) | 2,94 | Bild falsch | Bild falsch – beide Quellen über dem Ligaschnitt |
| 1 · 3 | Marseille – Nice | Over 2.5 | 1,97 : 1,27 (3,24) | 1,89 : 0,82 (2,71) | 2,94 | Bild richtig – Ergebnis gegen die Chancen | **unklar** – eine Quelle darüber, eine darunter |
| 3 · 1 | Aston Villa – PSG | Over 2.5 | 2,25 : 1,26 (3,51) | 1,86 : 1,86 (3,72) | 3,34 | Bild richtig – Ergebnis gegen die Chancen | bleibt – beide darüber |
| 3 · 4 | Roma – Sporting CP | Over 2.5 | 1,42 : 1,35 (2,77) | 0,94 : 1,41 (2,35) | 3,34 | Bild falsch | Bild falsch – beide klar darunter |
| 3 · 5 | Manchester United – RB Leipzig | Over 2.5 | 1,08 : 2,75 (3,83) | 1,26 : 2,32 (3,58) | 3,34 | Bild richtig – Ergebnis gegen die Chancen | bleibt – beide darüber |
| 4 · 3 | Queens Park Rangers – Wolverhampton | BTTS Ja | 1,38 : 1,34 (2,72) | 1,5 : 1,05 (2,55) | 2,85 | Bild richtig – Ergebnis gegen die Chancen | bleibt – in beiden Quellen hatte QPR (ohne Tor) die Chancen für ein Tor |
| 4 · 1 | Blackburn Rovers – Norwich City | Over 2.5 (richtig) | 1,01 : 1,11 (2,12) | 0,83 : 1,15 (1,98) | 2,85 | Glück | Glück – beide klar darunter |

Stand der falschen Tipps damit: 6, davon 3 Pech, 2 Bild falsch, 1 unklar (vorher 4 Pech, 2 Bild falsch).
In 6 der 15 Spiele lag nach den beiden Quellen eine andere Seite nach xG vorn (Schalke – Dortmund,
Aston Villa – PSG, AEK Athens – Galatasaray, Napoli – Club Brugge, Roma – Sporting CP, Millwall – Sheffield
United); bei Elversberg – Stuttgart nennt API-Football 4,58 : 3,28 gegen 2,58 : 2,06 bei FootyStats.
