# Vorlage · Abschnitt einer Paarung in der Tagesliste (Sports-Mole-Check 1.7.3)

Stand Version 1.7.3 (30.11.2026: Tipp „Beide treffen – Ja“ oder „– Nein“ = „Spielen: nein – nur Beobachtung (Beide treffen – Ja)“ bzw. „… (Beide treffen – Nein)“; aus 1.7.1: Merkmal 20 trägt Claude ein); eingerichtet am 28.11.2026, an 1.7 angepasst am 29.11.2026. **Weg ohne Vorschau-Text (Ligen mit Länderquelle):**
Schritt 1 ohne Artikel; Zweitquelle-Zeile „Länderquelle allein“; Feld 5 je Spieler der Länderquelle eine Zeile (Statuswort im
Original, Fundstelle mit Stand, Position, Einsatz im letzten Pflichtspiel, neu / nicht neu); Feld 7 Trainer und Besonderheit „nicht
erhoben – kein Vorschau-Text (1.7)“; Anlage: `abgleich.md`, `teamnews.md`, `datenblatt.md`; Merkmale (14) „Länderquelle allein“,
(15) „entfällt (1.7)“, (19) „nein“. Jeder Bearbeiter schreibt seinen Abschnitt **genau in diesem Aufbau** (Reihenfolge = Entscheidungsweg
1–8 in `SPORTSMOLE-CHECK.md`). **Seit Sparplan 2 (29.11.2026): Die Werkzeug-Ausgaben werden nicht mehr abgeschrieben** – sie liegen als Anlage neben dem
Abschnitt (`paket.py`: `abgleich.md`, `datenblatt.md`, `teamnews.md`, `teamnews-listen.md`). Der Abschnitt enthält die Urteile und
je Satz die Zahlen, auf die er sich stützt, wörtlich aus der Anlage. Richtwert: 15.000–22.000 Zeichen je Paarung (Probelauf 29.11.: 25.000) – knapp
schreiben: in Feld 5 je Spieler **eine** Zeile, in Schritt 6 je Markt höchstens zwei Zeilen, jede Warnzeile ein Satz, nichts
doppelt sagen. Die Punkte 4, 4b, 5 (Sätze T1–T3), 8 und
die Merkmale 10–18 stehen so da wie hier. **Europapokal:** 4b mit (b) letzte 6 alle Wb. und (c) letzte 6 Liga wie bis 1.5, ohne die
Sätze T1–T3, Zahlen-Seite nach 1.5 (Abschnitt „Europapokal“ der Regeln). In `<…>` steht, was einzutragen ist. Musterfälle für die festen Sätze: `MUSTERFAELLE.md`.

