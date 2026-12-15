#!/usr/bin/env python3
"""Daten- und News-Topf je Spiel fuer das System "Spielbild" (spielbild/SPIELBILD.md).

    FOOTYSTATS_KEY="$APIKEY" python3 spielbild/topf.py --liste 2026-12-06 [Teil des Liga- oder Teamnamens]
    FOOTYSTATS_KEY="$APIKEY" python3 spielbild/topf.py 8572550 8572546 [--ordner ausgabe/2026-12-06]
    FOOTYSTATS_KEY="$APIKEY" python3 spielbild/topf.py 8572550,af=1575246,sm=19735091   (Zuordnung von Hand)
    python3 spielbild/topf.py --suche 17210 schalke dortm   (Spiel in einer Saison suchen, wenn es in der Tagesliste fehlt)
    python3 spielbild/topf.py --felder        (Zeile -> API-Feld)

Je Spiel entstehen zwei Dateien im Ordner (Standard: ausgabe/): <id>_<heim>-<gast>.md (zum Lesen)
und .json (dieselben Werte fuer die Gegenpruefung). Der Topf enthaelt nur, was die Quellen liefern:

  FootyStats    Teamfelder der Saison (gesamt / zu Hause / auswaerts) und der letzten 10 / 6 / 5 Spiele,
                Spielliste, Ergebnisbild (BTTS gegen Over, Schnitt ohne das eine Ausreisser-Spiel), Bilanz gegen
                obere/untere Tabellenhaelfte, Torminuten, Liga-Torniveau, Tabelle, Restprogramm, direkter Vergleich,
                Quoten (bei neu gebautem Topf mit der Bewegung seit dem ersten). Jede Abfrage zweimal verglichen.
  API-Football  Ausfaelle, Kader mit Einsatzminuten und Toren, Aufstellung (sobald da),
                Spielplan aller Wettbewerbe (Ruhetage, naechste Spiele), deutlichste Niederlage der letzten sechs
                Spiele mit der Startelf von damals, Tabelle zur Gegenprobe.
  Sportmonks    Ausfaelle mit Art, Beginn und verpassten Spielen, voraussichtliche Aufstellung,
                Schiedsrichter - nur in den Ligen des gebuchten Pakets, sonst "nicht zugeordnet".
  Sports Mole   Vorschau mit Team News und moeglichen Aufstellungen.

Bild, Maerkte und Tipp schreibt das Skript NICHT. Fehlt etwas, steht dort "fehlt" - nichts wird
geschaetzt. Zeilen mit "(gezaehlt)" oder "(berechnet)" sind aus Einzelspielen der Quelle gerechnet.
Die Schluessel kommen aus der Umgebung und werden nie ausgegeben.
"""
import difflib, html, json, os, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

FS = "https://api.football-data-api.com/"
AF = "https://v3.football.api-sports.io/"
SM = "https://api.sportmonks.com/v3/football/"
MOLE = "https://www.sportsmole.co.uk"
HIER = os.path.dirname(os.path.abspath(__file__))
SAISON = ['overall', 'home', 'away']
LETZTE = [10, 6, 5]
SPALTEN = SAISON + [f'L{n}' for n in LETZTE]
DEUTSCH = {'overall': 'gesamt', 'home': 'zu Hause', 'away': 'auswärts'}
# FootyStats nennt bei Europapokal und Länderspielen einen Erdteil, API-Football "World".
UEBER_LAENDER = {'europe', 'europa', 'world', 'international', 'south america', 'north america', 'asia', 'africa',
                 'oceania', 'north central america'}
KOPFZEILE = "| | gesamt | zu Hause | auswärts | L10 | L6 | L5 |\n|---|---|---|---|---|---|---|"

# (Zeile, API-Feld) je Gruppe. "{}" = overall/home/away. "gez:..." = aus den Ligaspielen gezaehlt.
GRUPPEN = [
    ('Stärke und Ergebnisse', [
        ('Spiele', 'seasonMatchesPlayed_{}'), ('Siege', 'seasonWinsNum_{}'), ('Remis', 'seasonDrawsNum_{}'),
        ('Niederlagen', 'seasonLossesNum_{}'), ('Punkte pro Spiel', 'seasonPPG_{}'),
        ('Tabellenplatz', 'leaguePosition_{}'), ('Tordifferenz', 'seasonGoalDifference_{}'),
        ('Siegquote %', 'winPercentage_{}'), ('Remisquote %', 'drawPercentage_{}'),
        ('Niederlagenquote %', 'losePercentage_{}'),
        ('Punkte pro Spiel nur 1. Halbzeit', 'HTPPG_{}'), ('Punkte pro Spiel nur 2. Halbzeit', 'ppg_2hg_{}')]),
    ('Angriff', [
        ('Tore', 'seasonScoredNum_{}'), ('Tore pro Spiel', 'seasonScoredAVG_{}'),
        ('xG für pro Spiel', 'xg_for_avg_{}'), ('Schüsse pro Spiel', 'shotsAVG_{}'),
        ('Schüsse aufs Tor pro Spiel', 'shotsOnTargetAVG_{}'), ('Ohne eigenes Tor %', 'seasonFTSPercentage_{}'),
        ('Tore 1. Halbzeit pro Spiel', 'scoredAVGHT_{}'), ('Tore 2. Halbzeit pro Spiel', 'scored_2hg_avg_{}'),
        ('Gefährliche Angriffe pro Spiel', 'dangerous_attacks_avg_{}'), ('Angriffe pro Spiel', 'attacks_avg_{}'),
        ('Ballbesitz %', 'possessionAVG_{}'), ('Ecken pro Spiel', 'cornersAVG_{}'),
        ('Abseits pro Spiel', 'offsidesTeamAVG_{}')]),
    ('Abwehr', [
        ('Gegentore', 'seasonConcededNum_{}'), ('Gegentore pro Spiel', 'seasonConcededAVG_{}'),
        ('xG dagegen pro Spiel', 'xg_against_avg_{}'), ('Schüsse gegen pro Spiel (gezählt)', 'gez:schuesse'),
        ('Schüsse aufs Tor gegen pro Spiel (gezählt)', 'gez:aufstor'), ('Zu null %', 'seasonCSPercentage_{}'),
        ('Gegentore 1. Halbzeit pro Spiel', 'concededAVGHT_{}'),
        ('Gegentore 2. Halbzeit pro Spiel', 'conceded_2hg_avg_{}'), ('Ecken gegen pro Spiel', 'cornersAgainstAVG_{}')]),
    ('Torprofil der Spiele', [
        ('Tore beider Teams pro Spiel', 'seasonAVG_{}'), ('Over 1.5 %', 'seasonOver15Percentage_{}'),
        ('Over 2.5 %', 'seasonOver25Percentage_{}'), ('Over 3.5 %', 'seasonOver35Percentage_{}'),
        ('Under 2.5 %', 'seasonUnder25Percentage_{}'), ('BTTS %', 'seasonBTTSPercentage_{}'),
        ('Tore 1. Halbzeit beider Teams pro Spiel', 'AVGHT_{}'),
        ('Tore 2. Halbzeit beider Teams pro Spiel (AVG_2hg)', 'AVG_2hg_{}'),
        ('In beiden Halbzeiten getroffen %', 'scoredBothHalvesPercentage_{}')]),
    ('Spielverlauf', [
        ('Erstes Tor erzielt %', 'firstGoalScoredPercentage_{}'), ('Führung zur Pause %', 'leadingAtHTPercentage_{}'),
        ('Remis zur Pause %', 'drawingAtHTPercentage_{}'), ('Rückstand zur Pause %', 'trailingAtHTPercentage_{}'),
        ('BTTS und Sieg %', 'BTTS_and_win_percentage_{}'), ('BTTS und Remis %', 'BTTS_and_draw_percentage_{}'),
        ('BTTS und Niederlage %', 'BTTS_and_lose_percentage_{}'),
        ('2. Halbzeit gewonnen %', 'wins_2hg_percentage_{}')]),
    ('Härte', [('Karten pro Spiel', 'cardsAVG_{}'), ('Fouls pro Spiel', 'foulsAVG_{}')]),
]
NUR_SAISON = {'Tabellenplatz'}  # in /lastx steht dort 0
MINUTEN = ['0_to_15', '16_to_30', '31_to_45', '46_to_60', '61_to_75', '76_to_90']
KOPF_FELDER = ['id', 'homeID', 'awayID', 'home_name', 'away_name', 'competition_id', 'date_unix', 'status',
               'game_week', 'stadium_name']
MARKT_FELDER = ['odds_ft_1', 'odds_ft_x', 'odds_ft_2', 'odds_ft_over25', 'odds_ft_under25', 'odds_btts_yes',
                'odds_btts_no']
KONTEXT_FELDER = ['team_a_xg_prematch', 'team_b_xg_prematch', 'btts_potential', 'o25_potential', 'u25_potential',
                  'avg_potential']
NAMENSMUELL = {'fc', 'cf', 'sc', 'sv', 'ac', 'as', 'afc', 'cd', 'ud', 'rc', 'fk', 'sk', 'bk', 'if', 'ssc', 'us',
               'ca', 'club', 'de', 'the', 'calcio', 'vfb', 'vfl', 'tsg', 'fsv', 'bsc', 'rcd', 'sd', 'ss', 'og',
               'ogc', 'ol', 'om', 'utd', 'cp', 'ec', 'se', 'aa', 'cr', 'sk', 'nk', 'kv', 'krc', 'rsc', 'ks', 'gks'}
ANDERES_TEAM = {'ii', 'iii', 'b', 'c', 'u17', 'u18', 'u19', 'u20', 'u21', 'u23', 'jong', 'women', 'w', 'femenino',
                'feminine', 'frauen', 'reserves', 'reserve', 'youth', 'amateure', 'castilla', '2'}


