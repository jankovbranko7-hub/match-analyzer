#!/usr/bin/env python3
"""Daten des BTTS-Check: FootyStats-Abruf mit Zwischenspeicher, Ligen, Spielverlauf je Team, Fensterwerte.

Der Schluessel kommt aus der Umgebung (FOOTYSTATS_KEY oder APIKEY) und wird nie ausgegeben; Fehlertexte
nennen nie die Adresse. Gerechnet wird nur aus beendeten Ligaspielen VOR dem Anpfiff des geprueften Spiels.
"""
import hashlib, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import regeln

FS = "https://api.football-data-api.com/"
HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(HIER)
AUSGABE = os.path.join(WURZEL, 'ausgabe', 'btts')
SPEICHER = os.path.join(AUSGABE, 'speicher')
BERLIN = ZoneInfo('Europe/Berlin')
KEINE_LIGA = {'europe', 'international', 'world', 'south america', 'north america', 'asia', 'africa', 'oceania'}
FRISCH_H = 3            # laufende Saison: hoechstens so alt (Stunden)
KO_HOECHSTENS = 3       # Festlegung: Runde mit hoechstens 3 Spielen je Team = Playoff/K.-o., kein Ligaspiel
ALT_H = 24 * 30         # abgeschlossene Saison
abrufe = 0


def _http(url):
    for versuch in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 417:
                sys.exit("HTTP 417: Stundenlimit der FootyStats-API erreicht. Warten, nicht sofort erneut abfragen.")
            if e.code in (500, 502, 503, 504) and versuch < 2:
                time.sleep(2 * (versuch + 1))
                continue
            sys.exit(f"FootyStats-Fehler: HTTP {e.code}")
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ConnectionError) as e:
            if versuch < 2:
                time.sleep(2 * (versuch + 1))
                continue
            sys.exit(f"FootyStats nicht erreichbar: {type(e).__name__}")


def fs(endpoint, hoechstalter_h=FRISCH_H, **params):
    """Alle Seiten einer Abfrage als Liste (oder das Objekt). Zwischenspeicher auf der Platte, ohne Schluessel."""
    global abrufe
    key = os.environ.get('FOOTYSTATS_KEY') or os.environ.get('APIKEY')
    if not key:
        sys.exit("Der FootyStats-Schlüssel fehlt in der Umgebung (APIKEY). Bitte in den Umgebungseinstellungen hinterlegen.")
    name = hashlib.sha1(json.dumps([endpoint, sorted(params.items())]).encode()).hexdigest()[:16]
    datei = os.path.join(SPEICHER, f"{endpoint}_{name}.json")
    if os.path.exists(datei) and time.time() - os.path.getmtime(datei) < hoechstalter_h * 3600:
        with open(datei, encoding='utf-8') as f:
            return json.load(f)
    aus, seite = None, 1
    while True:
        d = _http(FS + endpoint + "?" + urllib.parse.urlencode({**params, 'page': seite, 'key': key}))
        abrufe += 1
        if not d.get('success', True):
            sys.exit(f"FootyStats-Fehler bei {endpoint}: {d.get('message')}")
        if not isinstance(d.get('data'), list):
            aus = d.get('data')
            break
        aus = (aus or []) + d['data']
        if seite >= ((d.get('pager') or {}).get('max_page') or 1):
            break
        seite += 1
    os.makedirs(SPEICHER, exist_ok=True)
    with open(datei, 'w', encoding='utf-8') as f:
        json.dump(aus, f)
    return aus


def startjahr(year):
    return year // 10000 if year > 9999 else year


def ligen():
    """Ligen des Abos, ohne Pokale und Europapokal: [{'name', 'land', 'saisons': [(startjahr, id)] aufsteigend}]."""
    aus = []
    for l in fs('league-list', hoechstalter_h=24, chosen_leagues_only='true'):
        land = (l.get('country') or (l['season'][0].get('country') if l.get('season') else '') or '')
        if land.lower() in KEINE_LIGA or not l.get('season'):
            continue
        aus.append({'name': l['name'], 'land': land,
                    'saisons': sorted((startjahr(s['year']), s['id']) for s in l['season'])})
    return sorted(aus, key=lambda x: x['name'])


def liga_zu_saison(saison_id):
    for l in ligen():
        for i, (_, sid) in enumerate(l['saisons']):
            if sid == saison_id:
                return l, i
    return None, None


