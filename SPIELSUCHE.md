# Spielsuche – eigene Seite nach dem Vorbild von „Match Search“ und „Match Feed“ (seit 01.12.2026)

Wunsch des Nutzers vom 01.12.2026 (zwei FootyStats-Texte zur Spielsuche und zur Spielübersicht): eine eigene Seite, die das
kann. Sie ist eine **Suchhilfe**, kein System und gibt keine Tipps; der Sports-Mole-Check bleibt unberührt.
Seit 01.12.2026 liegt sie auf Wunsch des Nutzers auf einem **eigenen Branch `spielsuche`** – getrennt von System H (Ecken-Modell,
Branch `system-h`).

- **Seite:** https://claude.ai/artifact/4Fif9hAzX83CiWmHK349ar (privat – nur der Nutzer kann sie öffnen)
- **Ein Tag, kein Mehrtages-Vorlauf** (Wunsch des Nutzers vom 01.12.2026: „Das Programm soll keine 5 Tage Vorschau machen!
  Ich schreibe nur Spielsuche und Datum.“): Der Nutzer schreibt **„Spielsuche <Datum>“** (z. B. „Spielsuche 02.12.“); die Seite
  zeigt genau die Spiele dieses Tages (deutsche Zeit, noch nicht beendet). Ohne Datum: heute.
- **Inhalt:** je Spiel Punkte je Spiel beider Teams, Quoten (1, X, 2, Über 2,5, Beide treffen) und die Kennzahlen aus dem Text:
  Über/Unter 1,5 bis 4,5, Tor in der 1. Halbzeit über 0,5 und 1,5, Beide treffen, Tore, Karten und Ecken je Spiel, Ecken über
  8,5 / 9,5 / 10,5, dazu das BTTS-Profil (Punkte von 11).
- **Fables Auswahl** (Wunsch des Nutzers vom 01.12.2026: „es fehlt, dass du Spiele aussuchst, die gespielt werden sollen“; am
  selben Tag: „die Empfehlung soll nur die 6 Märkte betreffen, keine Corner-Wetten“): Die Seite öffnet mit den Spielen, die
  Claude aussucht – **nur aus den sechs Märkten** (Heimsieg, Auswärtssieg, Beide treffen Ja/Nein, Über/Unter 2,5), **keine
  Ecken-Wetten** (die bleiben bei System H auf dem Branch `system-h`). Ausgewählt wird, was in den Prüfungen an alten Spielen etwa
  bei null lag (alles andere im Minus): (1) **Heimsieg** des klaren Favoriten – Punkte, xG-Differenz und Tordifferenz je Spiel
  jeweils mindestens 0,5 besser als der Gast, Spielort nicht dagegen, und die Quote sieht das Heimteam ebenfalls vorn;
  (2) **Beide treffen – Ja** ab 9 von 11 Punkten im BTTS-Profil. Für Auswärtssieg, Beide treffen – Nein, Über 2,5 und Unter 2,5
  gibt es bisher kein Merkmal, das hielt; sie erscheinen nicht, bis der Nutzer etwas anderes wünscht. Je Spiel steht die Wettart
  mit einem Satz Begründung. **Kein Gewinnversprechen** – das im Chat dazusagen.
