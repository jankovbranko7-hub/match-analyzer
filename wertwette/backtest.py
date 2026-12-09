#!/usr/bin/env python3
"""Rueckrechnung fuer "Wertwette": Was haetten die Regeln des Buchs und das Modell gebracht?

    python3 wertwette/backtest.py             # rechnet alles, schreibt PRUEFBERICHT.md und pruefung.json
    python3 wertwette/backtest.py --stellen   # Stellgroessen des Modells auf den Entwicklungs-Saisons vergleichen

Braucht den Zwischenspeicher aus daten.py, aber keinen Schluessel. Jede Wette zaehlt 1 Einheit zur Quote aus
den Daten. Zwei Zeitraeume: ENTWICKLUNG (hier darf gewaehlt und gestellt werden) und PRUEFUNG (wird nur
gemessen). Eine Regel BESTEHT nur, wenn sie in beiden Zeitraeumen im Plus liegt, in der Pruefung genug Wetten
hat und ihr Ertrag ueber alles auch nach Abzug von zwei Standardfehlern noch ueber null liegt.
"""
import json, math, os, sys
from collections import defaultdict
from datetime import datetime, timezone

import daten, modell, regeln

HIER = os.path.dirname(os.path.abspath(__file__))
ENTWICKLUNG, PRUEFUNG_AB = (2022, 2023, 2024), 2025    # Pruefung: jede Saison mit Beginn ab 2025, auch kuenftige
MIN_MODELL = 6          # so viele Saisonspiele braucht jedes Team, bevor das Modell wettet
MIN_PRUEF_WETTEN = 300  # so viele Wetten braucht eine Regel im Pruefzeitraum
SCHWELLEN = (0.0, 0.05, 0.10, 0.15, 0.20)
WETT_MAERKTE = ['1', 'X', '2', 'O15', 'U15', 'O25', 'U25', 'O35', 'U35', 'BJ', 'BN', 'H1O05', 'H1U05']


# ---------- Durchlauf ----------

def europa_plan(bestand):
    plan = defaultdict(list)
    for l, s, sp in bestand:
        if l['pokal'] and 'Nations' not in l['name']:
            for m in sp:
                if m.get('date_unix') and m['status'] != 'canceled':
                    plan[m['homeID']].append(m['date_unix'])
                    plan[m['awayID']].append(m['date_unix'])
    return plan


def durchlauf(bestand, stell=modell.STELL, mit_regeln=True):
    """Je beendetem Ligaspiel ab 2022 ein Satz: Quoten, Ausgang, Modell, Markt, Regeln."""
    europa = europa_plan(bestand) if mit_regeln else None
    je_liga = defaultdict(list)
    for l, s, sp in bestand:
        if not l['pokal']:
            je_liga[l['name']].append((s, sp))
    for name in sorted(je_liga):
        vor = None
        for s, sp in sorted(je_liga[name], key=lambda x: (x[0]['jahr'], x[0]['id'])):
            if s['jahr'] >= ENTWICKLUNG[0]:
                for m, st in modell.verlauf(sp, vor, stell):
                    if not modell.gespielt(m):
                        continue
                    satz = {'liga': name, 'jahr': s['jahr'], 'm': m, 'nh': st['heim'].n(), 'ng': st['gast'].n(),
                            'wk': modell.wahrscheinlichkeiten(st['lh'], st['la'], st['hz1'], stell)}
                    if mit_regeln:
                        satz['regeln'] = regeln.feuern(m, st, europa)
                        satz['xg_lage'] = _xg_lage(st)
                    yield satz
            vor = modell.endstaerken(sp, stell)


def _xg_lage(st):
    """Fuer den Befund zu "xG hoch, Tore niedrig": je Team (Tore-Schnitt L10, xG-Schnitt L10) oder None.

    Nur Teams, deren letzte 10 Spiele alle xG haben - Tore und xG stammen so aus denselben Spielen."""
    return [None if regeln.xg_luecke(t) is None else (t.schnitt('tf', letzte=10), t.schnitt('xf', letzte=10))
            for t in (st['heim'], st['gast'])]


# ---------- Rechnen ----------