```
## <Nr.> · <Anstoß> · <Heim> – <Gast>            (bei Grenzfall: „(Grenzfall)“ auch in der Überschrift)

- **Weg:** <ohne Vorschau-Text (Liga mit Länderquelle) / mit Vorschau-Text (Liga ohne Länderquelle) / mit Vorschau-Text –
  Länderquelle ausgefallen>
- **Anlage:** <Ordner der Anlage; Dateien mit Uhrzeit laut Werkzeug – ohne Vorschau-Text: `abgleich.md`, `teamnews.md`,
  `datenblatt.md`; mit Vorschau-Text zusätzlich `teamnews-listen.md` – nicht abgeschrieben>
- **Schritt 1 – Abrufen:** <SM-Vorschau mit Stand, gehört zu diesem Termin (Tag und Anstoß SM = FS laut Sammelaufruf); die
  SM-Teile vorhanden (ohne Vorschau-Text drei: Spielseite, Tabelle, Torschützen; sonst vier); match_id; was nicht verwendet wurde (H2H-Sätze, Datenanalyse, Quoten, „We say“)>
- **Zweitquelle Teamnews (`teamnews2.py`, Uhrzeit):** <welche Länderquelle, Team dort gefunden; Stand der Liste und der Teamseite
  (Datum, Uhrzeit laut Quelle); je Team: bestätigt (Liste oder Teamseite) / nur Sports Mole / nur Länderquelle; oder „nicht
  verfügbar“ mit Grund>
- **Schritt 2 – Abgleich:** <Ergebnis laut Anlage `abgleich.md` in einem Satz; **jede Warnzeile** beider Stufen des Sammelaufrufs
  („ABWEICHUNG“, „ZUORDNUNG PRÜFEN“, „Hinweise zur Zuordnung“, „ACHTUNG“ …) einzeln – geklärt oder „nicht klärbar“>
- **Schritt 3 – Datenblatt <Heim>**
  1.–4. Tabelle, letzte Spiele, letzter Sieg/letztes Tor/Serien, Zahlen mit Bezug, Saisonstärke und Chancen: **siehe Anlage
     `datenblatt.md`, Block „Datenblatt <Team>“** – nicht abschreiben. Hier nur: <was die Anlage nicht enthält oder was von Hand
     ergänzt/berichtigt wurde – z. B. Pokalspiele ohne Datum, Spielklasse eines Pokalgegners, SM-Tabellenplatz bei Abweichung;
     Europapokal: Heimliga-Block aus `kontext.py`>
  5. **Ohne Vorschau-Text:** <je Spieler der Länderquelle eine Zeile: Statuswort im Original · Fundstelle (Liste / Teamseite /
     Meldung) mit Stand · Position (FS) oder „Position nicht in der Quelle“ · Einsatz im letzten Pflichtspiel · „neu“ / „nicht neu –
     keine Richtung“ / „Status unklar“; die vom Werkzeug übergebenen Namen gegen `teamnews.md` gelesen>
     **Mit Vorschau-Text** – Teamnews nach Originalwort: <fehlt / fraglich / gesperrt / zurück, je Spieler mit englischem Wortlaut, Position mit Quelle
     oder „Position nicht in der Quelle“, Einsatz im letzten Pflichtspiel und „neu“ / „nicht neu – keine Richtung“ (Regel 7c),
     Zweitquelle: „bestätigt (<Länderquelle>: Statuswort im Original, seit wann)“ / „nicht bestätigt – nur Sports Mole“ (Regel 7e);
     eigene Liste „nur <Länderquelle>“ mit Statuswort, seit wann, Position, Einsatz im letzten Pflichtspiel; oder „Zweitquelle
     nicht verfügbar – nur Sports Mole“>
  6. Abweichungen: <aus Schritt 2>
  7. Weitere Fakten: <Trainer, Spiele davor/danach mit Datum, Besonderheit – je mit Quelle oder „nicht in der Quelle“>
- **Schritt 3 – Datenblatt <Gast>** <wie oben>
- **Schritt 4 – Lage <Heim>:** (1) <worum es geht> (2) <Dringlichkeit – keine Richtung (1.6)> (3) <Serien – keine Richtung (1.6)>
  (4) <Schwächung: bestätigte neue Änderungen (7b/7c/7e) mit Richtung; Trainerwechsel, Belastung – keine Richtung (1.6)>
  (5) <Besonderheit – keine Richtung (1.6)>
- **Schritt 4 – Lage <Gast>:** (1) … (5)
- **Schritt 4b – Kräfteverhältnis:**
  - (a) Tabelle zeigt zu: <Heim / Gast / keinem> – weil <Platz, Punkte je Spiel, Abstand>
  - (b) xG-Differenz der Saison zeigt zu: <Heim / Gast / keinem> – weil <Wert je Spiel und Platz in der Liga, beide Teams>
  - (c) Tordifferenz der Saison zeigt zu: <Heim / Gast / keinem> – weil <Wert je Spiel und Platz in der Liga, beide Teams>
  - (d) Gegnerstärke zeigt zu: <Heim / Gast / keinem> – weil <Ergebnisse gegen obere/untere Hälfte beider>
  - Spielort zeigt zu: <Heim / Gast / keinem> – weil <Heim daheim, Gast auswärts>
  - **Einstufung: <klarer Favorit: Team / ausgeglichen / nicht eindeutig>** <bei klarem Favoriten: 3+ eigene Tore des Favoriten
    mit Spielständen; Spiele gegen unterklassige Pokalgegner: „zählt hier nicht“>
- **Schritt 5 – Spielbild <Heim>:** trifft es? <…> · kassiert es? <…> · gewinnt es? <…>
- **Schritt 5 – Spielbild <Gast>:** trifft es? <…> · kassiert es? <…> · gewinnt es? <…>
- **Tor-Märkte aus Chancen (Schritt 5, Zahlen wörtlich aus „Paarung für die Tor-Märkte“):**
  - T1 Heim-Angriff gegen Gast-Abwehr zeigt zu: <vielen Chancen / wenigen Chancen / keinem> – weil <xG und Schüsse aufs Tor des
    Heimteams daheim mit Platz; xG gegen und Schüsse aufs Tor gegen des Gastteams auswärts mit Platz; Liga-Schnitt>
  - T2 Gast-Angriff gegen Heim-Abwehr zeigt zu: <vielen Chancen / wenigen Chancen / keinem> – weil <…>
  - T3 Schwächerer Angriff (<Team>) zeigt zu: <trifft / trifft nicht / keinem> – weil <…>
  (Vergleich je mit dem Liga-Schnitt derselben Lage aus dem Werkzeug; bei weniger als 5 Spielen am Spielort muss der Gesamtwert
  dasselbe zeigen, sonst „keinem“)
- **Spielbild gesamt:** <…>
- **Schritt 6 – Die sechs Märkte** (je Rang 1–2 dafür/dagegen – bestätigte neue Änderungen; Saisonstärke und Chancen –, dann Rang 3
  mit „Rang 3 – kein Grund (1.6)“ bei Tor-Serien und Tor-Profilen; bei klarem Favoriten „nicht erlaubt (4b)“ dazuschreiben):
  - Heimsieg: <…>
  - Auswärtssieg: <…>
  - Beide treffen – Ja: <…>
  - Beide treffen – Nein: <…>
  - Über 2,5: <…>
  - Unter 2,5: <… mit fester Gegenangabe „mehrfach 3+ eigene Tore“ und Spielständen>
- ✅ **Schritt 7 – Tipp: <Markt>.** <Vorrang Sieg-Markt geprüft: ja/nein, weil …> Gründe: <…> Warum nicht die anderen: <…>
  Gegenangaben (Rang 1–2) mit Gegenangaben-Prüfung:
  - <Gegenangabe> → **dreht den Tipp: ja/nein**, weil <…>
- **Schritt 8 – Kennzeichnung: <beide einig / geteilt>.**
  - Teamnews-Seite (Rang 1 – ohne Vorschau-Text: Länderquelle allein; sonst Sports Mole + Länderquelle) zeigt: <zum Tipp /
    woandershin (wohin) / nicht eindeutig> – weil
    <„zum Tipp“: keine bestätigte neue Änderung gegen den Tipp, keine nicht bestätigte Angabe dagegen · „woandershin“: bestätigte
    neue Änderung gegen den Tipp, auch wenn sie ihn nicht dreht · „nicht eindeutig“: nicht bestätigte Angabe gegen den Tipp>
  - Zahlen-Seite (Rang 2 – Saisonstärke und Chancen) zeigt: <zum Tipp / woandershin (wohin) / nicht eindeutig> – weil
    <Sieg-Markt: Bausteine (a)–(c) alle zu diesem Team, (d) und Spielort nicht zum anderen · Tor-Markt: was T1–T3 tragen>
  - **Spielen: <ja / nein – nur Beobachtung / nein – Teamnews nicht bestätigt (Weg mit Vorschau-Text) / nein – Teamnews unklar
    (Weg ohne Vorschau-Text) / nein – nur Beobachtung (Beide treffen – Ja) / nein – nur Beobachtung (Beide treffen – Nein)>**
    (seit 1.7.3: Lautet der Tipp „Beide treffen – Ja“ oder „Beide treffen – Nein“ und ist er „beide einig“, steht hier immer
    „nein – nur Beobachtung (Beide treffen – Ja)“ bzw. „… (Beide treffen – Nein)“; Tipp und Kennzeichnung bleiben)
- **Merkmale:** (1) <Wettart> · (2) <beide einig / geteilt>, <geändert / nicht geändert> · (3) Grenzfall: <ja (welcher Markt
  fast gleich stark) / nein> · (4) Tipp geändert: <ja (ursprünglicher Markt) / nein> · (5) neue Rang-1-Gegenangabe: <ja (wer) / nein> ·
  (6) Rang-2-Blöcke einig: <ja / nein (welcher nicht)> · (7) gegensätzliche Profile: <ja / nein> · (8) Datenlage vollständig:
  <ja / nein (was fehlt)> · (9) zweitbester Markt: <Markt> · (10) Kräfteverhältnis: <klarer Favorit (Team) / ausgeglichen / nicht
  eindeutig>; Tabellenhöher: <Heim / Gast> · (11) Spielen: <ja / nein> · (12) Schattentipp: <Markt> – <gleich / anders wegen
  4b-Ausschluss / anders wegen Vorrang Sieg-Markt> · (14) Zweitquelle: <Länderquelle allein (Weg ohne Vorschau-Text) / bestätigt / weicht ab (wer, was) – Rang 1 betroffen:
  ja/nein / nicht verfügbar> · (15) Ohne Zweitquelle: <entfällt (1.7) / Tipp <Markt>, Spielen <ja/nein> – gleich / anders> ·
  (17) Kennzeichnung nach 1.5: <beide einig / geteilt> – weil <eigener Rang-1-Grund nach alter Lesart vorhanden oder nicht; Blöcke
  der letzten 6> · (18) Alte Gründe: zeigten zu: <Markt / zum Tipp / keinem> – weil <Serie, Dringlichkeit, Trainerwechsel,
  Belastung, Tor-Flaute, Tor-Profil – was davon wohin gezeigt hätte> · (19) Vorschau-Text gelesen: <nein / ja – Liga ohne
  Länderquelle / ja – Länderquelle ausgefallen>
- Kontrolldurchgang (Bearbeiter, <Uhrzeit> `date`): <was gegen welche Quelle geprüft wurde, Fehlerarten A–N, korrigierte Fehler>
```

