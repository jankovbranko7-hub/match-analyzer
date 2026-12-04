# Werkzeuge

System C („Zahlen-Check“, eigenes System von Claude seit 28.11.2026, Regeln `SYSTEM-C.md` – getrennt vom Sports-Mole-Check, nur
hier werden Quoten verwendet):
- `c_tag.py liste --cache <Ordner> [--tag JJJJ-MM-TT] [--eintragen]` – Tagesliste der zwölf Ligen: Markt-Wahrscheinlichkeit, Quote,
  Preis, Stufe A/B/C, eigene Rechnung als zweite Meinung; `--eintragen` schreibt ins Tippbuch `system-c/tipps.jsonl`.
- `c_tag.py auswertung --cache <Ordner>` – trägt Ergebnisse nach; je Stufe Treffer gegen erwartete Treffer, Gewinn/Verlust in Einsätzen.
- `c_test.py --cache <Ordner> [--suche]` – Prüfung an alten Spielen (Rechnung gegen Markt, Spielregeln, Stufen); Ergebnis in
  `system-c/pruefung-2026-11-28.md`.
- `c_modell.py` – Rechenkern (wird von den drei Werkzeugen benutzt).

Sports-Mole-Check (seit 20.11.2026):
- `datenblatt.py <saison> "<FS-Heim>" "<FS-Gast>" [--sm "<sm-heim>" "<sm-gast>" | --sm-seite <URL>] [--spieler-heim "A,B"]
  [--spieler-gast "C,D"] [--ep <saison>] [--liga-heim <saison>] [--liga-gast <saison>]` (seit 27.11.2026, Pflicht) – ein Aufruf
  liefert das gezählte Datenblatt beider Teams: Tabelle mit Abständen, letzte 6 Liga und alle Wb., Heim/Auswärts, Serien,
  Gegnerstärke, Tabellen- und Spielort-Vergleich (Schritt 4b), „Tabellenhöher“ (Merkmal 10). Seit 28.11.2026 (1.4.1):
  Startelf und Regel-7c-Status am **letzten Pflichtspiel laut FS** (Liga und Europapokal; im Europapokal mit `--liga-heim`/
  `--liga-gast` auch die Heimliga) mit Warnung, wenn das neueste SM-Spiel ein nationales Pokalspiel war; Abgleich SM ↔ FS **in
  beide Richtungen** (fehlt ein FS-Spiel in den SM-Formdaten, wird es gemeldet und in den Block aufgenommen; Zuordnung über
  Spielort, ganzen Gegnernamen und Ergebnis; „Hinweise zur Zuordnung“ bei anders geschriebenen Namen); bei „3+ eigene Tore“ sind
  nationale Pokalspiele einzeln genannt (unterklassige Gegner zählen nach 1.4.1 nicht). Seit 28.11.2026 (nach Schritt 1): Trifft ein
  Suchname aus nur einem Wort nicht den Nachnamen des FS-Eintrags, steht „ZUORDNUNG PRÜFEN“ dabei – Spieler mit vollem Namen übergeben.
  Seit 29.11.2026 (Version 1.6): Block **„Saisonstärke und Chancen“** (Rang 2) – Punkte, Tordifferenz, xG-Differenz, xG und Schüsse
  aufs Tor je Spiel, gesamt und am Spielort, je mit dem Platz unter den Teams der Liga, Liga-Schnitt und die „Paarung für die
  Tor-Märkte“ (Heim-Angriff gegen Gast-Abwehr, umgekehrt, schwächerer Angriff); im Europapokal Ligaphase und Heimliga je Team.
