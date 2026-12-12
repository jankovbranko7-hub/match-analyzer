#!/usr/bin/env python3
"""Regeln der Forebet-Auswahl: Welche Ligen zählen, welche Tipps werden ausgewählt.

Die Trefferzahlen stehen nicht fest im Code: Sie werden bei jedem Aufruf aus
forebet/daten/htft.json und forebet/daten/x12.json gezählt (nur beendete Spiele der
Auswahl-Ligen) und wachsen mit jedem aufgenommenen Spieltag mit.

Nicht Teil des Systems „Spielbild“ – siehe forebet/README.md.
"""
import json, os, re, unicodedata

ORDNER = os.path.dirname(os.path.abspath(__file__))
HTFT = os.path.join(ORDNER, 'daten', 'htft.json')
BTTS = os.path.join(ORDNER, 'daten', 'btts.json')
X12 = os.path.join(ORDNER, 'daten', 'x12.json')

# 1. und 2. Liga eines Landes: Länderkürzel + 1 oder 2 (De1, Es2, NI1 …).
# England führt Forebet als EPL (1. Liga) und CH (2. Liga). PL2 ist eine U23-Liga.
LIGA = re.compile(r'^[A-Za-z]{2,3}[12]$')
LIGA_EXTRA = {'EPL', 'CH'}
LIGA_AUS = {'PL2'}
# Jugend- und Frauenteams am Namen
JUGEND_FRAUEN = re.compile(r'U-?(1[5-9]|2[0-3])s?\b|\bW$|\(W\)|Women|Femen|Frauen|\bFem\b|Fém|Ladies|\bWFC\b', re.I)


def top_liga(s):
    """True, wenn das Spiel in die Auswahl gehört: 1./2. Liga, keine Jugend, keine Frauen."""
    lg = s.get('lg') or ''
    if lg in LIGA_AUS or not (LIGA.match(lg) or lg in LIGA_EXTRA):
        return False
    return not (JUGEND_FRAUEN.search(s.get('h') or '') or JUGEND_FRAUEN.search(s.get('g') or ''))


def norm(t):
    t = unicodedata.normalize('NFKD', t or '')
    return re.sub(r'[^a-z0-9]', '', t.lower())


def ausgang(a, b):
    return '1' if a > b else '2' if b > a else 'X'


def ergaenze(s):
    """Abgeleitete Felder: getippte Klasse, getippte Tore, bei beendeten Spielen der Ausgang."""
    s['kl'] = '%s/%s' % (s['tht'], s['tft'])
    s['ta'], s['tb'] = (int(v) for v in s['ts'].split('-'))
    if s.get('ft'):
        hg, ag = (int(v) for v in s['ft'].split('-'))
        s['hg'], s['ag'] = hg, ag
        s['rft'] = ausgang(hg, ag)
        s['btts'] = hg > 0 and ag > 0
    return s


def lade_htft(nur_top=True):
    if not os.path.exists(HTFT):
        return []
    D = [ergaenze(s) for s in json.load(open(HTFT, encoding='utf-8'))]
    return [s for s in D if top_liga(s)] if nur_top else D


def ergaenze_x(s):
    """Abgeleitete Felder für ein Spiel der 1X2-Seite."""
    s['ta'], s['tb'] = (int(v) for v in s['ts'].split('-'))
    if s.get('ft'):
        hg, ag = (int(v) for v in s['ft'].split('-'))
        s['hg'], s['ag'] = hg, ag
        s['rft'] = ausgang(hg, ag)
        s['btts'] = hg > 0 and ag > 0
    return s


def lade_x12(nur_top=True):
    if not os.path.exists(X12):
        return []
    D = [ergaenze_x(s) for s in json.load(open(X12, encoding='utf-8'))]
    return [s for s in D if top_liga(s)] if nur_top else D


def schluessel(s):
    return (s['tag'], norm(s['h']), norm(s['g']))


def verknuepfe(daten_x, daten_h):
    """Beendete Spiele, die auf beiden Seiten stehen -> Liste von (1X2-Spiel, Halbzeit/Endstand-Spiel)."""
    H = {schluessel(s): s for s in daten_h}
    return [(x, H[schluessel(x)]) for x in daten_x if schluessel(x) in H]


# --- Sieg-Wetten: getippte Klasse, Stufen der Prozentzahl, Wette, Prüfung am Ausgang ---
SIEG = [
    ('1/1', (28, 30, 32), 'Heimsieg', lambda s: s['rft'] == '1'),
    ('2/2', (28, 32, 33), 'Auswärtssieg', lambda s: s['rft'] == '2'),
]

