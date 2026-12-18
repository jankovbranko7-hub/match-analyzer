#!/usr/bin/env python3
"""Pruefprogramm des Programms "Playbook": rechnet nach, ob das Programm tut, was es soll.

    python3 playbook/pruefung.py            (alle Pruefungen; braucht die geladenen Daten in playbook/daten/)
    python3 playbook/pruefung.py --schnell  (nur die Pruefungen ohne Daten: 1 bis 4)

 1 Katalog        60 Strategien, Nr. 1-60 lueckenlos, jede mit Text aus dem PDF und einer Art; Regel vorhanden,
                  wo eine sein muss, und keine, wo keine sein darf
 2 Vorab-Sicht    Regeln vor dem Anpfiff bekommen kein einziges Ergebnisfeld zu sehen
 3 Abrechnung     jede Wettart an Spielen mit bekanntem Ausgang (von Hand gesetzt)
 4 Regeln         jede Regel an einem Fall, der ausloesen muss, und einem, der nicht ausloesen darf
 5 Daten          Tore gegen Torminuten, Halbzeit gegen Endstand, doppelte Spiele, Quoten plausibel;
                  Abrechnung Over/BTTS gegen die Kennzeichen, die FootyStats selbst mitliefert
 6 Zukunftstest   alle Ergebnisse ab einem Zeitpunkt werden verfaelscht - die Merkmale der Spiele zu diesem
                  Zeitpunkt muessen gleich bleiben
 7 Zweitrechnung  Merkmale von Stichproben-Spielen ein zweites Mal, auf anderem Weg (ohne laufenden Stand)
 8 Gegenrechnung  ausgewaehlte Zeilen des Tests direkt aus den Rohdaten nachgerechnet
 9 Stand          ist playbook/ergebnisse/backtest.json auf dem Stand der Daten?

Ende mit "ALLES IN ORDNUNG" oder der Liste der Fehler (dann Rueckgabewert 1).
"""
import copy, json, math, os, random, sys
from collections import defaultdict

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import daten, strategien as S, merkmale as M

FEHLER, HINWEISE = [], []


def pruefe(bed, text):
    if not bed:
        FEHLER.append(text)
    return bed


def abschnitt(nr, name, n_vorher, zusatz=''):
    neu = len(FEHLER) - n_vorher
    print(f" {nr} {name:<14} {'in Ordnung' if not neu else str(neu) + ' FEHLER'}{'  ' + zusatz if zusatz else ''}")


# ---------- 1 Katalog ----------

def katalog():
    n0 = len(FEHLER)
    K = S.KATALOG
    pruefe([k['nr'] for k in K] == list(range(1, 61)), "Katalog: Nummern sind nicht 1 bis 60 in Folge")
    for k in K:
        for feld in ('name', 'konzept', 'beispiel', 'tipp', 'umsetzung'):
            pruefe(isinstance(k[feld], str) and k[feld].strip(), f"Katalog Nr. {k['nr']}: {feld} leer")
        pruefe(isinstance(k['bedingungen'], list) and len(k['bedingungen']) >= 2, f"Katalog Nr. {k['nr']}: Bedingungen fehlen")
        pruefe(k['art'] in ('vor', 'live', 'kombi', 'nicht'), f"Katalog Nr. {k['nr']}: Art unbekannt")
        pruefe((k['nr'] in S.REGELN) == (k['art'] in ('vor', 'live')), f"Katalog Nr. {k['nr']}: Art {k['art']} passt nicht zu Regel")
        pruefe(k['gruppe'].endswith(f"({(k['nr'] - 1) // 10 * 10 + 1}–{(k['nr'] - 1) // 10 * 10 + 10})"), f"Katalog Nr. {k['nr']}: falsche Gruppe")
        if k['art'] != 'vor':
            pruefe(k['offen'].strip(), f"Katalog Nr. {k['nr']}: bei Art {k['art']} muss stehen, was offen bleibt")
    for nr, _, bau in S.KOMBIS:
        for b in bau:
            pruefe(b[0] in S.REGELN and b[1] in S.QUOTENFELD, f"Kombi Nr. {nr}: Baustein {b[:2]} unbekannt")
    for nr in list(S.PDF_LIGEN) + [k[0] for k in S.PDF_QUOTE]:
        pruefe(nr in S.REGELN, f"PDF-Ligen/PDF-Quote Nr. {nr}: keine Regel")
    arten = defaultdict(int)
    for k in K:
        arten[k['art']] += 1
    abschnitt(1, 'Katalog', n0, ", ".join(f"{v} × {a}" for a, v in sorted(arten.items())))


# ---------- 2 Vorab-Sicht ----------

def vorab_sicht():
    n0 = len(FEHLER)
    erlaubt = {'id', 'homeID', 'awayID', 'home_name', 'away_name', 'date_unix', 'competition_id', 'game_week',
               'liga', 'land', 'jahr'}
    for feld in S.VORAB:
        pruefe(feld in erlaubt or feld.startswith('odds_'), f"Vorab-Sicht enthaelt {feld}")
    for feld in S.QUOTENFELD.values():
        pruefe(feld in S.VORAB and feld in daten.FELDER, f"Quotenfeld {feld} fehlt in VORAB oder FELDER")
    abschnitt(2, 'Vorab-Sicht', n0, f"{len(S.VORAB)} Felder, kein Ergebnisfeld")


# ---------- Bausteine fuer erfundene Spiele ----------

def spiel(th, ta, hh=0, ha=0, hmin=None, amin=None, **kw):
    m = {'status': 'complete', 'homeGoalCount': th, 'awayGoalCount': ta, 'ht_goals_team_a': hh, 'ht_goals_team_b': ha,
         'homeGoals': [str(x) for x in (hmin or [])], 'awayGoals': [str(x) for x in (amin or [])],
         'goal_timings_recorded': 1 if hmin is not None or amin is not None or th + ta == 0 else -1,
         'team_a_corners': 5, 'team_b_corners': 4, 'team_a_fh_corners': 2, 'team_b_fh_corners': 2,
         'corner_timings_recorded': 1, 'team_a_cards_num': 2, 'team_b_cards_num': 2, 'team_a_cards_0_10_min': 0,
         'team_b_cards_0_10_min': 0, 'card_timings_recorded': 1, 'team_a_penalties_won': 0, 'team_b_penalties_won': 0,
         'pens_recorded': 1}
    m.update(kw)
    return m


def vor(**kw):
    v = {k: 0 for k in S.VORAB}
    v.update(id=1, homeID=10, awayID=20, home_name='Heim', away_name='Gast', liga='Testland Liga', land='Testland',
             jahr=2024, game_week=12, odds_ft_1=2.50, odds_ft_x=3.60, odds_ft_2=2.90)
    v.update(kw)
    return v


def team(**kw):
    t = dict(n=30, fhg=5, o05=8, o15=6, btts=5, tore=1.2, gegentore=1.2, fh2=2, ht00=3, btts_sieg=1, h2_verloren=3,
             traf_h1=3, x1=1, ballbesitz=50.0, ecken_diff=0.0, ungeschlagen5=False, ppg5=1.2, serie_s=0, serie_n=0,
             letzte_diff=0, heim10=4, ausw10=4, ruhe=168.0, europa=None, platz=9, teams=18, gespielt=12, rest=22)
    t.update(kw)
    return t


def merk(h=None, a=None, h2h=None, schiri=None):
    return {'h': team(**(h or {})), 'a': team(**(a or {})), 'h2h': h2h or [], 'schiri': schiri}