def bilanz(wetten):
    """wetten: [(quote, treffer)] -> Kennzahlen bei 1 Einheit je Wette."""
    n = len(wetten)
    if not n:
        return {'n': 0}
    gew = [(q - 1) if t else -1.0 for q, t in wetten]
    summe = sum(gew)
    mittel = summe / n
    var = sum((g - mittel) ** 2 for g in gew) / (n - 1) if n > 1 else 0.0
    return {'n': n, 'treffer': sum(1 for _, t in wetten if t) / n, 'noetig': sum(1 / q for q, _ in wetten) / n,
            'quote': sum(q for q, _ in wetten) / n, 'gewinn': summe, 'ertrag': mittel,
            'fehler': math.sqrt(var / n)}


def urteil(e, p, g):
    if not g['n']:
        return 'keine Wetten'
    if p['n'] < MIN_PRUEF_WETTEN:
        return 'zu wenige Wetten'
    if e.get('ertrag', -1) > 0 and p['ertrag'] > 0 and g['ertrag'] - 2 * g['fehler'] > 0:
        return 'BESTEHT'
    if e.get('ertrag', -1) > 0 and p['ertrag'] > 0:
        return 'im Plus, aber nicht gesichert'
    return 'fällt durch'


def dreifach(wetten_mit_jahr):
    e = bilanz([(q, t) for j, q, t in wetten_mit_jahr if j in ENTWICKLUNG])
    p = bilanz([(q, t) for j, q, t in wetten_mit_jahr if j >= PRUEFUNG_AB])
    g = bilanz([(q, t) for j, q, t in wetten_mit_jahr if j in ENTWICKLUNG or j >= PRUEFUNG_AB])
    return {'entwicklung': e, 'pruefung': p, 'gesamt': g, 'urteil': urteil(e, p, g)}


def logloss(saetze, markt_gruppe, quelle):
    """Mittlerer Log-Verlust ueber eine Gruppe sich ausschliessender Maerkte, z. B. ('1','X','2')."""
    s = n = 0
    for z in saetze:
        m = z['m']
        ps = [modell.markt_wk(m, k) for k in markt_gruppe]
        if None in ps:
            continue
        if quelle == 'modell':
            ps = [z['wk'][k] for k in markt_gruppe]
        for k, p in zip(markt_gruppe, ps):
            if modell.getroffen(m, k):
                s -= math.log(max(p, 1e-9))
                n += 1
    return s / n if n else None


