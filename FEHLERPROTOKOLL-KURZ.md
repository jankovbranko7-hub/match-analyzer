# Fehlerprotokoll – Kurzfassung für Bearbeiter-Agenten (Hebel 2, Version 1.7.3, Wunsch des Nutzers vom 27.11.2026)

Die Bearbeiter-Agenten lesen statt des vollständigen `FEHLERPROTOKOLL.md` diese Kurzfassung (spart Limit). Claude und die
Prüfer lesen weiter die Vollfassung. Neue Fehler werden immer zuerst in `FEHLERPROTOKOLL.md` eingetragen; ergibt sich daraus eine
neue Lehre, kommt sie hier dazu (Stand: 30.11.2026, Version 1.7.3).

**Zuerst Lehre 18 lesen (Version 1.6):** Sie ändert, was als Grund zählt. Wo eine ältere Lehre von „Rang-2-Block“, „SM-Seite“,
„FS-Seite“ oder Serien als Rang 1 spricht, gilt die Fassung von Lehre 18.

## Fehlerarten (A–N) – beim Schreiben jede gezielt vermeiden

- **A · Liga und alle Wettbewerbe verwechselt** (häufigste): jede Zahl mit Bezug Liga/alle Wb. · gesamt/daheim/auswärts ·
  Team/Spiel. FS-Trends („seit X Spielen“) zählen nur die Liga. Zahlen aus `werkzeuge/datenblatt.py` übernehmen, nicht selbst zählen.
- **B · Gegenangaben unvollständig:** jede Teamnews-Liste (Sports Mole, Länderquelle – Liste und Teamseite) und jeden Rang-2-Wert
  (seit 1.6: Saisonstärke und Chancen; im Europapokal die Blöcke der letzten 6) gegen den Tipp lesen; fehlende/fragliche Angreifer
  beim Team, das treffen soll, immer nennen.
- **C · Sicherster Markt falsch abgewogen:** Rang 3 dreht Rang 1–2 nicht; jede Rang-1–2-Gegenangabe mit „dreht den Tipp: ja/nein,
  weil …“; **erst alle Rang-2-Werte gegen den Tipp lesen** – Teilmengen aus 2–3 Spielen ersetzen sie nicht (seit 1.6 gilt umso mehr:
  viele Spiele vor wenigen).
- **D · „We say“** wird nicht verwendet.
- **E · Vermutung ohne Quelle:** keine Belastung ohne Spieldatum, kein „Derby“ ohne Quellenwort, keine Spielorte/Städte, die nicht
  in der Quelle stehen, kein „Torproblem“, „formstärkstes Team“, „Trainer stellt um“.
- **F · Teamnews-Status falsch gelesen:** nur nach Originalwort (fehlt/fraglich/gesperrt/zurück, sonst „unklar (Wortlaut: …)“);
  „could“, „may“, „likely“, „in contention“, „must vie“, „welcome back“, „unlikely to feature“ sind nicht sicher.
- **G · Fehler der Quelle übernommen:** SM-Artikelangaben (Tabellenplatz, Torjäger, „schlechteste Abwehr“, Serien) gegen
  SM-Tabelle, Spielseite und FS prüfen; SM-Spielseite zeigt nicht ausgetragene Spiele als 0:0.
- **H · Zahl falsch gelesen/gezählt:** „5 von 6“ statt „alle“; Formleisten-Richtung (Artikel alt → neu, Spielseite neu → alt).
- **I · Anteil Team/Spiel verwechselt:** „Team trifft in 80 %“ ≠ „in den Spielen treffen beide in 80 %“.
- **J · Lage-Check unvollständig:** Abstände nach oben, unten und zum Abstiegs-/Relegationsplatz; Trainer-Spielzahl, wenn nicht in
  der Quelle: „nicht in der Quelle“.
- **K · Entscheidungsweg nicht in der Reihenfolge:** Abschnitt genau in der Reihenfolge Schritt 1–8 (mit 4b); Spielbild je Team.
- **L · Direktvergleich (H2H):** nie – auch nicht in Widerlegungen und nicht über Pokalspiele gegen denselben Gegner.
- **M · Eigene Werkzeug- und Formfehler:** Uhrzeit immer mit `TZ=Europe/Berlin date` ablesen; volle Teamnamen.
- **N · Ablauf nicht nach System:** keine Abweichung ohne ausdrückliches Ja des Nutzers.

## Die wichtigsten Lehren aus den Einzelfällen (20.–27.11.)

