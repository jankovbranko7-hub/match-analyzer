#!/usr/bin/env python3
"""Analyse kommender Spiele fuer "Wertwette": Datenblatt, Modell gegen Markt, Regeln, Ampel.

    FOOTYSTATS_KEY="$APIKEY" python3 wertwette/analyse.py --datum 2026-12-12 [Teil von Liga oder Team]
    FOOTYSTATS_KEY="$APIKEY" python3 wertwette/analyse.py --suche koeln leipzig
    FOOTYSTATS_KEY="$APIKEY" python3 wertwette/analyse.py 8572411 8572468 [--ordner ausgabe/2026-12-12] [--eintragen]

    FOOTYSTATS_KEY="$APIKEY" python3 wertwette/analyse.py --plus 2026-12-12 [bis 2026-12-14] [Filter] [--eintragen]

--plus zeigt NUR DAS POSITIVE: die Spiele eines Tages oder Zeitraums, in denen eine Variante gilt, die in der
Rueckrechnung in beiden Zeitraeumen im Plus lag. --datum listet alle Spiele eines Tages (deutsche Zeit) mit ID
und Ampel. Mit IDs entsteht je Spiel eine Datei <id>_<heim>-<gast>.md im Ordner (Standard: ausgabe/).
--eintragen schreibt die Tipps ins Protokoll (wertwette/protokoll.csv).

Die Ampel folgt allein dem Pruefbericht (pruefung.json aus backtest.py, Abschnitt "Das Positive"):
  WETTE         es gilt eine Variante, die die Rueckrechnung BESTANDEN hat (gesichert)
  PLUS          es gilt eine Variante, die in beiden Zeitraeumen im Plus lag, mit genug Wetten - nicht gesichert
  PLUS (dünn)   wie PLUS, aber auf zu wenigen Wetten
  KEINE WETTE   alles andere
Fehlt etwas in den Daten, steht "fehlt". Nichts wird geschaetzt oder aus dem Gedaechtnis ergaenzt.
"""
import json, os, sys, time, unicodedata
from datetime import datetime
from zoneinfo import ZoneInfo

import daten, modell, regeln

HIER = os.path.dirname(os.path.abspath(__file__))
BERLIN = ZoneInfo('Europe/Berlin')
MIN_MODELL = 6
ANZEIGE = ['1', 'X', '2', 'O15', 'U15', 'O25', 'U25', 'O35', 'U35', 'BJ', 'BN', 'H1O05', 'H1U05']


def pruefung():
    p = os.path.join(HIER, 'pruefung.json')
    if not os.path.exists(p):
        sys.exit("pruefung.json fehlt. Erst: python3 wertwette/backtest.py")
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def glatt(s):
    s = unicodedata.normalize('NFKD', s.lower().replace('ß', 'ss').replace('ö', 'oe').replace('ü', 'ue').replace('ä', 'ae'))
    return ''.join(c for c in s if c.isalnum() or c == ' ')


def wann(m):
    return datetime.fromtimestamp(m['date_unix'], BERLIN)


def laufende():
    """[(liga, saison, vorsaison|None)] - je Liga die neueste und die davor (falls dort noch Spiele offen sind)."""
    aus = []
    for l in daten.ligen():
        if l['pokal'] or not l['saisons']:
            continue
        s = l['saisons']
        aus.append((l, s[-1], s[-2] if len(s) > 1 else None))
        if len(s) > 1:
            aus.append((l, s[-2], s[-3] if len(s) > 2 else None))
    return aus


def europa_plan():
    plan = {}
    for l in daten.ligen():
        if l['pokal'] and 'Nations' not in l['name']:
            for s in l['saisons'][-2:]:
                for m in daten.saison(s['id']) or []:
                    if m.get('date_unix') and m['status'] != 'canceled':
                        plan.setdefault(m['homeID'], []).append(m['date_unix'])
                        plan.setdefault(m['awayID'], []).append(m['date_unix'])
    return plan


# ---------- Datenblatt ----------

def pz(x, stellen=0):
    return 'fehlt' if x is None else f"{100 * x:.{stellen}f} %".replace('.', ',')


def zl(x, stellen=2):
    return 'fehlt' if x is None else f"{x:.{stellen}f}".replace('.', ',')


def vz(x):
    return 'fehlt' if x is None else f"{100 * x:+.1f} %".replace('.', ',')