# ---------- Abruf ----------

class Quelle(Exception):
    pass


def http(url, kopf=None, roh=False):
    """Eine Abfrage. Fehlertexte nennen nie die Adresse (sie kann einen Schluessel enthalten)."""
    for versuch in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0', **(kopf or {})})
            with urllib.request.urlopen(req, timeout=60) as r:
                b = r.read()
            return b.decode('utf-8', 'replace') if roh else json.loads(b)
        except urllib.error.HTTPError as e:
            if e.code in (500, 502, 503, 504) and versuch < 2:
                time.sleep(2 * (versuch + 1))
                continue
            raise Quelle(f"HTTP {e.code}")
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ConnectionError) as e:
            if versuch < 2:
                time.sleep(2 * (versuch + 1))
                continue
            raise Quelle(type(e).__name__)


_fs = {}


def fs(endpoint, lesung=0, **params):
    """FootyStats ist die Grundlage: ohne sie kein Topf. Je Lesung ein eigener Zwischenspeicher."""
    key = os.environ.get('FOOTYSTATS_KEY') or os.environ.get('APIKEY')
    if not key:
        sys.exit("FOOTYSTATS_KEY fehlt: beim Aufruf FOOTYSTATS_KEY=\"$APIKEY\" mitgeben.")
    k = (endpoint, tuple(sorted(params.items())), lesung)
    if k not in _fs:
        try:
            d = http(FS + endpoint + "?" + urllib.parse.urlencode({**params, 'key': key}))
        except Quelle as e:
            if '417' in str(e):
                sys.exit("HTTP 417: Stundenlimit der FootyStats-API erreicht. Warten, nicht sofort erneut abfragen.")
            sys.exit(f"FootyStats-Fehler bei {endpoint}: {e}")
        if not d.get('success', True):
            sys.exit(f"FootyStats-Fehler bei {endpoint}: {d.get('message')}")
        _fs[k] = d['data']
    return _fs[k]


_af = {}


def af(pfad, **params):
    k = (pfad, tuple(sorted(params.items())))
    if k not in _af:
        kopf = {'x-apisports-key': os.environ['API_FOOTBALL_KEY']} if os.environ.get('API_FOOTBALL_KEY') else None
        d = http(AF + pfad + "?" + urllib.parse.urlencode(params), kopf)
        if d.get('errors'):
            raise Quelle(f"API-Football meldet: {json.dumps(d['errors'], ensure_ascii=False)[:120]}")
        _af[k] = d
    return _af[k]


_sm = {}


def sm(pfad, **params):
    """Sportmonks. Der Zugang steht in der Umgebung (SPORTMONKS_API_TOKEN) und wird nie ausgegeben."""
    k = (pfad, tuple(sorted(params.items())))
    if k not in _sm:
        if not os.environ.get('SPORTMONKS_API_TOKEN'):
            raise Quelle("Zugang fehlt in der Umgebung (SPORTMONKS_API_TOKEN)")
        d = http(SM + pfad + "?" + urllib.parse.urlencode({**params, 'api_token': os.environ['SPORTMONKS_API_TOKEN']}, safe=';.'))
        if 'data' not in d:
            raise Quelle(f"Sportmonks meldet: {str(d.get('message'))[:120]}")
        _sm[k] = d
    return _sm[k]


# ---------- Namen und Zahlen ----------

def woerter(name):
    s = str(name or '').lower().translate(str.maketrans({'ı': 'i', 'ø': 'o', 'ł': 'l', 'đ': 'd', 'ß': 'ss', 'æ': 'ae', 'œ': 'oe', 'ð': 'd', 'þ': 'th'}))
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return [w for w in re.sub(r'[^a-z0-9]+', ' ', s).split() if w not in NAMENSMUELL] or \
           re.sub(r'[^a-z0-9]+', ' ', s).split()


def aehnlich(a, b):
    """0..1. Zweite Mannschaften, Jugend und Frauen sind nie dasselbe Team wie die erste Mannschaft."""
    wa, wb = woerter(a), woerter(b)
    if not wa or not wb or (set(wa) & ANDERES_TEAM) != (set(wb) & ANDERES_TEAM):
        return 0.0
    kurz, lang = (wa, wb) if len(wa) <= len(wb) else (wb, wa)
    treffer = sum(any(x == y or (min(len(x), len(y)) >= 4 and (x.startswith(y) or y.startswith(x))) for y in lang)
                  for x in kurz)
    return max(difflib.SequenceMatcher(None, ' '.join(wa), ' '.join(wb)).ratio(), treffer / len(kurz))


def paarung(heim, gast, kandidaten):
    """kandidaten: [(objekt, heimname, gastname)]. Liefert (objekt, hinweis) oder (None, grund).
    Sicher: beide Namen passen. Sonst nur, wenn ein Name sehr sicher passt (ein Team spielt zu einer
    Anstosszeit nur ein Spiel) - dann mit sichtbarem Hinweis."""
    bewertet = sorted(((min(aehnlich(heim, h), aehnlich(gast, g)), max(aehnlich(heim, h), aehnlich(gast, g)), o, h, g)
                       for o, h, g in kandidaten), key=lambda x: (-x[0], -x[1]))
    if not bewertet:
        return None, "kein Spiel zur selben Anstoßzeit"
    beste = bewertet[0]
    zweite = bewertet[1][0] if len(bewertet) > 1 else 0
    if beste[0] >= 0.7 and beste[0] - zweite >= 0.15:
        return beste[2], None
    sicher = [x for x in bewertet if x[1] >= 0.85 and x[0] > 0]
    if len(sicher) == 1:
        return sicher[0][2], f"ein Teamname weicht ab ({sicher[0][3]} – {sicher[0][4]}); Zuordnung über Anstoßzeit und das andere Team"
    return None, "zur selben Anstoßzeit kein Spiel mit diesen Teams"


def zahl(d, k):
    v = (d or {}).get(k)
    if isinstance(v, list):  # seasonGoals_home usw.: ein Eintrag je Tor
        return len(v)
    if isinstance(v, bool):
        return None
    return v if isinstance(v, (int, float)) else None


def f(v, einheit=''):
    if v is None or v == '':
        return 'fehlt'
    if isinstance(v, float):
        v = round(v, 2)
        if v == int(v):
            v = int(v)
    return str(v).replace('.', ',') + einheit


def schnitt(werte, stellen=2):
    werte = [w for w in werte if isinstance(w, (int, float))]
    return round(sum(werte) / len(werte), stellen) if werte else None


def zeit(ts, zone='UTC', fmt='%d.%m.%Y %H:%M'):
    return datetime.fromtimestamp(ts, ZoneInfo(zone)).strftime(fmt)


# ---------- FootyStats ----------

def ligaspiele(spiele, tid, vor):
    """Fertige Ligaspiele eines Teams vor dem Anpfiff, aelteste zuerst, aus Sicht des Teams."""
    aus = []
    for m in sorted(spiele, key=lambda x: x['date_unix']):
        if m.get('status') != 'complete' or m['date_unix'] >= vor or tid not in (m['homeID'], m['awayID']):
            continue
        h = m['homeID'] == tid
        a, b = ('team_a', 'team_b') if h else ('team_b', 'team_a')

        def w(feld, seite):
            v = m.get(f'{seite}_{feld}')
            return v if isinstance(v, (int, float)) and v >= 0 else None
        hat_schuesse = (w('shotsOnTarget', a) or 0) + (w('shotsOnTarget', b) or 0) + (w('shots', a) or 0) > 0
        aus.append({
            'datum': m['date_unix'], 'heim': h, 'gegner_id': m['awayID'] if h else m['homeID'],
            'gegner': m['away_name'] if h else m['home_name'],
            'tore': m['homeGoalCount'] if h else m['awayGoalCount'],
            'gegentore': m['awayGoalCount'] if h else m['homeGoalCount'],
            'hz_tore': m.get('ht_goals_team_a') if h else m.get('ht_goals_team_b'),
            'hz_gegentore': m.get('ht_goals_team_b') if h else m.get('ht_goals_team_a'),
            'xg': w('xg', a) or None, 'xg_gegen': w('xg', b) or None,
            'aufstor': w('shotsOnTarget', a) if hat_schuesse else None,
            'aufstor_gegen': w('shotsOnTarget', b) if hat_schuesse else None,
            'schuesse': w('shots', a) if hat_schuesse else None,
            'schuesse_gegen': w('shots', b) if hat_schuesse else None,
            'ballbesitz': w('possession', a) if (w('possession', a) or 0) > 0 else None})
    return aus


def bilanz_nach_staerke(spiele, haelfte):
    bilanz = {}
    for label, teil in (('obere Tabellenhälfte', [s for s in spiele if s['gegner_platz'] and s['gegner_platz'] <= haelfte]),
                        ('untere Tabellenhälfte', [s for s in spiele if s['gegner_platz'] and s['gegner_platz'] > haelfte])):
        bilanz[label] = {
            'spiele': len(teil), 'siege': sum(s['tore'] > s['gegentore'] for s in teil),
            'remis': sum(s['tore'] == s['gegentore'] for s in teil),
            'niederlagen': sum(s['tore'] < s['gegentore'] for s in teil),
            'tore': sum(s['tore'] for s in teil), 'gegentore': sum(s['gegentore'] for s in teil),
            'xg': schnitt([s['xg'] for s in teil]), 'xg_gegen': schnitt([s['xg_gegen'] for s in teil])}
    return bilanz