1. **Regel 7c:** „neu“ nur, wer im letzten Pflichtspiel spielte (Startelf/eingewechselt) und jetzt fehlt/fraglich/gesperrt ist,
   oder wer fehlte und laut Quelle **klar** startet/spielt. **Ungenutzt auf der Bank ≠ fehlte** (Provod 25.11., Manning 27.11.)
   **und ≠ spielte** (seit 1.7.1: fehlt so ein Spieler jetzt oder ist er fraglich → „nicht neu – keine Richtung“; Bernal, Balerdi 29.11.).
   „Will welcome back from suspension“ + nur mögliche Startelf ≠ sicher (Vaessen/Hateboer 27.11.). Eine **unveränderte Elf** ist
   keine Änderung (Rizespor 27.11.). Letzte Einsätze immer über die Aufstellungen (das Werkzeug macht das), nie über das veraltete
   FS-Feld „letzter Einsatz“.
2. **Regel 7b:** Positionen aus den FS-Spielerdaten suchen – auch normalisiert (Sonderzeichen, andere Schreibweise: Mayor/Major,
   Šturm); erst dann „Position nicht in der Quelle – keine Richtung“.
3. **„Ohne Tor“ nie gegen Über/Unter 2,5 ohne Spielstände** – ein 0:3 liegt über 2,5 (viermal passiert).
4. **Unter 2,5:** feste Gegenangabe „Team mit mehrfach 3+ eigenen Toren in den letzten 6“ mit Spielständen – seit 1.7.1
   festgelegt: letzte 6 **aller Wettbewerbe**, ebenso bei der Favoriten-Bedingung für Über 2,5; bei klarem Favoriten
   immer für den Favoriten nennen (Schritt 4b).
5. **Widerlegung mit Spielort-Werten:** Bezug „daheim“/„auswärts“ immer nennen; Heim-Zu-null-Spiele widerlegen keine
   Auswärts-Gegenangabe (Levante 23.11., Marítimo 27.11.).
6. **Tabellenplätze der Gegner** gehören zum Baustein (d) Gegnerstärke – nicht mit der Form der letzten 6 vermischen.
7. **Kennzeichnung:** Die Teamnews-Seite ist Rang 1 – nie mit Form oder Saisonwerten begründen;
   „beide einig“ nur, wenn auch die Zahlen-Seite (Rang 2) zum Tipp zeigt (Fassung 1.6: Lehre 18).
8. **Europapokal:** Datenblatt-Feld 4 immer mit allen drei Rang-2-Blöcken (letzte 6 alle Wb., alle Spiele der Ligaphase, letzte 6
   der Heimliga); Spielertore ohne Qualifikation.
9. **Abweichung SM ↔ FS:** genau sagen, was welche Quelle belegt; als Grund nur, was beide gleich zeigen.
10. **Korrekturen immer im ganzen Abschnitt suchen und ersetzen**, nicht nur an der genannten Stelle (dreimal passiert).
11. **Version 1.4:** Kräfteverhältnis (4b) vor dem Spielbild; bei „klarer Favorit“ kein Beide treffen – Ja, Über 2,5 nur, wenn der
    Favorit allein mehrfach 3+ Tore schoss; Vorrang Sieg-Markt; „Spielen: ja“ nur bei „beide einig“ – **seit 1.7.3 nie bei
    einem Tipp auf „Beide treffen“ – weder Ja (seit 1.7.2) noch Nein** („Spielen: nein – nur Beobachtung (Beide treffen – Ja)“
    bzw. „… (Beide treffen – Nein)“; Tipp und Kennzeichnung bleiben, kein Ausweichen auf einen anderen Markt).
    (Bis 1.5 musste dafür auch die Lage zum Favoriten zeigen; seit 1.6 reicht „klarer Favorit“ ohne drehende Gegenangabe.)
12. **Version 1.4.1 – feste Sätze:** In 4b je Baustein (seit 1.6: Tabelle, xG-Differenz der Saison, Tordifferenz der Saison,
    Gegnerstärke; im Europapokal Tabelle, letzte 6 alle Wb., letzte 6 Liga, Gegnerstärke) und für den
    Spielort „zeigt zu: Heim / Gast / keinem – weil …“; im Zweifel „keinem“; „klarer Favorit“ nur, wenn alle vier zum selben Team
    zeigen und der Spielort nicht zum anderen. In Schritt 8 „SM-Seite zeigt: … / FS-Seite zeigt: …“; „beide einig“ nur, wenn beide
    „zum Tipp“ lauten (seit 1.6 braucht die Teamnews-Seite keinen eigenen Rang-1-Fakt mehr – Lehre 18). Muster: `MUSTERFAELLE.md`.
13. **Pokalspiele gegen Unterklassige** (z. B. 6:1 gegen einen Viertligisten) zählen nicht für „mehrfach 3+ eigene Tore“ – weder
    für die Über-2,5-Bedingung des Favoriten noch für die feste Unter-2,5-Gegenangabe; Spielklasse mit Quelle belegen.
