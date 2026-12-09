#!/usr/bin/env python3
"""Baut den Daten-Topf eines Spiels fuer die Bet Builder Matrix: Rohwerte je Spiel aus zwei Quellen.

Der Topf enthaelt nur, was die Quellen liefern. Fehlt etwas, steht es in topf['fehlt'] - nichts wird
geschaetzt. Gerechnet (Trefferquoten, Filter, Zettel) wird in regeln.py, nicht hier.
"""
import difflib, statistics, time
from datetime import datetime, timezone

from quellen import Quelle, af, fs, norm, zahl

BEENDET = ('FT', 'AET', 'PEN')
ERDTEILE = {'europe', 'world', 'international', 'south america', 'north america', 'asia', 'africa', 'oceania'}
# Wettart-Nummern von API-Football -> Schluessel der Matrix
QUOTEN_OU = {5: 'spiel:tore', 16: 'team:heim:tore', 17: 'team:gast:tore', 45: 'spiel:ecken', 57: 'team:heim:ecken',
             58: 'team:gast:ecken', 80: 'spiel:karten', 82: 'team:heim:karten', 83: 'team:gast:karten',
             211: 'spiel:schuesse', 221: 'team:heim:schuesse', 220: 'team:gast:schuesse', 87: 'spiel:aufs_tor',
             88: 'team:heim:aufs_tor', 89: 'team:gast:aufs_tor', 281: 'spiel:tackles', 302: 'team:heim:tackles',
             301: 'team:gast:tackles'}
QUOTEN_3WEG = {1: {'Home': 'ergebnis:sieg_heim', 'Draw': 'ergebnis:remis', 'Away': 'ergebnis:sieg_gast'},
               12: {'Home/Draw': 'ergebnis:dc_1x', 'Home/Away': 'ergebnis:dc_12', 'Draw/Away': 'ergebnis:dc_x2'},
               55: {'Home': 'rennen:heim:ecken', 'Away': 'rennen:gast:ecken'},
               340: {'Home': 'rennen:heim:schuesse', 'Away': 'rennen:gast:schuesse'},
               176: {'Home': 'rennen:heim:aufs_tor', 'Away': 'rennen:gast:aufs_tor'}}
QUOTEN_SPIELER = {240: ('heim', 'schuesse'), 241: ('gast', 'schuesse'), 266: (None, 'fouls')}


# ---------- Spiel finden ----------

def finde_spiele(datum, teile=()):
    """Alle Spiele eines Tages bei API-Football, gefiltert nach Namensteilen (Team oder Liga)."""
    aus = []
    for f in af('fixtures', ttl=600, date=datum):
        text = norm(f"{f['teams']['home']['name']} {f['teams']['away']['name']} {f['league']['name']} {f['league']['country']}")
        if all(norm(t) in text for t in teile):
            aus.append(f)
    return sorted(aus, key=lambda f: (f['league']['country'], f['league']['name'], f['fixture']['timestamp']))


# ---------- einzelne Spiele ----------

def _stat(liste, name):
    for s in liste:
        if s['type'] == name:
            return zahl(s['value']) or 0
    return None


