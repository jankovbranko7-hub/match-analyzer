#!/usr/bin/env python3
"""Gründliche Analyse der Forebet-Seite „Halbzeit/Endstand“: Was sagen Tipp und Zahl wirklich?

  python3 forebet/analyse_htft.py                 schreibt forebet/berichte/htft.md
  python3 forebet/analyse_htft.py --html DATEI    zusätzlich die Vorlage fürs PDF

Aufbau wie in analyse.py beschrieben; je Abschnitt eine Funktion:

  vorn  Kurzfassung „So liest du eine Zeile“
  1  Was auf der Seite steht            (nur Forebets Angaben)
  2  Wie gut der Tipp stimmt            (getippt gegen gekommen)
  3  Was die Zahl sagt                  (kam genau dieser Halbzeit/Endstand?)
  4  Sieg-Wetten: ab wann die Zahl trägt
  5  Gegenprobe mit der 1X2-Seite
  6  Die Pause
  7  Unentschieden
  8  Beide treffen
  9  Was tatsächlich kommt
  hinten  Grenzen

Nicht Teil des Systems „Spielbild“ – siehe forebet/README.md.
"""
import os, sys
import analyse, daten, regeln, seiten
from analyse import anteil, drei, haeufigste, mit_spanne, spanne, zahl
from bericht import Q
from zahlen import WETTEN, baender, verteilung, von100

ZIEL = os.path.join(analyse.BERICHTE, 'htft.md')

HAUPT = ('1/1', '2/2', 'X/1', 'X/2', 'X/X')            # die fünf Tipps, die Forebet fast immer gibt
SELTEN = ('1/X', '2/X', '2/1', '1/2')
SIEG = {'1/1': 'Heimsieg', 'X/1': 'Heimsieg', '2/2': 'Auswärtssieg', 'X/2': 'Auswärtssieg', 'X/X': 'Unentschieden'}
STUFEN = (0, 20, 28, 32, 101)                           # unter 20 · 20–27 · 28–31 · ab 32
STUFEN_AB = (28, 30, 32, 34)                            # Stufen „ab“, die der Bericht zeigt
GEGEN_X12 = 60                                          # Gegenprobe: 1X2-Zahl des Siegers ab dieser Zahl

# BTTS-Hinweise aus dieser Seite – kleine Gruppen, nicht Teil der Auswahl, hier nur nachgezählt
HINWEISE = (
    ('2/X', 'BTTS Ja', lambda s: s['kl'] == '2/X'),
    ('2/2 unter 25 %', 'BTTS Ja', lambda s: s['kl'] == '2/2' and s['p'] < 25),
    ('1/1 unter 20 %', 'BTTS Ja', lambda s: s['kl'] == '1/1' and s['p'] < 20),
    ('1/1 ab 28 % mit getipptem Gast-Tor', 'BTTS Nein', lambda s: s['kl'] == '1/1' and s['p'] >= 28 and s['tb'] > 0),
    ('X/X mit getipptem 0:0', 'BTTS Nein', lambda s: s['kl'] == 'X/X' and s['ts'] == '0-0'),
)

genau = lambda s: s['rkl'] == s['kl']                   # genau der getippte Halbzeit/Endstand kam
pause = lambda s: s['rht'] == s['tht']                  # der Pausen-Tipp traf
klasse = lambda D, kl: [s for s in D if s['kl'] == kl]


def band(spiele, von, bis):
    return [s for s in spiele if von <= s['p'] < bis]


