#!/usr/bin/env python3
"""Liest einen PDF-Export einer Forebet-Spieltagsseite (Safari, „Als PDF sichern“).

Drei Seitentypen: art='h' = „Halbzeit/Endstand“, art='b' = „Beide treffen (BTTS)“,
art='x' = „1X2“ (drei Prozentzahlen für Heimsieg, Unentschieden, Auswärtssieg).
Gelesen wird über `pdftotext -tsv` (jedes Wort mit Koordinaten und Schrifthöhe); die Werte
werden über Spalte und Schriftklasse zugeordnet. Dadurch stören Werbe-Einblendungen,
umbrochene Teamnamen und Zeilen mit Verlängerung/Elfmeterschießen nicht.

Jedes Spiel trägt `flags`: leer = sauber gelesen, sonst steht dort, was fehlte.

Nicht Teil des Systems „Spielbild“ – siehe forebet/README.md.
"""
import re, os, collections, subprocess, tempfile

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


def parse(path, kind):
    W = load(path)
    datei = None
    dw = [w for w in W if DATE.match(w['t']) and w['x'] < 80]
    if not dw:
        return []
    x0 = collections.Counter(round(w['x'], 2) for w in dw).most_common(1)[0][0]
    hd = collections.Counter(round(w['h'], 2) for w in dw).most_common(1)[0][0]
    s = hd / 10.08
    dx = x0 - 68.0
    dw = sorted([w for w in dw if near(w['x'], x0, 1.0)], key=lambda w: w['gy'])
    H = lambda w, v: near(w['h'] / s, v, 0.16)
    isname = lambda w: (H(w, 13.44) or H(w, 11.20)) and 67.0 <= w['x'] - dx < 200
    known = lambda w: any(H(w, v) for v in (12.48, 13.44, 10.56, 15.36, 10.08, 17.28, 11.20, 11.52))
    W.sort(key=lambda w: w['gy'])
    gys = [w['gy'] for w in W]
    import bisect
    games = []
    for k, d in enumerate(dw):
        lo = dw[k - 1]['gy'] if k else d['gy'] - 120
        hi = d['gy']
        nx = dw[k + 1]['gy'] if k + 1 < len(dw) else d['gy'] + 120
        flags = []
        tw = [w for w in W if near(w['gy'], d['gy'], 1.0) and TIME.match(w['t']) and w['x'] < 150]
        zeit = tw[0]['t'] if tw else None
        if kind in ('h', 'x'):
            band = [w for w in W[bisect.bisect_right(gys, lo + 8.0 * s):bisect.bisect_right(gys, hi + 8.0 * s)] if known(w)]
            band = [w for w in band if not (DATE.match(w['t']) or (TIME.match(w['t']) and w['x'] < 150))]
        else:
            band = [w for w in W[bisect.bisect_right(gys, lo + 1.0):bisect.bisect_right(gys, hi + 1.0)] if known(w)]
            band = [w for w in band if not (DATE.match(w['t']) or (TIME.match(w['t']) and w['x'] < 150))]
        used = set()
        def take(pred):
            r = [w for w in band if id(w) not in used and pred(w)]
            for w in r:
                used.add(id(w))
            return r
        X = lambda w: w['x'] - dx
        g = dict(datei=datei, seite=d['pg'], tag=d['t'].replace('/', '.'), zeit=zeit)
        if kind == 'b':
            # Ergebnis/HT des VORIGEN Spiels liegen im selben Band links -> hier ignorieren
            take(lambda w: X(w) < 82 and (H(w, 12.48) or H(w, 10.56)) and re.fullmatch(r'\(?\d+\)?|-', w['t']))
        nw = [w for w in band if id(w) not in used and isname(w)]
        heim, gast, topgy, nused = names_split(nw, s, flags, d['gy'])
        for w in nused:
            used.add(id(w))
        # Band auf die Zeile des Spiels einengen (Kopfzeilen, Werbung darueber fallen weg)
        band = [w for w in band if w['gy'] >= topgy - 6.0 * s]
        cw = take(lambda w: X(w) < 66 and H(w, 10.56) and re.search(r'[^\W\d_]', w['t']) and not re.search(r'[()]', w['t']))
        code = ' '.join(w['t'] for w in cw) if cw else None
        if len(cw) != 1:
            flags.append('code_%d' % len(cw))
        if kind == 'h':
            pw = take(lambda w: w['t'].endswith('%') and 195 <= X(w) < 255)
            p = int(pw[0]['t'][:-1]) if len(pw) == 1 and pw[0]['t'][:-1].isdigit() else None
            tipw = sorted(take(lambda w: H(w, 15.36) and 262 <= X(w) < 330 and w['t'] in ('1', 'X', '2')), key=lambda w: w['x'])
            tsw = take(lambda w: H(w, 10.56) and 322 <= X(w) < 350 and re.fullmatch(r'\d+-\d+', w['t']))
            dupw = take(lambda w: 344 <= X(w) < 384 and (H(w, 12.48) or H(w, 17.28)) and re.fullmatch(r'\d+|-', w['t']))
            tempw = take(lambda w: w['t'].endswith('°') and 380 <= X(w) < 425)
            kw = take(lambda w: 425 <= X(w) < 462 and re.fullmatch(r'\d+\.\d+|-', w['t']))
            stw = take(lambda w: 462 <= X(w) < 560 and re.search(r'[A-Za-z]', w['t']))
            rw = take(lambda w: X(w) >= 498 and H(w, 12.48) and re.fullmatch(r'\d+|-', w['t']))
            allh = take(lambda w: X(w) >= 498 and H(w, 10.56) and re.fullmatch(r'\(?\d+\)?|-', w['t']))
            g.update(lg=code, h=heim, g=gast, p=p,
                     tht=tipw[0]['t'] if len(tipw) == 2 else None, tft=tipw[1]['t'] if len(tipw) == 2 else None)
            if p is None: flags.append('p_fehlt')
            if len(tipw) != 2: flags.append('tipps_%d' % len(tipw))
        elif kind == 'x':
            zahl = lambda lo_, hi_: take(lambda w: lo_ <= X(w) < hi_ and H(w, 12.48) and w['t'].isdigit())
            p1w, pxw, p2w = zahl(184, 209), zahl(209, 234), zahl(234, 259)
            tipw = take(lambda w: H(w, 15.36) and 260 <= X(w) < 282 and w['t'] in ('1', 'X', '2'))
            tsw = take(lambda w: H(w, 10.56) and 276 <= X(w) < 306 and re.fullmatch(r'\d+-\d+', w['t']))
            dupw = take(lambda w: 306 <= X(w) < 340 and (H(w, 12.48) or H(w, 17.28)) and re.fullmatch(r'\d+|-', w['t']))
            avgw = take(lambda w: 340 <= X(w) < 384 and re.fullmatch(r'\d+\.\d+', w['t']))
            tempw = take(lambda w: w['t'].endswith('°') and 380 <= X(w) < 425)
            kw = take(lambda w: 425 <= X(w) < 462 and re.fullmatch(r'\d+\.\d+|-', w['t']))
            stw = take(lambda w: 462 <= X(w) < 500 and re.search(r'[A-Za-z]', w['t']))
            rw = take(lambda w: X(w) >= 498 and H(w, 12.48) and re.fullmatch(r'\d+|-', w['t']))
            allh = take(lambda w: X(w) >= 498 and H(w, 10.56) and re.fullmatch(r'\(?\d+\)?|-', w['t']))
            eins = lambda ws: int(ws[0]['t']) if len(ws) == 1 else None
            g.update(lg=code, h=heim, g=gast, p1=eins(p1w), px=eins(pxw), p2=eins(p2w),
                     tipp=tipw[0]['t'] if len(tipw) == 1 else None,
                     avg=float(avgw[0]['t']) if len(avgw) == 1 else None)
            if None in (g['p1'], g['px'], g['p2']): flags.append('prozent_fehlt')
            if len(tipw) != 1: flags.append('tipp_%d' % len(tipw))
        else:
            pnw = take(lambda w: 188 <= X(w) < 218 and H(w, 12.48) and w['t'].isdigit())
            pjw = take(lambda w: 228 <= X(w) < 258 and H(w, 12.48) and w['t'].isdigit())
            tipw = take(lambda w: w['t'] in ('Ja', 'Nein') and 268 <= X(w) < 300)
            tsw = take(lambda w: H(w, 10.56) and 296 <= X(w) < 330 and re.fullmatch(r'\d+-\d+', w['t']))
            dupw = take(lambda w: 334 <= X(w) < 374 and (H(w, 12.48) or H(w, 17.28)) and re.fullmatch(r'\d+|-', w['t']))
            avgw = take(lambda w: 372 <= X(w) < 412 and re.fullmatch(r'\d+\.\d+', w['t']))
            tempw = take(lambda w: w['t'].endswith('°') and 405 <= X(w) < 460)
            kw = take(lambda w: 462 <= X(w) < 508 and re.fullmatch(r'\d+\.\d+|-', w['t']))
            stw = take(lambda w: 505 <= X(w) < 580 and re.search(r'[A-Za-z]', w['t']))
            # Ergebniszeilen NACH dem Datum, links
            rb = [w for w in W[bisect.bisect_right(gys, hi + 1.0):bisect.bisect_right(gys, nx + 1.0)]
                  if w['x'] - dx < 80 and known(w)]
            rw = [w for w in rb if H(w, 12.48) and re.fullmatch(r'\d+|-', w['t'])]
            allh = [w for w in rb if H(w, 10.56) and re.fullmatch(r'\(?\d+\)?|-', w['t'])]
            g.update(lg=code, h=heim, g=gast,
                     pn=int(pnw[0]['t']) if len(pnw) == 1 else None, pj=int(pjw[0]['t']) if len(pjw) == 1 else None,
                     tipp=tipw[0]['t'] if len(tipw) == 1 else None,
                     avg=float(avgw[0]['t']) if len(avgw) == 1 else None)
            if len(pnw) != 1 or len(pjw) != 1: flags.append('prozent_fehlt')
            if len(tipw) != 1: flags.append('tipp_%d' % len(tipw))
            if len(avgw) != 1: flags.append('avg_%d' % len(avgw))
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
        status = ' '.join(rest) if rest else None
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
        g.update(ts='%d-%d' % ts if ts else None, temp=temp, koeff=koeff, status=status,
                 ft='%d-%d' % ft if ft else None, ht='%d-%d' % HL[0] if HL else None,
                 ext=ext[0] if ext else None, ext_erg='%d-%d' % EL[0] if EL else None)
        rest_w = [w for w in band if id(w) not in used]
        if rest_w:
            flags.append('rest:' + ' '.join('%s@%.0f' % (w['t'], w['x']) for w in rest_w[:8]))
        g['flags'] = flags
        games.append(g)
    return games


