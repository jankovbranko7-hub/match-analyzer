#!/usr/bin/env python3
"""Vorwaertstest des Programms "Playbook": wertet die Papierwetten in playbook/protokoll.csv aus.

    FOOTYSTATS_KEY="$APIKEY" python3 playbook/auswerten.py

Jede offene Zeile, deren Spiel beendet ist, bekommt ihr Ergebnis (G gewonnen, V verloren, P Einsatz
zurueck) und den Gewinn bei 1 Einheit Einsatz. Gerechnet wird mit `eigene_quote`, wenn dort eine Quote
eingetragen ist (die Quote, die es beim eigenen Buchmacher gab), sonst mit `quote_daten`. Zeilen ohne
Quote zaehlen nur fuer die Trefferquote. Danach die Bilanz je Strategie.
"""
import csv, os, sys
from collections import defaultdict

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import daten
from strategien import NACH_NR, MARKTNAME, ergebnis
from scan import PROTOKOLL, SPALTEN


def zahl(s):
    try:
        return float(str(s).replace(',', '.'))
    except ValueError:
        return None


def de(x, n=2):
    return f"{x:+.{n}f}".replace('.', ',')


def auswerten(zeilen, spiele):
    """Traegt Ergebnis und Gewinn in offene Zeilen ein. Rueckgabe: Zahl der neu ausgewerteten Zeilen."""
    nach_id = {str(m['id']): m for m in spiele}
    neu = 0
    for r in zeilen:
        if r['ergebnis'] not in ('offen', ''):
            continue
        m = nach_id.get(str(r['id']))
        if not m or m['status'] != 'complete':
            if m and m['status'] in ('canceled', 'suspended'):
                r['ergebnis'] = 'abgesagt'
            continue
        e = ergebnis(r['markt'], m)
        if e is None:
            r['ergebnis'] = 'nicht erfasst'
            continue
        r['ergebnis'] = e
        q = zahl(r['eigene_quote']) or zahl(r['quote_daten'])
        r['gewinn'] = '' if not q else round(q - 1 if e == 'G' else 0.0 if e == 'P' else -1.0, 2)
        neu += 1
    return neu


def bilanz(zeilen):
    je = defaultdict(lambda: {'n': 0, 'g': 0, 'p': 0, 'mit': 0, 'summe': 0.0})
    for r in zeilen:
        if r['ergebnis'] not in ('G', 'V', 'P'):
            continue
        b = je[(int(r['nr']), r['variante'], r['markt'].partition(':')[0], r['einstufung'])]
        b['n'] += 1
        b['g'] += r['ergebnis'] == 'G'
        b['p'] += r['ergebnis'] == 'P'
        if r['gewinn'] != '':
            b['mit'] += 1
            b['summe'] += float(r['gewinn'])
    return je


if __name__ == '__main__':
    if not os.path.exists(PROTOKOLL):
        sys.exit("playbook/protokoll.csv gibt es noch nicht: erst scan.py mit --eintragen.")
    with open(PROTOKOLL, newline='') as fh:
        zeilen = list(csv.DictReader(fh))
    neu = auswerten(zeilen, daten.lade(frisch=True, still=True))
    with open(PROTOKOLL, 'w', newline='') as fh:
        s = csv.DictWriter(fh, fieldnames=SPALTEN)
        s.writeheader()
        s.writerows(zeilen)
    offen = sum(1 for r in zeilen if r['ergebnis'] in ('offen', ''))
    print(f"{neu} Zeilen neu ausgewertet, {offen} noch offen, {len(zeilen)} insgesamt.\n")
    print("| Nr. | Strategie | Wette | Einstufung im Test | Wetten | Treffer | mit Quote | Bilanz (Einheiten) | je Wette |")
    print("|---|---|---|---|---|---|---|---|---|")
    ges = {'mit': 0, 'summe': 0.0}
    for (nr, variante, art, ein), b in sorted(bilanz(zeilen).items()):
        ent = b['n'] - b['p']
        tq = f"{100 * b['g'] / ent:.1f} %".replace('.', ',') if ent else '–'
        je = f"{100 * b['summe'] / b['mit']:+.1f} %".replace('.', ',') if b['mit'] else '–'
        print(f"| {nr} | {NACH_NR[nr]['name']}{' · ' + variante if variante else ''} | {MARKTNAME[art]} | {ein} | "
              f"{b['n']} | {b['g']} ({tq}) | {b['mit']} | {de(b['summe'])} | {je} |")
        ges['mit'] += b['mit']
        ges['summe'] += b['summe']
    if ges['mit']:
        print(f"\nAlle Wetten mit Quote: {ges['mit']}, Bilanz {de(ges['summe'])} Einheiten "
              f"({de(100 * ges['summe'] / ges['mit'], 1)} % je Wette).")
    print("\nEine Strategie gilt im Vorwärtstest erst ab 100 ausgewerteten Wetten als beurteilbar.")
