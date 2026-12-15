# API-Hinweise (Technik)

## Spiele finden

`topf.py --liste DATUM` nutzt `/todays-matches` – diese Liste ist **unvollständig**. Fehlt ein Spiel:
`topf.py --suche SAISON-ID Teil-Heim Teil-Gast` durchsucht die Saison der Liga nach Teilstücken beider
Teamnamen (z. B. „truid“ und „iberia“). Danach Datum und Wettbewerb prüfen. Ein ähnlicher Name ist das
falsche Spiel; eine Namensvariante desselben Klubs (siehe unten) ist dasselbe Spiel.

Anpfiffzeit aus `date_unix` (UTC). Spiele am späten Abend in Südamerika liegen nach deutscher Zeit oft
schon am Folgetag.

## Saison-IDs (Saison 2026/27 bzw. 2026)

| Wettbewerb | season_id |
|---|---|
| Champions League | 17128 |
| Europa League | 17127 |
| Conference League | 17130 |
| Premier League | 17146 |
| Championship | 17184 |
| Bundesliga | 17210 |
| 2. Bundesliga | 17212 |
| 3. Liga | 17267 |
| La Liga | 17199 |
| Segunda División | 17269 |
| Serie A | 17084 |
| Serie B | 17404 |
| Ligue 1 | 17102 |
| Ligue 2 | 17117 |
| Süper Lig | 17265 |
| TFF 1. Lig | 17290 |
| Österreich Bundesliga | 17181 |
| Belgien Pro League | 17171 |
| Polen Ekstraklasa | 17112 |
| Griechenland Super League | 17356 |
| Bulgarien | 17088 |
| Serbien | 17119 |
| Niederlande Eerste Divisie | 17110 |
| Irland | 16537 |
| Saudi Pro League | 17426 |
| MLS | 16504 |
| Argentinien | 16571 |
| Brasilien Série A | 16544 |
| Brasilien Série B | 16783 |
| Kolumbien | 16614 |
| Bolivien | 16927 |
| Liga MX | 17099 |

Jede Zeile von `topf.py --liste` nennt die Saison-ID des Spiels. Welche Ligen verfügbar sind, zeigt
`/league-list?chosen_leagues_only=true` (hängt vom Abo ab).

## Namensvarianten (Nutzer → FootyStats)

| Nutzer | API |
|---|---|
| Iğdır FK | 76 Iğdır Belediyespor |
| Manisa FK | Manisa BBSK |
| Esenler Erokspor | Erokspor |
| Al-Fayha | Al Feiha |
| Al Taawoun | Al Taawon |
| Ararat-Armenia | FC Avan Academy |
| Red Star / Crvena Zvezda | Red Star Belgrade |
| Olympiacos | Olympiakos Piraeus |
| FC Iberia 1999 | Saburtalo |
| Pafos FC | Paphos |

## Besonderheiten

- **Europapokal:** Die Saisonspalten enthalten nur die Spiele des Wettbewerbs (mit Qualifikation), oft
  nur 1–6. Spalten mit 0 Spielen sind „fehlt“. Für manche Teams der Conference League liefert die API
  gar keine Saisondaten.
- **Tore als Liste:** Liefert die API bei `seasonGoals_*`/`seasonConceded_*` eine Liste (eine Torminute
  je Tor), ist die Anzahl der Einträge die Torzahl.
- **Playoffs:** In Ligen mit Playoffs (z. B. MLS) zählt FootyStats sie mit; die Gegenprobe gegen die
  Tabelle von API-Football meldet dann Abweichungen.
- **Europapokal, Zuordnung und Gegnerplatz:** FootyStats nennt als Land „Europe“, API-Football „World“ –
  `topf.py` behandelt beide als dasselbe. FootyStats führt dort keinen Tabellenplatz (überall 0); der
  Platz der Gegner kommt aus der Tabelle von API-Football, zugeordnet über die Anstoßzeit der Spiele.
- **xG aus zwei Quellen:** `fixtures/statistics` von API-Football nennt `expected_goals`; die Werte
  weichen von FootyStats oft ab. `ergebnis.py` zeigt beide.
- **API-Football, Ausfälle:** „Missing Fixture“ traf am 08.12.2026 in 66 von 68 Fällen zu,
  „Questionable“ in 8 von 14.

## Sportmonks

- Seit 15.12.2026 wieder Quelle (am 09.12. entfernt). `topf.py` ordnet das Spiel über Anstoßzeit und
  Teamnamen zu; von Hand: `ID,sm=SPORTMONKS-SPIEL` (auch zusammen mit `af=`).
- **Paket, Stand 15.12.2026:** Starter, Testphase bis 18.12.2026 – Bundesliga, 2. Bundesliga, Ligue 1,
  Serie A, La Liga. Jedes andere Spiel ist „nicht zugeordnet“; nach dem Ende der Testphase ohne Abo
  „nicht erreichbar“.
- Gelesen werden nur Ausfälle (`sidelined`: Art, `start_date`, `end_date`, `games_missed`), Aufstellung
  und Formation, Schiedsrichter. Wetter und Trainer werden nicht abgerufen (nicht im System).
- Die Aufstellung steht bei Sportmonks schon Tage vor dem Spiel da – das ist eine voraussichtliche Elf,
  keine amtliche.
- Der Zugang steht in der Umgebung als `SPORTMONKS_API_TOKEN` und wird als Parameter der Abfrage
  gesendet; `topf.py` gibt ihn nie aus. Der im Proxy für `api.sportmonks.com` hinterlegte Zugang wurde
  am 15.12.2026 abgelehnt („Invalid token“) – er wird nicht benutzt.

## Quoten

- FootyStats führt je Spiel nur die **aktuelle** Quote (`odds_ft_1`, `odds_ft_over25`, `odds_btts_yes` …,
  dazu `odds_comparison` je Buchmacher) – keine Eröffnungsquote und keinen Verlauf. Nach dem Spiel bleibt
  die letzte Quote vor dem Anpfiff im Datensatz stehen; `ergebnis.py` zeigt sie neben der Quote bei der Abgabe.
- API-Football (`/odds?fixture=`) liefert ebenfalls nur den aktuellen Stand mit Zeitstempel (`update`).
- Die Bewegung seit dem ersten Topf entsteht deshalb im eigenen Ordner: Wird ein Topf neu gebaut, hebt
  `topf.py` die Quoten des ersten Topfs in der `.json` auf (`markt_erster_topf`).
