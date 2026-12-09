# Bet Builder Matrix – Fußball

Ein Programm, das aus einem Spiel einen Bet-Builder-Zettel mit 2 bis 6 Legs baut – nach den Regeln der
Vorlage „The Bet Builder Matrix Suite – Football Edition“ (PDF des Nutzers, 09.12.2026).

**Der Unterschied zur Vorlage:** Die Vorlage ist ein Prompt. Sie verlangt von einem Sprachmodell
Trefferquoten, Spielprotokolle und Prüfungen, die es ohne Daten nur behaupten kann. Hier rechnet ein
Programm jede Zahl aus zwei Datenquellen (API-Football und FootyStats), zeigt das Protokoll Spiel für
Spiel und sperrt alles, was sich nicht belegen lässt. Fehlt etwas, steht „fehlt“ – nichts wird geschätzt,
außer wo es ausdrücklich „geschätzt“ heißt (Quoten von Nebenlinien).

**Was das Programm nicht kann:** Es kennt weder die Zukunft noch die echte Quote des Bet Builders – die
steht nur in der App des Buchmachers. Eine Trefferquote aus 10 Spielen ist keine Wahrscheinlichkeit, und
das Confidence Rating ist keine Gewinnchance. Ob das System Geld bringt, zeigt allein das Protokoll
(`matrix/protokoll.md`) über viele Zettel.

---

## Ablauf (für Claude – jedes Mal genau so)

### 1. Die fünf Fragen

Verlangt der Nutzer einen Bet Builder und die Vorgaben fehlen, wird nichts analysiert. Die Antwort
bestätigt kurz und stellt genau diese fünf Fragen:

1. Für welchen Buchmacher soll die Matrix heute bauen? (z. B. Bet365, Betano, bwin, Tipico …)
2. Wie viele Legs soll der Bet Builder haben? (2 bis 6)
3. Welche Mindest-Trefferquote in Prozent sollen die Legs über die letzten 10 Spiele haben? (z. B. 70, 80)
4. Wie viele Spieler-Props mindestens und höchstens? (z. B. 1–2, 0–0 oder „alle“)
5. Welche Ziel-Quote soll der fertige Zettel haben? (z. B. 2.00–4.00)

Die Antworten gelten als **Buchmacher**, **Legs**, **Mindest-Trefferquote**, **Prop-Grenzen** und
**Ziel-Quote** für den Rest der Sitzung. Danach wird nach dem Spiel gefragt. Nennt der Nutzer Vorgaben
und Spiel gleich mit, entfallen die Fragen.

### 2. Spiel finden

    python3 matrix/matrix.py spiele 2026-12-13 arsenal

Die erste Spalte ist die Spielnummer. Mehrere Treffer: Wettbewerb und Anstoßzeit mit dem Nutzer
abgleichen – ein ähnlicher Name ist ein anderes Spiel (U21, Frauen, zweite Mannschaft).

### 3. Zettel bauen

    python3 matrix/matrix.py zettel 1557507 --buchmacher Bet365 --legs 5 --sr 80 --props 1-2 --quote 2.5-4.0

Das Programm baut den Topf aus beiden Quellen, prüft jede Linie gegen alle Regeln (unten), wählt die
Legs und eskaliert bis zur Quoten-Untergrenze. Ergebnis: `ausgabe/matrix/<Nummer>/zettel_<Runde>.md`
(der Zettel), `kandidaten.md` (alle bestandenen Linien und alle, die trotz Trefferquote gesperrt sind,
mit Grund), `topf.json` (Rohdaten).

### 4. Gegenrechnung – immer, vor der Ausgabe

    python3 matrix/pruefung.py 1557507

Rechnet jedes Leg auf einem anderen Weg noch einmal (frische Abrufe, andere Endpunkte, eigene Zählung)
und prüft die Vorgaben. Steht dort eine **ABWEICHUNG**, wird der Zettel nicht ausgegeben, sondern die
Abweichung dem Nutzer gezeigt. Einzige Ausnahme: „Quoten-Untergrenze“ – die steht dann schon als ⚠️ im
Zettel und wird dem Nutzer so gesagt.

### 5. Ausgabe im Chat

Der Text aus `zettel_<Runde>.md` wird **unverändert** in den Chat gegeben – als normaler Text mit
Überschriften, Trennlinien und Aufzählungen, **nie in einem Codeblock**. Darunter eine Zeile mit dem
Ergebnis der Gegenrechnung. Keine Zahl, kein Spielername, keine Einschätzung aus dem Gedächtnis dazu.

