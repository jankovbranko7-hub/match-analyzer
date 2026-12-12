#!/usr/bin/env python3
"""Die Regeln der Auswahl – als Liste, nicht als Programm.

Hier steht, *was* ausgewählt wird. Die Trefferzahlen stehen nicht im Code: Sie werden bei
jedem Aufruf aus forebet/daten/ gezählt (zahlen.py) und wachsen mit jedem aufgenommenen
Spieltag mit. Geändert wird an diesen Regeln nur auf das Ja des Nutzers.

Drei Arten:
  SIEG     Sieg-Wette mit Stufen: Forebet tippt etwas (1/1, 2/2 auf „Halbzeit/Endstand“;
           1 oder 2 auf „1X2“), und die Prozentzahl dazu erreicht eine Stufe.
  KOMBI    Beide Seiten zusammen: stützt „Halbzeit/Endstand“ den Sieger der 1X2-Seite?
  HINWEIS  BTTS-Hinweise aus „Halbzeit/Endstand“ – schwächer, kleine Gruppen.

Nicht Teil des Systems „Spielbild“ – siehe forebet/README.md.
"""
import collections
import seiten
from zahlen import WETTEN, von100

# ---------------------------------------------------------------- Sieg-Wetten mit Stufen
Sieg = collections.namedtuple('Sieg', 'seite tipp wette passt wert stufen')

SIEG = [
    Sieg(seiten.HTFT, '1/1', 'Heimsieg', lambda s: s['kl'] == '1/1', lambda s: s['p'], (28, 30, 32)),
    Sieg(seiten.HTFT, '2/2', 'Auswärtssieg', lambda s: s['kl'] == '2/2', lambda s: s['p'], (28, 32, 33)),
    Sieg(seiten.X12, '1', 'Heimsieg', lambda s: s['tipp'] == '1', lambda s: s['p1'], (63, 66, 68, 70)),
    Sieg(seiten.X12, '2', 'Auswärtssieg', lambda s: s['tipp'] == '2', lambda s: s['p2'], (63, 66, 68, 70)),
]

# ---------------------------------------------------------------- beide Seiten zusammen
# Tippt die 1X2-Seite den Sieger ab KOMBI_X12 %, zeigt die Auswahl, ob „Halbzeit/Endstand“
# ihn stützt: 1/1 bzw. 2/2 ab KOMBI_HTFT %.
KOMBI_X12 = 60
KOMBI_HTFT = 28

# ---------------------------------------------------------------- BTTS-Hinweise
Hinweis = collections.namedtuple('Hinweis', 'name wette passt')

HINWEISE = [
    Hinweis('2/X', 'BTTS Ja', lambda s: s['kl'] == '2/X'),
    Hinweis('2/2 unter 25 %', 'BTTS Ja', lambda s: s['kl'] == '2/2' and s['p'] < 25),
    Hinweis('1/1 unter 20 %', 'BTTS Ja', lambda s: s['kl'] == '1/1' and s['p'] < 20),
    Hinweis('1/1 ab 28 % mit getipptem Gast-Tor', 'BTTS Nein',
            lambda s: s['kl'] == '1/1' and s['p'] >= 28 and s['tb'] > 0),
    Hinweis('X/X mit getipptem 0:0', 'BTTS Nein', lambda s: s['kl'] == 'X/X' and s['ts'] == '0-0'),
]

# ---------------------------------------------------------------- anwenden
Treffer = collections.namedtuple('Treffer', 'text wette n q')


def _bisher(gruppe, wette):
    return len(gruppe), von100(gruppe, WETTEN[wette])


def sieg_gruppe(regel, daten, stufe=None, unter=None):
    """Spiele des Datensatzes, auf die die Regel passt – ab `stufe` oder unter `unter`."""
    g = [s for s in daten if regel.passt(s)]
    if stufe is not None:
        g = [s for s in g if regel.wert(s) >= stufe]
    if unter is not None:
        g = [s for s in g if regel.wert(s) < unter]
    return g


def sieg_regel(s, seite, daten):
    """Passt eine Sieg-Regel der Seite auf das Spiel? -> Treffer oder None."""
    for r in SIEG:
        if r.seite is seite and r.passt(s) and r.wert(s) >= r.stufen[0]:
            stufe = max(t for t in r.stufen if t <= r.wert(s))
            vor = '1X2: ' if seite is seiten.X12 else ''
            return Treffer('%s%s ab %d %%' % (vor, r.tipp, stufe), r.wette, *_bisher(sieg_gruppe(r, daten, stufe), r.wette))
    return None


def kombi_gruppe(tipp, stuetzt, paare):
    """Paare (1X2-Spiel, Halbzeit/Endstand-Spiel): 1X2 tippt `tipp` ab KOMBI_X12 %, und
    Halbzeit/Endstand zeigt tipp/tipp ab KOMBI_HTFT % (stuetzt=True) oder nicht (False)."""
    feld, kl = 'p' + tipp, '%s/%s' % (tipp, tipp)
    return [x for x, h in paare if x['tipp'] == tipp and x[feld] >= KOMBI_X12
            and (h['kl'] == kl and h['p'] >= KOMBI_HTFT) == stuetzt]


def kombi_regel(x, h, paare):
    """Beide Seiten zusammen -> (Treffer, stützt) oder None, wenn die 1X2-Seite den Sieger
    nicht ab KOMBI_X12 % tippt."""
    tipp = x['tipp']
    if tipp not in ('1', '2') or x['p' + tipp] < KOMBI_X12:
        return None
    kl, wette = '%s/%s' % (tipp, tipp), 'Heimsieg' if tipp == '1' else 'Auswärtssieg'
    stuetzt = h['kl'] == kl and h['p'] >= KOMBI_HTFT
    if stuetzt:
        text = 'beide Seiten: %s ab %d %% und %s ab %d %%' % (tipp, KOMBI_X12, kl, KOMBI_HTFT)
    else:
        text = 'aber Halbzeit/Endstand ohne %s ab %d %%' % (kl, KOMBI_HTFT)
    return Treffer(text, wette, *_bisher(kombi_gruppe(tipp, stuetzt, paare), wette)), stuetzt


def hinweise(s, daten):
    """Alle BTTS-Hinweise, die auf das Spiel („Halbzeit/Endstand“) passen -> Liste Treffer."""
    return [Treffer(r.name, r.wette, *_bisher([d for d in daten if r.passt(d)], r.wette))
            for r in HINWEISE if r.passt(s)]
