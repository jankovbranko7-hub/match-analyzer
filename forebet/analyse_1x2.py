#!/usr/bin/env python3
"""Gründliche Analyse der Forebet-Seite „1X2“: Was sagen die drei Prozentzahlen wirklich?

  python3 forebet/analyse_1x2.py                 schreibt forebet/berichte/1x2.md
  python3 forebet/analyse_1x2.py --html DATEI    zusätzlich die Vorlage fürs PDF

Der Bericht entsteht jedes Mal neu aus forebet/daten/ – alle Zahlen darin sind gezählt, keine
steht fest im Text. Aufbau des Berichts = Aufbau dieser Datei: je Abschnitt eine Funktion.

  1  Was auf der Seite steht            (nur Forebets Angaben)
  2  Wie gut die drei Zahlen stimmen    (Forebets Zahl gegen das, was kam)
  3  Der Abstand Heim minus Gast        (die eine Größe, die den Sieger erklärt)
  4  Sieg-Wetten: ab wann die Zahl trägt
  5  Gegenprobe mit „Halbzeit/Endstand“
  6  Unentschieden
  7  Beide treffen
  8  Welche Ergebnisse tatsächlich kommen
  vorn: Kurzfassung „So liest du eine Zeile“ · hinten: Grenzen

Nicht Teil des Systems „Spielbild“ – siehe forebet/README.md.
"""
import collections, os, sys
import daten, regeln, seiten
from bericht import Bericht, Q
from zahlen import WETTEN, baender, fruehe_tage, spieltage, verteilung, von100, zaehle

ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'berichte', '1x2.md')
NAME = {'1': 'Heimsieg', 'X': 'Unentschieden', '2': 'Auswärtssieg'}


class Lage:
    """Alles, was die Abschnitte brauchen: die Spiele und die Trennung früh/spät."""

    def __init__(self):
        self.T = daten.lade(seiten.X12)                    # 1./2. Ligen
        self.alle = daten.lade(seiten.X12, nur_top=False)  # alle Ligen, nur als Gegenprobe
        self.frueh = fruehe_tage(self.T)
        self.paare = daten.verknuepfe(self.T, daten.lade(seiten.HTFT))
        self.tage = spieltage(self.T)

    def z(self, spiele, wette):
        return zaehle(spiele, wette, self.frueh)

    def q(self, spiele, wette):
        z = self.z(spiele, wette)
        return Q(z.q, z.n)

    def halb(self, spiele, wette):
        """„früher / später“ als Text."""
        z = self.z(spiele, wette)
        f = lambda q: '–' if q is None else str(q)
        return '%s / %s' % (f(z.q_frueh), f(z.q_spaet))


def zahl(n):
    """1234 -> '1.234'"""
    return f'{n:,}'.replace(',', '.')


def schnitt(spiele, feld):
    return round(sum(s[feld] for s in spiele) / len(spiele)) if spiele else None


def drei(werte):
    return ' · '.join('–' if v is None else str(v) for v in werte)


def haeufigste(spiele, feld, k=3):
    c = collections.Counter(s[feld] for s in spiele)
    return ', '.join('%s (%d)' % (e.replace('-', ':'), round(100 * n / len(spiele))) for e, n in c.most_common(k))


def tipp_text(tipp, von, bis):
    """'Tipp 1 unter 45 %' · 'Tipp 1 mit 45–49 %' · 'Tipp 1 ab 68 %'"""
    sp = spanne(von, bis)
    return 'Tipp %s %s%s %%' % (tipp, '' if sp[0] in 'au' else 'mit ', sp)


def spanne(von, bis, ende=101):
    return 'ab %d' % von if bis >= ende else 'unter %d' % bis if von <= 0 else '%d–%d' % (von, bis - 1)