def saison_spiele(saison_id, hoechstalter_h=FRISCH_H):
    sp = fs('league-matches', hoechstalter_h=hoechstalter_h, season_id=saison_id, max_per_page=1000)
    if hoechstalter_h > FRISCH_H and any(x.get('status') == 'incomplete' for x in sp):
        # Der Speicher stammt aus der Zeit, als die Saison noch lief: nicht als abgeschlossen behandeln.
        sp = fs('league-matches', hoechstalter_h=FRISCH_H, season_id=saison_id, max_per_page=1000)
    return sp


def ko_runden(spiele):
    """roundIDs von Playoff- und K.-o.-Runden: Runden, in denen kein Team mehr als KO_HOECHSTENS Spiele hat.
    Meisterrunden und geteilte Ligen (Belgien, Schottland, Schweiz ...) bleiben Ligaspiele."""
    je_runde = {}
    for x in spiele:
        if x.get('status') in ('canceled', 'cancelled'):
            continue
        z = je_runde.setdefault(x.get('roundID'), {})
        for t in (x['homeID'], x['awayID']):
            z[t] = z.get(t, 0) + 1
    return {rid for rid, z in je_runde.items() if rid is not None and max(z.values()) <= KO_HOECHSTENS}


def quote_btts(spiel):
    q = spiel.get('odds_btts_yes')
    return round(float(q), 2) if isinstance(q, (int, float)) and q > 1 else None


def _xg(v):
    return float(v) if isinstance(v, (int, float)) and v > 0 else None


def verlauf(spiele, mit_ko=False):
    """Beendete Ligaspiele (ohne Playoff-/K.-o.-Runden) -> je Team die eigenen Spiele, nach Anpfiff aufsteigend."""
    aus, ko = {}, (set() if mit_ko else ko_runden(spiele))     # mit_ko nur fuer den Abgleich im Selbsttest
    for s in sorted(spiele, key=lambda x: (x['date_unix'], x['id'])):
        if s.get('status') != 'complete' or s.get('roundID') in ko:
            continue
        h, a = s.get('homeGoalCount'), s.get('awayGoalCount')
        if not isinstance(h, int) or not isinstance(a, int) or h < 0 or a < 0:
            continue
        xh, xa = _xg(s.get('team_a_xg')), _xg(s.get('team_b_xg'))
        aus.setdefault(s['homeID'], []).append({'id': s['id'], 'ts': s['date_unix'], 'heim': True, 'tore': h,
                                                'gegentore': a, 'xg': xh, 'xga': xa, 'gegner': s.get('away_name')})
        aus.setdefault(s['awayID'], []).append({'id': s['id'], 'ts': s['date_unix'], 'heim': False, 'tore': a,
                                                'gegentore': h, 'xg': xa, 'xga': xh, 'gegner': s.get('home_name')})
    return aus


def fenster(eintraege, vor_ts, heim=None, n=regeln.FENSTER):
    """Die letzten n Spiele vor vor_ts; heim=True nur Heimspiele, False nur Auswaertsspiele."""
    e = [x for x in (eintraege or []) if x['ts'] < vor_ts and (heim is None or x['heim'] == heim)]
    return e[-n:]


def werte(e):
    """Zaehlwerte eines Fensters - das Format, das regeln.bewerten() erwartet."""
    serie = 0
    for x in reversed(e):
        if x['tore'] > 0:
            break
        serie += 1
    xg = [x['xg'] for x in e if x['xg'] is not None]
    xga = [x['xga'] for x in e if x['xga'] is not None]
    halb = len(e) / 2
    return {'n': len(e),
            'btts': sum(x['tore'] > 0 and x['gegentore'] > 0 for x in e),
            'tore': sum(x['tore'] for x in e),
            'gegentore': sum(x['gegentore'] for x in e),
            'over25': sum(x['tore'] + x['gegentore'] >= 3 for x in e),
            'getroffen': sum(x['tore'] > 0 for x in e),
            'zu_null': sum(x['gegentore'] == 0 for x in e),
            'torlos_serie': serie,
            'xg': round(sum(xg) / len(xg), 2) if e and len(xg) > halb else None,
            'xga': round(sum(xga) / len(xga), 2) if e and len(xga) > halb else None}