def spiel_aus_af(f):
    """Ein Spiel von API-Football (mit Statistik, Aufstellung, Spielern) in die Form des Topfes."""
    h, g = f['teams']['home'], f['teams']['away']
    voll = (f.get('score') or {}).get('fulltime') or {}
    tore = {'heim': voll.get('home') if voll.get('home') is not None else f['goals']['home'],
            'gast': voll.get('away') if voll.get('away') is not None else f['goals']['away']}
    stat = {s['team']['id']: s['statistics'] for s in f.get('statistics') or []}
    start = {l['team']['id']: {(x['player'] or {}).get('id') for x in l.get('startXI') or []} for l in f.get('lineups') or []}
    spieler_roh = {p['team']['id']: p['players'] for p in f.get('players') or []}

    def team(t, seite):
        st = stat.get(t['id'])
        if not st:
            return None
        return {'tore': tore[seite], 'ecken': _stat(st, 'Corner Kicks'), 'gelb': _stat(st, 'Yellow Cards'),
                'rot': _stat(st, 'Red Cards'), 'schuesse': _stat(st, 'Total Shots'), 'aufs_tor': _stat(st, 'Shots on Goal'),
                'fouls': _stat(st, 'Fouls'), 'geblockt': _stat(st, 'Blocked Shots'), 'ballbesitz': _stat(st, 'Ball Possession')}

    def spieler(t):
        roh = spieler_roh.get(t['id'])
        if not roh:
            return None
        aus = []
        for p in roh:
            s = (p.get('statistics') or [{}])[0]
            sp = s.get('games') or {}
            minuten = zahl(sp.get('minutes')) or 0
            in_start = p['player']['id'] in start[t['id']] if t['id'] in start else (not sp.get('substitute') and minuten > 0)
            aus.append({'id': p['player']['id'], 'name': p['player']['name'], 'min': minuten, 'start': bool(in_start),
                        'pos': sp.get('position'),
                        'schuesse': zahl((s.get('shots') or {}).get('total')) or 0,
                        'aufs_tor': zahl((s.get('shots') or {}).get('on')) or 0,
                        'tackles': zahl((s.get('tackles') or {}).get('total')) or 0,
                        'fouls': zahl((s.get('fouls') or {}).get('committed')) or 0,
                        'gefoult': zahl((s.get('fouls') or {}).get('drawn')) or 0,
                        'gelb': zahl((s.get('cards') or {}).get('yellow')) or 0,
                        'rot': zahl((s.get('cards') or {}).get('red')) or 0})
        return aus

    a = {'heim': team(h, 'heim'), 'gast': team(g, 'gast')}
    s = {'heim': spieler(h), 'gast': spieler(g)}
    return {'id': f['fixture']['id'], 'ts': f['fixture']['timestamp'], 'liga_id': f['league']['id'],
            'wettbewerb': f['league']['name'], 'saison': f['league'].get('season'), 'runde': f['league'].get('round'),
            'heim': h['id'], 'gast': g['id'], 'heim_name': h['name'], 'gast_name': g['name'],
            'schiedsrichter': sr_name(f['fixture'].get('referee')), 'status': f['fixture']['status']['short'],
            'tore': tore, 'af': a if a['heim'] and a['gast'] else None, 'fs': None,
            'spieler': s if s['heim'] and s['gast'] else None}


def werte_aus_fs(m, gedreht=False):
    """Teamwerte eines FootyStats-Spiels, auf Heim/Gast des API-Football-Spiels ausgerichtet."""
    def team(ab, tore):
        return {'tore': zahl(m.get(tore)), 'ecken': zahl(m.get(f'team_{ab}_corners')),
                'gelb': zahl(m.get(f'team_{ab}_yellow_cards')), 'rot': zahl(m.get(f'team_{ab}_red_cards')),
                'schuesse': zahl(m.get(f'team_{ab}_shots')), 'aufs_tor': zahl(m.get(f'team_{ab}_shotsOnTarget')),
                'fouls': zahl(m.get(f'team_{ab}_fouls')), 'ballbesitz': zahl(m.get(f'team_{ab}_possession')),
                'freistoesse': zahl(m.get(f'team_{ab}_freekicks')) if m.get('freekicks_recorded') == 1 else None,
                'einwuerfe': zahl(m.get(f'team_{ab}_throwins')) if m.get('throwins_recorded') == 1 else None}
    a, b = team('a', 'homeGoalCount'), team('b', 'awayGoalCount')
    return {'heim': b, 'gast': a, 'fs_id': m['id']} if gedreht else {'heim': a, 'gast': b, 'fs_id': m['id']}


def sr_name(roh):
    """'Michael Oliver, England' -> 'Michael Oliver'."""
    return (roh or '').split(',')[0].strip() or None


def details(ids):
    """Spiele mit Statistik, Aufstellung und Spielern - 20 je Abruf."""
    aus, ids = {}, list(dict.fromkeys(ids))
    for i in range(0, len(ids), 20):
        for f in af('fixtures', ttl=43200, ids='-'.join(str(x) for x in ids[i:i + 20])):
            aus[f['fixture']['id']] = spiel_aus_af(f)
    return aus


# ---------- Zuordnung API-Football <-> FootyStats ----------