# ------------------------------------------------------------------ 1 · Was auf der Seite steht
def teil_seite(b, L):
    A = L.alle
    groesste = sum(1 for s in A if s['pt'] == {'1': s['p1'], 'X': s['px'], '2': s['p2']}[s['tipp']])
    passt = sum(1 for s in A if daten.ausgang(s['ta'], s['tb']) == s['tipp'])
    b.abschnitt('1 · Was auf der Seite steht', 'Nur Forebets eigene Angaben – noch nichts gezählt, was herauskam.')
    b.text('In jeder Zeile stehen **drei Prozentzahlen**: Forebets Chance für Heimsieg (1), Unentschieden (X) und '
           'Auswärtssieg (2). Zusammen ergeben sie 100. Daneben stehen der **Tipp** (1, X oder 2) und ein '
           '**getipptes Ergebnis**.')
    b.text('Der Tipp ist keine eigene Auskunft: Er ist immer die größte der drei Zahlen (%s von %s Zeilen). Auch das '
           'getippte Ergebnis sagt denselben Sieger wie der Tipp (%s von %s). Neu ist am getippten Ergebnis nur, '
           '**wie deutlich** Forebet es sieht – je höher die Zahl des Tipps, desto höher das getippte Ergebnis:'
           % (zahl(groesste), zahl(len(A)), zahl(passt), zahl(len(A))))
    zeilen = []
    for tipp, feld, grenzen in (('1', 'p1', (0, 45, 55, 63, 101)), ('X', 'px', (0, 40, 50, 101)), ('2', 'p2', (0, 45, 55, 63, 101))):
        for von, bis, g in baender([s for s in L.T if s['tipp'] == tipp], lambda s: s[feld], grenzen):
            zeilen.append((NAME[tipp], spanne(von, bis) + ' %', zahl(len(g)), haeufigste(g, 'ts')))
    b.tabelle(('Forebet tippt', 'mit', 'Spiele', 'häufigste getippte Ergebnisse (Anteil in %)'), zeilen)
    b.merke('Die Zeile enthält also nur eine Auskunft: die drei Zahlen. Tipp und getipptes Ergebnis leiten sich daraus ab.')


# ------------------------------------------------------------------ 2 · Wie gut die Zahlen stimmen
def teil_stimmen(b, L):
    T = L.T
    b.abschnitt('2 · Wie gut stimmen die drei Zahlen?',
                'Wenn Forebet „50“ schreibt – kommt es dann in 50 von 100 Spielen?')
    zeilen = []
    for von, bis in zip((0, 20, 30, 40, 50, 60, 70), (20, 30, 40, 50, 60, 70, 101)):
        zeile = ['Forebet schreibt %s' % spanne(von, bis)]
        for feld, wette in (('p1', 'Heimsieg'), ('px', 'Unentschieden'), ('p2', 'Auswärtssieg')):
            g = [s for s in T if von <= s[feld] < bis]
            zeile += [Q(von100(g, WETTEN[wette]), len(g), farbe=False), zahl(len(g)) if g else '–']
        zeilen.append(zeile)
    b.tabelle(('', 'Heimsieg kam', 'Spiele', 'Remis kam', 'Spiele', 'Auswärtssieg kam', 'Spiele'), zeilen,
              'Lesebeispiel: Schreibt Forebet beim Heimteam 50–59, hat es in %d von 100 Spielen gewonnen.'
              % von100([s for s in T if 50 <= s['p1'] < 60], WETTEN['Heimsieg']))
    f = (schnitt(T, 'p1'), schnitt(T, 'px'), schnitt(T, 'p2'))
    t = verteilung(T)
    fa = (schnitt(L.alle, 'p1'), schnitt(L.alle, 'px'), schnitt(L.alle, 'p2'))
    ta = verteilung(L.alle)
    b.text('Über alle %s Spiele: Forebet schreibt im Schnitt **%s** (1 · X · 2), tatsächlich kam **%s**. '
           'In allen Ligen zusammen (%s Spiele) dasselbe Bild: %s gegen %s.'
           % (zahl(len(T)), drei(f), drei(t), zahl(len(L.alle)), drei(fa), drei(ta)))
    b.merke('Die Heim-Zahl ist durchgehend zu niedrig (im Schnitt %d Punkte). Dafür ist die X-Zahl zu hoch (%d Punkte) '
            'und die Gast-Zahl leicht zu hoch (%d Punkte). Forebet rechnet den Heimvorteil zu klein und das Remis zu groß.'
            % (t[0] - f[0], f[1] - t[1], f[2] - t[2]))