Steht im Zettel **NICHT FREIGEGEBEN**, wird das genau so gesagt – mit den drei Auswegen: mehr Legs,
niedrigere Ziel-Quote, niedrigere Mindest-Trefferquote. Welcher, entscheidet der Nutzer. Nie wird ein
Leg ergänzt, das die Filter nicht besteht.

### 6. Echte Quote

Der Nutzer baut den Zettel in der App nach und nennt die Gesamtquote, die dort steht – und jede Linie,
die es dort nicht gibt.

    python3 matrix/matrix.py quote 1557507 2.85

- Quote ab der Untergrenze: Der Zettel kommt ins Protokoll.
- Quote darunter: Das Programm zieht die nächste geprüfte Stufe (Mikro-Eskalation) und gibt den neuen
  Zettel aus; der Nutzer liest die Quote erneut ab.
- Linie in der App nicht vorhanden: `redo` (unten), oder der Nutzer nennt die nächste Linie, die es gibt –
  sie wird nur genommen, wenn sie in `kandidaten.md` unter „Bestanden“ steht.

### 7. REDO

Schreibt der Nutzer „REDO“ (oder will tauschen):

    python3 matrix/matrix.py redo 1557507

Der Topf wird neu aus den Quellen gebaut, alle bisher benutzten Märkte (Team/Spieler + Statistik) sind
gesperrt, die Vorgaben bleiben. Danach wieder Gegenrechnung und Ausgabe.

### 8. Kurz vor dem Anpfiff

    python3 matrix/matrix.py aufstellung 1557507

Holt Aufstellung, Ausfälle, Schiedsrichter und Quoten frisch und prüft jedes Leg des letzten Zettels
erneut. Innerhalb von 60 Minuten vor dem Anpfiff sind Spieler-Props ohne bestätigte Startelf gesperrt.
Fällt ein Leg durch: `redo`.

### 9. Auswerten

    python3 matrix/matrix.py auswerten

Für jeden offenen Zettel des Protokolls, dessen Spiel beendet ist: Ergebnis je Leg aus API-Football,
gegengeprüft mit FootyStats; Bilanz in Einheiten (1 Einheit je Zettel, Quote = die gemeldete echte
Quote). `matrix/protokoll.json` und `matrix/protokoll.md` werden nach jeder Abgabe und jeder Auswertung
committet.

---

## Die Regeln der Vorlage und ihre Umsetzung

Die Kürzel stehen in den Sperrgründen der Ausgabe.