14. **Werkzeug-Meldungen nie übergehen:** Jede Zeile „Abweichungen SM ↔ FS“, „Hinweise zur Zuordnung“ und „ACHTUNG Regel 7c“ aus
    `datenblatt.py` klären und im Abschnitt vermerken. War das letzte Pflichtspiel ein nationales Pokalspiel, gilt für „neu oder
    nicht“ der SM-Artikel, nicht die FS-Aufstellung des Spiels davor.
15. **Schattentipp (Merkmal 12)** ist nur eine Auswertungszeile – er ändert den Tipp nicht und wird nicht als Grund verwendet.
16. **Version 1.5 – Regel 7e (Zweitquelle Teamnews):** `teamnews2.py` aufrufen; Rang-1-Grund oder -Gegenangabe nur, wenn Sports Mole
    **und** die Länderquelle den Spieler führen (bei verschiedenem Status der schwächere); sonst „nicht bestätigt – keine Richtung“.
    Die Sammelseite (Sportsgambler) bestätigt nichts und widerlegt nichts. Eine nicht bestätigte Angabe, die gegen den Tipp spräche
    → Teamnews-Seite „nicht eindeutig“ → „geteilt“ → „Spielen: nein – Teamnews nicht bestätigt“. Team-Zuordnung des Werkzeugs immer
    lesen („Team dort …“) – „Inter“ ist nicht „Milan“. Keine Länderquelle oder ausgefallen: nur Sports Mole, offen vermerken.
17. **Lehren vom 28.11.:** (a) Spieler bei `datenblatt.py` und `teamnews2.py` immer mit **vollem Namen** übergeben – ein einzelner
    Name kann einen Vornamen treffen („Joseph“ → Joe Rodon); jede Zeile „ZUORDNUNG PRÜFEN“ klären. (b) Eine **mögliche oder
    unveränderte Startelf ist nie ein Rang-1-Grund** – auch nicht nebenbei im Spielbild, in Schritt 6, 7 oder 8 (zweimal passiert).
    (c) **Serien beider Teams gleich behandeln** – seit 1.6 heißt das: beide mit „keine Richtung (1.6)“, keine als Grund oder
    Gegenangabe. (d) „in the treatment room“
    ist kein Listenwort → „unklar (Wortlaut: …)“. (e) Nicht neue Spieler stehen nicht unter „Rang 1“, sondern unter „nicht als
    Gegenangabe gewertet“. (f) Spiele mit Platzverweis, die als Beleg für Über/Unter 2,5 dienen, mit Minute und Spielstand nennen.
    (g) Zwischendateien nur in den im Auftrag genannten Ordner (voller Pfad).
18. **Version 1.6 (seit 29.11.2026) – was als Grund zählt:**
    (a) **Keine Richtung** aus Serien (sieglos, ungeschlagen, Siege/Niederlagen in Folge, ohne Tor, ohne Gegentor), Dringlichkeit,
    Trainerwechsel, Belastung, Besonderheit – immer nennen, immer mit „keine Richtung (1.6)“, nie als Grund oder Gegenangabe.
    (b) **Rang 2 = Saisonstärke und Chancen** (Werkzeug-Block: Punkte, Tordifferenz, xG-Differenz, xG und Schüsse aufs Tor je Spiel,
    gesamt und am Spielort, mit Platz in der Liga); **Rang 3 = letzte 6, Serien, Tor-Profile.** Werte wörtlich übernehmen.
    (c) **Tor-Märkte nur aus den drei Sätzen T1–T3** (Schritt 5): „viele/wenige Chancen“ bzw. „trifft/trifft nicht“ nur, wenn
    Angriff **und** Abwehr gegenüber klar vom Liga-Schnitt abweichen und xG und Schüsse aufs Tor dasselbe zeigen; sonst „keinem“.
    „Ohne Tor seit 3 Spielen“, „5 von 6 über 2,5“, „zu null in 4 von 6“ sind **kein Grund** („Rang 3 – kein Grund (1.6)“). Es
    bleiben: feste Unter-2,5-Gegenangabe und Favoriten-Bedingung für Über 2,5.
    (d) **Kennzeichnung (Weg B):** Teamnews-Seite „zum Tipp“, wenn nichts Bestätigtes und nichts Unbestätigtes gegen den Tipp
    spricht – ein eigener Grund ist nicht nötig. Bestätigte neue Änderung gegen den Tipp → „woandershin“ → „geteilt“, **auch wenn
    sie den Tipp nicht dreht**. Zahlen-Seite: Sieg-Markt – (a), (b), (c) alle zu diesem Team, (d) und Spielort nicht zum anderen;
    Tor-Markt – was T1–T3 tragen.
    (e) **Europapokal:** Zahlenseite wie in 1.5 (Bausteine (b)/(c) = letzte 6, keine T-Sätze); (a) und die Teamnews-Seite nach
    Weg B gelten auch dort.
    (f) **Ballbesitz** ist kein Grund; Merkmal 16 und 13 trägt Claude ein – seit 1.7.1 auch Merkmal 20 (Quote; Quoten ruft der Bearbeiter nie ab). Merkmale 17 und 18 trägt der Bearbeiter ein.
    (g) **Zweitquelle:** Liste und Teamseite derselben Länderquelle zählen gleich; Fundstelle, Stand und Wortlaut dazuschreiben;
    eine Schlagzeile ist Text – Status aus dem Wortlaut, im Zweifel „unklar“.
    (h) Aus alten Tageslisten (bis 28.11.) keine Begründungsmuster übernehmen.