# ------------------------------------------------------------------ 3 · Abstand
ABSTAND = ((-101, -50, 'Gast 50 und mehr vorn'), (-50, -30, 'Gast 30–49 vorn'), (-30, -10, 'Gast 10–29 vorn'),
           (-10, 10, 'fast gleich (unter 10)'), (10, 30, 'Heim 10–29 vorn'), (30, 50, 'Heim 30–49 vorn'),
           (50, 101, 'Heim 50 und mehr vorn'))


def teil_abstand(b, L):
    T = L.T
    b.abschnitt('3 · Die eine Größe: Abstand zwischen Heim-Zahl und Gast-Zahl',
                'Drei Zahlen, die zusammen 100 ergeben, sind eigentlich zwei. Welche davon erklärt den Sieger?')
    b.text('Zieht man die Gast-Zahl von der Heim-Zahl ab, bekommt man den **Abstand**. Beispiel: 52 · 28 · 20 → '
           'Heim um 32 vorn. Sortiert nach diesem Abstand sieht man, was Forebet schreibt und was kam:')
    zeilen = []
    for von, bis, name in ABSTAND:
        g = [s for s in T if von <= s['d'] < bis]
        zeilen.append((name, zahl(len(g)), drei((schnitt(g, 'p1'), schnitt(g, 'px'), schnitt(g, 'p2'))), drei(verteilung(g)),
                       L.halb(g, 'Heimsieg'), L.halb(g, 'Auswärtssieg')))
    b.tabelle(('Abstand bei Forebet', 'Spiele', 'Forebet schreibt 1 · X · 2', 'tatsächlich kam 1 · X · 2',
               'Heimsieg früher / später', 'Auswärtssieg früher / später'), zeilen,
              '„Forebet schreibt“: Schnitt der drei Zahlen in der Gruppe. „früher / später“: dieselbe Zahl getrennt für die '
              'erste und die zweite Hälfte der Spieltage – liegt beides nah beieinander, ist die Aussage stabil.')
    gleich = [s for s in T if -10 <= s['d'] < 10]
    v = verteilung(gleich)
    waage = [s for s in T if -15 <= s['d'] <= -6]
    w = verteilung(waage)
    b.merke('Sieht Forebet beide gleichauf, gewinnt in Wirklichkeit das Heimteam %d von 100, der Gast nur %d. '
            'Wirklich ausgeglichen ist ein Spiel erst, wenn Forebet den Gast um 6 bis 15 vorn sieht '
            '(dann kam %s, %s Spiele).' % (v[0], v[2], drei(w), zahl(len(waage))))
    b.text('Deshalb lohnt bei einem knappen Tipp der Blick auf die **zweitgrößte Zahl**. Steht dort das X, ist der '
           'Gegner klein und der Abstand groß; steht dort der Gegner, ist das Spiel in Wahrheit offen:')
    zeilen = []
    for tipp, feld, gegner, wette in (('1', 'p1', 'p2', 'Heimsieg'), ('2', 'p2', 'p1', 'Auswärtssieg')):
        for von, bis, g in baender([s for s in T if s['tipp'] == tipp], lambda s: s[feld], (0, 45, 55, 101)):
            x2 = [s for s in g if s['px'] > s[gegner]]
            g2 = [s for s in g if s['px'] <= s[gegner]]
            zeilen.append((tipp_text(tipp, von, bis), L.q(x2, wette), len(x2), L.halb(x2, wette),
                           L.q(g2, wette), len(g2), L.halb(g2, wette)))
    b.tabelle(('Forebet tippt', 'X ist Zweiter: Sieg von 100', 'Spiele', 'früher / später',
               'Gegner ist Zweiter: Sieg von 100', 'Spiele', 'früher / später'), zeilen,
              'Stabil ist der Unterschied nur bei Tipps unter 45 %. Darüber schwankt er zwischen den Spieltagen.')