# ---------- 3 Abrechnung ----------

def abrechnung():
    n0 = len(FEHLER)
    F = [  # (Markt, Spiel, erwartet)
        ('O05', spiel(0, 0), 'V'), ('O05', spiel(1, 0), 'G'), ('O15', spiel(1, 0), 'V'), ('O15', spiel(1, 1), 'G'),
        ('O25', spiel(2, 0), 'V'), ('O25', spiel(2, 1), 'G'), ('O35', spiel(2, 1), 'V'), ('O35', spiel(3, 1), 'G'),
        ('O45', spiel(2, 2), 'V'), ('O45', spiel(3, 2), 'G'), ('U25', spiel(1, 1), 'G'), ('U25', spiel(2, 1), 'V'),
        ('U35', spiel(2, 1), 'G'), ('U35', spiel(2, 2), 'V'), ('U45', spiel(2, 2), 'G'), ('U45', spiel(4, 1), 'V'),
        ('BTTS', spiel(1, 1), 'G'), ('BTTS', spiel(3, 0), 'V'),
        ('SIEG:h', spiel(2, 1), 'G'), ('SIEG:h', spiel(1, 1), 'V'), ('SIEG:a', spiel(0, 1), 'G'), ('SIEG:a', spiel(2, 1), 'V'),
        ('X', spiel(1, 1), 'G'), ('X', spiel(1, 0), 'V'),
        ('DC:h', spiel(1, 1), 'G'), ('DC:h', spiel(2, 0), 'G'), ('DC:h', spiel(0, 1), 'V'),
        ('DC:a', spiel(0, 0), 'G'), ('DC:a', spiel(0, 2), 'G'), ('DC:a', spiel(1, 0), 'V'),
        ('DC12', spiel(1, 0), 'G'), ('DC12', spiel(0, 3), 'G'), ('DC12', spiel(2, 2), 'V'),
        ('WTN:h', spiel(2, 0), 'G'), ('WTN:h', spiel(2, 1), 'V'), ('WTN:h', spiel(0, 0), 'V'), ('WTN:a', spiel(0, 1), 'G'),
        ('BTTSSIEG:h', spiel(2, 1), 'G'), ('BTTSSIEG:h', spiel(2, 0), 'V'), ('BTTSSIEG:h', spiel(1, 1), 'V'),
        ('BTTSSIEG:a', spiel(1, 3), 'G'), ('BTTSSIEG:a', spiel(3, 1), 'V'),
        ('TEAMO15:h', spiel(2, 3), 'G'), ('TEAMO15:h', spiel(1, 3), 'V'), ('TEAMO25:h', spiel(3, 0), 'G'), ('TEAMO25:h', spiel(2, 0), 'V'),
        ('O25BTTS', spiel(2, 1), 'G'), ('O25BTTS', spiel(3, 0), 'V'), ('O25BTTS', spiel(1, 1), 'V'),
        ('AH+1.5:a', spiel(1, 0), 'G'), ('AH+1.5:a', spiel(2, 0), 'V'), ('AH+1.5:h', spiel(0, 1), 'G'), ('AH+1.5:h', spiel(0, 2), 'V'),
        ('AH+2:a', spiel(1, 0), 'G'), ('AH+2:a', spiel(2, 0), 'P'), ('AH+2:a', spiel(3, 0), 'V'),
        ('AH+1:a', spiel(0, 0), 'G'), ('AH+1:a', spiel(1, 0), 'P'), ('AH+1:a', spiel(2, 0), 'V'), ('AH+1:h', spiel(0, 1), 'P'),
        ('H1O05', spiel(1, 0, 1, 0), 'G'), ('H1O05', spiel(1, 0, 0, 0), 'V'), ('H1O15', spiel(2, 1, 1, 1), 'G'), ('H1O15', spiel(2, 1, 1, 0), 'V'),
        ('H1U05', spiel(2, 1, 0, 0), 'G'), ('H1U05', spiel(2, 1, 0, 1), 'V'),
        ('TRIFFT_H1:h', spiel(1, 0, 1, 0), 'G'), ('TRIFFT_H1:h', spiel(1, 1, 0, 1), 'V'), ('TRIFFT_H1:a', spiel(1, 1, 0, 1), 'G'),
        ('HTFT_FLIP:h', spiel(1, 2, 1, 0), 'G'), ('HTFT_FLIP:h', spiel(1, 1, 1, 0), 'V'), ('HTFT_FLIP:h', spiel(1, 2, 0, 0), 'V'),
        ('HTFT_FLIP:a', spiel(2, 1, 0, 1), 'G'),
        ('HTFT_X1:h', spiel(1, 0, 0, 0), 'G'), ('HTFT_X1:h', spiel(2, 1, 1, 1), 'G'), ('HTFT_X1:h', spiel(2, 0, 1, 0), 'V'),
        ('HTFT_X1:h', spiel(1, 1, 1, 1), 'V'),
        ('H2O05', spiel(1, 0, 0, 0), 'G'), ('H2O05', spiel(1, 0, 1, 0), 'V'), ('H2O15', spiel(2, 1, 1, 0), 'G'), ('H2O15', spiel(1, 1, 1, 0), 'V'),
        ('ECKEN_AH-2.5:h', spiel(0, 0, team_a_corners=7, team_b_corners=4), 'G'),
        ('ECKEN_AH-2.5:h', spiel(0, 0, team_a_corners=6, team_b_corners=4), 'V'),
        ('ECKEN_AH-3.5:h', spiel(0, 0, team_a_corners=8, team_b_corners=4), 'G'),
        ('ECKEN_AH-3.5:h', spiel(0, 0, team_a_corners=7, team_b_corners=4), 'V'),
        ('ECKEN_AH-2.5:h', spiel(0, 0, team_a_corners=-1, team_b_corners=-1), None),
        ('H1ECKEN_O45', spiel(0, 0, team_a_fh_corners=3, team_b_fh_corners=2), 'G'),
        ('H1ECKEN_O45', spiel(0, 0, team_a_fh_corners=2, team_b_fh_corners=2), 'V'),
        ('H1ECKEN_O45', spiel(0, 0, corner_timings_recorded=-1), None),
        ('KARTEN_O45', spiel(0, 0, team_a_cards_num=2, team_b_cards_num=3), 'G'),
        ('KARTEN_O45', spiel(0, 0, team_a_cards_num=2, team_b_cards_num=2), 'V'),
        ('KARTEN_O55', spiel(0, 0, team_a_cards_num=3, team_b_cards_num=3), 'G'),
        ('KARTEN_O55', spiel(0, 0, team_a_cards_num=2, team_b_cards_num=3), 'V'),
        ('KARTEN_O45', spiel(0, 0, team_a_cards_num=-1, team_b_cards_num=-1), None),
        ('MEHRKARTEN:a', spiel(0, 0, team_a_cards_num=1, team_b_cards_num=3), 'G'),
        ('MEHRKARTEN:a', spiel(0, 0, team_a_cards_num=2, team_b_cards_num=2), 'V'),
        ('MEHRKARTEN:h', spiel(0, 0, team_a_cards_num=3, team_b_cards_num=2), 'G'),
        ('ELFER', spiel(1, 0, team_a_penalties_won=1), 'G'), ('ELFER', spiel(1, 0), 'V'), ('ELFER', spiel(1, 0, pens_recorded=-1), None),
        ('TOR_NACH_70', spiel(1, 0, 0, 0, hmin=['71']), 'G'), ('TOR_NACH_70', spiel(1, 0, 0, 0, hmin=['70']), 'V'),
        ('TOR_NACH_70', spiel(1, 1, 1, 0, hmin=['12'], amin=['90+3']), 'G'), ('TOR_NACH_70', spiel(0, 0, hmin=[]), 'V'),
        ('TOR_NACH_70', spiel(1, 0, 1, 0, hmin=['45+2']), 'V'), ('TOR_NACH_70', spiel(1, 0), None),
        ('NAECHSTES_TOR_H2:h', spiel(1, 0, 0, 0, hmin=['60']), 'G'), ('NAECHSTES_TOR_H2:h', spiel(1, 1, 0, 0, hmin=['80'], amin=['60']), 'V'),
        ('NAECHSTES_TOR_H2:h', spiel(0, 0, hmin=[]), 'V'), ('NAECHSTES_TOR_H2:h', spiel(1, 1, 0, 1, hmin=['50'], amin=['45+1']), 'G'),
        ('NAECHSTES_TOR_H2:a', spiel(2, 1, 1, 0, hmin=['10', '88'], amin=['47']), 'G'),
        ('NAECHSTES_TOR_H2:h', spiel(1, 0, 1, 0, hmin=['60']), None),
        ('SIEG:h', {**spiel(2, 0), 'status': 'incomplete'}, None),
        ('SIEG:h', {**spiel(2, 0), 'verlaengerung': True}, None), ('O15', {**spiel(1, 1), 'verlaengerung': True}, None),
        ('NAECHSTES_TOR_H2:h', spiel(1, 1, 0, 0, hmin=['60'], amin=['60']), None),
        ('NAECHSTES_TOR_H2:h', spiel(2, 0, 0, 0, hmin=['60', '60']), 'G'),
        ('TOR_NACH_70', spiel(1, 0, 0, 0, hmin=['93']), 'G'), ('TOR_NACH_70', spiel(1, 0, 0, 0, hmin=['9005']), 'G'),
        ('H1O05', spiel(2, 1, -1, -1), None), ('H2O05', spiel(2, 1, -1, -1), None), ('HTFT_X1:h', spiel(2, 1, -1, -1), None),
    ]
    for markt, m, soll in F:
        ist = S.ergebnis(markt, m)
        pruefe(ist == soll, f"Abrechnung {markt} bei {m['homeGoalCount']}:{m['awayGoalCount']} "
                            f"(HZ {m['ht_goals_team_a']}:{m['ht_goals_team_b']}): {ist} statt {soll}")
    alle = {x[0].partition(':')[0] for x in F}
    for art in S.MARKTNAME:
        if art not in ('SIEG', 'DC', 'WTN', 'X', 'DC12'):
            pruefe(art in alle, f"Abrechnung: Wettart {art} hat keinen Pruef-Fall")
    pruefe(M.minute('45+2') == (45, 2) and M.minute('90+4') == (90, 4) and M.minute("7'") == (7, 0)
           and M.minute('93') == (90, 3) and M.minute('9005') == (90, 5) and M.minute('4502') == (45, 2)
           and M.minute('x') is None, "minute() liest Minuten falsch")
    # daten.bereinige: Verlaengerung, nicht erfasste Halbzeit, unplausible Over-0.5-Quote
    roh = lambda **kw: {**spiel(2, 1, 1, 0, hmin=['30', '105'], amin=['80']), 'game_week': 0, 'odds_ft_over05': 1.05,
                        'odds_ft_over15': 1.30, **kw}
    b = daten.bereinige(roh())
    pruefe(b['verlaengerung'] and (b['homeGoalCount'], b['awayGoalCount']) == (1, 1) and b['homeGoals'] == ['30'],
           f"bereinige: Verlängerung nicht auf 90 Minuten zurückgeführt: {b['homeGoalCount']}:{b['awayGoalCount']}")
    b = daten.bereinige(roh(game_week=12, homeGoals=['30', '93']))
    pruefe(not b['verlaengerung'] and b['homeGoalCount'] == 2, "bereinige: Nachspielzeit eines Ligaspiels als Verlängerung gewertet")
    b = daten.bereinige(roh(game_week=0, homeGoals=['30', '90+6']))
    pruefe(not b['verlaengerung'] and b['homeGoalCount'] == 2, "bereinige: 90+6 als Verlängerung gewertet")
    b = daten.bereinige({**spiel(2, 1, 0, 0), 'game_week': 5})
    pruefe(b['ht_goals_team_a'] == -1 and b['ht_goals_team_b'] == -1, "bereinige: Halbzeit ohne Torminuten bleibt 0:0")
    b = daten.bereinige({**spiel(0, 0, 0, 0), 'goal_timings_recorded': -1, 'game_week': 5})
    pruefe(b['ht_goals_team_a'] == 0, "bereinige: 0:0-Spiel verliert seinen Halbzeitstand")
    b = daten.bereinige(roh(game_week=3, homeGoals=['30', '70'], odds_ft_over05=1.40, odds_ft_over15=1.30))
    pruefe(b['odds_ft_over05'] == 0 and b['odds_ft_over15'] == 1.30, "bereinige: Over-0.5-Quote über der Over-1.5-Quote bleibt stehen")
    b = daten.bereinige(roh(game_week=3, homeGoals=['30', '70']))
    pruefe(b['odds_ft_over05'] == 1.05, "bereinige: plausible Over-0.5-Quote gelöscht")
    abschnitt(3, 'Abrechnung', n0, f"{len(F)} Fälle, {len(S.MARKTNAME)} Wettarten")


