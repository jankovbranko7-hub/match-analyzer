#!/usr/bin/env python3
"""Merkmale je Spiel, wie sie VOR dem Anpfiff bekannt waren (Programm "Playbook").

durchlauf(spiele) geht alle Spiele in zeitlicher Reihenfolge durch und gibt je Spiel (spiel, merkmale)
zurueck. Die Merkmale entstehen aus dem Stand VOR dem Spiel. Ein Ergebnis geht erst 2,5 Stunden nach
dem Anstoss in den Stand ein (BEKANNT_NACH) - Spiele, die gleichzeitig oder kurz vorher angepfiffen
wurden, sehen einander also nicht. Dass nichts aus der Zukunft einfliesst, prueft playbook/pruefung.py
(Zukunftstest und Zweitrechnung).

Merkmale je Team ('h' Heim, 'a' Gast) - aus den letzten FENSTER Ligaspielen des Teams (heim und
auswaerts zusammen, ueber die Saisongrenze, nur nationale Ligen), None wenn weniger Spiele da sind
oder (bei den Halbzeit-Merkmalen) wenn in einem der 10 Spiele der Halbzeitstand nicht erfasst ist:
  fhg        Spiele mit Tor in der 1. Halbzeit (beide Teams zusammen)
  o05/o15    Spiele mit mindestens 1 / 2 Toren           btts       Spiele, in denen beide trafen
  tore/gegentore   eigene Tore / Gegentore pro Spiel     fh2        Spiele mit 2+ Toren in der 1. Halbzeit
  ht00       Spiele mit 0:0 zur Pause                    btts_sieg  Siege mit Gegentor
  h2_verloren  Spiele, deren 2. Halbzeit verloren ging   traf_h1    Spiele mit eigenem Tor in der 1. Halbzeit
  x1         Spiele: Remis zur Pause, am Ende gewonnen
  ballbesitz / ecken_diff  Schnitt aus den Spielen des Fensters, in denen der Wert erfasst ist (mind. 5)
weitere:
  n          Zahl der bisherigen Ligaspiele              ungeschlagen5, ppg5   letzte 5 Ligaspiele
  serie_s / serie_n   laufende Sieges- / Niederlagenserie
  letzte_diff  Tordifferenz des letzten Ligaspiels       heim10 / ausw10  Siege in den letzten 10 Heim- / Auswaertsspielen
  ruhe       Stunden seit dem letzten Spiel (Liga oder Europapokal; nationale Pokale kennt die Quelle nicht)
  europa     Stunden seit dem letzten Europapokalspiel
  platz, teams, gespielt, rest   Tabelle der Saison vor dem Spiel (aus den Spielen gerechnet; alle Teams der Saison
                                 in einer Tabelle, auch bei Gruppen), Restspiele bis zur Saisonlaenge (Naeherung)
sowie: h2h (Sieger der letzten direkten Duelle), schiri (Spiele, Gelbe und Elfmeter pro Spiel).
"""
from collections import defaultdict, deque

FENSTER = 10
BEKANNT_NACH = 9000     # Sekunden: ein Ergebnis gilt erst 2,5 Stunden nach dem Anstoss als bekannt


def minute(t):
    """'45+2' -> (45, 2), '67' -> (67, 0). Nachspielzeit zaehlt zur Minute, in der sie begann.
    Eine Minute ueber 90 in einem gewoehnlichen Ligaspiel (z. B. '93') ist Nachspielzeit und zaehlt als 90."""
    s = str(t).strip().replace("'", '')
    a, _, b = s.partition('+')
    try:
        a, b = int(a), int(b) if b else 0
    except ValueError:
        return None
    if a >= 4500 and a // 100 in (45, 90):      # die Quelle schreibt vereinzelt "9005" fuer 90+5
        a, b = a // 100, a % 100
    if a > 90:
        a, b = 90, b + a - 90
    return (a, b)


def torfolge(m):
    """Tore des Spiels in zeitlicher Reihenfolge: [((minute, nachspiel), 'h'|'a')] oder None, wenn nicht erfasst."""
    if m.get('goal_timings_recorded') != 1:
        return None
    aus = []
    for seite, feld in (('h', 'homeGoals'), ('a', 'awayGoals')):
        for t in m.get(feld) or []:
            mi = minute(t)
            if mi is None:
                return None
            aus.append((mi, seite))
    if len(aus) != m['homeGoalCount'] + m['awayGoalCount']:
        return None
    return sorted(aus)


