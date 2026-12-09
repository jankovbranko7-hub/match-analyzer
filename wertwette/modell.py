#!/usr/bin/env python3
"""Rechenkern von "Wertwette": Stand jedes Teams VOR einem Spiel und daraus Wahrscheinlichkeiten.

Ein einziger Weg fuer Rueckrechnung und fuer kommende Spiele: verlauf() geht eine Saison in der Reihenfolge
des Anstosses durch und gibt zu jedem Spiel den Stand zurueck, wie er VOR dem Anpfiff war. Erst danach wird
das Spiel selbst eingerechnet. Ein Spiel sieht also nie sein eigenes Ergebnis und nie ein spaeteres.

Das Modell ist bewusst einfach (Poisson, je Team Angriffs- und Abwehrstaerke aus Toren und xG, zum
Ligaschnitt hin gedaempft). Seine Stellgroessen stehen in STELL und wurden nur auf den Entwicklungs-Saisons
gewaehlt (siehe backtest.py).
"""
import math
from collections import defaultdict

STELL = {
    'xg_anteil': 0.4,     # Gewicht der xG gegenueber den Toren in der Staerke (0 = nur Tore, 1 = nur xG)
    'daempfung': 10.0,    # so viele "Durchschnittsspiele" werden jedem Team beigemischt
    'vorsaison': 1.0,     # Anteil der Daempfung, der statt zum Ligaschnitt zur Staerke der Vorsaison zieht
    'liga_vorlauf': 30,   # so viele Spiele mit Vorgabe-Schnitt stuetzen den Ligaschnitt am Saisonanfang
    'max_tore': 10,
}
VORGABE_HEIM, VORGABE_GAST, VORGABE_HZ1 = 1.50, 1.20, 0.44
SPERRE = 2 * 3600     # so lange nach seinem Anstoss gilt ein Spiel noch nicht als bekannt (es laeuft noch)
MAERKTE = {  # Markt -> (Name, Quotenfeld)
    '1': ('Heimsieg', 'odds_ft_1'), 'X': ('Remis', 'odds_ft_x'), '2': ('Auswärtssieg', 'odds_ft_2'),
    'O15': ('Over 1.5', 'odds_ft_over15'), 'U15': ('Under 1.5', 'odds_ft_under15'),
    'O25': ('Over 2.5', 'odds_ft_over25'), 'U25': ('Under 2.5', 'odds_ft_under25'),
    'O35': ('Over 3.5', 'odds_ft_over35'), 'U35': ('Under 3.5', 'odds_ft_under35'),
    'BJ': ('BTTS Ja', 'odds_btts_yes'), 'BN': ('BTTS Nein', 'odds_btts_no'),
    'H1O05': ('1. Halbzeit Over 0.5', 'odds_1st_half_over05'), 'H1U05': ('1. Halbzeit Under 0.5', 'odds_1st_half_under05'),
}
GEGEN = {'O15': 'U15', 'U15': 'O15', 'O25': 'U25', 'U25': 'O25', 'O35': 'U35', 'U35': 'O35', 'BJ': 'BN', 'BN': 'BJ',
         'H1O05': 'H1U05', 'H1U05': 'H1O05'}


def gespielt(m):
    return m.get('status') == 'complete' and m.get('homeGoalCount') is not None and m.get('awayGoalCount') is not None


def quote(m, markt):
    q = m.get(MAERKTE[markt][1])
    return q if isinstance(q, (int, float)) and q > 1.0 else None


def getroffen(m, markt):
    """True/False, ob der Markt im beendeten Spiel aufging; None, wenn es sich nicht sagen laesst."""
    if not gespielt(m):
        return None
    h, a = m['homeGoalCount'], m['awayGoalCount']
    t = h + a
    if markt in ('H1O05', 'H1U05'):
        if m.get('ht_goals_team_a') is None or m.get('ht_goals_team_b') is None:
            return None
        hz = m['ht_goals_team_a'] + m['ht_goals_team_b']
        return hz > 0 if markt == 'H1O05' else hz == 0
    return {'1': h > a, 'X': h == a, '2': h < a, 'O15': t > 1, 'U15': t < 2, 'O25': t > 2, 'U25': t < 3,
            'O35': t > 3, 'U35': t < 4, 'BJ': h > 0 and a > 0, 'BN': h == 0 or a == 0}[markt]


def markt_wk(m, markt):
    """Wahrscheinlichkeit, die in den Quoten steckt (Marge anteilig herausgerechnet). None ohne Quoten."""
    if markt in ('1', 'X', '2'):
        qs = [quote(m, k) for k in ('1', 'X', '2')]
        if None in qs:
            return None
        return (1 / quote(m, markt)) / sum(1 / q for q in qs)
    q, g = quote(m, markt), quote(m, GEGEN[markt])
    if q is None or g is None:
        return None
    return (1 / q) / (1 / q + 1 / g)


# ---------- Stand eines Teams ----------