def _form(t, ort=None, letzte=None):
    s = t.auswahl(ort, letzte)
    if not s:
        return 'fehlt'
    return f"{sum(e['punkte'] == 3 for e in s)}-{sum(e['punkte'] == 1 for e in s)}-{sum(e['punkte'] == 0 for e in s)}"


def _paar(t, f1, f2, ort, letzte, stellen=2):
    a, b = t.schnitt(f1, ort, letzte), t.schnitt(f2, ort, letzte)
    return 'fehlt' if a is None or b is None else f"{zl(a, stellen)} : {zl(b, stellen)}"


def _ant(t, test, ort, letzte, nur=None):
    s = [e for e in t.auswahl(ort, letzte) if nur is None or nur(e)]
    return pz(sum(1 for e in s if test(e)) / len(s)) if s else 'fehlt'


ZEILEN = [  # (Zeile, Stelle im Buch, Funktion(team, ort, letzte))
    ('Spiele', '', lambda t, o, l: str(len(t.auswahl(o, l)))),
    ('Siege-Remis-Niederlagen', 'P1, P2, P4', _form),
    ('Punkte je Spiel', 'P2', lambda t, o, l: zl(t.schnitt('punkte', o, l))),
    ('Tore : Gegentore je Spiel', 'P9, P16', lambda t, o, l: _paar(t, 'tf', 'tg', o, l)),
    ('xG : xG dagegen je Spiel', 'Kap. 1', lambda t, o, l: _paar(t, 'xf', 'xg', o, l)),
    ('Zu null', 'P7, P8', lambda t, o, l: _ant(t, lambda e: e['tg'] == 0, o, l)),
    ('Ohne eigenes Tor', 'P9', lambda t, o, l: _ant(t, lambda e: e['tf'] == 0, o, l)),
    ('Beide Teams treffen', 'P10', lambda t, o, l: _ant(t, lambda e: e['tf'] > 0 and e['tg'] > 0, o, l)),
    ('Over 1.5', 'P11', lambda t, o, l: _ant(t, lambda e: e['tf'] + e['tg'] > 1, o, l)),
    ('Over 2.5', 'P11, P20', lambda t, o, l: _ant(t, lambda e: e['tf'] + e['tg'] > 2, o, l)),
    ('Over 3.5', 'P11', lambda t, o, l: _ant(t, lambda e: e['tf'] + e['tg'] > 3, o, l)),
    ('Remis', 'P13', lambda t, o, l: _ant(t, lambda e: e['punkte'] == 1, o, l)),
    ('Ein Tor Unterschied', 'P6', lambda t, o, l: _ant(t, lambda e: abs(e['tf'] - e['tg']) == 1, o, l)),
    ('Tor in der 1. Halbzeit (Spiel)', 'P14', lambda t, o, l: _ant(t, lambda e: e['hzf'] + e['hzg'] > 0, o, l, lambda e: e['hzf'] is not None and e['hzg'] is not None)),
    ('Halbzeitstand im Schnitt', 'P24', lambda t, o, l: _paar(t, 'hzf', 'hzg', o, l)),
    ('Tor bis Minute 15 (Spiel)', 'P15', lambda t, o, l: _ant(t, lambda e: any(x <= 15 for x in e['mf'] + e['mg']), o, l, lambda e: e['mf'] is not None)),
    ('Tor bis Minute 10 (Spiel)', 'P91', lambda t, o, l: _ant(t, lambda e: any(x <= 10 for x in e['mf'] + e['mg']), o, l, lambda e: e['mf'] is not None)),
    ('Eigenes Tor ab Minute 76', 'Kap. 2, P49', lambda t, o, l: _ant(t, lambda e: any(x >= 76 for x in e['mf']), o, l, lambda e: e['mf'] is not None)),
    ('Gegentor ab Minute 76', 'Kap. 2', lambda t, o, l: _ant(t, lambda e: any(x >= 76 for x in e['mg']), o, l, lambda e: e['mf'] is not None)),
    ('Tore 2. Halbzeit je Spiel', 'P32', lambda t, o, l: (lambda s: zl(sum(e['tf'] - e['hzf'] for e in s) / len(s)) if s else 'fehlt')([e for e in t.auswahl(o, l) if e['hzf'] is not None])),
    ('Schüsse / aufs Tor je Spiel', 'P19', lambda t, o, l: _paar(t, 'schuesse', 'aufstor', o, l, 1).replace(' : ', ' / ')),
    ('Tore je Schuss aufs Tor', 'P19', lambda t, o, l: (lambda s: zl(sum(e['tf'] for e in s) / sum(e['aufstor'] for e in s)) if s and sum(e['aufstor'] for e in s) else 'fehlt')([e for e in t.auswahl(o, l) if e['aufstor'] is not None])),
    ('Ballbesitz', 'P18', lambda t, o, l: (lambda x: 'fehlt' if x is None else f"{x:.0f} %")(t.schnitt('besitz', o, l))),
    ('Ecken je Spiel', 'P22', lambda t, o, l: zl(t.schnitt('ecken', o, l), 1)),
]