| Nr. | Regel der Vorlage | Umsetzung im Programm |
|---|---|---|
| R1 | Leg Limit: genau die verlangte Zahl, 2 bis 6 | Eingabe außerhalb 2–6 wird abgelehnt. Bestehen weniger Linien alle Filter, steht der Zettel als „nicht freigegeben“ da – er wird nie aufgefüllt. |
| R2 | Player Prop Bounds: Minimum und Maximum einhalten | `waehle` nimmt nie mehr Props als das Maximum und hält Plätze für das Minimum frei; auch beim Tauschen. |
| R3 | Mindest-Trefferquote über die letzten 10 Pflichtspiele, für jedes Leg | Gezählt Spiel für Spiel. Die Trefferquote eines Legs ist das **schwächste** der beteiligten Protokolle (siehe „Trefferquote“). |
| R4 | Gleichgewichtung: keine Marktart wird bevorzugt | Die Reihenfolge der Auswahl kennt nur Trefferquote, Sicherheitsabstand, Beleg-Stufe – nie die Art des Marktes. |
| R5 | Quoten-Untergrenze; Mikro-Eskalation nur mit geprüften Linien | Erst die sichersten Linien, dann Stufe um Stufe höher (das Leg mit der höchsten Trefferquote zuerst), dann Tausch gegen andere geprüfte Märkte – bis der Richtwert die Untergrenze erreicht. Reicht es nicht: „nicht freigegeben“. |
| R6 | Kader- und Aufstellungs-Pflicht | Spieler muss im aktuellen Kader stehen, darf nicht auf der Ausfall-Liste stehen (auch „fraglich“ sperrt), und muss – sobald die Aufstellung da ist – in der Startelf stehen. Unter 60 Minuten vor Anpfiff ohne Aufstellung: gesperrt. |
| R7 | REDO: ganz neuer Zettel aus anderen Märkten | Topf neu, alle bisherigen Märkte gesperrt, Vorgaben unverändert. |
| R8 | Confidence Rating 0–100 als Rechnung | Offene Formel, siehe unten. |
| R9 | Daten-Handshake: zwei unabhängige Quellen, Protokoll Spiel für Spiel; bei Widerspruch oder Unklarheit sperren | Drei Beleg-Stufen, siehe unten. Widersprechen sich die Quellen in einem Spiel so, dass die Linie anders ausfällt: gesperrt. |
| R10 | Over 1.5 nur mit 90 % oder mehr, sonst zurück auf Over 0.5 | Jede Over-1.5-Linie unter 90 % ist gesperrt; die Over-0.5-Linie desselben Marktes steht als eigener Kandidat bereit. |
| R11 | Spielverlauf-Falle: beim klaren Favoriten keine Tackle-/Foul-Props, beim klaren Außenseiter keine Schuss-Props | Favorit = Siegchance ab 70 % (aus den 1X2-Quoten, Marge herausgerechnet) oder erwarteter Ballbesitz ab 70 %. |
| R12 | Tor-Kopplung: Spieler-Props an gewählte Tor-Linien anpassen | Ein Spieler-Prop muss seine Trefferquote auch in genau den Spielen halten, in denen die gewählte Tor-Linie traf (mindestens 3 solche Spiele). Sonst fliegt er raus, und es wird neu gewählt. |
| R13 | Team-Ecken nur bei hoher Flankenzahl (> 18) und schwacher Klärung des Gegners | **Daten fehlen in beiden Quellen** → Team-Ecken sind gesperrt. Ecken des ganzen Spiels sind davon nicht betroffen. |
| R14 | Wechsel-Deckel: in den letzten 5 Startelf-Einsätzen mehr als einmal vor der 75. Minute raus → Stufe runter oder weg | Das Leg ist nur erlaubt, wenn auch die nächsthöhere Linie die Mindest-Trefferquote hält (eine Stufe Sicherheitsabstand). |
| R15 | Pokal-Isolation: im Pokal nur Daten aus dem Wettbewerb und dem direkten Vergleich | Im Pokal zählen nur Spiele dieses Wettbewerbs (bis zwei Saisons zurück). Oft gibt es dort keine 10 Spiele – dann gibt es keinen Zettel. In der Liga zählen nur Ligaspiele dieses Wettbewerbs. |
| R16 | Minuten-Untergrenze: letzte 3 Startelf-Einsätze, unter 65 Minuten → raus | Zusätzlich muss der Spieler in mindestens 3 der letzten 5 Spiele seines Teams in der Startelf gestanden haben. |
| R17 | Rückkehr nach Verletzung: 3+ Spiele gefehlt in den letzten 30 Tagen → erst nach 2 vollen Spielen wieder | Der Grund des Fehlens steht nicht in den Daten – jedes Fehlen im Spieltagskader zählt (strenger als die Vorlage). Voll = 90 Minuten. |
| R18 | Dead Rubber: steht für ein Team nichts mehr auf dem Spiel → keine offensiven Spieler-Meilensteine, oder Spiel auslassen | Rechnerisch: Der Tabellenplatz kann sich nicht mehr ändern. Dann sind Schuss-Props über 0.5 gesperrt, das Rating verliert 10 Punkte, und die Ausgabe rät zum Auslassen. |
| R19 | Kantersiege: aufgeblähte Trefferquoten und Kantersieg-Gefahr heute | Bricht die Trefferquote ohne Siege mit 3+ Toren Abstand unter den Mindestwert: gesperrt. Siegchance des Favoriten ab 80 %: seine Spieler-Props brauchen eine Stufe Sicherheitsabstand. |
| R20 | H2H-Deckel: in mehr als der Hälfte der letzten 3 direkten Spiele verfehlt → raus | Die letzten 3 direkten Pflichtspiele (ohne Testspiele); bei Spielern nur die, in denen er für dieses Team auflief. |
| R21 | Eröffnungslinie gegen aktuelle Linie | **Eröffnungsquote fehlt in beiden Quellen.** Ersatz: Jede Quote wird gegen den ersten Abruf dieses Spiels geprüft (mehr als 10 % gefallen → gesperrt) und gegen den Median der anderen Buchmacher (mehr als 7 % darunter → gesperrt). |
| R22 | Schiedsrichter und Umfeld | Schiedsrichter-Index aus seinen letzten 10 Spielen im Wettbewerb (Karten je Spiel, Fouls je Karte, Faktor zum Ligaschnitt). Karten-Linien des Spiels müssen auch in seinem Protokoll halten; Team-Karten sind gesperrt, wenn er klar milder (Over) oder strenger (Under) pfeift. Ohne angesetzten Schiedsrichter: Karten-Linien gesperrt. Ruhetage gehen ins Rating; **Wetter und Reise fehlen** (keine Quelle). |