# ---------- 4 Regeln ----------

def regeln():
    n0 = len(FEHLER)
    v = vor
    hf = dict(odds_ft_1=1.40, odds_ft_x=4.80, odds_ft_2=7.50)       # starker Heimfavorit
    af = dict(odds_ft_1=7.00, odds_ft_x=4.60, odds_ft_2=1.45)       # starker Auswaertsfavorit
    b = lambda **kw: merk(h=kw, a=kw)
    F = [  # (Nr., Vorab, Merkmale, Spiel, erwartete Wetten)
        (1, v(odds_1st_half_over05=1.30), b(fhg=8), None, [('', 'H1O05')]),
        (1, v(odds_1st_half_over05=1.35), b(fhg=8), None, []),
        (1, v(odds_1st_half_over05=1.30), merk(h={'fhg': 8}, a={'fhg': 7}), None, []),
        (1, v(odds_1st_half_over05=1.30), merk(h={'fhg': None}, a={'fhg': 9}), None, []),
        (2, v(**hf), merk(), spiel(0, 1, 0, 0, amin=['85']), [('', 'TOR_NACH_70')]),
        (2, v(**hf), merk(), spiel(1, 2, 0, 1, hmin=['80'], amin=['30', '90']), [('', 'TOR_NACH_70')]),
        (2, v(**hf), merk(), spiel(1, 0, 1, 0, hmin=['30']), []),
        (2, v(**hf), merk(), spiel(1, 1, 1, 1, hmin=['30'], amin=['40']), []),
        (3, v(odds_ft_over15=1.25), b(o15=9), None, [('', 'O15')]),
        (3, v(odds_ft_over15=1.30), b(o15=10), None, []),
        (3, v(odds_ft_over15=1.25), b(o15=8), None, []),
        (4, v(odds_btts_yes=1.60), b(), None, [('nur Quote', 'BTTS')]),
        (4, v(odds_btts_yes=1.85), b(tore=1.5, gegentore=1.5), None, [('nur Quote', 'BTTS'), ('mit Angriff und Abwehr', 'BTTS')]),
        (4, v(odds_btts_yes=1.86), b(tore=2.0, gegentore=2.0), None, []),
        (4, v(odds_btts_yes=1.70, **hf), b(tore=2.0, gegentore=2.0), None, []),
        (5, v(**hf), merk(h={'btts_sieg': 4}), None, [('', 'BTTSSIEG:h')]),
        (5, v(**hf), merk(h={'btts_sieg': 3}), None, []),
        (5, v(**af), merk(a={'btts_sieg': 6}), None, []),
        (7, v(), merk(), spiel(1, 0, 0, 0, hmin=['60']), [('', 'H2O05')]),
        (7, v(), merk(), spiel(1, 0, 1, 0, hmin=['20']), []),
        (7, v(odds_ft_1=3.0, odds_ft_2=2.2), merk(), spiel(1, 0, 0, 0, hmin=['60']), []),
        (9, v(**hf), merk(h={'ppg5': 2.0, 'tore': 1.5}), None, [('', 'TEAMO15:h'), ('', 'TEAMO25:h')]),
        (9, v(**hf), merk(h={'ppg5': 1.8, 'tore': 2.5}), None, []),
        (9, v(odds_ft_1=1.55, odds_ft_2=6.0), merk(h={'ppg5': 3.0, 'tore': 2.5}), None, []),
        (10, v(**af), merk(h={'traf_h1': 5}), None, [('Außenseiter zu Hause', 'TRIFFT_H1:h')]),
        (10, v(**af), merk(h={'traf_h1': 4}, a={'traf_h1': 9}), None, []),
        (10, v(**hf), merk(a={'traf_h1': 5}), None, [('Außenseiter auswärts', 'TRIFFT_H1:a')]),
        (10, v(**hf), merk(a={'traf_h1': 4}, h={'traf_h1': 9}), None, []),
        (10, v(), merk(a={'traf_h1': 9}, h={'traf_h1': 9}), None, []),
        (10, v(**af), merk(h={'traf_h1': None}), None, []),
        (11, v(odds_ft_x=2.80), merk(), None, [('', 'X')]), (11, v(odds_ft_x=3.50), merk(), None, [('', 'X')]),
        (11, v(odds_ft_x=3.51), merk(), None, []), (11, v(odds_ft_x=2.79), merk(), None, []),
        (12, v(), merk(), spiel(2, 1, 0, 1, hmin=['70', '80'], amin=['20']), [('jeder Favorit', 'SIEG:h')]),
        (12, v(**hf), merk(), spiel(0, 1, 0, 1, amin=['60']), [('jeder Favorit', 'SIEG:h'), ('starker Favorit', 'SIEG:h')]),
        (12, v(**hf), merk(), spiel(0, 1, 0, 0, amin=['61']), []),
        (12, v(**af), merk(), spiel(1, 0, 1, 0, hmin=['5']), [('jeder Favorit', 'SIEG:a'), ('starker Favorit', 'SIEG:a')]),
        (13, v(**hf), merk(), None, [('', 'AH+1.5:a'), ('', 'AH+2:a')]),
        (13, v(**af), merk(), None, [('', 'AH+1.5:h'), ('', 'AH+2:h')]),
        (13, v(), merk(), None, []),
        (14, v(), merk(h={'h2_verloren': 5}), None, [('', 'HTFT_FLIP:h')]),
        (14, v(), merk(h={'h2_verloren': 4}, a={'h2_verloren': 7}), None, [('', 'HTFT_FLIP:a')]),
        (14, v(), merk(), None, []),
        (15, v(), merk(h={'heim10': 7}), None, [('', 'SIEG:h')]), (15, v(), merk(h={'heim10': 6}), None, []),
        (15, v(), merk(h={'heim10': None}), None, []),
        (16, v(), merk(a={'ausw10': 2}), None, [('', 'DC:h'), ('', 'TEAMO15:h')]),
        (16, v(), merk(a={'ausw10': 0}), None, [('', 'DC:h'), ('', 'TEAMO15:h')]),
        (16, v(), merk(a={'ausw10': 3}), None, []), (16, v(), merk(a={'ausw10': None}), None, []),
        (17, v(), merk(h={'letzte_diff': -3}), None, [('', 'SIEG:h')]),
        (17, v(), merk(h={'letzte_diff': -2}), None, []),
        (17, v(), merk(a={'letzte_diff': -4}), None, []),
        (17, v(**af), merk(a={'letzte_diff': -4}), None, [('', 'SIEG:a')]),
        (18, v(odds_doublechance_x2=1.50), merk(), None, [('', 'DC:a')]),
        (18, v(odds_doublechance_x2=1.71), merk(), None, []),
        (18, v(odds_doublechance_1x=1.25, **af), merk(), None, [('', 'DC:h')]),
        (18, v(odds_doublechance_1x=1.50), merk(), None, []),
        (19, v(odds_ft_over25=1.55, **hf), merk(), None, [('', 'DC12')]),
        (19, v(odds_ft_over25=1.60, **hf), merk(), None, []), (19, v(odds_ft_over25=1.50), merk(), None, []),
        (22, v(), merk(), spiel(0, 0, team_a_fh_corners=4, team_b_fh_corners=3), [('', 'H2O05')]),
        (22, v(), merk(), spiel(0, 0, team_a_fh_corners=3, team_b_fh_corners=3), []),
        (25, v(), merk(), spiel(1, 0, 1, 0, hmin=['10']), [('', 'U35'), ('', 'U45')]),
        (25, v(), merk(), spiel(1, 0, 1, 0, hmin=['11']), []), (25, v(), merk(), spiel(0, 0, hmin=[]), []),
        (26, v(), merk(), spiel(2, 0, 2, 0, hmin=['5', '25']), [('', 'U45')]),
        (26, v(), merk(), spiel(2, 0, 2, 0, hmin=['5', '26']), []),
        (26, v(), merk(), spiel(1, 1, 1, 1, hmin=['5'], amin=['9']), []),
        (30, v(), merk(), spiel(2, 0, 0, 0, hmin=['50', '60']), [('', 'H2O15')]),
        (30, v(), merk(), spiel(2, 0, 1, 0, hmin=['40', '60']), []),
        (31, v(**hf), merk(h={'ballbesitz': 65.0}), None, [('', 'H1ECKEN_O45')]),
        (31, v(**hf), merk(h={'ballbesitz': 64.9}), None, []), (31, v(), merk(h={'ballbesitz': 70.0}), None, []),
        (33, v(**hf), merk(h={'ecken_diff': 3.5}), None, [('', 'ECKEN_AH-2.5:h'), ('', 'ECKEN_AH-3.5:h')]),
        (33, v(**hf), merk(h={'ecken_diff': 3.4}), None, []), (33, v(**hf), merk(h={'ecken_diff': None}), None, []),
        (35, v(), merk(schiri={'n': 10, 'gelb': 5.5, 'n_elfer': 10, 'elfer': 0.1}), None, [('', 'KARTEN_O45'), ('', 'KARTEN_O55')]),
        (35, v(), merk(schiri={'n': 9, 'gelb': 6.5, 'n_elfer': 9, 'elfer': 0.1}), None, []),
        (35, v(), merk(schiri={'n': 40, 'gelb': 5.4, 'n_elfer': 40, 'elfer': 0.1}), None, []),
        (35, v(), merk(), None, []),
        (36, v(**hf), merk(), None, [('', 'MEHRKARTEN:a')]), (36, v(**af), merk(), None, []), (36, v(), merk(), None, []),
        (39, v(), merk(), spiel(0, 0, team_a_cards_0_10_min=1), [('', 'KARTEN_O45'), ('', 'KARTEN_O55')]),
        (39, v(), merk(), spiel(0, 0), []), (39, v(), merk(), spiel(0, 0, team_b_cards_0_10_min=1, card_timings_recorded=-1), []),
        (41, v(odds_ft_over15=1.20), b(o15=9), None, [('', 'O15')]),
        (41, v(odds_ft_over15=1.35), b(o15=9), None, [('', 'O15')]),
        (41, v(odds_ft_over15=1.19), b(o15=10), None, []), (41, v(odds_ft_over15=1.36), b(o15=10), None, []),
        (41, v(odds_ft_over15=1.30), b(o15=8), None, []),
        (42, v(odds_btts_yes=1.90), b(btts=7), None, [('', 'BTTS')]),
        (42, v(odds_btts_yes=1.91), b(btts=7), None, []), (42, v(odds_btts_yes=1.70), merk(h={'btts': 7}, a={'btts': 6}), None, []),
        (43, v(odds_ft_x=3.00), merk(), None, [('', 'X')]), (43, v(odds_ft_x=3.40), merk(), None, [('', 'X')]),
        (43, v(odds_ft_x=2.99), merk(), None, []), (43, v(odds_ft_x=3.41), merk(), None, []),
        (44, v(odds_ft_1=1.50, odds_ft_2=5.00), merk(a={'ungeschlagen5': True}), None, [('', 'DC:a'), ('', 'AH+1:a')]),
        (44, v(odds_ft_1=1.50, odds_ft_2=4.99), merk(a={'ungeschlagen5': True}), None, []),
        (44, v(odds_ft_1=1.50, odds_ft_2=6.00), merk(h={'ungeschlagen5': True}), None, []),
        (45, v(liga='Netherlands Eredivisie'), merk(), None, [('Eredivisie', 'O25')]),
        (45, v(liga='France Ligue 1'), merk(), None, [('Ligue 1', 'U25')]),
        (45, v(liga='France Ligue 2'), merk(), None, []), (45, v(liga='Netherlands Eerste Divisie'), merk(), None, []),
        (45, v(liga='Brazil Serie A'), merk(), None, [('Brasilien Serie A', 'KARTEN_O45'), ('Brasilien Serie A', 'KARTEN_O55')]),
        (46, v(), merk(h={'ruhe': 71.0}, a={'ruhe': 72.0}), None, [('unter 3 Tage Pause', 'SIEG:a')]),
        (46, v(), merk(h={'ruhe': 100.0}, a={'ruhe': 60.0}), None, [('unter 3 Tage Pause', 'SIEG:h')]),
        (46, v(), merk(h={'ruhe': 60.0}, a={'ruhe': 60.0}), None, []),
        (46, v(), merk(a={'europa': 120.0}), None, [('Europapokal, dann auswärts', 'SIEG:h')]),
        (46, v(), merk(a={'europa': 121.0}), None, []), (46, v(), merk(h={'europa': 90.0}, a={'europa': 90.0}), None, []),
        (46, v(), merk(h={'europa': 90.0}), None, []),
        (47, v(), merk(h={'serie_s': 4}), None, [('4+ Siege in Serie', 'SIEG:h')]),
        (47, v(), merk(h={'serie_s': 3}), None, []), (47, v(), merk(h={'serie_s': 5}, a={'serie_s': 4}), None, []),
        (47, v(), merk(a={'serie_n': 4}), None, [('gegen 4+ Niederlagen in Serie', 'SIEG:h')]),
        (47, v(), merk(h={'serie_n': 6}), None, [('gegen 4+ Niederlagen in Serie', 'SIEG:a')]),
        (47, v(), merk(h={'serie_n': 4}, a={'serie_n': 4}), None, []),
        (48, v(), merk(h2h=[10, 10, 0, 10, 10]), None, [('', 'SIEG:h')]),
        (48, v(), merk(h2h=[20, 20, 20, 10, 20]), None, [('', 'SIEG:a')]),
        (48, v(), merk(h2h=[10, 10, 0, 20, 10]), None, []), (48, v(), merk(h2h=[10, 10, 10, 10]), None, []),
        (49, v(game_week=6, **hf), merk(), None, [('Favorit auf Sieg (zum Vergleich)', 'SIEG:h'), ('Over 1.5 statt Sieg', 'O15')]),
        (49, v(game_week=7, **hf), merk(), None, []), (49, v(game_week=2), merk(), None, []),
        (50, v(), merk(h={'platz': 16, 'rest': 4, 'gespielt': 30}, a={'platz': 9, 'gespielt': 30, 'rest': 4}), None, [('', 'SIEG:h')]),
        (50, v(), merk(h={'platz': 9, 'rest': 4, 'gespielt': 30}, a={'platz': 2, 'gespielt': 30, 'rest': 4}), None, [('', 'SIEG:a')]),
        (50, v(), merk(h={'platz': 16, 'rest': 7, 'gespielt': 27}, a={'platz': 9, 'gespielt': 27, 'rest': 7}), None, []),
        (50, v(), merk(h={'platz': 16, 'rest': 4, 'gespielt': 30}, a={'platz': 5, 'gespielt': 30, 'rest': 4}), None, []),
        (50, v(), merk(h={'platz': 13, 'rest': 4, 'gespielt': 30}, a={'platz': 9, 'gespielt': 30, 'rest': 4}), None, []),
        (51, v(**hf), merk(h={'x1': 3}), None, [('', 'HTFT_X1:h')]), (51, v(**hf), merk(h={'x1': 2}), None, []),
        (51, v(), merk(h={'x1': 5}), None, []),
        (52, v(odds_ft_over05=1.04), b(o05=9), None, [('', 'O05')]), (52, v(odds_ft_over05=1.04), b(o05=8), None, []),
        (52, v(), b(o05=10), None, []),
        (53, v(**hf), merk(), spiel(1, 0, 0, 0, hmin=['70']), [('', 'NAECHSTES_TOR_H2:h')]),
        (53, v(**hf), merk(), spiel(0, 1, 0, 1, amin=['20']), [('', 'NAECHSTES_TOR_H2:h')]),
        (53, v(**hf), merk(), spiel(1, 0, 1, 0, hmin=['20']), []), (53, v(), merk(), spiel(1, 0, 0, 0, hmin=['70']), []),
        (53, v(**af), merk(), spiel(1, 0, 1, 0, hmin=['20']), [('', 'NAECHSTES_TOR_H2:a')]),
        (54, v(), b(fh2=5), None, [('Angriffsteams', 'H1O15')]), (54, v(), b(ht00=5), None, [('defensive Teams', 'H1U05')]),
        (54, v(), b(fh2=4, ht00=4), None, []),
        (55, v(), merk(), spiel(1, 0, 1, 0, hmin=['3']), [('', 'O35'), ('', 'O45')]),
        (55, v(), merk(), spiel(1, 0, 1, 0, hmin=['30']), []),
        (56, v(odds_ft_1=2.20, odds_ft_2=3.00), merk(a={'tore': 1.5}), None, [('', 'BTTSSIEG:a')]),
        (56, v(odds_ft_1=2.20, odds_ft_2=2.99), merk(a={'tore': 2.0}), None, []),
        (56, v(odds_ft_1=2.20, odds_ft_2=3.50), merk(a={'tore': 1.4}, h={'tore': 2.0}), None, []),
        (57, v(**hf), merk(a={'platz': 16, 'gespielt': 8}), None, [('', 'WTN:h')]),
        (57, v(**hf), merk(a={'platz': 15, 'gespielt': 20}), None, []),
        (57, v(**hf), merk(a={'platz': 18, 'gespielt': 7}), None, []), (57, v(), merk(a={'platz': 18}), None, []),
        (58, v(), merk(schiri={'n': 20, 'gelb': 4.0, 'n_elfer': 10, 'elfer': 0.3}), None, [('', 'ELFER')]),
        (58, v(), merk(schiri={'n': 20, 'gelb': 4.0, 'n_elfer': 10, 'elfer': 0.29}), None, []),
        (58, v(), merk(schiri={'n': 20, 'gelb': 4.0, 'n_elfer': 9, 'elfer': 0.5}), None, []),
        (59, v(), b(tore=1.5), None, [('', 'O25BTTS'), ('Einzelmarkt', 'O25'), ('Einzelmarkt', 'BTTS')]),
        (59, v(), merk(h={'tore': 1.5}, a={'tore': 1.4}), None, []),
    ]
    geprueft = defaultdict(lambda: [0, 0])
    for nr, vv, ff, mm, soll in F:
        try:
            ist = S.REGELN[nr](vv, ff, mm)
        except Exception as e:
            ist = f"Abbruch: {type(e).__name__} {e}"
        pruefe(ist == soll, f"Regel {nr}: {ist} statt {soll}")
        geprueft[nr][0 if soll else 1] += 1
    for nr in S.REGELN:
        pruefe(geprueft[nr][0] >= 1 and geprueft[nr][1] >= 1, f"Regel {nr}: es fehlt ein Fall mit oder ohne Auslösung")
    abschnitt(4, 'Regeln', n0, f"{len(F)} Fälle für {len(S.REGELN)} Regeln")