- **Teamnews zur Auswahl** (Wunsch des Nutzers vom 01.12.2026: „Was denen fehlt, kannst du einbauen – Sports Mole, ESPN und
  Länderdaten?“): Für jedes Spiel mit Heimsieg oder Beide treffen trägt `werkzeuge/auswahl_news.py` drei Quellen zusammen –
  den Teamnews-Teil der Sports-Mole-Vorschau (ohne „We say“), die Ausfall- und Sperrenlisten der Länderquellen (`teamnews2.py`;
  die Sammelseite zählt nicht als Beleg) und die Stammelf laut ESPN (mindestens 3 Startelf-Einsätze in den letzten 5
  Ligaspielen) samt Torschützen. Claude liest die Mappe und schreibt je Spiel ein Urteil nach fester Regel in
  `spielsuche/news-JJJJ-MM-TT.json`: **gestrichen** ab drei fehlenden Stammspielern des gewählten Teams (Heimsieg: Heimteam;
  Beide treffen: jedes Team) – der Tipp fällt dann aus der Auswahl; **Vorsicht**, wenn der beste
  Torschütze fehlt oder nur auf der Bank sitzt oder eine Rotation angekündigt ist; **in Ordnung** bei höchstens zwei fehlenden
  Stammspielern (mit Namen); **nicht belegt**, wenn weder Sports-Mole-Vorschau noch Länderquelle noch BBC-Beitrag Teamnews
  liefern – also nur Sammelseite, nur ESPN-Stammelf oder gar nichts (die Mappe nennt das je Spiel unter „Beleglage“; bis
  02.12.2026 hieß das „nicht geprüft“). **Spiele mit „nicht belegt“ bleiben in der Auswahl**, werden im Chat und auf der Seite
  so gekennzeichnet (mit dem Hinweis, was die Sammelseite nennt) und in der Auswertung **getrennt gezählt** – Wahl des Nutzers
  vom 03.12.2026 („A“); nach etwa 30 solchen Spielen legt Claude dem Nutzer die Zahlen vor. Die Regel ist eine Setzung von Claude, nicht
  an alten Spielen geprüft. Mappe: `spielsuche/mappe-JJJJ-MM-TT.md`. Teamnews gibt es erst
  rund einen Tag vor dem Anstoß; liegt der gewünschte Tag weiter weg, steht „nicht geprüft“ dabei.
- **Mehr Teamnews für Ligen ohne Länderquelle** (Wunsch des Nutzers vom 03.12.2026, nach der Beobachtung, dass Spiele mit
  „in Ordnung“ häufiger eintrafen): (1) **offizielle Fantasy-Liste der EFL** (`fantasy.efl.com`) als Länderquelle für
  Championship, League One und League Two – je Spieler verletzt/fraglich/gesperrt, Art, Beginn, erwartete Rückkehr, Dauer der
  Sperre (`teamnews2.py`, Parser `efl`); (2) **BBC Sport** für die schottische Premiership – der Beitrag „<Heim> v <Gast>: Team
  news“ von der Vereinsseite, nur wenn er höchstens 3 Tage vor dem Anstoß erschien (`auswahl_news.py`, Abschnitt „BBC Sport“ in
  der Mappe; erscheint meist erst am Spieltag). Beides sind Befehlszeilen-Werkzeuge im Repo. Geprüft und **nicht verwendet**,
  weil die Seiten den Abruf sperren: Transfermarkt, Sofascore, WhoScored, Premier Injuries, Football Web Pages. Für Bolivien
  gibt es weiter keine Quelle. Diese Quellen gelten **nur für die Spielsuche**, nicht für den Sports-Mole-Check.
- **Alle Ligen eingerichtet, soweit es eine lesbare Quelle gibt** (Wunsch des Nutzers vom 03.12.2026). Neue **Länderquellen**
  (offizielle Listen, zählen als Beleg): Portugal Liga NOS – offizielle Fantasy-Liste der Liga Portugal; Spanien Segunda –
  FútbolFantasy (LaLiga 2); Schweden Allsvenskan und Norwegen Eliteserien – offizielle Fantasy-Listen; Saudi Pro League –
  offizielle Fantasy-Liste; Brasilien Serie A – Cartola FC; Champions League und Europa League – FútbolFantasy (war im Werkzeug,
  jetzt an die Spielsuche angeschlossen). Neu nur mit **Sammelseite** (kein Beleg, nur Hinweis): Conference League, Österreich
  Bundesliga, Belgien, Dänemark, Schweiz, Italien Serie B, Mexiko, Argentinien, MLS, Irland Premier Division. Neue
  **ESPN-Stammelf**: Champions/Europa/Conference/Nations League, Schweden, Dänemark, Mexiko, Argentinien, MLS, Chile, Ecuador,
  Paraguay, Bolivien, USL. **Geprüft und nicht verwendet:** LigaInsider für die 2. Bundesliga (führt dort nur Erstligisten),
  FútbolFantasy für Portugal (Stand 2017/18), MLS-Fantasy (Daten von 2025), Rotowire (Bezahlschranke), FC Update und zerozero
  (Abruf gesperrt), ESPN-Verletztenlisten (leer), DFB-Sperrenseite der 3. Liga (ohne lesbare Liste). **Weiter ohne jede
  Ausfallquelle:** Ligue 2, Eerste Divisie, Griechenland, Japan, 3. Liga, Österreich 2. Liga, Portugal LigaPro, Türkei 1. Lig,
  Polen (beide), Serbien, Bulgarien, Litauen, Irland First Division, Nations League, Chile, Ecuador, Paraguay (beide), Bolivien,
  USL. Ohne **Länderquelle** (nur Sammelseite): Ligue 1, 2. Bundesliga, Eredivisie, Süper Lig. (Stand 03.12.2026 vormittags – seither API-Football
  und Sportmonks, siehe unten.)
