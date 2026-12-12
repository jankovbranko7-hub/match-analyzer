#!/usr/bin/env python3
"""Liest einen PDF-Export einer Forebet-Spieltagsseite (Safari, „Als PDF sichern“).

Gelesen wird über `pdftotext -tsv` (jedes Wort mit Koordinaten und Schrifthöhe). Ein Spiel
ist der Bereich um ein Datum in der linken Spalte; darin werden die Werte über Spalte und
Schriftklasse zugeordnet – welche Spalte was enthält, steht je Seite in seiten.py. Dadurch
stören Werbe-Einblendungen, umbrochene Teamnamen und Zeilen mit Verlängerung nicht.

  lies_pdf(pdf)  -> Liste der Spiele (auch nicht beendete)
  seite_von(pdf) -> die Seite (seiten.HTFT, seiten.BTTS oder seiten.X12)

Jedes Spiel trägt `flags`: leer = sauber gelesen, sonst steht dort, was fehlte.

Nicht Teil des Systems „Spielbild“ – siehe forebet/README.md.
"""
import bisect, collections, os, re, subprocess, tempfile
import seiten

DATE = re.compile(r'^\d\d/\d\d/\d{4}$')
TIME = re.compile(r'^\d{1,2}:\d\d$')


def near(a, b, tol=0.35):
    return abs(a - b) <= tol


def load(path):
    W = []
    for line in open(path, encoding='utf-8'):
        a = line.rstrip('\n').split('\t')
        if len(a) < 12 or a[0] != '5':
            continue
        pg = int(a[1]); x = float(a[6]); y = float(a[7]); w = float(a[8]); h = float(a[9]); t = a[11]
        if h < 9.0 or y > 778:      # Fusszeile (URL, Seitenzahl), Uhrzeit-Kopf
            continue
        W.append(dict(pg=pg, x=x, y=y, gy=pg * 1000 + y, w=w, h=h, t=t))
    # Navigationsleiste, die ueber der Tabelle liegt ("Startseite Prognosen Ligen Favoriten Mehr",
    # englisch "Home Predictions Leagues Favs More")
    nav = [(w['pg'], w['y']) for w in W if w['t'] in ('Startseite', 'Favs')]
    OV = {'Startseite', 'Prognosen', 'Ligen', 'Favoriten', 'Mehr', 'Home', 'Predictions', 'Leagues', 'Favs', 'More'}
    W = [w for w in W if not (w['t'] in OV and any(pg == w['pg'] and abs(y - w['y']) < 2.5 for pg, y in nav))]
    return W


def lines_of(words, tol=3.2):
    """Gruppiert Woerter zu Zeilen ueber die Zeilenmitte (Ersatzschrift fuer Sonderzeichen
    hat eine andere Hoehe und sitzt ~2 pt tiefer). Jede Zeile bekommt l[0]['c'] = Mitte."""
    for w in words:
        w['c'] = w['gy'] + w['h'] / 2.0
    words = sorted(words, key=lambda w: (w['c'], w['x']))
    L = []
    for w in words:
        if L and abs(L[-1][0]['c'] - w['c']) <= tol:
            L[-1].append(w)
        else:
            L.append([w])
    for l in L:
        c = min(w['c'] for w in l)
        l.sort(key=lambda w: w['x'])
        for w in l:
            w['lc'] = c
    return L


def score_from(ws):
    s = ''.join(w['t'] for w in sorted(ws, key=lambda w: w['x']))
    m = re.fullmatch(r'\(?(\d+)-(\d+)\)?', s)
    return (int(m.group(1)), int(m.group(2))) if m else None