Tabellenzeile im Kopf der Tagesliste (Spalten seit 1.4.1):

```
| Nr. | Anstoß | Spiel | Liga | match_id | Tipp | Kennzeichnung | Spielen | Ergebnis |
|---|---|---|---|---|---|---|---|---|
| 1a | 20:30 | <Heim> – <Gast> | <Liga> (<FS-Saison>) | <match_id> | **<Markt>** (Grenzfall; bis <Uhrzeit> <ursprünglicher Markt>) | beide einig | ja | |
```

Merkmal **(13) Vorprüfung** trägt nicht der Bearbeiter ein, sondern Claude nach der Kontrolle (vor Merkmal 14 einfügen):
„· (13) Vorprüfung: ja – Zahlen zeigten zu: <Heimsieg / Auswärtssieg / Tor-Markt / keinem>“ oder „· (13) Vorprüfung: nein“.
Ebenso Merkmal **(16) Ballbesitz-Duell** (vor Merkmal 17 einfügen, Ausgabe von `werkzeuge/ballbesitz.py`):
„· (16) Ballbesitz-Duell: <ja / nein> (Summe <…> %)“ oder „· (16) Ballbesitz-Duell: nicht erhoben“. Ebenso Merkmal **(20)
Quote** (seit 1.7.1, ans Ende der Zeile, Ausgabe von `werkzeuge/quote.py <match_id> "<Markt>"` – nach der Kontrolle, vor dem
Anstoß): „· (20) Quote: FS <…> · bester Preis <…> bei <Anbieter> · Mittel <…> aus <n> Anbietern · Markt <…> % · Stand TT.MM.
HH:MM“ oder „· (20) Quote: nicht erhoben (<Grund>)“. Der Bearbeiter ruft
`ballbesitz.py` **nicht** auf und nennt den Ballbesitz nicht als Grund.

Märkte immer mit ihren festen Namen: Heimsieg, Auswärtssieg, Beide treffen – Ja, Beide treffen – Nein, Über 2,5, Unter 2,5
(`werkzeuge/tippanalyse.py` liest genau diese Wörter).