def letzte_im_wettbewerb(teil):
    """Die letzten Spiele nur in diesem Wettbewerb, aus der Spielliste gerechnet (/lastx mischt alle Wettbewerbe)."""
    return {'spiele': len(teil), 'tore': schnitt([s['tore'] for s in teil]), 'gegentore': schnitt([s['gegentore'] for s in teil]),
            'xg': schnitt([s['xg'] for s in teil]), 'xg_gegen': schnitt([s['xg_gegen'] for s in teil]),
            'zu_null': sum(s['gegentore'] == 0 for s in teil), 'ohne_tor': sum(s['tore'] == 0 for s in teil),
            'over25': sum(s['tore'] + s['gegentore'] > 2 for s in teil),
            'btts': sum(s['tore'] > 0 and s['gegentore'] > 0 for s in teil),
            'von': teil[0]['datum'] if teil else None}


def ergebnisbild(teil):
    """Aus der Spielliste gezaehlt: wie BTTS und Over 2.5 zusammenfallen (1:1 ist BTTS ohne Over, 3:0 Over ohne
    BTTS) und der Schnitt ohne das eine Spiel mit den meisten Toren bzw. Gegentoren (Lesarten 5 und 6)."""
    tore, gegen = [s['tore'] for s in teil], [s['gegentore'] for s in teil]
    btts = [x > 0 and y > 0 for x, y in zip(tore, gegen)]
    over = [x + y > 2 for x, y in zip(tore, gegen)]

    def ohne_max(w):
        return round((sum(w) - max(w)) / (len(w) - 1), 2) if len(w) > 1 else None
    return {'spiele': len(teil), 'btts_over': sum(b and o for b, o in zip(btts, over)),
            'btts_ohne_over': sum(b and not o for b, o in zip(btts, over)),
            'over_ohne_btts': sum(o and not b for b, o in zip(btts, over)),
            'weder': sum(not b and not o for b, o in zip(btts, over)),
            'tore': schnitt(tore), 'tore_max': max(tore) if tore else None, 'tore_ohne_max': ohne_max(tore),
            'gegentore': schnitt(gegen), 'gegentore_max': max(gegen) if gegen else None,
            'gegentore_ohne_max': ohne_max(gegen)}


def gegnerplatz_nachtragen(d, a):
    """Fuehrt FootyStats im Wettbewerb keinen Tabellenplatz (Europapokal: ueberall 0), kommt der Platz des
    Gegners aus der Tabelle von API-Football. Zugeordnet wird ueber die Anstosszeit der Spiele, nicht ueber Namen."""
    tabelle = a.get('tabelle_alle') or []
    if a.get('status') != 'zugeordnet' or not tabelle:
        return
    rang = {r['id']: r['platz'] for r in tabelle}
    for seite, schluessel in (('heim', 'heimteam'), ('gast', 'gastteam')):
        t, team = d[seite], a.get(schluessel) or {}
        if any(s['gegner_platz'] for s in t['alle']) or not team.get('gegner_nach_zeit'):
            continue
        gegner = {int(k): v for k, v in team['gegner_nach_zeit'].items()}
        for s in t['alle'] + t['spiele']:
            s['gegner_platz'] = rang.get(gegner.get(s['datum']))
        if any(s['gegner_platz'] for s in t['alle']):
            t['bilanz'] = bilanz_nach_staerke(t['alle'], len(tabelle) / 2)
            t['platz_quelle'] = 'API-Football'


def teamwerte(teams, lastx, spiele, tid, vor):
    t = next((x for x in teams if x.get('id') == tid), None)
    st = (t or {}).get('stats') or {}
    lx = {n: (next((x for x in lastx if x.get('last_x_match_num') == n and x.get('id') == tid), None) or {}).get('stats')
          for n in LETZTE}
    eigene = ligaspiele(spiele, tid, vor)
    teile = {'overall': eigene, 'home': [s for s in eigene if s['heim']], 'away': [s for s in eigene if not s['heim']],
             **{f'L{n}': eigene[-n:] for n in LETZTE}}
    w = {}
    for _, zeilen in GRUPPEN:
        for name, feld in zeilen:
            for sp in SPALTEN:
                if feld.startswith('gez:'):
                    k = 'schuesse_gegen' if feld == 'gez:schuesse' else 'aufstor_gegen'
                    v = schnitt([s[k] for s in teile[sp]])
                elif sp in SAISON:
                    v = zahl(st, feld.format(sp))
                else:
                    v = None if name in NUR_SAISON else zahl(lx[int(sp[1:])], feld.format('overall'))
                w[f'{name}|{sp}'] = v
    minuten = {f'{art}|{sp}': [zahl(st, f'goals_{art}_min_{m}' + ('' if sp == 'overall' else '_' + sp)) for m in MINUTEN]
               for art in ('scored', 'conceded') for sp in SAISON}
    platz = {x.get('id'): zahl(x.get('stats'), 'leaguePosition_overall') for x in teams}
    for s in eigene:
        s['gegner_platz'] = platz.get(s['gegner_id'])
    nur_liga = {f'L{n}': letzte_im_wettbewerb(eigene[-n:]) for n in LETZTE}
    alle = [{'datum': x['datum'], 'heim': x['heim'], 'gegner': x['gegner'], 'gegner_platz': x['gegner_platz'],
             'tore': x['tore'], 'gegentore': x['gegentore'], 'xg': x['xg'], 'xg_gegen': x['xg_gegen']} for x in eigene]
    return {'name': (t or {}).get('name'), 'werte': w, 'minuten': minuten, 'spiele': eigene[-10:],
            'bilanz': bilanz_nach_staerke(alle, len(teams) / 2), 'platz_quelle': 'FootyStats', 'nur_liga': nur_liga,
            'alle': alle, 'ergebnisbild': {sp: ergebnisbild(teile[sp]) for sp in SPALTEN},
            'noch_spiele': sum(1 for m in spiele if tid in (m['homeID'], m['awayID']) and m.get('status') == 'incomplete'
                               and m['date_unix'] >= vor),
            'spiele_mit_schussdaten': sum(s['aufstor_gegen'] is not None for s in eigene)}


def torniveau(spiele, vor=None):
    fertig = [m for m in spiele if m.get('status') == 'complete' and (vor is None or m['date_unix'] < vor)]
    if not fertig:
        return None
    n = len(fertig)
    tore = [m['homeGoalCount'] + m['awayGoalCount'] for m in fertig]

    def beide(feld, null_zaehlt=False):
        """Werte beider Teams. Bei Schuessen zaehlt eine echte 0 mit, wenn das Spiel Schussdaten hat."""
        aus = []
        for m in fertig:
            x, y = m.get(f'team_a_{feld}'), m.get(f'team_b_{feld}')
            if not all(isinstance(v, (int, float)) and v >= 0 for v in (x, y)):
                continue
            hat_daten = x + y > 0 or (m.get('team_a_shots') or 0) + (m.get('team_b_shots') or 0) > 0
            aus += [v for v in (x, y) if v > 0 or (null_zaehlt and hat_daten)]
        return aus
    return {'spiele': n, 'tore': round(sum(tore) / n, 2), 'over25': round(100 * sum(x >= 3 for x in tore) / n),
            'btts': round(100 * sum(m['homeGoalCount'] > 0 and m['awayGoalCount'] > 0 for m in fertig) / n),
            'heimsieg': round(100 * sum(m['homeGoalCount'] > m['awayGoalCount'] for m in fertig) / n),
            'remis': round(100 * sum(m['homeGoalCount'] == m['awayGoalCount'] for m in fertig) / n),
            'auswaertssieg': round(100 * sum(m['homeGoalCount'] < m['awayGoalCount'] for m in fertig) / n),
            'aufstor_je_team': schnitt(beide('shotsOnTarget', True)), 'xg_je_team': schnitt(beide('xg'))}


def saisons():
    """season_id -> (Liganame, Land, season_id der Vorsaison)."""
    aus = {}
    for l in fs('league-list', chosen_leagues_only='true'):
        s = sorted(l['season'], key=lambda x: str(x['year']))
        for i, x in enumerate(s):
            aus[x['id']] = (l['name'], x.get('country') or '', s[i - 1]['id'] if i else None)
    return aus


def footystats(mid, lesung):
    m = fs('match', lesung, match_id=mid)
    m = m[0] if isinstance(m, list) else m
    sid, vor = m['competition_id'], m['date_unix']
    liga, land, vid = saisons().get(sid, (None, '', None))
    teams = fs('league-teams', lesung, season_id=sid, include='stats')
    spiele = fs('league-matches', lesung, season_id=sid, max_per_page=1000)
    vorsaison = fs('league-matches', lesung, season_id=vid, max_per_page=1000) if vid else []
    tab = fs('league-tables', lesung, season_id=sid)
    tab = (tab.get('league_table') or tab.get('all_matches_table_overall') or []) if isinstance(tab, dict) else []
    h2h = m.get('h2h') or {}
    namen = {m['homeID']: m['home_name'], m['awayID']: m['away_name']}
    return {
        'kopf': {k: m.get(k) for k in KOPF_FELDER}, 'liga': liga, 'land': land,
        'heim': teamwerte(teams, fs('lastx', lesung, team_id=m['homeID']), spiele, m['homeID'], vor),
        'gast': teamwerte(teams, fs('lastx', lesung, team_id=m['awayID']), spiele, m['awayID'], vor),
        'torniveau': {'laufende Saison': torniveau(spiele, vor), 'Vorsaison': torniveau(vorsaison) if vid else None},
        'tabelle': [{'platz': i + 1, 'name': x.get('cleanName') or x.get('name'), 'spiele': x.get('matchesPlayed'),
                     'punkte': x.get('points'), 'tore': x.get('seasonGoals'), 'gegentore': x.get('seasonConceded'),
                     'id': x.get('id')} for i, x in enumerate(tab)],
        'h2h': {'bilanz': h2h.get('previous_matches_results'), 'torwerte': h2h.get('betting_stats'),
                'spiele': [{'datum': x['date_unix'], 'heim': namen.get(x['team_a_id'], x['team_a_id']),
                            'gast': namen.get(x['team_b_id'], x['team_b_id']),
                            'ergebnis': f"{x['team_a_goals']}:{x['team_b_goals']}"}
                           for x in sorted(h2h.get('previous_matches_ids') or [], key=lambda x: -x['date_unix'])[:6]]},
        'markt': {k: (zahl(m, k) if (zahl(m, k) or 0) > 1 else None) for k in MARKT_FELDER},
        'kontext': {k: (zahl(m, k) if (zahl(m, k) or -1) >= 0 else None) for k in KONTEXT_FELDER}}