# ------------------------------------------------------------------ 4 · Sieg-Wetten
def teil_sieg(b, L):
    T = L.T
    b.abschnitt('4 · Sieg-Wetten: ab wann trägt die Zahl?',
                'Jede Stufe einzeln (nicht „ab“), damit man sieht, wo der Sprung liegt.')
    for tipp, feld, wette in (('1', 'p1', 'Heimsieg'), ('2', 'p2', 'Auswärtssieg')):
        zeilen = []
        for von, bis, g in baender([s for s in T if s['tipp'] == tipp], lambda s: s[feld], (0, 45, 50, 55, 60, 63, 68, 101)):
            zeilen.append((tipp_text(tipp, von, bis), len(g), L.q(g, wette), L.halb(g, wette),
                           drei(verteilung(g))))
        b.tabelle(('Forebet tippt', 'Spiele', '%s von 100' % wette, 'früher / später', 'tatsächlich 1 · X · 2'), zeilen)
    stufen = []
    for r in regeln.SIEG:
        if r.seite is seiten.X12:
            for t in r.stufen:
                g = regeln.sieg_gruppe(r, T, stufe=t)
                stufen.append(('Tipp %s ab %d %%' % (r.tipp, t), r.wette, len(g), L.q(g, r.wette), L.halb(g, r.wette)))
    b.text('Zusammengefasst als Stufen „ab“ – so stehen sie in der Auswahl:')
    b.tabelle(('Forebet tippt', 'Wette', 'Spiele', 'trifft von 100', 'früher / später'), stufen)
    h = [s for s in T if s['tipp'] == '1']
    g = [s for s in T if s['tipp'] == '2']
    band = lambda r, feld, von, bis, wette: von100([s for s in r if von <= s[feld] < bis], WETTEN[wette])
    b.merke('Unter 60 %% ist ein Sieg-Tipp keine Wette (Heim-Tipps %d, Gast-Tipps %d von 100). Von 63 bis 67 %% wird es '
            'besser (Heim %d, Gast %d), der eigentliche Sprung liegt bei **68 %%**: Heim %d, Gast %d von 100. '
            'Die Stufe „ab 63 %%“ sieht nur deshalb so gut aus, weil die Spiele ab 68 %% darin stecken.'
            % (band(h, 'p1', 0, 60, 'Heimsieg'), band(g, 'p2', 0, 60, 'Auswärtssieg'),
               band(h, 'p1', 63, 68, 'Heimsieg'), band(g, 'p2', 63, 68, 'Auswärtssieg'),
               band(h, 'p1', 68, 101, 'Heimsieg'), band(g, 'p2', 68, 101, 'Auswärtssieg')))
    b.text('Beim Gast liegt alles tiefer als beim Heimteam: Ein Gast-Tipp mit 55–59 %% gewinnt %d von 100 – nicht mehr '
           'als ein Heim-Tipp unter 45 %% (%d).'
           % (band(g, 'p2', 55, 60, 'Auswärtssieg'), band(h, 'p1', 0, 45, 'Heimsieg')))
    b.text('Hilft das getippte Ergebnis zusätzlich? Bei gleicher Zahl verglichen: knapp getippt (ein Tor Unterschied) '
           'gegen deutlich getippt (zwei Tore und mehr):')
    zeilen = []
    for tipp, feld, wette in (('1', 'p1', 'Heimsieg'), ('2', 'p2', 'Auswärtssieg')):
        for von, bis, gr in baender([s for s in T if s['tipp'] == tipp], lambda s: s[feld], (0, 45, 55, 63, 101)):
            knapp = [s for s in gr if abs(s['ta'] - s['tb']) == 1]
            klar = [s for s in gr if abs(s['ta'] - s['tb']) >= 2]
            zeilen.append((tipp_text(tipp, von, bis), L.q(knapp, wette), len(knapp), L.q(klar, wette), len(klar)))
    b.tabelle(('Forebet tippt', 'knapp getippt: Sieg von 100', 'Spiele', 'deutlich getippt: Sieg von 100', 'Spiele'), zeilen,
              'Im mittleren Bereich bringt ein deutlich getipptes Ergebnis ein paar Punkte, ab 63 % nichts mehr. '
              'Eine eigene Regel trägt es nicht.')