class Team:
    """Alle bisherigen Saisonspiele eines Teams, aeltestes zuerst."""

    def __init__(self, tid, name):
        self.id, self.name, self.spiele = tid, name, []

    def dazu(self, e):
        self.spiele.append(e)

    def auswahl(self, ort=None, letzte=None):
        s = self.spiele if ort is None else [e for e in self.spiele if e['ort'] == ort]
        return s[-letzte:] if letzte else s

    def schnitt(self, feld, ort=None, letzte=None):
        w = [e[feld] for e in self.auswahl(ort, letzte) if e.get(feld) is not None]
        return sum(w) / len(w) if w else None

    def anteil(self, test, ort=None, letzte=None, nur=None):
        """(Anteil, Zahl der Spiele) der Spiele, in denen test(e) zutrifft. nur: zaehlt nur Spiele, fuer die nur(e) gilt."""
        s = [e for e in self.auswahl(ort, letzte) if nur is None or nur(e)]
        return (sum(1 for e in s if test(e)) / len(s), len(s)) if s else (None, 0)

    def n(self, ort=None):
        return len(self.auswahl(ort))


def _eintrag(m, heim):
    a, b = ('a', 'b') if heim else ('b', 'a')
    tf, tg = (m['homeGoalCount'], m['awayGoalCount']) if heim else (m['awayGoalCount'], m['homeGoalCount'])
    xf, xg = m.get(f'team_{a}_xg'), m.get(f'team_{b}_xg')
    hat_xg = bool(xf and xf > 0 and xg and xg > 0)
    hzf, hzg = m.get(f'ht_goals_team_{a}'), m.get(f'ht_goals_team_{b}')
    minuten = m.get('goal_timings_recorded') == 1
    mf = [x for x in (m['homeGoals'] if heim else m['awayGoals']) if x is not None]
    mg = [x for x in (m['awayGoals'] if heim else m['homeGoals']) if x is not None]
    return {
        'id': m['id'], 'zeit': m['date_unix'], 'ort': 'H' if heim else 'A', 'gegner': m['awayID'] if heim else m['homeID'],
        'tf': tf, 'tg': tg, 'punkte': 3 if tf > tg else 1 if tf == tg else 0,
        'xf': xf if hat_xg else None, 'xg': xg if hat_xg else None,
        'hzf': hzf, 'hzg': hzg, 'mf': mf if minuten else None, 'mg': mg if minuten else None,
        'schuesse': _wert(m.get(f'team_{a}_shots')), 'aufstor': _wert(m.get(f'team_{a}_shotsOnTarget')),
        'besitz': _wert(m.get(f'team_{a}_possession'), ab=1), 'ecken': _wert(m.get(f'team_{a}_corners')),
    }


def _wert(x, ab=0):
    """Zahl der Quelle oder None. Die Quelle schreibt -1 fuer "fehlt"; eine echte 0 bleibt 0."""
    return x if isinstance(x, (int, float)) and x >= ab else None


class Liga:
    """Laufender Schnitt der Liga in dieser Saison (Heimtore, Gasttore, Anteil der 1. Halbzeit)."""

    def __init__(self):
        self.n = self.heim = self.gast = self.hz1 = self.hz_tore = self.remis = self.o25 = self.btts = 0

    def dazu(self, m):
        h, a = m['homeGoalCount'], m['awayGoalCount']
        self.n += 1
        self.heim += h
        self.gast += a
        self.remis += h == a
        self.o25 += h + a > 2
        self.btts += h > 0 and a > 0
        if m.get('ht_goals_team_a') is not None and m.get('ht_goals_team_b') is not None:
            self.hz1 += m['ht_goals_team_a'] + m['ht_goals_team_b']
            self.hz_tore += h + a      # Nenner nur aus Spielen mit bekanntem Halbzeitstand

    def schnitt(self):
        """(Heimtore je Spiel, Gasttore je Spiel, Anteil der Tore in der 1. Halbzeit), am Anfang gestuetzt."""
        v = STELL['liga_vorlauf']
        h = (self.heim + v * VORGABE_HEIM) / (self.n + v)
        a = (self.gast + v * VORGABE_GAST) / (self.n + v)
        hz = (self.hz1 + v * VORGABE_HZ1 * (VORGABE_HEIM + VORGABE_GAST)) / (self.hz_tore + v * (VORGABE_HEIM + VORGABE_GAST))
        return h, a, hz


def staerke(team, liga_heim, liga_gast, vor=None, stell=STELL):
    """(Angriff, Abwehr) relativ zum Ligaschnitt (1.0 = Schnitt; Abwehr > 1 = laesst mehr zu)."""
    w, k = stell['xg_anteil'], stell['daempfung']
    sa = sd = 0.0
    for e in team.spiele:
        f = w * e['xf'] + (1 - w) * e['tf'] if e['xf'] is not None else e['tf']
        g = w * e['xg'] + (1 - w) * e['tg'] if e['xg'] is not None else e['tg']
        eigen, fremd = (liga_heim, liga_gast) if e['ort'] == 'H' else (liga_gast, liga_heim)
        sa += f / eigen
        sd += g / fremd
    n = len(team.spiele)
    va, vd = vor if vor else (1.0, 1.0)
    za = stell['vorsaison'] * va + (1 - stell['vorsaison']) * 1.0
    zd = stell['vorsaison'] * vd + (1 - stell['vorsaison']) * 1.0
    return (sa + k * za) / (n + k), (sd + k * zd) / (n + k)


