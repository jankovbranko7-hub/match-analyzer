#!/usr/bin/env python3
"""Zählt die Regeln (regeln.py) auf den Datensätzen nach.

  python3 forebet/zaehlen.py

Zeigt je Regel: Spiele, Treffer von 100, und dieselbe Zahl getrennt für die frühere und die
spätere Hälfte der Spieltage – liegt beides nah beieinander, ist die Regel stabil.
"""
import daten, regeln, seiten
from zahlen import fruehe_tage, zaehle


def zeile(name, wette, spiele, frueh):
    z = zaehle(spiele, wette, frueh)
    f = lambda n, q: '–' if not n else '%d von 100 (%d)' % (q, n)
    print('| %s | %s | %d | %s | %s | %s |' % (name, wette, z.n, '–' if not z.n else '%d von 100' % z.q,
                                               f(z.n_frueh, z.q_frueh), f(z.n_spaet, z.q_spaet)))


def main():
    stand = regeln.Stand(daten)
    frueh = {s: fruehe_tage(stand.je[s]) for s in seiten.ALLE}
    print('Beendete Spiele aus 1./2. Ligen (ohne Jugend und Frauen): '
          + ' · '.join('%s %d' % (s.name, len(stand.je[s])) for s in (seiten.X12, seiten.HTFT, seiten.BTTS)))
    print('\n| Regel | Wette | Spiele | Trifft | frühere Spieltage | spätere Spieltage |\n|---|---|---|---|---|---|')
    for r in regeln.REGELN:
        zeile('%s: %s' % (r.seite.name, r.name), r.wette, stand.gruppe(r), frueh[r.seite])
    for wette in ('Heimsieg', 'Auswärtssieg'):
        zeile('1X2 und Halbzeit/Endstand zeigen beide die Wette (★)', wette, stand.doppelt(wette), frueh[seiten.X12])
    zeile('Beide treffen: Ja 60–69 %, 1X2 ohne klaren Favoriten', 'BTTS Ja', stand.btts_ohne_favorit(), frueh[seiten.BTTS])


if __name__ == '__main__':
    main()
