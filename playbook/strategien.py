#!/usr/bin/env python3
"""Die 60 Strategien aus "The Ultimate Football Betting Playbook" als Katalog und als pruefbare Regeln.

KATALOG   je Strategie: was im PDF steht (konzept, bedingungen, beispiel, tipp - sinngemaess auf Deutsch,
          Zahlen wie im PDF) und wie dieses Programm sie umsetzt (art, umsetzung, offen).
REGELN    je Strategie eine Funktion. Sie bekommt
            v  nur, was vor dem Anpfiff bekannt ist: Teams, Liga, Spieltag, Quoten (Felder aus VORAB)
            f  Merkmale vor dem Anpfiff (merkmale.py)
            m  das ganze Spiel - nur bei art 'live'; dort wird der Ausloeser aus dem Spielverlauf nachgebaut
          und liefert die ausgeloesten Wetten als Liste (variante, markt).
MAERKTE   quote(markt, v) -> Quote aus den Daten oder None; ergebnis(markt, m) -> 'G' gewonnen, 'V' verloren,
          'P' Einsatz zurueck, None = aus den Daten nicht entscheidbar.

art:  'vor'   Regel steht vor dem Anpfiff fest, wird getestet und vom Scanner gemeldet
      'live'  Ausloeser liegt im Spiel; nur der Teil, der sich aus Torminuten und Halbzeitstand nachbauen
              laesst, wird getestet (ohne Live-Quote, also nur Trefferquote)
      'kombi' Kombiwette aus Wetten anderer Strategien (backtest.py baut sie nach)
      'nicht' mit diesen Daten nicht pruefbar; steht nur als Text im Katalog

FESTLEGUNGEN - Zahlen, die NICHT im PDF stehen, weil das PDF dort nur Worte benutzt. Sie wurden vor dem
ersten Test gesetzt und danach nicht veraendert:
"""
from merkmale import torfolge, erfasst

FAV = 1.50        # "starker / grosser / dominanter Favorit": Siegquote hoechstens 1,50
FORM = 2.0        # "gute Form": mindestens 2,0 Punkte pro Spiel in den letzten 5 Ligaspielen
STARK = 1.5       # "starker Angriff" / "gute Torbilanz": mind. 1,5 Tore pro Spiel (letzte 10); die Zahl nennt das PDF in Nr. 59
OFFEN = 1.5       # "anfaellige Abwehr": mind. 1,5 Gegentore pro Spiel (letzte 10)
HOCH = 3          # "hohe Niederlage": mit 3 oder mehr Toren Unterschied (Beispiel im PDF: 0:4)
AUSSEN = 3.00     # "Aussenseiter" ohne Zahl im PDF (Nr. 56): Siegquote mindestens 3,00
OFT_SIEG_GT = 4   # "gewinnt oft mit Gegentor": in mind. 4 der letzten 10 Spiele
OFT_H2 = 5        # "schwache zweite Halbzeiten": 2. Halbzeit in mind. 5 der letzten 10 Spiele verloren
OFT_H1 = 5        # "Schnellstarter" / "starke Angriffe in HZ1" / "defensive Teams": in mind. 5 der letzten 10 Spiele
OFT_X1 = 3        # "oft Remis zur Pause, Sieg am Ende": in mind. 3 der letzten 10 Spiele
SCHIRI_MIN = 10   # Schiedsrichter: mind. 10 erfasste Spiele vor dem Spiel
FRUEH = 6         # "erste 4-6 Wochen": Spieltag 1 bis 6
ENDE = 6          # "Saisonende": hoechstens 6 Restspiele
EUROPA_H = 120    # "Europapokal unter der Woche": Europapokalspiel in den letzten 5 Tagen (120 Stunden)
SCHNELL_20 = 25   # "schnelles 2:0": 2:0 bis zur 25. Minute

VORAB = """id homeID awayID home_name away_name date_unix competition_id game_week liga land jahr
odds_ft_1 odds_ft_x odds_ft_2 odds_ft_over05 odds_ft_over15 odds_ft_over25 odds_ft_over35 odds_ft_over45
odds_ft_under25 odds_ft_under35 odds_ft_under45 odds_btts_yes odds_btts_no odds_doublechance_1x
odds_doublechance_12 odds_doublechance_x2 odds_1st_half_over05 odds_1st_half_over15 odds_1st_half_under05
odds_2nd_half_over05 odds_2nd_half_over15 odds_win_to_nil_1 odds_win_to_nil_2""".split()


def vorab(m):
    return {k: m.get(k) for k in VORAB}


# ---------- Maerkte ----------

QUOTENFELD = {
    'H1O05': 'odds_1st_half_over05', 'H1O15': 'odds_1st_half_over15', 'H1U05': 'odds_1st_half_under05',
    'O05': 'odds_ft_over05', 'O15': 'odds_ft_over15', 'O25': 'odds_ft_over25', 'O35': 'odds_ft_over35',
    'O45': 'odds_ft_over45', 'U25': 'odds_ft_under25', 'U35': 'odds_ft_under35', 'U45': 'odds_ft_under45',
    'BTTS': 'odds_btts_yes', 'SIEG:h': 'odds_ft_1', 'SIEG:a': 'odds_ft_2', 'X': 'odds_ft_x',
    'DC:h': 'odds_doublechance_1x', 'DC:a': 'odds_doublechance_x2', 'DC12': 'odds_doublechance_12',
    'WTN:h': 'odds_win_to_nil_1', 'WTN:a': 'odds_win_to_nil_2',
}
MARKTNAME = {
    'H1O05': 'Over 0.5 Tore 1. HZ', 'H1O15': 'Over 1.5 Tore 1. HZ', 'H1U05': 'Under 0.5 Tore 1. HZ',
    'O05': 'Over 0.5', 'O15': 'Over 1.5', 'O25': 'Over 2.5', 'O35': 'Over 3.5', 'O45': 'Over 4.5',
    'U25': 'Under 2.5', 'U35': 'Under 3.5', 'U45': 'Under 4.5', 'BTTS': 'BTTS Ja', 'SIEG': 'Sieg', 'X': 'Remis',
    'DC': 'Doppelte Chance (Sieg oder Remis)', 'DC12': 'Doppelte Chance 12 (kein Remis)', 'WTN': 'Sieg zu null',
    'BTTSSIEG': 'Sieg & BTTS', 'TEAMO15': 'Team Over 1.5 Tore', 'TEAMO25': 'Team Over 2.5 Tore',
    'TRIFFT_H1': 'Team trifft in der 1. HZ', 'AH+1': 'Asian Handicap +1.0', 'AH+1.5': 'Asian Handicap +1.5',
    'AH+2': 'Asian Handicap +2.0', 'HTFT_FLIP': 'HT/FT: Team führt zur Pause, Gegner gewinnt',
    'HTFT_X1': 'HT/FT: Remis zur Pause, Team gewinnt', 'ECKEN_AH-2.5': 'Ecken-Handicap −2.5',
    'ECKEN_AH-3.5': 'Ecken-Handicap −3.5', 'H1ECKEN_O45': 'Over 4.5 Ecken 1. HZ', 'KARTEN_O45': 'Over 4.5 Karten',
    'KARTEN_O55': 'Over 5.5 Karten', 'MEHRKARTEN': 'Team bekommt die meisten Karten', 'ELFER': 'Elfmeter ja',
    'O25BTTS': 'Over 2.5 & BTTS', 'TOR_NACH_70': 'noch ein Tor nach der 70. Minute',
    'H2O05': 'Over 0.5 Tore 2. HZ', 'H2O15': 'Over 1.5 Tore 2. HZ',
    'NAECHSTES_TOR_H2': 'Team erzielt das nächste Tor (nach der Pause)',
}


def marktname(markt, v=None):
    art, _, seite = markt.partition(':')
    name = MARKTNAME[art]
    if seite and v:
        return f"{name} – {v['home_name'] if seite == 'h' else v['away_name']}"
    return name + ({'h': ' – Heim', 'a': ' – Gast'}.get(seite, ''))


def gut(q):
    return q is not None and q > 1


def quote(markt, v):
    q = v.get(QUOTENFELD.get(markt, ''))
    return q if gut(q) else None


