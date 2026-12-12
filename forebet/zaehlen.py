#!/usr/bin/env python3
"""Zählt die Regeln der Auswahl auf dem Datensatz nach (forebet/daten/htft.json).

  python3 forebet/zaehlen.py

Zeigt je Regel: Spiele, Treffer von 100, und dieselbe Zahl getrennt für die frühere und die
spätere Hälfte der Spieltage – liegt beides nah beieinander, ist die Regel stabil.
"""
from regeln import lade_htft, SIEG, BTTS_HINWEISE, quote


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


if __name__ == '__main__':
    main()