def fs_saison_finden(ziel, liga_spiele):
    """Saison-ID von FootyStats zum Wettbewerb des Spiels. Erst die Tagesliste, sonst die Ligaliste."""
    tag = datetime.fromtimestamp(ziel['fixture']['timestamp'], timezone.utc).strftime('%Y-%m-%d')
    zeiten = {f['fixture']['timestamp'] for f in liga_spiele}
    try:
        for m in fs('todays-matches', ttl=1800, date=tag):
            if m.get('date_unix') == ziel['fixture']['timestamp'] and aehnlich(m.get('home_name'), ziel['teams']['home']['name']) \
                    and aehnlich(m.get('away_name'), ziel['teams']['away']['name']):
                return m['competition_id']
    except Quelle:
        pass
    land, jahr = norm(ziel['league']['country']), str(ziel['league']['season'])
    kandidaten = []
    for liga in fs('league-list', ttl=86400, chosen_leagues_only='true'):
        for s in liga.get('season') or []:
            l = norm(s.get('country') or liga.get('country'))
            if str(s.get('year', '')).startswith(jahr) and (l == land or (l in ERDTEILE and land in ERDTEILE)):
                kandidaten.append((difflib.SequenceMatcher(None, norm(liga['name']), norm(land + ' ' + ziel['league']['name'])).ratio(), s['id']))
    for _, sid in sorted(kandidaten, reverse=True)[:4]:
        ms = fs('league-matches', ttl=1800, season_id=sid, max_per_page=1000)
        if ms and len({m.get('date_unix') for m in ms} & zeiten) >= 0.6 * min(len(zeiten), len(ms)):
            return sid
    return None


def aehnlich(a, b):
    a, b = norm(a), norm(b)
    if not a or not b:
        return False
    return a in b or b in a or difflib.SequenceMatcher(None, a, b).ratio() >= 0.6 or bool(set(a.split()) & set(b.split()) - {'fc', 'united', 'city', 'real', 'club', 'de'})


def team_zuordnung(af_spiele, fs_spiele):
    """API-Football-Team -> FootyStats-Team ueber gemeinsame Anstosszeiten (Heim zu Heim, Gast zu Gast)."""
    af_t, fs_t = {}, {}
    for f in af_spiele:
        af_t.setdefault(f['teams']['home']['id'], set()).add(('h', f['fixture']['timestamp']))
        af_t.setdefault(f['teams']['away']['id'], set()).add(('a', f['fixture']['timestamp']))
    for m in fs_spiele:
        fs_t.setdefault(m['homeID'], set()).add(('h', m['date_unix']))
        fs_t.setdefault(m['awayID'], set()).add(('a', m['date_unix']))
    # Viele Teams spielen zur selben Zeit: deshalb global zuordnen - das Paar mit den meisten gemeinsamen
    # Terminen zuerst, jedes Team nur einmal, und nur wenn es die Mehrheit seiner Termine trifft.
    fs_zeiten = set().union(*fs_t.values()) if fs_t else set()
    paare = sorted(((len(z & fz), a, f) for a, z in af_t.items() for f, fz in fs_t.items() if z & fz),
                   key=lambda x: (-x[0], x[1], x[2]))
    aus, vergeben = {}, set()
    for treffer, a, f in paare:
        if a in aus or f in vergeben:
            continue
        if treffer >= 3 and treffer >= 0.6 * len(af_t[a] & fs_zeiten):
            aus[a] = f
            vergeben.add(f)
    return aus


def fs_anhaengen(spiele, fs_spiele, zuordnung):
    """Haengt jedem Spiel des Topfes die FootyStats-Werte an (gleiches Paar, Anstoss hoechstens 3 Tage auseinander)."""
    index = {}
    for m in fs_spiele:
        if m.get('status') == 'complete':
            index.setdefault((m['homeID'], m['awayID']), []).append(m)
    for sp in spiele.values():
        if sp.get('fs'):
            continue
        h, g = zuordnung.get(sp['heim']), zuordnung.get(sp['gast'])
        if h is None or g is None:
            continue
        for paar, gedreht in (((h, g), False), ((g, h), True)):
            nah = [m for m in index.get(paar, []) if abs(m['date_unix'] - sp['ts']) <= 3 * 86400]
            if len(nah) == 1:
                sp['fs'] = werte_aus_fs(nah[0], gedreht)
                break


# ---------- Quoten ----------

def quoten_lesen(fixture_id, buchmacher, kader):
    """Quoten des Zielbuchmachers und - zum Vergleich - der uebrigen Buchmacher aus API-Football."""
    aus = {'buchmacher': None, 'stand': None, 'ziel': {}, 'andere': {}, 'paare': {}, 'verfuegbar': []}
    try:
        roh = af('odds', ttl=600, fixture=fixture_id)
    except Quelle:
        return aus
    if not roh:
        return aus
    aus['stand'] = roh[0].get('update')
    alle = roh[0].get('bookmakers') or []
    aus['verfuegbar'] = [b['name'] for b in alle if b.get('name')]
    ziel = next((b for b in alle if b.get('name') and norm(b['name']) == norm(buchmacher)), None) or \
        next((b for b in alle if b.get('name') and (norm(buchmacher) in norm(b['name']) or norm(b['name']) in norm(buchmacher))), None)
    aus['buchmacher'] = ziel['name'] if ziel else None
    for b in alle:
        werte = _quoten_eines(b, kader)
        if ziel is not None and b is ziel:
            aus['ziel'] = werte
        else:
            for k, v in werte.items():
                aus['andere'].setdefault(k, []).append(v)
    return aus


