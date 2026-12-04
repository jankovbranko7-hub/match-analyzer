# System Z („Zwei-Quellen-Rechner“) – Version 1.0 (04.12.2026)

Wunsch des Nutzers vom 04.12.2026: ein neues System **nur aus Sportmonks und FootyStats**, für **fünf Ligen** (Bundesliga,
2. Bundesliga, La Liga, Serie A, Ligue 1), mit einem **Rechenprogramm**, das die Tipps für die **sechs Märkte** ausgibt
(Heimsieg, Auswärtssieg, Beide treffen Ja/Nein, Über/Unter 2,5). Eigenes System – ändert nichts am Sports-Mole-Check, an
System C oder an der Spielsuche. Keine anderen Quellen (kein Sports Mole, keine Länderquellen, kein API-Football).

**Kein Gewinnversprechen** – bei jeder Liste dazusagen.

## Wer liefert was

- **FootyStats:** alle Zahlen des Modells (Tore, xG, Schüsse aufs Tor, Spielort, Ligaschnitt) und die Quoten für Preisvergleich
  und Abrechnung. Die Quote geht **nicht** in die Wahrscheinlichkeit ein.
- **Sportmonks:** Ausfälle und Sperren je Spiel und die Aufstellungen (Stammspieler = mindestens 5 Starts in den letzten 8
  Spielen). **Nur Anzeige** – siehe Prüfung. Kein Status „fraglich“ bei Sportmonks.

## Rechenweg (`werkzeuge/z_modell.py`)

1. Je Team zeitgewichtete Werte aus den bisherigen Spielen **in dieser Liga** (Halbwertszeit 12 Spiele, höchstens 40 Spiele
   zurück): Tore, xG, Schüsse aufs Tor – für und gegen, gesamt und am Spielort; alles im Verhältnis zum Ligaschnitt. Wenig
   Vorgeschichte wird zum Ligaschnitt hin gedämpft (Aufsteiger: Angriff ×0,85, Abwehr ×1,15 als Vorwissen).
2. Poisson-Regression -> erwartete Tore Heim und Gast.
3. Ergebnis-Verteilung (Dixon-Coles-Korrektur) -> Wahrscheinlichkeit der sechs Märkte, je Markt mit zwei Zahlen nachgeeicht.
4. **Tipp = der wahrscheinlichste der sechs Märkte.** „Spielen: ja“ nur ab **60 %** Modell-Wahrscheinlichkeit.
   **„Beide treffen – Ja“ wird nur beobachtet** (in beiden Prüfteilen −8 bis −10 % je Einsatz).

## Prüfung an alten Spielen (04.12.2026; `z_modell.py test`)

Lernteil 2020/21–2023/24, **Nachprüf-Teil ab 2024/25** (3.951 Spiele, vom Modell nie gesehen):

- Das Modell ist klar besser als die Grundrate, aber in **jedem** Markt etwas schlechter als der Wettmarkt.
- Tippregel ab 60 %: 1.911 Tipps, 66,4 % Treffer, **−2,8 % je Einsatz**. Ab 65 %: 837 / 72,6 % / −0,1 %. Ab 70 %: 422 / 78,4 % /
  +1,5 %. Ab 75 %: 246 / 82,9 % / +3,5 % (in der inneren Probe 2023/24 lagen 70 % und 75 % dagegen bei −5,5 % und −6,2 % – also
  kein belastbarer Vorteil).
- Je Markt ab 60 %: Heimsieg 642 / 72,0 % / −0,3 %; Auswärtssieg 223 / 65,5 % / −2,4 %; Beide treffen – Ja 710 / 60,0 % / −8,1 %;
  Über 2,5 279 / 70,3 % / +4,1 %; Unter 2,5 57 / 68,4 % / −2,4 %. „Beide treffen – Nein“ kam ab 60 % nicht vor.
- Je Liga: Bundesliga −2,5 %, 2. Bundesliga −9,1 %, La Liga +1,8 %, Serie A −2,7 %, Ligue 1 −1,7 %.
- „Preis-Regel“ (nur tippen, wenn Modell × Quote > 1): −1 % bis −6 % – verworfen.

Sportmonks-Ausfälle (`z_ausfall.py`, Bundesliga 2023/24–2026/27, gemessen an den echten Aufstellungen):

- Anteil der **neu fehlenden Stammspieler, die gelistet waren:** 2023/24 37 %, 2024/25 70 %, 2025/26 6 %, 2026/27 bisher 53 %.
  Das Ziel des Nutzers „ab 70 %“ wird nur in einer von vier Spielzeiten erreicht. Vorbehalt: alte Einträge können nachträglich
  ergänzt sein (100 % der Gelisteten standen wirklich nicht im Kader – das spricht dafür); das echte Maß entsteht nur vorwärts.
- **Beitrag zum Modell: nicht messbar.** Je gelistetem eigenen Stammspieler ändern sich die eigenen Tore um +1,6 % (±5,4 %);
  selbst mit den wirklich Fehlenden (perfekte Teamnews) +2,4 % (±3,6 %). Darum gehen Ausfälle **nicht** in die Rechnung ein.

## Ablauf

- Auslöser: **„System Z <Datum>“** (ohne Datum: heute).
- Vorbereiten je Sitzung: `pip install scipy numpy`; `python3 -I werkzeuge/h_daten.py holen --cache <Ordner>`;
  `python3 -I werkzeuge/z_sportmonks.py holen --cache <Ordner>` (Cache außerhalb des Repos).
- Liste: `python3 -I werkzeuge/z_tag.py liste --cache <Ordner> --tag JJJJ-MM-TT [--tage N] --eintragen` (frischt die laufende
  Saison selbst auf). Im Chat je Spiel: Anstoß, Paarung, Tipp mit Wahrscheinlichkeit, „Spielen: ja/nein“, Grund, gelistete
  Stammspieler; dazu „kein Gewinnversprechen“.
- Auswertung: `python3 -I werkzeuge/z_tag.py auswertung --cache <Ordner>`; Tippbuch `system-z/tipps.jsonl` (enthält auch die
  Sportmonks-Liste je Spiel für das Vorwärts-Maß der Verlässlichkeit).
- Sportmonks-Paket prüfen: `python3 -I werkzeuge/z_sportmonks.py ligen`. Token nur in der Umgebung (`SPORTMONKS_API_TOKEN`,
  als Abfrageparameter `api_token`, ohne „Bearer“), nie ausgeben oder speichern.
- Änderungen an Version 1.0 nur nach Prüfung an alten Spielen mit getrenntem Nachprüf-Teil; der Nachprüf-Teil ab 2024/25 ist
  jetzt gesehen – künftige Änderungen zählen erst mit neuen Spielen (Tippbuch).