### Trefferquote

- **Linie des ganzen Spiels** (z. B. Ecken Over 9.5): Sie muss in den letzten 10 Spielen von Team A
  **und** in den letzten 10 von Team B halten. Die schwächere Zahl ist die Trefferquote.
- **Linie eines Teams** (z. B. Team A Tore Over 0.5): das eigene Protokoll **und** das, was der Gegner
  in seinen letzten 10 Spielen zugelassen hat (bei Toren, Ecken, Schüssen, Schüssen aufs Tor).
- **Ergebnis** (Sieg, Doppelte Chance): das Protokoll beider Teams – „A gewinnt“ heißt: A hat gewonnen
  **und** B hat verloren.
- **Meiste Ecken/Schüsse**: A hatte mehr als sein Gegner **und** B weniger als seiner.
- **Spieler**: seine letzten 10 Einsätze (mindestens 1 Minute) in diesem Wettbewerb für dieses Team.

### Beleg-Stufen (Daten-Handshake)

| Stufe | Bedeutung | Märkte | Standard |
|---|---|---|---|
| A | Beide Quellen ergeben in jedem der 10 Spiele dasselbe | Tore, Ecken, Karten, Schüsse, Schüsse aufs Tor, Ergebnis, Meiste … | erlaubt |
| B | Spielerwert nur aus API-Football; die Summe aller Spieler des Teams wird gegen den Teamwert von FootyStats gehalten, eine Abweichung dem Spieler voll abgezogen | Spieler: Schüsse, Schüsse aufs Tor, Fouls begangen | erlaubt, −2 im Rating |
| C | Eine Quelle, keine Gegenprobe | Tackles, Fouls gezogen, Freistöße, Einwürfe | gesperrt |

Messung am 09.12.2026 (40 Premier-League-Spiele): Teamwerte beider Quellen gleich bei Toren, Ecken,
Fouls 80/80, Schüssen 78/80, Schüssen aufs Tor 79/80, Gelben Karten 76/80. Die beiden Anbieter können
denselben Datenlieferanten haben – der Abgleich fängt also vor allem Zuordnungs- und Abruffehler, nicht
jeden Fehler in den Daten selbst.

Spieler-Schüsse: API-Football zählt geblockte Schüsse beim Spieler meist nicht mit, Buchmacher meist
schon. Die Trefferquote ist dadurch eher zu niedrig als zu hoch.

### Confidence Rating

60 Punkte Trefferquoten (Schnitt der Legs) + 10 Schiedsrichter (voll, wenn kein Karten-/Foul-Leg
betroffen ist; sonst nach seinem Protokoll; 0, wenn er nicht feststeht) + 10 Umfeld (je Team 3 Punkte ab
3,5 Ruhetagen, 1,5 ab 2,5; Wetter 4 Punkte – fehlt, also 0) + 20 Struktur (10 direkter Vergleich,
10 Sicherheitsabstand = Trefferquote eine Stufe höher) − Abzüge (Stufe B −2 je Leg, Stufe C −5,
Kantersieg-Gefahr −5, Dead Rubber −10). Die Zeilen stehen in jeder Ausgabe.

### Quoten

Die APIs liefern Einzelquoten des Buchmachers für Hauptlinien, nicht die Quote des Bet Builders.

- **Richtwert** = Produkt der Einzelquoten. Der Buchmacher rechnet zusammenhängende Legs anders – die
  echte Quote liegt meist darunter. Deshalb Schritt 6.
- **(geschätzt)**: Für Nebenlinien wird die Quote aus der nächsten Hauptlinie desselben Marktes
  abgeleitet (Poisson, gleiche Marge).
- **(anderer Buchmacher)**: Führt die API den Buchmacher nicht, dient der Median der anderen als Richtwert.
- Spieler-Quoten aus der API sind nur für Schüsse und begangene Fouls zuverlässig zuordenbar.
- Kartenzählung (Gelb-Rot, Karten für die Bank) regelt jeder Buchmacher anders – in der App prüfen.

---

## Einstellungen (`matrix/einstellungen.json`)