# --- BTTS-Hinweise (schwächer als die Sieg-Wetten): Name, Bedingung, Wette ---
BTTS_HINWEISE = [
    ('2/X', lambda s: s['kl'] == '2/X', 'BTTS Ja'),
    ('2/2 unter 25 %', lambda s: s['kl'] == '2/2' and s['p'] < 25, 'BTTS Ja'),
    ('1/1 unter 20 %', lambda s: s['kl'] == '1/1' and s['p'] < 20, 'BTTS Ja'),
    ('1/1 ab 28 % mit getipptem Gast-Tor', lambda s: s['kl'] == '1/1' and s['p'] >= 28 and s['tb'] > 0, 'BTTS Nein'),
    ('X/X mit getipptem 0:0', lambda s: s['kl'] == 'X/X' and s['ts'] == '0-0', 'BTTS Nein'),
]


# --- Sieg-Wetten aus der 1X2-Seite: Tipp, Feld der Prozentzahl, Stufen, Wette, Prüfung ---
X12_SIEG = [
    ('1', 'p1', (63, 66, 68, 70), 'Heimsieg', lambda s: s['rft'] == '1'),
    ('2', 'p2', (63, 66, 68, 70), 'Auswärtssieg', lambda s: s['rft'] == '2'),
]

# --- Beide Seiten zusammen: Prozentzahl des getippten Siegers ab KOMBI_X12 auf der 1X2-Seite
#     und 1/1 bzw. 2/2 ab KOMBI_HTFT auf der Seite „Halbzeit/Endstand“ ---
KOMBI_X12 = 60
KOMBI_HTFT = 28


def quote(spiele, trifft):
    """(Anzahl, Treffer von 100) – None, wenn keine Spiele."""
    n = len(spiele)
    return n, (round(100 * sum(1 for s in spiele if trifft(s)) / n) if n else None)


def sieg_regel(s, daten):
    """Passt eine Sieg-Regel auf das Spiel? -> (Text der Regel, Wette, n, von100) oder None."""
    for kl, stufen, wette, trifft in SIEG:
        if s['kl'] == kl and s['p'] >= stufen[0]:
            stufe = max(t for t in stufen if t <= s['p'])
            n, q = quote([d for d in daten if d['kl'] == kl and d['p'] >= stufe], trifft)
            return '%s ab %d %%' % (kl, stufe), wette, n, q
    return None


def btts_regeln(s, daten):
    """Alle BTTS-Hinweise, die auf das Spiel passen -> Liste (Text, Wette, n, von100)."""
    out = []
    for name, bed, wette in BTTS_HINWEISE:
        if bed(s):
            ja = wette.endswith('Ja')
            n, q = quote([d for d in daten if bed(d)], lambda d: d['btts'] == ja)
            out.append((name, wette, n, q))
    return out


def x12_regel(x, daten_x):
    """Passt eine Sieg-Regel der 1X2-Seite? -> (Text, Wette, n, von100) oder None."""
    for tipp, feld, stufen, wette, trifft in X12_SIEG:
        if x['tipp'] == tipp and x[feld] >= stufen[0]:
            stufe = max(t for t in stufen if t <= x[feld])
            n, q = quote([d for d in daten_x if d['tipp'] == tipp and d[feld] >= stufe], trifft)
            return '1X2: %s ab %d %%' % (tipp, stufe), wette, n, q
    return None


def kombi_regel(x, h, paare):
    """Beide Seiten zusammen. Greift, wenn die 1X2-Seite den Sieger ab KOMBI_X12 % tippt.
    -> (Text, Wette, n, von100, stuetzt) – stuetzt sagt, ob Halbzeit/Endstand 1/1 bzw. 2/2
    ab KOMBI_HTFT % zeigt. None, wenn die 1X2-Schwelle nicht erreicht ist."""
    for tipp, feld, _, wette, trifft in X12_SIEG:
        if x['tipp'] == tipp and x[feld] >= KOMBI_X12:
            kl = '%s/%s' % (tipp, tipp)
            passt = lambda hh: hh['kl'] == kl and hh['p'] >= KOMBI_HTFT
            stuetzt = passt(h)
            gruppe = [a for a, b in paare if a['tipp'] == tipp and a[feld] >= KOMBI_X12 and passt(b) == stuetzt]
            n, q = quote(gruppe, trifft)
            if stuetzt:
                text = 'beide Seiten: %s ab %d %% und %s ab %d %%' % (tipp, KOMBI_X12, kl, KOMBI_HTFT)
            else:
                text = 'aber Halbzeit/Endstand ohne %s ab %d %%' % (kl, KOMBI_HTFT)
            return text, wette, n, q, stuetzt
    return None