def auswerten(saetze):
    erg = {'stand': datetime.now(timezone.utc).strftime('%Y-%m-%d'), 'spiele': len(saetze),
           'entwicklung': list(ENTWICKLUNG), 'pruefung_ab': PRUEFUNG_AB}
    erg['spiele_entwicklung'] = sum(1 for z in saetze if z['jahr'] in ENTWICKLUNG)
    erg['spiele_pruefung'] = sum(1 for z in saetze if z['jahr'] >= PRUEFUNG_AB)

    # 1. Blind auf jeden Markt: zeigt die Marge des Buchmachers
    blind = {}
    for k in WETT_MAERKTE:
        w = [(z['jahr'], modell.quote(z['m'], k), modell.getroffen(z['m'], k)) for z in saetze]
        blind[k] = dreifach([x for x in w if x[1] and x[2] is not None])
    erg['blind'] = blind

    # 2. Buchregeln
    buch = {}
    for rid in regeln.REGELN:
        w = []
        for z in saetze:
            for r, k in z['regeln']:
                if r == rid:
                    q, t = modell.quote(z['m'], k), modell.getroffen(z['m'], k)
                    if q and t is not None:
                        w.append((z['jahr'], q, t))
        buch[rid] = dreifach(w)
    erg['buch'] = buch

    # 3. Modell: Guete gegen den Markt
    reif = [z for z in saetze if z['nh'] >= MIN_MODELL and z['ng'] >= MIN_MODELL]
    guete = {}
    for name, gruppe in (('1X2', ('1', 'X', '2')), ('Over/Under 2.5', ('O25', 'U25')), ('BTTS', ('BJ', 'BN'))):
        guete[name] = {zr: {'modell': logloss([z for z in reif if test(z['jahr'])], gruppe, 'modell'),
                            'markt': logloss([z for z in reif if test(z['jahr'])], gruppe, 'markt')}
                       for zr, test in (('entwicklung', lambda j: j in ENTWICKLUNG), ('pruefung', lambda j: j >= PRUEFUNG_AB))}
    erg['guete'] = guete
    kal = {}
    for k in ('1', 'O25', 'BJ'):
        faecher = defaultdict(lambda: [0, 0.0, 0])
        for z in reif:
            t = modell.getroffen(z['m'], k)
            if t is None:
                continue
            f = min(int(z['wk'][k] * 10), 9)
            faecher[f][0] += 1
            faecher[f][1] += z['wk'][k]
            faecher[f][2] += t
        kal[k] = [{'fach': f"{f * 10}–{f * 10 + 10} %", 'n': v[0], 'modell': v[1] / v[0], 'echt': v[2] / v[0]}
                  for f, v in sorted(faecher.items()) if v[0] >= 50]
    erg['kalibrierung'] = kal

    # 4. Modell: Wertwetten (Modell-Wahrscheinlichkeit x Quote - 1 >= Schwelle)
    wert = {}
    for k in WETT_MAERKTE:
        for sch in SCHWELLEN:
            w = []
            for z in reif:
                q, t = modell.quote(z['m'], k), modell.getroffen(z['m'], k)
                if q and t is not None and z['wk'][k] * q - 1 >= sch:
                    w.append((z['jahr'], q, t))
            wert[f"{k}|{sch}"] = dreifach(w)
    erg['wert'] = wert

    # 5. Buchregel UND Modell sieht Wert ("Prompts kombinieren", Kap. 6)
    kombi = {}
    for rid in regeln.REGELN:
        w = []
        for z in reif:
            for r, k in z['regeln']:
                if r == rid:
                    q, t = modell.quote(z['m'], k), modell.getroffen(z['m'], k)
                    if q and t is not None and z['wk'][k] * q - 1 >= 0:
                        w.append((z['jahr'], q, t))
        kombi[rid] = dreifach(w)
    erg['kombi'] = kombi

    erg['quotenband'] = _quotenband(saetze)
    erg['ligen_zahl'] = len({z['liga'] for z in saetze})
    erg['bestanden'] = [f"{art}:{k}" for art in ('buch', 'kombi') for k, v in erg[art].items() if v['urteil'] == 'BESTEHT']
    erg['beobachtung'] = [f"{art}:{k}" for art in ('buch', 'kombi') for k, v in erg[art].items()
                          if v['urteil'] == 'im Plus, aber nicht gesichert']
    erg['plus'] = _plus(erg)
    erg['escalator'] = _escalator(saetze)
    erg['xg'] = _xg_befund(saetze)
    erg['ligen'] = _ligen(saetze)
    erg['akku'] = _akku(saetze)
    return erg


def plus_name(art, k):
    if art == 'buch':
        return f"{k}: {regeln.REGELN[k][0]}"
    if art == 'kombi':
        return f"{k} + Modell: {regeln.REGELN[k][0]} – und das Modell sieht Wert"
    markt, sch = k.split('|')
    return f"{modell.MAERKTE[markt][0]}, wenn das Modell mindestens {100 * float(sch):.0f} % Wert sieht"


def _plus(erg):
    """Das Positive: alles, was in Entwicklung UND Pruefung im Plus lag - mit ehrlicher Einordnung.

    klasse: 'bestanden' (gesichert), 'genug' (genug Wetten, nicht gesichert), 'duenn' (zu wenige Wetten)."""
    aus = []
    for art in ('buch', 'kombi', 'wert'):
        for k, v in erg[art].items():
            e, p = v['entwicklung'], v['pruefung']
            if e.get('n') and p.get('n') and e['ertrag'] > 0 and p['ertrag'] > 0:
                klasse = {'BESTEHT': 'bestanden', 'im Plus, aber nicht gesichert': 'genug'}.get(v['urteil'], 'duenn')
                aus.append({'art': art, 'id': k, 'name': plus_name(art, k), 'klasse': klasse})
    return sorted(aus, key=lambda x: (('bestanden', 'genug', 'duenn').index(x['klasse']), -erg[x['art']][x['id']]['gesamt']['n']))


BAENDER = ((1.0, 1.3), (1.3, 1.6), (1.6, 2.0), (2.0, 2.5), (2.5, 3.5), (3.5, 5.0), (5.0, 1000.0))


