#!/usr/bin/env python3
"""Wählt aus einer Forebet-Seite „Halbzeit/Endstand“ die Spiele aus, auf die eine Regel passt.

  python3 forebet/auswahl.py DATEI.pdf [DATEI.pdf …]

Ausgegeben werden nur Spiele aus 1. und 2. Ligen (ohne Jugend und Frauen):
  1. Sieg-Wetten  – getippt 1/1 oder 2/2 ab der Prozentstufe aus forebet/regeln.py
  2. BTTS-Hinweise – schwächer, kleine Gruppen
Neben jeder Wette steht, wie oft sie bisher aufging (aus forebet/daten/htft.json gezählt).
Ist ein Spiel der Datei schon beendet, steht das Ergebnis dabei – so lässt sich eine alte
Seite nachprüfen.
"""
import os, sys
from parser import lies_pdf
from regeln import top_liga, ergaenze, lade_htft, sieg_regel, btts_regeln, norm


def zeile(s, regel, wette, n, q, fertig=False):
    bisher = '%d von 100 (%d Spiele)' % (q, n) if n else 'noch keine Spiele'
    erg = ' | –' if fertig else ''
    if s.get('ft'):
        if wette == 'Heimsieg':
            ok = s['rft'] == '1'
        elif wette == 'Auswärtssieg':
            ok = s['rft'] == '2'
        else:
            ok = s['btts'] == wette.endswith('Ja')
        erg = ' | %s %s' % (s['ft'].replace('-', ':'), '✓' if ok else '✗')
    return '| %s | %s | %s – %s | %s mit %d %%, getippt %s | **%s** | %s | %s%s |' % (
        s['zeit'] or '?', s['lg'], s['h'], s['g'], s['kl'], s['p'], s['ts'].replace('-', ':'),
        wette, regel, bisher, erg)


def main(pdfs):
    daten = lade_htft()
    G, fehler = [], 0
    for pdf in pdfs:
        for s in lies_pdf(pdf, 'h'):
            if s['p'] is None or not s['tht'] or not s['tft'] or not s['ts']:
                fehler += 1
                continue
            G.append(ergaenze(s))
    gesehen, E = set(), []
    for s in G:
        k = (s['tag'], norm(s['h']), norm(s['g']))
        if k not in gesehen:
            gesehen.add(k)
            E.append(s)
    top = sorted((s for s in E if top_liga(s)), key=lambda s: (s['tag'][6:], s['tag'][3:5], s['tag'][:2], (s['zeit'] or '').zfill(5)))
    tage = sorted({s['tag'] for s in E}, key=lambda t: (t[6:], t[3:5], t[:2]))
    print('# Forebet-Auswahl %s' % ', '.join(tage))
    print()
    print('Gelesen: %d Spiele · davon 1./2. Liga ohne Jugend und Frauen: %d · nicht lesbar: %d' % (len(E), len(top), fehler))
    print('Grundlage der Zahlen: %d beendete Spiele aus 1./2. Ligen.' % len(daten))
    fertig = any(s.get('ft') for s in top)
    kopf = '| Zeit | Liga | Spiel | Forebet | Wette | Regel | Bisher |' + (' Ergebnis |' if fertig else '')
    strich = '|---|---|---|---|---|---|---|' + ('---|' if fertig else '')

    sieg = [(s, sieg_regel(s, daten)) for s in top]
    sieg = [(s, r) for s, r in sieg if r]
    sieg.sort(key=lambda sr: -(sr[1][3] or 0))
    print('\n## 1 · Sieg-Wetten (%d)\n' % len(sieg))
    if sieg:
        print(kopf); print(strich)
        for s, r in sieg:
            print(zeile(s, *r, fertig=fertig))
    else:
        print('Kein Spiel erfüllt eine Sieg-Regel.')

    hinw = [(s, r) for s in top for r in btts_regeln(s, daten)]
    hinw.sort(key=lambda sr: (sr[1][1], -(sr[1][3] or 0)))
    print('\n## 2 · BTTS-Hinweise (%d) – schwächer, kleine Gruppen\n' % len(hinw))
    if hinw:
        print(kopf); print(strich)
        for s, r in hinw:
            print(zeile(s, *r, fertig=fertig))
    else:
        print('Kein Spiel erfüllt einen BTTS-Hinweis.')
    print('\n„Bisher“ zeigt, wie oft die Wette in den bisherigen Spieltagen aufging – nicht, ob sie sich bei der Quote lohnt.')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