def flach(x, pfad=''):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from flach(v, f'{pfad}/{k}')
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from flach(v, f'{pfad}/{i}')
    else:
        yield pfad, x


# ---------- API-Football ----------

def af_spieler(team, saison, liga):
    aus, seite = {}, 1
    while seite <= 5:
        d = af('players', team=team, season=saison, league=liga, page=seite)
        for p in d['response']:
            e = aus.setdefault(p['player']['id'], {'id': p['player']['id'], 'name': p['player']['name'],
                                                   'voll': f"{p['player'].get('firstname') or ''} {p['player'].get('lastname') or ''}".strip(),
                                                   'pos': None, 'einsaetze': 0, 'startelf': 0, 'minuten': 0, 'tore': 0,
                                                   'vorlagen': 0, 'note': None})
            for s in p['statistics']:
                if s['team']['id'] != team:
                    continue
                g = s['games']
                e['pos'] = e['pos'] or g.get('position')
                e['einsaetze'] += g.get('appearences') or 0
                e['startelf'] += g.get('lineups') or 0
                e['minuten'] += g.get('minutes') or 0
                e['tore'] += s['goals'].get('total') or 0
                e['vorlagen'] += s['goals'].get('assists') or 0
                if g.get('rating'):
                    e['note'] = round(float(g['rating']), 2)
        if seite >= (d.get('paging') or {}).get('total', 1):
            break
        seite += 1
    kader = sorted(aus.values(), key=lambda x: -x['minuten'])
    for i, p in enumerate(kader):
        p['rang'] = i + 1
    return kader


def af_spielplan(team, saison, vor):
    alle = sorted(af('fixtures', team=team, season=saison)['response'], key=lambda x: x['fixture']['timestamp'])

    def kurz(x):
        h = x['teams']['home']['id'] == team
        return {'id': x['fixture']['id'], 'datum': x['fixture']['timestamp'], 'wettbewerb': x['league']['name'], 'heim': h,
                'gegner': x['teams']['away' if h else 'home']['name'],
                'tore': x['goals']['home' if h else 'away'], 'gegentore': x['goals']['away' if h else 'home'],
                'status': x['fixture']['status']['short']}
    davor = [kurz(x) for x in alle if x['fixture']['timestamp'] < vor and x['fixture']['status']['short'] in ('FT', 'AET', 'PEN')]
    danach = [kurz(x) for x in alle if x['fixture']['timestamp'] > vor and x['fixture']['status']['short'] in ('NS', 'TBD')]
    letztes = davor[-1]['datum'] if davor else None
    return {'letzte': davor[-6:], 'naechste': danach[:2],
            'ruhetage': round((vor - letztes) / 86400, 1) if letztes else None,
            'spiele_14_tage': sum(vor - x['datum'] <= 14 * 86400 for x in davor),
            'spiele_30_tage': sum(vor - x['datum'] <= 30 * 86400 for x in davor)}


def af_klare_niederlage(team, sp, kader):
    """Die Niederlage mit dem groessten Abstand unter den letzten sechs Spielen (alle Wettbewerbe) und wer von den
    elf Spielern mit den meisten Ligaminuten dabei nicht in der Startelf stand (Lesart 7)."""
    nied = [x for x in (sp or {}).get('letzte') or [] if None not in (x['tore'], x['gegentore']) and x['tore'] < x['gegentore']]
    if not nied:
        return None
    x = max(nied, key=lambda s: (s['gegentore'] - s['tore'], s['datum']))
    aus = {k: x[k] for k in ('id', 'datum', 'wettbewerb', 'heim', 'gegner', 'tore', 'gegentore')}
    lu = next((l for l in af('fixtures/lineups', fixture=x['id'])['response'] if l['team']['id'] == team), None)
    elf = {p['player']['id'] for p in (lu or {}).get('startXI') or []}
    aus['nicht_in_startelf'] = [{'id': p['id'], 'name': p['name']} for p in kader[:11] if p['id'] not in elf] if elf and kader else None
    return aus


def api_football(k, land, von_hand=None):
    aus = {'status': 'fehlt', 'hinweise': []}
    try:
        if von_hand:
            fx = af('fixtures', id=von_hand)['response']
            fx = fx[0] if fx else None
            hinweis = 'Zuordnung von Hand' if fx else None
        else:
            tag = af('fixtures', date=zeit(k['date_unix'], fmt='%Y-%m-%d'))['response']
            gleich = [(x, x['teams']['home']['name'], x['teams']['away']['name']) for x in tag
                      if x['fixture']['timestamp'] == k['date_unix']]
            fx, hinweis = paarung(k['home_name'], k['away_name'], gleich)
            if fx and hinweis and land and aehnlich(land, fx['league']['country']) < 0.7 \
                    and not (land.lower() in UEBER_LAENDER and fx['league']['country'].lower() in UEBER_LAENDER):
                fx, hinweis = None, f"Land passt nicht ({land} / {fx['league']['country']})"
            if not fx:
                andere = [(x, x['teams']['home']['name'], x['teams']['away']['name']) for x in tag
                          if min(aehnlich(k['home_name'], x['teams']['home']['name']),
                                 aehnlich(k['away_name'], x['teams']['away']['name'])) >= 0.85]
                if len(andere) == 1:
                    fx = andere[0][0]
                    hinweis = f"ANSTOSSZEIT WEICHT AB: API-Football {zeit(fx['fixture']['timestamp'])} UTC – prüfen"
        if not fx:
            aus['status'] = f"nicht zugeordnet ({hinweis})"
            return aus
    except Quelle as e:
        aus['status'] = f"nicht erreichbar ({e})"
        return aus
    if hinweis:
        aus['hinweise'].append(hinweis)
    lid, saison, fid = fx['league']['id'], fx['league']['season'], fx['fixture']['id']
    aus.update(status='zugeordnet', spiel_id=fid, heim=fx['teams']['home']['name'], gast=fx['teams']['away']['name'],
               anpfiff=fx['fixture']['timestamp'], liga=fx['league']['name'], land=fx['league']['country'],
               runde=fx['league'].get('round'), schiedsrichter=fx['fixture'].get('referee'),
               stadion=(fx['fixture'].get('venue') or {}).get('name'))

    def versuch(name, fn):
        try:
            return fn()
        except Quelle as e:
            aus['hinweise'].append(f"{name}: {e}")
            return None
    tabelle = versuch('Tabelle', lambda: af('standings', league=lid, season=saison)['response'])
    reihen = [r for g in (tabelle[0]['league']['standings'] if tabelle else []) for r in g]
    aus['tabelle_alle'] = [{'platz': r['rank'], 'name': r['team']['name'], 'id': r['team']['id']} for r in reihen]
    verletzte = versuch('Ausfälle', lambda: af('injuries', fixture=fid)['response']) or []
    aufst = versuch('Aufstellung', lambda: af('fixtures/lineups', fixture=fid)['response']) or []
    tipp = versuch('Vorhersage', lambda: af('predictions', fixture=fid)['response'])
    if tipp:
        p = tipp[0]['predictions']
        aus['vorhersage'] = {'prozent': p.get('percent'), 'rat': p.get('advice')}
    for seite in ('home', 'away'):
        tid = fx['teams'][seite]['id']
        r = next((x for x in reihen if x['team']['id'] == tid), None)
        lu = next((x for x in aufst if x['team']['id'] == tid), None)
        aus['heimteam' if seite == 'home' else 'gastteam'] = {
            'id': tid, 'name': fx['teams'][seite]['name'],
            'tabelle': r and {'platz': r['rank'], 'punkte': r['points'], 'form': r.get('form'),
                              **{sp: {'spiele': r[q]['played'], 'siege': r[q]['win'], 'remis': r[q]['draw'],
                                      'niederlagen': r[q]['lose'], 'tore': r[q]['goals']['for'],
                                      'gegentore': r[q]['goals']['against']}
                                 for sp, q in (('overall', 'all'), ('home', 'home'), ('away', 'away'))}},
            'kader': versuch('Kader', lambda: af_spieler(tid, saison, lid)) or [],
            'ausfaelle': [{'id': x['player']['id'], 'name': x['player']['name'], 'art': x['player'].get('type'),
                           'grund': x['player'].get('reason')} for x in verletzte if x['team']['id'] == tid],
            'aufstellung': lu and {'formation': lu.get('formation'),
                                   'startelf': [{'id': p['player']['id'], 'name': p['player']['name'],
                                                 'pos': p['player'].get('pos')} for p in lu.get('startXI') or []]},
            'spielplan': versuch('Spielplan', lambda: af_spielplan(tid, saison, k['date_unix'])),
            'klare_niederlage': None,
            'gegner_nach_zeit': versuch('Gegner', lambda: {
                x['fixture']['timestamp']: x['teams']['away' if x['teams']['home']['id'] == tid else 'home']['id']
                for x in af('fixtures', team=tid, season=saison)['response'] if x['league']['id'] == lid})}
        t = aus['heimteam' if seite == 'home' else 'gastteam']
        t['klare_niederlage'] = versuch('Deutlichste Niederlage', lambda: af_klare_niederlage(tid, t['spielplan'], t['kader']))
    return aus