def names_split(nwords, s, flags, dgy):
    """Namenszeilen -> (heim, gast, oberste_gy). Zeilen muessen vom Datum aufwaerts
    zusammenhaengen (Abstand 9,6 = Umbruch im Namen, 16 = naechstes Team, 15 = Datum)."""
    L = lines_of(nwords)
    L = [l for l in L if l[0]['lc'] < dgy + 5.04 - 1]
    if not L:
        flags.append('keine_namen')
        return '', '', dgy, []
    keep = []
    below = dgy + 5.04 * s
    for l in reversed(L):
        gap = (below - l[0]['lc']) / s
        if 7.5 <= gap <= 19:
            keep.insert(0, l); below = l[0]['lc']
        elif gap > 150 and int(below // 1000) != int(l[0]['lc'] // 1000) and (below % 1000) < 120:
            flags.append('seitenumbruch_im_spiel')
            keep.insert(0, l); below = l[0]['lc']
        else:
            break
    if not keep:
        flags.append('keine_namen')
        return '', '', dgy, []
    teams = [[' '.join(w['t'] for w in keep[0])]]
    for a, b in zip(keep, keep[1:]):
        gap = (b[0]['lc'] - a[0]['lc']) / s
        txt = ' '.join(w['t'] for w in b)
        if gap < 12.5:
            teams[-1].append(txt)
        else:
            teams.append([txt])
    if len(teams) != 2:
        flags.append('teams_%d' % len(teams))
    heim = ' '.join(teams[0])
    gast = ' '.join(' '.join(t) for t in teams[1:])
    used = [w for l in keep for w in l]
    return heim, gast, min(w['gy'] for w in keep[0]), used


def parse(path, seite):
    """Wörter einer Seite (TSV von pdftotext) -> Liste der Spiele, nach `seite` (seiten.py)."""
    W = load(path)
    dw = [w for w in W if DATE.match(w['t']) and w['x'] < 80]
    if not dw:
        return []
    # Datumsspalte und Schriftgröße bestimmen den Maßstab des Exports
    x0 = collections.Counter(round(w['x'], 2) for w in dw).most_common(1)[0][0]
    hd = collections.Counter(round(w['h'], 2) for w in dw).most_common(1)[0][0]
    s = hd / 10.08
    dx = x0 - 68.0
    dw = sorted([w for w in dw if near(w['x'], x0, 1.0)], key=lambda w: w['gy'])
    H = lambda w, v: near(w['h'] / s, v, 0.16)
    X = lambda w: w['x'] - dx
    isname = lambda w: (H(w, 13.44) or H(w, 11.20)) and 67.0 <= X(w) < 200
    known = lambda w: any(H(w, v) for v in (12.48, 13.44, 10.56, 15.36, 10.08, 17.28, 11.20, 11.52))
    kopfzeile = lambda w: DATE.match(w['t']) or (TIME.match(w['t']) and w['x'] < 150)
    passt = lambda w, sp: (sp.von <= X(w) < sp.bis and (not sp.hoehen or any(H(w, v) for v in sp.hoehen))
                           and sp.muster.fullmatch(w['t']))
    W.sort(key=lambda w: w['gy'])
    gys = [w['gy'] for w in W]
    zwischen = lambda a, b: W[bisect.bisect_right(gys, a):bisect.bisect_right(gys, b)]
    versatz = seite.band[0] * (s if seite.band[1] else 1.0)
    games = []
    for k, d in enumerate(dw):
        lo = dw[k - 1]['gy'] if k else d['gy'] - 120
        hi = d['gy']
        nx = dw[k + 1]['gy'] if k + 1 < len(dw) else d['gy'] + 120
        flags = []
        tw = [w for w in W if near(w['gy'], d['gy'], 1.0) and TIME.match(w['t']) and w['x'] < 150]
        g = dict(datei=None, seite=d['pg'], tag=d['t'].replace('/', '.'), zeit=tw[0]['t'] if tw else None)
        band = [w for w in zwischen(lo + versatz, hi + versatz) if known(w) and not kopfzeile(w)]
        used = set()

        def take(pred):
            r = [w for w in band if id(w) not in used and pred(w)]
            used.update(id(w) for w in r)
            return r

        if seite.vorweg:
            take(lambda w: passt(w, seite.vorweg))
        # Teamnamen; danach das Band auf die Zeile des Spiels einengen (Kopfzeilen, Werbung fallen weg)
        heim, gast, topgy, nused = names_split([w for w in band if id(w) not in used and isname(w)], s, flags, d['gy'])
        used.update(id(w) for w in nused)
        band = [w for w in band if w['gy'] >= topgy - 6.0 * s]
        cw = take(lambda w: passt(w, seiten.LIGA))
        if len(cw) != 1:
            flags.append('code_%d' % len(cw))
        # Spalten der Seite, in ihrer Reihenfolge
        gef = {name: take(lambda w, sp=sp: passt(w, sp)) for name, sp in seite.spalten}
        erg_sp, ht_sp = seite.ergebnis
        if seite.ergebnis_darunter:
            unten = [w for w in zwischen(hi + 1.0, nx + 1.0) if known(w)]
            rw = [w for w in unten if passt(w, erg_sp)]
            allh = [w for w in unten if passt(w, ht_sp)]
        else:
            rw = take(lambda w: passt(w, erg_sp))
            allh = take(lambda w: passt(w, ht_sp))
        g.update(lg=' '.join(w['t'] for w in cw) if cw else None, h=heim, g=gast)
        g.update(seite.werte(gef, flags))
        g.update(_gemeinsam(gef, rw, allh, take, flags))
        rest_w = [w for w in band if id(w) not in used]
        if rest_w:
            flags.append('rest:' + ' '.join('%s@%.0f' % (w['t'], w['x']) for w in rest_w[:8]))
        g['flags'] = flags
        games.append(g)
    return games


def _gemeinsam(gef, rw, allh, take, flags):
    """Was auf jeder Seite gleich ist: getipptes Ergebnis, Temperatur, Koeffizient, Status,
    Endstand, Halbzeit, Verlängerung."""
    tsw, dupw, tempw, kw, stw = gef['ts'], gef['dup'], gef['temp'], gef['koeff'], gef['status']
    ts = None
    if len(tsw) == 1:
        ts = tuple(int(v) for v in tsw[0]['t'].split('-'))
    dup = score_from(dupw) if dupw else None
    if ts is None and dup is not None:
        ts = dup
    elif ts is None:
        flags.append('ts_%d' % len(tsw))
    if dupw and dup is None: flags.append('dup_unlesbar')
    if dup is not None and ts is not None and dup != ts: flags.append('tipp_doppel_ungleich')
    temp = None
    if len(tempw) == 1 and re.fullmatch(r'-?\d+°', tempw[0]['t']):
        temp = int(tempw[0]['t'][:-1])
    koeff = None
    nullw = take(lambda w: w['t'] in ('null°-', 'null°'))
    if nullw and not kw and nullw[0]['t'].endswith('-'):
        koeff = '-'
    if len(kw) == 1:
        koeff = '-' if kw[0]['t'] == '-' else float(kw[0]['t'])
    elif len(kw) > 1:
        flags.append('koeff_%d' % len(kw))
    stw.sort(key=lambda w: w['gy'])
    sts = [w['t'] for w in stw]
    ext = [t for t in sts if t in ('AET', 'Pen.')]
    rest = [t for t in sts if t not in ('AET', 'Pen.')]
    RL = [score_from(l) for l in lines_of(rw)]
    if any(r is None for r in RL):
        flags.append('ergebnis_unlesbar')
    RL = [r for r in RL if r]
    HL = []; EL = []
    for l in lines_of(allh):
        sc = score_from(l)
        if sc is None:
            flags.append('ht_unlesbar'); continue
        if any('(' in w['t'] or ')' in w['t'] for w in l):
            HL.append(sc)
        else:
            EL.append(sc)
    if len(HL) > 1: flags.append('mehrere_HT')
    if len(RL) > 1: flags.append('ergebnisse_%d' % len(RL))
    if len(EL) > 1: flags.append('ext_ergebnisse_%d' % len(EL))
    if EL and not ext: flags.append('ext_ergebnis_ohne_AET')
    if ext and not EL: flags.append('AET_ohne_ext_ergebnis')
    ft = RL[-1] if RL else None
    return dict(ts='%d-%d' % ts if ts else None, temp=temp, koeff=koeff,
                status=' '.join(rest) if rest else None,
                ft='%d-%d' % ft if ft else None, ht='%d-%d' % HL[0] if HL else None,
                ext=ext[0] if ext else None, ext_erg='%d-%d' % EL[0] if EL else None)


def seite_von(pdf):
    """Welche Forebet-Seite ist das? Aus der Titelzeile der ersten Seite, sonst aus dem Dateinamen."""
    try:
        t = subprocess.run(['pdftotext', '-l', '1', '-layout', pdf, '-'], capture_output=True, text=True).stdout
    except OSError:
        t = ''
    m = re.search(r'\|\s*(.+)', t)
    return seiten.erkenne(m.group(1) if m else '', os.path.basename(pdf))


def lies_pdf(pdf, seite=None):
    """PDF -> Liste der Spiele (auch nicht beendete). seite: aus seiten.py, sonst wird sie erkannt."""
    seite = seite or seite_von(pdf)
    with tempfile.TemporaryDirectory() as d:
        tsv = os.path.join(d, 'seite.tsv')
        subprocess.run(['pdftotext', '-tsv', pdf, tsv], check=True)
        spiele = parse(tsv, seite)
    for g in spiele:
        g['datei'] = g['tag'][:5]
    return spiele


if __name__ == '__main__':
    import sys
    for pdf in sys.argv[1:]:
        seite = seite_von(pdf)
        G = lies_pdf(pdf, seite)
        print(os.path.basename(pdf), '· Seite', seite.name, '· Spiele', len(G),
              '· beendet', sum(1 for x in G if x['status'] == 'FT' and x['ft']),
              '· mit Lesefehler', sum(1 for x in G if x['flags']))