- **API-Football als Länderquelle** (Wunsch des Nutzers vom 03.12.2026; der Nutzer hat dafür das Paket „Pro“ gebucht, 7.500
  Abrufe am Tag, zunächst bis 03.01.2027): Abfrage „injuries“ für **Ligue 1, Eredivisie, Süper Lig, Dänemark Superliga und MLS**
  (`teamnews2.py`, `apifootball`) – zählt in der Spielsuche als Beleg. Geprüft am 03.12.2026: Fulham 4 von 4 Namen wie in der
  offiziellen Fantasy-Liste, Tottenham alle 5 Verletzten ebenso, Bayern 10 Einträge gegen 9 bei LigaInsider (mit Kimmich-Sperre).
  Die Meldungen hängen am Spiel und erscheinen meist erst 1–2 Tage vorher: eine leere Liste kann „noch nicht gemeldet“ heißen.
  Position des Spielers liefert der Anbieter nicht. **Ohne Ausfalldaten dort** (Abfrage leer, am 03.12.2026 geprüft bzw. laut
  Ligaliste des Anbieters): 2. Bundesliga, 3. Liga, Österreich (beide), Belgien, Schweiz, Serie B, Ligue 2, Eerste Divisie,
  Griechenland, Polen, Serbien, Bulgarien, Türkei 1. Lig, Portugal, Segunda, Schottland, Saudi-Arabien, League Two, Mexiko,
  Argentinien, Chile, Ecuador, Paraguay, Bolivien, Japan, Irland, Litauen, USL, Conference League, Nations League. Aufstellungen
  führt der Anbieter für fast alle Ligen (erst kurz vor dem Anstoß) – nicht eingebaut. **Schlüssel:** nicht im Projekt; er ist in
  der Umgebung des Nutzers für `v3.football.api-sports.io` hinterlegt und wird beim Abruf eingesetzt. TheStatsAPI (ab 50 $) hat der Nutzer nicht gewählt; Sportmonks kam am 04.12.2026 dazu
  (nächster Punkt). Nur für die Spielsuche.
- **Sportmonks als weitere Teamnews-Quelle** (Wunsch des Nutzers vom 04.12.2026: „Sportmonks zusätzlich als News nutzen“):
  Abfrage der Ausfälle und Sperren je Spiel („sidelined“) für **Bundesliga, 2. Bundesliga, La Liga, Serie A und Ligue 1**
  (`teamnews2.py`, `sportmonks`) – je Spieler Art der Verletzung oder Sperre, Beginn, erwartete Rückkehr, verpasste Spiele und
  Position. Sie steht **zusätzlich** neben LigaInsider, FútbolFantasy, Fantacalcio und API-Football und zählt in der Spielsuche
  als Beleg; für die **2. Bundesliga ist es die erste Quelle, die als Beleg zählt** (bisher nur Sammelseite). Grenzen: Der
  Anbieter kennt kein „fraglich“; **Vorberichte („News“) und voraussichtliche Aufstellungen sind im Paket nicht enthalten**
  (Abfrage am 04.12.2026 abgelehnt); Tage vor dem Spiel zeigt er nur eine Platzhalter-Elf. Verlässlichkeit laut Rückschau auf
  dem Branch `system-z` (neu fehlende Stammspieler, die gelistet waren, Saison 2026/27 bisher): Serie A 97 %, Bundesliga
  92–94 %, La Liga 70–73 %, Ligue 1 65–67 %, 2. Bundesliga 48–51 % – Rückschau auf ein nachträglich bereinigtes Archiv, das
  Vorwärts-Maß steht aus. Erster Abgleich am 04.12.2026 (Bayern – Paderborn): dieselben neun Namen wie LigaInsider, die Meldung
  vom Spieltag (Upamecano) fehlte dort noch. Paket „Starter“, **Probezeit bis 18.12.2026** – danach liefert die Quelle nur
  weiter, wenn der Nutzer das Paket behält; fällt sie aus, meldet die Mappe das und die übrigen Quellen gelten wie bisher.
  **Schlüssel:** nur in der Umgebung (`SPORTMONKS_API_TOKEN`), nie im Projekt, in der Mappe oder im Chat. Nur für die
  Spielsuche. Im Quellenvergleich läuft Sportmonks seit 04.12.2026 mit (dafür ist dort die 2. Bundesliga aufgenommen);
  abgelegt: `spielsuche/quellenvergleich-2026-12-04.json` (232 Teams, Spiele 04.–08.12.).
