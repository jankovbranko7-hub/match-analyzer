#!/usr/bin/env python3
"""Selbsttest von "Wertwette": prueft, ob das Programm richtig rechnet. Jede Zeile ist eine eigene Pruefung.

    python3 wertwette/selbsttest.py           # alles ausser dem Netz (braucht den Zwischenspeicher)
    FOOTYSTATS_KEY="$APIKEY" python3 wertwette/selbsttest.py --netz   # dazu: eine Saison zweimal frisch laden und vergleichen

Endet mit Code 1, wenn eine Pruefung scheitert. Vor jeder Aenderung am Programm und nach jedem neuen
Pruefbericht laufen lassen.
"""
import copy, math, os, random, sys, tempfile

import backtest, daten, modell, protokoll, regeln

ERGEBNIS = []


def pruefe(name, ok, mehr=''):
    ERGEBNIS.append(bool(ok))
    print(f"{'  ok  ' if ok else 'FEHLER'}  {name}" + (f"  [{mehr}]" if mehr else ''))


def nah(a, b, tol=1e-9):
    return a is not None and b is not None and abs(a - b) <= tol


def spiel(i, h, a, th, ta, zeit, **mehr):
    m = {'id': i, 'homeID': h, 'awayID': a, 'home_name': f"T{h}", 'away_name': f"T{a}", 'status': 'complete',
         'date_unix': zeit, 'homeGoalCount': th, 'awayGoalCount': ta, 'ht_goals_team_a': 0, 'ht_goals_team_b': 0,
         'homeGoals': [], 'awayGoals': [], 'goal_timings_recorded': 0, 'team_a_xg': None, 'team_b_xg': None}
    m.update(mehr)
    return m


# ---------- 1. Wahrscheinlichkeiten ----------

def test_poisson():
    lh, la = 1.5, 1.2
    w = modell.wahrscheinlichkeiten(lh, la, 0.44)
    pruefe("1X2 ergibt zusammen 100 %", nah(w['1'] + w['X'] + w['2'], 1, 1e-9))
    for a, b in (('O15', 'U15'), ('O25', 'U25'), ('O35', 'U35'), ('BJ', 'BN'), ('H1O05', 'H1U05')):
        pruefe(f"{a} + {b} = 100 %", nah(w[a] + w[b], 1, 1e-9))
    # Gegenrechnung mit geschlossenen Formeln (unabhaengig von der Tor-Matrix)
    gesamt = lh + la
    u25 = math.exp(-gesamt) * (1 + gesamt + gesamt ** 2 / 2)
    pruefe("Under 2.5 stimmt mit der Formel für die Torsumme", nah(w['U25'], u25, 1e-6), f"{w['U25']:.6f} / {u25:.6f}")
    bj = (1 - math.exp(-lh)) * (1 - math.exp(-la))
    pruefe("BTTS Ja stimmt mit der Formel", nah(w['BJ'], bj, 1e-6), f"{w['BJ']:.6f} / {bj:.6f}")
    pruefe("1. Halbzeit Under 0.5 stimmt mit der Formel", nah(w['H1U05'], math.exp(-gesamt * 0.44), 1e-12))
    s = modell.wahrscheinlichkeiten(1.4, 1.4)
    pruefe("Gleich starke Teams: Heimsieg = Auswärtssieg", nah(s['1'], s['2'], 1e-12))
    pruefe("Stärkeres Heimteam: Heimsieg wahrscheinlicher", modell.wahrscheinlichkeiten(2.0, 1.0)['1'] > modell.wahrscheinlichkeiten(1.0, 1.0)['1'])


# ---------- 2. Abrechnung der Maerkte ----------

