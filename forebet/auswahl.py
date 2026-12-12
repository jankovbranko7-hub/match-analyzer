#!/usr/bin/env python3
"""Wählt aus Forebet-Spieltagsseiten die Spiele aus, auf die eine Regel passt.

  python3 forebet/auswahl.py DATEI.pdf [DATEI.pdf …]

Es können die Seite „Halbzeit/Endstand“, die Seite „1X2“ oder beide desselben Spieltags
übergeben werden (der Seitentyp wird erkannt). Ausgegeben werden nur Spiele aus 1. und
2. Ligen (ohne Jugend und Frauen):
  1. Sieg-Wetten  – 1X2: getippter Sieger ab 63 % · Halbzeit/Endstand: 1/1 oder 2/2 ab 28 %
                    · liegen beide Seiten vor, steht dabei, ob sie sich stützen
  2. BTTS-Hinweise – aus „Halbzeit/Endstand“, schwächer, kleine Gruppen
Neben jeder Wette steht, wie oft sie bisher aufging (aus forebet/daten/ gezählt). Ist ein
Spiel der Datei schon beendet, steht das Ergebnis dabei – so lässt sich eine alte Seite
nachprüfen.
"""
import os, sys
from parser import lies_pdf, art_von
from regeln import (top_liga, ergaenze, ergaenze_x, lade_htft, lade_x12, verknuepfe, schluessel,
                    sieg_regel, btts_regeln, x12_regel, kombi_regel)

NAME = {'h': 'Halbzeit/Endstand', 'x': '1X2', 'b': 'Beide treffen'}


def bisher(n, q):
    return '%d von 100 (%d Spiele)' % (q, n) if n else 'noch keine Spiele'


def ergebnis(s, wette):
    if not s.get('ft'):
        return '–'
    if wette == 'Heimsieg':
        ok = s['rft'] == '1'
    elif wette == 'Auswärtssieg':
        ok = s['rft'] == '2'
    else:
        ok = s['btts'] == wette.endswith('Ja')
    return '%s %s' % (s['ft'].replace('-', ':'), '✓' if ok else '✗')


def zeit_key(s):
    return (s['tag'][6:], s['tag'][3:5], s['tag'][:2], (s['zeit'] or '').zfill(5))