# ------------------------------------------------------------------ 5 · Gegenprobe Halbzeit/Endstand
def teil_gegenprobe(b, L):
    P = L.paare
    b.abschnitt('5 · Gegenprobe mit der Seite „Halbzeit/Endstand“',
                'Dasselbe Spiel auf Forebets zweiter Seite: Stützt sie den Sieger oder nicht?')
    b.text('%s Spiele stehen auf beiden Seiten. Tippt die 1X2-Seite einen Sieger, zeigt „Halbzeit/Endstand“ entweder '
           'denselben Sieger schon zur Pause (1/1 bzw. 2/2) oder ein Remis zur Pause (X/1 bzw. X/2):'
           % zahl(len(P)))
    zeilen = []
    for tipp, feld, wette in (('1', 'p1', 'Heimsieg'), ('2', 'p2', 'Auswärtssieg')):
        kl, xkl = '%s/%s' % (tipp, tipp), 'X/%s' % tipp
        for von, bis in ((50, 60), (60, 101)):
            gr = [(x, h) for x, h in P if x['tipp'] == tipp and von <= x[feld] < bis]
            for name, f in (('%s ab %d %%' % (kl, regeln.KOMBI_HTFT), lambda h: h['kl'] == kl and h['p'] >= regeln.KOMBI_HTFT),
                            ('%s unter %d %%' % (kl, regeln.KOMBI_HTFT), lambda h: h['kl'] == kl and h['p'] < regeln.KOMBI_HTFT),
                            (xkl, lambda h: h['kl'] == xkl)):
                g = [x for x, h in gr if f(h)]
                if g:
                    zeilen.append((tipp_text(tipp, von, bis), name, len(g), L.q(g, wette), L.halb(g, wette)))
    b.tabelle(('1X2-Seite', '„Halbzeit/Endstand“ zeigt', 'Spiele', 'Sieg von 100', 'früher / später'), zeilen)
    b.merke('Ein Sieg-Tipp der 1X2-Seite hält am besten, wenn „Halbzeit/Endstand“ denselben Sieger schon zur Pause '
            'vorn sieht (1/1 bzw. 2/2 ab %d %%). Zeigt sie X/1 oder X/2, fällt derselbe Tipp deutlich ab.'
            % regeln.KOMBI_HTFT)


# ------------------------------------------------------------------ 6 · Unentschieden
def teil_remis(b, L):
    T = L.T
    X = [s for s in T if s['tipp'] == 'X']
    b.abschnitt('6 · Unentschieden', 'Was ist ein X-Tipp wert – und ab welcher Zahl?')
    zeilen = []
    for von, bis, g in baender(X, lambda s: s['px'], (0, 40, 45, 50, 55, 101)):
        zeilen.append((tipp_text('X', von, bis), len(g), L.q(g, 'Unentschieden'), L.halb(g, 'Unentschieden'),
                       drei(verteilung(g))))
    b.tabelle(('Forebet tippt', 'Spiele', 'Remis von 100', 'früher / später', 'tatsächlich 1 · X · 2'), zeilen)
    v = verteilung(X)
    alle_x = von100(T, WETTEN['Unentschieden'])
    hoch = [s for s in X if s['px'] >= 55]
    b.merke('Tippt Forebet X, kommt das Remis in %d von 100 – kaum öfter als in jedem beliebigen Spiel (%d). '
            'Häufiger als das Remis gewinnt bei einem X-Tipp das Heimteam (%d von 100). Als Wette taugt der X-Tipp nicht.'
            % (v[1], alle_x, v[0]))
    b.text('Einzige Ausnahme: X ab 55 %% – da kam das Remis in %d von 100. Das sind aber nur %d Spiele in drei Wochen; '
           'zu wenig für eine Regel, höchstens zum Weiterbeobachten.' % (von100(hoch, WETTEN['Unentschieden']), len(hoch)))


