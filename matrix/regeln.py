#!/usr/bin/env python3
"""Die Regeln der Bet Builder Matrix als Rechnung: Protokolle, Trefferquoten, Filter, Zettel, Confidence.

Reine Funktionen ueber dem Topf (daten.py) - kein Netz, keine Uhr. Jede Regel der Vorlage steht in
MATRIX.md mit ihrer Umsetzung; die Kuerzel (R1 ... R22) in den Sperrgruenden verweisen dorthin.
"""
import math
from datetime import datetime, timezone

TEAM_STATS = {'tore': 'Tore', 'ecken': 'Ecken', 'karten': 'Karten', 'schuesse': 'Schüsse',
              'aufs_tor': 'Schüsse aufs Tor', 'tackles': 'Tackles', 'freistoesse': 'Freistöße', 'einwuerfe': 'Einwürfe'}
SPIELER_STATS = {'schuesse': 'Schüsse', 'aufs_tor': 'Schüsse aufs Tor', 'tackles': 'Tackles',
                 'fouls': 'Fouls begangen', 'gefoult': 'Fouls gezogen'}
QUELLEN = {'tore': ('af', 'fs'), 'ecken': ('af', 'fs'), 'karten': ('af', 'fs'), 'schuesse': ('af', 'fs'),
           'aufs_tor': ('af', 'fs'), 'tackles': ('af',), 'freistoesse': ('fs',), 'einwuerfe': ('fs',)}
GEGENSEITE = {'tore', 'ecken', 'schuesse', 'aufs_tor'}      # was der Gegner zulaesst, steht in den Quellen
SUMMENPROBE = {'schuesse', 'aufs_tor', 'fouls'}             # Spielersumme laesst sich gegen die zweite Quelle halten
ANGRIFF, ABWEHR = {'schuesse', 'aufs_tor'}, {'tackles', 'fouls'}
ERGEBNIS = {'sieg_heim': {'heim': 'S', 'gast': 'N'}, 'remis': {'heim': 'U', 'gast': 'U'},
            'sieg_gast': {'heim': 'N', 'gast': 'S'}, 'dc_1x': {'heim': 'SU', 'gast': 'NU'},
            'dc_12': {'heim': 'SN', 'gast': 'SN'}, 'dc_x2': {'heim': 'UN', 'gast': 'SU'}}
ERGEBNIS_TEXT = {'sieg_heim': 'Sieg {h}', 'remis': 'Unentschieden', 'sieg_gast': 'Sieg {g}',
                 'dc_1x': 'Doppelte Chance {h} oder Remis', 'dc_12': 'Doppelte Chance {h} oder {g}',
                 'dc_x2': 'Doppelte Chance Remis oder {g}'}
STUFE_HOCH = {'dc_1x': 'sieg_heim', 'dc_x2': 'sieg_gast'}
BELEG_TEXT = {'A': 'doppelt belegt (beide Quellen Spiel für Spiel gleich)',
              'B': 'eine Quelle, Summenprobe gegen die zweite bestanden',
              'C': 'eine Quelle, keine Gegenprobe möglich'}
ANDERE = {'heim': 'gast', 'gast': 'heim'}


# ---------- Werte ----------

def teamwert(m, quelle, seite, stat):
    if stat == 'tackles':
        if quelle != 'af' or not m.get('spieler'):
            return None
        return sum(p['tackles'] for p in m['spieler'][seite])
    q = m.get(quelle)
    if not q or not q.get(seite):
        return None
    t = q[seite]
    if stat == 'karten':
        return None if t.get('gelb') is None or t.get('rot') is None else t['gelb'] + t['rot']
    return t.get(stat)


def sicht(m, team_id):
    return 'heim' if m['heim'] == team_id else 'gast'


def wert_im_spiel(m, quelle, team_id, rolle, stat):
    """rolle: eigen | zugelassen | summe | mehr (eigen minus Gegner) | weniger (Gegner minus eigen)."""
    s = sicht(m, team_id)
    a, b = teamwert(m, quelle, s, stat), teamwert(m, quelle, ANDERE[s], stat)
    if rolle == 'eigen':
        return a
    if rolle == 'zugelassen':
        return b
    if a is None or b is None:
        return None
    return a + b if rolle == 'summe' else a - b if rolle == 'mehr' else b - a


def trifft(spec, wert, linie, log_seite=None):
    if wert is None:
        return None
    if spec['art'] == 'ergebnis':
        return ('S' if wert > 0 else 'U' if wert == 0 else 'N') in ERGEBNIS[spec['typ']][log_seite]
    if spec['art'] == 'rennen':
        return wert > 0
    return wert > linie if spec['richtung'] == 'over' else wert < linie