def _haelften(t, platz, teams):
    oben = [e for e in t.spiele if platz.get(e['gegner']) and platz[e['gegner']] <= teams / 2]
    unten = [e for e in t.spiele if platz.get(e['gegner']) and platz[e['gegner']] > teams / 2]
    f = lambda s: 'fehlt' if not s else (f"{sum(e['punkte'] == 3 for e in s)}-{sum(e['punkte'] == 1 for e in s)}-"
                                          f"{sum(e['punkte'] == 0 for e in s)}, {sum(e['tf'] for e in s)}:{sum(e['tg'] for e in s)} Tore")
    return f(oben), f(unten)


STUFEN = ['KEINE WETTE', 'PLUS (dünn)', 'PLUS', 'WETTE']                       # aufsteigend
STUFE_ZU = {'duenn': 'PLUS (dünn)', 'genug': 'PLUS', 'bestanden': 'WETTE'}
ART_ZU = {'PLUS (dünn)': 'Plus dünn', 'PLUS': 'Plus', 'WETTE': 'Wette'}


def ampel(m, st, wk, pr, europa):
    """(Stufe, [Zeilen zu den Regeln], [Protokollzeilen])."""
    reif = st['heim'].n() >= MIN_MODELL and st['gast'].n() >= MIN_MODELL
    stufe, text, je_markt = 'KEINE WETTE', [], {}
    klasse = {(x['art'], x['id']): x['klasse'] for x in pr['plus']}

    def merken(art, pid, sid, markt, q):
        """Traegt eine geltende Plus-Variante ein. Je Markt nur EINE Protokollzeile - die mit der hoechsten Stufe."""
        nonlocal stufe
        neu = STUFE_ZU.get(klasse.get((art, pid)))
        if not neu or not q:
            return
        if STUFEN.index(neu) > STUFEN.index(stufe):
            stufe = neu
        d = pr[art][pid]['gesamt']
        p = je_markt.setdefault(markt, {'stufe': neu, 'strategie': [], 'markt': markt, 'quote': q, 'modell': round(wk[markt], 4),
                                        'markt_wk': modell.markt_wk(m, markt), 'ertrag': d['ertrag'], 'fehler': d['fehler'], 'n': d['n']})
        if STUFEN.index(neu) > STUFEN.index(p['stufe']):
            p.update(stufe=neu, strategie=[], ertrag=d['ertrag'], fehler=d['fehler'], n=d['n'])
        if neu == p['stufe']:
            p['strategie'].append(sid)
    for rid, markt in regeln.feuern(m, st, europa):
        q = modell.quote(m, markt)
        name = modell.MAERKTE[markt][0]
        b, k = pr['buch'][rid], pr['kombi'][rid]
        wert = wk[markt] * q - 1 if q else None
        zeile = (f"- **{rid}** → {name}" + (f" (Quote {zl(q)})" if q else " (Quote fehlt)") + f": {regeln.REGELN[rid][0]}. "
                 f"Rückrechnung: {b['urteil']} (Ertrag {vz(b['gesamt'].get('ertrag'))} bei {b['gesamt']['n']} Wetten).")
        faelle = [('buch', rid, b)]
        if reif and wert is not None and wert >= 0:
            zeile += (f" Das Modell sieht hier Wert ({vz(wert)}); Regel und Modell zusammen: {k['urteil']} "
                      f"(Ertrag {vz(k['gesamt'].get('ertrag'))} bei {k['gesamt']['n']} Wetten).")
            faelle.append(('kombi', rid + '+Modell', k))
        text.append(zeile)
        for art, sid, d in faelle:
            merken(art, rid, sid, markt, q)
    if reif:      # Wertwetten des Modells, soweit sie zum Positiven gehoeren
        for (art, pid), kl in klasse.items():
            if art == 'wert':
                markt, sch = pid.split('|')
                q = modell.quote(m, markt)
                if q and wk[markt] * q - 1 >= float(sch):
                    d = pr['wert'][pid]
                    text.append(f"- **Modell** → {modell.MAERKTE[markt][0]} (Quote {zl(q)}): Das Modell sieht {vz(wk[markt] * q - 1)} Wert "
                                f"(Schwelle {vz(float(sch))}). Rückrechnung: {d['urteil']} (Ertrag {vz(d['gesamt']['ertrag'])} bei "
                                f"{d['gesamt']['n']} Wetten).")
                    merken('wert', pid, f"Modell ab {100 * float(sch):.0f} %", markt, q)
    proto = [dict(p, art=ART_ZU[p['stufe']], strategie=' | '.join(p['strategie'])) for p in je_markt.values()]
    return stufe, text, proto