# ---------- 5 Daten ----------

def datenlage(spiele):
    n0 = len(FEHLER)
    ids = defaultdict(int)
    n = tor = ht = marge = flag = ht_fehlt = verl = 0
    for m in spiele:
        ids[m['id']] += 1
        if m['status'] != 'complete' or not m['wetten']:
            continue
        n += 1
        th, ta = m['homeGoalCount'], m['awayGoalCount']
        if m.get('goal_timings_recorded') == 1 and len(m['homeGoals'] or []) + len(m['awayGoals'] or []) != th + ta:
            tor += 1
        hh, ha = m.get('ht_goals_team_a'), m.get('ht_goals_team_b')
        verl += bool(m.get('verlaengerung'))
        if not (M.erfasst(hh) and M.erfasst(ha)):
            ht_fehlt += 1
        elif (hh > th or ha > ta) and not m.get('verlaengerung'):
            ht += 1
        q = [m.get('odds_ft_1'), m.get('odds_ft_x'), m.get('odds_ft_2')]
        if all(S.gut(x) for x in q) and not 0.98 <= sum(1 / x for x in q) <= 1.25:
            marge += 1
        for markt, feld in (('O05', 'over05'), ('O15', 'over15'), ('O25', 'over25'), ('O35', 'over35'), ('O45', 'over45'), ('BTTS', 'btts')):
            if m.get(feld) is not None and not m.get('verlaengerung') and (S.ergebnis(markt, m) == 'G') != bool(m[feld]):
                flag += 1
    pruefe(max(ids.values()) == 1, "Daten: ein Spiel kommt doppelt vor")
    pruefe(flag == 0, f"Daten: Abrechnung Over/BTTS weicht in {flag} Fällen von den Kennzeichen der Quelle ab")
    pruefe(tor <= n * 0.005, f"Daten: bei {tor} Spielen passen Torminuten und Torzahl nicht zusammen")
    pruefe(ht <= n * 0.005, f"Daten: bei {ht} Spielen liegt der Halbzeitstand über dem Endstand")
    pruefe(ht_fehlt <= n * 0.01, f"Daten: bei {ht_fehlt} Spielen ist der Halbzeitstand nicht erfasst")
    pruefe(marge <= n * 0.01, f"Daten: bei {marge} Spielen sind die 1X2-Quoten unplausibel")
    abschnitt(5, 'Daten', n0, f"{n} beendete Ligaspiele; Torminuten ≠ Tore: {tor}, Halbzeit unstimmig: {ht}, "
                              f"Halbzeit nicht erfasst: {ht_fehlt}, mit Verlängerung (nicht gewertet): {verl}, "
                              f"1X2-Quoten unplausibel: {marge}, Over/BTTS gegen Quelle: {flag} Abweichungen")