# ---------- Sportmonks ----------

def sportmonks(k, von_hand=None):
    """Zweite Quelle fuer Ausfaelle und Aufstellung. Deckt nur die Ligen des gebuchten Pakets ab."""
    aus = {'status': 'fehlt', 'hinweise': []}
    try:
        if von_hand:
            fid, hinweis = von_hand, 'Zuordnung von Hand'
        else:
            tag, seite = [], 1
            while seite <= 20:
                d = sm(f"fixtures/date/{zeit(k['date_unix'], fmt='%Y-%m-%d')}", include='participants', per_page=50, page=seite)
                tag += d['data']
                if not (d.get('pagination') or {}).get('has_more'):
                    break
                seite += 1

            def name(x, ort):
                return next((p['name'] for p in x.get('participants') or [] if (p.get('meta') or {}).get('location') == ort), '')
            gleich = [(x, name(x, 'home'), name(x, 'away')) for x in tag if x.get('starting_at_timestamp') == k['date_unix']]
            fx, hinweis = paarung(k['home_name'], k['away_name'], gleich)
            if not fx:
                aus['status'] = f"nicht zugeordnet ({hinweis}) – Liga nicht im Sportmonks-Paket oder anderer Name"
                return aus
            fid = fx['id']
        d = sm(f'fixtures/{fid}', include='participants;sidelined.sideline.player;sidelined.sideline.type;'
                                          'referees.referee;lineups.type;formations;league')['data']
    except Quelle as e:
        aus['status'] = f"nicht erreichbar ({e})"
        return aus
    if hinweis:
        aus['hinweise'].append(hinweis)
    teil = {(p.get('meta') or {}).get('location'): p for p in d.get('participants') or []}
    aus.update(status='zugeordnet', spiel_id=d['id'], anpfiff=d.get('starting_at_timestamp'),
               heim=(teil.get('home') or {}).get('name'), gast=(teil.get('away') or {}).get('name'),
               liga=(d.get('league') or {}).get('name'),
               schiedsrichter=next((r['referee'].get('name') for r in d.get('referees') or []
                                    if r.get('type_id') == 6 and r.get('referee')), None))
    for ort, schluessel in (('home', 'heimteam'), ('away', 'gastteam')):
        tid = (teil.get(ort) or {}).get('id')
        aus[schluessel] = {
            'id': tid, 'name': (teil.get(ort) or {}).get('name'),
            'formation': next((x.get('formation') for x in d.get('formations') or [] if x.get('participant_id') == tid), None),
            'ausfaelle': [{'name': ((s.get('sideline') or {}).get('player') or {}).get('display_name'),
                           'kategorie': (s.get('sideline') or {}).get('category'),
                           'art': ((s.get('sideline') or {}).get('type') or {}).get('name'),
                           'seit': (s.get('sideline') or {}).get('start_date'), 'bis': (s.get('sideline') or {}).get('end_date'),
                           'verpasste_spiele': (s.get('sideline') or {}).get('games_missed')}
                          for s in d.get('sidelined') or [] if s.get('participant_id') == tid],
            'startelf': [x.get('player_name') for x in d.get('lineups') or []
                         if x.get('team_id') == tid and (x.get('type') or {}).get('name') == 'Lineup']}
    return aus


def gleicher_spieler(a, b):
    """Gleicher Nachname und ein gemeinsamer Anfangsbuchstabe der Vornamen (oder nur ein Name bekannt)."""
    wa, wb = woerter(a), woerter(b)
    if not wa or not wb or wa[-1] != wb[-1]:
        return False
    return len(wa) == 1 or len(wb) == 1 or bool({w[0] for w in wa[:-1]} & {w[0] for w in wb[:-1]})


# ---------- Sports Mole ----------

def text_aus(h):
    h = re.sub(r'<(script|style|figure|noscript)[\s\S]*?</\1>', '', h)
    h = re.sub(r'<h[1-4][^>]*>', '\n## ', h)
    h = re.sub(r'<(p|br|div|li|tr)[^>]*>', '\n', h)
    t = html.unescape(re.sub(r'<[^>]+>', '', h))
    return [z.strip() for z in t.split('\n') if z.strip()]


_mole = {}


def sportsmole(k):
    aus = {'status': 'fehlt'}
    try:
        if 'links' not in _mole:
            links = []
            for seite in ('/football/preview/', '/football/preview/page-2/', '/football/preview/page-3/'):
                try:
                    links += re.findall(r'href="(/football/[^"]*?/preview/([^"/]+?)-prediction[^"]*?\.html)"', http(MOLE + seite, roh=True))
                except Quelle:
                    break
            _mole['links'] = list(dict.fromkeys(links))
        kand = [(url, *slug.split('-vs-', 1)) for url, slug in _mole['links'] if '-vs-' in slug]
        kand = sorted(((max(aehnlich(k['home_name'], h), aehnlich(k['away_name'], g)), url) for url, h, g in kand), reverse=True)
        for _, url in [x for x in kand if x[0] >= 0.7][:4]:  # die Entscheidung faellt am Titel des Artikels
            seite = http(MOLE + url, roh=True)
            titel = re.search(r'<title>\s*Preview:\s*(.*?)\s+vs\.?\s+(.*?)\s+-\s+prediction', seite)
            if not titel or min(aehnlich(k['home_name'], html.unescape(titel.group(1))),
                                aehnlich(k['away_name'], html.unescape(titel.group(2)))) < 0.7:
                continue
            datum = re.search(r'"datePublished"\s*:\s*"([^"]+)"', seite)
            ts = datetime.fromisoformat(datum.group(1)).timestamp() if datum else None
            if ts is None or not (0 <= k['date_unix'] - ts <= 7 * 86400):
                aus['status'] = "Vorschau gefunden, aber Datum passt nicht zum Spiel"
                continue
            i = seite.find('itemprop="articleBody"')
            zeilen = text_aus(seite[i:] if i > 0 else seite)[1:]
            ende = next((n for n, z in enumerate(zeilen) if z.startswith('Follow us on') or z.startswith('Written by')), len(zeilen))
            zeilen = [z for z in zeilen[:ende] if not z.startswith('©') and 'please click here' not in z
                      and not re.fullmatch(r'>?[WDL]', z) and not re.search(r' form( \(all competitions\))?:$', z)]
            wo = next((n for n, z in enumerate(zeilen) if z.lower().startswith('## team news')), None)
            sagt = next((n for n, z in enumerate(zeilen) if z.lower().startswith('## we say')), len(zeilen))
            return {'status': 'gefunden', 'url': MOLE + url, 'titel': f"{html.unescape(titel.group(1))} vs {html.unescape(titel.group(2))}",
                    'veroeffentlicht': ts, 'vorschau': zeilen[:wo] if wo else zeilen[:sagt],
                    'team_news': zeilen[wo + 1:sagt] if wo is not None else [],
                    'tipp': zeilen[sagt][3:].strip() if sagt < len(zeilen) else None}
        if aus['status'] == 'fehlt':
            aus['status'] = "keine Vorschau auf den Übersichtsseiten gefunden – per Websuche suchen"
    except Quelle as e:
        aus['status'] = f"nicht erreichbar ({e})"
    return aus


# ---------- Länderquellen ----------

def laenderquellen(land, liga):
    """Liest spielbild/quellen.md: Zeilen '| Land | Quelle | Adresse | Wofür | Abruf |'."""
    aus = []
    try:
        for z in open(os.path.join(HIER, 'quellen.md'), encoding='utf-8'):
            t = [x.strip() for x in z.strip().strip('|').split('|')]
            if len(t) >= 5 and t[0] and not set(t[0]) <= set('-: ') and t[0] != 'Land':
                if t[0] == 'Überall' or any(aehnlich(t[0], x) >= 0.85 for x in (land, liga.split(' ')[0] if liga else '') if x):
                    aus.append(t[:5])
    except OSError:
        pass
    return aus


# ---------- Ausgabe ----------