def _quotenband(saetze):
    """Alle Maerkte zusammen, blind gespielt, nach Hoehe der Quote: Wo ist die Marge am kleinsten?"""
    aus = []
    for lo, hi in BAENDER:
        w = []
        for z in saetze:
            for k in WETT_MAERKTE:
                q, t = modell.quote(z['m'], k), modell.getroffen(z['m'], k)
                if q and t is not None and lo <= q < hi:
                    w.append((z['jahr'], q, t))
        d = dreifach(w)
        d['band'] = f"{zl(lo)} bis unter {zl(hi)}" if hi < 1000 else f"ab {zl(lo)}"
        aus.append(d)
    return aus


def _escalator(saetze):
    """Goal Escalator (Kap. 4): Wie oft faellt nach torlosem Stand noch ein Tor?"""
    aus = {}
    mit_min = [z['m'] for z in saetze if z['m'].get('goal_timings_recorded') == 1
               and z['m'].get('ht_goals_team_a') is not None]
    for ab in (45, 60, 70, 75, 80):
        offen = [m for m in mit_min if all(x is not None and x > ab for x in m['homeGoals'] + m['awayGoals'])
                 and (ab > 45 or m['ht_goals_team_a'] + m['ht_goals_team_b'] == 0)]
        tor = sum(1 for m in offen if m['homeGoalCount'] + m['awayGoalCount'] > 0)
        aus[ab] = {'n': len(offen), 'tor': tor / len(offen) if offen else None}
    pause = [m for m in mit_min if m['ht_goals_team_a'] + m['ht_goals_team_b'] == 0
             and m.get('corner_timings_recorded') and (m.get('team_a_fh_corners') or 0) >= 0]
    for name, test in (('ecken5', lambda m: (m.get('team_a_fh_corners') or 0) + (m.get('team_b_fh_corners') or 0) >= 5),
                       ('ecken_unter5', lambda m: (m.get('team_a_fh_corners') or 0) + (m.get('team_b_fh_corners') or 0) < 5)):
        sp = [m for m in pause if test(m)]
        aus[name] = {'n': len(sp), 'tor': sum(1 for m in sp if m['homeGoalCount'] + m['awayGoalCount'] > 0) / len(sp)
                     if sp else None}
    return aus


def _xg_befund(saetze):
    """Kap. 1: Ist ein Team mit viel xG und wenig Toren "faellig"? Tore im naechsten Spiel je Gruppe."""
    gr = defaultdict(lambda: [0, 0.0, 0.0, 0.0])
    for z in saetze:
        for lage, tore in zip(z['xg_lage'], (z['m']['homeGoalCount'], z['m']['awayGoalCount'])):
            if lage is None:
                continue
            t10, x10 = lage
            name = 'Pech (xG mind. 3 Tore über den Toren)' if (x10 - t10) * 10 >= 3 else \
                   'Glück (Tore mind. 3 über den xG)' if (t10 - x10) * 10 >= 3 else 'dazwischen'
            g = gr[name]
            g[0] += 1
            g[1] += t10
            g[2] += x10
            g[3] += tore
    return {k: {'n': v[0], 'tore_l10': v[1] / v[0], 'xg_l10': v[2] / v[0], 'tore_danach': v[3] / v[0]}
            for k, v in gr.items()}


def _ligen(saetze):
    je = defaultdict(list)
    for z in saetze:
        je[z['liga']].append(z['m'])
    aus = {}
    for name, sp in sorted(je.items()):
        n = len(sp)
        zeile = {'n': n, 'tore': sum(m['homeGoalCount'] + m['awayGoalCount'] for m in sp) / n}
        for k in ('O25', 'BJ', 'X', '1', 'H1O05'):
            t = [modell.getroffen(m, k) for m in sp]
            t = [x for x in t if x is not None]
            zeile[k] = sum(t) / len(t) if t else None
            w = [(modell.quote(m, k), modell.getroffen(m, k)) for m in sp]
            zeile['ertrag_' + k] = bilanz([x for x in w if x[0] and x[1] is not None]).get('ertrag')
        mm = [m for m in sp if m.get('goal_timings_recorded') == 1]
        zeile['spaet'] = sum(1 for m in mm if any(x is not None and x >= 76 for x in m['homeGoals'] + m['awayGoals'])) / len(mm) if mm else None
        aus[name] = zeile
    return aus