# ---------- 6 Zukunftstest ----------

def verfaelscht(m):
    x = dict(m)
    if x['status'] == 'complete':
        x['homeGoalCount'], x['awayGoalCount'] = m['awayGoalCount'] + 2, m['homeGoalCount'] + 1
        x['ht_goals_team_a'], x['ht_goals_team_b'] = 1, 1
        x['homeGoals'], x['awayGoals'] = ['3'] * x['homeGoalCount'], ['4'] * x['awayGoalCount']
        for a, b in (('team_a_corners', 'team_b_corners'), ('team_a_possession', 'team_b_possession'),
                     ('team_a_yellow_cards', 'team_b_yellow_cards'), ('team_a_penalties_won', 'team_b_penalties_won')):
            x[a], x[b] = 9, 1
    return x


def zukunft(spiele, schnitte=6):
    n0 = len(FEHLER)
    zahl = defaultdict(int)
    for m in spiele:
        if m['wetten'] and m['jahr'] >= 2023 and m['status'] == 'complete':
            zahl[m['date_unix']] += 1
    zeiten = sorted(sorted(zahl, key=lambda t: -zahl[t])[:schnitte])
    echt = {}
    fenster = lambda t: any(T <= t < T + 9000 for T in zeiten)      # 9000 s: so lange gilt ein Ergebnis als unbekannt
    for m, f in M.durchlauf(spiele):
        if fenster(m['date_unix']):
            echt[m['id']] = f
        if m['date_unix'] >= zeiten[-1] + 9000:
            break
    geprueft = 0
    for T in zeiten:
        falsch = [verfaelscht(m) if m['date_unix'] >= T else m for m in spiele]
        for m, f in M.durchlauf(falsch):
            if m['date_unix'] >= T + 9000:
                break
            if m['date_unix'] >= T:
                geprueft += 1
                pruefe(f == echt[m['id']], f"Zukunftstest: Merkmale von Spiel {m['id']} ändern sich, wenn spätere Ergebnisse verfälscht werden")
    abschnitt(6, 'Zukunftstest', n0, f"{geprueft} Spiele an {len(zeiten)} Zeitpunkten")


