#!/usr/bin/env python3
"""Forebet „Halbzeit/Endstand“: was die Prognosen wirklich brachten – mit Quoten, als PDF.

  python3 forebet/htft.py                      Bericht aus den vorhandenen Daten
  python3 forebet/htft.py SPIELTAG.pdf …       erst die beendeten Spiele dieser Forebet-Seiten
                                               aufnehmen („Halbzeit/Endstand“ und, für die
                                               BTTS-Quoten, „Beide treffen“), dann der Bericht
  … --pdf ZIEL.pdf                             Ziel des PDF (sonst ausgabe/Forebet_Halbzeit-Endstand.pdf)
  … --html ZIEL.html                           nur die HTML-Vorlage schreiben, kein PDF

Gezählt wird auf beendeten Spielen aus 1. und 2. Ligen, ohne Jugend und Frauen (ligen.py).
Trefferzahlen auf allen Spielen; die Bilanz nur auf den Spielen, bei denen die Quote auf der
Forebet-Seite steht (Spalte „Koeff.“ = Quote für Forebets HT/FT-Tipp): 1 Einheit je Tipp,
ein Treffer bringt Quote − 1, sonst −1.

BTTS-Wetten: Die Quote dafür steht auf der Seite „Beide treffen“ desselben Spieltags – und dort
nur für die Seite, die Forebet tippt (Ja oder Nein). Die Bilanz „BTTS Ja“ zählt deshalb nur
Spiele, bei denen Forebet dort Ja tippt, „BTTS Nein“ nur die mit Tipp Nein.

Der Bericht zeigt, wie oft etwas eintraf und was es zur Quote brachte. Was er als „Spielen“
nennt, ist auf denselben Spielen gefunden, auf denen es gezählt ist.

Nicht Teil des Systems „Spielbild“ – siehe forebet/README.md.
"""
import collections, os, subprocess, sys, tempfile
import daten, seiten
from parser import lies_pdf, seite_von

HIER = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(HIER, '..', 'ausgabe', 'Forebet_Halbzeit-Endstand.pdf')

# Die Zeile „Spielen“: X/X ab dieser Prozentzahl, mit einem dieser getippten Ergebnisse
XX_AB = 17
XX_ERGEBNISSE = ('1-1', '2-2')
# Stufen der Tabellen: (Name, von, bis ausschließlich)
STUFEN_XX = (('bis 16 %', 0, 17), ('17–19 %', 17, 20), ('20–24 %', 20, 25), ('ab 25 %', 25, 101))
STUFEN_SIEG = (('bis 19 %', 0, 20), ('20–27 %', 20, 28), ('28–31 %', 28, 32), ('ab 32 %', 32, 101))
# Getippte Ergebnisse mit weniger Spielen stehen zusammen in der Zeile „andere“
ERGEBNIS_AB = 10
# Gegenrichtung: Zeilen mit weniger Spielen fehlen in den Tabellen; in die Kurzliste kommen nur
# Zeilen mit mindestens GEGEN_LISTE Spielen
GEGEN_AB = 20
GEGEN_LISTE = 40
GRUPPEN = (('X/X',), ('X/1',), ('X/2',), ('1/1',), ('2/2',), ('1/X', '2/X'), ('1/2', '2/1'))


# ---------------------------------------------------------------- aufnehmen

def nimm_auf(pdfs):
    """Beendete Spiele aus Forebet-PDFs in die Datensätze: „Halbzeit/Endstand“ (die Prognosen)
    und „Beide treffen“ (die BTTS-Quoten). Andere Seiten werden übersprungen."""
    welche = {p: seite_von(p) for p in pdfs}
    for seite in (seiten.HTFT, seiten.BTTS):
        dateien = [p for p in pdfs if welche[p] is seite]
        if not dateien:
            continue
        D = daten.roh(seite)
        da = {daten.schluessel(s) for s in D}
        for pdf in dateien:
            G = lies_pdf(pdf, seite)
            print('%s: %d Zeilen · neu aufgenommen %d · schon vorhanden %d · nicht beendet/unvollständig %d'
                  % ((os.path.basename(pdf), len(G)) + daten.nimm_auf(seite, G, D, da)))
        daten.speichere(seite, D)
        print('%s: %d Spiele' % (os.path.relpath(daten.pfad(seite)), len(D)))
    for p in pdfs:
        if welche[p] not in (seiten.HTFT, seiten.BTTS):
            print('%s: Seite „%s“ – übersprungen' % (os.path.basename(p), welche[p].name))


# ---------------------------------------------------------------- zählen

def beides(s):
    """Halbzeit und Endstand beide wie getippt."""
    return s['rkl'] == s['kl']


def hat_quote(s):
    return isinstance(s.get('koeff'), float)


def anteil(L, bedingung):
    """Wie viele von 100 Spielen aus L erfüllen die Bedingung (None, wenn L leer ist)."""
    return 100.0 * sum(1 for s in L if bedingung(s)) / len(L) if L else None


Geld = collections.namedtuple('Geld', 'n quote bilanz je100')


def geld(L):
    """HT/FT-Wette auf Forebets Tipp, 1 Einheit je Spiel – nur Spiele mit Quote."""
    M = [s for s in L if hat_quote(s)]
    if not M:
        return Geld(0, None, None, None)
    b = sum((s['koeff'] - 1) if beides(s) else -1 for s in M)
    return Geld(len(M), sum(s['koeff'] for s in M) / len(M), b, 100 * b / len(M))


