#!/usr/bin/env python3
"""Die pruefbaren Aussagen des Buchs als Bedingungen ("Buchregeln").

Jede Regel steht mit ihrer Stelle im Buch und mit der Zahl, die das Buch selbst nennt. Wo das Buch keine
Zahl nennt oder mehrdeutig ist, steht "Lesart" dabei - das ist dann meine Festlegung, nicht die des Buchs.
Eine Regel bekommt den Stand VOR dem Spiel (modell.verlauf) und sagt, auf welchen Markt sie setzen wuerde.
Ob sie etwas taugt, entscheidet allein backtest.py.
"""
MIN_SPIELE = 8     # so viele Saisonspiele braucht ein Team, bevor eine Saison-Quote zaehlt (Lesart)
EUROPA_TAGE = 4.5  # "kurz nach dem Europapokal": Donnerstagabend bis Montagabend (Lesart)
XG_LUECKE = 3.0    # so viele Tore "zu wenig" gegenueber den xG in den letzten 10 Spielen (Lesart)

REGELN = {
    'B1': ('#TOTP: Top-3-Team mit 2+ Toren in mind. 75 % der Spiele -> Sieg', 'Kap. 5, #TOTP, Prompt 1'),
    'B2': ('#TOTP: Top-3-Team gegen Team der unteren Tabellenhälfte -> Sieg', 'Kap. 5, #TOTP, Prompt 3; Kap. 6, Akku-Prompt 3'),
    'B3': ('Over 2.5 in mind. 70 % der letzten 10 Spiele beider Teams -> Over 2.5', 'Kap. 6, Akku-Prompt 1'),
    'B4': ('Beide Teams trafen in mind. 80 % ihrer letzten 10 Spiele -> BTTS Ja', 'Kap. 7, Serie A (Lesart: jedes Team für sich)'),
    'B5': ('Beide Teams trafen in jedem ihrer letzten 5 Spiele -> BTTS Ja', 'Kap. 5, BTTS, Prompt 3 (ohne „10+ Schüsse aufs Tor“, das kommt praktisch nie vor)'),
    'B6': ('Heimfavorit mit Quote unter 1.80 -> Heimsieg', 'Kap. 7, Ligue 1'),
    'B7': ('Remisquote zwischen 3.00 und 3.50 -> Remis', 'Kap. 5, Draws, Prompt 1'),
    'B7b': ('wie B7, dazu ausgeglichene Quoten und zwei torarme Teams -> Remis', 'Kap. 5, Draw Indicators (Lesart: Heim- und Gastquote höchstens 0.40 auseinander, beide Teams unter 2.5 Toren je Spiel)'),
    'B8': ('Tor in der 1. Halbzeit in mind. 70 % der Spiele beider Teams -> 1. Halbzeit Over 0.5', 'Kap. 7, Swiss Super League; Kap. 5, First-Half'),
    'B9': ('Under 2.5 in mind. 65 % der Spiele beider Teams -> Under 2.5', 'Kap. 5, Over/Under, Prompt 2 (Lesart: je Team statt je Liga)'),
    'B10': ('Team mit deutlich mehr xG als Toren (letzte 10: mind. 3 Tore „zu wenig“), Gegner nicht -> Sieg dieses Teams', 'Kap. 1, xG; Kap. 6, Value, Prompt 1 (Lesart: Schwelle 3 Tore; xG für alle 10 Spiele beider Teams vorhanden)'),
    'B11': ('Gegner eines Teams, das höchstens 4,5 Tage zuvor im Europapokal spielte -> Sieg des ausgeruhten Teams', 'Kap. 3, Prompt 3; Kap. 6; Kap. 7, Premier League (Lesart: 4,5 Tage)'),
    'B11b': ('Team, das höchstens 4,5 Tage zuvor im Europapokal spielte -> Sieg dieses Teams', 'Gegenprobe zu B11'),
    'B12': ('Favorit mit Quote über 2.00 -> Sieg des Favoriten', 'Kap. 6, Value, Prompt 3'),
}


def _o25(e):
    return e['tf'] + e['tg'] > 2