- `paket.py holen|daten <saison> "<FS-Heim>" "<FS-Gast>" --sm "<sm-heim>" "<sm-gast>" --liga <Slug> --ordner <Anlagen-Ordner>
  [--arbeit <Arbeitsordner>] [--spieler-heim "A,B" --spieler-gast "C,D"] [--ep …] [--liga-heim …] [--liga-gast …]` (seit
  29.11.2026, Sparplan 2) – **Sammelaufruf** in zwei Stufen: „holen“ ruft `sm_spiel.py`, `abgleich.py` und `teamnews2.py` (ohne
  Namen) auf, „daten“ `datenblatt.py` und `teamnews2.py` mit den Spielernamen. Schreibt die Ausgaben selbst in Dateien (Anlage
  neben der Tagesliste; der Sports-Mole-Text nur in den Arbeitsordner), bricht bei falscher Zuordnung ab (kein offenes FS-Spiel,
  keine Vorschau, Tag oder Anstoß verschieden) und stellt alle Warnzeilen der Werkzeuge gesammelt an den Anfang. **Seit Version
  1.7** läuft „holen“ in Ligen mit Länderquelle in **einer** Stufe ohne Vorschau-Text (`sm_spiel.py --ohne-artikel`) und
  übergibt die Spieler mit Status aus der Länderquelle selbst an `datenblatt.py`; „UNVOLLSTÄNDIG“, wenn die Länderquelle ein Team
  nicht liefert; `--mit-vorschau` erzwingt den Weg in zwei Stufen.
- `regelcheck.py` (seit 29.11.2026, Sparplan 2) – prüft, dass `REGELN-KURZ.md` und die Begleitdateien zur Regeldatei passen
  (Version, feste Begriffe, Alter); vor jedem Commit einer Regeländerung und vor dem ersten Schritt jeder Sitzung.
- `ballbesitz.py <saison> "<FS-Heim>" "<FS-Gast>"` (seit 29.11.2026, Version 1.6) – Merkmal 16 „Ballbesitz-Duell“: mittlerer
  Saison-Ballbesitz beider Teams, Summe, „ja“ ab 112 %. Reines Beobachtungsmerkmal; **nur Claude** ruft es auf, erst nach der
  Kontrolle (Bearbeiter und Prüfer sehen es nicht).
- `vorpruefung.py "<Liga wie in der SM-Übersicht>" [Wochentag] [--saison <FS-Saison>]` (seit 28.11.2026) – Vorprüfung vor der
  Spielauswahl: für alle Spiele der Liga mit SM-Vorschau nur die Zahlenseite (vier Bausteine aus Schritt 4b – seit 1.6 in nationalen Ligen Tabelle,
  xG-Differenz, Tordifferenz, Gegnerstärke –, Spielort, Paarung für die Tor-Märkte, Form und Tor-Zahlen der letzten 6), ohne Agenten, ohne Teamnews – kein Tipp. Den Satz „Zahlen zeigen zu: …“ schreibt Claude, die 5 Spiele wählt der
  Nutzer (Abschnitt „Vorprüfung“ in `SPORTSMOLE-CHECK.md`).
- `teamnews2.py "<Liga>" "<Heim>" "<Gast>" [--spieler-heim "A,B"] [--spieler-gast "C,D"]` (seit 28.11.2026, Version 1.5, Regel 7e) –
  Zweitquelle Teamnews: holt die frei zugänglichen Ausfall- und Sperrenlisten des Landes (LigaInsider, FútbolFantasy, Fantacalcio,
  offizielle Premier-League-Fantasy-Liste; für alle Ligen zusätzlich die Sammelseite Sportsgambler) und stellt sie neben die
  Spielernamen aus den Sports-Mole-Teamnews: bestätigt / nur Sports Mole / nur Zweitquelle. Seit Version 1.5 Teil der
  Entscheidung: Nur was Sports Mole und die Länderquelle beide führen, gibt eine Richtung; der Bearbeiter ruft es je Paarung auf,
  Claude und der Prüfer rufen es selbst neu ab. Die Sammelseite ist kein Beleg. Findet es ein Team nicht eindeutig, nennt es die
  Teamnamen der Quelle – dann mit diesem Namen erneut aufrufen. Seit 29.11.2026 liest es zusätzlich die **Teamseiten** der drei
  Länderquellen (eigener Block „Teamseite <Quelle>“ je Team, mit Stand der Seite): LigaInsider – „Gegen <Gegner> fehlen“,
  voraussichtliche Aufstellung (nur Namen), „Aktuelle Themen des Vereins“, Schlagzeilen der News-Seite der letzten 7 Tage;
  FútbolFantasy – Sancionados (die Sperren in Spanien), Estado físico, Apercibidos, Últimos eventos (auch Champions League/Europa
  League, dort ohne Últimos eventos); Fantacalcio – Seite „Probabili formazioni“ (Squalificati, Diffidati, Infortunati, In dubbio,
  Ballottaggi, wahrscheinliche Startelf mit %). Ausfälle/Sperren/Fragliche der Teamseite zählen im Abgleich mit (Fundstelle
  „Liste“ / „Teamseite“); Schlagzeilen und Ereignisse sind Text, kein Status – Zeile „nur über Meldung der Teamseite“, Status
  aus dem Wortlaut lesen. Nicht erkannte Abschnitte und gesperrte Seiten werden gemeldet, nie umgangen; England: keine Teamseite.
