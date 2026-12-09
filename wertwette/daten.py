#!/usr/bin/env python3
"""Daten fuer das Programm "Wertwette": Ligen, Saisons und Spiele von FootyStats, lokal zwischengespeichert.

    FOOTYSTATS_KEY="$APIKEY" python3 wertwette/daten.py            # alles ab 2022 laden (fehlende und laufende Saisons)
    FOOTYSTATS_KEY="$APIKEY" python3 wertwette/daten.py --frisch   # laufende Saisons neu laden
    python3 wertwette/daten.py --stand                             # was liegt im Zwischenspeicher

Eine Abfrage je Saison. Abgeschlossene Saisons werden einmal geladen und bleiben liegen; laufende werden
neu geladen, wenn die Kopie aelter als sechs Stunden ist. Der Zwischenspeicher (wertwette/daten/) wird nicht
committet. Der Schluessel kommt aus der Umgebung und wird nie ausgegeben.
"""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request

FS = "https://api.football-data-api.com/"
HIER = os.path.dirname(os.path.abspath(__file__))
ORDNER = os.path.join(HIER, 'daten')
AB_JAHR = 2021          # erste Saison im Bestand (2021 dient nur als Vorwissen fuer 2022)
ALT_STUNDEN = 6         # so alt darf die Kopie einer laufenden Saison sein

# Nur diese Felder eines Spiels werden behalten (Rest der API-Antwort wird verworfen).
FELDER = [
    'id', 'homeID', 'awayID', 'home_name', 'away_name', 'status', 'date_unix', 'game_week', 'competition_id',
    'no_home_away', 'homeGoalCount', 'awayGoalCount', 'ht_goals_team_a', 'ht_goals_team_b', 'homeGoals', 'awayGoals',
    'goal_timings_recorded', 'team_a_xg', 'team_b_xg', 'team_a_shots', 'team_b_shots', 'team_a_shotsOnTarget',
    'team_b_shotsOnTarget', 'team_a_possession', 'team_b_possession', 'team_a_corners', 'team_b_corners',
    'team_a_fh_corners', 'team_b_fh_corners', 'corner_timings_recorded', 'team_a_red_cards', 'team_b_red_cards',
    'odds_ft_1', 'odds_ft_x', 'odds_ft_2', 'odds_ft_over15', 'odds_ft_under15', 'odds_ft_over25',
    'odds_ft_under25', 'odds_ft_over35', 'odds_ft_under35', 'odds_btts_yes', 'odds_btts_no',
    'odds_1st_half_over05', 'odds_1st_half_under05', 'odds_1st_half_over15', 'odds_1st_half_under15',
    'odds_2nd_half_over05', 'odds_2nd_half_under05', 'odds_doublechance_1x', 'odds_doublechance_x2',
    'odds_dnb_1', 'odds_dnb_2',
]
# Wettbewerbe ohne Ligabetrieb: kein Modell, nur fuer den Spielplan (Europapokal unter der Woche).
POKAL = ('UEFA',)


class Quelle(Exception):
    pass


def _schluessel():
    key = os.environ.get('FOOTYSTATS_KEY') or os.environ.get('APIKEY')
    if not key:
        sys.exit("FOOTYSTATS_KEY fehlt: beim Aufruf FOOTYSTATS_KEY=\"$APIKEY\" mitgeben.")
    return key


def abruf(endpoint, **params):
    """Alle Seiten einer Abfrage. Fehlertexte nennen nie die Adresse (sie enthaelt den Schluessel)."""
    key, seite, alles = _schluessel(), 1, []
    while True:
        url = FS + endpoint + "?" + urllib.parse.urlencode({**params, 'page': seite, 'key': key})
        for versuch in range(4):
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req, timeout=120) as r:
                    d = json.loads(r.read())
                break
            except urllib.error.HTTPError as e:
                if e.code == 417:
                    sys.exit("HTTP 417: Stundenlimit der FootyStats-API erreicht. Warten, nicht sofort erneut abfragen.")
                if e.code in (500, 502, 503, 504) and versuch < 3:
                    time.sleep(3 * (versuch + 1))
                    continue
                raise Quelle(f"FootyStats {endpoint}: HTTP {e.code}")
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ConnectionError) as e:
                if versuch < 3:
                    time.sleep(3 * (versuch + 1))
                    continue
                raise Quelle(f"FootyStats {endpoint}: {type(e).__name__}")
        if not d.get('success', True):
            raise Quelle(f"FootyStats {endpoint}: {d.get('message')}")
        alles.extend(d['data'])
        if seite >= (d.get('pager') or {}).get('max_page', 1):
            return alles
        seite += 1


def _lesen(name):
    p = os.path.join(ORDNER, name)
    if os.path.exists(p):
        with open(p, encoding='utf-8') as f:
            return json.load(f)