def geld_btts(L, B, tipp):
    """BTTS-Wette (tipp = 'Ja' oder 'Nein'), 1 Einheit je Spiel – nur Spiele, bei denen die
    Seite „Beide treffen“ (B: Schlüssel -> Spiel) genau diese Seite tippt und die Quote zeigt.
    -> (Geld, Treffer von 100 unter diesen Spielen)"""
    trifft = (lambda s: s['btts']) if tipp == 'Ja' else (lambda s: not s['btts'])
    M = [(s, B[daten.schluessel(s)]) for s in L if daten.schluessel(s) in B]
    M = [(s, b) for s, b in M if b['tipp'] == tipp and hat_quote(b)]
    if not M:
        return Geld(0, None, None, None), None
    bil = sum((b['koeff'] - 1) if trifft(s) else -1 for s, b in M)
    return (Geld(len(M), sum(b['koeff'] for s, b in M) / len(M), bil, 100 * bil / len(M)),
            100.0 * sum(1 for s, b in M if trifft(s)) / len(M))


def nach_ergebnis(H, kl):
    """Spiele der Prognose kl, getrennt nach getipptem Ergebnis -> [(Name, Spiele)], häufigste
    zuerst; Ergebnisse mit weniger als ERGEBNIS_AB Spielen zusammen als „andere“."""
    je = collections.defaultdict(list)
    for s in H:
        if s['kl'] == kl:
            je[s['ts']].append(s)
    gross = sorted((L for L in je.values() if len(L) >= ERGEBNIS_AB), key=lambda L: (-len(L), L[0]['ts']))
    rest = [s for L in je.values() if len(L) < ERGEBNIS_AB for s in L]
    out = [(L[0]['ts'].replace('-', ':'), L) for L in gross]
    return out + ([('andere', rest)] if rest else [])