def blatt(liga, saison, m, st, wk, pr, europa, treffen, geladen):
    h, g = st['heim'], st['gast']
    stufe, regeltext, proto = ampel(m, st, wk, pr, europa)
    z = [f"# {m['home_name']} – {m['away_name']}\n",
         f"{liga['name']} {saison['titel']}, Spieltag {m.get('game_week') or 'fehlt'} · Anstoß {wann(m):%d.%m.%Y %H:%M} Uhr (deutsche Zeit) · "
         f"FootyStats-ID {m['id']} · Daten geladen {datetime.fromtimestamp(geladen, BERLIN):%d.%m.%Y %H:%M}\n",
         f"## Stufe: {stufe}\n"]
    for p in proto:
        z.append(f"**Tipp: {modell.MAERKTE[p['markt']][0]}** zur Quote {zl(p['quote'])} (nötige Trefferquote {pz(1 / p['quote'], 1)}) – "
                 f"{p['strategie']}. In der Rückrechnung: {vz(p['ertrag'])} je Wette bei {p['n']} Wetten, Unsicherheit ± {pz(2 * p['fehler'], 1)}.\n")
    if stufe == 'WETTE':
        z.append("Diese Variante hat die Rückrechnung bestanden. Einsatz: 1 Einheit (siehe WERTWETTE.md).\n")
    elif stufe == 'PLUS':
        z.append("Diese Variante lag in beiden Zeiträumen im Plus, mit genug Wetten – **gesichert ist das Plus nicht** (die "
                 "Unsicherheit ist größer als der Ertrag). Wenn gespielt, dann 1 Einheit.\n")
    elif stufe == 'PLUS (dünn)':
        z.append("Diese Variante lag in beiden Zeiträumen im Plus, aber auf **zu wenigen Wetten** – das kann leicht Zufall sein. "
                 "Wenn gespielt, dann höchstens 1 Einheit.\n")
    else:
        z.append("Für dieses Spiel gilt nichts, was in der Rückrechnung im Plus lag. **Kein Einsatz.**\n")
    z += ["## Regeln des Buchs, die für dieses Spiel gelten\n"] + (regeltext or ["Keine.\n"])
    reif = h.n() >= MIN_MODELL and g.n() >= MIN_MODELL
    z += ["\n## Quoten, Markt und Modell\n",
          f"Erwartete Tore laut Modell: {m['home_name']} {zl(st['lh'])}, {m['away_name']} {zl(st['la'])}."
          + ("" if reif else f" **Achtung:** mindestens ein Team hat weniger als {MIN_MODELL} Saisonspiele – das Modell ruht "
             "dann fast nur auf Vorsaison und Ligaschnitt.") + "\n",
          "| Markt | Quote | nötige Trefferquote | Markt (ohne Marge) | Modell | Wert laut Modell |\n|---|---|---|---|---|---|"]
    for k in ANZEIGE:
        q = modell.quote(m, k)
        z.append(f"| {modell.MAERKTE[k][0]} | {zl(q) if q else 'fehlt'} | {pz(1 / q, 1) if q else 'fehlt'} | "
                 f"{pz(modell.markt_wk(m, k), 1)} | {pz(wk[k], 1)} | {vz(wk[k] * q - 1) if q else 'fehlt'} |")
    zellen = [g[zr] for g in pr['guete'].values() for zr in ('entwicklung', 'pruefung')]
    z.append(f"\n„Wert laut Modell“ ist eine Auskunft, **kein Tipp**: In der Rückrechnung traf das Modell in "
             f"{sum(1 for c in zellen if c['modell'] > c['markt'])} von {len(zellen)} Vergleichen schlechter als der Markt, und von "
             f"{len(pr['wert'])} Varianten „wetten, wenn das Modell Wert sieht“ haben "
             f"{sum(1 for v in pr['wert'].values() if v['urteil'] == 'BESTEHT')} bestanden (Prüfbericht, Abschnitt 3 und 4).\n")
    ab = _abstand(st)
    z += ["Siegabstand laut Modell (P5): "
          f"{m['home_name']} mit 1 Tor {pz(ab[0][0])}, mit 2 {pz(ab[0][1])}, mit 3 oder mehr {pz(ab[0][2])}; "
          f"{m['away_name']} mit 1 Tor {pz(ab[1][0])}, mit 2 {pz(ab[1][1])}, mit 3 oder mehr {pz(ab[1][2])}.\n",
          "## Die Fragen des Buchs, aus den Daten beantwortet\n",
          "Stand vor dem Anpfiff, nur Ligaspiele dieser Saison (ein Spiel zählt erst zwei Stunden nach seinem Anstoß). "
          "„P…“ = Nummer des Prompts im Buch.\n",
          f"| | {h.name}: Saison | zu Hause | letzte 5 | {g.name}: Saison | auswärts | letzte 5 | Buch |\n|---|---|---|---|---|---|---|---|"]
    for name, stelle, f in ZEILEN:
        z.append(f"| {name} | {f(h, None, None)} | {f(h, 'H', None)} | {f(h, None, 5)} | {f(g, None, None)} | "
                 f"{f(g, 'A', None)} | {f(g, None, 5)} | {stelle} |")
    ph, pg = st['platz'].get(h.id), st['platz'].get(g.id)
    oh, uh = _haelften(h, st['platz'], st['teams'])
    og, ug = _haelften(g, st['platz'], st['teams'])
    def luecke(t):
        x = regeln.xg_luecke(t)
        return 'fehlt' if x is None else f"{-x:+.1f}".replace('.', ',')
    xg = pr['xg']
    pech = next((v for k, v in xg.items() if k.startswith('Pech')), None)
    glueck = next((v for k, v in xg.items() if k.startswith('Glück')), None)
    z += ["",
          f"- **Tabelle** (aus den Spielen gerechnet, ohne Gruppen und Punktabzüge): {h.name} Platz {ph or 'fehlt'}, "
          f"{g.name} Platz {pg or 'fehlt'} von {st['teams']}.",
          f"- **Gegen die obere / untere Tabellenhälfte** (Kap. 3; Siege-Remis-Niederlagen): {h.name} {oh} / {uh}; "
          f"{g.name} {og} / {ug}.",
          f"- **Tore minus xG in den letzten 10 Spielen** (Kap. 1, Kap. 6): {h.name} {luecke(h)}, {g.name} {luecke(g)}."
          + (f" In der Rückrechnung trafen Teams mit mindestens 3 Toren unter ihren xG danach {zl(pech['tore_danach'])}-mal je "
             f"Spiel (zuletzt {zl(pech['tore_l10'])}), Teams mit mindestens 3 Toren darüber {zl(glueck['tore_danach'])}-mal "
             f"(zuletzt {zl(glueck['tore_l10'])}) – Prüfbericht, Abschnitt 7; die Wette darauf (B10) "
             f"brachte {vz(pr['buch']['B10']['gesamt'].get('ertrag'))}." if pech and glueck else ""),
          f"- **Liga in dieser Saison** (Kap. 7): {zl(st['liga_heim'] + st['liga_gast'])} Tore je Spiel"
          + (f", Over 2.5 in {pz(st['liga'].o25 / st['liga'].n)}, beide treffen in {pz(st['liga'].btts / st['liga'].n)}, "
             f"Remis in {pz(st['liga'].remis / st['liga'].n)} der {st['liga'].n} Spiele." if st['liga'].n else "."),
          ]
    for t in (h, g):
        frist = regeln.EUROPA_TAGE * 86400
        vor = [zt for zt in europa.get(t.id, ()) if 0 < m['date_unix'] - zt <= frist]
        nach = [zt for zt in europa.get(t.id, ()) if 0 < zt - m['date_unix'] <= frist]
        if vor or nach:
            z.append(f"- **Europapokal** (Kap. 3): {t.name} spielt "
                     + " und ".join(x for x in (f"{len(vor)}-mal in den 4,5 Tagen davor" if vor else '',
                                               f"{len(nach)}-mal in den 4,5 Tagen danach" if nach else '') if x) + ".")
    z += ["\n## Direkter Vergleich (P1)\n"]
    if treffen:
        z += ["| Datum | Spiel | Ergebnis | Halbzeit |\n|---|---|---|---|"]
        z += [f"| {wann(x):%d.%m.%Y} | {x['home_name']} – {x['away_name']} | {x['homeGoalCount']}:{x['awayGoalCount']} | "
              f"{x['ht_goals_team_a']}:{x['ht_goals_team_b']} |" for x in treffen]
        z.append("\nNur Ligaspiele seit 2021 in dieser Liga.")
    else:
        z.append("Kein Ligaspiel zwischen beiden seit 2021 in den Daten.")
    z += ["\n## Was die Daten nicht enthalten\n",
          "Verletzte und Gesperrte (P3), Aufstellungen, Wetter (P23), Taktik und Pressing (P92), Schiedsrichter – und alles, "
          "was erst im Spiel entsteht (P26–50). Das Modell kennt nichts davon; die Quoten schon.\n"]
    kurz = {'id': m['id'], 'spiel': f"{m['home_name']} – {m['away_name']}", 'liga': liga['name'], 'anstoss': f"{wann(m):%d.%m. %H:%M}",
            'stufe': stufe, 'regeln': [f"{p['strategie']}→{modell.MAERKTE[p['markt']][0]} @{zl(p['quote'])}" for p in proto],
            'tipps': proto,
            'proto': [dict(p, spiel_id=m['id'], saison_id=saison['id'], liga=liga['name'], heim=m['home_name'],
                           gast=m['away_name'], anstoss=wann(m).strftime('%Y-%m-%d %H:%M')) for p in proto]}
    return "\n".join(z) + "\n", kurz