def tabelle(teams):
    """Platz je Team-ID nach Punkten, Tordifferenz, Toren (ohne Gruppen oder Punktabzuege)."""
    z = []
    for t in teams.values():
        if t.spiele:
            p = sum(e['punkte'] for e in t.spiele)
            z.append((-p, -(sum(e['tf'] - e['tg'] for e in t.spiele)), -sum(e['tf'] for e in t.spiele), t.id))
    return {tid: i + 1 for i, (_, _, _, tid) in enumerate(sorted(z))}


def verlauf(spiele, vorwissen=None, stell=STELL):
    """Geht eine Saison durch. Liefert je Spiel (m, stand): der Stand VOR dem Anpfiff.

    stand = {heim: Team, gast: Team, liga: Liga, platz: {id: Platz}, teams: Zahl der Teams,
             lh, la: erwartete Tore, hz1: Anteil der Tore in der 1. Halbzeit}
    Die Team-Objekte wachsen weiter - wer den Stand spaeter braucht, muss ihn sofort auswerten.
    vorwissen: {team_id: (Angriff, Abwehr)} aus der Vorsaison derselben Liga.
    """
    teams, liga = {}, Liga()
    reihe = sorted((m for m in spiele if m.get('date_unix')), key=lambda m: (m['date_unix'], m['id']))
    wartend = []    # beendete Spiele, die noch nicht eingerechnet sind

    def einrechnen(bis):
        while wartend and wartend[0]['date_unix'] <= bis:
            m = wartend.pop(0)
            teams[m['homeID']].dazu(_eintrag(m, True))
            teams[m['awayID']].dazu(_eintrag(m, False))
            liga.dazu(m)

    # Ein Spiel zaehlt erst, wenn sein Anstoss mindestens SPERRE zurueckliegt: Spiele mit gleichem Anstoss und
    # Spiele, die beim Anpfiff noch laufen, sehen einander nicht.
    i = 0
    while i < len(reihe):
        j = i
        while j < len(reihe) and reihe[j]['date_unix'] == reihe[i]['date_unix']:
            j += 1
        gruppe = reihe[i:j]
        einrechnen(gruppe[0]['date_unix'] - SPERRE)
        platz = tabelle(teams)
        lh0, la0, hz = liga.schnitt()
        for m in gruppe:
            for tid, name in ((m['homeID'], m['home_name']), (m['awayID'], m['away_name'])):
                if tid not in teams:
                    teams[tid] = Team(tid, name)
            h, g = teams[m['homeID']], teams[m['awayID']]
            vw = vorwissen or {}
            ah, dh = staerke(h, lh0, la0, vw.get(h.id), stell)
            ag, dg = staerke(g, lh0, la0, vw.get(g.id), stell)
            yield m, {'heim': h, 'gast': g, 'liga': liga, 'platz': platz, 'teams': len(platz),
                      'lh': lh0 * ah * dg, 'la': la0 * ag * dh, 'hz1': hz,
                      'liga_heim': lh0, 'liga_gast': la0}
        wartend += [m for m in gruppe if gespielt(m)]
        i = j
    einrechnen(float('inf'))
    verlauf.ende = (teams, liga)   # Endstand der zuletzt durchlaufenen Saison (fuer das Vorwissen)


def endstaerken(spiele, stell=STELL):
    """{team_id: (Angriff, Abwehr)} am Ende einer Saison - Vorwissen fuer die naechste."""
    for _ in verlauf(spiele, stell=stell):
        pass
    teams, liga = verlauf.ende
    lh, la, _ = liga.schnitt()
    return {t.id: staerke(t, lh, la, None, stell) for t in teams.values() if t.spiele}


# ---------- Wahrscheinlichkeiten ----------

def _poisson(lam, n):
    p = [math.exp(-lam)]
    for k in range(1, n + 1):
        p.append(p[-1] * lam / k)
    return p


def wahrscheinlichkeiten(lh, la, hz1=VORGABE_HZ1, stell=STELL):
    """Wahrscheinlichkeit je Markt aus den erwarteten Toren (unabhaengige Poisson-Verteilungen)."""
    n = stell['max_tore']
    ph, pa = _poisson(lh, n), _poisson(la, n)
    w = defaultdict(float)
    for i in range(n + 1):
        for j in range(n + 1):
            p = ph[i] * pa[j]
            w['1' if i > j else 'X' if i == j else '2'] += p
            t = i + j
            w['O15' if t > 1 else 'U15'] += p
            w['O25' if t > 2 else 'U25'] += p
            w['O35' if t > 3 else 'U35'] += p
            w['BJ' if i > 0 and j > 0 else 'BN'] += p
    gesamt = sum(w[k] for k in ('1', 'X', '2'))
    aus = {k: v / gesamt for k, v in w.items()}
    aus['H1U05'] = math.exp(-(lh + la) * hz1)
    aus['H1O05'] = 1 - aus['H1U05']
    return aus