def team_md(name, t):
    z = [f"### {name} – Teamfelder (FootyStats)"]
    for gruppe, zeilen in GRUPPEN:
        z += [f"\n**{gruppe}**\n", KOPFZEILE]
        z += [f"| {n} | " + ' | '.join(f(t['werte'][f'{n}|{sp}']) for sp in SPALTEN) + ' |' for n, _ in zeilen]
    z += ["\n**Tore nach Minuten** (0–15 · 16–30 · 31–45 · 46–60 · 61–75 · 76–90)\n",
          "| | gesamt | zu Hause | auswärts |", "|---|---|---|---|"]
    for art, label in (('scored', 'erzielt'), ('conceded', 'kassiert')):
        z.append(f"| {label} | " + ' | '.join(' · '.join(f(v) for v in t['minuten'][f'{art}|{sp}']) for sp in SAISON) + ' |')
    quelle = t.get('platz_quelle', 'FootyStats')
    z += [f"\n**Letzte Ligaspiele** (neueste zuerst; Platz = heutiger Tabellenplatz des Gegners, {quelle})\n",
          "| Datum | Ort | Gegner (Platz) | Ergebnis | Pause | xG | Schüsse aufs Tor | Schüsse | Ballbesitz % |",
          "|---|---|---|---|---|---|---|---|---|"]
    for s in reversed(t['spiele']):
        erg = 'S' if s['tore'] > s['gegentore'] else 'U' if s['tore'] == s['gegentore'] else 'N'
        z.append(f"| {zeit(s['datum'], fmt='%d.%m.')} | {'H' if s['heim'] else 'A'} | {s['gegner']} ({f(s['gegner_platz'])}) | "
                 f"{s['tore']}:{s['gegentore']} {erg} | {f(s['hz_tore'])}:{f(s['hz_gegentore'])} | {f(s['xg'])} : {f(s['xg_gegen'])} | "
                 f"{f(s['aufstor'])} : {f(s['aufstor_gegen'])} | {f(s['schuesse'])} : {f(s['schuesse_gegen'])} | {f(s['ballbesitz'])} |")
    for label, ort in (('Alle Heimspiele der Saison', True), ('Alle Auswärtsspiele der Saison', False)):
        z.append(f"\n{label} (älteste zuerst): " + (' · '.join(f"{x['gegner']} ({f(x['gegner_platz'])}) {x['tore']}:{x['gegentore']}"
                                                            for x in t['alle'] if x['heim'] == ort) or 'fehlt'))
    nl = t['nur_liga']
    z += ["\n**Letzte Spiele nur in diesem Wettbewerb** (berechnet aus der Spielliste – nur Spiele dieses Wettbewerbs)\n",
          "| nur dieser Wettbewerb | L10 | L6 | L5 |", "|---|---|---|---|"]
    for label, k in (('Spiele', 'spiele'), ('Tore pro Spiel', 'tore'), ('Gegentore pro Spiel', 'gegentore'),
                     ('xG für pro Spiel', 'xg'), ('xG dagegen pro Spiel', 'xg_gegen'), ('Spiele zu null', 'zu_null'),
                     ('Spiele ohne eigenes Tor', 'ohne_tor'), ('Spiele mit Over 2.5', 'over25'), ('Spiele mit BTTS', 'btts')):
        z.append(f"| {label} | " + ' | '.join(f(nl[f'L{n}'][k]) for n in LETZTE) + ' |')
    z.append("| ältestes Spiel darin | " + ' | '.join(zeit(nl[f'L{n}']['von'], fmt='%d.%m.%Y') if nl[f'L{n}']['von'] else 'fehlt' for n in LETZTE) + ' |')
    eb = t['ergebnisbild']
    z += ["\n**Ergebnisbild** (gezählt und berechnet aus der Spielliste – nur Spiele dieses Wettbewerbs; L10/L6/L5 = die letzten Spiele im Wettbewerb)\n",
          KOPFZEILE]
    for label, k in (('Spiele', 'spiele'), ('BTTS und Over 2.5', 'btts_over'), ('BTTS ohne Over 2.5 (1:1)', 'btts_ohne_over'),
                     ('Over 2.5 ohne BTTS (eine Seite ohne Tor)', 'over_ohne_btts'), ('weder BTTS noch Over 2.5', 'weder'),
                     ('Tore pro Spiel', 'tore'), ('Meiste eigene Tore in einem Spiel', 'tore_max'),
                     ('Tore pro Spiel ohne dieses eine Spiel', 'tore_ohne_max'),
                     ('Gegentore pro Spiel', 'gegentore'), ('Meiste Gegentore in einem Spiel', 'gegentore_max'),
                     ('Gegentore pro Spiel ohne dieses eine Spiel', 'gegentore_ohne_max')):
        z.append(f"| {label} | " + ' | '.join(f(eb[sp][k]) for sp in SPALTEN) + ' |')
    z += [f"\n**Bilanz nach Gegnerstärke** (berechnet aus den Ligaspielen, heutiger Tabellenplatz des Gegners, {quelle})\n",
          "| gegen | Spiele | S-U-N | Tore | xG für / dagegen pro Spiel |", "|---|---|---|---|---|"]
    for label, b in t['bilanz'].items():
        z.append(f"| {label} | {b['spiele']} | {b['siege']}-{b['remis']}-{b['niederlagen']} | {b['tore']}:{b['gegentore']} | {f(b['xg'])} / {f(b['xg_gegen'])} |")
    z.append(f"\nGezählte Zeilen: nur Liga, {t['spiele_mit_schussdaten']} Spiele mit Schussdaten. L10/L6/L5 der Teamfelder stammen aus `/lastx` (alle Wettbewerbe); die Tabelle „nur dieser Wettbewerb“ zählt nur die Spielliste.")
    return '\n'.join(z)


def kader_md(titel, a, s, spiele_saison):
    """a = API-Football-Team, s = Sportmonks-Team (jeweils oder None)."""
    z = [f"### {titel} – Kader, Ausfälle, Aufstellung"]
    kader = (a or {}).get('kader') or []
    nach_id = {p['id']: p for p in kader}
    minuten_max = (spiele_saison or 0) * 90

    def gewicht(p):
        if not p:
            return "nicht im Liga-Kader der Quelle (keine Einsatzdaten)"
        anteil = f", {round(100 * p['minuten'] / minuten_max)} % der Ligaminuten" if minuten_max else ''
        return (f"{p['pos'] or 'Position fehlt'} · {p['einsaetze']} Einsätze, {p['startelf']} Startelf, {p['minuten']} Min{anteil} · "
                f"{p['tore']} Tore, {p['vorlagen']} Vorlagen · Rang {p['rang']} nach Minuten")
    sm_liste = (s or {}).get('ausfaelle') or []
    zeilen, verbraucht = [], set()
    for x in (a or {}).get('ausfaelle') or []:
        i = next((i for i, y in enumerate(sm_liste) if i not in verbraucht and gleicher_spieler(x['name'], y['name'])), None)
        if i is not None:
            verbraucht.add(i)
        zeilen.append((x['name'], f"{x['art'] or 'fehlt'} – {x['grund'] or 'fehlt'}", None if i is None else sm_liste[i], nach_id.get(x['id'])))
    for i, y in enumerate(sm_liste):
        if i not in verbraucht:
            zeilen.append((y['name'], None, y, next((p for p in kader if gleicher_spieler(p['voll'] or p['name'], y['name'])
                                                     or gleicher_spieler(p['name'], y['name'])), None)))
    if a is None and s is None:
        z.append("\nAusfälle: fehlt (weder API-Football noch Sportmonks zugeordnet).")
    elif not zeilen:
        z.append("\nAusfälle: keine gemeldet (" + ' und '.join(n for n, q in (('API-Football', a), ('Sportmonks', s)) if q is not None)
                 + "). Das heißt nicht, dass niemand fehlt – Presse prüfen.")
    else:
        z += ["\n**Ausfälle laut den Datenanbietern**\n", "| Spieler | API-Football | Sportmonks | Gewicht in der Liga (API-Football) |", "|---|---|---|---|"]
        for name, aftext, y, p in sorted(zeilen, key=lambda r: (r[3] or {}).get('rang', 999)):
            smtext = "nicht gemeldet" if not y else (f"{y['kategorie'] or 'fehlt'}: {y['art'] or 'fehlt'}, seit {y['seit'] or 'fehlt'}"
                                                   f"{', bis ' + y['bis'] if y['bis'] else ', Ende offen'}, verpasste Spiele: {f(y['verpasste_spiele'])}")
            z.append(f"| {name} | {aftext or ('nicht gemeldet' if a is not None else 'Quelle fehlt')} | "
                     f"{smtext if s is not None else 'Quelle fehlt'} | {gewicht(p)} |")
        if s is not None:
            z.append("\n„Seit“ und „verpasste Spiele“ (Sportmonks) zeigen, ob ein Ausfall neu ist oder schon in den Daten steckt.")
    if kader:
        fehlt_ids = {x['id'] for x in (a or {}).get('ausfaelle') or []}
        fehlt_ids |= {p['id'] for p in kader if any(gleicher_spieler(p['voll'] or p['name'], y['name']) or gleicher_spieler(p['name'], y['name'])
                                                    for y in sm_liste)}
        z += ["\n**Kader nach Ligaminuten** (API-Football, die 16 meistgenutzten Spieler)\n",
              "| Rang | Spieler | Position | Einsätze | Startelf | Minuten | Tore | Vorlagen | Note | gemeldet als Ausfall |", "|---|---|---|---|---|---|---|---|---|---|"]
        for p in kader[:16]:
            z.append(f"| {p['rang']} | {p['name']} | {p['pos'] or 'fehlt'} | {p['einsaetze']} | {p['startelf']} | {p['minuten']} | {p['tore']} | "
                     f"{p['vorlagen']} | {f(p['note'])} | {'ja' if p['id'] in fehlt_ids else '–'} |")
        z.append(f"\nTore im Liga-Kader der Quelle: {sum(p['tore'] for p in kader)} (Summe der Spielerwerte).")
    else:
        z.append("\nKader mit Einsatzdaten: fehlt.")
    lu = (a or {}).get('aufstellung')
    if lu and lu['startelf']:
        elf = {p['id'] for p in lu['startelf']}
        nicht = [p['name'] for p in kader[:11] if p['id'] not in elf]
        z.append(f"\n**Aufstellung (API-Football, {lu['formation'] or 'Formation fehlt'}):** " + ', '.join(p['name'] for p in lu['startelf']))
        z.append("Von den 11 Spielern mit den meisten Ligaminuten nicht in der Startelf: " + (', '.join(nicht) or 'keiner') + '.')
    else:
        z.append("\nAufstellung (API-Football): noch nicht veröffentlicht.")
    if s and s.get('startelf'):
        nicht = [p['name'] for p in kader[:11] if not any(gleicher_spieler(p['voll'] or p['name'], n) or gleicher_spieler(p['name'], n) for n in s['startelf'])]
        z.append(f"\n**Aufstellung laut Sportmonks ({s.get('formation') or 'Formation fehlt'}) – Stand beim Abruf, vor dem Spieltag eine "
                 f"voraussichtliche Elf, nicht amtlich:** " + ', '.join(s['startelf']))
        if kader:
            z.append("Von den 11 Spielern mit den meisten Ligaminuten nicht dabei (Namensabgleich): " + (', '.join(nicht) or 'keiner') + '.')
    elif s is not None:
        z.append("Aufstellung (Sportmonks): noch nicht vorhanden.")
    sp = (a or {}).get('spielplan')
    if sp:
        z.append(f"\n**Belastung (API-Football, alle Wettbewerbe):** Ruhetage seit dem letzten Spiel {f(sp['ruhetage'])} · "
                 f"Spiele in den letzten 14 Tagen {sp['spiele_14_tage']} · in den letzten 30 Tagen {sp['spiele_30_tage']}")
        z.append("Letzte Spiele: " + ' · '.join(f"{zeit(x['datum'], fmt='%d.%m.')} {x['wettbewerb']} {'H' if x['heim'] else 'A'} {x['gegner']} {x['tore']}:{x['gegentore']}"
                                              for x in reversed(sp['letzte'])))
        z.append("Nächste Spiele danach: " + (' · '.join(f"{zeit(x['datum'], fmt='%d.%m.')} {x['wettbewerb']} {'H' if x['heim'] else 'A'} {x['gegner']}"
                                                      for x in sp['naechste']) or 'fehlt'))
        kn = (a or {}).get('klare_niederlage')
        if kn:
            fehlt_ids = {x['id'] for x in (a or {}).get('ausfaelle') or []}
            if kn['nicht_in_startelf'] is None:
                wer = "Aufstellung dieses Spiels oder Kader: fehlt"
            else:
                wer = ("von den 11 Spielern mit den meisten Ligaminuten standen nicht in der Startelf: "
                       + (', '.join(p['name'] + (' (heute als Ausfall gemeldet)' if p['id'] in fehlt_ids else '')
                                    for p in kn['nicht_in_startelf']) or 'keiner'))
            z.append(f"**Deutlichste Niederlage der letzten sechs Spiele** (API-Football, alle Wettbewerbe): {zeit(kn['datum'], fmt='%d.%m.')} "
                     f"{kn['wettbewerb']} {'H' if kn['heim'] else 'A'} {kn['gegner']} {kn['tore']}:{kn['gegentore']} – {wer}.")
        else:
            z.append("Deutlichste Niederlage der letzten sechs Spiele: keine Niederlage darunter (oder Spielplan ohne Ergebnis).")
    else:
        z.append("\nBelastung und Spielplan: fehlt.")
    return '\n'.join(z)