def test_abrechnung():
    m = spiel(1, 1, 2, 2, 1, 100, ht_goals_team_a=0, ht_goals_team_b=0)
    soll = {'1': True, 'X': False, '2': False, 'O15': True, 'U15': False, 'O25': True, 'U25': False, 'O35': False,
            'U35': True, 'BJ': True, 'BN': False, 'H1O05': False, 'H1U05': True}
    pruefe("2:1 (Pause 0:0): alle 13 Märkte richtig abgerechnet", all(modell.getroffen(m, k) == v for k, v in soll.items()))
    m0 = spiel(2, 1, 2, 0, 0, 100)
    pruefe("0:0: Remis, Under, BTTS Nein", modell.getroffen(m0, 'X') and modell.getroffen(m0, 'U15') and modell.getroffen(m0, 'BN')
           and not modell.getroffen(m0, 'O15'))
    offen = dict(m, status='incomplete')
    pruefe("Nicht beendetes Spiel wird nicht abgerechnet", modell.getroffen(offen, '1') is None)
    q = dict(m, odds_ft_1=2.0, odds_ft_x=4.0, odds_ft_2=4.0, odds_ft_over25=0, odds_ft_under25=2.0)
    pruefe("Markt-Wahrscheinlichkeit 1X2 ohne Marge ergibt 100 %", nah(sum(modell.markt_wk(q, k) for k in '1X2'), 1))
    pruefe("Quote 0 gilt als „fehlt“", modell.quote(q, 'O25') is None and modell.markt_wk(q, 'U25') is None)
    b = backtest.bilanz([(2.0, True), (2.0, False), (3.0, True), (1.5, False)])
    pruefe("Bilanz von Hand: 4 Wetten, +1 Einheit, Ertrag +25 %", b['n'] == 4 and nah(b['gewinn'], 1.0) and nah(b['ertrag'], 0.25)
           and nah(b['treffer'], 0.5) and nah(b['noetig'], (0.5 + 0.5 + 1 / 3 + 1 / 1.5) / 4))


# ---------- 3. Kein Blick in die Zukunft ----------

def schnappschuss(spiele, vor=None):
    """Je Spiel-ID: alles, was vor dem Anpfiff bekannt ist (erwartete Tore, Spielzahl, Plaetze)."""
    return {m['id']: (round(st['lh'], 12), round(st['la'], 12), st['heim'].n(), st['gast'].n(),
                      st['platz'].get(m['homeID']), st['platz'].get(m['awayID']), tuple(sorted(regeln.feuern(m, st))))
            for m, st in modell.verlauf(spiele, vor)}