def erfasst(v):
    return v is not None and v >= 0


def _team(H, heim, ausw):
    f = {'n': len(H)}
    L = H[-FENSTER:] if len(H) >= FENSTER else None
    if L:
        z = lambda bed: sum(1 for e in L if bed(e))
        f.update(
            o05=z(lambda e: e['tf'] + e['tg'] >= 1),
            o15=z(lambda e: e['tf'] + e['tg'] >= 2), btts=z(lambda e: e['tf'] >= 1 and e['tg'] >= 1),
            tore=sum(e['tf'] for e in L) / FENSTER, gegentore=sum(e['tg'] for e in L) / FENSTER,
            btts_sieg=z(lambda e: e['tf'] > e['tg'] >= 1))
        if all(e['hf'] is not None for e in L):     # Halbzeit-Merkmale nur, wenn in allen 10 Spielen erfasst
            f.update(
                fhg=z(lambda e: e['hf'] + e['hg'] >= 1), fh2=z(lambda e: e['hf'] + e['hg'] >= 2),
                ht00=z(lambda e: e['hf'] + e['hg'] == 0),
                h2_verloren=z(lambda e: e['tf'] - e['hf'] < e['tg'] - e['hg']),
                traf_h1=z(lambda e: e['hf'] >= 1), x1=z(lambda e: e['hf'] == e['hg'] and e['tf'] > e['tg']))
        bb = [e['bb'] for e in L if e['bb'] is not None]
        ed = [e['ed'] for e in L if e['ed'] is not None]
        f['ballbesitz'] = sum(bb) / len(bb) if len(bb) >= 5 else None
        f['ecken_diff'] = sum(ed) / len(ed) if len(ed) >= 5 else None
    if len(H) >= 5:
        L5 = H[-5:]
        f['ungeschlagen5'] = all(e['tf'] >= e['tg'] for e in L5)
        f['ppg5'] = sum(3 if e['tf'] > e['tg'] else 1 if e['tf'] == e['tg'] else 0 for e in L5) / 5
    s = n = 0
    for e in reversed(H):
        if e['tf'] > e['tg']:
            s += 1
        else:
            break
    for e in reversed(H):
        if e['tf'] < e['tg']:
            n += 1
        else:
            break
    f['serie_s'], f['serie_n'] = s, n
    f['letzte_diff'] = H[-1]['tf'] - H[-1]['tg'] if H else None
    f['heim10'] = sum(1 for e in heim[-10:] if e['tf'] > e['tg']) if len(heim) >= 10 else None
    f['ausw10'] = sum(1 for e in ausw[-10:] if e['tf'] > e['tg']) if len(ausw) >= 10 else None
    return f