# ------------------------------------------------------------------ Kurzfassung (steht vorn)
def teil_kurz(b, L):
    T = L.T
    ab = regeln.HTFT_AB
    q = lambda kl, von, bis: von100(band(klasse(T, kl), von, bis), WETTEN[SIEG[kl]])
    doppelt = lambda kl, tipp: von100([h for h, x in L.paare if h['kl'] == kl and h['p'] >= ab
                                       and x['tipp'] == tipp and x['p' + tipp] >= regeln.X12_AB], WETTEN[SIEG[kl]])
    b.abschnitt('Das Wichtigste zuerst: So liest du eine Zeile',
                'Die Begründung zu jedem Schritt steht in den Abschnitten 1 bis 9.')
    b.tabelle(('Schritt', 'Was du ansiehst', 'Was es bedeutet'), (
        ('1', 'den Tipp, z. B. X/1', 'Zwei Tipps in einem: vorn der Stand zur Pause, hinten der Endstand. Der hintere '
         'Teil ist der Sieger-Tipp. (Abschnitt 1)'),
        ('2', 'steht vorn ein X (X/1, X/2, X/X)', '**Nicht spielen**, bei keiner Zahl: X/1 → Heimsieg %d, X/2 → Auswärtssieg %d, '
         'X/X → Remis %d von 100. Forebet tippt „Remis zur Pause“ viel zu oft. (Abschnitt 2, 4, 7)'
         % (von100(klasse(T, 'X/1'), WETTEN['Heimsieg']), von100(klasse(T, 'X/2'), WETTEN['Auswärtssieg']),
            von100(klasse(T, 'X/X'), WETTEN['Unentschieden']))),
        ('3', '1/1 oder 2/2 unter %d %%' % ab, '**Nicht spielen.** Unter 28 %%: Heimsieg %d, Auswärtssieg %d von 100. '
         '28–%d %%: %d und %d. (Abschnitt 4)' % (q('1/1', 0, 28), q('2/2', 0, 28), ab - 1, q('1/1', 28, ab), q('2/2', 28, ab))),
        ('4', '1/1 oder 2/2 ab %d %%' % ab, '**Spielen:** Heimsieg %d, Auswärtssieg %d von 100. (Abschnitt 4)'
         % (q('1/1', ab, 101), q('2/2', ab, 101))),
        ('5', 'dasselbe Spiel auf der 1X2-Seite', 'Zeigt sie den Sieger ab %d %%, ist die Wette doppelt bestätigt '
         '(Heimsieg %d, Auswärtssieg %d von 100, kleine Gruppen). (Abschnitt 5)'
         % (regeln.X12_AB, doppelt('1/1', '1'), doppelt('2/2', '2'))),
        ('6', 'die Zahl bei X/1, X/2, X/X', 'Übergehen – sie sagt dort nichts. Genau X/1 kommt in rund %d von 100, '
         'ob Forebet 16 %% oder 30 %% schreibt. (Abschnitt 3)' % von100(klasse(T, 'X/1'), genau)),
    ))