def gegenprobe_tabelle(d, a):
    """FootyStats gegen API-Football: Spiele, Siege, Remis, Niederlagen, Tore, Gegentore je Spalte."""
    zeilen, anzahl = [], 0
    for seite, schluessel in (('heim', 'heimteam'), ('gast', 'gastteam')):
        t = (a.get(schluessel) or {}).get('tabelle')
        if not t:
            return None, 0
        anzahl += 1
        if d[seite]['werte']['Tabellenplatz|overall'] != t['platz']:
            zeilen.append(f"{d['kopf']['home_name' if seite == 'heim' else 'away_name']} Tabellenplatz: FootyStats "
                          f"{f(d[seite]['werte']['Tabellenplatz|overall'])}, API-Football {f(t['platz'])} (bei Punktgleichheit ordnen die Quellen verschieden)")
        for sp in SAISON:
            for fsname, afname in (('Spiele', 'spiele'), ('Siege', 'siege'), ('Remis', 'remis'), ('Niederlagen', 'niederlagen'),
                                   ('Tore', 'tore'), ('Gegentore', 'gegentore')):
                anzahl += 1
                x, y = d[seite]['werte'][f'{fsname}|{sp}'], t[sp][afname]
                if x != y:
                    zeilen.append(f"{d['kopf']['home_name' if seite == 'heim' else 'away_name']} {fsname} {DEUTSCH[sp]}: FootyStats {f(x)}, API-Football {f(y)}")
    return zeilen, anzahl