def ergebnis(markt, m):
    """'G' / 'V' / 'P' oder None. Nur fuer beendete Spiele."""
    if m.get('status') != 'complete' or m.get('verlaengerung'):
        return None                       # Spiele mit Verlaengerung werden nicht gewertet (daten.bereinige)
    art, _, s = markt.partition(':')
    th, ta = m['homeGoalCount'], m['awayGoalCount']
    hh, ha = m.get('ht_goals_team_a'), m.get('ht_goals_team_b')
    ht = erfasst(hh) and erfasst(ha)
    eig, geg = (th, ta) if s == 'h' else (ta, th)
    j = lambda b: 'G' if b else 'V'
    if art in ('O05', 'O15', 'O25', 'O35', 'O45'):
        return j(th + ta > int(art[1]) + 0.5)
    if art in ('U25', 'U35', 'U45'):
        return j(th + ta < int(art[1]) + 0.5)
    if art == 'BTTS':
        return j(th >= 1 and ta >= 1)
    if art == 'SIEG':
        return j(eig > geg)
    if art == 'X':
        return j(th == ta)
    if art == 'DC':
        return j(eig >= geg)
    if art == 'DC12':
        return j(th != ta)
    if art == 'WTN':
        return j(eig > geg and geg == 0)
    if art == 'BTTSSIEG':
        return j(eig > geg and geg >= 1)
    if art == 'TEAMO15':
        return j(eig >= 2)
    if art == 'TEAMO25':
        return j(eig >= 3)
    if art == 'O25BTTS':
        return j(th + ta >= 3 and th >= 1 and ta >= 1)
    if art == 'AH+1.5':
        return j(eig - geg >= -1)
    if art in ('AH+1', 'AH+2'):
        grenze = -int(art[3])
        return 'G' if eig - geg > grenze else 'P' if eig - geg == grenze else 'V'
    if art in ('H1O05', 'H1O15', 'H1U05', 'TRIFFT_H1', 'HTFT_FLIP', 'HTFT_X1', 'H2O05', 'H2O15'):
        if not ht:
            return None
        eh, gh = (hh, ha) if s == 'h' else (ha, hh)
        if art == 'H1O05':
            return j(hh + ha >= 1)
        if art == 'H1O15':
            return j(hh + ha >= 2)
        if art == 'H1U05':
            return j(hh + ha == 0)
        if art == 'TRIFFT_H1':
            return j(eh >= 1)
        if art == 'HTFT_FLIP':
            return j(eh > gh and eig < geg)
        if art == 'HTFT_X1':
            return j(eh == gh and eig > geg)
        zweite = th + ta - hh - ha
        return j(zweite >= (1 if art == 'H2O05' else 2))
    if art in ('ECKEN_AH-2.5', 'ECKEN_AH-3.5'):
        a, b = m.get('team_a_corners'), m.get('team_b_corners')
        if not (erfasst(a) and erfasst(b)):
            return None
        d = (a - b) if s == 'h' else (b - a)
        return j(d > float(art[9:]))
    if art == 'H1ECKEN_O45':
        a, b = m.get('team_a_fh_corners'), m.get('team_b_fh_corners')
        if not (erfasst(a) and erfasst(b)) or m.get('corner_timings_recorded') not in (1, 2):
            return None
        return j(a + b >= 5)
    if art in ('KARTEN_O45', 'KARTEN_O55', 'MEHRKARTEN'):
        a, b = m.get('team_a_cards_num'), m.get('team_b_cards_num')
        if not (erfasst(a) and erfasst(b)):
            return None
        if art == 'MEHRKARTEN':
            return j((a > b) if s == 'h' else (b > a))
        return j(a + b >= (5 if art == 'KARTEN_O45' else 6))
    if art == 'ELFER':
        a, b = m.get('team_a_penalties_won'), m.get('team_b_penalties_won')
        if m.get('pens_recorded') != 1 or not (erfasst(a) and erfasst(b)):
            return None
        return j(a + b >= 1)
    if art in ('TOR_NACH_70', 'NAECHSTES_TOR_H2'):
        folge = torfolge(m)
        if folge is None:
            return None
        if art == 'TOR_NACH_70':
            return j(any(mi[0] > 70 for mi, _ in folge))
        if not ht:
            return None
        if sum(1 for mi, _ in folge if mi[0] <= 45) != hh + ha:
            return None                   # Torminuten und Halbzeitstand passen nicht zusammen
        nach = folge[hh + ha:]            # Tore nach der Pause in zeitlicher Reihenfolge
        if len(nach) >= 2 and nach[0][0] == nach[1][0] and nach[0][1] != nach[1][1]:
            return None                   # beide Teams in derselben Minute: Reihenfolge nicht erkennbar
        return j(bool(nach) and nach[0][1] == s)
    raise ValueError(markt)


# ---------- Hilfen fuer die Regeln ----------

def favorit(v):
    """(Seite des Favoriten, seine Quote, Seite des Aussenseiters, dessen Quote) oder None."""
    a, b = v.get('odds_ft_1'), v.get('odds_ft_2')
    if not (gut(a) and gut(b)) or a == b:
        return None
    return ('h', a, 'a', b) if a < b else ('a', b, 'h', a)


def heimfavorit(v):
    fv = favorit(v)
    return bool(fv) and fv[0] == 'h' and fv[1] <= FAV


def beide(f, feld, mind):
    return all(f[s].get(feld) is not None and f[s][feld] >= mind for s in 'ha')


def stand(folge, bis):
    """Spielstand nach der Minute `bis` (Nachspielzeit der 1. HZ zaehlt als 45.)."""
    h = sum(1 for mi, s in folge if mi[0] <= bis and s == 'h')
    a = sum(1 for mi, s in folge if mi[0] <= bis and s == 'a')
    return h, a


def pause00(m):
    return erfasst(m.get('ht_goals_team_a')) and m['ht_goals_team_a'] == 0 and m.get('ht_goals_team_b') == 0


def ist(v, *anfang):
    return v['liga'].startswith(anfang)


# ---------- Regeln ----------

def r1(v, f, m):
    q = quote('H1O05', v)
    return [('', 'H1O05')] if q and q < 1.35 and beide(f, 'fhg', 8) else []


def r2(v, f, m):
    fv, folge = favorit(v), torfolge(m)
    if not fv or folge is None:
        return []
    h, a = stand(folge, 70)
    fav, aus = (h, a) if fv[0] == 'h' else (a, h)
    return [('', 'TOR_NACH_70')] if h + a <= 1 and fav <= aus else []


def r3(v, f, m):
    q = quote('O15', v)
    return [('', 'O15')] if q and q < 1.30 and beide(f, 'o15', 9) else []


def r4(v, f, m):
    q, fv = quote('BTTS', v), favorit(v)
    if not (q and 1.60 <= q <= 1.85) or (fv and fv[1] <= FAV):
        return []
    aus = [('nur Quote', 'BTTS')]
    if beide(f, 'tore', STARK) and beide(f, 'gegentore', OFFEN):
        aus.append(('mit Angriff und Abwehr', 'BTTS'))
    return aus


def r5(v, f, m):
    return [('', 'BTTSSIEG:h')] if heimfavorit(v) and (f['h'].get('btts_sieg') or 0) >= OFT_SIEG_GT else []


def r7(v, f, m):
    fv = favorit(v)
    return [('', 'H2O05')] if fv and fv[0] == 'h' and pause00(m) else []


def r9(v, f, m):
    h = f['h']
    if heimfavorit(v) and (h.get('ppg5') or 0) >= FORM and (h.get('tore') or 0) >= STARK:
        return [('', 'TEAMO15:h'), ('', 'TEAMO25:h')]
    return []


def r10(v, f, m):
    fv = favorit(v)
    if fv and fv[1] <= FAV and (f[fv[2]].get('traf_h1') or 0) >= OFT_H1:
        return [('Außenseiter zu Hause' if fv[2] == 'h' else 'Außenseiter auswärts', 'TRIFFT_H1:' + fv[2])]
    return []


def r11(v, f, m):
    q = quote('X', v)
    return [('', 'X')] if q and 2.80 <= q <= 3.50 else []


def r12(v, f, m):
    fv, folge = favorit(v), torfolge(m)
    if not fv or folge is None:
        return []
    h, a = stand(folge, 60)
    fav, aus = (h, a) if fv[0] == 'h' else (a, h)
    if fav >= aus:
        return []
    return [('jeder Favorit', 'SIEG:' + fv[0])] + ([('starker Favorit', 'SIEG:' + fv[0])] if fv[1] <= FAV else [])


def r13(v, f, m):
    fv = favorit(v)
    return [('', 'AH+1.5:' + fv[2]), ('', 'AH+2:' + fv[2])] if fv and fv[1] <= FAV else []


def r14(v, f, m):
    return [('', 'HTFT_FLIP:' + s) for s in 'ha' if (f[s].get('h2_verloren') or 0) >= OFT_H2]


def r15(v, f, m):
    return [('', 'SIEG:h')] if (f['h'].get('heim10') or 0) >= 7 else []


def r16(v, f, m):
    w = f['a'].get('ausw10')
    return [('', 'DC:h'), ('', 'TEAMO15:h')] if w is not None and w <= 2 else []


def r17(v, f, m):
    fv = favorit(v)
    if fv and f[fv[0]].get('letzte_diff') is not None and f[fv[0]]['letzte_diff'] <= -HOCH:
        return [('', 'SIEG:' + fv[0])]
    return []


def r18(v, f, m):
    fv = favorit(v)
    if not fv:
        return []
    q = quote('DC:' + fv[2], v)
    return [('', 'DC:' + fv[2])] if q and 1.25 <= q <= 1.70 else []


def r19(v, f, m):
    fv, q = favorit(v), quote('O25', v)
    return [('', 'DC12')] if fv and fv[1] <= FAV and q and q < 1.60 else []


def r22(v, f, m):
    a, b = m.get('team_a_fh_corners'), m.get('team_b_fh_corners')
    if erfasst(a) and erfasst(b) and m.get('corner_timings_recorded') in (1, 2) and a + b >= 7:
        return [('', 'H2O05')]
    return []


def frueh_tor(m):
    folge = torfolge(m)
    return bool(folge) and folge[0][0][0] <= 10


def r25(v, f, m):
    return [('', 'U35'), ('', 'U45')] if frueh_tor(m) else []


def r26(v, f, m):
    folge = torfolge(m)
    if folge and len(folge) >= 2 and folge[1][0][0] <= SCHNELL_20 and folge[0][1] == folge[1][1]:
        return [('', 'U45')]
    return []


def r30(v, f, m):
    fv = favorit(v)
    return [('', 'H2O15')] if fv and fv[0] == 'h' and pause00(m) else []


def r31(v, f, m):
    return [('', 'H1ECKEN_O45')] if heimfavorit(v) and (f['h'].get('ballbesitz') or 0) >= 65 else []


def r33(v, f, m):
    if heimfavorit(v) and (f['h'].get('ecken_diff') or 0) >= 3.5:
        return [('', 'ECKEN_AH-2.5:h'), ('', 'ECKEN_AH-3.5:h')]
    return []