# ---------- 7 Zweitrechnung der Merkmale ----------

def zweitrechnung(spiele, stichprobe=400):
    n0 = len(FEHLER)
    liga = [m for m in spiele if m['wetten'] and m['status'] == 'complete']
    je_team, je_eu, je_saison = defaultdict(list), defaultdict(list), defaultdict(list)
    for m in spiele:
        if m['status'] != 'complete':
            continue
        for tid in (m['homeID'], m['awayID']):
            (je_team if m['wetten'] else je_eu)[tid].append(m)
        if m['wetten']:
            je_saison[m['competition_id']].append(m)
    plan, angesetzt = defaultdict(set), defaultdict(lambda: defaultdict(int))
    for m in spiele:
        if m['wetten'] and m['status'] in ('complete', 'incomplete'):
            plan[m['competition_id']] |= {m['homeID'], m['awayID']}
            angesetzt[m['competition_id']][m['homeID']] += 1
            angesetzt[m['competition_id']][m['awayID']] += 1
    bekannt = lambda x, t: x['date_unix'] + 9000 <= t      # Ergebnis gilt 2,5 Stunden nach dem Anstoss als bekannt
    echt = {m['id']: f for m, f in M.durchlauf(spiele)}
    random.seed(7)
    probe = random.sample([m for m in liga if m['jahr'] >= 2023], stichprobe)

    def sicht(m, tid):                 # das Spiel aus Sicht eines Teams: (eigene Tore, Gegentore, HZ eigen, HZ Gegner, Heim?)
        ha, hb = m.get('ht_goals_team_a'), m.get('ht_goals_team_b')
        if ha is None or hb is None or ha < 0 or hb < 0:
            ha = hb = None             # Halbzeit nicht erfasst
        if m['homeID'] == tid:
            return m['homeGoalCount'], m['awayGoalCount'], ha, hb, True
        return m['awayGoalCount'], m['homeGoalCount'], hb, ha, False

    n_werte = 0
    for m in probe:
        t, f = m['date_unix'], echt[m['id']]
        for seite, tid in (('h', m['homeID']), ('a', m['awayID'])):
            davor = [sicht(x, tid) for x in je_team[tid] if bekannt(x, t)]
            soll = {'n': len(davor)}
            if len(davor) >= 10:
                L = davor[-10:]
                soll.update(o05=len([1 for s in L if s[0] + s[1] > 0]),
                            o15=len([1 for s in L if s[0] + s[1] > 1]), btts=len([1 for s in L if min(s[0], s[1]) > 0]),
                            tore=sum(s[0] for s in L) / 10, gegentore=sum(s[1] for s in L) / 10,
                            btts_sieg=len([1 for s in L if s[0] > s[1] and s[1] > 0]))
                if not [1 for s in L if s[2] is None]:
                    soll.update(fhg=len([1 for s in L if s[2] + s[3] > 0]), fh2=len([1 for s in L if s[2] + s[3] > 1]),
                                ht00=len([1 for s in L if s[2] == 0 and s[3] == 0]),
                                h2_verloren=len([1 for s in L if (s[0] - s[2]) < (s[1] - s[3])]),
                                traf_h1=len([1 for s in L if s[2] > 0]), x1=len([1 for s in L if s[2] == s[3] and s[0] > s[1]]))
                else:
                    soll.update(fhg=None, fh2=None, ht00=None, h2_verloren=None, traf_h1=None, x1=None)
            if len(davor) >= 5:
                soll['ungeschlagen5'] = not any(s[0] < s[1] for s in davor[-5:])
                soll['ppg5'] = sum({True: 3}.get(s[0] > s[1], 1 if s[0] == s[1] else 0) for s in davor[-5:]) / 5
            ss = sn = 0
            while ss < len(davor) and davor[-1 - ss][0] > davor[-1 - ss][1]:
                ss += 1
            while sn < len(davor) and davor[-1 - sn][0] < davor[-1 - sn][1]:
                sn += 1
            soll.update(serie_s=ss, serie_n=sn, letzte_diff=(davor[-1][0] - davor[-1][1]) if davor else None)
            hsp, asp = [s for s in davor if s[4]], [s for s in davor if not s[4]]
            soll['heim10'] = len([1 for s in hsp[-10:] if s[0] > s[1]]) if len(hsp) >= 10 else None
            soll['ausw10'] = len([1 for s in asp[-10:] if s[0] > s[1]]) if len(asp) >= 10 else None
            zeiten = [x['date_unix'] for x in je_team[tid] + je_eu[tid] if bekannt(x, t)]
            soll['ruhe'] = (t - max(zeiten)) / 3600 if zeiten else None
            zeu = [x['date_unix'] for x in je_eu[tid] if bekannt(x, t)]
            soll['europa'] = (t - max(zeu)) / 3600 if zeu else None
            pk = defaultdict(lambda: [0, 0, 0])
            gespielt = 0
            for x in je_saison[m['competition_id']]:
                if not bekannt(x, t):
                    continue
                for a, b, ta_, tb_ in ((x['homeID'], x['awayID'], x['homeGoalCount'], x['awayGoalCount']),
                                       (x['awayID'], x['homeID'], x['awayGoalCount'], x['homeGoalCount'])):
                    pk[a][0] += 3 if ta_ > tb_ else 1 if ta_ == tb_ else 0
                    pk[a][1] += ta_ - tb_
                    pk[a][2] += ta_
                    gespielt += a == tid
            teams = plan[m['competition_id']] | set(pk)
            soll['platz'] = 1 + len([1 for x in teams if x != tid and tuple(pk[x]) > tuple(pk[tid])])
            soll['teams'], soll['gespielt'] = len(teams), gespielt
            soll['rest'] = sorted(angesetzt[m['competition_id']].values())[0] - gespielt
            for k, w in soll.items():
                n_werte += 1
                ist = f[seite].get(k)
                gleich = ist == w or (isinstance(w, float) and ist is not None and abs(ist - w) < 1e-9)
                pruefe(gleich, f"Zweitrechnung Spiel {m['id']} {seite} {k}: Programm {ist}, Zweitrechnung {w}")
        paar = {m['homeID'], m['awayID']}
        duelle = [x for x in liga if bekannt(x, t) and {x['homeID'], x['awayID']} == paar][-5:]
        soll = [x['homeID'] if x['homeGoalCount'] > x['awayGoalCount'] else x['awayID'] if x['awayGoalCount'] > x['homeGoalCount'] else 0 for x in duelle]
        n_werte += 1
        pruefe(f['h2h'] == soll, f"Zweitrechnung Spiel {m['id']} direkter Vergleich: Programm {f['h2h']}, Zweitrechnung {soll}")
        rid = m.get('refereeID')
        if M.erfasst(rid) and rid:
            vorher = [x for x in liga if x.get('refereeID') == rid and bekannt(x, t)]
            g = [x['team_a_yellow_cards'] + x['team_b_yellow_cards'] for x in vorher
                 if M.erfasst(x.get('team_a_yellow_cards')) and M.erfasst(x.get('team_b_yellow_cards'))]
            e = [x['team_a_penalties_won'] + x['team_b_penalties_won'] for x in vorher
                 if x.get('pens_recorded') == 1 and M.erfasst(x.get('team_a_penalties_won'))]
            r = f['schiri']
            n_werte += 1
            if not vorher:
                pruefe(r is None or (r['n'] == 0 and r['n_elfer'] == 0), f"Zweitrechnung Spiel {m['id']}: Schiedsrichter ohne Vorspiele hat Werte")
            else:
                ok = r and r['n'] == len(g) and r['n_elfer'] == len(e) and \
                     (not g or abs(r['gelb'] - sum(g) / len(g)) < 1e-9) and (not e or abs(r['elfer'] - sum(e) / len(e)) < 1e-9)
                pruefe(ok, f"Zweitrechnung Spiel {m['id']} Schiedsrichter: Programm {r}, Zweitrechnung {len(g)} Spiele")
    abschnitt(7, 'Zweitrechnung', n0, f"{stichprobe} Spiele, {n_werte} Werte verglichen")