# ------------------------------------------------------------------ 7 · Beide treffen
def teil_btts(b, L):
    T = L.T
    b.abschnitt('7 · Beide treffen', 'Lässt sich aus den drei Zahlen oder dem getippten Ergebnis BTTS lesen?')
    gruppen = (
        ('alle Spiele', lambda s: True, 'BTTS Ja'),
        ('getipptes Ergebnis mit Toren für beide (1:1, 2:1, 1:2 …)', lambda s: s['ta'] > 0 and s['tb'] > 0, 'BTTS Ja'),
        ('getipptes Ergebnis zu null (1:0, 2:0, 0:1 …)', lambda s: (s['ta'] == 0) != (s['tb'] == 0), 'BTTS Ja'),
        ('fast gleich (Abstand unter 10)', lambda s: abs(s['d']) < 10, 'BTTS Ja'),
        ('getippt 2:3', lambda s: s['ts'] == '2-3', 'BTTS Ja'),
        ('getippt 0:0', lambda s: s['ts'] == '0-0', 'BTTS Nein'),
        ('klarer Favorit (Abstand ab 40)', lambda s: abs(s['d']) >= 40, 'BTTS Nein'),
        ('Tipp 1 ab 64 %', lambda s: s['tipp'] == '1' and s['p1'] >= 64, 'BTTS Nein'),
    )
    zeilen = []
    for name, f, wette in gruppen:
        g = [s for s in T if f(s)]
        zeilen.append((name, wette, zahl(len(g)), L.q(g, wette), L.halb(g, wette)))
    b.tabelle(('Forebet zeigt', 'Wette', 'Spiele', 'trifft von 100', 'früher / später'), zeilen)
    b.merke('Nein. Ob Forebet beiden ein Tor tippt oder nicht, macht nur wenige Punkte aus; nichts kommt stabil über '
            'gut 60 von 100. Für BTTS ist die 1X2-Seite nicht die richtige Seite.')


# ------------------------------------------------------------------ 8 · tatsächliche Ergebnisse
def teil_ergebnisse(b, L):
    T = L.T
    b.abschnitt('8 · Welche Ergebnisse tatsächlich kommen',
                'Trifft das getippte Ergebnis – und wie gewinnt der Favorit?')
    sieg = lambda s: s['rft'] == s['tipp']
    gruppen = (
        ('Tipp 1 ab 63 %', lambda s: s['tipp'] == '1' and s['p1'] >= 63),
        ('Tipp 1 mit 50–62 %', lambda s: s['tipp'] == '1' and 50 <= s['p1'] < 63),
        ('Tipp 2 ab 63 %', lambda s: s['tipp'] == '2' and s['p2'] >= 63),
        ('Tipp X', lambda s: s['tipp'] == 'X'),
    )
    zeilen = []
    for name, f in gruppen:
        g = [s for s in T if f(s)]
        zeilen.append((name, len(g), haeufigste(g, 'ft', 5),
                       Q(von100(g, lambda s: s['ft'] == s['ts']), len(g), farbe=False),
                       Q(von100(g, lambda s: sieg(s) and min(s['hg'], s['ag']) == 0), len(g), farbe=False)
                       if name != 'Tipp X' else '–'))
    b.tabelle(('Forebet tippt', 'Spiele', 'häufigste Endstände (Anteil in %)', 'getipptes Ergebnis genau getroffen',
               'Sieg zu null'), zeilen)
    b.merke('Das getippte Ergebnis trifft genau nur in rund %d von 100 Spielen – es ist eine Richtung, keine Wette. '
            'Gewinnt der klare Heim-Favorit, dann etwa jedes zweite Mal zu null.'
            % von100(T, lambda s: s['ft'] == s['ts']))