def r35(v, f, m):
    r = f.get('schiri')
    if r and r['n'] >= SCHIRI_MIN and r['gelb'] >= 5.5:
        return [('', 'KARTEN_O45'), ('', 'KARTEN_O55')]
    return []


def r36(v, f, m):
    return [('', 'MEHRKARTEN:a')] if heimfavorit(v) else []


def r39(v, f, m):
    a, b = m.get('team_a_cards_0_10_min'), m.get('team_b_cards_0_10_min')
    if m.get('card_timings_recorded') == 1 and erfasst(a) and erfasst(b) and a + b >= 1:
        return [('', 'KARTEN_O45'), ('', 'KARTEN_O55')]
    return []


def r41(v, f, m):
    q = quote('O15', v)
    return [('', 'O15')] if q and 1.20 <= q <= 1.35 and beide(f, 'o15', 9) else []


def r42(v, f, m):
    q = quote('BTTS', v)
    return [('', 'BTTS')] if q and 1.60 <= q <= 1.90 and beide(f, 'btts', 7) else []


def r43(v, f, m):
    q = quote('X', v)
    return [('', 'X')] if q and 3.00 <= q <= 3.40 else []


def r44(v, f, m):
    fv = favorit(v)
    if fv and fv[3] >= 5.00 and f[fv[2]].get('ungeschlagen5'):
        return [('', 'DC:' + fv[2]), ('', 'AH+1:' + fv[2])]
    return []


def r45(v, f, m):
    if v['liga'] == 'Netherlands Eredivisie':
        return [('Eredivisie', 'O25')]
    if v['liga'] == 'France Ligue 1':
        return [('Ligue 1', 'U25')]
    if v['liga'] == 'Brazil Serie A':
        return [('Brasilien Serie A', 'KARTEN_O45'), ('Brasilien Serie A', 'KARTEN_O55')]
    return []


def r46(v, f, m):
    aus = []
    rh, ra = f['h'].get('ruhe'), f['a'].get('ruhe')
    if rh is not None and ra is not None:
        if rh < 72 <= ra:
            aus.append(('unter 3 Tage Pause', 'SIEG:a'))
        if ra < 72 <= rh:
            aus.append(('unter 3 Tage Pause', 'SIEG:h'))
    eh, ea = f['h'].get('europa'), f['a'].get('europa')
    if ea is not None and ea <= EUROPA_H and not (eh is not None and eh <= EUROPA_H):
        aus.append(('Europapokal, dann auswärts', 'SIEG:h'))
    return aus


def r47(v, f, m):
    aus = []
    sh, sa = f['h']['serie_s'] >= 4, f['a']['serie_s'] >= 4
    if sh != sa:
        aus.append(('4+ Siege in Serie', 'SIEG:' + ('h' if sh else 'a')))
    nh, na = f['h']['serie_n'] >= 4, f['a']['serie_n'] >= 4
    if nh != na:
        aus.append(('gegen 4+ Niederlagen in Serie', 'SIEG:' + ('a' if nh else 'h')))
    return aus


def r48(v, f, m):
    d = f['h2h']
    if len(d) < 5:
        return []
    for s, tid in (('h', v['homeID']), ('a', v['awayID'])):
        if sum(1 for x in d if x == tid) >= 4:
            return [('', 'SIEG:' + s)]
    return []


def r49(v, f, m):
    fv = favorit(v)
    if fv and fv[1] <= FAV and 1 <= (v.get('game_week') or 0) <= FRUEH:
        return [('Favorit auf Sieg (zum Vergleich)', 'SIEG:' + fv[0]), ('Over 1.5 statt Sieg', 'O15')]
    return []


def r50(v, f, m):
    aus = []
    for s, g in (('h', 'a'), ('a', 'h')):
        t, o = f[s], f[g]
        n = t['teams']
        kaempft = 0 < t['rest'] <= ENDE and t['gespielt'] >= 10 and (t['platz'] <= 4 or t['platz'] > n - 5)
        mitte = o['gespielt'] >= 10 and 7 <= o['platz'] <= n - 5
        if kaempft and mitte:
            aus.append(('', 'SIEG:' + s))
    return aus


def r51(v, f, m):
    return [('', 'HTFT_X1:h')] if heimfavorit(v) and (f['h'].get('x1') or 0) >= OFT_X1 else []


def r52(v, f, m):
    return [('', 'O05')] if quote('O05', v) and beide(f, 'o05', 9) else []


def r53(v, f, m):
    fv = favorit(v)
    if not fv or fv[1] > FAV or not erfasst(m.get('ht_goals_team_a')):
        return []
    tore_fav = m['ht_goals_team_a'] if fv[0] == 'h' else m['ht_goals_team_b']
    return [('', 'NAECHSTES_TOR_H2:' + fv[0])] if tore_fav == 0 else []


def r54(v, f, m):
    aus = []
    if beide(f, 'fh2', OFT_H1):
        aus.append(('Angriffsteams', 'H1O15'))
    if beide(f, 'ht00', OFT_H1):
        aus.append(('defensive Teams', 'H1U05'))
    return aus


def r55(v, f, m):
    return [('', 'O35'), ('', 'O45')] if frueh_tor(m) else []


def r56(v, f, m):
    fv = favorit(v)
    if fv and fv[3] >= AUSSEN and (f[fv[2]].get('tore') or 0) >= STARK:
        return [('', 'BTTSSIEG:' + fv[2])]
    return []


def r57(v, f, m):
    a = f['a']
    if heimfavorit(v) and a['gespielt'] >= 8 and a['platz'] > a['teams'] - 3:
        return [('', 'WTN:h')]
    return []


def r58(v, f, m):
    r = f.get('schiri')
    return [('', 'ELFER')] if r and r['n_elfer'] >= SCHIRI_MIN and r['elfer'] >= 0.3 else []


def r59(v, f, m):
    if beide(f, 'tore', STARK):
        return [('', 'O25BTTS'), ('Einzelmarkt', 'O25'), ('Einzelmarkt', 'BTTS')]
    return []


REGELN = {1: r1, 2: r2, 3: r3, 4: r4, 5: r5, 7: r7, 9: r9, 10: r10, 11: r11, 12: r12, 13: r13, 14: r14, 15: r15,
          16: r16, 17: r17, 18: r18, 19: r19, 22: r22, 25: r25, 26: r26, 30: r30, 31: r31, 33: r33, 35: r35,
          36: r36, 39: r39, 41: r41, 42: r42, 43: r43, 44: r44, 45: r45, 46: r46, 47: r47, 48: r48, 49: r49,
          50: r50, 51: r51, 52: r52, 53: r53, 54: r54, 55: r55, 56: r56, 57: r57, 58: r58, 59: r59}

# Kombiwetten: (Nr., Bezeichnung, Bausteine). Ein Baustein = (Nr. der Strategie, Markt, Zahl der Wetten, Quote von, bis).
KOMBIS = [
    (1, '2 Spiele', [(1, 'H1O05', 2, None, None)]), (1, '3 Spiele', [(1, 'H1O05', 3, None, None)]),
    (41, '3 Spiele', [(41, 'O15', 3, None, None)]), (41, '4 Spiele', [(41, 'O15', 4, None, None)]),
    (52, '5 Spiele', [(52, 'O05', 5, None, None)]), (52, '8 Spiele', [(52, 'O05', 8, None, None)]),
    (60, '3 Banker + 1 BTTS', [(41, 'O15', 3, None, None), (42, 'BTTS', 1, 1.70, 2.00)]),
    (60, '4 Banker + 2 BTTS', [(41, 'O15', 4, None, None), (42, 'BTTS', 2, 1.70, 2.00)]),
]

# PDF-Ligen je Strategie: Anfang des Liganamens bei FootyStats ("Land Liga").
SKAND = ('Norway ', 'Sweden ', 'Denmark ')
PDF_LIGEN = {
    1: ('Netherlands ', 'Belgium ') + SKAND, 4: ('Germany Bundesliga', 'Netherlands Eredivisie'),
    11: ('France ', 'Portugal '), 12: ('England Premier League', 'Spain La Liga'), 13: ('Italy Serie A',),
    15: ('Turkey ', 'Greece ', 'Poland '), 31: ('England Premier League', 'Netherlands Eredivisie'), 35: ('Italy Serie A', 'Spain La Liga'),
    39: ('Argentina ', 'Brazil '), 42: ('Germany ', 'Netherlands '), 43: ('Italy Serie A', 'France Ligue 1'),
    53: ('Germany Bundesliga',), 57: ('Spain La Liga', 'France Ligue 1'), 58: ('Italy Serie A',),
    59: ('Germany Bundesliga',),
}

# Quotenspanne, die das PDF fuer Wetten nennt, zu denen die Daten keine Quote fuehren: (Nr., Markt) -> (von, bis)
PDF_QUOTE = {
    (2, 'TOR_NACH_70'): (1.50, 2.20), (5, 'BTTSSIEG'): (2.50, 4.00), (7, 'H2O05'): (1.30, 1.60),
    (12, 'SIEG'): (2.50, 5.00), (14, 'HTFT_FLIP'): (15.0, 15.0), (36, 'MEHRKARTEN'): (1.80, 2.20),
    (51, 'HTFT_X1'): (3.50, 5.00), (56, 'BTTSSIEG'): (4.00, 6.00), (58, 'ELFER'): (2.50, 2.50),
}


def K(nr, name, gruppe, art, konzept, bedingungen, beispiel, tipp, umsetzung, offen=''):
    return dict(nr=nr, name=name, gruppe=gruppe, art=art, konzept=konzept, bedingungen=bedingungen,
                beispiel=beispiel, tipp=tipp, umsetzung=umsetzung, offen=offen)