def topf_md(d, a, s, mole, quellen, abweichungen, verglichen, erster=None):
    k = d['kopf']
    z = [f"# {k['home_name']} – {k['away_name']}",
         f"**{d['liga'] or 'Liga fehlt'}** · Spieltag {f(k.get('game_week'))} · Anpfiff {zeit(k['date_unix'])} UTC "
         f"({zeit(k['date_unix'], 'Europe/Berlin', '%d.%m. %H:%M')} deutscher Zeit) · {k.get('stadium_name') or 'Stadion fehlt'} · Status {k.get('status')}",
         f"Topf erstellt {datetime.now(timezone.utc).strftime('%d.%m.%Y %H:%M')} UTC.\n",
         "## Zuordnung des Spiels in den Quellen\n", "| Quelle | Spiel | Anpfiff UTC | Kennung | Status |", "|---|---|---|---|---|",
         f"| FootyStats | {k['home_name']} – {k['away_name']} | {zeit(k['date_unix'])} | Spiel {k['id']}, Saison {k['competition_id']}, Teams {k['homeID']}/{k['awayID']} | Grundlage |"]
    for name, q in (('API-Football', a), ('Sportmonks', s)):
        if q['status'] == 'zugeordnet':
            z.append(f"| {name} | {q['heim']} – {q['gast']} | {zeit(q['anpfiff']) if q.get('anpfiff') else 'fehlt'} | Spiel {q['spiel_id']} | zugeordnet"
                     + (' – ' + '; '.join(q['hinweise']) if q['hinweise'] else '') + ' |')
        else:
            z.append(f"| {name} | – | – | – | {q['status']} |")
    z.append(f"| Sports Mole | {mole.get('titel', '–')} | – | {mole.get('url', '–')} | {mole['status']}"
             + (f", veröffentlicht {zeit(mole['veroeffentlicht'])} UTC" if mole.get('veroeffentlicht') else '') + ' |')

    z += ["\n## Gegenproben\n",
          f"- FootyStats zweimal gelesen: {verglichen} Werte verglichen, "
          + ("beide Lesungen identisch." if not abweichungen else f"**ABWEICHUNG – Topf neu bauen; bleibt sie, Tipp mit ⚠️:** {abweichungen[:12]}")]
    diff, n = gegenprobe_tabelle(d, a) if a['status'] == 'zugeordnet' else (None, 0)
    if diff is None:
        z.append("- FootyStats gegen API-Football (Tabelle): nicht möglich – Quelle fehlt.")
    elif diff:
        z.append(f"- FootyStats gegen API-Football (Tabellenplatz; Spiele, Siege, Remis, Niederlagen, Tore, Gegentore je Spalte): {n} Werte verglichen, "
                 f"**{len(diff)} Abweichungen** – vor der Analyse klären: " + '; '.join(diff))
    else:
        z.append(f"- FootyStats gegen API-Football (Tabellenplatz; Spiele, Siege, Remis, Niederlagen, Tore, Gegentore je Spalte): {n} Werte verglichen, alle gleich.")

    z += ["\n## Teil 1 – Daten (FootyStats)\n", team_md(k['home_name'], d['heim']), '', team_md(k['away_name'], d['gast'])]
    z += ["\n### Liga\n", "| | Spiele | Ø Tore | Over 2.5 % | BTTS % | Heimsieg % | Remis % | Auswärtssieg % | Ø Schüsse aufs Tor je Team | Ø xG je Team |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for label, x in d['torniveau'].items():
        z.append(f"| {label} | " + (' | '.join(f(x[q]) for q in ('spiele', 'tore', 'over25', 'btts', 'heimsieg', 'remis', 'auswaertssieg', 'aufstor_je_team', 'xg_je_team'))
                                    if x else 'fehlt | ' * 8 + 'fehlt') + ' |')
    if d['tabelle']:
        z += ["\n| Platz | Team | Spiele | Punkte | Tore |", "|---|---|---|---|---|"]
        for r in d['tabelle']:
            fett = '**' if r['id'] in (k['homeID'], k['awayID']) else ''
            z.append(f"| {r['platz']} | {fett}{r['name']}{fett} | {f(r['spiele'])} | {f(r['punkte'])} | {f(r['tore'])}:{f(r['gegentore'])} |")
    else:
        z.append("\nTabelle: fehlt.")
    z.append(f"\nRestprogramm (gezählt aus der Spielliste des Wettbewerbs, dieses Spiel eingeschlossen): {k['home_name']} noch "
             f"{f(d['heim'].get('noch_spiele'))} Spiele · {k['away_name']} noch {f(d['gast'].get('noch_spiele'))} Spiele. "
             "Was ein Tabellenplatz bedeutet (Titel, Aufstieg, Europapokal, Abstieg, Weiterkommen), steht nicht im Topf – nur aus einer Quelle.")

    h = d['h2h']
    z.append("\n### Direkter Vergleich (FootyStats, nur Kontext)\n")
    if h['bilanz'] and h['bilanz'].get('totalMatches'):
        b, t = h['bilanz'], h['torwerte'] or {}
        z.append(f"{b['totalMatches']} Spiele: {k['home_name']} {b.get('team_a_wins')} Siege, {b.get('draw')} Remis, {k['away_name']} {b.get('team_b_wins')} Siege · "
                 f"Ø Tore {f(t.get('avg_goals'))} · Over 2.5 {f(t.get('over25Percentage'))} % · BTTS {f(t.get('bttsPercentage'))} %")
        z.append("Letzte Duelle: " + ' · '.join(f"{zeit(x['datum'], fmt='%d.%m.%Y')} {x['heim']} – {x['gast']} {x['ergebnis']}" for x in h['spiele']))
    else:
        z.append("fehlt.")

    m = d['markt']
    z.append("\n### Markt und Vorhersagen Dritter (nur Gegenprobe, nie Grundlage)\n")
    for label, felder in (('Sieg', [('Heim', 'odds_ft_1'), ('Remis', 'odds_ft_x'), ('Gast', 'odds_ft_2')]),
                          ('Tore', [('Over 2.5', 'odds_ft_over25'), ('Under 2.5', 'odds_ft_under25')]),
                          ('BTTS', [('Ja', 'odds_btts_yes'), ('Nein', 'odds_btts_no')])):
        if all(m.get(q) for _, q in felder):
            summe = sum(1 / m[q] for _, q in felder)
            z.append(f"- Quoten {label}: " + ' · '.join(f"{n} {f(m[q])} ({round(100 / m[q] / summe)} %)" for n, q in felder)
                     + " – Prozent berechnet, ohne Buchmachermarge")
        else:
            z.append(f"- Quoten {label}: fehlt")
    namen = {'odds_ft_1': 'Heim', 'odds_ft_x': 'Remis', 'odds_ft_2': 'Gast', 'odds_ft_over25': 'Over 2.5',
             'odds_ft_under25': 'Under 2.5', 'odds_btts_yes': 'BTTS Ja', 'odds_btts_no': 'BTTS Nein'}
    if erster:
        anders = [f"{namen[q]} {f(erster['markt'].get(q))} → {f(m.get(q))}" for q in MARKT_FELDER if erster['markt'].get(q) != m.get(q)]
        z.append(f"- Quotenbewegung seit dem ersten Topf (erstellt {zeit(erster['erstellt'])} UTC): " + (' · '.join(anders) or 'unverändert')
                 + " – nur Anzeige")
    else:
        z.append("- Quotenbewegung: erster Topf dieses Spiels im Ordner – noch keine Bewegung messbar. Eröffnungsquoten liefert keine der Quellen.")
    c = d['kontext']
    z.append(f"- FootyStats: Pre-Match-xG {f(c['team_a_xg_prematch'])} : {f(c['team_b_xg_prematch'])} · BTTS {f(c['btts_potential'])} · "
             f"Over 2.5 {f(c['o25_potential'])} · Under 2.5 {f(c['u25_potential'])} · Ø Tore {f(c['avg_potential'])}")
    if a.get('vorhersage'):
        p = a['vorhersage']['prozent'] or {}
        z.append(f"- API-Football: Heim {p.get('home')} · Remis {p.get('draw')} · Gast {p.get('away')} · „{a['vorhersage']['rat']}“")
    if mole.get('tipp'):
        z.append(f"- Sports Mole: „{mole['tipp']}“")

    z += ["\n## Teil 2 – News-Topf\n",
          kader_md(k['home_name'], a.get('heimteam'), s.get('heimteam'), d['heim']['werte']['Spiele|overall']), '',
          kader_md(k['away_name'], a.get('gastteam'), s.get('gastteam'), d['gast']['werte']['Spiele|overall'])]
    z.append("\n### Rahmen\n")
    z.append("- Stadion: " + (a.get('stadion') or k.get('stadium_name') or 'fehlt'))
    z.append(f"- Schiedsrichter: {a.get('schiedsrichter') or s.get('schiedsrichter') or 'fehlt'}")
    for q, name in ((a, 'API-Football'), (s, 'Sportmonks')):
        if q.get('hinweise'):
            z.append(f"- Hinweise {name}: " + '; '.join(q['hinweise']))

    z.append("\n### Sports Mole – Vorschau\n")
    if mole['status'] == 'gefunden':
        z.append(f"Quelle: {mole['url']} · veröffentlicht {zeit(mole['veroeffentlicht'])} UTC · Aussagen der Redaktion, keine amtlichen Angaben.\n")
        z.append("**Team News (wörtlich):**\n")
        z += [f"> {x}" for x in mole['team_news']] or ["> fehlt"]
        z.append("\n**Vorschautext (wörtlich):**\n")
        z += [f"> {x}" for x in mole['vorschau']]
    else:
        z.append(mole['status'])

    z.append("\n### Länderquellen – offen, von Hand zu lesen\n")
    z.append("Diese Quellen liest das Skript nicht. Je Team die aktuelle Lage in der Landessprache suchen "
             "(Verletzte, Sperren, Rückkehrer, Trainer, voraussichtliche Aufstellung, Rotation) und jede Meldung mit Quelle, Datum und Adresse notieren.\n")
    if quellen:
        z += ["| Land | Quelle | Adresse | Wofür | Abruf |", "|---|---|---|---|---|"] + ['| ' + ' | '.join(q) + ' |' for q in quellen]
    else:
        z.append("Für dieses Land steht noch keine Quelle in `spielbild/quellen.md` – per Websuche die führende Sportzeitung des Landes nehmen und dort eintragen.")
    return '\n'.join(z) + '\n'


def liste(datum, filt=None):
    namen = saisons()
    for m in sorted(fs('todays-matches', date=datum), key=lambda x: x['date_unix']):
        liga = namen.get(m['competition_id'], ('Liga fehlt',))[0]
        zeile = f"{m['id']}  {zeit(m['date_unix'], fmt='%d.%m. %H:%M')} UTC  {m.get('status')}  {m['home_name']} – {m['away_name']}  ({liga}, Saison {m['competition_id']})"
        if not filt or filt.lower() in zeile.lower():
            print(zeile)


def suche(saison, teile):
    """Spiele einer Saison, deren Teamnamen alle Teilstücke enthalten (noch nicht gespielte zuerst)."""
    treffer = [m for m in fs('league-matches', season_id=saison, max_per_page=1000)
               if all(t.lower() in f"{m['home_name']} {m['away_name']}".lower() for t in teile)]
    for m in sorted(treffer, key=lambda x: (x.get('status') == 'complete', x['date_unix'])):
        print(f"{m['id']}  {zeit(m['date_unix'], fmt='%d.%m.%Y %H:%M')} UTC  {m.get('status')}  {m['home_name']} – {m['away_name']}")
    if not treffer:
        print("Kein Spiel gefunden. Namensvarianten in spielbild/api_hinweise.md prüfen.")


def felder():
    for gruppe, zeilen in GRUPPEN:
        print(f"\n{gruppe}")
        for n, feld in zeilen:
            print(f"  {n}: " + ("aus /league-matches gezählt (Schüsse bzw. Schüsse aufs Tor des Gegners)" if feld.startswith('gez:')
                              else f"{feld.format('overall|home|away')}  (L10/L6/L5: {feld.format('overall')} aus /lastx)"))
    print("\nTore nach Minuten: goals_scored_min_X_to_Y, goals_conceded_min_X_to_Y (+ _home/_away)")
    print("Markt: " + ', '.join(MARKT_FELDER) + "\nKontext: " + ', '.join(KONTEXT_FELDER))


def main(args):
    ordner = 'ausgabe'
    if '--ordner' in args:
        i = args.index('--ordner')
        ordner = args[i + 1]
        args = args[:i] + args[i + 2:]
    os.makedirs(ordner, exist_ok=True)
    for arg in args:
        teile = arg.split(',')
        mid = int(teile[0])
        hand = dict(t.split('=', 1) for t in teile[1:])
        d, d2 = footystats(mid, 0), footystats(mid, 1)
        eins, zwei = dict(flach(d)), dict(flach(d2))
        abweichungen = sorted(p for p in set(eins) | set(zwei) if eins.get(p) != zwei.get(p))
        a = api_football(d['kopf'], d['land'], hand.get('af'))
        gegnerplatz_nachtragen(d, a)
        s = sportmonks(d['kopf'], hand.get('sm'))
        mole = sportsmole(d['kopf'])
        quellen = laenderquellen(d['land'], d['liga'])
        name = '-'.join(w.capitalize() for w in re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFKD', f"{d['kopf']['home_name']} {d['kopf']['away_name']}".lower().replace('ß', 'ss')).encode('ascii', 'ignore').decode()).split())
        pfad = os.path.join(ordner, f"{mid}_{name}")
        erster = None
        if os.path.exists(pfad + '.json'):  # Topf neu gebaut: die Quoten des ersten Topfs bleiben als Vergleich erhalten
            try:
                alt = json.load(open(pfad + '.json', encoding='utf-8'))
                erster = alt.get('markt_erster_topf') or {'erstellt': alt['erstellt'], 'markt': alt['footystats']['markt']}
            except (ValueError, KeyError):
                erster = None
        with open(pfad + '.md', 'w', encoding='utf-8') as fh:
            fh.write(topf_md(d, a, s, mole, quellen, abweichungen, len(eins), erster))
        with open(pfad + '.json', 'w', encoding='utf-8') as fh:
            json.dump({'erstellt': int(time.time()), 'footystats': d, 'footystats_abweichungen': abweichungen,
                       'markt_erster_topf': erster,
                       'api_football': a, 'sportmonks': s, 'sports_mole': mole, 'laenderquellen': quellen}, fh, ensure_ascii=False, indent=1)
        print(f"{pfad}.md  ·  {d['kopf']['home_name']} – {d['kopf']['away_name']}  ·  API-Football: {a['status']}  ·  Sportmonks: {s['status'][:40]}  ·  "
              f"Sports Mole: {mole['status'][:40]}  ·  Gegenprobe: {'ABWEICHUNG' if abweichungen else 'identisch'}")


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == '--liste':
        liste(a[1], a[2] if len(a) > 2 else None)
    elif a[0] == '--suche':
        suche(a[1], a[2:])
    elif a[0] == '--felder':
        felder()
    else:
        main(a)
