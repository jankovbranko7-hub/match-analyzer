#!/usr/bin/env python3
"""Zählt die Regeln der Auswahl (regeln.py) auf den Datensätzen nach.

  python3 forebet/zaehlen.py

Zeigt je Regel: Spiele, Treffer von 100, und dieselbe Zahl getrennt für die frühere und die
spätere Hälfte der Spieltage – liegt beides nah beieinander, ist die Regel stabil.
"""
import daten, regeln, seiten
from zahlen import fruehe_tage, spieltage, von100, zaehle, WETTEN

KOPF = '\n| Forebet tippt | Wette | Spiele | Trifft | frühere Spieltage | spätere Spieltage |\n|---|---|---|---|---|---|'


def zeile(name, wette, spiele, frueh):
    z = zaehle(spiele, wette, frueh)
    f = lambda n, q: '–' if not n else '%d von 100 (%d)' % (q, n)
    print('| %s | %s | %d | %s | %s | %s |' % (name, wette, z.n, '–' if not z.n else '%d von 100' % z.q,
                                               f(z.n_frueh, z.q_frueh), f(z.n_spaet, z.q_spaet)))


def stufen(seite, D, frueh):
    for r in regeln.SIEG:
        if r.seite is seite:
            zeile('%s unter %d %%' % (r.tipp, r.stufen[0]), r.wette, regeln.sieg_gruppe(r, D, unter=r.stufen[0]), frueh)
            for t in r.stufen:
                zeile('%s ab %d %%' % (r.tipp, t), r.wette, regeln.sieg_gruppe(r, D, stufe=t), frueh)


def main():
    D = daten.lade(seiten.HTFT)
    frueh, tage = fruehe_tage(D), spieltage(D)
    print('%d beendete Spiele aus 1./2. Ligen (ohne Jugend und Frauen), %d Spieltage: %s' % (len(D), len(tage), ', '.join(t[:5] for t in tage)))
    print('Üblich bei allen Spielen: Heimsieg %d, Auswärtssieg %d, BTTS Ja %d von 100.' % tuple(
        von100(D, WETTEN[w]) for w in ('Heimsieg', 'Auswärtssieg', 'BTTS Ja')))
    print('\n## Sieg-Wetten' + KOPF)
    stufen(seiten.HTFT, D, frueh)
    print('\n## BTTS-Hinweise' + KOPF)
    for r in regeln.HINWEISE:
        zeile(r.name, r.wette, [s for s in D if r.passt(s)], frueh)

    X = daten.lade(seiten.X12)
    if X:
        frueh, tage = fruehe_tage(X), spieltage(X)
        print('\n%d beendete Spiele der 1X2-Seite aus 1./2. Ligen, %d Spieltage: %s' % (len(X), len(tage), ', '.join(t[:5] for t in tage)))
        print('\n## Sieg-Wetten aus der 1X2-Seite' + KOPF)
        stufen(seiten.X12, X, frueh)
        P = daten.verknuepfe(X, D)
        print('\n## Beide Seiten zusammen (%d Spiele auf beiden Seiten)' % len(P) + KOPF)
        for tipp, wette in (('1', 'Heimsieg'), ('2', 'Auswärtssieg')):
            for mit in (True, False):
                zeile('%s ab %d %% %s %s/%s ab %d %%' % (tipp, regeln.KOMBI_X12, 'und' if mit else 'ohne', tipp, tipp, regeln.KOMBI_HTFT),
                      wette, regeln.kombi_gruppe(tipp, mit, P), frueh)


if __name__ == '__main__':
    main()