G1, G2, G3 = 'Tor-Strategien (1–10)', 'Ergebnis-Strategien (11–20)', 'Live-Strategien (21–30)'
G4, G5, G6 = 'Ecken & Karten (31–40)', 'Statistik vor dem Spiel (41–50)', 'Fortgeschrittene & Nischen (51–60)'

KATALOG = [
    K(1, 'First Half Goal Machine', G1, 'vor',
      'Viele Ligen und Teams liefern verlässlich Tore in den ersten 45 Minuten; mit den richtigen Filtern Over 0.5 Tore in der 1. Halbzeit.',
      ['Quote für Over 0.5 Tore 1. HZ vor dem Spiel unter 1,35', 'Historisch: 8/10+ Spiele mit Tor in der 1. HZ',
       '„Open play“-Ligen bevorzugen (Niederlande, Belgien, Skandinavien)'],
      'Ajax – PSV → Over 0.5 Tore 1. HZ', '2–3 Spiele mit hoher Trefferquote kombinieren.',
      'Quote Over 0.5 1. HZ < 1,35 und beide Teams je mind. 8 ihrer letzten 10 Ligaspiele mit Tor in der 1. HZ → Over 0.5 Tore 1. HZ. Zusätzlich als Kombi aus 2 und aus 3 Spielen desselben Tages.',
      'Das PDF sagt nicht, wessen 10 Spiele gemeint sind – Festlegung: beide Teams.'),
    K(2, 'Late Goal Chase', G1, 'live',
      'Spiele sehen oft späte Tore, vor allem wenn ein Team einem Ergebnis hinterherläuft: Over 0.5 Tore nach der 70. Minute.',
      ['Stand 0:0, 1:0 oder 0:1', 'Viele Schüsse aufs Tor (8+ gesamt)', 'Favorit führt noch nicht',
       'Quote für Over 0.5 Tore zu diesem Zeitpunkt meist 1,50–2,20'],
      'Liverpool 0:0 Aston Villa (70.) → Over 0.5 Tore', 'Am besten in Topligen mit Tiefe im Angriff.',
      'Stand nach 70 Minuten 0:0 oder der Außenseiter führt 1:0 → fällt danach noch ein Tor? Nur Trefferquote.',
      'Die Schüsse aufs Tor bis zur 70. Minute und die Live-Quote stehen nicht in den Daten – die Schuss-Bedingung ist ungeprüft.'),
    K(3, 'Over 1.5 Goals Banker', G1, 'vor',
      'Der „verlässlichste Markt“: Spiele finden, in denen mindestens 2 Tore fast sicher sind.',
      ['Quote Over 1.5 vor dem Spiel unter 1,30', 'Trefferquote 90 %+ über die letzten 10 Spiele',
       'Gut für Systemwetten oder Kombis'],
      'Man City – Wolves → Over 1.5 Tore', 'Pokalfinals und Spiele mit geringer Intensität am Saisonende meiden.',
      'Quote Over 1.5 < 1,30 und beide Teams je mind. 9 ihrer letzten 10 Ligaspiele mit 2+ Toren → Over 1.5.',
      'Getestet werden nur Ligaspiele; „geringe Intensität am Saisonende“ ist nicht umgesetzt.'),
    K(4, 'BTTS Banker', G1, 'vor',
      'Beide Teams treffen (BTTS) sei mit den richtigen Quotenfiltern vorhersagbar.',
      ['Quote zwischen 1,60 und 1,85 ist der „Sweet Spot“', 'Teams mit starkem Angriff, aber anfälliger Abwehr',
       'Einseitige Spiele meiden, in denen der Außenseiter nicht trifft'],
      'Dortmund – Leverkusen → BTTS', 'Bundesliga und Eredivisie seien die besten BTTS-Ligen.',
      'Zwei Zeilen: (a) BTTS-Quote 1,60–1,85 und kein Favorit mit Quote ≤ 1,50; (b) zusätzlich beide Teams mit mind. 1,5 Toren und mind. 1,5 Gegentoren pro Spiel (letzte 10) → BTTS Ja.',
      '„Stark“, „anfällig“ und „einseitig“ haben im PDF keine Zahl – siehe Festlegungen.'),
    K(5, 'BTTS & Win Combo', G1, 'vor',
      'Mehrwert durch die Kombination aus BTTS und Sieg eines Teams.',
      ['Starke Heimfavoriten, die oft ein Gegentor bekommen', 'Quote vor dem Spiel meist 2,50–4,00',
       'Teams mit dem Muster „Sieg, aber nicht zu null“'],
      'PSG Sieg & BTTS gegen Lyon', 'Am besten mit dominanten Teams in nationalen Ligen.',
      'Heimfavorit mit Quote ≤ 1,50, der mind. 4 seiner letzten 10 Ligaspiele mit Gegentor gewonnen hat → Sieg & BTTS. Nur Trefferquote, gemessen an der PDF-Quote 2,50–4,00.',
      'Die Daten führen keine Quote für „Sieg & BTTS“.'),
    K(6, 'Red Card Goal Exploitation', G1, 'nicht',
      'Ein Platzverweis erhöht oft die Torzahl, weil sich das Spiel öffnet.',
      ['Außenseiter bekommt Rot: Over 1.5/2.5', 'Favorit bekommt Rot: BTTS wird wahrscheinlicher',
       'Schnell einsteigen, sobald sich die Quoten nach der Roten Karte gesetzt haben'],
      'Chelsea (11) – Fulham (10) → Over 2.5 Tore', 'Späte Rote Karten (80.+) meiden.',
      'Nicht getestet.',
      'Die Minute der Roten Karte und Live-Quoten stehen nicht in den Daten. Widerspruch im PDF: Nr. 38 sagt bei Rot für den Außenseiter „Under“, Nr. 6 sagt „Over“.'),
    K(7, '0-0 HT Escape (Second-Half Goal System)', G1, 'live',
      'Viele „ruhige“ erste Halbzeiten explodieren in der zweiten.',
      ['0:0 zur Pause mit 6+ Schüssen aufs Tor', 'Favorit spielt zu Hause',
       'Quote für Over 0.5 Tore 2. HZ meist 1,30–1,60'],
      'Arsenal – Brighton (0:0 zur Pause) → Over 0.5 Tore 2. HZ', 'Ideal zum Bauen von Live-Kombis.',
      '0:0 zur Pause und das Heimteam ist Favorit → fällt in der 2. HZ ein Tor? Nur Trefferquote, gemessen an 1,30–1,60.',
      'Schüsse aufs Tor zur Pause stehen nicht in den Daten – diese Bedingung ist ungeprüft.'),
    K(8, 'Asian Goals Handicap', G1, 'nicht',
      'Asiatische Torlinien geben mehr Sicherheit als klassisches Over/Under.',
      ['Linien wie O2.25, O2.75 erstatten einen Teil des Einsatzes, wenn die Torzahl „auf halbem Weg“ landet',
       'Gut für Spiele mit unberechenbarer Torstreuung', 'Sicherer als reine O2.5-Wetten'],
      'Bayern – Mainz → Over 2.75 Tore', 'Asiatische Linien immer mit dem O/U-Markt vergleichen.',
      'Nicht getestet.',
      'Das ist eine Wahl der Wettart, keine Auswahlregel für Spiele; die Daten führen keine asiatischen Torlinien. Sachlich: Over 2.25 verliert bei 2 Toren nur den halben Einsatz, Over 2.75 gewinnt bei 3 Toren nur halb – dafür ist die Quote entsprechend niedriger oder höher. Ein Vorteil entsteht dadurch nicht von selbst.'),
    K(9, 'Team Goals Overs', G1, 'vor',
      'Einzelne Teams auf 2+ oder 3+ Tore spielen.',
      ['Starke Heimfavoriten in guter Form', 'Hohe Angriffswerte (xG, Schüsse aufs Tor)',
       'Nützlich, wenn der O/U-Markt des Spiels riskant aussieht'],
      'Real Madrid Over 2.5 Teamtore gegen Getafe', 'In torarmen Ligen meiden (z. B. Ligue 1).',
      'Heimfavorit ≤ 1,50 mit mind. 2,0 Punkten pro Spiel (letzte 5) und mind. 1,5 Toren pro Spiel (letzte 10) → Team Over 1.5 und Team Over 2.5. Nur Trefferquote.',
      'Keine Quote für Teamtore in den Daten; xG und Schüsse sind durch Tore pro Spiel ersetzt. Der Tipp „torarme Ligen meiden“ ist nicht umgesetzt.'),
    K(10, 'Underdog Early Goal Angle', G1, 'vor',
      'Kleinere Teams starten oft aggressiv und bauen dann ab.',
      ['Außenseiter Over 0.5 Tore in der 1. HZ', 'Am besten in Lokalderbys oder gegen die „Big 6“ auswärts („vs ‚big 6‘ away“)',
       'Nach historischen Schnellstart-Mustern suchen'],
      'Everton trifft in der 1. HZ gegen Liverpool', 'Nicht über das ganze Spiel halten – nur Märkte der 1. HZ.',
      'Gegner eines Favoriten ≤ 1,50; der Außenseiter hat in mind. 5 seiner letzten 10 Ligaspiele in der 1. HZ getroffen → Außenseiter trifft in der 1. HZ. Zwei Zeilen: Außenseiter zu Hause und Außenseiter auswärts. Nur Trefferquote.',
      'Das PDF lässt offen, ob das große Team oder der Außenseiter auswärts spielt – deshalb beide Zeilen (die zweite kam nach der Gegenprüfung dazu). Derbys erkennt das Programm nicht; keine Quote für diesen Markt in den Daten.'),
    K(11, 'Draw Predictor (Odds 2.8–3.5)', G2, 'vor',
      'Das Remis sei eines der „vorhersagbarsten“ Ergebnisse, wenn man nach der Quote filtert.',
      ['Remisquote vor dem Spiel zwischen 2,80 und 3,50 trifft „beständiger“',
       'Funktioniert gut in Ligen mit niedrigem Torschnitt (Frankreich, Portugal)', 'Direkten Vergleich zur Bestätigung nutzen'],
      'Bologna – Torino → Remis', '„Must-win“-Spiele am Saisonende meiden, weil die Teams auf Sieg spielen.',
      'Remisquote 2,80–3,50 → Remis. Dazu getrennt: nur Frankreich und Portugal.',
      'Die Bestätigung über den direkten Vergleich hat im PDF kein Maß und ist nicht umgesetzt, ebenso wenig der Tipp zu „Must-win“-Spielen.'),
    K(12, 'Favourite Losing Comeback', G2, 'live',
      'Große Teams drehen oft einen Rückstand, vor allem zu Hause.',
      ['Einstieg etwa in der 55.–65. Minute, wenn der Favorit zurückliegt', 'Quote für das Comeback oft 2,50–5,00',
       'Auf hohen Ballbesitz und Schussübergewicht achten'],
      'Man City liegt in der 60. Minute 0:1 zurück → City Sieg',
      'Am stärksten in Ligen, in denen Favoriten dominieren (Premier League, La Liga).',
      'Zwei Zeilen: (a) der Favorit (niedrigere Siegquote vor dem Spiel) liegt nach 60 Minuten zurück → gewinnt er noch? (b) dasselbe nur für starke Favoriten mit Quote ≤ 1,50 („big teams“). Nur Trefferquote, gemessen an 2,50–5,00.',
      'Ballbesitz und Schüsse bis zur 60. Minute und die Live-Quote stehen nicht in den Daten. Zeile (b) kam nach dem ersten Testlauf dazu, um die für das PDF günstigere Lesart mitzuprüfen.'),
    K(13, 'Underdog Handicap Value (+1.5, +2.0)', G2, 'vor',
      'Außenseiter halten Spiele oft enger als erwartet.',
      ['+1.5/+2.0 Asian Handicap spielen', 'Stark bei Mittelfeld gegen Top 4',
       'Der Außenseiter kassiert meist spät, deckt das Handicap aber trotzdem'],
      'Crystal Palace +1.5 gegen Arsenal', 'Perfekt in torarmen Ligen wie der Serie A.',
      'Gegner eines Favoriten ≤ 1,50 → Handicap +1.5 und +2.0. Nur Trefferquote (bei +2.0 mit „Einsatz zurück“).',
      'Keine Handicap-Quoten in den Daten; „Mittelfeld gegen Top 4“ ist nicht als Bedingung umgesetzt.'),
    K(14, 'Half-Time/Full-Time Flip', G2, 'vor',
      'Spiele, in denen der Führende zur Pause nicht immer gewinnt.',
      ['Teams mit schwachen zweiten Halbzeiten suchen', 'HT/FT-„Flip“ (Team A zur Pause / Team B am Ende)', 'Quote meist 15,0+'],
      'Southampton zur Pause / Gegner am Ende', 'Am besten bei sprunghaften Teams, die schnell starten, aber keine Tiefe haben.',
      'Team, das in mind. 5 seiner letzten 10 Ligaspiele die 2. HZ verloren hat → dieses Team führt zur Pause, der Gegner gewinnt. Nur Trefferquote, gemessen an 15,0.',
      'Keine HT/FT-Quoten in den Daten.'),
    K(15, 'Home Fortress System', G2, 'vor',
      'Manche Teams sind zu Hause fast unschlagbar.',
      ['Klubs mit 70 %+ Heimsiegquote verfolgen', 'Die Quoten seien in Kombis oft noch lohnend', 'Mit Teamtor-Märkten kombinieren'],
      'Galatasaray Heimsieg', 'Türkei, Griechenland und Polen haben große „Heimfestungen“.',
      'Heimteam mit mind. 7 Siegen in den letzten 10 Heimspielen → Heimsieg. Dazu getrennt: nur Türkei, Griechenland, Polen.',
      'Das PDF nennt keinen Zeitraum für die 70 % – Festlegung: letzte 10 Heimspiele der Liga.'),
    K(16, 'Away Day Fade', G2, 'vor',
      'Manche Klubs spielen auswärts beständig unter ihrem Niveau.',
      ['Gegen schwache Auswärtsteams mit 20 % oder weniger Siegquote', 'Heimsieg oder Remis spielen',
       'Mit Over 1.5 Teamtoren kombinieren'],
      'Everton zu Hause gegen Sheffield United', 'Reiseweg und kurze Pause für zusätzlichen Vorteil prüfen.',
      'Gast mit höchstens 2 Siegen in den letzten 10 Auswärtsspielen → Heimsieg oder Remis (1X); dazu Heimteam Over 1.5 Tore als Trefferquote.',
      'Reiseweg und kurze Pause (Tipp) sind nicht umgesetzt.'),
    K(17, 'Market Overreaction Spotter', G2, 'vor',
      'Buchmacher korrigieren nach hohen Ergebnissen zu stark.',
      ['Ein Team verliert hoch → die Quote im nächsten Spiel ist aufgebläht', 'Wert liegt beim Favoriten, der seine Form wiederfindet',
       'Gut für „Bounce-back“-Lagen'],
      'Chelsea verliert 0:4 → nächstes Spiel, Quote aufgebläht → Chelsea', 'Meiden, wenn Schlüsselspieler verletzt sind – dann ist es keine Überreaktion.',
      'Der Favorit des Spiels hat sein letztes Ligaspiel mit 3 oder mehr Toren Unterschied verloren → Sieg des Favoriten.',
      'Verletzungen kennt das Programm nicht.'),
    K(18, 'Double Chance Safety Net', G2, 'vor',
      'Weniger Risiko, weil zwei Ausgänge abgedeckt sind.',
      ['1X oder X2 in umkämpften Spielen', 'Gut in „außenseiterlastigen“ Spielen (underdog-heavy fixtures)', 'Quoten von 1,25–1,70 sind gut für Kombis'],
      'Roma oder Remis (X2) auswärts bei Napoli', 'Sicherer als die Siegwette in engen Spielen.',
      'Doppelte Chance des Außenseiters (höhere Siegquote), wenn ihre Quote zwischen 1,25 und 1,70 liegt.',
      'Das PDF sagt nicht, welche Seite – nach dem Beispiel: die des Außenseiters.'),
    K(19, 'Lay the Draw (Refined LTD)', G2, 'vor',
      'Klassische Strategie, „mit Daten verfeinert“: gegen das Remis wetten.',
      ['Remis vor dem Spiel „layen“, wenn der Favorit stark ist', 'Ausstieg beim ersten Tor oder spät auscashen',
       'Am besten, wenn die Over-2.5-Quote vor dem Spiel kurz ist (< 1,60)'],
      'Barcelona – Villarreal → Lay Draw', 'Immer Ausstiegsregeln setzen – ein 0:0 nicht bis zum Ende laufen lassen.',
      'Favorit ≤ 1,50 und Over-2.5-Quote < 1,60 → „kein Remis“ (Doppelte Chance 12) bis zum Schlusspfiff.',
      'Der Ausstieg beim ersten Tor braucht eine Wettbörse und Live-Quoten – getestet ist nur die Wette ohne Ausstieg.'),
    K(20, 'Momentum-Based HT Result', G2, 'nicht',
      'Mit Live-Daten auf das Halbzeit-Ergebnis setzen.',
      ['Die ersten 20 Minuten beobachten: Ballbesitz, Schüsse, Ecken', 'Halbzeit-Ergebnis live bei Quoten von 1,50–2,20 spielen',
       'Starke Favoriten drücken oft vor der Pause'],
      'Bayern dominiert früh gegen Freiburg → Bayern Halbzeit-Sieg', 'Spiele mit niedrigem Tempo meiden, in denen beide tief stehen.',
      'Nicht getestet.', 'Braucht Live-Statistik der ersten 20 Minuten und Live-Quoten; das PDF nennt keine Schwelle für „dominiert“.'),
    K(21, 'Shots on Target Alert', G3, 'nicht',
      'Hohes Schussvolumen führe „fast immer“ zu Toren.',
      ['8+ Schüsse aufs Tor zusammen bis zur 60.–65. Minute', 'Stand 0:0, 1:0 oder 0:1', 'Over 1.5 oder Over 2.5 live spielen'],
      'AC Milan – Napoli → 9 Schüsse aufs Tor bis zur 65. → Over 2.5 Tore', 'Am besten in Angriffsligen (Bundesliga, Eredivisie).',
      'Nicht getestet.', 'Schüsse aufs Tor nach Minuten und Live-Quoten stehen nicht in den Daten.'),
    K(22, 'Corners-to-Goals Conversion', G3, 'live',
      'Starker Eckendruck kündige ein Tor an.',
      ['7+ Ecken in der 1. HZ oder 12+ insgesamt bis zur 70. Minute', 'Starker Favorit drückt', 'Over 0.5 oder Over 1.5 live'],
      'Liverpool – Brentford → 9 Ecken in der 1. HZ → Over 0.5 Tore 1. HZ', 'Mit Ballbesitz bestätigen, dass ein Team dominiert.',
      'Näherung: 7 oder mehr Ecken in der 1. HZ → fällt in der 2. HZ ein Tor? Nur Trefferquote, verglichen mit allen Spielen.',
      'Ecken nach Minuten (12+ bis zur 70.) und Live-Quoten stehen nicht in den Daten; das Beispiel des PDF (Wette noch in der 1. HZ) lässt sich nicht nachbauen.'),
    K(23, 'xG Overperformance Fade', G3, 'nicht',
      'Teams, die über ihren xG treffen, fallen irgendwann zurück.',
      ['Ein Team hat 2 Tore aus weniger als 0,5 xG gemacht: Under 3.5 live', 'Quote oft 1,60–1,90', 'Der Markt überschätze weitere Tore'],
      'Leicester 2:0 mit xG 0,4 → Under 3.5 Tore', 'Am besten, wenn ein Außenseiter gegen einen Stärkeren führt.',
      'Nicht getestet.', 'xG zum Zeitpunkt der Tore und Live-Quoten stehen nicht in den Daten.'),
    K(24, 'Momentum Swing Model', G3, 'nicht',
      'Druckphasen im Spiel sagen das nächste Tor voraus.',
      ['Angriffe und Schüsse aufs Tor in 10-Minuten-Abschnitten verfolgen', '„Nächstes Tor“ auf das dominierende Team', 'Quote meist 1,70–2,20'],
      'Roma unter starkem Druck gegen Lazio → Roma nächstes Tor', 'Für Live-Trader, die den Spielfluss verfolgen.',
      'Nicht getestet.', 'Braucht Live-Statistik in 10-Minuten-Abschnitten; keine Schwelle im PDF.'),
    K(25, 'Unders After Early Goal', G3, 'live',
      'Frühe Tore blähen die O/U-Märkte auf – der Wert liege dann bei Under.',
      ['Tor in den ersten 10 Minuten', 'Wird das Tempo langsamer: Under 3.5 oder 4.5', 'Märkte überkompensieren den „Torrausch“'],
      'PSG trifft in der 3. Minute → Under 3.5 live', 'Meiden, wenn beide Teams aggressiv bleiben.',
      'Erstes Tor bis zur 10. Minute → bleibt das Spiel bei höchstens 3 (Under 3.5) bzw. 4 Toren (Under 4.5)? Nur Trefferquote.',
      'Keine Live-Quote; „Tempo wird langsamer“ ist nicht messbar. Widerspruch im PDF: Nr. 55 empfiehlt in derselben Lage Over 3.5/4.5.'),
    K(26, 'Overreaction Odds Value', G3, 'live',
      'Buchmacher überreagieren auf plötzliche Wendungen.',
      ['Rote Karte, VAR-Entscheidung oder schnelle Tore lassen die Quoten ausschlagen', 'Die Gegenseite spielen', 'Besonders stark in Tormärkten'],
      'Schnelles 2:0 → Under 4.5 zu erhöhter Quote', 'Geduld – auf den Höhepunkt der Überreaktion warten.',
      'Nur das Beispiel: ein Team führt bis zur 25. Minute 2:0 → bleibt das Spiel bei höchstens 4 Toren? Nur Trefferquote.',
      'Keine Live-Quote; Rot und VAR sind nicht nachbaubar; „schnell“ hat im PDF keine Zahl.'),
    K(27, 'Possession Domination System', G3, 'nicht',
      'Extremer Ballbesitz führe oft zu späten Toren.',
      ['Favorit hat bis zur 60. Minute 70 %+ Ballbesitz', 'Stand unentschieden oder Rückstand', 'Over 1.5/2.5 oder Favorit auf Sieg'],
      'Barcelona 75 % Ballbesitz, 0:0 → Barça Sieg', 'Mit Ecken und Schüssen aufs Tor bestätigen.',
      'Nicht getestet.', 'Ballbesitz bis zur 60. Minute und Live-Quoten stehen nicht in den Daten.'),
    K(28, 'Lack of Shots Fade', G3, 'nicht',
      'Manche Spiele kommen nie in Fahrt – dann auf Under setzen.',
      ['Unter 4 Schüsse aufs Tor bis zur Pause', 'Beide Teams mit wenig xG und langsamem Ballbesitz', 'Under 1.5/2.5'],
      'Burnley – Sheffield United (3 Schüsse aufs Tor zur Pause) → Under 1.5 Tore', 'Stark in torarmen Ligen wie der Ligue 1.',
      'Nicht getestet.', 'Schüsse aufs Tor zur Pause und Live-Quoten stehen nicht in den Daten.'),
    K(29, 'High Tempo Match Goals', G3, 'nicht',
      'Spiele mit offenem Schlagabtausch explodieren oft spät.',
      ['20+ Schüsse insgesamt bis zur 60. Minute', 'Mehrere Gelbe Karten = Intensität', 'Over 2.5/3.5 live'],
      'Leeds – Leicester → 22 Schüsse in der 65. → Over 3.5 Tore', 'In offenen Angriffsligen (Championship, Eredivisie).',
      'Nicht getestet.', 'Schüsse bis zur 60. Minute und Live-Quoten stehen nicht in den Daten.'),
    K(30, 'Second-Half Overload', G3, 'live',
      'Ruhige erste Halbzeiten kippen oft in explosive zweite.',
      ['0:0 zur Pause, aber 8+ Schüsse aufs Tor', 'Favorit zu Hause mit starker Bank', 'Over 1.5 Tore in der 2. HZ'],
      'Inter – Torino (0:0 zur Pause, 9 Schüsse aufs Tor) → Over 1.5 Tore 2. HZ', 'Die Stärke der Bank ist entscheidend.',
      '0:0 zur Pause und das Heimteam ist Favorit → fallen in der 2. HZ zwei oder mehr Tore? Nur Trefferquote.',
      'Schüsse aufs Tor zur Pause, Bankstärke und Live-Quoten stehen nicht in den Daten.'),
    K(31, 'Early Corner Pressure', G4, 'vor',
      'Starke Favoriten sammeln früh Ecken, wenn sie auf ein Tor drücken.',
      ['Großer Heimfavorit mit 65 %+ Ballbesitz (vor dem Spiel)', 'Erste 15 Minuten → 2+ Ecken', 'Over 4.5 Ecken in der 1. HZ'],
      'Liverpool – Bournemouth → 3 Ecken in den ersten 12 Minuten → Over 4.5 Ecken 1. HZ', 'Am besten in Premier League, Champions League, Eredivisie.',
      'Nur der Teil vor dem Spiel: Heimfavorit ≤ 1,50 mit mind. 65 % Ballbesitz im Schnitt (letzte 10, mind. 5 davon erfasst) → Over 4.5 Ecken 1. HZ. Nur Trefferquote. Dazu getrennt: Premier League und Eredivisie.',
      'Die Ecken der ersten 15 Minuten und eine Quote für Ecken der 1. HZ stehen nicht in den Daten.'),
    K(32, 'Second-Half Corner Surge', G4, 'nicht',
      'Teams im Rückstand drücken auf späte Ecken.',
      ['Favorit liegt in der 60. Minute zurück oder spielt unentschieden', 'Schon 5+ Ecken im Spiel', 'Over 9.5 oder Over 10.5 Ecken'],
      'Chelsea liegt in der 60. Minute 0:1 zurück → schon 6 Ecken → Over 10.5', 'Mit Schussdaten bestätigen, dass Druck da ist.',
      'Nicht getestet.', 'Ecken nach Minuten und Live-Quoten stehen nicht in den Daten.'),
    K(33, 'Asian Corners Handicap', G4, 'vor',
      'Der Markt unterschätze, wie deutlich Favoriten bei Ecken dominieren.',
      ['Großer Favorit zu Hause gegen ein schwächeres Team', 'Favorit hat historisch im Schnitt +3,5 Ecken', 'Ecken-Handicap −2.5/−3.5'],
      'Man City −3.5 Ecken gegen Burnley', 'Langfristig ein Ansatz mit positivem Erwartungswert („EV+“).',
      'Heimfavorit ≤ 1,50 mit einem Eckenverhältnis von mind. +3,5 pro Spiel (letzte 10, mind. 5 davon mit erfassten Ecken) → Ecken-Handicap −2.5 und −3.5. Nur Trefferquote.',
      'Keine Quote für Ecken-Handicaps in den Daten.'),
    K(34, 'Cards in Derby Matches', G4, 'nicht',
      'Intensität und Rivalität bringen mehr Verwarnungen.',
      ['Lokalderbys (Madrid, Rom, Istanbul)', 'Auf die Linie 4+ Karten achten', 'Over Karten spielen'],
      'Roma – Lazio Over 4.5 Karten', 'Die Neigung des Schiedsrichters ist sehr wichtig.',
      'Nicht getestet.', 'Die Daten kennzeichnen keine Derbys, und Kartenquoten fehlen.'),
    K(35, 'Referee Strictness Model', G4, 'vor',
      'Manche Schiedsrichter zeigen im Schnitt viele Karten.',
      ['Schiedsrichter mit im Schnitt 5,5+ Gelben Karten', 'Over 4.5/5.5 Karten', 'Gut in Serie A und La Liga'],
      'La-Liga-Schiedsrichter Hernández Hernández → Over 5.5 Karten', 'Schiedsrichter-Daten plus Derby = „Goldgrube“.',
      'Schiedsrichter mit mind. 10 erfassten Spielen und im Schnitt mind. 5,5 Gelben → Over 4.5 und Over 5.5 Karten. Nur Trefferquote. Dazu getrennt: Serie A und La Liga.',
      'Keine Kartenquoten in den Daten. Der Schiedsrichter steht bei FootyStats oft erst kurz vor dem Spiel fest. Gezählt wird die Kartenzahl der Quelle; Buchmacher zählen Gelb-Rot teils anders.'),
    K(36, 'Underdog Fouls Strategy', G4, 'vor',
      'Außenseiter verteidigen tief und foulen mehr.',
      ['Auswärts-Außenseiter gegen ein dominantes Heimteam', 'Der Außenseiter bekommt die meisten Karten', 'Quote oft 1,80–2,20'],
      'Burnley – Man City → Burnley meiste Karten', 'Funktioniert gut mit „Karten-Handicap“-Märkten.',
      'Gast bei einem Heimfavoriten ≤ 1,50 → der Gast bekommt mehr Karten als das Heimteam. Nur Trefferquote, gemessen an 1,80–2,20.',
      'Keine Quote in den Daten; bei gleich vielen Karten zählt die Wette hier als verloren.'),
    K(37, 'Corner-to-Card Correlation', G4, 'nicht',
      'Druck über Ecken → Fouls → Karten.',
      ['6+ Ecken gegen ein Team bis zur 50. Minute', 'Dieses Team bekommt die nächste Karte'],
      'Arsenal schnürt Brentford ein → Brentford nächste Karte', 'Funktioniert in Premier League und Champions-League-Gruppenphase.',
      'Nicht getestet.', 'Ecken und Karten nach Minuten und Live-Quoten stehen nicht in den Daten.'),
    K(38, 'Red Card Goal Explosion', G4, 'nicht',
      'Rote Karten verändern das Tempo eines Spiels drastisch.',
      ['Over Tore, wenn der Favorit Rot bekommt', 'Under, wenn der Außenseiter Rot bekommt'],
      'PSG Rot in der 30. Minute → Over 2.5; Außenseiter Rot → Under 3.5', 'Schnell sein, die Quoten bewegen sich rasch.',
      'Nicht getestet.', 'Die Minute der Roten Karte und Live-Quoten stehen nicht in den Daten. Widerspruch im PDF: Nr. 6 sagt bei Rot für den Außenseiter „Over 1.5/2.5“.'),
    K(39, 'First 15 Minutes Card Alert', G4, 'live',
      'Frühe Karten geben den Ton für ein hitziges Spiel vor.',
      ['Karte in den ersten 15 Minuten', 'Over 4.5/5.5 Karten'],
      'Gelb in der 7. Minute → Over 5.5 Karten', 'Besonders stark in lateinamerikanischen Ligen (Argentinien, Brasilien).',
      'Näherung: Karte in den ersten 10 Minuten → enden 5+ (Over 4.5) bzw. 6+ Karten (Over 5.5)? Nur Trefferquote, verglichen mit allen Spielen.',
      'Die Daten kennen nur das Fenster 0–10 Minuten, nicht 0–15; keine Kartenquoten.'),
    K(40, 'Corners + Goals Combo', G4, 'nicht',
      'Viele Ecken gehen oft mit späten Toren einher.',
      ['10+ Ecken bis zur 70. Minute', 'Spiel noch eng', 'Kombi Over 2.5 Tore + Over 12.5 Ecken'],
      'Spurs – Leeds → 11 Ecken bis zur 70. → Kombi', 'Für Kombis geeignet.',
      'Nicht getestet.', 'Ecken nach Minuten und Live-Quoten stehen nicht in den Daten.'),
    K(41, 'Low Odds Banker (O1.5 Goals Pre-Match)', G5, 'vor',
      'Spiele finden, in denen Over 1.5 historisch zu 85 %+ eintritt.',
      ['Letzte 10 Spiele prüfen → 9/10 mit Over 1.5', 'Quote meist 1,20–1,35', '3–4 Picks zu einer Kombi verbinden'],
      'Ajax – Feyenoord Over 1.5 Tore', 'Perfekt für stetiges Wachstum der Bankroll.',
      'Beide Teams je mind. 9 ihrer letzten 10 Ligaspiele mit 2+ Toren und Quote Over 1.5 zwischen 1,20 und 1,35 → Over 1.5. Zusätzlich als Kombi aus 3 und aus 4 Spielen desselben Tages.',
      'Festlegung: beide Teams.'),
    K(42, 'Both Teams Score History Model', G5, 'vor',
      'Manche Teams landen beständig bei BTTS.',
      ['Beide Seiten 70 %+ BTTS in den letzten 10 Spielen', 'Quote um 1,60–1,90', 'Am besten in Deutschland und den Niederlanden'],
      'Borussia Mönchengladbach – Stuttgart BTTS', 'In Pokalspielen mit rotierten Kadern meiden.',
      'Beide Teams je mind. 7 ihrer letzten 10 Ligaspiele mit BTTS und BTTS-Quote 1,60–1,90 → BTTS Ja. Dazu getrennt: Deutschland und Niederlande.', ''),
    K(43, 'Draw Odds Identifier', G5, 'vor',
      'Buchmacher „signalisieren“ wahrscheinliche Remis mit bestimmten Quoten.',
      ['Remisquote vor dem Spiel zwischen 3,00 und 3,40', 'Remis spielen oder beide Teams „layen“', '„Sehr profitabel“ in Serie A und Ligue 1'],
      'Torino – Bologna (Remisquote 3,25)', 'Mit Spielen niedriger Torerwartung kombinieren.',
      'Remisquote 3,00–3,40 → Remis. Dazu getrennt: Serie A und Ligue 1.',
      '„Niedrige Torerwartung“ hat im PDF keine Zahl und ist nicht umgesetzt.'),
    K(44, 'Underdog Value Play', G5, 'vor',
      'Große Außenseiter seien vom Markt oft zu hoch quotiert.',
      ['Außenseiterquote 5,00+, aber in den letzten 5 Spielen ungeschlagen', 'Wert bei +0.5 oder +1.0 Asian Handicap suchen'],
      'Real Sociedad +1.0 gegen Barcelona', 'Auf Teams mit starker Auswärtsbilanz achten.',
      'Außenseiter mit Siegquote ≥ 5,00, der seine letzten 5 Ligaspiele nicht verloren hat → +0.5 (= Doppelte Chance, mit Quote) und +1.0 (nur Trefferquote, mit „Einsatz zurück“).',
      'Für +1.0 führen die Daten keine Quote. Der Tipp „starke Auswärtsbilanz“ ist nicht umgesetzt.'),
    K(45, 'League-Specific Trends', G5, 'vor',
      'Andere Ligen, andere Torkultur.',
      ['Eredivisie → viele Over 2.5', 'Ligue 1 → viele Under', 'Brasilien Serie A → viele Karten'],
      'AZ Alkmaar – Utrecht Over 2.5 Tore', 'Auf höchstens 2–3 Ligen spezialisieren.',
      'Jedes Spiel der Eredivisie → Over 2.5; jedes Spiel der Ligue 1 → Under 2.5; jedes Spiel der brasilianischen Serie A → Over 4.5 und Over 5.5 Karten (nur Trefferquote).',
      'Das PDF nennt keine Linie – Over/Under 2.5 und Karten Over 4.5/5.5 sind Festlegungen. Dass eine Liga torreich ist, weiß auch der Buchmacher – der Test zeigt, ob in der Quote noch etwas übrig bleibt.'),
    K(46, 'Travel & Fatigue Factor', G5, 'vor',
      'Teams tun sich nach langen Reisen oder engem Spielplan schwer.',
      ['Gegen Teams mit weniger als 3 Tagen Pause', 'Auf Europapokal unter der Woche → Auswärtsspiel am Wochenende achten'],
      'AC Milan nach Champions League in England → Mühe in der Serie A', 'Auch in Südamerika wichtig (lange Flüge).',
      'Zwei Zeilen: (a) ein Team hatte weniger als 72 Stunden Pause, der Gegner nicht → Sieg des Gegners; (b) der Gast hatte in den letzten 5 Tagen ein Europapokalspiel, das Heimteam nicht → Heimsieg.',
      'Nationale Pokalspiele kennt die Quelle nicht – die Pause kann in Wahrheit kürzer sein. Reisewege sind nicht umgesetzt.'),
    K(47, 'Form Streak Exploitation', G5, 'vor',
      'Sieges- und Niederlagenserien tragen Schwung weiter.',
      ['Teams mit 4+ Siegen in Serie spielen', 'Gegen Teams mit 4+ Niederlagen in Serie wetten', 'Der Markt unterschätze psychologisches Momentum'],
      'Liverpool mit 5 Siegen in Serie → Sieg', 'Funktioniert besser zur Saisonmitte (15–30 Spiele gespielt).',
      'Zwei Zeilen: (a) Team mit 4+ Ligasiegen in Serie → Sieg; (b) Gegner eines Teams mit 4+ Liganiederlagen in Serie → Sieg. Trifft die Lage auf beide Teams zu, keine Wette.',
      'Die Einschränkung „Saisonmitte“ ist nicht umgesetzt.'),
    K(48, 'Head-to-Head Specialists', G5, 'vor',
      'Manche Teams dominieren bestimmte Gegner.',
      ['Letzte 5 direkte Duelle → 4+ Siege einer Seite', 'Dieses Team auf Sieg oder Asian Handicap'],
      'Real Madrid – Valencia (Dominanz Madrids)', 'Besonders nützlich in Derbys.',
      'Ein Team hat mind. 4 der letzten 5 direkten Ligaduelle gewonnen (Daten ab 2021) → Sieg dieses Teams.', 'Nur Ligaduelle seit 2021; Paarungen mit weniger als 5 Duellen fallen heraus.'),
    K(49, 'Early Season Caution', G5, 'vor',
      'Die Märkte seien in den ersten 4–6 Wochen instabil.',
      ['In den ersten Runden kleiner setzen', 'Auf Over-1.5-/BTTS-Banker konzentrieren', 'Sich nicht auf „Form“ verlassen, die noch keine ist'],
      '2. Spieltag Premier League → Arsenal Over 1.5 Tore statt Sieg', 'Auf stabile Daten warten, bevor voll gesetzt wird.',
      'Das Beispiel als Vergleich: Spieltag 1–6, Favorit ≤ 1,50 → einmal Sieg des Favoriten, einmal Over 1.5. Der Scanner markiert außerdem jedes Spiel der Spieltage 1–6.',
      'Im Kern eine Einsatzregel, keine Auswahlregel.'),
    K(50, 'End-of-Season Motivation', G5, 'vor',
      'Teams, für die es noch um etwas geht, spielen anders.',
      ['Teams im Kampf um Titel, Europa oder Klassenerhalt spielen', 'Gegen Mittelfeldteams wetten, für die es um nichts mehr geht'],
      'Abstiegskampf: Nottingham Forest Sieg', 'Entscheidend im Mai in ganz Europa.',
      'Grobe Näherung: 1 bis 6 Restspiele, beide Teams mit mind. 10 Spielen, ein Team steht unter den ersten 4 oder den letzten 5, der Gegner im Mittelfeld (Platz 7 bis zum Platz direkt über den letzten 5) → Sieg des Teams, für das es um etwas geht.',
      'Wer rechnerisch noch etwas erreichen kann, wird nicht ausgerechnet. Restspiele = kleinste Zahl angesetzter Spiele eines Teams der Saison minus gespielte Spiele (Näherung). In Ligen mit geteilter Saison, Gruppen oder Playoffs stimmt die gerechnete Tabelle nicht genau.'),
    K(51, 'Half-Time/Full-Time Value Play', G6, 'vor',
      'Spiele finden, in denen Favoriten langsam starten, aber stark enden.',
      ['Favorit spielt oft die 1. HZ unentschieden und gewinnt die 2.', 'Remis/Sieg (HT/FT) spielen', 'Quote 3,50–5,00'],
      'Man City Halbzeit Remis / Ende Sieg gegen Crystal Palace', 'In Ligen mit großen Heimfavoriten.',
      'Heimfavorit ≤ 1,50, der mind. 3 seiner letzten 10 Ligaspiele nach Remis zur Pause gewonnen hat → Remis zur Pause / Sieg am Ende. Nur Trefferquote, gemessen an 3,50–5,00.',
      'Keine HT/FT-Quoten in den Daten.'),
    K(52, 'Over 0.5 Goals Acca', G6, 'vor',
      'Einfach, aber wirkungsvoll – jedes Spiel der Kombi braucht nur ein Tor.',
      ['5–8 Spiele mit 90 %+ Trefferquote für Over 0.5 wählen', 'Die Quoten multiplizieren sich auf 2,00–3,00'],
      'Samstag Premier League → 8 Spiele Over 0.5 Tore', 'Bedeutungslose Spiele am Saisonende meiden.',
      'Beide Teams je mind. 9 ihrer letzten 10 Ligaspiele mit Tor und eine Over-0.5-Quote in den Daten → Over 0.5. Als Einzelwette und als Kombi aus 5 und aus 8 Spielen desselben Tages.',
      'Fast jedes Team erfüllt 90 % – die Bedingung filtert kaum. Die Gesamtquote 2,00–3,00 wird nicht erzwungen und im Test auch nicht erreicht (siehe mittlere Quote der Kombis). Der Tipp zu bedeutungslosen Spielen ist nicht umgesetzt.'),
    K(53, 'Clean Sheet Fade', G6, 'live',
      'Gegen schwache Abwehrreihen wetten, die zu lange standhalten.',
      ['Außenseiter ist zur Pause ohne Gegentor', 'Favorit mit vielen Schüssen und viel Ballbesitz', '„Favorit erzielt das nächste Tor“'],
      'Bayern 0:0 gegen Bochum zur Pause → Bayern nächstes Tor', 'Funktioniert besonders in der Bundesliga.',
      'Favorit ≤ 1,50 hat zur Pause kein Tor erzielt → erzielt er das nächste Tor nach der Pause? (Fällt keines mehr, ist die Wette verloren.) Nur Trefferquote.',
      'Schüsse und Ballbesitz zur Pause und Live-Quoten stehen nicht in den Daten.'),
    K(54, 'HT Over/Under Trap Exploitation', G6, 'vor',
      'Der Markt bepreise Halbzeit-Torlinien oft falsch.',
      ['Starke Angriffsteams → Over 1.5 Tore 1. HZ', 'Defensive Teams → Under 0.5 Tore 1. HZ'],
      'PSV – Ajax → Over 1.5 Tore 1. HZ', 'Teamspezifische Statistik der 1. HZ nutzen.',
      'Zwei Zeilen: (a) beide Teams je mind. 5 ihrer letzten 10 Ligaspiele mit 2+ Toren in der 1. HZ → Over 1.5 1. HZ; (b) beide je mind. 5 von 10 mit 0:0 zur Pause → Under 0.5 1. HZ.', 'Das PDF nennt keine Zahl.'),
    K(55, 'Early Goal, More Goals', G6, 'live',
      '„Tore bringen Tore“ – Spiele mit frühem Tor explodieren.',
      ['Tor in den ersten 10 Minuten', 'Over 3.5/4.5 live'],
      'Leeds 1:0 nach 5 Minuten → Over 3.5', 'Stark in offenen Angriffsligen.',
      'Erstes Tor bis zur 10. Minute → fallen 4+ (Over 3.5) bzw. 5+ Tore (Over 4.5)? Nur Trefferquote.',
      'Keine Live-Quote. Widerspruch im PDF: Nr. 25 empfiehlt in derselben Lage Under 3.5/4.5 – beide zugleich können nicht lohnen.'),
    K(56, 'Underdog + BTTS Combo', G6, 'vor',
      'Die Quote erhöhen, indem man eine Überraschung mit Toren kombiniert.',
      ['Außenseiter mit guter Torbilanz', 'Außenseiter-Sieg + BTTS'],
      'Atalanta Sieg + BTTS gegen Juventus', 'Quote oft 4,00–6,00.',
      'Außenseiter mit Siegquote ≥ 3,00 und mind. 1,5 Toren pro Spiel (letzte 10) → Sieg des Außenseiters & BTTS. Nur Trefferquote, gemessen an 4,00–6,00.',
      'Keine Quote für diese Kombi in den Daten.'),
    K(57, 'Win to Nil System', G6, 'vor',
      'Starke Favoriten überrollen schwache Teams ohne Gegentor.',
      ['Favorit zu Hause gegen einen Abstiegskandidaten', '„Win to Nil“ (Sieg zu null)'],
      'Real Madrid Sieg zu null gegen Cádiz', 'Am besten in La Liga und Ligue 1.',
      'Heimfavorit ≤ 1,50 gegen einen Gast, der unter den letzten drei der Tabelle steht (mind. 8 Spiele gespielt) → Heimsieg zu null. Dazu getrennt: La Liga und Ligue 1.',
      '„Abstiegskandidat“ = unter den letzten drei der gerechneten Tabelle; bei Ligen mit Gruppen oder Playoffs stimmt sie nicht genau.'),
    K(58, 'Penalty Spot Strategy', G6, 'vor',
      'Bei manchen Teams und Schiedsrichtern gibt es häufiger Elfmeter.',
      ['Teams mit Dribblern (Typ Neymar, Salah)', 'Schiedsrichter mit im Schnitt 0,3+ Elfmetern pro Spiel', '„Elfmeter ja“ spielen'],
      'PSG – Marseille Elfmeter ja @ 2,50', 'Hervorragend in der Serie A.',
      'Schiedsrichter mit mind. 10 erfassten Spielen und im Schnitt mind. 0,3 Elfmetern → Elfmeter ja. Nur Trefferquote, gemessen an 2,50. Dazu getrennt: Serie A.',
      'Dribbler kennt das Programm nicht; keine Quote in den Daten. Der Schiedsrichter steht bei FootyStats oft erst kurz vor dem Spiel fest.'),
    K(59, 'Over 2.5 + BTTS Banker', G6, 'vor',
      'Spiele mit Toren beider Teams und hoher Torzahl.',
      ['Beide Teams im Schnitt 1,5+ Tore pro Spiel', 'Over 2.5 & BTTS'],
      'Dortmund – Leverkusen Over 2.5 & BTTS', 'Die Bundesliga sei dafür perfekt.',
      'Beide Teams mit mind. 1,5 eigenen Toren pro Spiel (letzte 10) → Over 2.5 & BTTS (nur Trefferquote); dazu Over 2.5 und BTTS einzeln mit Quote.',
      'Keine Quote für die Kombi in den Daten.'),
    K(60, 'The Hybrid Accumulator', G6, 'kombi',
      'Risikoarme und lohnende Picks in einer Kombi mischen.',
      ['Basis: 3–4 Over-1.5-/Over-0.5-Banker', 'Dazu: 1–2 BTTS/Over 2.5 bei 1,70–2,00', 'Die Quote landet bei 5,00+'],
      'Kombi aus Premier League + Eredivisie + Serie A', 'Balance aus Sicherheit und Gewinnpotenzial.',
      'Kombi je Tag aus 3 Bankern nach Nr. 41 + 1 BTTS nach Nr. 42 und aus 4 Bankern + 2 BTTS. Die BTTS-Quote liegt dabei zwischen 1,70 und 1,90 (Nr. 42 lässt 1,60–1,90 zu, Nr. 60 verlangt 1,70–2,00).',
      'Das PDF sagt nicht, wie die Picks gewählt werden – genommen sind die Regeln aus Nr. 41 und Nr. 42. Die Gesamtquote 5,00+ wird nicht erzwungen: 3 Banker + 1 BTTS bleiben darunter, 4 Banker + 2 BTTS liegen darüber (siehe mittlere Quote im Test).'),
]
NACH_NR = {k['nr']: k for k in KATALOG}
