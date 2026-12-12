#!/usr/bin/env python3
"""Die drei Forebet-Seiten als Beschreibung: Wo steht was, und was gehört zu einem Spiel.

Jede Seite ist eine Tabelle mit festen Spalten. Hier steht je Seite nur, *was* in welcher
Spalte steht (Lage, Schriftgröße, Aussehen des Werts) – *wie* gelesen wird, steht einmal in
parser.py. Ändert Forebet das Seitenbild, wird hier eine Zahl geändert, nicht der Leser.

  h  „Halbzeit/Endstand“   eine Prozentzahl zum getippten Halbzeit/Endstand (1/1, X/2 …)
  b  „Beide treffen“       zwei Prozentzahlen: Nein · Ja
  x  „1X2“                 drei Prozentzahlen: Heimsieg · Unentschieden · Auswärtssieg

Lage = Abstand nach rechts von der Datumsspalte in Punkt, bei Normalgröße des Exports.

Nicht Teil des Systems „Spielbild“ – siehe forebet/README.md.
"""
import collections, re

Spalte = collections.namedtuple('Spalte', 'von bis hoehen muster')
ENDE = 1e9


def sp(von, bis, muster, *hoehen):
    """Spalte von–bis; der Wert sieht aus wie `muster`; Schrifthöhen (leer = jede)."""
    return Spalte(von, bis, hoehen, re.compile(muster))


# Schriftklassen des Exports
GROSS, KLEIN, TIPP, FETT = 12.48, 10.56, 15.36, 17.28

ZAHL = r'\d+'
ERGEBNIS = r'\d+-\d+'            # getipptes Ergebnis „2-1“
TEIL = r'\d+|-'                  # Ergebnis, in Teilen gesetzt: „2“ „-“ „1“
TEIL_KLAMMER = r'\(?\d+\)?|-'    # Halbzeit in Klammern: „(1“ „-“ „0)“
KOMMA = r'\d+\.\d+'
GRAD = r'.*°'
KOEFF = r'\d+\.\d+|-'
WORT = r'.*[A-Za-z].*'

# Ligakürzel links neben dem Spiel (auf allen Seiten gleich)
LIGA = sp(-ENDE, 66, r'[^()]*[^\W\d_][^()]*', KLEIN)


def _eine(ws, wandeln=int):
    return wandeln(ws[0]['t']) if len(ws) == 1 else None


def _werte_h(gef, flags):
    pw = gef['p']
    p = int(pw[0]['t'][:-1]) if len(pw) == 1 and pw[0]['t'][:-1].isdigit() else None
    tipps = sorted(gef['tipp'], key=lambda w: w['x'])
    if p is None:
        flags.append('p_fehlt')
    if len(tipps) != 2:
        flags.append('tipps_%d' % len(tipps))
    paar = len(tipps) == 2
    return dict(p=p, tht=tipps[0]['t'] if paar else None, tft=tipps[1]['t'] if paar else None)


def _werte_x(gef, flags):
    w = dict(p1=_eine(gef['p1']), px=_eine(gef['px']), p2=_eine(gef['p2']),
             tipp=_eine(gef['tipp'], str), avg=_eine(gef['avg'], float))
    if None in (w['p1'], w['px'], w['p2']):
        flags.append('prozent_fehlt')
    if len(gef['tipp']) != 1:
        flags.append('tipp_%d' % len(gef['tipp']))
    return w


def _werte_b(gef, flags):
    w = dict(pn=_eine(gef['pn']), pj=_eine(gef['pj']),
             tipp=_eine(gef['tipp'], str), avg=_eine(gef['avg'], float))
    if len(gef['pn']) != 1 or len(gef['pj']) != 1:
        flags.append('prozent_fehlt')
    if len(gef['tipp']) != 1:
        flags.append('tipp_%d' % len(gef['tipp']))
    if len(gef['avg']) != 1:
        flags.append('avg_%d' % len(gef['avg']))
    return w


class Seite:
    """Eine Forebet-Seite.

    kurz, name     Kürzel und Name der Seite
    datei          Datensatz in forebet/daten/
    erkennung      Wörter in Titelzeile oder Dateiname, an denen die Seite erkannt wird
    spalten        (Name, Spalte) in Lesereihenfolge. Auf jeder Seite gibt es ts (getipptes
                   Ergebnis), dup (dasselbe groß, nach dem Spiel), temp, koeff, status –
                   dazu die eigenen Spalten der Seite.
    ergebnis       wo Endstand und Halbzeit stehen: (Endstand, Halbzeit) als Spalten;
                   ergebnis_darunter=True: nicht in der Zeile, sondern links unter dem Datum
    band           wie weit die Zeile eines Spiels unter das Datum reicht (Wert, mitskaliert?)
    vorweg         Wörter, die zur Zeile davor gehören und vor dem Lesen entfernt werden
    werte          macht aus den gefundenen Wörtern die eigenen Werte der Seite (+ Lesefehler)
    felder         was vom Spiel im Datensatz aufbewahrt wird
    pflicht        Werte, ohne die ein Spiel nicht als gelesen gilt
    """

    def __init__(self, **kw):
        self.__dict__.update(kw)

    def gelesen(self, s):
        """Sind alle Angaben der Seite da (unabhängig davon, ob das Spiel beendet ist)?"""
        return bool(s.get('ts')) and all(s.get(f) not in (None, '') for f in self.pflicht)

    def vollstaendig(self, s):
        """Beendet und vollständig gelesen – nur solche Spiele kommen in den Datensatz."""
        return s.get('status') == 'FT' and bool(s.get('ft')) and self.gelesen(s) \
            and all(s.get(f) for f in self.pflicht_beendet)


