#!/usr/bin/env python3
"""Scanner des Programms "Playbook": welche Strategien des PDF loesen bei kommenden Spielen aus?

    FOOTYSTATS_KEY="$APIKEY" python3 playbook/scan.py 2026-12-12                 (alle Spiele des Tages, deutsche Zeit)
    FOOTYSTATS_KEY="$APIKEY" python3 playbook/scan.py 2026-12-12 --bis 2026-12-14
    FOOTYSTATS_KEY="$APIKEY" python3 playbook/scan.py 2026-12-12 bundesliga      (nur Liga- oder Teamnamen mit diesem Teil)
    ... --eintragen     traegt jede ausgeloeste Wette als Papierwette in playbook/protokoll.csv ein
    ... --frisch        ruft die laufenden Saisons neu ab (sonst hoechstens 6 Stunden alt)

Gemeldet werden nur Strategien, deren Regel vor dem Anpfiff feststeht (art 'vor'). Neben jeder Meldung
steht, wie die Strategie im Test gegen die Vergangenheit abgeschnitten hat (playbook/ergebnisse/backtest.json),
und die Quote, die man mindestens braeuchte. Der Scanner empfiehlt nichts, was der Test nicht traegt.
Ausgabe: Bildschirm und ausgabe/playbook_<Datum>.md.
"""
import csv, json, os, sys, time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import daten
from merkmale import durchlauf
from strategien import REGELN, NACH_NR, PDF_LIGEN, FRUEH, vorab, quote, marktname

BERLIN = ZoneInfo('Europe/Berlin')
PROTOKOLL = os.path.join(HIER, 'protokoll.csv')
SPALTEN = ['eingetragen', 'anstoss', 'id', 'liga', 'heim', 'gast', 'nr', 'variante', 'markt', 'quote_daten',
           'einstufung', 'noetige_quote', 'eigene_quote', 'ergebnis', 'gewinn']


def de(x, n=2):
    return '–' if x is None else f"{x:.{n}f}".replace('.', ',')


def test_zeilen():
    pfad = os.path.join(HIER, 'ergebnisse', 'backtest.json')
    if not os.path.exists(pfad):
        sys.exit("playbook/ergebnisse/backtest.json fehlt: erst playbook/backtest.py laufen lassen.")
    with open(pfad) as f:
        A = json.load(f)
    return {(z['nr'], z['variante'], z['markt'], z['ligen']): z for z in A['zeilen']}, A['stand']


def noetig(z, q):
    """Quote, ab der die Wette im Test gerade getragen haette: (Mittelwert, vorsichtig). q = Quote aus den Daten."""
    if z['typ'] == 'ohne':
        return z.get('noetig'), z.get('noetig_vorsichtig')
    if not z.get('n') or q is None:
        return None, None
    a = q / (1 + z['roi']) if z['roi'] > -1 else None
    b = q / (1 + z['von']) if z['von'] > -1 else None
    return a, b


def beschreibe(z, q):
    if z['typ'] == 'quote':
        if not z.get('n'):
            return "Test: keine Fälle"
        return (f"Test: {z['n']} Wetten, {100 * z['treffer']:.1f} % Treffer, mittlere Quote {de(z['quote'])}, "
                f"Gewinn je Wette {100 * z['roi']:+.1f} % (Bereich {100 * z['von']:+.1f} bis {100 * z['bis']:+.1f} %)").replace('.', ',')
    return (f"Test: {z['n']} Fälle, {100 * z['treffer']:.1f} % Treffer (Bereich {100 * z['von']:.1f} bis "
            f"{100 * z['bis']:.1f} %)").replace('.', ',')


def scan(von, bis, teil=None, frisch=False):
    """Liste von (spiel, [meldung]) fuer noch nicht beendete Ligaspiele im Zeitraum (deutsche Zeit)."""
    T, stand = test_zeilen()
    t0 = datetime.strptime(von, '%Y-%m-%d').replace(tzinfo=BERLIN).timestamp()
    t1 = (datetime.strptime(bis, '%Y-%m-%d').replace(tzinfo=BERLIN) + timedelta(days=1)).timestamp()
    aus = []
    for m, f in durchlauf(daten.lade(frisch=frisch, still=True)):
        if not (t0 <= m['date_unix'] < t1) or m['status'] != 'incomplete':
            continue
        if teil and teil.lower() not in f"{m['liga']} {m['home_name']} {m['away_name']}".lower():
            continue
        v = vorab(m)
        meld = []
        for nr, regel in REGELN.items():
            if NACH_NR[nr]['art'] != 'vor':
                continue
            for variante, markt in regel(v, f, None):
                art = markt.partition(':')[0]
                q = quote(markt, v)
                zeilen = [T.get((nr, variante, art, 'alle Ligen'))]
                if nr in PDF_LIGEN and m['liga'].startswith(PDF_LIGEN[nr]):
                    zeilen.append(T.get((nr, variante, art, 'PDF-Ligen')))
                zeilen = [z for z in zeilen if z]
                if not zeilen:
                    continue
                z = zeilen[0]
                meld.append({'nr': nr, 'variante': variante, 'markt': markt, 'q': q, 'z': z, 'pdf': zeilen[1:],
                             'noetig': noetig(z, q)})
        aus.append((m, f, meld))
    return aus, stand