def _quoten_eines(b, kader):
    aus = {}
    for bet in b.get('bets') or []:
        nr = bet.get('id')
        for v in bet.get('values') or []:
            wert, q = str(v.get('value')).strip(), zahl(v.get('odd'))
            if not q or q <= 1:
                continue
            if nr in QUOTEN_OU:
                teile = wert.split()
                if len(teile) == 2 and teile[0] in ('Over', 'Under') and teile[1].endswith('.5'):
                    aus[f"{QUOTEN_OU[nr]}:{teile[0].lower()}:{teile[1]}"] = q
            elif nr in QUOTEN_3WEG and wert in QUOTEN_3WEG[nr]:
                aus[QUOTEN_3WEG[nr][wert]] = q
            elif nr in QUOTEN_SPIELER and ' - ' in wert:
                seite, stat = QUOTEN_SPIELER[nr]
                name, _, zahl_text = wert.rpartition(' - ')
                if not zahl_text.strip().isdigit():
                    continue
                for s in ([seite] if seite else ['heim', 'gast']):
                    pid = spieler_zuordnen(name, (kader or {}).get(s) or [])
                    if pid:
                        aus[f"spieler:{pid}:{stat}:over:{int(zahl_text) - 0.5}"] = q
    return aus


def spieler_zuordnen(name, kader):
    """Voller Name aus der Quotenliste -> Spieler-ID im Kader. Nur bei eindeutigem Treffer."""
    ziel = norm(name).split()
    if not ziel:
        return None
    treffer = []
    for p in kader:
        teile = norm(p['name']).split()
        if not teile:
            continue
        if teile == ziel or (teile[-1] == ziel[-1] and (len(teile) == 1 or len(ziel) == 1 or teile[0][0] == ziel[0][0])):
            treffer.append(p['id'])
    return treffer[0] if len(treffer) == 1 else None


# ---------- der Topf ----------