def h2h_aus_match(match_id, vor_ts):
    """Letzte direkte Vergleiche aus /match: {'n', 'btts'} oder None."""
    d = fs('match', hoechstalter_h=12, match_id=match_id)
    frueher = sorted((x for x in ((d or {}).get('h2h') or {}).get('previous_matches_ids') or []
                      if x.get('date_unix', 0) < vor_ts and isinstance(x.get('team_a_goals'), int)
                      and isinstance(x.get('team_b_goals'), int)), key=lambda x: -x['date_unix'])[:regeln.H2H_SPIELE]
    if not frueher:
        return None
    return {'n': len(frueher), 'btts': sum(x['team_a_goals'] > 0 and x['team_b_goals'] > 0 for x in frueher)}


def liga_rate(spiele, vor_ts):
    """BTTS-Anteil der beendeten Spiele dieser Saison vor vor_ts: (btts, spiele)."""
    f = [s for s in spiele if s.get('status') == 'complete' and s['date_unix'] < vor_ts
         and isinstance(s.get('homeGoalCount'), int) and isinstance(s.get('awayGoalCount'), int)]
    return sum(s['homeGoalCount'] > 0 and s['awayGoalCount'] > 0 for s in f), len(f)


def pruefe_spiel(spiel, verl, quote=None, mit_h2h=False, ko=False):
    """Ein Spiel bewerten. verl: verlauf() ueber laufende und vorige Saison derselben Liga.
    ko=True: Playoff-/K.-o.-Spiel - wird gezeigt, aber nie getippt."""
    ts = spiel['date_unix']
    hh, ga = verl.get(spiel['homeID']), verl.get(spiel['awayID'])
    heim, gast = werte(fenster(hh, ts)), werte(fenster(ga, ts))
    heim_ort, gast_ort = werte(fenster(hh, ts, heim=True)), werte(fenster(ga, ts, heim=False))
    q = quote if quote else quote_btts(spiel)
    erg = regeln.bewerten(heim, gast, heim_ort, gast_ort, q)
    if mit_h2h and erg['stufe'] in (regeln.TIPP, regeln.TIPP_WARN, regeln.QUOTE_FEHLT):
        h2h = h2h_aus_match(spiel['id'], ts)
        erg = regeln.bewerten(heim, gast, heim_ort, gast_ort, q, h2h)
        erg['h2h'] = h2h
    if ko:
        erg.update(stufe=regeln.KEIN, gruende=['Playoff- oder K.-o.-Spiel – das Programm tippt nur Ligaspiele '
                                               '(Buch S. 5: Vorsicht bei Entscheidungsspielen)'])
    erg.update(heim_werte=heim, gast_werte=gast, heim_ort=heim_ort, gast_ort=gast_ort, quote=q,
               quote_quelle='von Hand' if quote else ('FootyStats' if q else None))
    return erg


def tag_grenzen(datum):
    """Kalendertag in deutscher Zeit -> (von, bis) als Unix-Zeit."""
    t = datetime.strptime(datum, '%Y-%m-%d').replace(tzinfo=BERLIN)
    return int(t.timestamp()), int((t + timedelta(days=1)).timestamp())


def zeit(ts, fmt='%a %d.%m. %H:%M'):
    tage = {'Mon': 'Mo', 'Tue': 'Di', 'Wed': 'Mi', 'Thu': 'Do', 'Fri': 'Fr', 'Sat': 'Sa', 'Sun': 'So'}
    s = datetime.fromtimestamp(ts, BERLIN).strftime(fmt)
    return tage.get(s[:3], s[:3]) + s[3:] if fmt.startswith('%a') else s


def liga_laden(liga, von, bis):
    """Spiele der Liga im Zeitraum und der Verlauf dazu (laufende + vorige Saison).
    Liefert (spiele_im_zeitraum, verlauf, alle_spiele_der_laufenden_saison, saison_id, ko_runden) oder (None, ...)."""
    s = liga['saisons']
    for i in (len(s) - 1, len(s) - 2):
        if i < 0:
            break
        laufend = saison_spiele(s[i][1])
        treffer = [x for x in laufend if von <= x['date_unix'] < bis]
        if treffer:
            davor = saison_spiele(s[i - 1][1], ALT_H) if i > 0 else []
            return treffer, verlauf(davor + laufend), laufend, s[i][1], ko_runden(laufend)
        if any(x.get('status') == 'complete' for x in laufend):
            break       # die juengste Saison laeuft schon: kein Spiel an diesem Tag
    return None, None, None, None, set()
