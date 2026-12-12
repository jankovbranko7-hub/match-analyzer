#!/usr/bin/env python3
"""Wählt aus Forebet-Spieltagsseiten die Spiele aus, auf die eine Regel passt.

  python3 forebet/auswahl.py DATEI.pdf [DATEI.pdf …]

Es können die Seite „1X2“, die Seite „Halbzeit/Endstand“ oder beide desselben Spieltags
übergeben werden (die Seite wird erkannt). Ausgegeben werden nur Spiele aus 1. und 2. Ligen
(ohne Jugend und Frauen):
  1. Sieg-Wetten   – 1X2: getippter Sieger ab 63 % · Halbzeit/Endstand: 1/1 oder 2/2 ab 28 %
                     · liegen beide Seiten vor, steht dabei, ob sie sich stützen
  2. BTTS-Hinweise – aus „Halbzeit/Endstand“, schwächer, kleine Gruppen
Neben jeder Wette steht, wie oft sie bisher aufging (aus forebet/daten/ gezählt). Ist ein
Spiel der Datei schon beendet, steht das Ergebnis dabei – so lässt sich eine alte Seite
nachprüfen. Die Regeln selbst stehen in regeln.py.
"""
import os, sys
import daten, regeln, seiten
from ligen import top_liga
from parser import lies_pdf, seite_von
from zahlen import WETTEN, spieltage

H, X = seiten.HTFT, seiten.X12


def lies_spieltag(pdfs):
    """PDFs -> {Spiel: {Seite: Angaben}}, dazu Zahl der gelesenen Spiele je Seite und der Lesefehler."""
    spiele, gelesen, fehler = {}, {H: 0, X: 0}, 0
    for pdf in pdfs:
        seite = seite_von(pdf)
        if seite not in gelesen:
            print('Hinweis: %s ist die Seite „%s“ – dafür gibt es keine Auswahl-Regel.' % (os.path.basename(pdf), seite.name))
            continue
        for s in lies_pdf(pdf, seite):
            if not seite.gelesen(s):
                fehler += 1
                continue
            e = spiele.setdefault(daten.schluessel(s), {})
            if seite not in e:
                e[seite] = daten.ergaenze(s, seite)
                gelesen[seite] += 1
    return spiele, gelesen, fehler


def bisher(t):
    return '%d von 100 (%d Spiele)' % (t.q, t.n) if t.n else 'noch keine Spiele'


def ergebnis(s, wette):
    if not s.get('ft'):
        return '–'
    return '%s %s' % (s['ft'].replace('-', ':'), '✓' if WETTEN[wette](s) else '✗')


def sieg_wetten(spiele, daten_h, daten_x, paare):
    """-> Tabellenzeilen der Sieg-Wetten, sortiert: beide Seiten stützen sich · eine Regel · stützt nicht."""
    zeilen = []
    for e in spiele:
        h, x = e.get(H), e.get(X)
        rh = regeln.sieg_regel(h, H, daten_h) if h else None
        rx = regeln.sieg_regel(x, X, daten_x) if x else None
        if not (rh or rx):
            continue
        teile, rang = [], 1
        if rx:
            teile.append('%s → %s' % (rx.text, bisher(rx)))
        if rh:
            teile.append('Halbzeit/Endstand: %s → %s' % (rh.text, bisher(rh)))
        kombi = regeln.kombi_regel(x, h, paare) if (h and x) else None
        if kombi:
            teile.append('%s → %s' % (kombi[0].text, bisher(kombi[0])))
            rang = 0 if kombi[1] else 2
        beste = max(r.q or 0 for r in (rx, rh) if r)
        wette = (rx or rh).wette
        s = h or x
        zeilen.append((rang, -beste, daten.zeit_key(s), '| %s | %s | %s – %s | %s | %s | **%s** | %s | %s |' % (
            s['zeit'] or '?', s['lg'], s['h'], s['g'],
            ('%s mit %d %% (%d · %d · %d)' % (x['tipp'], x['pt'], x['p1'], x['px'], x['p2'])) if x else '–',
            ('%s mit %d %%' % (h['kl'], h['p'])) if h else '–',
            wette, '<br>'.join(teile), ergebnis(s, wette))))
    return [z[3] for z in sorted(zeilen)]


def btts_hinweise(spiele, daten_h):
    hinw = [(e[H], t) for e in spiele if e.get(H) for t in regeln.hinweise(e[H], daten_h)]
    hinw.sort(key=lambda st: (st[1].wette, -(st[1].q or 0), daten.zeit_key(st[0])))
    return ['| %s | %s | %s – %s | %s mit %d %%, getippt %s | **%s** | %s | %s | %s |' % (
        s['zeit'] or '?', s['lg'], s['h'], s['g'], s['kl'], s['p'], s['ts'].replace('-', ':'),
        t.wette, t.text, bisher(t), ergebnis(s, t.wette)) for s, t in hinw]


def main(pdfs):
    daten_h, daten_x = daten.lade(H), daten.lade(X)
    paare = daten.verknuepfe(daten_x, daten_h)
    alle, gelesen, fehler = lies_spieltag(pdfs)
    eins = lambda e: e.get(H) or e.get(X)
    spiele = sorted((e for e in alle.values() if top_liga(eins(e))), key=lambda e: daten.zeit_key(eins(e)))
    print('# Forebet-Auswahl %s' % ', '.join(spieltage([eins(e) for e in alle.values()])))
    print()
    print('Gelesen: ' + ' · '.join('%s %d Spiele' % (s.name, gelesen[s]) for s in (X, H) if gelesen[s])
          + ' · davon 1./2. Liga ohne Jugend und Frauen: %d · nicht lesbar: %d' % (len(spiele), fehler))
    print('Grundlage der Zahlen: %d Spiele der 1X2-Seite, %d Spiele der Halbzeit/Endstand-Seite, %d auf beiden (alle beendet, 1./2. Ligen).'
          % (len(daten_x), len(daten_h), len(paare)))

    zeilen = sieg_wetten(spiele, daten_h, daten_x, paare)
    print('\n## 1 · Sieg-Wetten (%d)\n' % len(zeilen))
    if zeilen:
        print('| Zeit | Liga | Spiel | 1X2-Seite (1 · X · 2) | Halbzeit/Endstand | Wette | Bisher | Ergebnis |')
        print('|---|---|---|---|---|---|---|---|')
        print('\n'.join(zeilen))
        if gelesen[H] and gelesen[X]:
            print('\nReihenfolge: zuerst Spiele, bei denen sich beide Seiten stützen, dann Spiele mit nur einer Regel, '
                  'zuletzt Spiele, bei denen Halbzeit/Endstand den 1X2-Tipp nicht stützt.')
    else:
        print('Kein Spiel erfüllt eine Sieg-Regel.')

    if gelesen[H]:
        zeilen = btts_hinweise(spiele, daten_h)
        print('\n## 2 · BTTS-Hinweise (%d) – schwächer, kleine Gruppen\n' % len(zeilen))
        if zeilen:
            print('| Zeit | Liga | Spiel | Halbzeit/Endstand | Wette | Regel | Bisher | Ergebnis |')
            print('|---|---|---|---|---|---|---|---|')
            print('\n'.join(zeilen))
        else:
            print('Kein Spiel erfüllt einen BTTS-Hinweis.')
    print('\n„Bisher“ zeigt, wie oft die Wette in den bisherigen Spieltagen aufging – nicht, ob sie sich bei der Quote lohnt.')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
