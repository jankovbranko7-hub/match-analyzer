#!/usr/bin/env python3
"""Gemeinsames Gerüst der drei Analysen (analyse_1x2.py, analyse_htft.py, analyse_btts.py).

Jede Analyse ist gleich gebaut: vorn die Kurzfassung „So liest du eine Zeile“, dann
  – was auf der Seite steht (nur Forebets Angaben),
  – wie gut Forebets Zahl stimmt (gegen das, was kam),
  – ab wann daraus eine Wette wird, Gegenprobe mit den anderen Seiten,
  – was nicht trägt,
hinten die Grenzen. Je Abschnitt eine Funktion teil_…(b, L): b ist der Bericht (bericht.py),
L die Lage (die Spiele der Seite). Alle Zahlen werden gezählt, keine steht fest im Text.

Nicht Teil des Systems „Spielbild“ – siehe forebet/README.md.
"""
import collections, os
import daten
from bericht import Bericht, Q
from zahlen import fruehe_tage, spieltage, zaehle

BERICHTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'berichte')


class Lage:
    """Alles, was die Abschnitte brauchen: die Spiele einer Seite und die Trennung früh/spät."""

    def __init__(self, seite):
        self.seite = seite
        self.T = daten.lade(seite)                    # 1./2. Ligen
        self.alle = daten.lade(seite, nur_top=False)  # alle Ligen, nur als Gegenprobe
        self.frueh = fruehe_tage(self.T)
        self.tage = spieltage(self.T)

    def paare_mit(self, andere):
        """Dieselben Spiele auf einer anderen Seite -> Paare (Spiel hier, Spiel dort)."""
        return daten.verknuepfe(self.T, daten.lade(andere))

    def z(self, spiele, wette):
        return zaehle(spiele, wette, self.frueh)

    def q(self, spiele, wette, farbe=True):
        """Zelle „Treffer von 100“."""
        z = self.z(spiele, wette)
        return Q(z.q, z.n, farbe)

    def halb(self, spiele, wette):
        """„früher / später“ als Text."""
        z = self.z(spiele, wette)
        f = lambda q: '–' if q is None else str(q)
        return '%s / %s' % (f(z.q_frueh), f(z.q_spaet))


# ---------------------------------------------------------------- kleine Helfer für Texte
def zahl(n):
    """1234 -> '1.234'"""
    return f'{n:,}'.replace(',', '.')


def schnitt(spiele, feld):
    return round(sum(s[feld] for s in spiele) / len(spiele)) if spiele else None


def drei(werte):
    return ' · '.join('–' if v is None else str(v) for v in werte)


def anteil(spiele, alle):
    return round(100 * len(spiele) / len(alle)) if alle else None


def haeufigste(spiele, feld, k=3):
    """Die k häufigsten Werte eines Felds mit Anteil in %, z. B. '2:1 (34), 2:0 (27)'."""
    c = collections.Counter(s[feld] for s in spiele)
    return ', '.join('%s (%d)' % (e.replace('-', ':'), round(100 * n / len(spiele))) for e, n in c.most_common(k))


def spanne(von, bis, ende=101):
    return 'ab %d' % von if bis >= ende else 'unter %d' % bis if von <= 0 else '%d–%d' % (von, bis - 1)


def mit_spanne(was, von, bis):
    """'1/1 unter 20 %' · 'Tipp 1 mit 45–49 %' · 'Ja ab 70 %'"""
    sp = spanne(von, bis)
    return '%s %s%s %%' % (was, '' if sp[0] in 'au' else 'mit ', sp)


# ---------------------------------------------------------------- Bericht bauen und schreiben
def baue(titel, L, teile):
    b = Bericht(titel, '%s beendete Spiele aus 1. und 2. Ligen (ohne Jugend und Frauen) · %d Spieltage, %s bis %s · '
                       'alle Zahlen „von 100“' % (zahl(len(L.T)), len(L.tage), L.tage[0][:5] + '.', L.tage[-1]))
    for teil in teile:
        teil(b, L)
    return b


def teil_grenzen(b, L):
    b.abschnitt('Grenzen')
    b.text('Gezählt sind %d Spieltage (%s bis %s). Jede Zahl ist getrennt für frühere und spätere Spieltage geprüft; '
           'wo beide weit auseinanderliegen, ist die Aussage unsicher. Die Zahlen zeigen, wie oft etwas eintraf – '
           'nicht, ob sich die Wette bei der Quote lohnt.' % (len(L.tage), L.tage[0][:5] + '.', L.tage[-1]))


def schreibe(b, ziel, argv):
    """Markdown nach `ziel`; mit --html DATEI zusätzlich die Vorlage fürs PDF."""
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    with open(ziel, 'w', encoding='utf-8') as f:
        f.write(b.markdown())
    print('geschrieben:', os.path.relpath(ziel))
    if '--html' in argv:
        vorlage = argv[argv.index('--html') + 1]
        with open(vorlage, 'w', encoding='utf-8') as f:
            f.write(b.html())
        print('geschrieben:', vorlage)
