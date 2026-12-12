#!/usr/bin/env python3
"""Zählt die Regeln der Auswahl auf den Datensätzen nach (forebet/daten/htft.json, x12.json).

  python3 forebet/zaehlen.py

Zeigt je Regel: Spiele, Treffer von 100, und dieselbe Zahl getrennt für die frühere und die
spätere Hälfte der Spieltage – liegt beides nah beieinander, ist die Regel stabil.
"""
from regeln import (lade_htft, lade_x12, verknuepfe, SIEG, BTTS_HINWEISE, X12_SIEG, KOMBI_X12, KOMBI_HTFT, quote)


def haelften(daten):
    tage = sorted({s['tag'] for s in daten}, key=lambda t: (t[6:], t[3:5], t[:2]))
    frueh = set(tage[:len(tage) // 2])
    return [s for s in daten if s['tag'] in frueh], [s for s in daten if s['tag'] not in frueh], tage


def zeile(name, wette, spiele, trifft, A, B):
    n, q = quote(spiele, trifft)
    ids = {id(s) for s in spiele}
    na, qa = quote([s for s in A if id(s) in ids], trifft)
    nb, qb = quote([s for s in B if id(s) in ids], trifft)
    f = lambda n, q: '–' if not n else '%d von 100 (%d)' % (q, n)
    print('| %s | %s | %d | %s | %s | %s |' % (name, wette, n, '–' if not n else '%d von 100' % q, f(na, qa), f(nb, qb)))


def main():
    D = lade_htft()
    A, B, tage = haelften(D)
    print('%d beendete Spiele aus 1./2. Ligen (ohne Jugend und Frauen), %d Spieltage: %s' % (len(D), len(tage), ', '.join(t[:5] for t in tage)))
    print('Üblich bei allen Spielen: Heimsieg %d, Auswärtssieg %d, BTTS Ja %d von 100.' % (
        quote(D, lambda s: s['rft'] == '1')[1], quote(D, lambda s: s['rft'] == '2')[1], quote(D, lambda s: s['btts'])[1]))
    kopf = '\n| Forebet tippt | Wette | Spiele | Trifft | frühere Spieltage | spätere Spieltage |\n|---|---|---|---|---|---|'
    print('\n## Sieg-Wetten' + kopf)
    for kl, stufen, wette, trifft in SIEG:
        r = [s for s in D if s['kl'] == kl]
        zeile('%s unter %d %%' % (kl, stufen[0]), wette, [s for s in r if s['p'] < stufen[0]], trifft, A, B)
        for t in stufen:
            zeile('%s ab %d %%' % (kl, t), wette, [s for s in r if s['p'] >= t], trifft, A, B)
    print('\n## BTTS-Hinweise' + kopf)
    for name, bed, wette in BTTS_HINWEISE:
        ja = wette.endswith('Ja')
        zeile(name, wette, [s for s in D if bed(s)], lambda s: s['btts'] == ja, A, B)

    X = lade_x12()
    if X:
        A, B, tage = haelften(X)
        print('\n%d beendete Spiele der 1X2-Seite aus 1./2. Ligen, %d Spieltage: %s' % (len(X), len(tage), ', '.join(t[:5] for t in tage)))
        print('\n## Sieg-Wetten aus der 1X2-Seite' + kopf)
        for tipp, feld, stufen, wette, trifft in X12_SIEG:
            r = [s for s in X if s['tipp'] == tipp]
            zeile('%s unter %d %%' % (tipp, stufen[0]), wette, [s for s in r if s[feld] < stufen[0]], trifft, A, B)
            for t in stufen:
                zeile('%s ab %d %%' % (tipp, t), wette, [s for s in r if s[feld] >= t], trifft, A, B)
        P = verknuepfe(X, D)
        print('\n## Beide Seiten zusammen (%d Spiele auf beiden Seiten)' % len(P) + kopf)
        for tipp, feld, _, wette, trifft in X12_SIEG:
            kl = '%s/%s' % (tipp, tipp)
            for mit in (True, False):
                g = [a for a, b in P if a['tipp'] == tipp and a[feld] >= KOMBI_X12 and (b['kl'] == kl and b['p'] >= KOMBI_HTFT) == mit]
                zeile('%s ab %d %% %s %s ab %d %%' % (tipp, KOMBI_X12, 'und' if mit else 'ohne', kl, KOMBI_HTFT), wette, g, trifft, A, B)


if __name__ == '__main__':
    main()