Wo die Vorlage keine Zahl nennt, steht hier eine Auslegung. Geändert wird nur auf Wunsch des Nutzers.

| Schlüssel | Wert | Bedeutung |
|---|---|---|
| `beleg_erlaubt` | A, B | Welche Beleg-Stufen in den Zettel dürfen. Nur `["A"]` = Vorlage wörtlich (dann gibt es keine Spieler-Props). |
| `gegenseite_pruefen` | true | Team-Linien müssen auch im Protokoll des Gegners halten. |
| `team_ecken_ohne_flankendaten` | false | Auf true: Team-Ecken trotz fehlender Flankendaten zulassen. |
| `karten_ohne_schiedsrichter` | false | Auf true: Karten-Linien auch ohne angesetzten Schiedsrichter. |
| `sr_min_spiele`, `sr_streng_faktor`, `sr_milde_faktor` | 5 / 1.2 / 0.8 | Schiedsrichter: ab wie vielen Spielen sein Protokoll zählt; ab wann er als streng/milde gilt. |
| `favorit_siegwahrscheinlichkeit`, `favorit_ballbesitz` | 0.70 / 70 | R11. |
| `blowout_siegwahrscheinlichkeit`, `blowout_tordifferenz` | 0.80 / 3 | R19. |
| `minuten_untergrenze`, `wechsel_vor_minute`, `stamm_starts_von_5`, `voll_minuten` | 65 / 75 / 3 / 90 | R14, R16, R17. |
| `quote_gefallen_anteil`, `quote_unter_markt_anteil` | 0.10 / 0.07 | R21. |
| `quoten_puffer` | 0.0 | Um wie viel der Richtwert über der Untergrenze liegen soll, bevor die Eskalation aufhört. |
| `linien` | Spannen | Welche Linien je Markt geprüft werden. |

---

## Prüfungen des Programms

1. **Regeltests** – `python3 -m unittest discover -s matrix/tests -v`: jede Regel an erfundenen, genau
   bekannten Daten (kein Netz). Nach jeder Änderung am Code.
2. **Gegenrechnung** – `python3 matrix/pruefung.py <Nummer>`: jedes Leg des fertigen Zettels auf einem
   zweiten Rechenweg. Nach jedem Zettel (Schritt 4).
3. **Probelauf** – `python3 matrix/rueckblick.py <Liga-Nr.> <Saison> --spiele 20 …`: baut für gespielte
   Spiele den Zettel, wie er vor dem Anpfiff ausgesehen hätte, und zählt die Treffer. Zeigt, ob das
   Programm durchläuft und wie oft es überhaupt einen Zettel freigibt – kein Beweis für Gewinn.
4. **Protokoll** – jede echte Abgabe mit echter Quote, ausgewertet nach dem Spiel. Das ist der einzige
   Maßstab dafür, ob das System trägt.

Probelauf vom 09.12.2026 (Premier League, die letzten 20 Spiele, 5 Legs, 80 %, Props 1–2, Quote
2.5–4.0): 19 Spiele mit Quoten; nur 4 ergaben einen vollständigen Zettel über der Untergrenze, 3 davon
trafen; 19 von 20 einzelnen Legs trafen. Vier Zettel sagen nichts über Gewinn – aber: Die Filter und die
Quoten-Untergrenze schließen sich oft gegenseitig aus. Sichere Linien zahlen wenig.

---

## Technik

- **Schlüssel:** FootyStats aus der Umgebung (`APIKEY`), API-Football über den Proxy. Nie ausgeben,
  loggen, in eine Datei schreiben oder committen. `HTTP 417` = Stundenlimit von FootyStats, warten.
- **Kontingent:** Ein Zettel kostet etwa 15 Abrufe bei API-Football und 3 bei FootyStats, die
  Gegenrechnung etwa 40. Der Zwischenspeicher liegt in `ausgabe/matrix/cache`.
- **Wettbewerbe:** Es geht jedes Spiel, das API-Football mit Statistik führt. Führt FootyStats den
  Wettbewerb nicht, gibt es keine zweite Quelle – dann besteht kein Leg (Stufe C).
- **Dateien:** `ausgabe/` wird nicht committet. `matrix/protokoll.json` und `matrix/protokoll.md` schon.
- **Branch:** Das Programm liegt auf `bet-builder-matrix` und wird nur auf das Ja des Nutzers nach `main`
  gemergt.
- **Getrennt von Spielbild:** Die Matrix liest nichts aus `spielbild/` und schreibt nichts dorthin.
