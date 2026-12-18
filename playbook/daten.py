#!/usr/bin/env python3
"""Datenabruf fuer das Programm "Playbook" (playbook/PLAYBOOK.md).

    FOOTYSTATS_KEY="$APIKEY" python3 playbook/daten.py            (alle Saisons ab 2021 laden / auffrischen)
    FOOTYSTATS_KEY="$APIKEY" python3 playbook/daten.py --frisch   (laufende Saisons neu abrufen)

Quelle ist nur FootyStats. Jede Saison wird einmal abgerufen und verkleinert (nur die Felder aus FELDER)
in playbook/daten/ abgelegt; dieser Ordner wird nicht committet. Abgeschlossene Saisons werden nie neu
abgerufen, laufende nach MAX_ALTER Stunden. Der Schluessel kommt aus der Umgebung und wird nie ausgegeben.
"""
import gzip, json, os, sys, time, urllib.error, urllib.parse, urllib.request

FS = "https://api.football-data-api.com/"
HIER = os.path.dirname(os.path.abspath(__file__))
ORDNER = os.path.join(HIER, 'daten')
AB_JAHR = 2021          # erste geladene Saison (Startjahr); 2021 und 2022 sind nur Vorlauf
MAX_ALTER = 6           # Stunden, nach denen eine laufende Saison neu abgerufen wird
NICHT_WETTEN = ('Europe ', 'International ')   # Europapokal: nur fuer Ruhetage; Nations League: gar nicht

FELDER = """id homeID awayID home_name away_name status game_week date_unix competition_id no_home_away
homeGoalCount awayGoalCount totalGoalCount ht_goals_team_a ht_goals_team_b homeGoals awayGoals
goal_timings_recorded team_a_corners team_b_corners team_a_fh_corners team_b_fh_corners corner_timings_recorded
team_a_cards_num team_b_cards_num team_a_yellow_cards team_b_yellow_cards team_a_red_cards team_b_red_cards
team_a_cards_0_10_min team_b_cards_0_10_min card_timings_recorded team_a_possession team_b_possession
team_a_shots team_b_shots team_a_shotsOnTarget team_b_shotsOnTarget refereeID team_a_penalties_won
team_b_penalties_won pens_recorded team_a_xg team_b_xg over05 over15 over25 over35 over45 btts
odds_ft_1 odds_ft_x odds_ft_2 odds_ft_over05 odds_ft_over15 odds_ft_over25 odds_ft_over35 odds_ft_over45
odds_ft_under25 odds_ft_under35 odds_ft_under45 odds_btts_yes odds_btts_no odds_doublechance_1x
odds_doublechance_12 odds_doublechance_x2 odds_1st_half_over05 odds_1st_half_over15 odds_1st_half_under05
odds_2nd_half_over05 odds_2nd_half_over15 odds_win_to_nil_1 odds_win_to_nil_2""".split()


class Quelle(Exception):
    pass


def schluessel():
    key = os.environ.get('FOOTYSTATS_KEY') or os.environ.get('APIKEY')
    if not key:
        sys.exit("FOOTYSTATS_KEY fehlt: beim Aufruf FOOTYSTATS_KEY=\"$APIKEY\" mitgeben.")
    return key


def abruf(endpoint, **params):
    """Eine Abfrage. Fehlertexte nennen nie die Adresse (sie enthaelt den Schluessel)."""
    url = FS + endpoint + "?" + urllib.parse.urlencode({**params, 'key': schluessel()})
    for versuch in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=120) as r:
                d = json.loads(r.read())
            if not d.get('success', True):
                raise Quelle(f"{endpoint}: {d.get('message')}")
            return d
        except urllib.error.HTTPError as e:
            if e.code == 417:
                sys.exit("HTTP 417: Stundenlimit der FootyStats-API erreicht. Warten, nicht sofort erneut abfragen.")
            if e.code in (500, 502, 503, 504) and versuch < 2:
                time.sleep(3 * (versuch + 1))
                continue
            raise Quelle(f"{endpoint}: HTTP {e.code}")
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ConnectionError) as e:
            if versuch < 2:
                time.sleep(3 * (versuch + 1))
                continue
            raise Quelle(f"{endpoint}: {type(e).__name__}")


def startjahr(jahr):
    """20232024 -> 2023, 2024 -> 2024."""
    jahr = int(jahr)
    return jahr // 10000 if jahr > 9999 else jahr


def ligen(frisch=False):
    """Ligen des Abos: [{name, land, saisons: [(season_id, startjahr)]}], eine Woche zwischengespeichert."""
    os.makedirs(ORDNER, exist_ok=True)
    pfad = os.path.join(ORDNER, 'ligen.json')
    if frisch or not os.path.exists(pfad) or time.time() - os.path.getmtime(pfad) > 7 * 86400:
        d = abruf('league-list', chosen_leagues_only='true')['data']
        aus = [{'name': l['name'], 'land': l.get('country') or '',
                'saisons': sorted((s['id'], startjahr(s['year'])) for s in l.get('season', []))} for l in d]
        with open(pfad, 'w') as f:
            json.dump(aus, f)
    with open(pfad) as f:
        return json.load(f)