19. **Lehren aus dem Probelauf zu 1.6 (29.11.):** (a) Vergleichswert für T1–T3 ist der Liga-Schnitt **derselben Lage**
    (Heimteam-Werte gegen den Schnitt der Heimteams, Auswärtsteam-Werte gegen den der Auswärtsteams). (b) Weniger als 5 Spiele am
    Spielort: Der Spielort-Wert zählt nur, wenn der Gesamtwert der Saison dasselbe zeigt. (c) Der „schwächere Angriff“ wird nach
    dem xG der Saison **gesamt** bestimmt (nennt das Werkzeug). (d) Trägt Rang 2 keinen Markt, gibt es trotzdem einen Tipp –
    Zahlen-Seite „nicht eindeutig“, „geteilt“. (e) „Midfielder“ ohne Rollenwort gibt für Tor-Märkte keine Richtung. (f) Das
    Werkzeug-Etikett „bestätigt“ bei `teamnews2.py` heißt nur „Name in beiden Quellen“ – Rückkehr-Meldungen und die Sammelseite
    bestätigen keinen Ausfall; anders geschriebene Namen (SM-Tippfehler) von Hand zusammenführen. (g) Positionen und Rollen nur
    im Wortlaut der Quelle – kein „defensiver Mittelfeldspieler“, wenn FS „Midfielder“ sagt.
20. **Sparplan 2 (seit 29.11.):** (a) Werkzeug-Ausgaben nicht abschreiben – sie sind die Anlage; im Abschnitt steht jede Zahl, auf
    die sich ein Satz stützt, genau so wie in der Anlage (Wert, Platz, Bezug). (b) Jede Warnzeile des Sammelaufrufs klären; bei
    „ABBRUCH“ nicht mit `--trotzdem` weiterarbeiten, bevor die Paarung geklärt ist. (c) Spielernamen übergibst du selbst, mit
    vollen Namen – auch die, die nur die Länderquelle nennt. (d) Unklare Stelle in den Kurzregeln: den Schritt in
    `SPORTSMOLE-CHECK.md` nachschlagen und in der Antwort melden.
21. **Version 1.7 (seit 29.11.) – Weg ohne Vorschau-Text** (Bundesliga, La Liga, Serie A, Premier League, Champions League, Europa
    League): (a) Den Vorschau-Artikel nicht abrufen und nicht lesen – auch nicht „zur Sicherheit“; nichts aus ihm verwenden.
    (b) Über Ausfälle entscheidet die Länderquelle allein; kein „nicht bestätigt“. (c) Die vom Werkzeug übergebenen Spielernamen
    gegen `teamnews.md` lesen – fehlt einer oder ist einer zu viel, melden und mit Stufe 2 nachreichen. (d) Rückkehrer geben keine
    Richtung. (e) Trainer und Besonderheit „nicht erhoben“ – nicht aus dem Gedächtnis ergänzen (Fehlerart E). (f) „UNVOLLSTÄNDIG“
    heißt: erst den Teamnamen der Quelle versuchen, dann `--mit-vorschau` – nie ohne Teamnews weiterarbeiten.
22. **Lehren vom 30.11.:** (a) In Stufe 2 nur Namen aus den Sports-Mole-Teamnews und aus der Länderquelle übergeben – **nicht**
    die, die nur die Sammelseite nennt (sonst falsches Etikett in `teamnews.md`). (b) Abweichung „letzte 6 alle Wb.“ zwischen SM
    und dem FS-Sammelwert: erst `werkzeuge/fs.sh lastx team_id=…` (letzte 5, 6, 10 mit Heim/Auswärts) gegen die SM-Liste legen –
    oft fehlt den SM-Formdaten ein Ligapokal-Spiel; erst dann „nicht klärbar“. (c) Eine Gegenangabe zu einem Spielort-Wert nicht
    vorn mit dem Gesamtwert der Saison widerlegen, wenn dieser großteils aus denselben Spielen besteht – die Gegenseite (Abwehr
    bzw. Angriff des Gegners) nach vorn. (d) Jeden Spieler in einer Widerlegung mit seinem letzten Einsatz nennen. (e) Sätze zu
    früheren Duellen in der Liste „nicht verwendet“ nur benennen, nicht zitieren.