- `tippanalyse.py` – Auswertung aller Tipps aller Monate (Wettart, Kennzeichnung, Grenzfall, zweitbester Markt, geänderte Tipps,
  Liga, verfehlte Tor-Tipps), getrennt vor/seit 1.4; seit 1.4: „Spielen: ja/nein“ mit Zählerstand der gespielten Tipps (Bericht an
  den Nutzer ab 50), Kräfteverhältnis, Schattentipp, Vergleichswert „der Tabellenhöhere gewinnt“, Vorprüfung (Merkmal 13), Zweitquelle Teamnews (Merkmal 14), Tipp und „Spielen“ ohne Zweitquelle (Merkmal 15); seit 1.6 (29.11.2026) eigener Block mit eigenem Zählerstand, Sieg- und Tor-Märkte getrennt, Ballbesitz-Duell (16), Kennzeichnung nach 1.5 (17), alte Gründe (18); seit 1.7.2/1.7.3 (30.11.2026) eigener Block „Beide treffen nur Beobachtung“ (Tipps auf „Beide treffen – Ja“ und „– Nein“ mit „beide einig“, die nur beobachtet wurden, gegen die bis dahin gespielten).
- `quote.py <match_id> "<Markt>"` (seit 30.11.2026, Version 1.7.1, Wunsch des Nutzers) – Merkmal 20 „Quote“, **nur zum Messen**:
  FootyStats-Quote des fertigen Tipps, bester Preis mit Anbieter und Mittel aus dem Quotenvergleich, Wahrscheinlichkeit laut
  Markt (ohne Marge). Claude ruft es erst nach Stufe 1 und Stufe 3 auf, vor dem Anstoß (danach „nicht erhoben (nach Anstoß)“);
  Bearbeiter und Prüfer rufen es nicht auf. `tippanalyse.py` rechnet daraus Gewinn/Verlust je Einsatz.
- `tipps_preis.py --cache <Ordner>` (seit 28.11.2026, Wunsch des Nutzers) – rechnet alle ausgewerteten Tipps der Tageslisten mit
  den FootyStats-Quoten nach: Treffer gegen die laut Markt erwarteten Treffer, Gewinn/Verlust je Einsatz, nach Kennzeichnung,
  Wettart, Grenzfall. Nur Auswertung – die Quoten fließen in keinen Tipp ein.
- `b_suche.py --cache <Ordner>` (seit 28.11.2026, Wunsch des Nutzers „tief graben“) – Verbesserungssuche an alten Spielen mit
  Quoten: welche Kennzahlen des Datenblatts etwas vorhersagen, 4b-Näherung und Tor-Muster am Preis, Märkte, Saisonphase, Ligen.
- `b_torsaetze.py --cache <Ordner>` (30.11.2026, Auftrag des Nutzers: vier FootyStats-PDFs) – Prüfung der Tor-Sätze T1–T3 an
  alten Spielen: was die vier Tor-Märkte bringen, wenn die Zahlen-Seite sie trägt; „Beide treffen – Ja“ gegen „Nein“; Sätze der
  PDFs. Liest einen Cache im Format von `e_daten.py` (Branch `system-e`). Bericht: `tipps/sportsmole/pdf-pruefung-2026-11-30.md`.