def _u25(e):
    return e['tf'] + e['tg'] < 3


def _hat_hz(e):
    return e['hzf'] is not None and e['hzg'] is not None


def _hz_tor(e):
    return e['hzf'] + e['hzg'] > 0


def xg_luecke(team):
    """xG minus Tore ueber die letzten 10 Spiele (in Toren). None, wenn es keine 10 Spiele mit xG sind."""
    s = team.auswahl(letzte=10)
    if len(s) < 10 or any(e['xf'] is None for e in s):
        return None
    return sum(e['xf'] for e in s) - sum(e['tf'] for e in s)


def feuern(m, st, europa=None):
    """Liste (Regel, Markt) der Buchregeln, die fuer dieses Spiel gelten. europa: {team_id: [Anstosszeiten]}."""
    import modell
    h, g, aus = st['heim'], st['gast'], []
    nh, ng = h.n(), g.n()
    ph, pg = st['platz'].get(h.id), st['platz'].get(g.id)
    q1, qx, q2 = (modell.quote(m, k) for k in ('1', 'X', '2'))
    genug = nh >= MIN_SPIELE and ng >= MIN_SPIELE

    if genug and ph and pg:
        for team, platz, markt in ((h, ph, '1'), (g, pg, '2')):
            if platz <= 3:
                if team.anteil(lambda e: e['tf'] >= 2)[0] >= 0.75:
                    aus.append(('B1', markt))
                gegner_platz = pg if team is h else ph
                if gegner_platz > st['teams'] / 2:
                    aus.append(('B2', markt))
    if nh >= 10 and ng >= 10:
        if h.anteil(_o25, letzte=10)[0] >= 0.7 and g.anteil(_o25, letzte=10)[0] >= 0.7:
            aus.append(('B3', 'O25'))
        if h.anteil(lambda e: e['tf'] > 0, letzte=10)[0] >= 0.8 and g.anteil(lambda e: e['tf'] > 0, letzte=10)[0] >= 0.8:
            aus.append(('B4', 'BJ'))
        rh, rg = xg_luecke(h), xg_luecke(g)
        if rh is not None and rg is not None:
            if rh >= XG_LUECKE > rg:
                aus.append(('B10', '1'))
            if rg >= XG_LUECKE > rh:
                aus.append(('B10', '2'))
    if nh >= 5 and ng >= 5:
        if h.anteil(lambda e: e['tf'] > 0, letzte=5)[0] == 1 and g.anteil(lambda e: e['tf'] > 0, letzte=5)[0] == 1:
            aus.append(('B5', 'BJ'))
    if q1 and q1 < 1.80:
        aus.append(('B6', '1'))
    if qx and 3.00 <= qx <= 3.50:
        aus.append(('B7', 'X'))
        if genug and q1 and q2 and abs(q1 - q2) <= 0.40 and h.schnitt('tf') + h.schnitt('tg') < 2.5 \
                and g.schnitt('tf') + g.schnitt('tg') < 2.5:
            aus.append(('B7b', 'X'))
    if genug:
        ah, ag = h.anteil(_hz_tor, nur=_hat_hz), g.anteil(_hz_tor, nur=_hat_hz)
        if ah[1] >= MIN_SPIELE and ag[1] >= MIN_SPIELE and ah[0] >= 0.7 and ag[0] >= 0.7:
            aus.append(('B8', 'H1O05'))
        if h.anteil(_u25)[0] >= 0.65 and g.anteil(_u25)[0] >= 0.65:
            aus.append(('B9', 'U25'))
    if europa is not None and m.get('date_unix'):
        def kurz_davor(tid):
            return any(0 < m['date_unix'] - z <= EUROPA_TAGE * 86400 for z in europa.get(tid, ()))
        eh, eg = kurz_davor(h.id), kurz_davor(g.id)
        if eg and not eh:
            aus += [('B11', '1'), ('B11b', '2')]
        if eh and not eg:
            aus += [('B11', '2'), ('B11b', '1')]
    if q1 and q2 and min(q1, q2) > 2.00:
        aus.append(('B12', '1' if q1 <= q2 else '2'))
    return aus