def durchlauf(spiele):
    """spiele: zeitlich sortiert (daten.lade). Liefert (spiel, merkmale) fuer jedes Spiel nationaler Ligen."""
    hist, heim, ausw = defaultdict(list), defaultdict(list), defaultdict(list)
    letztes, letztes_eu = {}, {}
    tab = defaultdict(lambda: defaultdict(lambda: [0, 0, 0, 0]))     # Saison -> Team -> [Spiele, Punkte, Diff, Tore]
    plan = defaultdict(lambda: defaultdict(int))                     # Saison -> Team -> angesetzte Spiele
    h2h = defaultdict(list)
    schiri = defaultdict(lambda: [0, 0, 0, 0])                       # [Spiele mit Karten, Gelbe, Spiele mit Elfern, Elfer]
    for m in spiele:
        if m['wetten'] and m['status'] in ('complete', 'incomplete'):
            plan[m['competition_id']][m['homeID']] += 1
            plan[m['competition_id']][m['awayID']] += 1
    # Laenge der Saison = kleinste Zahl angesetzter Spiele eines Teams. So zaehlen Entscheidungsspiele, die
    # erst spaeter angesetzt wurden und nur manche Teams betreffen, nicht als "Restspiele" (Naeherung).
    laenge = {cid: min(p.values()) for cid, p in plan.items()}
    warte = deque()                                                  # beendete Spiele, deren Ergebnis noch nicht "bekannt" ist

    def eintragen(m):
        t, a, b = m['date_unix'], m['homeID'], m['awayID']
        letztes[a] = letztes[b] = t
        if not m['wetten']:
            letztes_eu[a] = letztes_eu[b] = t
            return
        th, ta = m['homeGoalCount'], m['awayGoalCount']
        hh, ha = m.get('ht_goals_team_a'), m.get('ht_goals_team_b')
        if not (erfasst(hh) and erfasst(ha)):
            hh = ha = None
        pa, pb = m.get('team_a_possession'), m.get('team_b_possession')
        ea, eb = m.get('team_a_corners'), m.get('team_b_corners')
        ecken = erfasst(ea) and erfasst(eb)
        for tid, tf, tg, hf, hg, bb, ed, liste in (
                (a, th, ta, hh, ha, pa, (ea - eb) if ecken else None, heim),
                (b, ta, th, ha, hh, pb, (eb - ea) if ecken else None, ausw)):
            e = {'tf': tf, 'tg': tg, 'hf': hf, 'hg': hg, 'bb': bb if erfasst(bb) and bb > 0 else None, 'ed': ed}
            hist[tid].append(e)
            liste[tid].append(e)
            T = tab[m['competition_id']][tid]
            T[0] += 1
            T[1] += 3 if tf > tg else 1 if tf == tg else 0
            T[2] += tf - tg
            T[3] += tf
        h2h[frozenset((a, b))].append(a if th > ta else b if ta > th else 0)
        rid = m.get('refereeID')
        if erfasst(rid) and rid:
            r = schiri[rid]
            if erfasst(m.get('team_a_yellow_cards')) and erfasst(m.get('team_b_yellow_cards')):
                r[0] += 1
                r[1] += m['team_a_yellow_cards'] + m['team_b_yellow_cards']
            if m.get('pens_recorded') == 1 and erfasst(m.get('team_a_penalties_won')):
                r[2] += 1
                r[3] += m['team_a_penalties_won'] + m['team_b_penalties_won']

    i, n = 0, len(spiele)
    while i < n:
        while warte and warte[0]['date_unix'] + BEKANNT_NACH <= spiele[i]['date_unix']:
            eintragen(warte.popleft())
        j = i
        while j < n and spiele[j]['date_unix'] == spiele[i]['date_unix']:
            j += 1
        gruppe = spiele[i:j]
        aus = []
        for m in gruppe:                      # erst alle Merkmale der gleichzeitigen Spiele ...
            if not m['wetten']:
                continue
            t, cid = m['date_unix'], m['competition_id']
            f = {}
            for seite, tid in (('h', m['homeID']), ('a', m['awayID'])):
                g = _team(hist[tid], heim[tid], ausw[tid])
                g['ruhe'] = (t - letztes[tid]) / 3600 if tid in letztes else None
                g['europa'] = (t - letztes_eu[tid]) / 3600 if tid in letztes_eu else None
                T = tab[cid]
                teams = set(plan[cid]) | set(T)
                eig = tuple(T[tid][1:]) if tid in T else (0, 0, 0)
                g['platz'] = 1 + sum(1 for x in teams if x != tid and (tuple(T[x][1:]) if x in T else (0, 0, 0)) > eig)
                g['teams'] = len(teams)
                g['gespielt'] = T[tid][0] if tid in T else 0
                g['rest'] = laenge.get(cid, 0) - g['gespielt']
                f[seite] = g
            f['h2h'] = list(h2h[frozenset((m['homeID'], m['awayID']))][-5:])
            r = schiri.get(m.get('refereeID')) if erfasst(m.get('refereeID')) and m.get('refereeID') else None
            f['schiri'] = {'n': r[0], 'gelb': r[1] / r[0] if r[0] else None,
                           'n_elfer': r[2], 'elfer': r[3] / r[2] if r[2] else None} if r else None
            aus.append((m, f))
        warte.extend(m for m in gruppe if m['status'] == 'complete')   # ... Ergebnisse erst spaeter eintragen
        yield from aus
        i = j