def text(treffer, stand, von, bis):
    L = [f"# Playbook – Scan {von}" + (f" bis {bis}" if bis != von else ''), "",
         f"Erzeugt {datetime.now(BERLIN).strftime('%d.%m.%Y %H:%M')} (deutsche Zeit). Test gegen die Vergangenheit: Stand {stand}.", "",
         "Gemeldet ist, welche Regeln des PDF bei einem Spiel auslösen – das ist **keine Empfehlung**. Maßgeblich ist "
         "die Einstufung aus dem Test. Bei „nicht bestätigt“ hat die Wette zur Quote aus den Daten Geld verloren; "
         "sie lohnt höchstens, wenn die eigene Quote mindestens die **nötige Quote (vorsichtig)** erreicht. "
         "Strategien mit Schiedsrichter (Nr. 35, 58) lösen erst aus, wenn FootyStats den Schiedsrichter führt.", ""]
    n_m = n_w = 0
    for m, f, meld in treffer:
        if not meld:
            continue
        n_m += 1
        t = datetime.fromtimestamp(m['date_unix'], BERLIN).strftime('%d.%m. %H:%M')
        L += [f"## {m['home_name']} – {m['away_name']}", "",
              f"{m['liga']} · {t} · ID {m['id']} · Spieltag {m.get('game_week')}"
              + (f" · **Frühphase der Saison** (Spieltag ≤ {FRUEH}): Formdaten stammen noch aus der Vorsaison (Nr. 49)"
                 if 1 <= (m.get('game_week') or 0) <= FRUEH else ''), "",
              "| Nr. | Strategie | Wette | Quote (Daten) | Test | Einstufung | nötige Quote (vorsichtig) |", "|---|---|---|---|---|---|---|"]
        for w in sorted(meld, key=lambda w: (w['nr'], w['variante'], w['markt'])):
            n_w += 1
            z = w['z']
            name = NACH_NR[w['nr']]['name'] + (f" · {w['variante']}" if w['variante'] else '')
            a, b = w['noetig']
            test = beschreibe(z, w['q'])
            for p in w['pdf']:
                test += f"<br>nur PDF-Ligen: {beschreibe(p, w['q'])[6:]} – {p['status']}"
            ein = f"**{z['status']}**" if z['status'] in ('bestätigt', 'Beobachtung') else z['status']
            L.append(f"| {w['nr']} | {name} | {marktname(w['markt'], m)} | {de(w['q'])} | {test} | {ein} | {de(a)} ({de(b)}) |")
        L.append("")
    L.insert(4, f"{sum(1 for _ in treffer)} Spiele im Zeitraum, {n_m} mit mindestens einer Meldung, {n_w} Meldungen.")
    L.insert(5, "")
    return "\n".join(L)


def eintragen(treffer):
    alt = []
    if os.path.exists(PROTOKOLL):
        with open(PROTOKOLL, newline='') as fh:
            alt = list(csv.DictReader(fh))
    da = {(r['id'], r['nr'], r['variante'], r['markt']) for r in alt}
    neu = 0
    heute = datetime.now(BERLIN).strftime('%Y-%m-%d %H:%M')
    for m, f, meld in treffer:
        for w in meld:
            k = (str(m['id']), str(w['nr']), w['variante'], w['markt'])
            if k in da:
                continue
            da.add(k)
            neu += 1
            alt.append({'eingetragen': heute,
                        'anstoss': datetime.fromtimestamp(m['date_unix'], BERLIN).strftime('%Y-%m-%d %H:%M'),
                        'id': m['id'], 'liga': m['liga'], 'heim': m['home_name'], 'gast': m['away_name'],
                        'nr': w['nr'], 'variante': w['variante'], 'markt': w['markt'],
                        'quote_daten': '' if w['q'] is None else w['q'], 'einstufung': w['z']['status'],
                        'noetige_quote': '' if w['noetig'][1] is None else round(w['noetig'][1], 2),
                        'eigene_quote': '', 'ergebnis': 'offen', 'gewinn': ''})
    with open(PROTOKOLL, 'w', newline='') as fh:
        s = csv.DictWriter(fh, fieldnames=SPALTEN)
        s.writeheader()
        s.writerows(alt)
    return neu


if __name__ == '__main__':
    arg = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not arg:
        sys.exit(__doc__)
    von = arg[0]
    bis = sys.argv[sys.argv.index('--bis') + 1] if '--bis' in sys.argv else von
    teil = next((a for a in arg[1:] if a != bis), None)
    treffer, stand = scan(von, bis, teil, frisch='--frisch' in sys.argv)
    t = text(treffer, stand, von, bis)
    ziel = os.path.join(os.path.dirname(HIER), 'ausgabe')
    os.makedirs(ziel, exist_ok=True)
    pfad = os.path.join(ziel, f"playbook_{von}{'_' + bis if bis != von else ''}.md")
    with open(pfad, 'w') as fh:
        fh.write(t)
    print(t)
    print(f"\nGespeichert: {os.path.relpath(pfad)}")
    if '--eintragen' in sys.argv:
        print(f"{eintragen(treffer)} neue Papierwetten in playbook/protokoll.csv")