HTFT = Seite(
    kurz='h', name='Halbzeit/Endstand', datei='htft.json',
    erkennung=('halbzeit/endstand', 'halbzeit-endstand', 'ht/ft'),
    band=(8.0, True), vorweg=None, ergebnis_darunter=False,
    spalten=(
        ('p', sp(195, 255, r'.*%')),
        ('tipp', sp(262, 330, r'[1X2]', TIPP)),
        ('ts', sp(322, 350, ERGEBNIS, KLEIN)),
        ('dup', sp(344, 384, TEIL, GROSS, FETT)),
        ('temp', sp(380, 425, GRAD)),
        ('koeff', sp(425, 462, KOEFF)),
        ('status', sp(462, 560, WORT)),
    ),
    ergebnis=(sp(498, ENDE, TEIL, GROSS), sp(498, ENDE, TEIL_KLAMMER, KLEIN)),
    werte=_werte_h,
    felder=('tag', 'zeit', 'lg', 'h', 'g', 'p', 'tht', 'tft', 'ts', 'koeff', 'ft', 'ht'),
    pflicht=('p', 'tht', 'tft'), pflicht_beendet=('ht',),
)

X12 = Seite(
    kurz='x', name='1X2', datei='x12.json',
    erkennung=('1x2', 'football_predictions', 'finished_matches'),
    band=(8.0, True), vorweg=None, ergebnis_darunter=False,
    spalten=(
        ('p1', sp(184, 209, ZAHL, GROSS)),
        ('px', sp(209, 234, ZAHL, GROSS)),
        ('p2', sp(234, 259, ZAHL, GROSS)),
        ('tipp', sp(260, 282, r'[1X2]', TIPP)),
        ('ts', sp(276, 306, ERGEBNIS, KLEIN)),
        ('dup', sp(306, 340, TEIL, GROSS, FETT)),
        ('avg', sp(340, 384, KOMMA)),
        ('temp', sp(380, 425, GRAD)),
        ('koeff', sp(425, 462, KOEFF)),
        ('status', sp(462, 500, WORT)),
    ),
    ergebnis=(sp(498, ENDE, TEIL, GROSS), sp(498, ENDE, TEIL_KLAMMER, KLEIN)),
    werte=_werte_x,
    felder=('tag', 'zeit', 'lg', 'h', 'g', 'p1', 'px', 'p2', 'tipp', 'ts', 'avg', 'ft', 'ht'),
    pflicht=('p1', 'px', 'p2', 'tipp'), pflicht_beendet=(),
)

BTTS = Seite(
    kurz='b', name='Beide treffen', datei='btts.json',
    erkennung=('btts', 'beide', 'both teams'),
    band=(1.0, False), ergebnis_darunter=True,
    # Endstand und Halbzeit des vorigen Spiels liegen im selben Band links
    vorweg=sp(-ENDE, 82, TEIL_KLAMMER, GROSS, KLEIN),
    spalten=(
        ('pn', sp(188, 218, ZAHL, GROSS)),
        ('pj', sp(228, 258, ZAHL, GROSS)),
        ('tipp', sp(268, 300, r'Ja|Nein')),
        ('ts', sp(296, 330, ERGEBNIS, KLEIN)),
        ('dup', sp(334, 374, TEIL, GROSS, FETT)),
        ('avg', sp(372, 412, KOMMA)),
        ('temp', sp(405, 460, GRAD)),
        ('koeff', sp(462, 508, KOEFF)),
        ('status', sp(505, 580, WORT)),
    ),
    ergebnis=(sp(-ENDE, 80, TEIL, GROSS), sp(-ENDE, 80, TEIL_KLAMMER, KLEIN)),
    werte=_werte_b,
    felder=('tag', 'zeit', 'lg', 'h', 'g', 'pn', 'pj', 'tipp', 'ts', 'avg', 'koeff', 'ft', 'ht'),
    pflicht=('pn', 'pj', 'tipp'), pflicht_beendet=(),
)

# Reihenfolge = Reihenfolge der Erkennung
ALLE = (BTTS, HTFT, X12)
NACH_KURZ = {s.kurz: s for s in ALLE}


def erkenne(titel, dateiname):
    """Seite aus der Titelzeile („… | 1X2 Predictions“), sonst aus dem Dateinamen."""
    for quelle in (titel.lower(), dateiname.lower()):
        for seite in ALLE:
            if any(wort in quelle for wort in seite.erkennung):
                return seite
    return HTFT
