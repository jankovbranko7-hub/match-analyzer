#!/usr/bin/env python3
"""Zählen: wie oft etwas eintraf – insgesamt und getrennt nach früheren und späteren Spieltagen.

Eine Aussage gilt hier nur als stabil, wenn sie in beiden Hälften der Spieltage ähnlich
ausfällt. Deshalb trägt jede Zählung beide Hälften mit.

Nicht Teil des Systems „Spielbild“ – siehe forebet/README.md.
"""
import collections
from daten import tag_key

# Was als Treffer einer Wette zählt
WETTEN = {
    'Heimsieg': lambda s: s['rft'] == '1',
    'Unentschieden': lambda s: s['rft'] == 'X',
    'Auswärtssieg': lambda s: s['rft'] == '2',
    'BTTS Ja': lambda s: s['btts'],
    'BTTS Nein': lambda s: not s['btts'],
    'Über 2,5': lambda s: s['tore'] > 2,
}


def von100(spiele, trifft):
    """Treffer von 100 (gerundet) – None, wenn keine Spiele."""
    return round(100 * sum(1 for s in spiele if trifft(s)) / len(spiele)) if spiele else None


def spieltage(daten):
    return sorted({s['tag'] for s in daten}, key=tag_key)


def fruehe_tage(daten):
    """Die frühere Hälfte der Spieltage."""
    tage = spieltage(daten)
    return set(tage[:len(tage) // 2])


Zaehlung = collections.namedtuple('Zaehlung', 'n q n_frueh q_frueh n_spaet q_spaet')


def zaehle(spiele, trifft, frueh):
    """Zählt eine Gruppe: Spiele, Treffer von 100, dasselbe für frühere und spätere Spieltage.
    trifft: Funktion oder Name einer Wette; frueh: Menge der früheren Spieltage."""
    trifft = WETTEN.get(trifft, trifft)
    A = [s for s in spiele if s['tag'] in frueh]
    B = [s for s in spiele if s['tag'] not in frueh]
    return Zaehlung(len(spiele), von100(spiele, trifft), len(A), von100(A, trifft), len(B), von100(B, trifft))


def baender(spiele, wert, grenzen):
    """Teilt nach einem Wert in Bänder [g0, g1), [g1, g2) … -> Liste (von, bis, Gruppe), leere fallen weg."""
    out = []
    for von, bis in zip(grenzen, grenzen[1:]):
        g = [s for s in spiele if von <= wert(s) < bis]
        if g:
            out.append((von, bis, g))
    return out


def verteilung(spiele):
    """Tatsächlicher Ausgang einer Gruppe: (Heimsieg, Unentschieden, Auswärtssieg) von 100."""
    return tuple(von100(spiele, WETTEN[w]) for w in ('Heimsieg', 'Unentschieden', 'Auswärtssieg'))