- **Quellenvergleich** (Wunsch des Nutzers vom 03.12.2026: „Prüfe die Quellen gegeneinander“): `werkzeuge/quellenvergleich.py`
  misst die Teamnews-Quellen an den echten Aufstellungen (API-Football). `rueckblick` prüft API-Football am letzten Spieltag
  (nur dort bleiben die Meldungen je Spiel nachlesbar); `stand --aus spielsuche/quellenvergleich-JJJJ-MM-TT.json` legt die
  heutigen Listen aller Quellen ab; `auswertung --aus …` prüft sie nach den Spielen. **Rückblick 03.12.2026** (16 Ligen):
  „fehlt“ gemeldet und wirklich nicht im Kader 1.265 von 1.309 (97 %; 11 standen trotzdem in der Startelf); neu fehlende
  Stammspieler vorher gemeldet 131 von 215 (61 %) – Serie A 87 %, Eliteserien 85 %, Ligue 1 82 %, La Liga 80 %, Bundesliga
  79 %, Eredivisie 78 %, Brasilien 74 %, Premier League 67 %, MLS 62 %, Championship 47 %, Allsvenskan 42 %, League One 25 %,
  Süper Lig 22 %, Dänemark 22 % (je Liga nur 8–35 Fälle, ein Spieltag). Ob der Anbieter Meldungen nach dem Anpfiff nachträgt,
  ist nicht erkennbar. Abgelegt am 03.12.2026: 196 Teams (Spiele 03.–07.12.) – Auswertung steht aus. Schreibt der Nutzer
  „Quellenvergleich auswerten“, läuft `auswertung` mit dieser Datei; Ergebnis als Liste in den Chat.
- **Bedienung:** Formart „Heim / Auswärts“ oder „Gesamt“ · Schnellfilter · jeder Filter einzeln ein- und ausschaltbar mit „von“
  und „bis“ · sortieren nach jeder Kennzahl · Team oder Liga suchen · Stern heftet ein Team oben an (merkt sich nur das Gerät).
- **Ablauf** (Auslöser: der Nutzer schreibt „Spielsuche <Datum>“): `python3 -I werkzeuge/h_daten.py holen --cache <Ordner>`
  (einmal je Sitzung), dann `python3 -I werkzeuge/auswahl_news.py --cache <Ordner> --tag <Datum> > spielsuche/mappe-<Tag>.md`,
  Mappe lesen, Urteile schreiben, dann `python3 -I werkzeuge/spielsuche.py --cache <Ordner> --tag <Datum> --aus <Datei.html>
  --news spielsuche/news-<Tag>.json` und die Datei mit derselben Adresse (`url`) neu veröffentlichen. Die Seite zeigt immer den
  Tag und Stand des letzten Laufs. Im Chat: die Auswahl dieses Tages als Liste.
- **Dateien:** `werkzeuge/spielsuche.py` (Zahlen), `werkzeuge/spielsuche_vorlage.html` (Seite), `werkzeuge/auswahl_news.py`
  (Teamnews-Mappe), `spielsuche/` (Mappen und Urteile).