def _schreiben(name, obj):
    os.makedirs(ORDNER, exist_ok=True)
    p = os.path.join(ORDNER, name)
    with open(p + '.tmp', 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
    os.replace(p + '.tmp', p)


def _jahr(saison):
    """Startjahr einer Saison: 20252026 -> 2025, 2026 -> 2026."""
    return int(str(saison['year'])[:4])


def ligen(frisch=False):
    """Ligen des Abos: [{name, land, pokal, saisons: [{id, jahr, titel}]}], Saisons aufsteigend."""
    roh = None if frisch else _lesen('ligen.json')
    if roh is None:
        roh = abruf('league-list', chosen_leagues_only='true')
        _schreiben('ligen.json', roh)
    aus = []
    for l in roh:
        s = sorted(({'id': x['id'], 'jahr': _jahr(x), 'titel': _titel(x['year'])} for x in l.get('season', [])),
                   key=lambda x: (x['jahr'], x['id']))
        aus.append({'name': l['name'], 'land': l.get('country', ''), 'pokal': any(w in l['name'] for w in POKAL)
                    or 'Nations League' in l['name'], 'saisons': s})
    return sorted(aus, key=lambda x: x['name'])


def _titel(year):
    y = str(year)
    return f"{y[:4]}/{y[6:]}" if len(y) == 8 else y


def _kuerzen(m):
    k = {f: m.get(f) for f in FELDER}
    for f in ('homeGoals', 'awayGoals'):       # Torminuten als Zahlen: "90+4" -> 90, "45+2" -> 45
        k[f] = [_minute(x) for x in (m.get(f) or [])]
    return saeubern(k)


def _minute(x):
    try:
        return int(str(x).split('+')[0].strip().strip("'"))
    except ValueError:
        return None


# Quotenpaare, die zusammengehoeren: Summe der Kehrwerte = 1 + Marge. Liegt sie ausserhalb, ist die Quote Muell.
QUOTEN_GRUPPEN = [('odds_ft_1', 'odds_ft_x', 'odds_ft_2'), ('odds_ft_over15', 'odds_ft_under15'),
                  ('odds_ft_over25', 'odds_ft_under25'), ('odds_ft_over35', 'odds_ft_under35'),
                  ('odds_btts_yes', 'odds_btts_no'), ('odds_1st_half_over05', 'odds_1st_half_under05')]
QUOTEN_SUMME = (1.00, 1.20)


def saeubern(k):
    """Macht aus Platzhaltern der Quelle ein ehrliches "fehlt" (None bzw. Quote 0). Mehrfach anwendbar.

    - FootyStats schreibt bei fehlenden Torminuten (goal_timings_recorded != 1) als Halbzeitstand 0:0, auch wenn
      Tore fielen. Der Halbzeitstand ist dann unbekannt, nicht 0:0.
    - Torminuten -1 sind Platzhalter; 9003 steht fuer 90+3.
    - Quoten, deren Kehrwerte zusammen unter 100 % oder ueber 120 % ergeben (z. B. der Platzhalter 1,5 / 3 / 1,5),
      gelten als fehlend.
    """
    tore = (k.get('homeGoalCount') or 0) + (k.get('awayGoalCount') or 0)
    if k.get('goal_timings_recorded') != 1 and tore > 0:
        k['ht_goals_team_a'] = k['ht_goals_team_b'] = None
    for f in ('homeGoals', 'awayGoals'):
        k[f] = [x // 100 if x is not None and x > 130 else x for x in (k.get(f) or []) if x is None or x >= 0]
    for gruppe in QUOTEN_GRUPPEN:
        q = [k.get(f) for f in gruppe]
        if all(isinstance(x, (int, float)) and x > 1 for x in q):
            summe = sum(1 / x for x in q)
            if not QUOTEN_SUMME[0] <= summe <= QUOTEN_SUMME[1]:
                for f in gruppe:
                    k[f] = 0
    return k


def _fertig(spiele):
    return bool(spiele) and all(m['status'] in ('complete', 'canceled', 'cancelled') for m in spiele)


def saison(season_id, frisch=False, nur_speicher=False):
    """Alle Spiele einer Saison (gekuerzt), nach Anstoss sortiert. Laedt nur, wenn noetig."""
    name = f"s_{season_id}.json"
    alt = _lesen(name)
    if alt is not None:
        for m in alt['spiele']:      # auch aeltere Kopien bekommen die Saeuberung
            saeubern(m)
        if nur_speicher or _fertig(alt['spiele']):
            return alt['spiele']
        if not frisch and time.time() - alt['geladen'] < ALT_STUNDEN * 3600:
            return alt['spiele']
    elif nur_speicher:
        return None
    spiele = sorted((_kuerzen(m) for m in abruf('league-matches', season_id=season_id, max_per_page=1000)),
                    key=lambda m: (m['date_unix'] or 0, m['id']))
    _schreiben(name, {'geladen': time.time(), 'spiele': spiele})
    return spiele


def bestand(ab_jahr=AB_JAHR, nur_speicher=True, frisch=False, melden=None):
    """[(liga, saison, spiele)] fuer alle Saisons ab ab_jahr. Mit nur_speicher wird nichts geladen."""
    aus = []
    for l in ligen():
        for s in l['saisons']:
            if s['jahr'] < ab_jahr:
                continue
            sp = saison(s['id'], frisch=frisch, nur_speicher=nur_speicher)
            if sp is None:
                continue
            if melden:
                melden(l, s, sp)
            aus.append((l, s, sp))
    return aus


def main():
    if '--stand' in sys.argv:
        b = bestand()
        n = sum(len(sp) for _, _, sp in b)
        print(f"{len(b)} Saisons, {n} Spiele im Zwischenspeicher ({ORDNER})")
        return
    def melden(l, s, sp):
        fertig = sum(1 for m in sp if m['status'] == 'complete')
        print(f"{l['name']:45} {s['titel']:10} {s['id']:6}  {fertig:4}/{len(sp):4} beendet", flush=True)
    bestand(nur_speicher=False, frisch='--frisch' in sys.argv, melden=melden)


if __name__ == '__main__':
    main()