def baue_topf(fixture_id, buchmacher, log_laenge=20):
    fehlt = []
    roh = af('fixtures', ttl=300, id=fixture_id)
    if not roh:
        raise Quelle(f"Spiel {fixture_id} bei API-Football nicht gefunden.")
    ziel = roh[0]
    liga, h, g = ziel['league'], ziel['teams']['home'], ziel['teams']['away']
    anstoss = ziel['fixture']['timestamp']
    info = af('leagues', ttl=86400, id=liga['id'])
    typ = (info[0]['league'].get('type') if info else None) or 'League'
    umfeld = 'Liga' if typ == 'League' else 'Pokal'

    # Spielplan des Wettbewerbs; im Pokal und bei zu wenigen Spielen auch fruehere Saisons desselben Wettbewerbs
    liga_spiele = af('fixtures', ttl=1800, league=liga['id'], season=liga['season'])
    plaene = {liga['season']: liga_spiele}

    def log_ids(team_id):
        ids, saison = [], liga['season']
        while True:
            vorbei = sorted((f for f in plaene[saison] if f['fixture']['status']['short'] in BEENDET
                             and f['fixture']['timestamp'] < anstoss
                             and team_id in (f['teams']['home']['id'], f['teams']['away']['id'])),
                            key=lambda f: -f['fixture']['timestamp'])
            ids += [f['fixture']['id'] for f in vorbei]
            if len(ids) >= log_laenge or saison <= liga['season'] - 2:
                return ids[:log_laenge]
            saison -= 1
            if saison not in plaene:
                try:
                    plaene[saison] = af('fixtures', ttl=86400, league=liga['id'], season=saison)
                except Quelle:
                    plaene[saison] = []

    log = {'heim': log_ids(h['id']), 'gast': log_ids(g['id'])}

    # Schiedsrichter: seine letzten Spiele in diesem Wettbewerb
    schiri = sr_name(ziel['fixture'].get('referee'))
    sr_log = []
    if schiri:
        alle = [f for s in sorted(plaene, reverse=True) for f in plaene[s]]
        sr_log = [f['fixture']['id'] for f in sorted(alle, key=lambda f: -f['fixture']['timestamp'])
                  if f['fixture']['status']['short'] in BEENDET and f['fixture']['timestamp'] < anstoss
                  and norm(sr_name(f['fixture'].get('referee'))) == norm(schiri)][:10]
    else:
        fehlt.append('Schiedsrichter (noch nicht angesetzt)')

    # direkter Vergleich: die letzten 3 Pflichtspiele
    h2h = []
    try:
        for f in sorted(af('fixtures/headtohead', ttl=86400, h2h=f"{h['id']}-{g['id']}", last=15),
                        key=lambda f: -f['fixture']['timestamp']):
            if f['fixture']['status']['short'] in BEENDET and f['fixture']['timestamp'] < anstoss \
                    and 'friendl' not in norm(f['league']['name']):
                h2h.append(f['fixture']['id'])
    except Quelle:
        fehlt.append('direkter Vergleich')
    h2h = h2h[:3]

    spiele = details(log['heim'] + log['gast'] + sr_log + h2h)

    # zweite Quelle: FootyStats
    fs_id, fs_saison, liga_schnitt = None, None, None
    try:
        fs_saison = fs_saison_finden(ziel, liga_spiele)
        if fs_saison:
            saisons = [fs_saison]
            if len(plaene) > 1:  # fruehere Saisons desselben Wettbewerbs
                for l in fs('league-list', ttl=86400, chosen_leagues_only='true'):
                    jahre = sorted(l.get('season') or [], key=lambda s: -s['year'])
                    if any(s['id'] == fs_saison for s in jahre):
                        pos = [s['id'] for s in jahre].index(fs_saison)
                        saisons += [s['id'] for s in jahre[pos + 1:pos + len(plaene)]]
            fs_alle = []
            for nr, sid in enumerate(saisons):
                ms = fs('league-matches', ttl=1800, season_id=sid, max_per_page=1000) or []
                fs_alle += ms
                if nr == 0:
                    fertig = [m for m in ms if m.get('status') == 'complete' and zahl(m.get('team_a_fouls')) is not None]
                    karten = [(zahl(m.get('team_a_yellow_cards')) or 0) + (zahl(m.get('team_b_yellow_cards')) or 0)
                              + (zahl(m.get('team_a_red_cards')) or 0) + (zahl(m.get('team_b_red_cards')) or 0) for m in fertig]
                    fouls = [(zahl(m.get('team_a_fouls')) or 0) + (zahl(m.get('team_b_fouls')) or 0) for m in fertig]
                    if len(fertig) >= 20 and sum(karten):
                        liga_schnitt = {'spiele': len(fertig), 'karten_pro_spiel': round(sum(karten) / len(fertig), 2),
                                        'fouls_pro_karte': round(sum(fouls) / sum(karten), 2)}
            alle_af = [f for s in plaene for f in plaene[s]]
            zuordnung = team_zuordnung(alle_af, fs_alle)
            fs_anhaengen(spiele, fs_alle, zuordnung)
            for m in fs_alle:
                if m['homeID'] == zuordnung.get(h['id']) and m['awayID'] == zuordnung.get(g['id']) \
                        and abs(m['date_unix'] - anstoss) <= 3 * 86400:
                    fs_id = m['id']
            # direkter Vergleich aus anderen Wettbewerben bleibt ohne FootyStats-Wert
        else:
            fehlt.append('FootyStats führt diesen Wettbewerb nicht (keine zweite Quelle)')
    except Quelle as e:
        fehlt.append(f'FootyStats nicht erreichbar ({e})')
    if not liga_schnitt:
        fehlt.append('Ligaschnitt Karten/Fouls')

    # Kader, Ausfaelle, Aufstellung
    kader = {}
    for seite, t in (('heim', h), ('gast', g)):
        try:
            r = af('players/squads', ttl=21600, team=t['id'])
            kader[seite] = [{'id': p['id'], 'name': p['name'], 'pos': p.get('position')} for p in (r[0]['players'] if r else [])]
        except Quelle:
            kader[seite] = []
        if not kader[seite]:
            fehlt.append(f"Kader {t['name']}")
    ausfaelle = None
    try:
        ausfaelle = {'heim': [], 'gast': []}
        for x in af('injuries', ttl=600, fixture=fixture_id):
            seite = 'heim' if x['team']['id'] == h['id'] else 'gast'
            ausfaelle[seite].append({'id': x['player']['id'], 'name': x['player']['name'], 'typ': x['player'].get('type'),
                                     'grund': x['player'].get('reason')})
    except Quelle:
        ausfaelle = None
        fehlt.append('Ausfall-Liste')
    aufstellung = None
    if ziel.get('lineups') and len(ziel['lineups']) == 2 and all(l.get('startXI') for l in ziel['lineups']):
        aufstellung = {}
        for l in ziel['lineups']:
            seite = 'heim' if l['team']['id'] == h['id'] else 'gast'
            aufstellung[seite] = {'start': [x['player']['id'] for x in l['startXI']],
                                  'bank': [x['player']['id'] for x in l.get('substitutes') or []],
                                  'formation': l.get('formation')}

    # Tabelle (Dead-Rubber-Rechnung) und letztes Pflichtspiel aller Wettbewerbe (Ruhetage)
    tabelle = []
    try:
        for st in af('standings', ttl=3600, league=liga['id'], season=liga['season']):
            for gruppe in st['league']['standings']:
                for z in gruppe:
                    offen = sum(1 for f in liga_spiele if f['fixture']['status']['short'] in ('NS', 'TBD', 'PST')
                                and z['team']['id'] in (f['teams']['home']['id'], f['teams']['away']['id'])
                                and str(f['league'].get('round', '')).split(' - ')[0] == str(liga.get('round', '')).split(' - ')[0])
                    tabelle.append({'team': z['team']['id'], 'name': z['team']['name'], 'rang': z['rank'], 'punkte': z['points'],
                                    'spiele': z['all']['played'], 'gruppe': z.get('group'), 'offen': offen,
                                    'zone': z.get('description')})
    except (Quelle, KeyError, TypeError):
        tabelle = []
    if not tabelle:
        fehlt.append('Tabelle')
    letztes = {}
    for seite, t in (('heim', h), ('gast', g)):
        try:
            vor = [f for f in af('fixtures', ttl=1800, team=t['id'], last=5)
                   if f['fixture']['status']['short'] in BEENDET and f['fixture']['timestamp'] < anstoss]
            letztes[seite] = max((f['fixture']['timestamp'] for f in vor), default=None)
        except Quelle:
            letztes[seite] = None
        if not letztes[seite]:
            fehlt.append(f"letztes Pflichtspiel {t['name']}")

    quoten = quoten_lesen(fixture_id, buchmacher, kader)
    if not quoten['ziel']:
        fehlt.append(f"Quoten von {buchmacher} in der API" + (f" (vorhanden: {', '.join(quoten['verfuegbar'])})" if quoten['verfuegbar'] else ''))
    # 1X2 aus FootyStats als Rueckfall fuer die Favoritenlage
    fs_1x2 = None
    if fs_id:
        m = next((m for m in fs_alle if m['id'] == fs_id), {})
        if all((zahl(m.get(k)) or 0) > 1 for k in ('odds_ft_1', 'odds_ft_x', 'odds_ft_2')):
            fs_1x2 = [zahl(m['odds_ft_1']), zahl(m['odds_ft_x']), zahl(m['odds_ft_2'])]
    fehlt += ['Wetter (keine Quelle in dieser Umgebung)', 'Reisestrecke (keine Quelle)',
              'Flanken und Klärungen aus der Breite (keine der beiden Quellen führt sie)',
              'Eröffnungsquote (die APIs liefern nur den aktuellen Stand)']

    return {'stand': int(time.time()), 'umfeld': umfeld,
            'spiel': {'af_id': fixture_id, 'fs_id': fs_id, 'fs_saison': fs_saison, 'anstoss': anstoss, 'liga': liga['name'],
                      'liga_id': liga['id'], 'land': liga['country'], 'saison': liga['season'], 'typ': typ,
                      'runde': liga.get('round'), 'status': ziel['fixture']['status']['short'], 'schiedsrichter': schiri,
                      'heim': {'id': h['id'], 'name': h['name']}, 'gast': {'id': g['id'], 'name': g['name']}},
            'spiele': {str(k): v for k, v in spiele.items()}, 'log': log, 'h2h': h2h, 'sr_log': sr_log,
            'liga_schnitt': liga_schnitt, 'quoten': quoten, 'fs_1x2': fs_1x2, 'kader': kader, 'ausfaelle': ausfaelle,
            'aufstellung': aufstellung, 'tabelle': tabelle, 'letztes_spiel': letztes, 'fehlt': fehlt}