def _akku(saetze):
    """Kap. 6: Dieselben Wetten (B6, Heimfavorit unter 1.80) einzeln und als Dreier-Kombi je Tag."""
    je_tag = defaultdict(list)
    for z in saetze:
        if ('B6', '1') in z['regeln']:
            q, t = modell.quote(z['m'], '1'), modell.getroffen(z['m'], '1')
            if q and t is not None:
                je_tag[z['m']['date_unix'] // 86400].append((z['m']['date_unix'], z['m']['id'], q, t))
    einzel, dreier = [], []
    for tag in sorted(je_tag):
        w = sorted(je_tag[tag])
        for i in range(0, len(w) - 2, 3):
            teil = w[i:i + 3]
            einzel += [(q, t) for _, _, q, t in teil]
            dreier.append((teil[0][2] * teil[1][2] * teil[2][2], all(t for _, _, _, t in teil)))
    return {'einzel': bilanz(einzel), 'dreier': bilanz(dreier)}


# ---------- Bericht ----------

def pz(x, stellen=1):
    return 'fehlt' if x is None else f"{100 * x:.{stellen}f} %".replace('.', ',')


def vz(x):
    return 'fehlt' if x is None else f"{100 * x:+.1f} %".replace('.', ',')


def zl(x, stellen=2):
    return 'fehlt' if x is None else f"{x:.{stellen}f}".replace('.', ',')


def _zeile(name, d):
    e, p, g = d['entwicklung'], d['pruefung'], d['gesamt']
    if not g['n']:
        return f"| {name} | 0 | – | – | – | – | – | – | keine Wetten |"
    return (f"| {name} | {g['n']} | {pz(g['treffer'])} | {pz(g['noetig'])} | {vz(e.get('ertrag'))} ({e['n']}) | "
            f"{vz(p.get('ertrag'))} ({p['n']}) | {vz(g['ertrag'])} | ± {pz(2 * g['fehler'])} | {d['urteil']} |")


KOPF = ("| {} | Wetten | Treffer | nötig | Ertrag Entwicklung (n) | Ertrag Prüfung (n) | Ertrag gesamt | Unsicherheit | Urteil |\n"
        "|---|---|---|---|---|---|---|---|---|")


def kurz(erg):
    best, beob = erg['bestanden'], erg['beobachtung']
    nb = sum(1 for v in erg['buch'].values() if v['gesamt']['n'] and v['gesamt']['ertrag'] < 0)
    wert_plus = [k for k, v in erg['wert'].items() if v['urteil'] == 'BESTEHT']
    lang, kurz_ = erg['quotenband'][-1]['gesamt'], erg['quotenband'][0]['gesamt']
    zellen = [g[zr] for g in erg['guete'].values() for zr in ('entwicklung', 'pruefung')]
    schlechter = sum(1 for c in zellen if c['modell'] > c['markt'])
    wert_im_plus = sum(1 for v in erg['wert'].values() if v['gesamt']['n'] and v['gesamt']['ertrag'] > 0)
    ak = erg['akku']
    return [
        f"- **Regeln des Buchs:** {nb} von {len(erg['buch'])} liegen über alle Spiele im Minus; "
        f"bestanden haben {len([b for b in best if b.startswith('buch:')])}.",
        f"- **Modell (Wahrscheinlichkeit gegen Quote):** trifft in {schlechter} von {len(zellen)} Vergleichen schlechter als der "
        f"Markt; von {len(erg['wert'])} geprüften Wertwetten-Varianten liegen {wert_im_plus} über alle Spiele im Plus, "
        f"bestanden haben {len(wert_plus)}.",
        "- **Bestanden (echte Wette möglich):** " + (', '.join(best) if best else 'nichts.'),
        f"- **Im Plus in beiden Zeiträumen:** {len(erg['plus'])} Varianten, davon "
        f"{sum(1 for x in erg['plus'] if x['klasse'] == 'genug')} mit genug Wetten – siehe „Das Positive“.",
        f"- **Nach Höhe der Quote:** unter {zl(BAENDER[0][1])} kostet eine blinde Wette im Schnitt {vz(kurz_['ertrag'])}, "
        f"ab {zl(BAENDER[-1][0])} sind es {vz(lang['ertrag'])}.",
        f"- **Kombiwetten:** dieselben Wetten einzeln {vz(ak['einzel']['ertrag'])}, als Dreier-Kombi {vz(ak['dreier']['ertrag'])}.",
    ]


def positiv(erg):
    alle = len(erg['buch']) + len(erg['kombi']) + len(erg['wert'])
    wort = {'bestanden': 'bestanden – gesichert', 'genug': 'genug Wetten, nicht gesichert', 'duenn': 'zu wenige Wetten – dünn'}
    z = [f"Von {alle} geprüften Varianten lagen {len(erg['plus'])} in Entwicklung **und** Prüfung im Plus. Nur diese gibt "
         "`analyse.py --plus` als Tipp aus.\n",
         "| Was | Wetten | Treffer | nötig | Ertrag Entwicklung (n) | Ertrag Prüfung (n) | Ertrag gesamt | Unsicherheit | Einordnung |\n"
         "|---|---|---|---|---|---|---|---|---|"]
    for x in erg['plus']:
        d = erg[x['art']][x['id']]
        e, p, g = d['entwicklung'], d['pruefung'], d['gesamt']
        z.append(f"| {x['name']} | {g['n']} | {pz(g['treffer'])} | {pz(g['noetig'])} | {vz(e['ertrag'])} ({e['n']}) | "
                 f"{vz(p['ertrag'])} ({p['n']}) | {vz(g['ertrag'])} | ± {pz(2 * g['fehler'])} | {wort[x['klasse']]} |")
    if not erg['plus']:
        z.append("| nichts | – | – | – | – | – | – | – | – |")
    z.append(f"\n**Wie das zu lesen ist:** „Unsicherheit“ ist die Spanne, in der der wahre Ertrag ebenso gut liegen kann. Ist sie "
             f"größer als der Ertrag, kann das Plus auch Zufall sein – und bei {alle} Versuchen sind ein paar Zeilen im Plus auch "
             "dann zu erwarten, wenn nichts dahintersteckt. Ob das Plus hält, zeigt nur das Protokoll der kommenden Spiele.")
    return z


def bericht(erg):
    name = lambda k: modell.MAERKTE[k][0]
    z = [f"# Prüfbericht „Wertwette“\n",
         f"Stand {erg['stand']}. Erzeugt von `backtest.py` – diese Datei wird nicht von Hand geschrieben.\n",
         "## Ergebnis in Kürze\n", *kurz(erg), "\n## Das Positive\n", *positiv(erg), "\n## Grundlage\n",
         f"- {erg['spiele']} beendete Ligaspiele aus {erg['ligen_zahl']} Ligen (FootyStats), Saisons ab 2022. Europapokal und Nations "
         "League zählen nicht mit (kein Ligabetrieb).",
         f"- **Entwicklung:** Saisons mit Beginn {', '.join(map(str, erg['entwicklung']))} "
         f"({erg['spiele_entwicklung']} Spiele). "
         f"**Prüfung:** Beginn ab {erg['pruefung_ab']} ({erg['spiele_pruefung']} Spiele).",
         "- Jede Wette: 1 Einheit zur Quote aus den Daten. **Ertrag** = Gewinn je gesetzter Einheit. **nötig** = "
         "Trefferquote, ab der die Wetten bei ihren Quoten ohne Verlust wären. **Unsicherheit** = zwei "
         "Standardfehler des Ertrags.",
         f"- **BESTEHT** heißt: Ertrag in Entwicklung und Prüfung über null, mindestens {MIN_PRUEF_WETTEN} Wetten in der "
         "Prüfung, und der Ertrag über alles bleibt auch nach Abzug der Unsicherheit über null.",
         "- Der Stand eines Teams vor einem Spiel enthält nur Spiele, deren Anstoß mindestens zwei Stunden zurückliegt "
         "(geprüft in `selbsttest.py`).",
         "- Fehlende Halbzeitstände und unmögliche Quoten der Quelle gelten als „fehlt“ (`daten.saeubern`).",
         f"- Geprüft wurden {len(erg['buch'])} Regeln, {len(erg['kombi'])} Verbindungen aus Regel und Modell und "
         f"{len(erg['wert'])} Wertwetten-Varianten – zusammen {len(erg['buch']) + len(erg['kombi']) + len(erg['wert'])}. Bei so vielen "
         "Versuchen kann einer durch Zufall gut aussehen; die Schwelle ist dafür nicht verschärft.\n",
         "## 1. Blind auf jeden Markt – das ist die Hürde\n",
         "Wer ohne jede Auswahl immer denselben Markt spielt, verliert die Marge des Buchmachers. Jede Regel muss "
         "besser sein als diese Zeile – und besser als null.\n",
         KOPF.format('Markt')]
    z += [_zeile(name(k), erg['blind'][k]) for k in WETT_MAERKTE]
    z += ["\nDieselben Wetten nach Höhe der Quote (alle Märkte zusammen):\n", KOPF.format('Quote')]
    z += [_zeile(d['band'], d) for d in erg['quotenband']]
    z += ["\n## 2. Die Regeln des Buchs\n", KOPF.format('Regel')]
    for rid, (text, stelle) in regeln.REGELN.items():
        z.append(_zeile(f"**{rid}** {text} *({stelle})*", erg['buch'][rid]))
    z += ["\n## 3. Das Modell gegen den Markt\n",
          "Log-Verlust: je kleiner, desto besser trifft die Wahrscheinlichkeit. „Markt“ ist die Wahrscheinlichkeit aus "
          "den Quoten ohne Marge.\n",
          "| Markt | Modell Entwicklung | Markt Entwicklung | Modell Prüfung | Markt Prüfung |\n|---|---|---|---|---|"]
    for k, g in erg['guete'].items():
        z.append(f"| {k} | {zl(g['entwicklung']['modell'], 4)} | {zl(g['entwicklung']['markt'], 4)} | "
                 f"{zl(g['pruefung']['modell'], 4)} | {zl(g['pruefung']['markt'], 4)} |")
    z.append("\nTrifft das Modell, was es sagt? (alle Saisons)\n")
    for k, faecher in erg['kalibrierung'].items():
        z += [f"\n**{name(k)}**\n", "| Modell sagt | Spiele | Modell im Schnitt | tatsächlich |\n|---|---|---|---|"]
        z += [f"| {f['fach']} | {f['n']} | {pz(f['modell'])} | {pz(f['echt'])} |" for f in faecher]
    z += ["\n## 4. Wertwetten des Modells\n",
          "Gewettet wird, wenn Modell-Wahrscheinlichkeit × Quote − 1 mindestens die Schwelle erreicht "
          f"(beide Teams mit mindestens {MIN_MODELL} Saisonspielen).\n", KOPF.format('Markt, Schwelle')]
    for k in WETT_MAERKTE:
        for sch in SCHWELLEN:
            z.append(_zeile(f"{name(k)}, ab {vz(sch)}", erg['wert'][f"{k}|{sch}"]))
    z += ["\n## 5. Buchregel und Modell zusammen\n",
          "Nur die Spiele, in denen die Buchregel gilt **und** das Modell in derselben Wette Wert sieht "
          "(„Combining Multiple Prompts“, Kap. 6).\n", KOPF.format('Regel')]
    z += [_zeile(f"**{rid}** + Modell", erg['kombi'][rid]) for rid in regeln.REGELN]
    es = erg['escalator']
    g = lambda k: es[k]
    z += ["\n## 6. „Goal Escalator“ (Kap. 4)\n",
          "Das Buch setzt nach einem 0:0 zur Pause schrittweise auf „noch ein Tor“ zu Live-Quoten von 1,25, 1,50 und "
          "2,00. Live-Quoten liefert FootyStats nicht – ein Ertrag lässt sich also nicht rechnen. Rechnen lässt sich, "
          "wie oft nach torlosem Stand noch ein Tor fällt, und welche Quote dazu gerade ohne Verlust wäre:\n",
          "| Torlos bis Minute | Spiele | noch ein Tor | Quote ohne Verlust |\n|---|---|---|---|"]
    for ab in (45, 60, 70, 75, 80):
        d = g(ab)
        z.append(f"| {ab} | {d['n']} | {pz(d['tor'])} | {zl(1 / d['tor'])} |")
    z += [f"\nMit mindestens 5 Ecken in der 1. Halbzeit (das „viel los, aber kein Tor“ des Buchs): {pz(g('ecken5')['tor'])} "
          f"von {g('ecken5')['n']} Spielen; mit weniger Ecken: {pz(g('ecken_unter5')['tor'])} von {g('ecken_unter5')['n']}. "
          "Die Quote 1,25 braucht 80 %, 1,50 braucht 66,7 %, 2,00 braucht 50 %.\n",
          "## 7. „Viel xG, wenig Tore – das Team ist fällig“ (Kap. 1)\n",
          "| Lage aus den letzten 10 Spielen | Fälle | Tore je Spiel zuletzt | xG je Spiel zuletzt | Tore im nächsten Spiel |\n|---|---|---|---|---|"]
    for k, d in sorted(erg['xg'].items()):
        z.append(f"| {k} | {d['n']} | {zl(d['tore_l10'])} | {zl(d['xg_l10'])} | {zl(d['tore_danach'])} |")
    ak = erg['akku']
    z += ["\n## 8. Kombiwetten (Kap. 6, Prompts 51–70)\n",
          "Dieselben Wetten (Regel B6) einmal einzeln, einmal zu Dreier-Kombis je Tag gebündelt:\n",
          f"- einzeln: {ak['einzel']['n']} Wetten, Ertrag {vz(ak['einzel']['ertrag'])}",
          f"- als Dreier-Kombi: {ak['dreier']['n']} Wetten, Treffer {pz(ak['dreier']['treffer'])}, "
          f"Ertrag {vz(ak['dreier']['ertrag'])} (Unsicherheit ± {pz(2 * ak['dreier']['fehler'])})\n",
          "## 9. Ligen (Kap. 7)\n",
          "Anteile über alle Saisons ab 2022; „Ertrag“ = blind immer diesen Markt in dieser Liga gespielt.\n",
          "| Liga | Spiele | Tore je Spiel | Over 2.5 | Ertrag Over 2.5 | BTTS | Ertrag BTTS Ja | Remis | Ertrag Remis | Tor 1. Halbzeit | Tor ab Minute 76 |\n"
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for liga, d in erg['ligen'].items():
        z.append(f"| {liga} | {d['n']} | {zl(d['tore'])} | {pz(d['O25'], 0)} | {vz(d['ertrag_O25'])} | {pz(d['BJ'], 0)} | "
                 f"{vz(d['ertrag_BJ'])} | {pz(d['X'], 0)} | {vz(d['ertrag_X'])} | {pz(d['H1O05'], 0)} | {pz(d['spaet'], 0)} |")
    return "\n".join(z) + "\n"


def stellen(bestand):
    """Stellgroessen nur auf den Entwicklungs-Saisons vergleichen (Log-Verlust 1X2 + Over/Under + BTTS)."""
    for xa in (0.0, 0.4, 0.6, 0.8, 1.0):
        for da in (3.0, 6.0, 10.0):
            for vs in (0.0, 0.5, 1.0):
                st = dict(modell.STELL, xg_anteil=xa, daempfung=da, vorsaison=vs)
                s = [z for z in durchlauf(bestand, st, mit_regeln=False)
                     if z['jahr'] in ENTWICKLUNG and z['nh'] >= MIN_MODELL and z['ng'] >= MIN_MODELL]
                ll = [logloss(s, g, 'modell') for g in (('1', 'X', '2'), ('O25', 'U25'), ('BJ', 'BN'))]
                print(f"xg_anteil {xa:.1f}  daempfung {da:4.1f}  vorsaison {vs:.1f}   1X2 {ll[0]:.4f}  OU {ll[1]:.4f}  "
                      f"BTTS {ll[2]:.4f}  Summe {sum(ll):.4f}", flush=True)


def main():
    b = daten.bestand()
    if not b:
        sys.exit("Kein Zwischenspeicher. Erst: FOOTYSTATS_KEY=\"$APIKEY\" python3 wertwette/daten.py")
    if '--stellen' in sys.argv:
        return stellen(b)
    erg = auswerten(list(durchlauf(b)))
    with open(os.path.join(HIER, 'pruefung.json'), 'w', encoding='utf-8') as f:
        json.dump(erg, f, ensure_ascii=False, indent=1)
    with open(os.path.join(HIER, 'PRUEFBERICHT.md'), 'w', encoding='utf-8') as f:
        f.write(bericht(erg))
    print(f"{erg['spiele']} Spiele gerechnet. Bericht: wertwette/PRUEFBERICHT.md")
    for titel, d in (('Buchregeln', erg['buch']), ('Buchregel + Modell', erg['kombi'])):
        print(titel + ': ' + ', '.join(f"{k} {v['urteil']}" for k, v in d.items()))
    print('Wertwetten, die bestehen:', [k for k, v in erg['wert'].items() if v['urteil'] == 'BESTEHT'] or 'keine')


if __name__ == '__main__':
    main()