def test_zukunft(bestand):
    rng = random.Random(7)
    ligen = [(l, s, sp) for l, s, sp in bestand if not l['pokal'] and s['jahr'] in (2023, 2024, 2025) and len(sp) > 200]
    for l, s, sp in rng.sample(ligen, 4):
        vorher = schnappschuss(sp)
        reihe = sorted(sp, key=lambda m: (m['date_unix'], m['id']))
        schnitt = reihe[len(reihe) // 2]
        falsch = copy.deepcopy(sp)
        for m in falsch:   # das Spiel selbst und alles ab seinem Anstoss bekommt ein erfundenes Ergebnis
            if m['date_unix'] >= schnitt['date_unix'] and modell.gespielt(m):
                m.update(homeGoalCount=9, awayGoalCount=9, team_a_xg=9.0, team_b_xg=9.0, ht_goals_team_a=5, ht_goals_team_b=5)
        nachher = schnappschuss(falsch)
        frueh = [m['id'] for m in reihe if m['date_unix'] <= schnitt['date_unix']]
        spaet = [m['id'] for m in reihe if m['date_unix'] > schnitt['date_unix'] + 30 * 86400 and modell.gespielt(m)]
        pruefe(f"Zukunft verfälscht: Stand aller {len(frueh)} Spiele bis zum Schnitt bleibt gleich ({l['name']} {s['titel']})",
               all(vorher[i] == nachher[i] for i in frueh))
        pruefe("  … und die späteren Spiele ändern sich (der Test greift wirklich)",
               spaet and sum(vorher[i] != nachher[i] for i in spaet) > 0.9 * len(spaet))
    a = spiel(1, 1, 2, 3, 0, 1000)
    b = spiel(2, 1, 3, 0, 3, 1000)     # gleicher Anstoss, Team 1 doppelt
    st = {m['id']: s['heim'].n() for m, s in modell.verlauf([a, b])}
    pruefe("Spiele mit gleichem Anstoß sehen einander nicht", st == {1: 0, 2: 0})
    c = spiel(3, 1, 4, 1, 0, 1000 + 3600)            # eine Stunde spaeter: Spiel 1 laeuft noch
    d = spiel(4, 1, 5, 1, 0, 1000 + 9000)            # zweieinhalb Stunden nach Spiel 1: das ist bekannt, Spiel 3 (anderthalb Stunden her) noch nicht
    st = {m['id']: s['heim'].n() for m, s in modell.verlauf([a, c, d])}
    pruefe("Ein Spiel, das beim Anpfiff noch läuft, gilt nicht als bekannt (Sperre zwei Stunden)", st == {1: 0, 3: 0, 4: 1}, str(st))
    for _ in modell.verlauf([a, c, d]):
        pass
    pruefe("  … am Saisonende sind trotzdem alle Spiele eingerechnet", modell.verlauf.ende[0][1].n() == 3)


# ---------- 3b. Platzhalter der Quelle ----------

def test_platzhalter(bestand):
    m = daten.saeubern(spiel(1, 1, 2, 2, 1, 100, goal_timings_recorded=-1, homeGoals=[-1, -1], awayGoals=[-1]))
    pruefe("Fehlende Torminuten: Halbzeitstand gilt als unbekannt, nicht als 0:0",
           m['ht_goals_team_a'] is None and modell.getroffen(m, 'H1U05') is None and modell.getroffen(m, 'H1O05') is None)
    pruefe("  … und die Platzhalter-Minuten -1 sind weg", m['homeGoals'] == [] and m['awayGoals'] == [])
    m0 = daten.saeubern(spiel(2, 1, 2, 0, 0, 100, goal_timings_recorded=-1))
    pruefe("  … ein 0:0 behält seinen Halbzeitstand 0:0", m0['ht_goals_team_a'] == 0 and modell.getroffen(m0, 'H1U05') is True)
    pruefe("Torminute 9003 wird zu 90", daten.saeubern(spiel(3, 1, 2, 1, 0, 100, goal_timings_recorded=1, homeGoals=[9003]))['homeGoals'] == [90])
    q = daten.saeubern(spiel(4, 1, 2, 1, 0, 100, odds_ft_1=1.5, odds_ft_x=3.0, odds_ft_2=1.5, odds_ft_over25=1.9, odds_ft_under25=1.9))
    pruefe("Unmögliche Quoten (1,5 / 3 / 1,5) gelten als „fehlt“, plausible bleiben", modell.quote(q, '1') is None and modell.quote(q, 'O25') == 1.9)
    e = modell._eintrag(spiel(5, 1, 2, 0, 1, 100, team_a_shots=7, team_a_shotsOnTarget=0, team_a_corners=0, team_b_shots=-1,
                              team_b_shotsOnTarget=-1, team_a_possession=55), True)
    pruefe("0 Schüsse aufs Tor und 0 Ecken sind echte Nullen, -1 ist „fehlt“", e['aufstor'] == 0 and e['ecken'] == 0 and e['schuesse'] == 7
           and modell._eintrag(spiel(5, 1, 2, 0, 1, 100, team_b_shots=-1), False)['schuesse'] is None)
    schief = sum(1 for l, s, sp in bestand for m in sp if modell.gespielt(m) and m.get('goal_timings_recorded') != 1
                 and m['homeGoalCount'] + m['awayGoalCount'] > 0 and m.get('ht_goals_team_a') is not None)
    pruefe("Im ganzen Bestand: kein Spiel mit Toren, aber ohne Torminuten, trägt noch einen Halbzeitstand", schief == 0, f"{schief} Spiele")
    paare = sum(1 for l, s, sp in bestand for m in sp
                if all((m.get(f) or 0) > 1 for f in ('odds_ft_1', 'odds_ft_x', 'odds_ft_2'))
                and not 1.0 <= sum(1 / m[f] for f in ('odds_ft_1', 'odds_ft_x', 'odds_ft_2')) <= 1.2)
    pruefe("Im ganzen Bestand: keine 1X2-Quote mit unmöglicher Summe", paare == 0, f"{paare} Spiele")


# ---------- 4. Zweite, unabhaengige Rechnung ----------

def test_gegenrechnung(bestand):
    rng = random.Random(11)
    ligen = [(l, s, sp) for l, s, sp in bestand if not l['pokal'] and s['jahr'] >= 2023 and len(sp) > 200]
    ok_n = ok_t = ok_b = ok_x = ok_p = 0
    faelle = 0
    for l, s, sp in rng.sample(ligen, 6):
        ziel = {m['id'] for m in rng.sample([m for m in sp if modell.gespielt(m)], 25)}
        for m, st in modell.verlauf(sp):
            if m['id'] not in ziel:
                continue
            for tid, team in ((m['homeID'], st['heim']), (m['awayID'], st['gast'])):
                # zu Fuss aus den Rohdaten: alle beendeten Spiele dieses Teams mit frueherem Anstoss
                fr = [x for x in sp if modell.gespielt(x) and x['date_unix'] <= m['date_unix'] - modell.SPERRE and tid in (x['homeID'], x['awayID'])]
                tore = [x['homeGoalCount'] if x['homeID'] == tid else x['awayGoalCount'] for x in fr]
                gegen = [x['awayGoalCount'] if x['homeID'] == tid else x['homeGoalCount'] for x in fr]
                punkte = sum(3 if t > g else 1 if t == g else 0 for t, g in zip(tore, gegen))
                heim = [x for x in fr if x['homeID'] == tid]
                faelle += 1
                ok_n += team.n() == len(fr) and team.n('H') == len(heim)
                ok_t += (not fr) or (nah(team.schnitt('tf'), sum(tore) / len(fr)) and nah(team.schnitt('tg'), sum(gegen) / len(fr)))
                ok_b += (not fr) or nah(team.anteil(lambda e: e['tf'] > 0 and e['tg'] > 0)[0],
                                        sum(1 for t, g in zip(tore, gegen) if t > 0 and g > 0) / len(fr))
                ok_x += (not fr) or nah(team.anteil(lambda e: e['tf'] + e['tg'] > 2, letzte=5)[0],
                                        sum(1 for t, g in list(zip(tore, gegen))[-5:] if t + g > 2) / len(fr[-5:]))
                ok_p += sum(e['punkte'] for e in team.spiele) == punkte
    pruefe(f"Gegenrechnung aus Rohdaten, {faelle} Team-Stände: Zahl der Spiele (gesamt, zu Hause)", ok_n == faelle, f"{ok_n}/{faelle}")
    pruefe("  … Tore und Gegentore je Spiel", ok_t == faelle, f"{ok_t}/{faelle}")
    pruefe("  … BTTS-Anteil der Saison", ok_b == faelle, f"{ok_b}/{faelle}")
    pruefe("  … Over-2.5-Anteil der letzten 5", ok_x == faelle, f"{ok_x}/{faelle}")
    pruefe("  … Punkte", ok_p == faelle, f"{ok_p}/{faelle}")


# ---------- 5. Passen Quoten und Ergebnisse zusammen? ----------

def test_quoten(bestand):
    """Waeren Quotenfelder vertauscht (z. B. Heim/Gast), laegen Markt-Wahrscheinlichkeit und Wirklichkeit weit auseinander."""
    saetze = [z for z in backtest.durchlauf(bestand, mit_regeln=False)]
    for k in backtest.WETT_MAERKTE:
        faecher = {}
        for z in saetze:
            p, t = modell.markt_wk(z['m'], k), modell.getroffen(z['m'], k)
            if p is not None and t is not None:
                f = faecher.setdefault(min(int(p * 5), 4), [0, 0.0, 0])
                f[0] += 1
                f[1] += p
                f[2] += t
        voll = [v for _, v in sorted(faecher.items()) if v[0] >= 500]
        ab = max(abs(v[1] / v[0] - v[2] / v[0]) for v in voll)
        steigt = all(x[2] / x[0] < y[2] / y[0] for x, y in zip(voll, voll[1:]))
        # Erlaubt sind 6 Punkte: Favoriten treffen oefter, als die anteilig entmargte Quote sagt (bekannte Schieflage,
        # siehe Pruefbericht "nach Hoehe der Quote"). Vertauschte Felder gaeben 20 Punkte und mehr oder eine fallende Reihe.
        pruefe(f"{modell.MAERKTE[k][0]}: Quote und Wirklichkeit passen zusammen (steigt mit der Quote, größte Abweichung je Fünftel)",
               ab < 0.06 and steigt, f"{100 * ab:.1f} Punkte")
    blind = backtest.bilanz([(modell.quote(z['m'], '1'), modell.getroffen(z['m'], '1')) for z in saetze if modell.quote(z['m'], '1')])
    pruefe("Blind auf Heimsieg kostet etwa die Marge (zwischen -15 % und 0 %)", -0.15 < blind['ertrag'] < 0, f"{100 * blind['ertrag']:.1f} %")
    return saetze


# ---------- 6. Regeln ----------

def test_regeln():
    # Team 1 gewinnt zehnmal 3:1 zu Hause gegen 3..12, Team 2 verliert zehnmal 1:3 auswaerts bei 13..22
    sp, t = [], 0
    for i in range(10):
        t += 86400
        sp.append(spiel(100 + i, 1, 3 + i, 3, 1, t, ht_goals_team_a=1, ht_goals_team_b=0))
        sp.append(spiel(200 + i, 13 + i, 2, 3, 1, t + 1, ht_goals_team_a=1, ht_goals_team_b=0))
    ziel = spiel(999, 1, 2, 0, 0, t + 86400, status='incomplete', odds_ft_1=1.5, odds_ft_x=3.2, odds_ft_2=6.0)
    gefeuert = None
    for m, st in modell.verlauf(sp + [ziel]):
        if m['id'] == 999:
            gefeuert = set(regeln.feuern(m, st))
            platz = st['platz']
    pruefe("Erfundene Saison: Team mit 10 Siegen steht auf Platz 1", platz.get(1) == 1)
    for soll in (('B1', '1'), ('B3', 'O25'), ('B4', 'BJ'), ('B5', 'BJ'), ('B6', '1'), ('B7', 'X'), ('B8', 'H1O05')):
        pruefe(f"  Regel {soll[0]} gilt dort wie erwartet → {modell.MAERKTE[soll[1]][0]}", soll in gefeuert)
    for nicht in ('B9', 'B12'):
        pruefe(f"  Regel {nicht} gilt dort nicht", all(r != nicht for r, _ in gefeuert))
    pruefe("Jede Regel hat Text und Buchstelle", all(len(v) == 2 and v[0] and v[1] for v in regeln.REGELN.values()))


# ---------- 7. Pruefbericht und Protokoll ----------

def test_bericht(saetze):
    import json
    p = os.path.join(backtest.HIER, 'pruefung.json')
    if not os.path.exists(p):
        return pruefe("pruefung.json vorhanden", False)
    with open(p, encoding='utf-8') as f:
        alt = json.load(f)
    pruefe("Urteil-Logik: ohne Plus in der Prüfung kein BESTEHT",
           backtest.urteil({'n': 900, 'ertrag': 0.2}, {'n': 900, 'ertrag': -0.01, 'fehler': 0.01}, {'n': 1800, 'ertrag': 0.1, 'fehler': 0.01}) == 'fällt durch')
    pruefe("Urteil-Logik: Plus in beiden, aber unsicher → nicht gesichert",
           backtest.urteil({'n': 900, 'ertrag': 0.02}, {'n': 900, 'ertrag': 0.02}, {'n': 1800, 'ertrag': 0.02, 'fehler': 0.03}) == 'im Plus, aber nicht gesichert')
    pruefe("Urteil-Logik: Plus in beiden und gesichert → BESTEHT",
           backtest.urteil({'n': 900, 'ertrag': 0.08}, {'n': 900, 'ertrag': 0.08}, {'n': 1800, 'ertrag': 0.08, 'fehler': 0.03}) == 'BESTEHT')
    pruefe("Urteil-Logik: zu wenige Wetten in der Prüfung",
           backtest.urteil({'n': 900, 'ertrag': 0.08}, {'n': 100, 'ertrag': 0.08}, {'n': 1000, 'ertrag': 0.08, 'fehler': 0.01}) == 'zu wenige Wetten')
    pruefe("Entwicklung und Prüfung überschneiden sich nicht", max(backtest.ENTWICKLUNG) < backtest.PRUEFUNG_AB)
    d = backtest.dreifach([(2024, 2.0, True)] * 10 + [(2026, 2.0, False)] * 10 + [(2027, 2.0, True)] * 400 + [(2021, 2.0, True)] * 5)
    pruefe("Künftige Saisons (2027) zählen zur Prüfung, 2021 zählt nirgends; Entwicklung + Prüfung = gesamt",
           (d['entwicklung']['n'], d['pruefung']['n'], d['gesamt']['n']) == (10, 410, 420))
    for z in saetze:
        z['regeln'], z['xg_lage'] = [], [None, None]
    neu = backtest.auswerten(saetze)['blind']
    gleich = all(neu[k]['gesamt']['n'] == alt['blind'][k]['gesamt']['n'] and nah(neu[k]['gesamt']['ertrag'], alt['blind'][k]['gesamt']['ertrag'], 1e-9)
                 for k in backtest.WETT_MAERKTE)
    pruefe("Prüfbericht passt zum Zwischenspeicher (Blind-Zeilen neu gerechnet, gleiches Ergebnis)", gleich,
           '' if gleich else 'Daten haben sich geändert: backtest.py neu laufen lassen')
    echt = all(alt[x['art']][x['id']]['entwicklung']['ertrag'] > 0 and alt[x['art']][x['id']]['pruefung']['ertrag'] > 0 for x in alt['plus'])
    alle = sum(1 for art in ('buch', 'kombi', 'wert') for v in alt[art].values()
               if v['entwicklung'].get('n') and v['pruefung'].get('n') and v['entwicklung']['ertrag'] > 0 and v['pruefung']['ertrag'] > 0)
    pruefe("„Das Positive“: jede Zeile lag wirklich in beiden Zeiträumen im Plus, und keine fehlt", echt and alle == len(alt['plus']),
           f"{len(alt['plus'])} Varianten")
    pruefe("„Das Positive“: Einordnung folgt dem Urteil (bestanden / genug / dünn)",
           all({'BESTEHT': 'bestanden', 'im Plus, aber nicht gesichert': 'genug'}.get(alt[x['art']][x['id']]['urteil'], 'duenn') == x['klasse'] for x in alt['plus']))
    gewinner = [k for art in ('buch', 'kombi') for k, v in alt[art].items() if v['urteil'] == 'BESTEHT']
    pruefe("Liste „bestanden“ in pruefung.json stimmt mit den Urteilen überein",
           sorted(alt['bestanden']) == sorted(f"{a}:{k}" for a in ('buch', 'kombi') for k, v in alt[a].items() if v['urteil'] == 'BESTEHT'),
           f"{len(gewinner)} bestanden")


def test_protokoll():
    alt = protokoll.DATEI
    with tempfile.TemporaryDirectory() as d:
        protokoll.DATEI = os.path.join(d, 'p.csv')
        try:
            p = {'spiel_id': 5, 'saison_id': 1, 'liga': 'L', 'heim': 'A', 'gast': 'B', 'anstoss': '2026-01-01 15:30', 'art': 'Plus',
                 'strategie': 'B4+Modell', 'markt': 'BJ', 'quote': 1.8, 'modell': 0.6, 'markt_wk': 0.52}
            pruefe("Protokoll: Eintrag wird geschrieben", protokoll.eintragen([p, dict(p, spiel_id=6, quote=2.0)]) == 2)
            pruefe("Protokoll: derselbe Eintrag kommt kein zweites Mal hinein", protokoll.eintragen([p]) == 0)
            pruefe("Protokoll: dieselbe Wette unter anderer Regel zählt nicht doppelt", protokoll.eintragen([dict(p, strategie='B5')]) == 0)
            z = protokoll.lesen()
            protokoll.abrechnen_zeile(z[0], spiel(5, 1, 2, 2, 1, 100))
            protokoll.abrechnen_zeile(z[1], spiel(6, 1, 2, 2, 0, 100))
            pruefe("Protokoll: 2:1 → BTTS Ja gewonnen (+0,80), 2:0 → verloren (−1,00)",
                   (z[0]['stand'], z[0]['gewinn'], z[1]['stand'], z[1]['gewinn']) == ('gewonnen', '0.80', 'verloren', '-1.00'))
            k = protokoll.kennzahlen(z)
            pruefe("Protokoll: Bilanz −0,20 Einheiten, Ertrag −10 %, Rückgang 1,00", nah(k['einheiten'], -0.2) and nah(k['ertrag'], -0.1) and nah(k['rueckgang'], 1.0))
            pruefe("Protokoll: offenes Spiel bleibt offen", not protokoll.abrechnen_zeile(dict(z[0], stand='offen'), spiel(5, 1, 2, 0, 0, 100, status='incomplete')))
        finally:
            protokoll.DATEI = alt


def test_netz():
    l = next(x for x in daten.ligen() if x['name'] == 'Germany Bundesliga')
    sid = l['saisons'][-2]['id']
    a = sorted(daten.abruf('league-matches', season_id=sid, max_per_page=1000), key=lambda m: m['id'])
    b = sorted(daten.abruf('league-matches', season_id=sid, max_per_page=1000), key=lambda m: m['id'])
    pruefe(f"Netz: Saison {sid} zweimal geladen, beide Antworten gleich ({len(a)} Spiele)", a == b and len(a) > 100)
    c = {m['id']: m for m in daten.saison(sid, nur_speicher=True)}
    pruefe("Netz: Zwischenspeicher stimmt mit der frischen Antwort überein (Tore, Quoten)",
           all(c[m['id']]['homeGoalCount'] == m['homeGoalCount'] and c[m['id']]['awayGoalCount'] == m['awayGoalCount']
               and c[m['id']]['odds_ft_1'] == m['odds_ft_1'] and c[m['id']]['odds_btts_yes'] == m['odds_btts_yes'] for m in a))


def main():
    bestand = daten.bestand()
    if not bestand:
        sys.exit("Kein Zwischenspeicher. Erst: FOOTYSTATS_KEY=\"$APIKEY\" python3 wertwette/daten.py")
    print("1. Wahrscheinlichkeiten"); test_poisson()
    print("2. Abrechnung"); test_abrechnung()
    print("3. Kein Blick in die Zukunft"); test_zukunft(bestand)
    print("3b. Platzhalter der Quelle"); test_platzhalter(bestand)
    print("4. Zweite, unabhängige Rechnung"); test_gegenrechnung(bestand)
    print("5. Quoten und Ergebnisse"); saetze = test_quoten(bestand)
    print("6. Regeln"); test_regeln()
    print("7. Prüfbericht und Protokoll"); test_bericht(saetze); test_protokoll()
    if '--netz' in sys.argv:
        print("8. Netz"); test_netz()
    n, ok = len(ERGEBNIS), sum(ERGEBNIS)
    print(f"\n{ok} von {n} Prüfungen bestanden." + ("" if ok == n else "  FEHLER – nichts auf dieses Programm geben, bis das behoben ist."))
    sys.exit(0 if ok == n else 1)


if __name__ == '__main__':
    main()