def _abstand(st):
    import math
    n = modell.STELL['max_tore']
    ph, pa = modell._poisson(st['lh'], n), modell._poisson(st['la'], n)
    h, a = [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
    for i in range(n + 1):
        for j in range(n + 1):
            d = i - j
            if d > 0:
                h[min(d, 3) - 1] += ph[i] * pa[j]
            elif d < 0:
                a[min(-d, 3) - 1] += ph[i] * pa[j]
    return h, a


# ---------- Ablauf ----------

def stand_fuer(liga, saison, vorsaison, ids, pr, europa):
    """Rechnet die Saison durch und baut fuer die gewuenschten Spiele das Blatt - sofort, am Stand vor dem Anpfiff."""
    spiele = daten.saison(saison['id'])
    geladen = (daten._lesen(f"s_{saison['id']}.json") or {}).get('geladen', time.time())
    vor = modell.endstaerken(daten.saison(vorsaison['id'])) if vorsaison else None
    alle = [x for s in liga['saisons'] for x in (daten.saison(s['id'], nur_speicher=True) or [])]
    aus = []
    for m, st in modell.verlauf(spiele, vor):
        if m['id'] in ids:
            wk = modell.wahrscheinlichkeiten(st['lh'], st['la'], st['hz1'])
            paar = {m['homeID'], m['awayID']}
            treffen = sorted((x for x in alle if {x['homeID'], x['awayID']} == paar and modell.gespielt(x)
                              and x['date_unix'] < m['date_unix']), key=lambda x: -x['date_unix'])[:8]
            aus.append((m, *blatt(liga, saison, m, st, wk, pr, europa, treffen, geladen)))
    return aus


def main():
    arg = sys.argv[1:]
    if not arg:
        sys.exit(__doc__)
    pr = pruefung()
    ordner = arg[arg.index('--ordner') + 1] if '--ordner' in arg else os.path.join(os.path.dirname(HIER), 'ausgabe')
    lauf = laufende()
    europa = europa_plan()

    if arg[0] in ('--datum', '--suche', '--plus'):
        if arg[0] in ('--datum', '--plus'):
            rest = [x for x in arg[1:] if not x.startswith('--')]
            tag = bis = rest.pop(0)
            if len(rest) >= 2 and rest[0] == 'bis':
                bis = rest[1]
                rest = rest[2:]
            filt = [glatt(x) for x in rest]
            passt = lambda l, m: (tag <= wann(m).strftime('%Y-%m-%d') <= bis
                                  and all(f in glatt(l['name'] + ' ' + m['home_name'] + ' ' + m['away_name']) for f in filt))
        else:
            teile = [glatt(x) for x in arg[1:]]
            jetzt = time.time()
            passt = lambda l, m: (m['status'] != 'complete' and m['date_unix'] > jetzt - 3 * 3600
                                  and all(f in glatt(m['home_name'] + ' ' + m['away_name']) for f in teile))
        zeilen = []
        for l, s, vs in lauf:
            ids = {m['id'] for m in daten.saison(s['id']) if m.get('date_unix') and passt(l, m)}
            if ids:
                zeilen += [(m['date_unix'], l['name'], k) for m, _, k in stand_fuer(l, s, vs, ids, pr, europa)]
        zeilen.sort(key=lambda x: (x[0], x[1]))
        if arg[0] == '--plus':
            offen = [(liga, k) for _, liga, k in zeilen if k['stufe'] != 'KEINE WETTE']
            print(f"Nur das Positive, {tag}" + (f" bis {bis}" if bis != tag else "") + f": {len(offen)} von {len(zeilen)} Spielen.\n")
            print("| Spiel | Liga | Anstoß | Tipp | Quote | nötig | Stufe | Grundlage | Rückrechnung | ID |\n|---|---|---|---|---|---|---|---|---|---|")
            for liga, k in offen:
                for p in k['tipps']:
                    print(f"| {k['spiel']} | {liga} | {k['anstoss']} | {modell.MAERKTE[p['markt']][0]} | {zl(p['quote'])} | "
                          f"{pz(1 / p['quote'], 1)} | {p['stufe']} | {p['strategie']} | {vz(p['ertrag'])} ± {pz(2 * p['fehler'], 1)} "
                          f"({p['n']} Wetten) | {k['id']} |")
            if '--eintragen' in arg:
                import protokoll
                proto = [p for _, k in offen for p in k['proto']]
                neu = protokoll.eintragen(proto)
                print(f"\nProtokoll: {neu} neue Zeilen ({len(proto) - neu} waren schon da).")
            return
        for _, liga, k in zeilen:
            print(f"{k['id']:>9}  {k['anstoss']}  {liga[:28]:28}  {k['spiel'][:44]:44}  {k['stufe']:11}  {', '.join(k['regeln'])}")
        print(f"\n{len(zeilen)} Spiele." + ("" if zeilen else " (Die Liga ist nicht im Abo, oder FootyStats führt das Spiel an einem anderen Tag.)"))
        return

    ids = {int(x) for x in arg if x.isdigit()}
    gefunden, proto = [], []
    for l, s, vs in lauf:
        treffer = ids & {m['id'] for m in daten.saison(s['id'])}
        if treffer:
            gefunden += [(l, x) for x in stand_fuer(l, s, vs, treffer, pr, europa)]
    os.makedirs(ordner, exist_ok=True)
    print("| Spiel | Anstoß | Stufe | Regel → Markt @Quote | Datei |\n|---|---|---|---|---|")
    for l, (m, text, k) in sorted(gefunden, key=lambda x: x[1][0]['date_unix']):
        datei = os.path.join(ordner, f"{m['id']}_{glatt(m['home_name']).replace(' ', '')}-{glatt(m['away_name']).replace(' ', '')}.md")
        with open(datei, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"| {k['spiel']} | {k['anstoss']} | {k['stufe']} | {', '.join(k['regeln']) or '–'} | {os.path.relpath(datei, os.path.dirname(HIER))} |")
        proto += k['proto']
    fehlt = ids - {m['id'] for _, (m, _, _) in gefunden}
    if fehlt:
        print(f"\nNicht gefunden (Liga nicht im Abo oder falsche ID): {', '.join(map(str, sorted(fehlt)))}")
    if '--eintragen' in arg:
        import protokoll
        neu = protokoll.eintragen(proto)
        print(f"\nProtokoll: {neu} neue Zeilen ({len(proto) - neu} waren schon da).")


if __name__ == '__main__':
    main()