def fruehe_tage(H):
    """Die frühere Hälfte der Spieltage – zum Prüfen, ob etwas in beiden Hälften gleich liegt."""
    tage = sorted({s['tag'] for s in H}, key=daten.tag_key)
    return set(tage[:len(tage) // 2])


# Gegenrichtung zum getippten Endstand, immer als einfache Sieg-Wette (keine doppelte Chance):
# tippt Forebet den Gast, ist es der Heimsieg, tippt Forebet das Heimteam, der Auswärtssieg;
# tippt Forebet Remis, der Sieg, der öfter kam.
SIEG = {'1': ('Heimsieg', lambda s: s['rft'] == '1'), '2': ('Auswärtssieg', lambda s: s['rft'] == '2')}


def gegen_sieg(L):
    """-> (Name der Wette, Bedingung) für die Spiele L einer Zeile (alle mit demselben Endstand-Tipp)."""
    tft = L[0]['tft']
    if tft == '1':
        return SIEG['2']
    if tft == '2':
        return SIEG['1']
    return max(SIEG.values(), key=lambda w: anteil(L, w[1]))


# Gegenrichtung zu Forebets BTTS-Tipp
GEGEN_BTTS = {
    'Ja': ('BTTS Nein', lambda s: not s['btts']),
    'Nein': ('BTTS Ja', lambda s: s['btts']),
}

Gegen = collections.namedtuple('Gegen', 'zeile wette spiele trifft frueh spaet quote')


def zeilen_gegen(H):
    """Die Zeilen der Gegenrichtung: je Prognose und je Prognose mit getipptem Ergebnis
    -> [(Name, Spiele)], nur Zeilen mit mindestens GEGEN_AB Spielen."""
    out = []
    for kl in ('X/X', 'X/1', 'X/2', '1/1', '2/2'):
        out.append((kl + ' – alle', [s for s in H if s['kl'] == kl]))
        out += [('%s, getippt %s' % (kl, name), L) for name, L in nach_ergebnis(H, kl) if name != 'andere']
    return [(name, L) for name, L in out if len(L) >= GEGEN_AB]


def gegen(name, wette, bedingung, L, frueh, quote=None):
    F = [s for s in L if s['tag'] in frueh]
    S = [s for s in L if s['tag'] not in frueh]
    return Gegen(name, wette, len(L), anteil(L, bedingung), anteil(F, bedingung), anteil(S, bedingung), quote)


def gegen_endstand(H):
    frueh = fruehe_tage(H)
    return [gegen(name, *gegen_sieg(L), L=L, frueh=frueh) for name, L in zeilen_gegen(H)]


def gegen_btts(H, B):
    """Je Zeile und je BTTS-Tipp von Forebet (Seite „Beide treffen“): wie oft kam das Gegenteil."""
    frueh = fruehe_tage(H)
    out = []
    for name, L in zeilen_gegen(H):
        for tipp in ('Ja', 'Nein'):
            M = [s for s in L if daten.schluessel(s) in B and B[daten.schluessel(s)]['tipp'] == tipp]
            if len(M) < GEGEN_AB:
                continue
            q = [B[daten.schluessel(s)]['koeff'] for s in M if hat_quote(B[daten.schluessel(s)])]
            wette, bedingung = GEGEN_BTTS[tipp]
            out.append((tipp, gegen(name, wette, bedingung, M, frueh, sum(q) / len(q) if q else None)))
    return out


def tage_im_plus(L):
    je = collections.defaultdict(float)
    for s in L:
        if hat_quote(s):
            je[s['tag']] += (s['koeff'] - 1) if beides(s) else -1
    return sum(1 for v in je.values() if v > 0), len(je)


# ---------------------------------------------------------------- schreiben

def tz(n):
    return '{:,}'.format(n).replace(',', '.')


def pz(L, bedingung):
    a = anteil(L, bedingung)
    return '–' if a is None else '%d&nbsp;%%' % round(a)


def von100(L, bedingung):
    return '%d von 100' % round(anteil(L, bedingung))


def komma(v, stellen=2):
    return ('%.*f' % (stellen, v)).replace('.', ',')


def plusminus(v, stellen=1):
    return ('%+.*f' % (stellen, v)).replace('.', ',').replace('-', '−')


def zelle_geld(v, stellen=1):
    if v is None:
        return '<td class="r">–</td>'
    return '<td class="r %s">%s</td>' % ('plus' if v > 0 else 'minus' if v < 0 else '', plusminus(v, stellen))


def zellen_geld(L):
    g = geld(L)
    return '<td class="r">%s</td><td class="r">%s</td>%s%s' % (
        tz(g.n), komma(g.quote) if g.n else '–', zelle_geld(g.bilanz), zelle_geld(g.je100, 0))


def zellen(*werte):
    return ''.join('<td%s>%s</td>' % ('' if i == 0 else ' class="r"', v) for i, v in enumerate(werte))


GELD_KOPF = ['mit Quote', 'Quote Ø', 'Bilanz', 'je 100 Einsatz']


class Seite:
    """Sammelt die Teile des Berichts als HTML."""

    def __init__(self):
        self.teile = []

    def roh(self, t):
        self.teile.append(t)

    def abschnitt(self, t, neue_seite=False):
        self.roh('<h2%s>%s</h2>' % (' class="neu"' if neue_seite else '', t))

    def text(self, t):
        self.roh('<p>%s</p>' % t)

    def punkte(self, *punkte):
        self.roh('<ul>%s</ul>' % ''.join('<li>%s</li>' % x for x in punkte))

    def tabelle(self, kopf, zeilen, klasse='', summe_unten=False, darueber=''):
        """darueber: fertige Kopfzeile über `kopf` (für Spaltengruppen)."""
        z = ['<tr%s>%s</tr>' % (' class="sum"' if summe_unten and i == len(zeilen) - 1 else '', zeile)
             for i, zeile in enumerate(zeilen)]
        self.roh('<table class="%s"><thead>%s<tr>%s</tr></thead><tbody>%s</tbody></table>'
                 % (klasse, darueber, ''.join('<th>%s</th>' % k for k in kopf), ''.join(z)))

    def html(self):
        return ('<!doctype html><html lang="de"><meta charset="utf-8"><style>%s</style><body>%s</body></html>'
                % (CSS, '\n'.join(self.teile)))


# ---------------------------------------------------------------- die Abschnitte

def kopf(b, H):
    tage = sorted({s['tag'] for s in H}, key=daten.tag_key)
    xx = geld([s for s in H if s['kl'] == 'X/X'])
    b.roh('<h1>Forebet Halbzeit/Endstand – was die Prognosen wirklich brachten</h1>')
    b.roh('<p class="unter">%s Spiele aus 1. und 2. Ligen · %d Spieltage (%s bis %s) · ohne Jugend und Frauen</p>'
          % (tz(len(H)), len(tage), tage[0], tage[-1]))
    b.roh('<div class="kern"><b>X/X als HT/FT-Wette:</b> %s Einheiten auf %d Spielen mit Quote. '
          '<b>Alle Prognosen zusammen:</b> %s Einheiten auf %s Spielen. Halbzeit und Endstand stimmten '
          'beide in %d von %s Spielen (%s).</div>'
          % (plusminus(xx.bilanz), xx.n, plusminus(geld(H).bilanz), tz(geld(H).n),
             sum(map(beides, H)), tz(len(H)), pz(H, beides)))
    b.text('<b>So ist gerechnet:</b> Trefferzahlen auf allen Spielen. Die Bilanz zählt nur die %s Spiele, bei denen '
           'die Quote auf der Forebet-Seite steht: 1 Einheit auf Forebets HT/FT-Tipp, ein Treffer bringt Quote − 1, '
           'sonst −1. „Je 100 Einsatz“ = Gewinn oder Verlust je 100 gesetzten Einheiten.' % tz(geld(H).n))


def teil_je_prognose(b, H):
    b.abschnitt('1. Je Prognose')
    Z = []
    for g in GRUPPEN + (None,):
        L = [s for s in H if g is None or s['kl'] in g]
        Z.append(zellen(', '.join(g) if g else 'alle', tz(len(L)), pz(L, lambda s: s['rht'] == s['tht']),
                        pz(L, lambda s: s['rft'] == s['tft']), pz(L, beides), pz(L, lambda s: s['btts']),
                        pz(L, lambda s: s['tore'] > 2.5)) + zellen_geld(L))
    b.tabelle(['Prognose', 'Spiele', 'HT richtig', 'FT richtig', 'beides richtig', 'BTTS', 'Über 2,5'] + GELD_KOPF,
              Z, summe_unten=True)
    L = [s for s in H if s['kl'] in ('1/X', '2/X')]
    b.text('Die Bilanz bei 1/X und 2/X hängt an %d Treffern mit sehr hohen Quoten (im Schnitt %s) und ist nicht '
           'belastbar.' % (sum(map(beides, L)), komma(geld(L).quote)))


def teil_xx(b, H):
    b.abschnitt('2. X/X im Detail')
    XX = [s for s in H if s['kl'] == 'X/X']
    spalten = lambda L: (len(L), pz(L, beides), pz(L, lambda s: s['rft'] == 'X'), pz(L, lambda s: s['btts']))
    b.tabelle(['Wahrscheinlichkeit', 'Spiele', 'beides richtig', 'Endstand X', 'BTTS'] + GELD_KOPF,
              [zellen(name, *spalten(L)) + zellen_geld(L)
               for name, lo, hi in STUFEN_XX for L in [[s for s in XX if lo <= s['p'] < hi]]])
    b.tabelle(['Getipptes Ergebnis', 'Spiele', 'beides richtig', 'Endstand X', 'BTTS'] + GELD_KOPF,
              [zellen('X/X mit getipptem ' + ts.replace('-', ':'), *spalten(L)) + zellen_geld(L)
               for ts in ('0-0', '1-1', '2-2') for L in [[s for s in XX if s['ts'] == ts]]])
    c = collections.Counter(s['rkl'] for s in XX if not beides(s)).most_common(3)
    b.punkte('<b>Quote:</b> im Schnitt %s – dafür muss X/X in %d von 100 Spielen treffen; getroffen hat es in %d.'
             % (komma(geld(XX).quote), round(100 / geld(XX).quote), round(anteil(XX, beides))),
             '<b>Wenn X/X scheitert:</b> am häufigsten ' + ', '.join('%s (%d-mal)' % kv for kv in c) + '.')


def teil_sieg(b, H):
    b.abschnitt('3. 1/1 und 2/2 – nach Prozent und nach getipptem Ergebnis')
    Z = []
    for kl in ('1/1', '2/2'):
        for name, lo, hi in STUFEN_SIEG:
            L = [s for s in H if s['kl'] == kl and lo <= s['p'] < hi]
            Z.append(zellen(kl, name, len(L), pz(L, beides), pz(L, lambda s: s['rft'] == s['tft']),
                            pz(L, lambda s: s['btts'])) + zellen_geld(L))
    b.tabelle(['Prognose', 'Prozent', 'Spiele', 'beides richtig', 'Sieger gewinnt', 'BTTS'] + GELD_KOPF, Z)
    Z = []
    for kl in ('1/1', '2/2'):
        for name, L in nach_ergebnis(H, kl):
            Z.append(zellen(kl, name, len(L), pz(L, beides), pz(L, lambda s: s['rft'] == s['tft']),
                            pz(L, lambda s: s['btts']), pz(L, lambda s: s['tore'] > 2.5)) + zellen_geld(L))
    b.tabelle(['Prognose', 'getipptes Ergebnis', 'Spiele', 'beides richtig', 'Sieger gewinnt', 'BTTS', 'Über 2,5']
              + GELD_KOPF, Z, 'fest')
    name, lo, hi = STUFEN_SIEG[-1]
    L = [s for s in H if s['kl'] in ('1/1', '2/2') and s['p'] >= lo]
    b.punkte('<b>%s</b> gewinnt der getippte Sieger in %s Spielen. Als HT/FT-Wette bringt das trotzdem %s Einheiten '
             'auf %d Spielen mit Quote, weil die Quote dann niedrig ist (im Schnitt %s).'
             % (name.capitalize(), von100(L, lambda s: s['rft'] == s['tft']), plusminus(geld(L).bilanz),
                geld(L).n, komma(geld(L).quote)))


def teil_exakt(b, H):
    b.abschnitt('4. Je exaktem Prozentwert: 1/1, 2/2, X/X')
    b.text('„Treffer“ = Halbzeit und Endstand beide richtig / Spiele. „Bilanz“ = Einheiten auf den Spielen mit '
           'Quote. Einzelne Zeilen haben wenige Spiele – die Richtung zählt, nicht die einzelne Zahl.')
    Z = []
    for r in list(range(13, 40)) + [None]:
        z = '<td>%s</td>' % ('40+' if r is None else '%d&nbsp;%%' % r)
        for kl in ('1/1', '2/2', 'X/X'):
            L = [s for s in H if s['kl'] == kl and (s['p'] >= 40 if r is None else s['p'] == r)]
            if not L:
                z += '<td class="r l">–</td><td class="r">–</td><td class="r">–</td>'
                continue
            g = geld(L)
            z += '<td class="r l">%d / %d</td><td class="r">%s</td>%s' % (
                sum(map(beides, L)), len(L), komma(g.quote) if g.n else '–', zelle_geld(g.bilanz))
        Z.append(z)
    b.tabelle(['%', '1/1 Treffer', 'Quote Ø', 'Bilanz', '2/2 Treffer', 'Quote Ø', 'Bilanz',
               'X/X Treffer', 'Quote Ø', 'Bilanz'], Z, 'eng')


def teil_spaet(b, H):
    b.abschnitt('5. X/1, X/2 und die Wende-Tipps')
    a = [s for s in H if s['kl'] == 'X/1']
    c = [s for s in H if s['kl'] == 'X/2']
    w = [s for s in H if s['kl'] in ('1/2', '2/1')]
    b.punkte('<b>X/1:</b> traf in %s; 1/1 kam stattdessen in %s.' % (pz(a, beides), pz(a, lambda s: s['rkl'] == '1/1')),
             '<b>X/2:</b> traf in %s; 2/2 kam stattdessen in %s.' % (pz(c, beides), pz(c, lambda s: s['rkl'] == '2/2')),
             '<b>Wende (1/2, 2/1):</b> %d Treffer in %d Spielen.' % (sum(map(beides, w)), len(w)))


def teil_pause(b, H):
    b.abschnitt('6. Der Pausenstand trägt durch')
    G = [s for s in H if s['tft'] in ('1', '2')]
    lagen = (('führt', lambda s: s['rht'] == s['tft']), ('Remis', lambda s: s['rht'] == 'X'),
             ('liegt zurück', lambda s: s['rht'] not in ('X', s['tft'])))
    b.tabelle(['Getippter Sieger zur Pause', 'Spiele', 'gewinnt', 'Remis', 'verliert'],
              [zellen(name, len(L), pz(L, lambda s: s['rft'] == s['tft']), pz(L, lambda s: s['rft'] == 'X'),
                      pz(L, lambda s: s['rft'] not in ('X', s['tft'])))
               for name, f in lagen for L in [[s for s in G if f(s)]]], 'schmal')
    n0 = [s for s in H if s['ht'] == '0-0']
    hf = [s for s in H if s['rht'] == '1']
    gf = [s for s in H if s['rht'] == '2']
    g2 = [s for s in H if s['tft'] == '2' and s['rht'] == '1']
    b.punkte('<b>0:0 zur Pause (%d Spiele):</b> %s enden remis, BTTS nur in %s, über 2,5 Tore nur in %s.'
             % (len(n0), pz(n0, lambda s: s['rft'] == 'X'), pz(n0, lambda s: s['btts']), pz(n0, lambda s: s['tore'] > 2.5)),
             '<b>Heimführung</b> hält in %s, <b>Gastführung</b> in %s.'
             % (pz(hf, lambda s: s['rft'] == '1'), pz(gf, lambda s: s['rft'] == '2')),
             '<b>Gast getippt, Heim führt zur Pause:</b> Der Gast gewann %d von %d.'
             % (sum(s['rft'] == '2' for s in g2), len(g2)))


def zellen_btts(L, B, tipp):
    g, trifft = geld_btts(L, B, tipp)
    if not g.n:
        return '<td class="r l">–</td><td class="r">–</td><td class="r">–</td><td class="r">–</td><td class="r">–</td>'
    return '<td class="r l">%s</td><td class="r">%d&nbsp;%%</td><td class="r">%s</td>%s%s' % (
        tz(g.n), round(trifft), komma(g.quote), zelle_geld(g.bilanz), zelle_geld(g.je100, 0))


BTTS_KOPF = ['Spiele', 'beide treffen'] + ['Spiele', 'trifft', 'Quote Ø', 'Bilanz', 'je 100'] * 2
BTTS_GRUPPEN = ('<tr class="gruppe"><th colspan="3"></th><th colspan="5" class="l">Wette BTTS Ja (Forebet tippt Ja)</th>'
                '<th colspan="5" class="l">Wette BTTS Nein (Forebet tippt Nein)</th></tr>')


def teil_btts(b, H, B):
    b.abschnitt('7. BTTS Ja und BTTS Nein je Prognose', neue_seite=True)
    b.text('„BTTS Ja“ = so oft trafen beide, auf allen Spielen der Zeile. Die Quote für die BTTS-Wette steht auf '
           'der Forebet-Seite „Beide treffen“ – nur für die Seite, die Forebet dort tippt. „Ja-Wette“ zählt deshalb '
           'die Spiele, bei denen Forebet dort Ja tippt, „Nein-Wette“ die mit Tipp Nein.')
    zeile = lambda name, L: zellen(name, tz(len(L)), pz(L, lambda s: s['btts'])) + zellen_btts(L, B, 'Ja') + zellen_btts(L, B, 'Nein')
    Z = [zeile(', '.join(g), [s for s in H if s['kl'] in g]) for g in (('X/X',), ('X/1',), ('X/2',), ('1/1',), ('2/2',), ('1/X',), ('2/X',))]
    b.tabelle(['Prognose'] + BTTS_KOPF, Z + [zeile('alle', H)], 'eng fest', summe_unten=True, darueber=BTTS_GRUPPEN)
    Z = [zeile('%s %s' % (kl, name), [s for s in H if s['kl'] == kl and lo <= s['p'] < hi])
         for kl in ('1/1', '2/2') for name, lo, hi in STUFEN_SIEG]
    b.tabelle(['Nach Prozent'] + BTTS_KOPF, Z, 'eng fest', darueber=BTTS_GRUPPEN)
    Z = [zeile('X/X, getippt ' + ts.replace('-', ':'), [s for s in H if s['kl'] == 'X/X' and s['ts'] == ts])
         for ts in ('0-0', '1-1', '2-2')]
    Z += [zeile('%s, %s' % (kl, name if name == 'andere' else 'getippt ' + name), L)
          for kl in ('1/1', '2/2') for name, L in nach_ergebnis(H, kl)]
    b.tabelle(['Nach getipptem Ergebnis'] + BTTS_KOPF, Z, 'eng lauf', darueber=BTTS_GRUPPEN)
    xx = [s for s in H if s['kl'] == 'X/X']
    e1 = [s for s in H if s['kl'] == '1/1']
    gx, tx = geld_btts(xx, B, 'Ja')
    ja1, nein1 = geld_btts(e1, B, 'Ja')[0], geld_btts(e1, B, 'Nein')[0]
    alle_nein = geld_btts(H, B, 'Nein')[0]
    b.punkte('<b>BTTS Ja bei X/X:</b> %d Spiele, trifft in %d %%, Quote Ø %s, Bilanz %s Einheiten.'
             % (gx.n, round(tx), komma(gx.quote), plusminus(gx.bilanz)),
             '<b>BTTS bei 1/1:</b> Ja-Wette %s Einheiten auf %d Spielen, Nein-Wette %s auf %d.'
             % (plusminus(ja1.bilanz), ja1.n, plusminus(nein1.bilanz), nein1.n),
             '<b>BTTS Nein insgesamt:</b> %s Einheiten auf %d Spielen.' % (plusminus(alle_nein.bilanz), alle_nein.n))


def mindestquote(trifft):
    return komma(100 / trifft) if trifft else '–'


def zelle_trifft(g):
    """Trefferzahl der Gegenwette – hervorgehoben, wenn sie insgesamt und in beiden Hälften der
    Spieltage öfter als jedes zweite Mal kam."""
    stabil = min(g.trifft, g.frueh or 0, g.spaet or 0) > 50
    return '<td class="r %s">%d&nbsp;%%</td>' % ('plus' if stabil else '', round(g.trifft))


def halb(v):
    return '–' if v is None else '%d' % round(v)


def teil_gegen(b, H, B):
    b.abschnitt('8. Die Gegenrichtung – was kam, wenn man gegen Forebet setzt')
    b.text('Für die Gegenwette steht auf den Forebet-Seiten <b>keine Quote</b>. Deshalb steht hier, wie oft sie kam, '
           'und die <b>Mindestquote</b>: Zahlt dein Wettanbieter mehr als diese Quote, lag die Gegenwette im Plus – '
           'zahlt er weniger, im Minus. „Früher / später“ = dieselbe Zahl in der früheren und der späteren Hälfte der '
           'Spieltage. Grün: kam insgesamt und in beiden Hälften öfter als jedes zweite Mal.')
    b.roh('<h3>Endstand: Forebet nennt einen Sieger – wie oft gewann der andere?</h3>')
    b.text('Gegenwette ist immer eine einfache Sieg-Wette: tippt Forebet den Gast, der Heimsieg; tippt Forebet das '
           'Heimteam, der Auswärtssieg; tippt Forebet Remis (X/X), der Sieg, der öfter kam.')
    Z = []
    for (name, L), g in zip(zeilen_gegen(H), gegen_endstand(H)):
        Z.append(zellen(name, len(L), pz(L, lambda s: s['rft'] == '1'), pz(L, lambda s: s['rft'] == 'X'),
                        pz(L, lambda s: s['rft'] == '2'))
                 + '<td class="l">%s</td>' % g.wette + zelle_trifft(g)
                 + '<td class="r">%s / %s</td><td class="r"><b>%s</b></td>' % (halb(g.frueh), halb(g.spaet), mindestquote(g.trifft)))
    b.tabelle(['Forebet tippt', 'Spiele', 'Heimsieg', 'Remis', 'Auswärtssieg', 'Gegenwette', 'kam in',
               'früher / später', 'Mindestquote'], Z, 'eng lauf links6')
    b.roh('<h3>BTTS: Forebet tippt Ja oder Nein – wie oft kam das Gegenteil?</h3>')
    b.text('Nur Spiele, die auch auf der Seite „Beide treffen“ stehen. „Forebets Quote“ ist die Quote für Forebets '
           'eigenen BTTS-Tipp – die Quote der Gegenwette steht dort nicht.')
    Z = []
    for tipp, g in gegen_btts(H, B):
        Z.append(zellen(g.zeile, g.spiele, 'BTTS ' + tipp, komma(g.quote) if g.quote else '–')
                 + '<td class="l">%s</td>' % g.wette + zelle_trifft(g)
                 + '<td class="r">%s / %s</td><td class="r"><b>%s</b></td>' % (halb(g.frueh), halb(g.spaet), mindestquote(g.trifft)))
    b.tabelle(['HT/FT-Prognose', 'Spiele', 'Forebet tippt', 'Forebets Quote Ø', 'Gegenwette', 'kam in',
               'früher / später', 'Mindestquote'], Z, 'eng lauf links5')


def liste_gegen(H, B, wie_viele=4):
    """Kurzliste: die Gegenwetten mit getipptem Ergebnis und genug Spielen, die am öftesten kamen."""
    kandidaten = [g for g in gegen_endstand(H) + [g for _, g in gegen_btts(H, B)]
                  if 'getippt' in g.zeile and g.spiele >= GEGEN_LISTE and min(g.trifft, g.frueh or 0, g.spaet or 0) > 50]
    kandidaten.sort(key=lambda g: -g.trifft)
    return kandidaten[:wie_viele]


def teil_holen(b, H, B):
    b.abschnitt('Was du daraus holen kannst')
    XX = [s for s in H if s['kl'] == 'X/X']
    spielen = [s for s in XX if s['p'] >= XX_AB and s['ts'] in XX_ERGEBNISSE]
    meiden = [s for s in H if s['kl'] in ('X/1', 'X/2', '1/2', '2/1') or (s['kl'] == 'X/X' and s['ts'] == '0-0')]
    sieg = [s for s in H if s['kl'] in ('1/1', '2/2')]
    fuehrt = [s for s in H if s['tft'] in ('1', '2') and s['rht'] == s['tft']]
    n0 = [s for s in H if s['ht'] == '0-0']
    g2 = [s for s in H if s['tft'] == '2' and s['rht'] == '1']
    ergebnisse = ' oder '.join(t.replace('-', ':') for t in XX_ERGEBNISSE)
    ja = geld_btts([s for s in XX if s['ts'] == '1-1'], B, 'Ja')[0]
    nein = geld_btts(H, B, 'Nein')[0]
    beste = []
    for kl in ('1/1', '2/2'):
        zeilen_kl = [(geld(L), name) for name, L in nach_ergebnis(H, kl) if name != 'andere' and geld(L).n >= ERGEBNIS_AB]
        if zeilen_kl:
            g, name = max(zeilen_kl, key=lambda t: t[0].bilanz)
            beste.append('%s mit getipptem %s %s auf %d' % (kl, name, plusminus(g.bilanz), g.n))
    je_prognose = [(geld_btts([s for s in H if s['kl'] == kl], B, 'Nein')[0], kl) for kl in ('X/X', 'X/1', 'X/2', '1/1', '2/2')]
    bestes = max((t for t in je_prognose if t[0].n), key=lambda t: t[0].bilanz)
    b.roh('<div class="zwei"><div class="karte gut"><h3>Vor dem Spiel</h3><ul>'
          '<li><b>Spielen:</b> X/X ab %d %% mit getipptem %s – als HT/FT-Wette X/X (%s Einheiten auf %d Spielen).</li>'
          '<li><b>Meiden:</b> X/1, X/2, Wende-Tipps, X/X mit getipptem 0:0 (zusammen %s Einheiten auf %d Spielen).</li>'
          '<li><b>1/1 und 2/2:</b> als HT/FT-Wette %s Einheiten auf %d Spielen. Beste Zeile je getipptem Ergebnis: %s.</li>'
          '<li><b>BTTS Ja:</b> bei X/X mit getipptem 1:1 %s Einheiten auf %d Spielen.</li>'
          '<li><b>BTTS Nein:</b> insgesamt %s Einheiten auf %d Spielen; beste Prognose %s mit %s auf %d.</li></ul></div>'
          '<div class="karte blau"><h3>Zur Pause (nur live)</h3><ul>'
          '<li>Führt der getippte Sieger, gewinnt er in %s.</li>'
          '<li>Steht es 0:0, bleibt es in %s bei unter 2,5 Toren.</li>'
          '<li>Führt die Heimelf gegen einen getippten Gast, gewinnt der Gast noch in %s.</li></ul></div></div>'
          % (XX_AB, ergebnisse, plusminus(geld(spielen).bilanz), geld(spielen).n,
             plusminus(geld(meiden).bilanz), geld(meiden).n, plusminus(geld(sieg).bilanz), geld(sieg).n, '; '.join(beste) or '–',
             plusminus(ja.bilanz), ja.n, plusminus(nein.bilanz), nein.n, bestes[1],
             plusminus(bestes[0].bilanz), bestes[0].n,
             von100(fuehrt, lambda s: s['rft'] == s['tft']), von100(n0, lambda s: s['tore'] < 2.5),
             von100(g2, lambda s: s['rft'] == '2')))
    kurz = liste_gegen(H, B)
    if kurz:
        b.roh('<div class="karte gelb"><h3>Gegen Forebet – nur, wenn dein Anbieter mehr als die Mindestquote zahlt</h3><ul>%s</ul></div>'
              % ''.join('<li>Forebet tippt <b>%s</b> → <b>%s</b>: kam in %d von 100 (%d Spiele, früher %s / später %s) · '
                        'Mindestquote <b>%s</b></li>' % (g.zeile, g.wette, round(g.trifft), g.spiele, halb(g.frueh),
                                                          halb(g.spaet), mindestquote(g.trifft)) for g in kurz))
    g = geld(spielen)
    plus, tage = tage_im_plus(spielen)
    b.text('<b>Die „Spielen“-Zeile nachgezählt:</b> %d Spiele, davon %d mit Quote · beides richtig %s · Quote Ø %s · '
           'Bilanz %s Einheiten (%s je 100 Einsatz) · im Plus an %d von %d Spieltagen.'
           % (len(spielen), g.n, pz(spielen, beides), komma(g.quote), plusminus(g.bilanz), plusminus(g.je100, 0),
              plus, tage))
    return spielen


def teil_einordnung(b, spielen):
    b.abschnitt('Einordnung')
    daneben = 100 - round(anteil(spielen, beides))
    b.punkte('<b>X/X:</b> %d von 100 dieser Wetten gehen verloren; die Bilanz lebt von der hohen Quote. Bei so wenigen '
             'Spielen ist ein Plus nicht gesichert – ein paar Treffer weniger, und es ist weg.' % daneben,
             '<b>Gesucht und gezählt auf denselben Spielen:</b> Ob es hält, zeigen erst neue Spieltage.',
             '<b>Quote:</b> die von der Forebet-Seite; dein Wettanbieter kann abweichen. Spiele ohne Quote auf der '
             'Seite fehlen in der Bilanz.')


def baue(H, B):
    b = Seite()
    kopf(b, H)
    teil_je_prognose(b, H)
    teil_xx(b, H)
    teil_sieg(b, H)
    teil_exakt(b, H)
    teil_spaet(b, H)
    teil_pause(b, H)
    teil_btts(b, H, B)
    teil_gegen(b, H, B)
    teil_einordnung(b, teil_holen(b, H, B))
    return b.html()


CSS = '''@page { size: A4; margin: 13mm 12mm; }
body { font: 9.5pt/1.35 -apple-system, "Helvetica Neue", Arial, sans-serif; color: #1c2430; margin: 0; }
h1 { font-size: 18pt; margin: 0 0 2pt; } .unter { color: #5a6676; margin: 0 0 8pt; }
h2 { font-size: 12.5pt; margin: 13pt 0 5pt; padding-bottom: 2pt; border-bottom: 1.5pt solid #1f4e79;
     color: #1f4e79; break-after: avoid; }
h2.neu { break-before: page; margin-top: 0; }
h3 { font-size: 11pt; margin: 8pt 0 4pt; break-after: avoid; } .karte h3 { margin-top: 0; }
p { margin: 4pt 0; } ul { margin: 4pt 0; padding-left: 14pt; } li { margin: 1.5pt 0; }
.kern { background: #e8eefb; border-left: 4pt solid #1f4e79; padding: 7pt 10pt; border-radius: 4pt;
        margin: 6pt 0; font-size: 10.5pt; }
table { border-collapse: collapse; width: 100%; margin: 5pt 0 6pt; font-size: 9pt; break-inside: avoid; }
table.eng { break-inside: auto; font-size: 8.5pt; } table.schmal { width: 62%; }
table.fest { break-inside: avoid; } table.fest td:first-child, table.lauf td:first-child { white-space: nowrap; }
tr.gruppe th { text-align: center; background: #163a5c; } th.l { border-left: 1pt solid #9aa7b6; }
thead { display: table-header-group; } tr { break-inside: avoid; }
th { background: #1f4e79; color: #fff; font-weight: 600; padding: 3.5pt 5pt; text-align: right; }
th:first-child { text-align: left; }
td { padding: 3pt 5pt; border-bottom: 0.5pt solid #d5dbe3; }
td.r { text-align: right; font-variant-numeric: tabular-nums; } td.l { border-left: 1pt solid #9aa7b6; }
tbody tr:nth-child(even) td { background: #f5f7fa; }
tr.sum td { font-weight: 700; border-top: 1pt solid #1c2430; background: #eef1f5 !important; }
td.plus { color: #136b34; font-weight: 700; background: #dff3e4 !important; }
td.minus { color: #a12a22; font-weight: 700; background: #fbe3e0 !important; }
.zwei { display: flex; gap: 8pt; break-inside: avoid; } .karte { flex: 1; border-radius: 5pt; padding: 7pt 10pt; }
.gelb { background: #fdf3d7; border-left: 4pt solid #d9a514; margin: 7pt 0; break-inside: avoid; }
table.links6 td:nth-child(6), table.links6 th:nth-child(6), table.links5 td:nth-child(5), table.links5 th:nth-child(5),
table.links5 td:nth-child(3), table.links5 th:nth-child(3) { text-align: left; white-space: nowrap; }
.gut { background: #e3f2e6; border-left: 4pt solid #2e8b57; } .blau { background: #e8eefb; border-left: 4pt solid #3a6fd8; }
'''


# ---------------------------------------------------------------- Aufruf

def main(argv):
    wahl = {}
    for schalter in ('--pdf', '--html'):
        if schalter in argv:
            i = argv.index(schalter)
            if i + 1 >= len(argv):
                sys.exit(__doc__)
            wahl[schalter] = argv[i + 1]
            del argv[i:i + 2]
    if argv:
        nimm_auf(argv)
    H = daten.lade(seiten.HTFT)
    if not H:
        sys.exit('Keine Spiele in %s.' % os.path.relpath(daten.pfad(seiten.HTFT)))
    seite = baue(H, {daten.schluessel(s): s for s in daten.roh(seiten.BTTS)})
    if '--html' in wahl:
        with open(wahl['--html'], 'w', encoding='utf-8') as f:
            f.write(seite)
        print('geschrieben:', wahl['--html'])
        return
    ziel = os.path.abspath(wahl.get('--pdf', ZIEL))
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    with tempfile.NamedTemporaryFile('w', suffix='.html', encoding='utf-8', delete=False) as f:
        f.write(seite)
    try:
        subprocess.run(['node', os.path.join(HIER, 'html_zu_pdf.js'), f.name, ziel], check=True)
    finally:
        os.unlink(f.name)
    print('geschrieben:', os.path.relpath(ziel))


if __name__ == '__main__':
    main(sys.argv[1:])