- `h_daten.py holen --cache <Ordner>`, `h_schatten.py`, `g_verbund.py`, `f_daten.py` (01.12.2026) – auf diesem Branch
  (`spielsuche`) nur **Datenlader** für die Spielsuche: FootyStats-Spielzeiten mit erweiterten Feldern (`h_daten.py`, gelesen über
  `h_schatten.lade`) und ESPN-Spielpläne/Aufstellungen (`f_daten.py`). Die Systeme H, F und G selbst (Regeln, Proben, Endmodell,
  Tippbuch, `h_tag.py`, `f_modell.py`, `f_probe.py`) liegen nur auf dem Branch `system-h`.
- `spielsuche.py --cache <Ordner> --tag <Datum> --aus <Datei.html> [--news <json>]` mit `spielsuche_vorlage.html` (01.12.2026, Wunsch des Nutzers) – eigene
  Seite nach dem Vorbild der FootyStats-Spielsuche: Spiele **eines Tages** mit Kennzahlen, Filtern, Sortierung, Formart und
  angehefteten Teams; veröffentlicht als Artifact (Adresse und Ablauf in `SPIELSUCHE.md`).
- `auswahl_news.py --cache <Ordner> --tag <Datum>` (01.12.2026, Wunsch des Nutzers) – Teamnews-Mappe für Fables Auswahl: je Spiel
  Sports-Mole-Teamnews, Länderquelle (`teamnews2.py`) und Stammelf/Torschützen laut ESPN (`f_daten.py`); bewertet nichts – das Urteil
  schreibt Claude in `spielsuche/news-<Tag>.json`, `spielsuche.py --news` übernimmt es in die Seite.
- `btts_profil.py liste|rueckblick --cache <Ordner>` (01.12.2026, Wunsch des Nutzers) – Spiele finden, die so aufgebaut sind wie im
  FootyStats-Text „Betting on BTTS“: elf Prüfpunkte je Spiel (Gast auswärts, beide kassieren, Heim trifft, Form, BTTS- und
  Über-2,5-Rang, Quote); Listen in `btts-profil/`. Keine Regel eines Systems.
- `c_inhalt.py --cache <Ordner>` (01.12.2026, Frage des Nutzers) – was in den Quoten steckt: Marge und wer sie zahlt, Ehrlichkeit der
  Quote, Nachbau aus öffentlichen Zahlen nach Gruppen, Mehrwissen, Zusammenhang der Märkte. Bericht:
  `system-c/quoten-inhalt-2026-12-01.md`. Baut auf `g_verbund.py` auf.
- `c_quer.py --cache <Ordner>` und `c_quer_preis.py sammeln|auswerten --cache <Ordner> --ziel <Ordner>` (30.11.2026, Forschung,
  Auftrag des Nutzers „das gewisse Etwas“) – Quermarkt-Test: Nebenmärkte gegen das Torbild der Hauptmärkte; Teil 2 mit dem
  Quotenvergleich vieler Anbieter gegen die Pinnacle-Linie (Probe). Bericht: `system-c/quermarkt-2026-11-30.md`. Keine Regel.
- `b_spielbar.py --cache <Ordner>` (30.11.2026) – die vier seit 1.7.3 gespielten Märkte (Heimsieg, Auswärtssieg, Über 2,5,
  Unter 2,5) an alten Spielen, wenn die Zahlen-Seite sie trägt; neun vorab festgelegte Vermutungen (Heim- gegen
  Auswärts-Favorit, Saisonphase, Unter-Gegenangabe, Favoriten-Bedingung, Ballbesitz-Duell). Baut auf `b_torsaetze.py` auf.
  Bericht: `tipps/sportsmole/spielbar-2026-11-30.md`.
- `b_lage.py --cache <Ordner>` (28.11.2026) – Lage-Check an alten Spielen: Serien, Dringlichkeit, Trainerwechsel, Belastung (mit
  Europapokal-Terminen), Aufsteiger, Form-Zeiträume, Form gegen Erwartung, Tor-Serien und Tor-Profile – je Faktor gegen
  Saisonstärke und Markt, Gegenprobe auf zwei Zeiträumen und je Liga.