# ------------------------------------------------------------------ Kurzfassung (steht vorn)
def teil_kurz(b, L):
    T = L.T
    sieg = lambda tipp, von, bis: von100([s for s in T if s['tipp'] == tipp and von <= s['p' + tipp] < bis],
                                         WETTEN['Heimsieg' if tipp == '1' else 'Auswärtssieg'])
    mit_h = regeln.kombi_gruppe('1', True, L.paare)
    ohne_h = regeln.kombi_gruppe('1', False, L.paare)
    mit_g = regeln.kombi_gruppe('2', True, L.paare)
    ohne_g = regeln.kombi_gruppe('2', False, L.paare)
    b.abschnitt('Das Wichtigste zuerst: So liest du eine Zeile',
                'Die Begründung zu jedem Schritt steht in den Abschnitten 1 bis 8.')
    b.tabelle(('Schritt', 'Was du ansiehst', 'Was es bedeutet'), (
        ('1', 'Heim-Zahl (links) und Gast-Zahl (rechts)', 'Der Abstand zeigt, wer vorn ist. Das Heimteam ist in '
         'Wirklichkeit immer ein Stück stärker, als Forebet schreibt – „gleichauf“ heißt Heimvorteil. (Abschnitt 2, 3)'),
        ('2', 'X-Zahl (Mitte)', 'Für Sieg-Wetten übergehen. Ein X-Tipp ist keine Wette; öfter gewinnt dann das Heimteam. (Abschnitt 6)'),
        ('3', 'Tipp 1 oder Tipp 2 mit 63–67 %', 'Mittlere Stufe: Heimsieg %d, Auswärtssieg %d von 100. Nur mit Schritt 5. (Abschnitt 4)'
         % (sieg('1', 63, 68), sieg('2', 63, 68))),
        ('4', 'Tipp 1 oder Tipp 2 ab 68 %', 'Starke Stufe: Heimsieg %d, Auswärtssieg %d von 100. (Abschnitt 4)'
         % (sieg('1', 68, 101), sieg('2', 68, 101))),
        ('5', 'dasselbe Spiel auf „Halbzeit/Endstand“', '1/1 bzw. 2/2 ab %d %% → der Tipp steht (Heim %d, Gast %d von 100, '
         'bei Tipps ab %d %%). Steht dort etwas anderes, vor allem X/1 oder X/2 → Vorsicht (Heim %d, Gast %d). (Abschnitt 5)'
         % (regeln.KOMBI_HTFT, von100(mit_h, WETTEN['Heimsieg']), von100(mit_g, WETTEN['Auswärtssieg']), regeln.KOMBI_X12,
            von100(ohne_h, WETTEN['Heimsieg']), von100(ohne_g, WETTEN['Auswärtssieg']))),
        ('6', 'getipptes Ergebnis', 'Zeigt nur, wie deutlich Forebet es sieht. Kein eigener Grund für eine Wette, '
         'nichts für BTTS. (Abschnitt 1, 7, 8)'),
    ))


# ------------------------------------------------------------------ Grenzen
def teil_grenzen(b, L):
    b.abschnitt('Grenzen')
    b.text('Gezählt sind %d Spieltage (%s bis %s) – gut drei Wochen. Jede Zahl ist getrennt für frühere und spätere '
           'Spieltage geprüft; wo beide weit auseinanderliegen, ist die Aussage unsicher. Die Zahlen zeigen, wie oft '
           'etwas eintraf – nicht, ob sich die Wette bei der Quote lohnt.' % (len(L.tage), L.tage[0][:5] + '.', L.tage[-1]))


TEILE = (teil_kurz, teil_seite, teil_stimmen, teil_abstand, teil_sieg, teil_gegenprobe, teil_remis, teil_btts,
         teil_ergebnisse, teil_grenzen)


def baue():
    L = Lage()
    b = Bericht('Forebet-Seite „1X2“: Was die drei Zahlen wirklich sagen',
                '%s beendete Spiele aus 1. und 2. Ligen (ohne Jugend und Frauen) · %d Spieltage, %s bis %s · '
                'alle Zahlen „von 100“' % (f'{len(L.T):,}'.replace(',', '.'), len(L.tage), L.tage[0][:5] + '.', L.tage[-1]))
    for teil in TEILE:
        teil(b, L)
    return b


def main(argv):
    b = baue()
    os.makedirs(os.path.dirname(ZIEL), exist_ok=True)
    with open(ZIEL, 'w', encoding='utf-8') as f:
        f.write(b.markdown())
    print('geschrieben:', os.path.relpath(ZIEL))
    if '--html' in argv:
        ziel = argv[argv.index('--html') + 1]
        with open(ziel, 'w', encoding='utf-8') as f:
            f.write(b.html())
        print('geschrieben:', ziel)


if __name__ == '__main__':
    main(sys.argv[1:])