def art_von(pdf):
    """Seitentyp: 'h' = Halbzeit/Endstand, 'b' = Beide treffen, 'x' = 1X2.
    Gelesen aus der Titelzeile der ersten Seite („… | 1X2 Predictions“), sonst aus dem Dateinamen."""
    try:
        t = subprocess.run(['pdftotext', '-l', '1', '-layout', pdf, '-'], capture_output=True, text=True).stdout
    except OSError:
        t = ''
    m = re.search(r'\|\s*(.+)', t)
    titel = (m.group(1) if m else '').lower()
    name = os.path.basename(pdf).lower()
    for quelle in (titel, name):
        if 'btts' in quelle or 'beide' in quelle or 'both teams' in quelle:
            return 'b'
        if 'halbzeit/endstand' in quelle or 'halbzeit-endstand' in quelle or 'ht/ft' in quelle:
            return 'h'
        if '1x2' in quelle or 'football_predictions' in quelle or 'finished_matches' in quelle:
            return 'x'
    return 'h'


def lies_pdf(pdf, art=None):
    """PDF -> Liste der Spiele (auch nicht beendete). art: 'h', 'b', 'x' oder None (wird erkannt)."""
    art = art or art_von(pdf)
    with tempfile.TemporaryDirectory() as d:
        tsv = os.path.join(d, 'seite.tsv')
        subprocess.run(['pdftotext', '-tsv', pdf, tsv], check=True)
        spiele = parse(tsv, art)
    for g in spiele:
        g['datei'] = g['tag'][:5]
    return spiele


if __name__ == '__main__':
    import sys
    for pdf in sys.argv[1:]:
        G = lies_pdf(pdf)
        print(os.path.basename(pdf), '· Art', art_von(pdf), '· Spiele', len(G),
              '· beendet', sum(1 for x in G if x['status'] == 'FT' and x['ft']),
              '· mit Lesefehler', sum(1 for x in G if x['flags']))