- `b_aufstellung.py laden|auswerten --cache <Ordner> [--saisons …]` (28.11.2026) – lädt Aufstellungen alter Spiele (ein FS-Abruf
  `match` je Spiel, beachtet das Stundenlimit) und prüft Regel 7c/7b: neue Ausfälle von Stammspielern, nach Position, Torjäger,
  Rückkehrer.
- `b_fein.py --cache <Ordner>` (29.11.2026, Wunsch des Nutzers: das Nicht-Standardmäßige) – Feinsuche über alle Zusatzfelder
  von FS (Torminuten, Schüsse, Ecken, Fouls, Karten, Ballbesitz, Schiedsrichter, Anstoßzeit, Direktvergleich): je Signal „allein“
  und „neben der Quote“ auf zwei Zeiträumen; Ansporn rechnerisch (gerettet / abgestiegen / muss gewinnen), letztes Spiel, Glück
  und Pech; Nachprüfung des einzigen Fundes (Ballbesitz-Duell).
  Ergebnis aller fünf Werkzeuge: `tipps/sportsmole/verbesserungssuche-2026-11-28.md`. Keine Regel geändert.
- `rueckblick.py --cache <Ordner> [--min 8]` (seit 28.11.2026, Wunsch des Nutzers „Ok teste es“) – Rückblick-Test an alten
  Spielen (12 Ligen × 4 abgeschlossene Spielzeiten aus FS `league-matches`): wie oft „der Tabellenhöhere“, ein „klarer Favorit“
  nach Schritt 4b (drei feste Strengen als Annäherung) und die Tor-Muster der letzten 6 eintrafen, dazu eine einfache
  Tor-Erwartungs-Rechnung als Vergleich. Nur Zahlenseite, ohne Teamnews, ohne Quoten; kein Teil des Tipp-Systems. Ergebnis:
  `tipps/sportsmole/rueckblick-2026-11-28.md`.
- `sm_spiel.py liste` – alle Vorschauen der Übersicht: Tag | Liga | Anstoß (deutsche Zeit) | Paarung | URL.
- `sm_spiel.py tag "<Liga>" [Wochentag]` – nur eine Liga, ohne Wochentag der erste Tag (heute).
- `sm_spiel.py "<Heim-Teil>" "<Gast-Teil>"` – Vorschau-Artikel und Spielseite (ohne Datenanalyse:
  Formleisten, Formdaten; ohne Direktvergleiche), Tabelle und Torschützenliste einer Paarung als Text, Teilnamen in Sports-Mole-Schreibweise
  (z. B. `barnsley sheff`). Ohne Quoten, ohne „We say“ (seit Version 1.3). Formdaten je Team
  neuestes zuerst, je Spiel mit Wettbewerb (Liga / anderer Wb.) und S/U/N aus Sicht des Teams.
- `abgleich.py <season_id> "<SM-Heim>" "<SM-Gast>" ["<FS-Heim>" "<FS-Gast>"]` (seit Version 1.3) –
  automatischer Abgleich Sports Mole ↔ FootyStats: Tabellenplatz, Ligaspiele (Heim/Auswärts,
  Spielstand), S-U-N und Tore der letzten 6 aller Wettbewerbe; meldet jede „ABWEICHUNG“. Dazu
  Tabellenstand mit Abständen nach oben/unten und zum Abstiegs-/Relegationsplatz (Datenblatt).
- `kontext.py <team_id> <liga_saison> ["Name1,Name2"] [<europapokal_saison>]` (seit 24.11.2026) – Kontext
  eines Teams aus FootyStats: Tabelle aus den FS-Spielen mit Nachbarn, letzte Spiele, nicht ausgetragene
  Spiele (nicht zählen), Kennzahlen (letzte 6, daheim/auswärts), nächste Spiele und Spieler mit Position,
  Toren und letztem Einsatz (FS-Feld teils veraltet – im Zweifel Aufstellung im FS-`match` prüfen).
  Wird auch vom Prüfer-Agenten `pruefer` (`.claude/agents/pruefer.md`) genutzt.

FootyStats (Zahlen, Abgleich und Ergebnisse; ohne Vorab-Werte); Odd-Alerts-Skripte werden nicht mehr verwendet:

