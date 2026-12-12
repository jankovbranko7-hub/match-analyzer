#!/usr/bin/env python3
"""Was gespielt wird – fünf einfache Regeln, sonst nichts.

(Nutzer 12.12.2026: „Es soll einfacher formuliert sein eindeutig was gespielt werden kann
ganz einfach.“) Gespielt wird nur die starke Stufe jeder Seite:

  Seite „1X2“                Tipp 1 mit 68 % oder mehr   -> Heimsieg
                             Tipp 2 mit 68 % oder mehr   -> Auswärtssieg
  Seite „Halbzeit/Endstand“  1/1 mit 32 % oder mehr      -> Heimsieg
                             2/2 mit 32 % oder mehr      -> Auswärtssieg
  Seite „Beide treffen“      Ja mit 60 bis 69 %          -> BTTS Ja (schwächer)
                             – nicht, wenn die 1X2-Seite einen klaren Favoriten zeigt

Alles andere wird nicht gespielt. Warum genau diese Grenzen: forebet/berichte/.
Die Trefferzahlen stehen nicht im Code – sie werden bei jedem Aufruf aus forebet/daten/
gezählt. Geändert wird an diesen Regeln nur auf das Ja des Nutzers.

Nicht Teil des Systems „Spielbild“ – siehe forebet/README.md.
"""
import collections
import seiten
from zahlen import WETTEN, von100

X12_AB = 68          # 1X2: Zahl des getippten Siegers
HTFT_AB = 32         # Halbzeit/Endstand: Zahl bei 1/1 oder 2/2
BTTS_VON, BTTS_BIS = 60, 70   # Beide treffen: Ja-Zahl von 60 bis 69
FAVORIT_AB = 25      # 1X2: Heim- und Gast-Zahl so weit auseinander = klarer Favorit -> kein BTTS Ja

Regel = collections.namedtuple('Regel', 'seite name wette passt')

REGELN = [
    Regel(seiten.X12, 'Tipp 1 mit %d %% oder mehr' % X12_AB, 'Heimsieg',
          lambda s: s['tipp'] == '1' and s['p1'] >= X12_AB),
    Regel(seiten.X12, 'Tipp 2 mit %d %% oder mehr' % X12_AB, 'Auswärtssieg',
          lambda s: s['tipp'] == '2' and s['p2'] >= X12_AB),
    Regel(seiten.HTFT, '1/1 mit %d %% oder mehr' % HTFT_AB, 'Heimsieg',
          lambda s: s['kl'] == '1/1' and s['p'] >= HTFT_AB),
    Regel(seiten.HTFT, '2/2 mit %d %% oder mehr' % HTFT_AB, 'Auswärtssieg',
          lambda s: s['kl'] == '2/2' and s['p'] >= HTFT_AB),
    Regel(seiten.BTTS, 'Ja mit %d bis %d %%' % (BTTS_VON, BTTS_BIS - 1), 'BTTS Ja',
          lambda s: BTTS_VON <= s['pj'] < BTTS_BIS),
]


def klarer_favorit(x):
    """Zeigt die 1X2-Seite einen klaren Favoriten? Dann wird BTTS Ja nicht gespielt."""
    return abs(x['d']) >= FAVORIT_AB


def regel_fuer(seite, wette):
    return next(r for r in REGELN if r.seite is seite and r.wette == wette)


Bisher = collections.namedtuple('Bisher', 'n q')


def bisher(spiele, wette):
    """Wie oft die Wette in dieser Gruppe bisher aufging: (Spiele, Treffer von 100)."""
    return Bisher(len(spiele), von100(spiele, WETTEN[wette]))


class Stand:
    """Die bisherigen Spiele je Seite – daraus wird gezählt, wie oft eine Regel aufging."""

    def __init__(self, daten_modul):
        self.je = {s: daten_modul.lade(s) for s in seiten.ALLE}
        self.x_h = daten_modul.verknuepfe(self.je[seiten.X12], self.je[seiten.HTFT])
        self.b_x = daten_modul.verknuepfe(self.je[seiten.BTTS], self.je[seiten.X12])

    def gruppe(self, regel):
        return [s for s in self.je[regel.seite] if regel.passt(s)]

    def doppelt(self, wette):
        """Spiele, bei denen 1X2 und Halbzeit/Endstand dieselbe Sieg-Wette zeigen."""
        rx, rh = regel_fuer(seiten.X12, wette), regel_fuer(seiten.HTFT, wette)
        return [x for x, h in self.x_h if rx.passt(x) and rh.passt(h)]

    def btts_ohne_favorit(self):
        r = regel_fuer(seiten.BTTS, 'BTTS Ja')
        return [b for b, x in self.b_x if r.passt(b) and not klarer_favorit(x)]


Wette = collections.namedtuple('Wette', 'wette warum doppelt bisher')


def sieg_wette(spiel, stand):
    """spiel = {Seite: Angaben}. -> Wette oder None.
    Greift, wenn die 1X2-Seite oder die Seite „Halbzeit/Endstand“ ihre Regel erfüllt."""
    x, h = spiel.get(seiten.X12), spiel.get(seiten.HTFT)
    for wette in ('Heimsieg', 'Auswärtssieg'):
        rx, rh = regel_fuer(seiten.X12, wette), regel_fuer(seiten.HTFT, wette)
        ax, ah = bool(x) and rx.passt(x), bool(h) and rh.passt(h)
        if ax and ah:
            return Wette(wette, '1X2: Tipp %s mit %d %% · Halbzeit/Endstand: %s mit %d %%' % (x['tipp'], x['pt'], h['kl'], h['p']),
                         True, bisher(stand.doppelt(wette), wette))
        if ax:
            return Wette(wette, '1X2: Tipp %s mit %d %%' % (x['tipp'], x['pt']), False, bisher(stand.gruppe(rx), wette))
        if ah:
            return Wette(wette, 'Halbzeit/Endstand: %s mit %d %%' % (h['kl'], h['p']), False, bisher(stand.gruppe(rh), wette))
    return None


def btts_wette(spiel, stand):
    """-> Wette „BTTS Ja“ oder None. Braucht die Seite „Beide treffen“; liegt auch die
    1X2-Seite vor und zeigt sie einen klaren Favoriten, wird nicht gespielt."""
    b, x = spiel.get(seiten.BTTS), spiel.get(seiten.X12)
    r = regel_fuer(seiten.BTTS, 'BTTS Ja')
    if not b or not r.passt(b):
        return None
    if x:
        if klarer_favorit(x):
            return None
        return Wette('BTTS Ja', 'Beide treffen: Ja mit %d %% · 1X2: kein klarer Favorit' % b['pj'], True,
                     bisher(stand.btts_ohne_favorit(), 'BTTS Ja'))
    return Wette('BTTS Ja', 'Beide treffen: Ja mit %d %%' % b['pj'], False, bisher(stand.gruppe(r), 'BTTS Ja'))