def datum(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime('%d.%m.%y')


# ---------- Protokolle ----------

def _rollen(spec):
    """Welche Protokolle ein Leg tragen muessen: (Seite des Protokolls, Rolle, Bezeichnung)."""
    art, s = spec['art'], spec.get('seite')
    if art == 'spiel':
        return [('heim', 'summe', 'Spiele von {heim}'), ('gast', 'summe', 'Spiele von {gast}')]
    if art == 'ergebnis':
        return [('heim', 'mehr', 'Spiele von {heim}'), ('gast', 'mehr', 'Spiele von {gast}')]
    if art == 'rennen':
        return [(s, 'mehr', 'Spiele von {' + s + '}: mehr als der Gegner'),
                (ANDERE[s], 'weniger', 'Spiele von {' + ANDERE[s] + '}: weniger als der Gegner')]
    aus = [(s, 'eigen', 'Spiele von {' + s + '}')]
    if spec['stat'] in GEGENSEITE:
        aus.append((ANDERE[s], 'zugelassen', 'Spiele von {' + ANDERE[s] + '}: vom Gegner zugelassen'))
    return aus


def team_teile(topf, einst, spec, linie):
    stat = 'tore' if spec['art'] == 'ergebnis' else spec['stat']
    namen = {'heim': topf['spiel']['heim']['name'], 'gast': topf['spiel']['gast']['name']}
    teile = []
    for log_seite, rolle, name in _rollen(spec):
        if rolle == 'zugelassen' and not einst.get('gegenseite_pruefen', True):
            continue
        team = topf['spiel'][log_seite]['id']
        eintraege = []
        for i in topf['log'][log_seite][:10]:
            m = topf['spiele'][str(i)]
            w = {q: wert_im_spiel(m, q, team, rolle, stat) for q in ('af', 'fs')}
            s = sicht(m, team)
            eintraege.append({'id': m['id'], 'datum': datum(m['ts']), 'gegner': m[ANDERE[s] + '_name'], 'ort': 'H' if s == 'heim' else 'A',
                              'af': w['af'], 'fs': w['fs'], 't_af': trifft(spec, w['af'], linie, log_seite),
                              't_fs': trifft(spec, w['fs'], linie, log_seite),
                              'td': (m['tore'][s] or 0) - (m['tore'][ANDERE[s]] or 0)})
        teile.append(_werte_teil({'name': name.format(**namen), 'eintraege': eintraege, 'haupt': rolle != 'zugelassen'}, stat))
    if spec['art'] == 'spiel' and stat == 'karten' and topf.get('sr_log'):
        eintraege = []
        for i in topf['sr_log'][:10]:
            m = topf['spiele'][str(i)]
            w = {q: wert_im_spiel(m, q, m['heim'], 'summe', stat) for q in ('af', 'fs')}
            eintraege.append({'id': m['id'], 'datum': datum(m['ts']), 'gegner': f"{m['heim_name']} – {m['gast_name']}", 'ort': '',
                              'af': w['af'], 'fs': w['fs'], 't_af': trifft(spec, w['af'], linie), 't_fs': trifft(spec, w['fs'], linie), 'td': 0})
        if len(eintraege) >= einst.get('sr_min_spiele', 5):
            teile.append(_werte_teil({'name': f"Spiele von Schiedsrichter {topf['spiel']['schiedsrichter']}", 'eintraege': eintraege,
                                      'haupt': True, 'kurz_erlaubt': True}, stat))
    return teile


def _werte_teil(teil, stat):
    q, e_alle = QUELLEN[stat], teil['eintraege']
    teil['beleg'], teil['problem'] = 'A', None
    if len(e_alle) < 10 and not teil.get('kurz_erlaubt'):
        teil['problem'] = f"nur {len(e_alle)} Spiele im Protokoll (10 nötig)"
    for e in e_alle:
        if len(q) == 2:
            e['t'] = e['t_af']
            if e['t_af'] is None:
                teil['problem'] = teil['problem'] or f"Wert von API-Football fehlt ({e['datum']} {e['gegner']})"
            elif e['t_fs'] is None:
                teil['beleg'] = 'C'
            elif e['t_af'] != e['t_fs']:
                teil['problem'] = teil['problem'] or (f"Quellen widersprechen sich ({e['datum']} {e['gegner']}: "
                                                      f"API-Football {e['af']}, FootyStats {e['fs']})")
        else:
            e['t'] = e['t_af'] if q == ('af',) else e['t_fs']
            teil['beleg'] = 'C'
            if e['t'] is None:
                teil['problem'] = teil['problem'] or f"Wert fehlt ({e['datum']} {e['gegner']})"
    teil['n'] = len(e_alle)
    teil['treffer'] = sum(1 for e in e_alle if e.get('t'))
    return teil


def summenprobe(m, s, stat):
    """Abweichung zwischen der Summe der Spielerwerte (API-Football) und dem Teamwert der zweiten Quelle.
    Rueckgabe (Abzug, geprueft). Der Abzug wird dem Spieler im Zweifel voll angelastet."""
    if stat not in SUMMENPROBE or not m.get('spieler'):
        return 0, False
    summe = sum(p[stat] for p in m['spieler'][s])
    fsw = teamwert(m, 'fs', s, stat) if stat != 'fouls' else ((m.get('fs') or {}).get(s) or {}).get('fouls')
    if fsw is None:
        return 0, False
    if stat == 'schuesse':  # API-Football zaehlt geblockte Schuesse beim Spieler meist nicht mit
        geblockt = ((m.get('af') or {}).get(s) or {}).get('geblockt') or 0
        return min(abs(summe - fsw), abs(summe - (fsw - geblockt))), True
    return abs(summe - fsw), True


def spieler_eintraege(topf, seite, pid):
    """Alle Einsaetze (mindestens 1 Minute) des Spielers im Wettbewerbs-Protokoll seines Teams, neueste zuerst."""
    team, aus = topf['spiel'][seite]['id'], []
    for i in topf['log'][seite]:
        m = topf['spiele'][str(i)]
        if not m.get('spieler'):
            continue
        s = sicht(m, team)
        p = next((x for x in m['spieler'][s] if x['id'] == pid), None)
        if p and p['min'] > 0:
            aus.append((m, s, p))
    return aus


def spieler_teil(topf, spec, linie):
    stat, eintraege = spec['stat'], []
    for m, s, p in spieler_eintraege(topf, spec['seite'], spec['pid'])[:10]:
        abzug, geprueft = summenprobe(m, s, stat)
        eintraege.append({'id': m['id'], 'datum': datum(m['ts']), 'gegner': m[ANDERE[s] + '_name'], 'ort': 'H' if s == 'heim' else 'A',
                          'af': p[stat], 'abzug': abzug, 'geprueft': geprueft, 'min': p['min'], 'start': p['start'],
                          't': p[stat] - abzug > linie, 'td': (m['tore'][s] or 0) - (m['tore'][ANDERE[s]] or 0)})
    teil = {'name': f"Einsätze von {spec['name']}", 'eintraege': eintraege, 'haupt': True, 'n': len(eintraege),
            'treffer': sum(1 for e in eintraege if e['t']), 'problem': None,
            'beleg': 'B' if stat in SUMMENPROBE and eintraege and all(e['geprueft'] for e in eintraege) else 'C'}
    if len(eintraege) < 10:
        teil['problem'] = f"nur {len(eintraege)} Einsätze im Protokoll (10 nötig)"
    return teil


def teile_fuer(topf, einst, spec, linie):
    return [spieler_teil(topf, spec, linie)] if spec['art'] == 'spieler' else team_teile(topf, einst, spec, linie)


def sr_von(teile):
    """Trefferquote des Legs in Prozent: das schwaechste der beteiligten Protokolle (abgerundet)."""
    if not teile or any(t['n'] == 0 for t in teile):
        return 0
    return min(t['treffer'] * 100 // t['n'] for t in teile)


def naechste_linie(spec, schritte=1):
    return spec['linie'] + schritte if spec['richtung'] == 'over' else spec['linie'] - schritte


def h2h_fuer(topf, spec, linie):
    """Die letzten 3 direkten Pflichtspiele: wie oft haette die Linie getroffen?"""
    werte = []
    for i in topf.get('h2h', [])[:3]:
        m = topf['spiele'].get(str(i))
        if not m:
            continue
        if spec['art'] == 'spieler':
            team = topf['spiel'][spec['seite']]['id']
            if team not in (m['heim'], m['gast']) or not m.get('spieler'):
                continue
            p = next((x for x in m['spieler'][sicht(m, team)] if x['id'] == spec['pid']), None)
            if not p or p['min'] <= 0:
                continue
            werte.append({'datum': datum(m['ts']), 'wert': p[spec['stat']], 't': p[spec['stat']] > linie})
            continue
        stat = 'tore' if spec['art'] == 'ergebnis' else spec['stat']
        seite = spec.get('seite') or 'heim'
        team = topf['spiel'][seite]['id']
        rolle = {'spiel': 'summe', 'team': 'eigen', 'rennen': 'mehr', 'ergebnis': 'mehr'}[spec['art']]
        w = wert_im_spiel(m, 'af', team, rolle, stat)
        if w is None:
            w = wert_im_spiel(m, 'fs', team, rolle, stat)
        if w is None:
            continue
        werte.append({'datum': datum(m['ts']), 'wert': w, 't': trifft(spec, w, linie, seite)})
    return {'n': len(werte), 'treffer': sum(1 for w in werte if w['t']), 'werte': werte}


# ---------- Lage des Spiels ----------

def lage(topf, einst):
    sp = topf['spiel']
    L = {'hinweise': [], 'spieler': {}}
    q = topf['quoten']['ziel']
    trio, quelle = [q.get('ergebnis:sieg_heim'), q.get('ergebnis:remis'), q.get('ergebnis:sieg_gast')], topf['quoten'].get('buchmacher')
    if not all(trio):
        trio, quelle = topf.get('fs_1x2'), 'FootyStats'
    L['p'] = None
    if trio and all(trio):
        inv = [1 / x for x in trio]
        L['p'] = [round(i / sum(inv), 3) for i in inv]
        L['p_quelle'] = quelle
    # erwarteter Ballbesitz aus den letzten 10 Spielen beider Teams
    besitz = {}
    for seite in ('heim', 'gast'):
        werte = []
        for i in topf['log'][seite][:10]:
            m = topf['spiele'][str(i)]
            s = sicht(m, sp[seite]['id'])
            w = ((m.get('af') or {}).get(s) or {}).get('ballbesitz')
            if w is None:
                w = ((m.get('fs') or {}).get(s) or {}).get('ballbesitz')
            if w is not None:
                werte.append(w)
        besitz[seite] = sum(werte) / len(werte) if werte else None
    L['besitz'] = besitz
    L['besitz_erwartet'] = None
    if besitz['heim'] is not None and besitz['gast'] is not None:
        L['besitz_erwartet'] = round((besitz['heim'] + 100 - besitz['gast']) / 2, 1)
    L['favorit'] = L['blowout'] = None
    fav, blow = einst['favorit_siegwahrscheinlichkeit'], einst['blowout_siegwahrscheinlichkeit']
    if L['p']:
        if max(L['p'][0], L['p'][2]) >= fav:
            L['favorit'] = 'heim' if L['p'][0] > L['p'][2] else 'gast'
        if max(L['p'][0], L['p'][2]) >= blow:
            L['blowout'] = 'heim' if L['p'][0] > L['p'][2] else 'gast'
    if not L['favorit'] and L['besitz_erwartet'] is not None:
        if L['besitz_erwartet'] >= einst['favorit_ballbesitz']:
            L['favorit'] = 'heim'
        elif L['besitz_erwartet'] <= 100 - einst['favorit_ballbesitz']:
            L['favorit'] = 'gast'
    if not L['p']:
        L['hinweise'].append('1X2-Quoten fehlen: Favoritenlage nur über den Ballbesitz geprüft.')
    L['dead'] = [s for s in ('heim', 'gast') if platz_fest(topf.get('tabelle') or [], sp[s]['id'])]
    L['schiri'] = sr_index(topf, einst)
    L['ruhetage'] = {s: (round((sp['anstoss'] - t) / 86400, 1) if t else None) for s, t in (topf.get('letztes_spiel') or {}).items()}
    L['minuten_bis_anpfiff'] = (sp['anstoss'] - topf['stand']) / 60
    return L


def platz_fest(tabelle, team_id):
    """Dead Rubber, rechnerisch: Der Tabellenplatz kann sich nicht mehr aendern."""
    z = next((r for r in tabelle if r['team'] == team_id), None)
    if not z or not z.get('offen'):
        return False
    gruppe = [r for r in tabelle if r.get('gruppe') == z.get('gruppe') and r['team'] != team_id]
    if not gruppe:
        return False
    for r in gruppe:
        if r['rang'] < z['rang'] and z['punkte'] + 3 * z['offen'] >= r['punkte']:
            return False
        if r['rang'] > z['rang'] and r['punkte'] + 3 * r['offen'] >= z['punkte']:
            return False
    return True


def sr_index(topf, einst):
    """Schiedsrichter-Index aus seinen letzten Spielen im Wettbewerb: Karten je Spiel, Fouls je Karte."""
    if not topf['spiel'].get('schiedsrichter'):
        return None
    spiele = [topf['spiele'][str(i)] for i in topf.get('sr_log', [])[:10]]
    karten = [wert_im_spiel(m, 'af', m['heim'], 'summe', 'karten') for m in spiele]
    fouls = [((m.get('af') or {}).get('heim') or {}).get('fouls', 0) + ((m.get('af') or {}).get('gast') or {}).get('fouls', 0)
             for m in spiele if m.get('af')]
    karten = [k for k in karten if k is not None]
    if len(karten) < einst.get('sr_min_spiele', 5):
        return None
    aus = {'name': topf['spiel']['schiedsrichter'], 'spiele': len(karten), 'karten_pro_spiel': round(sum(karten) / len(karten), 2),
           'fouls_pro_karte': round(sum(fouls) / sum(karten), 2) if sum(karten) else None, 'faktor': None}
    if topf.get('liga_schnitt'):
        aus['faktor'] = round(aus['karten_pro_spiel'] / topf['liga_schnitt']['karten_pro_spiel'], 2)
    return aus


def spieler_lage(topf, einst, L, seite, pid):
    """Alles, was einen Spieler unabhaengig von der Linie sperrt oder eine Stufe Sicherheitsabstand verlangt."""
    if (seite, pid) in L['spieler']:
        return L['spieler'][(seite, pid)]
    gruende, marge, hinweise = [], [], []
    team = topf['spiel'][seite]['id']
    kader = (topf.get('kader') or {}).get(seite)
    if kader and pid not in {p['id'] for p in kader}:
        gruende.append('R6 Kader: nicht im aktuellen Kader')
    for a in ((topf.get('ausfaelle') or {}).get(seite) or []):
        if a['id'] == pid:
            gruende.append(f"R6 Kader: als Ausfall gemeldet ({a.get('typ')}: {a.get('grund')})")
    auf = topf.get('aufstellung')
    if auf and auf.get(seite):
        if pid not in auf[seite]['start']:
            gruende.append('R6 Aufstellung: nicht in der bestätigten Startelf')
    elif L['minuten_bis_anpfiff'] <= 60:
        gruende.append('R6 Aufstellung: weniger als 60 Minuten bis zum Anpfiff und keine bestätigte Aufstellung')
    einsaetze = spieler_eintraege(topf, seite, pid)
    starts = [(m, p) for m, s, p in einsaetze if p['start']]
    # R16 Minuten-Untergrenze aus den letzten 3 Startelf-Einsaetzen
    if len(starts) < 3:
        gruende.append(f"R16 Minuten: nur {len(starts)} Startelf-Einsätze im Protokoll (3 nötig)")
    else:
        tief = min(p['min'] for m, p in starts[:3])
        if tief < einst['minuten_untergrenze']:
            gruende.append(f"R16 Minuten: in den letzten 3 Startelf-Einsätzen einmal nur {tief} Minuten (Untergrenze {einst['minuten_untergrenze']})")
    # Stammspieler: Startelf in den letzten 5 Spielen des Teams
    letzte5 = topf['log'][seite][:5]
    gestartet = sum(1 for m, p in starts if m['id'] in letzte5)
    if gestartet < einst['stamm_starts_von_5']:
        gruende.append(f"R16 Minuten: nur {gestartet} von den letzten 5 Spielen des Teams in der Startelf (nötig {einst['stamm_starts_von_5']})")
    # R14 Wechsel-Deckel: letzte 5 Startelf-Einsaetze
    frueh = sum(1 for m, p in starts[:5] if p['min'] < einst['wechsel_vor_minute'] and not p['rot'])
    if frueh > 1:
        marge.append(f"R14 Wechsel: in {frueh} der letzten 5 Startelf-Einsätze vor der {einst['wechsel_vor_minute']}. Minute raus")
    # R17 Rueckkehr nach Ausfall: 3+ Spiele am Stueck nicht im Spieltagskader (juengstes davon in den letzten
    # 30 Tagen), danach 2 volle Spiele noetig. Der Grund des Fehlens steht nicht in den Daten - jedes Fehlen zaehlt.
    anstoss, status = topf['spiel']['anstoss'], []
    for i in topf['log'][seite]:
        m = topf['spiele'][str(i)]
        if not m.get('spieler'):
            break
        status.append((m, next((x for x in m['spieler'][sicht(m, team)] if x['id'] == pid), None)))
    i = 0
    while i < len(status):
        if status[i][1] is not None:
            i += 1
            continue
        j = i
        while j < len(status) and status[j][1] is None:
            j += 1
        if j - i >= 3 and anstoss - status[i][0]['ts'] <= 30 * 86400:
            voll = sum(1 for m, p in status[:i] if p and p['min'] >= einst['voll_minuten'])
            if voll < 2:
                gruende.append(f"R17 Rückkehr: {j - i} Spiele am Stück gefehlt, seither erst {voll} volle Spiele (2 nötig)")
            break
        i = j
    aus = {'gruende': gruende, 'marge': marge, 'hinweise': hinweise}
    L['spieler'][(seite, pid)] = aus
    return aus


# ---------- Quoten ----------

def quoten_schluessel(spec):
    a = spec['art']
    if a == 'spiel':
        return f"spiel:{spec['stat']}:{spec['richtung']}:{spec['linie']}"
    if a == 'team':
        return f"team:{spec['seite']}:{spec['stat']}:{spec['richtung']}:{spec['linie']}"
    if a == 'ergebnis':
        return f"ergebnis:{spec['typ']}"
    if a == 'rennen':
        return f"rennen:{spec['seite']}:{spec['stat']}"
    return f"spieler:{spec['pid']}:{spec['stat']}:over:{spec['linie']}"


def _poisson_ueber(lam, linie):
    k = int(math.floor(linie))
    return 1 - sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(k + 1))


def quote_schaetzen(quoten, spec):
    """Quote einer Nebenlinie aus der naechsten Hauptlinie desselben Marktes (Poisson, gleiche Marge).
    Nur ein Richtwert - die echte Quote steht in der App."""
    if spec['art'] not in ('spiel', 'team'):
        return None
    stamm = quoten_schluessel(spec).rsplit(':', 2)[0]
    linien = sorted({float(k.rsplit(':', 1)[1]) for k in quoten if k.startswith(stamm + ':over:') and (stamm + ':under:' + k.rsplit(':', 1)[1]) in quoten},
                    key=lambda l: abs(l - spec['linie']))
    if not linien:
        return None
    l0 = linien[0]
    o, u = quoten[f"{stamm}:over:{l0}"], quoten[f"{stamm}:under:{l0}"]
    rand = 1 / o + 1 / u
    p0 = (1 / o) / rand
    lo, hi = 0.01, 120.0
    for _ in range(60):
        mitte = (lo + hi) / 2
        if _poisson_ueber(mitte, l0) < p0:
            lo = mitte
        else:
            hi = mitte
    p = _poisson_ueber((lo + hi) / 2, spec['linie'])
    p = p if spec['richtung'] == 'over' else 1 - p
    if p <= 0.005:
        return None
    return max(1.01, round(1 / (p * rand), 2))


def median(werte):
    w = sorted(werte)
    return (w[len(w) // 2] + w[(len(w) - 1) // 2]) / 2


# ---------- Bewertung eines Kandidaten ----------

def leg_text(topf, spec):
    h, g = topf['spiel']['heim']['name'], topf['spiel']['gast']['name']
    r = {'over': 'Over', 'under': 'Under'}.get(spec.get('richtung'))
    if spec['art'] == 'spiel':
        return f"Spiel – {TEAM_STATS[spec['stat']]} {r} {spec['linie']}"
    if spec['art'] == 'team':
        return f"{topf['spiel'][spec['seite']]['name']} – {TEAM_STATS[spec['stat']]} {r} {spec['linie']}"
    if spec['art'] == 'ergebnis':
        return ERGEBNIS_TEXT[spec['typ']].format(h=h, g=g)
    if spec['art'] == 'rennen':
        return f"Meiste {TEAM_STATS[spec['stat']]}: {topf['spiel'][spec['seite']]['name']}"
    return f"{spec['name']} ({topf['spiel'][spec['seite']]['name']}) – {SPIELER_STATS[spec['stat']]} {int(spec['linie'] + 0.5)}+"


def gruppe_von(spec):
    a = spec['art']
    if a == 'ergebnis':
        return 'ergebnis'
    if a == 'spieler':
        return f"spieler:{spec['pid']}:{spec['stat']}"
    return f"{a}:{spec.get('seite', '')}:{spec['stat']}"


def bewerte(topf, konf, einst, L, spec, quoten_start=None):
    hat_linie = spec['art'] in ('spiel', 'team', 'spieler')
    linie = spec.get('linie')
    teile = teile_fuer(topf, einst, spec, linie)
    sr = sr_von(teile)
    k = dict(spec)
    k.update({'id': quoten_schluessel(spec), 'gruppe': gruppe_von(spec), 'text': leg_text(topf, spec), 'teile': teile, 'sr': sr,
              'ist_prop': spec['art'] == 'spieler', 'beleg': max((t['beleg'] for t in teile), default='C')})
    gruende, hinweise = [], []
    for t in teile:
        if t['problem']:
            gruende.append(f"R9 Daten-Handshake: {t['name']} – {t['problem']}")
    if k['beleg'] not in einst['beleg_erlaubt']:
        gruende.append(f"R9 Daten-Handshake: {BELEG_TEXT[k['beleg']]} – nicht zugelassen")
    if sr < konf['min_sr']:
        gruende.append(f"R3 Mindest-Trefferquote: {sr} % unter {konf['min_sr']} %")
    elif hat_linie and spec['richtung'] == 'over' and linie == 1.5 and sr < 90:
        gruende.append(f"R10 Over-1.5-Regel: {sr} % unter 90 % – zurück auf Over 0.5")
    # Sicherheitsabstand: Trefferquote an der naechsten Stufe
    k['marge'] = sr_von(teile_fuer(topf, einst, spec, naechste_linie(spec))) if hat_linie else 0
    # R20 direkter Vergleich
    k['h2h'] = h2h_fuer(topf, spec, linie)
    if k['h2h']['n'] and (k['h2h']['n'] - k['h2h']['treffer']) / k['h2h']['n'] > 0.5:
        gruende.append(f"R20 H2H-Deckel: in {k['h2h']['n'] - k['h2h']['treffer']} der letzten {k['h2h']['n']} direkten Spiele verfehlt")
    braucht_marge = []
    stat = spec.get('stat')
    # R13 Ecken eines Teams nur mit Flanken-/Klaerungsdaten
    if spec['art'] == 'team' and stat == 'ecken' and not einst.get('team_ecken_ohne_flankendaten'):
        gruende.append('R13 Flanken-Index: Flanken- und Klärungsdaten fehlen in beiden Quellen – Team-Ecken gesperrt')
    # Schiedsrichter bei Kartenlinien
    if stat == 'karten':
        sr_i = L['schiri']
        if not sr_i:
            if not einst.get('karten_ohne_schiedsrichter'):
                gruende.append('R22 Schiedsrichter: nicht angesetzt oder zu wenige Spiele – Kartenlinien gesperrt')
        elif spec['art'] == 'team' and sr_i.get('faktor') is not None:
            if spec['richtung'] == 'over' and sr_i['faktor'] < einst['sr_milde_faktor']:
                gruende.append(f"R22 Schiedsrichter: milde Linie ({sr_i['karten_pro_spiel']} Karten je Spiel, Faktor {sr_i['faktor']})")
            if spec['richtung'] == 'under' and sr_i['faktor'] > einst['sr_streng_faktor']:
                gruende.append(f"R22 Schiedsrichter: strenge Linie ({sr_i['karten_pro_spiel']} Karten je Spiel, Faktor {sr_i['faktor']})")
    if spec['art'] == 'spieler':
        seite = spec['seite']
        pl = spieler_lage(topf, einst, L, seite, spec['pid'])
        gruende += pl['gruende']
        braucht_marge += pl['marge']
        # R11 Spielverlauf-Falle
        if L['favorit'] == seite and stat in ABWEHR:
            gruende.append('R11 Spielverlauf: klarer Favorit – Abwehr-Props (Tackles, Fouls) dieses Teams gesperrt')
        if L['favorit'] == ANDERE[seite] and stat in ANGRIFF:
            gruende.append('R11 Spielverlauf: klarer Außenseiter – Angriffs-Props (Schüsse) dieses Teams gesperrt')
        # R18 Dead Rubber
        if L['dead'] and stat in ANGRIFF and linie > 0.5:
            gruende.append('R18 Dead Rubber: Tabellenplatz steht fest – offensive Spieler-Meilensteine gesperrt')
        # R19 Kantersieg-Gefahr heute
        if L['blowout'] == seite:
            braucht_marge.append('R19 Kantersieg-Gefahr: Favorit könnte früh wechseln')
    # R19 Trefferquote durch Kantersiege aufgeblaeht?
    if spec['art'] == 'spieler' or (spec['art'] == 'team' and stat == 'ecken'):
        rest = [e for e in teile[0]['eintraege'] if e['td'] < einst['blowout_tordifferenz']]
        if 3 <= len(rest) < len(teile[0]['eintraege']):
            sr_rest = sum(1 for e in rest if e['t']) * 100 // len(rest)
            if sr_rest < konf['min_sr'] <= sr:
                gruende.append(f"R19 Kantersiege: ohne Siege mit {einst['blowout_tordifferenz']}+ Toren Abstand nur {sr_rest} %")
    if braucht_marge and hat_linie and k['marge'] < konf['min_sr']:
        gruende.append(f"{'; '.join(braucht_marge)} – eine Stufe Sicherheitsabstand nötig, die nächste Stufe hält aber nur {k['marge']} %")
    elif braucht_marge:
        hinweise.append('; '.join(braucht_marge) + ' – Sicherheitsabstand vorhanden')
    # Quote
    q, schl = topf['quoten'], k['id']
    k['quote'], k['quote_art'] = q['ziel'].get(schl), 'api' if schl in q['ziel'] else None
    if k['quote'] is None and q['ziel']:
        s = quote_schaetzen(q['ziel'], spec)
        if s:
            k['quote'], k['quote_art'] = s, 'geschätzt'
    elif k['quote'] is None:  # Zielbuchmacher nicht in der API: Median der anderen Buchmacher als Richtwert
        if 'markt' not in L:
            L['markt'] = {s: round(median(w), 2) for s, w in q['andere'].items()}
        if schl in L['markt']:
            k['quote'], k['quote_art'] = L['markt'][schl], 'anderer Buchmacher'
        else:
            s = quote_schaetzen(L['markt'], spec)
            if s:
                k['quote'], k['quote_art'] = s, 'geschätzt'
    # R21 Linienbewegung / gedrueckte Quote
    if k['quote_art'] == 'api':
        if quoten_start and quoten_start.get(schl) and k['quote'] < quoten_start[schl] * (1 - einst['quote_gefallen_anteil']):
            gruende.append(f"R21 Linienbewegung: Quote seit dem ersten Abruf von {quoten_start[schl]} auf {k['quote']} gefallen")
        andere = q['andere'].get(schl, [])
        if len(andere) >= 3 and k['quote'] < median(andere) * (1 - einst['quote_unter_markt_anteil']):
            gruende.append(f"R21 Linienbewegung: Quote {k['quote']} liegt klar unter dem Markt (Median {round(median(andere), 2)} bei {len(andere)} Buchmachern)")
    k['gruende'], k['hinweise'], k['ok'] = gruende, hinweise, not gruende
    return k


def alle_specs(topf, einst):
    specs = []
    lin = einst['linien']

    def reihe(a, b):
        x = a
        while x <= b + 1e-9:
            yield round(x, 1)
            x += 1
    for stat in TEAM_STATS:
        for r in ('over', 'under'):
            for l in reihe(*lin['spiel'][stat]):
                specs.append({'art': 'spiel', 'stat': stat, 'richtung': r, 'linie': l})
            for seite in ('heim', 'gast'):
                for l in reihe(*lin['team'][stat]):
                    specs.append({'art': 'team', 'seite': seite, 'stat': stat, 'richtung': r, 'linie': l})
    for typ in ERGEBNIS:
        specs.append({'art': 'ergebnis', 'typ': typ})
    for stat in ('ecken', 'karten', 'schuesse', 'aufs_tor'):
        for seite in ('heim', 'gast'):
            specs.append({'art': 'rennen', 'seite': seite, 'stat': stat})
    for seite in ('heim', 'gast'):
        team, gesehen = topf['spiel'][seite]['id'], {}
        for i in topf['log'][seite][:5]:
            m = topf['spiele'][str(i)]
            for p in (m.get('spieler') or {}).get(sicht(m, team)) or []:
                if p['start'] and p['pos'] != 'G':
                    gesehen.setdefault(p['id'], p['name'])
        for pid, name in gesehen.items():
            for stat in SPIELER_STATS:
                for l in reihe(*lin['spieler'][stat]):
                    specs.append({'art': 'spieler', 'seite': seite, 'pid': pid, 'name': name, 'stat': stat, 'richtung': 'over', 'linie': l})
    return specs


def kandidaten(topf, konf, einst, quoten_start=None):
    L = lage(topf, einst)
    return [bewerte(topf, konf, einst, L, s, quoten_start) for s in alle_specs(topf, einst)], L


# ---------- Zettel ----------

def guete(k):
    """Reihenfolge der Auswahl: Trefferquote, dann Sicherheitsabstand, dann Beleg - nie die Art des Marktes (R4)."""
    return (-k['sr'], -k['marge'], 'ABC'.index(k['beleg']), 0 if k['quote_art'] == 'api' else 1 if k.get('quote') else 2, k['id'])


def _teil_von(a, b):
    """Ist a ein Teil von b (Spieler < eigenes Team < Spiel), bei gleicher Statistik?"""
    if a.get('stat') != b.get('stat') or a['art'] == b['art']:
        return False
    if b['art'] == 'spiel':
        return a['art'] in ('team', 'spieler')
    return b['art'] == 'team' and a['art'] == 'spieler' and a['seite'] == b['seite']


def vertraeglich(a, b):
    if a['gruppe'] == b['gruppe']:
        return False
    linien = all(x['art'] in ('spiel', 'team', 'spieler') for x in (a, b))
    if linien and a['stat'] == b['stat'] and a['richtung'] != b['richtung']:
        return False  # keine Kette aus Over und Under derselben Statistik
    if linien:
        for teil, ganz in ((a, b), (b, a)):
            if _teil_von(teil, ganz):
                if teil['richtung'] == 'over' and ganz['linie'] <= teil['linie']:
                    return False  # das Ganze ist dann schon mit dem Teil erfuellt
                if teil['richtung'] == 'under' and ganz['linie'] <= teil['linie']:
                    return False
    for erg, anderes in ((a, b), (b, a)):
        if erg['art'] == 'ergebnis' and anderes['art'] == 'team' and anderes['stat'] == 'tore' and anderes['richtung'] == 'under' \
                and anderes['linie'] == 0.5:
            sieger = {'sieg_heim': 'heim', 'sieg_gast': 'gast'}.get(erg['typ'])
            if sieger == anderes['seite']:
                return False
    return True


def waehle(pool, konf):
    """Die besten Legs nach Guete, innerhalb von Leg-Zahl und Spieler-Prop-Grenzen. Fuellt nie mit Ungeprueftem auf."""
    n, pmin, pmax = konf['legs'], konf['props_min'], konf['props_max']
    legs = []
    for k in sorted(pool, key=guete):
        if len(legs) == n:
            break
        props = sum(1 for l in legs if l['ist_prop'])
        if k['ist_prop'] and props >= pmax:
            continue
        if not k['ist_prop'] and (len(legs) - props) >= n - pmin:
            continue
        if all(vertraeglich(k, l) for l in legs):
            legs.append(k)
    return legs


def gesamtquote(legs):
    """Produkt der Einzelquoten (Richtwert) und Zahl der Legs ohne Quote."""
    q, ohne = 1.0, 0
    for l in legs:
        if l.get('quote'):
            q *= l['quote']
        else:
            ohne += 1
    return round(q, 2), ohne


def stufen(legs, pool, gesperrt=()):
    """Moegliche Schritte der Mikro-Eskalation: ein Leg auf die naechste gepruefte Stufe desselben Marktes."""
    nach_id = {k['id']: k for k in pool}
    aus = []
    for l in legs:
        if l['art'] == 'ergebnis':
            ziel = nach_id.get(f"ergebnis:{STUFE_HOCH.get(l['typ'])}")
        elif l['art'] in ('spiel', 'team', 'spieler'):
            spec = dict(l, linie=naechste_linie(l))
            ziel = nach_id.get(quoten_schluessel(spec))
        else:
            ziel = None
        if ziel and ziel['ok'] and ziel['id'] not in gesperrt and all(vertraeglich(ziel, x) for x in legs if x is not l):
            aus.append((l, ziel))
    return sorted(aus, key=lambda s: (-s[0]['sr'], -s[1]['sr'], -s[1]['marge'], s[1]['id']))


def _tausch(legs, pool, konf):
    """Ein Tausch der Eskalation: kleinste Quote raus, bester gepruefter Markt mit hoeherer Quote rein."""
    props = sum(1 for l in legs if l['ist_prop'])
    for alt in sorted((l for l in legs if l.get('quote')), key=lambda l: (l['quote'], -l['sr'])):  # nur Legs mit bekannter Quote
        for k in sorted(pool, key=guete):
            if any(k is l for l in legs) or not k.get('quote') or k['quote'] <= alt['quote']:
                continue
            neu_props = props - alt['ist_prop'] + k['ist_prop']
            if not konf['props_min'] <= neu_props <= konf['props_max']:
                continue
            if all(vertraeglich(k, x) for x in legs if x is not alt):
                return alt, k
    return None


def tor_kopplung(topf, legs, konf):
    """R12: Spieler-Props muessen auch in den Spielen halten, in denen die gewaehlte Tor-Linie traf."""
    tor_legs = [l for l in legs if l['art'] in ('spiel', 'team') and l['stat'] == 'tore']
    raus = []
    for p in (l for l in legs if l['ist_prop']):
        team = topf['spiel'][p['seite']]['id']
        for t in tor_legs:
            passend = []
            for e in p['teile'][0]['eintraege']:
                m = topf['spiele'][str(e['id'])]
                if t['art'] == 'spiel':
                    w = wert_im_spiel(m, 'af', team, 'summe', 'tore')
                else:
                    w = wert_im_spiel(m, 'af', team, 'eigen' if t['seite'] == p['seite'] else 'zugelassen', 'tore')
                if trifft(t, w, t['linie']):
                    passend.append(e)
            if len(passend) >= 3:
                sr = sum(1 for e in passend if e['t']) * 100 // len(passend)
                if sr < konf['min_sr'] or (p['linie'] == 1.5 and sr < 90):
                    raus.append((p['id'], f"R12 Tor-Kopplung: {p['text']} hält in den {len(passend)} Spielen mit „{t['text']}“ nur {sr} %"))
    return raus


def baue_zettel(topf, kand, konf, einst, ausgeschlossen=(), gesperrt=()):
    """Der ganze Schritt 4: waehlen, Tor-Kopplung pruefen, bis zur Quoten-Untergrenze eskalieren."""
    gesperrt, protokoll = set(gesperrt), []
    lo, hi = konf['quote_min'], konf['quote_max']
    for _ in range(12):
        pool = [k for k in kand if k['ok'] and k['gruppe'] not in ausgeschlossen and k['id'] not in gesperrt]
        legs = waehle(pool, konf)
        schritte = []
        while True:
            q, ohne = gesamtquote(legs)
            if q >= lo * (1 + einst.get('quoten_puffer', 0)):
                break
            moeglich = stufen(legs, kand, gesperrt)
            if not moeglich:
                break
            alt, neu = moeglich[0]
            legs = [neu if l is alt else l for l in legs]
            schritte.append(f"{alt['text']} → {neu['text']} ({neu['sr']} %)")
        # zweite Stufe der Eskalation: das Leg mit der kleinsten Quote gegen den besten geprueften, noch
        # ungenutzten Markt mit hoeherer Quote tauschen - nie gegen Ungeprueftes
        for _ in range(200):
            q, ohne = gesamtquote(legs)
            if q >= lo * (1 + einst.get('quoten_puffer', 0)):
                break
            tausch = _tausch(legs, pool, konf)
            if not tausch:
                break
            alt, neu = tausch
            legs = [neu if l is alt else l for l in legs]
            schritte.append(f"{alt['text']} ⇄ {neu['text']} ({neu['sr']} %)")
        verstoesse = tor_kopplung(topf, legs, konf)
        if not verstoesse:
            break
        for kid, grund in verstoesse:
            gesperrt.add(kid)
            protokoll.append(grund)
    q, ohne = gesamtquote(legs)
    probleme = []
    if len(legs) < konf['legs']:
        probleme.append(f"Nur {len(legs)} von {konf['legs']} Legs bestehen alle Filter – der Zettel wird nicht mit Ungeprüftem aufgefüllt.")
    props = sum(1 for l in legs if l['ist_prop'])
    if props < konf['props_min']:
        probleme.append(f"Nur {props} Spieler-Props bestehen alle Filter (verlangt: mindestens {konf['props_min']}).")
    if q < lo:
        probleme.append(f"Quoten-Untergrenze {lo} mit geprüften Linien nicht erreicht (Richtwert {q}).")
    return {'legs': legs, 'quote': q, 'ohne_quote': ohne, 'schritte': schritte, 'kopplung': protokoll, 'probleme': probleme,
            'ueber_spanne': q > hi, 'leiter': [f"{a['text']} → {n['text']} ({n['sr']} %" + (f", Quote {n['quote']}" if n.get('quote') else '') + ')'
                                               for a, n in stufen(legs, kand, gesperrt)[:6]]}


def confidence(zettel, L, topf, einst):
    """Matrix Confidence Rating (0-100) - eine offene Rechnung, keine Gewinnwahrscheinlichkeit.
    60 Trefferquoten + 10 Schiedsrichter + 10 Umfeld + 20 Struktur (H2H, Sicherheitsabstand), minus Abzuege."""
    legs = zettel['legs']
    if not legs:
        return 0, ['kein Zettel']
    zeilen = []
    sr = sum(l['sr'] for l in legs) / len(legs)
    a = 60 * sr / 100
    zeilen.append(f"Trefferquoten: Schnitt {sr:.0f} % → {a:.1f} von 60")
    betroffen = [l for l in legs if l.get('stat') in ('karten', 'fouls', 'gefoult')]
    if not betroffen:
        b = 10.0
        zeilen.append('Schiedsrichter: kein Karten- oder Foul-Leg → 10 von 10')
    elif not L['schiri']:
        b = 0.0
        zeilen.append('Schiedsrichter: nicht angesetzt, aber Karten-/Foul-Legs im Zettel → 0 von 10')
    else:
        werte = []
        for l in betroffen:
            teil = next((t for t in l['teile'] if 'Schiedsrichter' in t['name']), None)
            werte.append(teil['treffer'] / teil['n'] if teil else 0.7)
        b = 10 * sum(werte) / len(werte)
        zeilen.append(f"Schiedsrichter {L['schiri']['name']}: {L['schiri']['karten_pro_spiel']} Karten je Spiel → {b:.1f} von 10")
    c = 0.0
    for s in ('heim', 'gast'):
        r = L['ruhetage'].get(s)
        c += 3 if r is not None and r >= 3.5 else 1.5 if r is not None and r >= 2.5 else 0
    zeilen.append(f"Umfeld: Ruhetage {L['ruhetage'].get('heim')} / {L['ruhetage'].get('gast')} → {c:.1f} von 6; Wetter fehlt → 0 von 4")
    h = 10 * sum((l['h2h']['treffer'] / l['h2h']['n']) if l['h2h']['n'] else 0.5 for l in legs) / len(legs)
    m = 10 * sum(l['marge'] for l in legs) / len(legs) / 100
    zeilen.append(f"Struktur: direkter Vergleich → {h:.1f} von 10; Sicherheitsabstand (Trefferquote eine Stufe höher) → {m:.1f} von 10")
    abzug = 0
    nb = sum(1 for l in legs if l['beleg'] == 'B')
    nc = sum(1 for l in legs if l['beleg'] == 'C')
    if nb or nc:
        abzug += 2 * nb + 5 * nc
        zeilen.append(f"Abzug Beleg: {nb} Leg(s) mit nur einer Quelle und Summenprobe, {nc} ohne Gegenprobe → −{2 * nb + 5 * nc}")
    if L['blowout']:
        abzug += 5
        zeilen.append('Abzug Kantersieg-Gefahr → −5')
    if L['dead']:
        abzug += 10
        zeilen.append('Abzug Dead Rubber → −10')
    return max(0, min(100, round(a + b + c + h + m - abzug))), zeilen