# ---------- 8 Gegenrechnung des Tests, 9 Stand ----------

def gegenrechnung(spiele):
    import backtest as B
    n0 = len(FEHLER)
    A = B.auswertung(spiele)
    Z = {(z['nr'], z['variante'], z['markt'], z['ligen']): z for z in A['zeilen']}
    test = [m for m in spiele if m['wetten'] and m['status'] == 'complete' and m['jahr'] >= B.TEST_AB
            and not m.get('verlaengerung')]     # Spiele mit Verlaengerung wertet der Test nicht

    def direkt(wahl, feld, gewonnen):
        r = [(m[feld] - 1) if gewonnen(m) else -1.0 for m in test if wahl(m) and (m.get(feld) or 0) > 1]
        return len(r), sum(r) / len(r) if r else None

    remis = lambda m: m['homeGoalCount'] == m['awayGoalCount']
    F = [
        ((11, '', 'X', 'alle Ligen'), direkt(lambda m: 2.80 <= (m.get('odds_ft_x') or 0) <= 3.50, 'odds_ft_x', remis)),
        ((43, '', 'X', 'alle Ligen'), direkt(lambda m: 3.00 <= (m.get('odds_ft_x') or 0) <= 3.40, 'odds_ft_x', remis)),
        ((43, '', 'X', 'PDF-Ligen'), direkt(lambda m: 3.00 <= (m.get('odds_ft_x') or 0) <= 3.40 and m['liga'] in ('Italy Serie A', 'France Ligue 1'), 'odds_ft_x', remis)),
        ((45, 'Eredivisie', 'O25', 'alle Ligen'), direkt(lambda m: m['liga'] == 'Netherlands Eredivisie', 'odds_ft_over25', lambda m: m['homeGoalCount'] + m['awayGoalCount'] >= 3)),
        ((45, 'Ligue 1', 'U25', 'alle Ligen'), direkt(lambda m: m['liga'] == 'France Ligue 1', 'odds_ft_under25', lambda m: m['homeGoalCount'] + m['awayGoalCount'] <= 2)),
    ]
    for key, (n, roi) in F:
        z = Z.get(key)
        pruefe(z and z['n'] == n and abs(z['roi'] - roi) < 1e-9,
               f"Gegenrechnung {key}: Test {z and (z['n'], round(z['roi'], 5))}, direkt {(n, roi and round(roi, 5))}")
    n, roi = direkt(lambda m: True, 'odds_ft_x', remis)
    b = A['blind']['X']
    pruefe(b['n'] == n and abs(b['roi'] - roi) < 1e-9, f"Gegenrechnung blind Remis: Test {(b['n'], b['roi'])}, direkt {(n, roi)}")
    # Statistik-Bausteine an Zahlen, die man im Kopf nachrechnen kann
    s = B.mit_quote([(2.0, 'G'), (2.0, 'V'), (3.0, 'G'), (1.5, 'P')])
    pruefe(s['n'] == 4 and abs(s['roi'] - 0.5) < 1e-12 and abs(s['treffer'] - 0.5) < 1e-12 and abs(s['quote'] - 2.125) < 1e-12,
           f"mit_quote rechnet falsch: {s}")
    lo, hi = B.wilson(50, 100)
    pruefe(abs(lo - 0.4038) < 0.0005 and abs(hi - 0.5962) < 0.0005, f"Wilson-Bereich falsch: {lo}, {hi}")
    o = B.zeile_ohne([('G', 2023), ('V', 2023), ('P', 2025), ('G', 2025)], (2.0, 3.0))
    pruefe(abs(o['treffer'] - 2 / 3) < 1e-12 and abs(o['zurueck'] - 0.25) < 1e-12 and abs(o['noetig'] - 1.5) < 1e-12
           and abs(o['pdf_roi'][0] - 0.25) < 1e-12 and abs(o['pdf_roi'][1] - 0.75) < 1e-12, f"zeile_ohne rechnet falsch: {o}")
    ja = {'n': 200, 'roi': 0.02}
    pruefe(B.einstufung({'von': 0.01}, ja, ja) == 'bestätigt' and B.einstufung({'von': -0.01}, ja, ja) == 'Beobachtung'
           and B.einstufung({'von': 0.01}, ja, {'n': 200, 'roi': -0.01}) == 'nicht bestätigt'
           and B.einstufung({'von': 0.01}, ja, {'n': 99, 'roi': 0.5}) == 'zu wenige Fälle', "Einstufung weicht von der Festlegung ab")
    w = lambda i, tag, q, e, nr=41, markt='O15': {'nr': nr, 'variante': '', 'markt': markt, 'q': q, 'e': e, 'tag': tag, 't': i, 'id': i, 'jahr': 2024}
    alle = [w(1, 'a', 1.2, 'G'), w(2, 'a', 1.3, 'G'), w(3, 'a', 1.25, 'G'), w(4, 'a', 1.3, 'V'), w(5, 'b', 1.2, 'G'), w(6, 'b', 1.2, 'G')]
    k = {(nr, name): s for nr, name, s in B.kombis(alle)}[(41, '3 Spiele')]
    pruefe(len(k) == 1 and abs(k[0][0] - 1.2 * 1.3 * 1.25) < 1e-12 and k[0][1] == 'G', f"Kombi-Bau falsch: {k}")
    abschnitt(8, 'Gegenrechnung', n0, f"{len(F) + 1} Zeilen des Tests direkt aus den Rohdaten nachgerechnet, dazu die Rechenbausteine")

    n0 = len(FEHLER)
    pfad = os.path.join(HIER, 'ergebnisse', 'backtest.json')
    if not os.path.exists(pfad):
        pruefe(False, "playbook/ergebnisse/backtest.json fehlt – backtest.py laufen lassen")
        gleich = False
    else:
        with open(pfad) as f:
            alt = json.load(f)
        kern = lambda X: [(z['nr'], z['variante'], z['markt'], z['ligen'], z['n'], z['status']) for z in X['zeilen']]
        gleich = kern(alt) == kern(A)
        if not gleich:
            HINWEISE.append("backtest.json ist älter als die geladenen Daten (laufende Saisons haben neue Spiele) – "
                            "playbook/backtest.py neu laufen lassen.")
    q = [z for z in A['zeilen'] if z['typ'] == 'quote']
    abschnitt(9, 'Stand', n0, ("backtest.json entspricht den Daten" if gleich else "backtest.json nicht aktuell") +
              f"; {A['spiele']} Spiele, bestätigt: {sum(1 for z in q if z['status'] == 'bestätigt')}, "
              f"Beobachtung: {sum(1 for z in q if z['status'] == 'Beobachtung')}")


if __name__ == '__main__':
    print("Playbook – Prüfung\n")
    katalog()
    vorab_sicht()
    abrechnung()
    regeln()
    if '--schnell' not in sys.argv:
        if not os.path.isdir(daten.ORDNER) or len(os.listdir(daten.ORDNER)) < 10:
            sys.exit("\nDaten fehlen: erst FOOTYSTATS_KEY=\"$APIKEY\" python3 playbook/daten.py")
        spiele = daten.lade(still=True)
        datenlage(spiele)
        zukunft(spiele)
        zweitrechnung(spiele)
        gegenrechnung(spiele)
    print()
    for h in HINWEISE:
        print("Hinweis: " + h)
    if FEHLER:
        print(f"{len(FEHLER)} FEHLER:")
        for f in FEHLER[:60]:
            print("  - " + f)
        sys.exit(1)
    print("ALLES IN ORDNUNG")