Alle Skripte lesen die Schlüssel nur aus der Umgebung (`APIKEY` für FootyStats, `ODDALERTS_KEY`
für Odd Alerts) und schwärzen sie als `[REDACTED]`. Keine Quoten.

- `fs.sh <pfad> [k=v ...]` – ein API-Abruf, z. B. `werkzeuge/fs.sh match match_id=8572478`.
  Letzte Zeile: `__HTTP <code>`.
- `fs_spiel.py <season_id> "<Heim-Teilname>" "<Auswärts-Teilname>"` – alle FootyStats-Daten zu
  einem Spiel für den Sports-Mole-Check 1.2 (Saison, Heim/Auswärts, letzte 6 aller
  Wettbewerbe, letzte 6 Ligaspiele, Trends). Keine Quoten, keine Vorab-Werte, keine Direktvergleiche.
- `fs_ergebnis.py <match_id> ...` – Endergebnisse für die Auswertung.
- (Gehört zu Version 2.12, seit dem 20.11.2026 nicht mehr Teil des Systems:) `fs_haekchen.py <season_id> "<Heim>" "<Auswärts>" [heim|ausw|ja|nein|ueber|unter]` – Forebet-Check
  v2.12: Schritt 1/2 mechanisch und die Häkchen „Form“ und „Saison am Spielort“ für die Einstufung
  klar/knapp, nach festen Regeln (im Kopf des Skripts); ohne Tipp eine Tabelle für alle sechs
  Märkte. Das Häkchen „Ausfälle/Motivation“ setzt Claude aus der Vorschau.

Odd Alerts:
- `oa.sh <pfad> [k=v ...]` – ein API-Abruf, z. B. `werkzeuge/oa.sh fixtures/upcoming competitions=477`.
- `oa_spiel.py <competition_id> "<Heim-Teilname>" "<Auswärts-Teilname>"` – Saisonwerte gesamt und
  Heim/Auswärts, Odd-Alerts-Modell (nur zum Vergleich; nur für Spiele der nächsten ~5 Tage).
- `ergebnisse.py <comp_ids> "<Heim>" "<Auswärts>"` – letzte 10 Pflichtspiele inkl. Pokal,
  Heim-/Auswärtsspiele, Direktvergleiche (exakte Teamnamen wie in der API).

Saison-IDs FootyStats: `FOOTYSTATS-API.md`. Wettbewerbs-IDs Odd Alerts (Auswahl): Bundesliga 477,
2. Bundesliga 471, DFB-Pokal 417, Premier League 423, Championship 418, FA Cup 327, Carabao Cup 268,
La Liga 419, Serie A 499, Coppa Italia 531, Serie B 545, Ligue 1 200, Ligue 2 256, Eredivisie 437,
Pro League (BEL) 198, Süper Lig 414, Allsvenskan 255, Admiral Bundesliga (AUT) 411, Champions League 51.

## System Z („Zwei-Quellen-Rechner“, seit 04.12.2026 – Regeln in `SYSTEM-Z.md`)

- `z_sportmonks.py ligen` / `holen --cache DIR` – Sportmonks: freigeschaltete Ligen; Spiele mit Ausfällen/Sperren und Aufstellungen.
- `z_modell.py test --cache DIR` – Rechenmodell für die sechs Märkte; Prüfung an alten Spielen mit Nachprüf-Teil.
- `z_ausfall.py --cache DIR` – Verlässlichkeit und Beitrag der Sportmonks-Ausfälle, gemessen an den echten Aufstellungen.
- `z_tag.py liste|startelf|auswertung --cache DIR [--tag JJJJ-MM-TT] [--tage N] [--eintragen] [--fenster 90]` – Tagesliste, Neuberechnung mit der echten Startelf, Tippbuch mit Probelauf-Zähler.
- `z_pruefung.py --cache DIR [--tag JJJJ-MM-TT] [--tage N]` – Faktenblatt für den Prüfer (`z-pruefer`); Veto eintragen mit `z_tag.py veto --id … --grund 1–5 --text "…"`.