# ------------------------------------------------------------------ 1 · Was auf der Seite steht
def teil_seite(b, L):
    T, A = L.T, L.alle
    gleich = sum(1 for s in A if daten.ausgang(s['ta'], s['tb']) == s['tft'])
    b.abschnitt('1 · Was auf der Seite steht', 'Nur Forebets eigene Angaben – noch nichts gezählt, was herauskam.')
    b.text('In jeder Zeile steht ein **Tipp aus zwei Teilen**, z. B. X/1: vorn der Stand zur Pause (1, X oder 2), '
           'hinten der Endstand. Dazu **eine Prozentzahl** – Forebets Chance, dass genau dieser Halbzeit/Endstand '
           'kommt – und ein **getipptes Ergebnis**.')
    b.text('Der hintere Teil des Tipps ist derselbe Sieger wie im getippten Ergebnis (%s von %s Zeilen). Es gibt neun '
           'mögliche Halbzeit/Endstände; deshalb ist die Zahl klein – meist zwischen 15 und 35:'
           % (zahl(gleich), zahl(len(A))))
    zeilen = []
    for kl in HAUPT + SELTEN:
        g = klasse(T, kl)
        ps = sorted(s['p'] for s in g)
        zeilen.append((kl, zahl(len(g)), anteil(g, T), '%d–%d %%' % (ps[len(ps) // 10], ps[-len(ps) // 10 - 1]),
                       haeufigste(g, 'ts')))
    b.tabelle(('Forebet tippt', 'Spiele', 'Anteil in %', 'die Zahl liegt meist bei', 'häufigste getippte Ergebnisse (Anteil in %)'), zeilen,
              '„meist“: die mittleren 80 von 100 Spielen der Gruppe.')
    b.merke('Die Zeile enthält zwei Auskünfte: wer gewinnt (hinterer Teil) und ob er schon zur Pause führt (vorderer '
            'Teil). Die Zahl gehört zum ganzen Halbzeit/Endstand – nicht zum Sieger allein.')


# ------------------------------------------------------------------ 2 · Wie gut der Tipp stimmt
def teil_stimmen(b, L):
    T = L.T
    b.abschnitt('2 · Wie gut stimmt der Tipp?', 'Was Forebet tippt – und was tatsächlich kam.')
    zeilen = []
    for kl in HAUPT + SELTEN:
        g = klasse(T, kl)
        kam = [s for s in T if s['rkl'] == kl]
        zeilen.append((kl, anteil(g, T), anteil(kam, T), L.q(g, genau), L.halb(g, genau),
                       Q(von100(g, lambda s: s['rft'] == s['tft']), len(g), farbe=False),
                       Q(von100(g, pause), len(g), farbe=False)))
    b.tabelle(('Halbzeit/Endstand', 'Forebet tippt ihn in … von 100', 'er kam in … von 100', 'genau getroffen von 100',
               'früher / später', 'hinterer Teil (Endstand) trifft', 'vorderer Teil (Pause) trifft'), zeilen)
    tx = anteil([s for s in T if s['tht'] == 'X'], T)
    rx = von100(T, lambda s: s['rht'] == 'X')
    b.merke('Forebet tippt in %d von 100 Spielen ein Remis zur Pause – tatsächlich steht es zur Pause nur in %d von 100 '
            'remis. Deshalb sind X/1, X/2 und X/X zu oft getippt und 1/1 und 2/2 zu selten. Genau getroffen wird nur '
            '1/1 brauchbar oft (%d von 100).' % (tx, rx, von100(klasse(T, '1/1'), genau)))


# ------------------------------------------------------------------ 3 · Was die Zahl sagt
def teil_zahl(b, L):
    T = L.T
    b.abschnitt('3 · Was sagt die Zahl?',
                'Wenn Forebet eine höhere Zahl schreibt – kommt genau dieser Halbzeit/Endstand dann öfter?')
    zeilen = []
    for von, bis in zip(STUFEN, STUFEN[1:]):
        zeile = ['Forebet schreibt %s %%' % spanne(von, bis)]
        for kl in HAUPT:
            g = band(klasse(T, kl), von, bis)
            zeile += [L.q(g, genau, farbe=False), len(g) or '–']
        zeilen.append(zeile)
    kopf = ['']
    for kl in HAUPT:
        kopf += ['genau %s kam' % kl, 'Spiele']
    b.tabelle(kopf, zeilen)
    b.merke('Nur bei 1/1 und 2/2 steigt die Trefferzahl mit der Zahl. Bei X/1, X/2 und X/X sagt die Zahl nichts – '
            'ob Forebet 16 % oder 30 % schreibt, es kommt gleich oft.')


# ------------------------------------------------------------------ 4 · Sieg-Wetten
def teil_sieg(b, L):
    T = L.T
    b.abschnitt('4 · Sieg-Wetten: ab wann trägt die Zahl?',
                'Jede Stufe einzeln (nicht „ab“), damit man sieht, wo der Sprung liegt.')
    zeilen = []
    for kl in ('1/1', '2/2', 'X/1', 'X/2'):
        for von, bis, g in baender(klasse(T, kl), lambda s: s['p'], STUFEN):
            zeilen.append((mit_spanne(kl, von, bis), SIEG[kl], len(g), L.q(g, SIEG[kl]), L.halb(g, SIEG[kl]), drei(verteilung(g))))
    b.tabelle(('Forebet tippt', 'Wette', 'Spiele', 'trifft von 100', 'früher / später', 'tatsächlich 1 · X · 2'), zeilen)
    stufen = []
    for kl in ('1/1', '2/2'):
        for t in STUFEN_AB:
            g = band(klasse(T, kl), t, 101)
            stufen.append(('%s ab %d %%' % (kl, t), SIEG[kl], len(g), L.q(g, SIEG[kl]), L.halb(g, SIEG[kl])))
    b.text('Dasselbe zusammengefasst als Stufen „ab“. Gespielt wird ab %d %%:' % regeln.HTFT_AB)
    b.tabelle(('Forebet tippt', 'Wette', 'Spiele', 'trifft von 100', 'früher / später'), stufen)
    q = lambda kl, von, bis: von100(band(klasse(T, kl), von, bis), WETTEN[SIEG[kl]])
    b.merke('Der Sprung liegt bei **32 %%**: 1/1 → Heimsieg %d, 2/2 → Auswärtssieg %d von 100. Von 28 bis 31 %% sind es '
            'erst %d und %d – die Stufe „ab 28 %%“ sieht nur deshalb gut aus, weil die Spiele ab 32 %% darin stecken. '
            'X/1 und X/2 tragen auf keiner Stufe.' % (q('1/1', 32, 101), q('2/2', 32, 101), q('1/1', 28, 32), q('2/2', 28, 32)))
    b.text('Hilft das getippte Ergebnis zusätzlich? Bei 1/1 und 2/2 verglichen: knapp getippt (ein Tor Unterschied) '
           'gegen deutlich getippt (zwei Tore und mehr):')
    zeilen = []
    for kl in ('1/1', '2/2'):
        for von, bis, g in baender(klasse(T, kl), lambda s: s['p'], (0, 28, 101)):
            knapp = [s for s in g if abs(s['ta'] - s['tb']) == 1]
            klar = [s for s in g if abs(s['ta'] - s['tb']) >= 2]
            zeilen.append((mit_spanne(kl, von, bis), L.q(knapp, SIEG[kl]), len(knapp), L.q(klar, SIEG[kl]), len(klar)))
    b.tabelle(('Forebet tippt', 'knapp getippt: Sieg von 100', 'Spiele', 'deutlich getippt: Sieg von 100', 'Spiele'), zeilen,
              'Kein klarer Unterschied – das getippte Ergebnis trägt keine eigene Regel.')


# ------------------------------------------------------------------ 5 · Gegenprobe 1X2
def teil_gegenprobe(b, L):
    P = L.paare
    b.abschnitt('5 · Gegenprobe mit der Seite „1X2“',
                'Dasselbe Spiel auf Forebets 1X2-Seite: Wie hoch ist dort die Zahl des Siegers?')
    b.text('%s Spiele stehen auf beiden Seiten. Die 1X2-Seite zeigt für denselben Sieger eine eigene Zahl '
           '(Heim-Zahl bei 1/1 und X/1, Gast-Zahl bei 2/2 und X/2):' % zahl(len(P)))
    zeilen = []
    for kl, feld, tipp in (('1/1', 'p1', '1'), ('2/2', 'p2', '2'), ('X/1', 'p1', '1'), ('X/2', 'p2', '2')):
        for name, f in (('ab 28 %', lambda h: h['p'] >= 28), ('unter 28 %', lambda h: h['p'] < 28)) if kl[0] != 'X' else (('jede Zahl', lambda h: True),):
            for von, bis in ((0, 50), (50, 60), (60, 101)):
                g = [h for h, x in P if h['kl'] == kl and f(h) and x['tipp'] == tipp and von <= x[feld] < bis]
                if len(g) >= 5:
                    zeilen.append(('%s %s' % (kl, name), 'Tipp %s %s %%' % (tipp, spanne(von, bis)), len(g),
                                   L.q(g, SIEG[kl]), L.halb(g, SIEG[kl])))
    b.tabelle(('„Halbzeit/Endstand“', '1X2-Seite', 'Spiele', 'Sieg von 100', 'früher / später'), zeilen,
              'Gruppen mit weniger als 5 Spielen sind weggelassen.')
    b.merke('Am besten hält ein Sieg-Tipp, wenn beide Seiten ihn stark zeigen: 1/1 bzw. 2/2 ab 28 %% und auf der '
            '1X2-Seite der Sieger ab %d %%. Ein X/1 oder X/2 wird auch durch eine hohe 1X2-Zahl keine gute Wette.'
            % GEGEN_X12)


# ------------------------------------------------------------------ 6 · Die Pause
def teil_pause(b, L):
    T = L.T
    b.abschnitt('6 · Die Pause', 'Stimmt der vordere Teil des Tipps – führt der getippte Sieger schon zur Pause?')
    zeilen = []
    for kl, wer in (('1/1', '1'), ('2/2', '2')):
        for von, bis, g in baender(klasse(T, kl), lambda s: s['p'], STUFEN):
            zeilen.append((mit_spanne(kl, von, bis), len(g), L.q(g, lambda s: s['rht'] == wer), L.halb(g, lambda s: s['rht'] == wer),
                           von100(g, lambda s: s['rht'] == 'X'), von100(g, lambda s: s['rht'] not in (wer, 'X'))))
    b.tabelle(('Forebet tippt', 'Spiele', 'führt zur Pause, von 100', 'früher / später', 'Remis zur Pause', 'liegt zur Pause hinten'), zeilen)
    zeilen = []
    for kl in ('X/1', 'X/2', 'X/X'):
        g = klasse(T, kl)
        zeilen.append((kl, len(g), L.q(g, lambda s: s['rht'] == 'X'), L.halb(g, lambda s: s['rht'] == 'X'),
                       von100(g, lambda s: s['rht'] == '1'), von100(g, lambda s: s['rht'] == '2')))
    b.tabelle(('Forebet tippt', 'Spiele', 'Remis zur Pause, von 100', 'früher / später', 'Heim führt', 'Gast führt'), zeilen)
    b.merke('Tippt Forebet ein Remis zur Pause, steht es in knapp der Hälfte der Spiele zur Pause remis – so oft wie in '
            'jedem beliebigen Spiel (%d von 100). Der vordere Teil des Tipps ist bei X/… keine Auskunft. Auch ein '
            'starkes 1/1 oder 2/2 (ab 32 %%) führt nur in %d bzw. %d von 100 Spielen schon zur Pause.'
            % (von100(T, lambda s: s['rht'] == 'X'), von100(band(klasse(T, '1/1'), 32, 101), lambda s: s['rht'] == '1'),
               von100(band(klasse(T, '2/2'), 32, 101), lambda s: s['rht'] == '2')))


# ------------------------------------------------------------------ 7 · Unentschieden
def teil_remis(b, L):
    T = L.T
    X = klasse(T, 'X/X')
    b.abschnitt('7 · Unentschieden', 'Was ist ein X/X wert – und hängt es an der Zahl oder am getippten Ergebnis?')
    zeilen = []
    for von, bis, g in baender(X, lambda s: s['p'], STUFEN):
        zeilen.append((mit_spanne('X/X', von, bis), len(g), L.q(g, 'Unentschieden'), L.halb(g, 'Unentschieden'), drei(verteilung(g))))
    for ts in ('1-1', '0-0', '2-2'):
        g = [s for s in X if s['ts'] == ts]
        zeilen.append(('X/X, getippt %s' % ts.replace('-', ':'), len(g), L.q(g, 'Unentschieden'), L.halb(g, 'Unentschieden'), drei(verteilung(g))))
    b.tabelle(('Forebet tippt', 'Spiele', 'Remis von 100', 'früher / später', 'tatsächlich 1 · X · 2'), zeilen)
    v = verteilung(X)
    b.merke('Tippt Forebet X/X, kommt das Remis in %d von 100 – öfter gewinnt das Heimteam (%d). Die Zahl ändert daran '
            'nichts; mit getipptem 0:0 kommt das Remis sogar nur in %d von 100. Als Wette taugt X/X nicht.'
            % (v[1], v[0], von100([s for s in X if s['ts'] == '0-0'], WETTEN['Unentschieden'])))


# ------------------------------------------------------------------ 8 · Beide treffen
def teil_btts(b, L):
    T = L.T
    b.abschnitt('8 · Beide treffen', 'Lässt sich aus dem getippten Halbzeit/Endstand BTTS lesen?')
    zeilen = [('alle Spiele', 'BTTS Ja', zahl(len(T)), L.q(T, 'BTTS Ja'), L.halb(T, 'BTTS Ja'))]
    for kl in HAUPT:
        g = klasse(T, kl)
        zeilen.append((kl, 'BTTS Ja', len(g), L.q(g, 'BTTS Ja'), L.halb(g, 'BTTS Ja')))
    for name, wette, passt in HINWEISE:
        g = [s for s in T if passt(s)]
        zeilen.append((name, wette, len(g), L.q(g, wette), L.halb(g, wette)))
    b.tabelle(('Forebet tippt', 'Wette', 'Spiele', 'trifft von 100', 'früher / später'), zeilen)
    b.merke('Kaum. Jeder der fünf häufigen Tipps liegt bei rund der Hälfte. Einzelne Sonderfälle kommen auf 60 bis '
            'knapp 70 von 100, sind aber kleine Gruppen und schwanken zwischen den Spieltagen. Gespielt wird daraus nichts.')


# ------------------------------------------------------------------ 9 · Was tatsächlich kommt
def teil_ergebnisse(b, L):
    T = L.T
    b.abschnitt('9 · Was tatsächlich kommt', 'Welcher Halbzeit/Endstand und welche Endstände kommen wirklich?')
    gruppen = (('1/1 ab 32 %', band(klasse(T, '1/1'), 32, 101)), ('1/1 unter 28 %', band(klasse(T, '1/1'), 0, 28)),
               ('2/2 ab 32 %', band(klasse(T, '2/2'), 32, 101)), ('X/1', klasse(T, 'X/1')), ('X/2', klasse(T, 'X/2')),
               ('X/X', klasse(T, 'X/X')))
    b.tabelle(('Forebet tippt', 'Spiele', 'häufigste Halbzeit/Endstände (Anteil in %)', 'häufigste Endstände (Anteil in %)'),
              [(name, len(g), haeufigste(g, 'rkl', 4), haeufigste(g, 'ft', 4)) for name, g in gruppen])
    b.merke('Selbst bei X/1 kommt am häufigsten 1/1 – das Heimteam führt dann schon zur Pause. Wer den genauen '
            'Halbzeit/Endstand spielen will, hat nur bei 1/1 mit hoher Zahl eine brauchbare Trefferzahl.')


TEILE = (teil_kurz, teil_seite, teil_stimmen, teil_zahl, teil_sieg, teil_gegenprobe, teil_pause, teil_remis, teil_btts,
         teil_ergebnisse, analyse.teil_grenzen)


def baue():
    L = analyse.Lage(seiten.HTFT)
    L.paare = L.paare_mit(seiten.X12)
    return analyse.baue('Forebet-Seite „Halbzeit/Endstand“: Was Tipp und Zahl wirklich sagen', L, TEILE)


if __name__ == '__main__':
    analyse.schreibe(baue(), ZIEL, sys.argv[1:])