def saison(season_id, laufend=False, frisch=False):
    """Alle Spiele einer Saison (verkleinert). Aus dem Zwischenspeicher, wenn vorhanden und frisch genug."""
    os.makedirs(ORDNER, exist_ok=True)
    pfad = os.path.join(ORDNER, f'{season_id}.json.gz')
    if os.path.exists(pfad):
        alter = (time.time() - os.path.getmtime(pfad)) / 3600
        if not laufend or (not frisch and alter < MAX_ALTER):
            with gzip.open(pfad, 'rt') as f:
                return json.load(f)
    spiele, seite = [], 1
    while True:
        d = abruf('league-matches', season_id=season_id, max_per_page=1000, page=seite)
        spiele += [{k: m.get(k) for k in FELDER} for m in d['data']]
        if seite >= int(d.get('pager', {}).get('max_page', 1)):
            gesamt = int(d.get('pager', {}).get('total_results', len(spiele)))
            break
        seite += 1
    if len(spiele) != gesamt or len({m['id'] for m in spiele}) != len(spiele):
        raise Quelle(f"Saison {season_id}: {len(spiele)} Spiele geladen, {gesamt} gemeldet, oder doppelte IDs")
    with gzip.open(pfad, 'wt') as f:
        json.dump(spiele, f)
    return spiele


def _minute(t):
    s = str(t).strip().replace("'", '')
    a, _, b = s.partition('+')
    try:
        a, b = int(a), int(b) if b else 0
    except ValueError:
        return None
    if a >= 4500 and a // 100 in (45, 90):      # die Quelle schreibt vereinzelt "9005" fuer 90+5
        a, b = a // 100, a % 100
    return a, b


def bereinige(m):
    """Drei Eigenheiten der Quelle, einmal beim Laden behoben (gefunden bei der Gegenpruefung am 09.12.2026):
    1 Verlaengerung: In Entscheidungsspielen (game_week 0) zaehlt die Quelle Tore nach der 90. Minute mit.
      Buchmacher rechnen nach 90 Minuten ab. Solche Spiele bekommen den Stand nach 90 Minuten (fuer Form
      und Tabelle) und das Kennzeichen verlaengerung=True - ihre Wetten werden nicht gewertet.
    2 Halbzeit: Sind die Torminuten nicht erfasst, steht der Halbzeitstand als 0:0 da, obwohl Tore fielen.
      Er wird dann auf -1 ("nicht erfasst") gesetzt.
    3 Quote Over 0.5: Liegt sie nicht unter der Quote fuer Over 1.5, ist sie keine Vorab-Quote - geloescht."""
    m['verlaengerung'] = False
    if m.get('status') == 'complete' and m.get('goal_timings_recorded') == 1:
        mins = {f: [_minute(t) for t in m.get(f) or []] for f in ('homeGoals', 'awayGoals')}
        if (m.get('game_week') or 0) <= 0 and any(x and x[0] > 90 for v in mins.values() for x in v):
            m['verlaengerung'] = True
            for feld, zahl in (('homeGoals', 'homeGoalCount'), ('awayGoals', 'awayGoalCount')):
                m[feld] = [t for t, x in zip(m[feld], mins[feld]) if x and x[0] <= 90]
                m[zahl] = len(m[feld])
            m['totalGoalCount'] = m['homeGoalCount'] + m['awayGoalCount']
    if m.get('status') == 'complete' and m.get('goal_timings_recorded') != 1 and m['homeGoalCount'] + m['awayGoalCount'] > 0:
        m['ht_goals_team_a'] = m['ht_goals_team_b'] = -1
    a, b = m.get('odds_ft_over05') or 0, m.get('odds_ft_over15') or 0
    if a > 1 and b > 1 and a >= b:
        m['odds_ft_over05'] = 0
    return m


def lade(frisch=False, ab=AB_JAHR, still=False, jetzt=None):
    """Alle Spiele aller Ligen ab dem Startjahr, zeitlich sortiert. Jedes Spiel traegt zusaetzlich
    liga, land, jahr (Startjahr der Saison) und wetten (False = Europapokal, nur fuer Ruhetage)."""
    jetzt = jetzt or time.time()
    dies = time.gmtime(jetzt).tm_year
    alle = []
    for l in ligen():
        if l['name'].startswith('International '):
            continue
        for sid, jahr in l['saisons']:
            if jahr < ab:
                continue
            laufend = jahr >= dies - 1
            try:
                sp = saison(sid, laufend=laufend, frisch=frisch)
            except Quelle as e:
                print(f"  fehlt: {l['name']} {jahr} ({e})", file=sys.stderr)
                continue
            if not still:
                print(f"  {l['name']} {jahr}: {len(sp)} Spiele", file=sys.stderr)
            for m in sp:
                bereinige(m)
                m['liga'], m['land'], m['jahr'] = l['name'], l['land'], jahr
                m['wetten'] = not l['name'].startswith(NICHT_WETTEN)
                alle.append(m)
    alle.sort(key=lambda m: (m['date_unix'] or 0, m['id']))
    return alle


if __name__ == '__main__':
    sp = lade(frisch='--frisch' in sys.argv)
    print(f"{len(sp)} Spiele, {len({m['competition_id'] for m in sp})} Saisons, "
          f"{len({m['liga'] for m in sp})} Wettbewerbe")