def main(pdfs):
    daten_h, daten_x = lade_htft(), lade_x12()
    paare = verknuepfe(daten_x, daten_h)
    S, fehler, gelesen = {}, 0, {'h': 0, 'x': 0}
    for pdf in pdfs:
        art = art_von(pdf)
        if art == 'b':
            print('Hinweis: %s ist die Seite „Beide treffen“ – dafür gibt es keine Auswahl-Regel.' % os.path.basename(pdf))
            continue
        for s in lies_pdf(pdf, art):
            if art == 'h':
                gut = s['p'] is not None and s['tht'] and s['tft'] and s['ts']
            else:
                gut = None not in (s['p1'], s['px'], s['p2']) and s['tipp'] and s['ts']
            if not gut:
                fehler += 1
                continue
            s = ergaenze(s) if art == 'h' else ergaenze_x(s)
            e = S.setdefault(schluessel(s), {})
            if art not in e:
                e[art] = s
                gelesen[art] += 1
    spiele = [e for e in S.values() if top_liga(e.get('h') or e.get('x'))]
    eins = lambda e: e.get('h') or e.get('x')
    spiele.sort(key=lambda e: zeit_key(eins(e)))
    tage = sorted({eins(e)['tag'] for e in S.values()}, key=lambda t: (t[6:], t[3:5], t[:2]))
    print('# Forebet-Auswahl %s' % ', '.join(tage))
    print()
    print('Gelesen: ' + ' · '.join('%s %d Spiele' % (NAME[a], gelesen[a]) for a in ('x', 'h') if gelesen[a])
          + ' · davon 1./2. Liga ohne Jugend und Frauen: %d · nicht lesbar: %d' % (len(spiele), fehler))
    print('Grundlage der Zahlen: %d Spiele der 1X2-Seite, %d Spiele der Halbzeit/Endstand-Seite, %d auf beiden (alle beendet, 1./2. Ligen).'
          % (len(daten_x), len(daten_h), len(paare)))

    # ---- 1 · Sieg-Wetten ----
    zeilen = []
    for e in spiele:
        h, x = e.get('h'), e.get('x')
        rh = sieg_regel(h, daten_h) if h else None
        rx = x12_regel(x, daten_x) if x else None
        if not (rh or rx):
            continue
        rk = kombi_regel(x, h, paare) if (h and x) else None
        wette = (rx or rh)[1]
        teile, beste = [], 0
        if rx:
            teile.append('%s → %s' % (rx[0], bisher(rx[2], rx[3]))); beste = max(beste, rx[3] or 0)
        if rh:
            teile.append('Halbzeit/Endstand: %s → %s' % (rh[0], bisher(rh[2], rh[3]))); beste = max(beste, rh[3] or 0)
        rang = 1
        if rk:
            teile.append('%s → %s' % (rk[0], bisher(rk[2], rk[3])))
            rang = 0 if rk[4] else 2
        s = eins(e)
        zeilen.append((rang, -beste, zeit_key(s), '| %s | %s | %s – %s | %s | %s | **%s** | %s | %s |' % (
            s['zeit'] or '?', s['lg'], s['h'], s['g'],
            ('%s mit %d %% (%d · %d · %d)' % (x['tipp'], max(x['p1'], x['px'], x['p2']), x['p1'], x['px'], x['p2'])) if x else '–',
            ('%s mit %d %%' % (h['kl'], h['p'])) if h else '–',
            wette, '<br>'.join(teile), ergebnis(s, wette))))
    zeilen.sort()
    print('\n## 1 · Sieg-Wetten (%d)\n' % len(zeilen))
    if zeilen:
        print('| Zeit | Liga | Spiel | 1X2-Seite (1 · X · 2) | Halbzeit/Endstand | Wette | Bisher | Ergebnis |')
        print('|---|---|---|---|---|---|---|---|')
        for z in zeilen:
            print(z[3])
        if gelesen['h'] and gelesen['x']:
            print('\nReihenfolge: zuerst Spiele, bei denen sich beide Seiten stützen, dann Spiele mit nur einer Regel, '
                  'zuletzt Spiele, bei denen Halbzeit/Endstand den 1X2-Tipp nicht stützt.')
    else:
        print('Kein Spiel erfüllt eine Sieg-Regel.')

    # ---- 2 · BTTS-Hinweise (nur Halbzeit/Endstand) ----
    if gelesen['h']:
        hinw = [(e['h'], r) for e in spiele if e.get('h') for r in btts_regeln(e['h'], daten_h)]
        hinw.sort(key=lambda sr: (sr[1][1], -(sr[1][3] or 0), zeit_key(sr[0])))
        print('\n## 2 · BTTS-Hinweise (%d) – schwächer, kleine Gruppen\n' % len(hinw))
        if hinw:
            print('| Zeit | Liga | Spiel | Halbzeit/Endstand | Wette | Regel | Bisher | Ergebnis |')
            print('|---|---|---|---|---|---|---|---|')
            for s, (regel, wette, n, q) in hinw:
                print('| %s | %s | %s – %s | %s mit %d %%, getippt %s | **%s** | %s | %s | %s |' % (
                    s['zeit'] or '?', s['lg'], s['h'], s['g'], s['kl'], s['p'], s['ts'].replace('-', ':'),
                    wette, regel, bisher(n, q), ergebnis(s, wette)))
        else:
            print('Kein Spiel erfüllt einen BTTS-Hinweis.')
    print('\n„Bisher“ zeigt, wie oft die Wette in den bisherigen Spieltagen aufging – nicht, ob sie sich bei der Quote lohnt.')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
