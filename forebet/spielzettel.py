#!/usr/bin/env python3
"""Der Spielzettel: eine Seite, auf der steht, was gespielt wird – und was nicht.

  python3 forebet/spielzettel.py                 zeigt den Spielzettel als Text
  python3 forebet/spielzettel.py --html DATEI    schreibt die Vorlage fürs PDF

Die Regeln kommen aus regeln.py, die Zahlen „von 100“ werden aus forebet/daten/ gezählt.

Nicht Teil des Systems „Spielbild“ – siehe forebet/README.md.
"""
import html, sys
import daten, regeln, seiten
from zahlen import spieltage


def inhalt():
    """-> (Karten, Nicht-spielen-Liste, Ablauf, Fußzeile). Karte = (Art, Titel, Zeilen);
    Zeile = (Wenn, Dann, Treffer von 100, Zahl der Spiele)."""
    st = regeln.Stand(daten)
    z = lambda r: regeln.bisher(st.gruppe(r), r.wette)
    r = {(x.seite, x.wette): x for x in regeln.REGELN}
    X, H, B = seiten.X12, seiten.HTFT, seiten.BTTS
    dh, dg = regeln.bisher(st.doppelt('Heimsieg'), 'Heimsieg'), regeln.bisher(st.doppelt('Auswärtssieg'), 'Auswärtssieg')
    bj, bo = z(r[B, 'BTTS Ja']), regeln.bisher(st.btts_ohne_favorit(), 'BTTS Ja')
    karten = [
        ('stark', 'Seite „1X2“ – Sieg-Wette', [
            ('Tipp 1 und die Heim-Zahl ist %d oder höher' % regeln.X12_AB, 'Heimsieg') + tuple(z(r[X, 'Heimsieg']))[::-1],
            ('Tipp 2 und die Gast-Zahl ist %d oder höher' % regeln.X12_AB, 'Auswärtssieg') + tuple(z(r[X, 'Auswärtssieg']))[::-1],
        ]),
        ('stark', 'Seite „Halbzeit/Endstand“ – Sieg-Wette', [
            ('Tipp 1/1 und die Zahl ist %d oder höher' % regeln.HTFT_AB, 'Heimsieg') + tuple(z(r[H, 'Heimsieg']))[::-1],
            ('Tipp 2/2 und die Zahl ist %d oder höher' % regeln.HTFT_AB, 'Auswärtssieg') + tuple(z(r[H, 'Auswärtssieg']))[::-1],
        ]),
        ('stern', '★ Beide Seiten zeigen dieselbe Sieg-Wette – die besten Spiele', [
            ('1X2 ab %d und 1/1 ab %d' % (regeln.X12_AB, regeln.HTFT_AB), 'Heimsieg', dh.q, dh.n),
            ('1X2 ab %d und 2/2 ab %d' % (regeln.X12_AB, regeln.HTFT_AB), 'Auswärtssieg', dg.q, dg.n),
        ]),
        ('schwach', 'Seite „Beide treffen“ – schwächer', [
            ('Ja-Zahl ist %d bis %d' % (regeln.BTTS_VON, regeln.BTTS_BIS - 1), 'BTTS Ja', bj.q, bj.n),
            ('… und auf der 1X2-Seite liegen Heim- und Gast-Zahl weniger als %d auseinander' % regeln.FAVORIT_AB,
             'BTTS Ja', bo.q, bo.n),
        ]),
    ]
    nicht = [
        'Unentschieden – auf keiner Seite, bei keiner Zahl',
        'X/1, X/2 und X/X auf „Halbzeit/Endstand“ – egal wie hoch die Zahl ist',
        'Sieg-Tipps unter den Grenzen (1X2 unter %d, 1/1 und 2/2 unter %d)' % (regeln.X12_AB, regeln.HTFT_AB),
        'BTTS Nein – und BTTS Ja, wenn die Ja-Zahl unter %d oder ab %d liegt' % (regeln.BTTS_VON, regeln.BTTS_BIS),
        'BTTS Ja, wenn die 1X2-Seite einen klaren Favoriten zeigt (Heim- und Gast-Zahl %d oder mehr auseinander)' % regeln.FAVORIT_AB,
        'Jugend, Frauen, 3. Ligen und tiefer',
    ]
    ablauf = [
        'Du schickst mir die Forebet-Seiten des Tages als PDF – am besten alle drei.',
        'Ich schicke dir eine kurze Liste: Spiel → Wette.',
        'Was nicht auf der Liste steht, wird nicht gespielt.',
    ]
    tage = spieltage(st.je[X])
    fuss = ('„von 100“ = so oft ging die Wette in den bisherigen Spielen auf (1. und 2. Ligen, %s bis %s). '
            'Das sagt nicht, ob sie sich bei der Quote lohnt.' % (tage[0][:5] + '.', tage[-1]))
    return karten, nicht, ablauf, fuss


def text():
    karten, nicht, ablauf, fuss = inhalt()
    out = ['FOREBET – WAS DU SPIELEN KANNST', '']
    for _, titel, zeilen in karten:
        out.append(titel)
        out += ['  %s  →  %s   (%d von 100, %d Spiele)' % z for z in zeilen]
        out.append('')
    out += ['NICHT SPIELEN'] + ['  – ' + n for n in nicht] + ['', 'SO LÄUFT ES'] + ['  %d. %s' % (i + 1, a) for i, a in enumerate(ablauf)]
    return '\n'.join(out + ['', fuss])


def als_html():
    karten, nicht, ablauf, fuss = inhalt()
    e = html.escape
    out = ['<!doctype html><html lang="de"><head><meta charset="utf-8"><title>Forebet-Spielzettel</title><style>%s</style></head><body>' % CSS,
           '<h1>Forebet – was du spielen kannst</h1><p class="unter">Nur 1. und 2. Ligen · ohne Jugend und Frauen</p>']
    for art, titel, zeilen in karten:
        out.append('<div class="karte %s"><h2>%s</h2>' % (art, e(titel)))
        for wenn, dann, q, n in zeilen:
            out.append('<div class="zeile"><span class="wenn">%s</span><span class="pfeil">→</span><span class="dann">%s</span>'
                       '<span class="q">%d von 100<small>%d Spiele</small></span></div>' % (e(wenn), e(dann), q, n))
        out.append('</div>')
    out.append('<div class="karte nicht"><h2>Nicht spielen</h2><ul>%s</ul></div>' % ''.join('<li>%s</li>' % e(n) for n in nicht))
    out.append('<div class="karte ablauf"><h2>So läuft es</h2><ol>%s</ol></div>' % ''.join('<li>%s</li>' % e(a) for a in ablauf))
    out.append('<p class="fuss">%s</p></body></html>' % e(fuss))
    return '\n'.join(out)


CSS = '''
@page { size: A4; margin: 12mm 13mm; }
* { box-sizing: border-box; }
body { font: 11pt/1.3 -apple-system, "Helvetica Neue", Arial, sans-serif; color: #1c2430; margin: 0; }
h1 { font-size: 22pt; margin: 0; letter-spacing: -.3pt; }
.unter { color: #5a6676; margin: 2pt 0 8pt; }
.karte { border-radius: 7pt; padding: 7pt 12pt 6pt; margin: 0 0 6pt; break-inside: avoid; border-left: 7pt solid; }
.karte h2 { font-size: 12.5pt; margin: 0 0 4pt; }
.stark { background: #e3f4e8; border-color: #1e8e4e; }
.stern { background: #d3eedb; border-color: #0f6b38; }
.schwach { background: #fdf3cf; border-color: #d9a400; }
.nicht { background: #fbe4dc; border-color: #c6452c; }
.ablauf { background: #eef3fb; border-color: #2f6fd0; }
.zeile { display: flex; align-items: center; gap: 9pt; padding: 3.5pt 0; border-top: .7pt solid rgba(0,0,0,.12); }
.zeile:first-of-type { border-top: 0; }
.wenn { flex: 1; }
.pfeil { font-size: 15pt; color: #5a6676; }
.dann { font-weight: 800; font-size: 14pt; width: 108pt; }
.q { font-weight: 800; font-size: 14pt; width: 92pt; text-align: right; }
.q small { display: block; font-weight: 400; font-size: 8.5pt; color: #5a6676; }
ul, ol { margin: 0; padding-left: 16pt; }
li { margin: 1.5pt 0; }
.fuss { color: #5a6676; font-size: 8.5pt; margin: 6pt 0 0; }
'''

if __name__ == '__main__':
    if '--html' in sys.argv:
        ziel = sys.argv[sys.argv.index('--html') + 1]
        with open(ziel, 'w', encoding='utf-8') as f:
            f.write(als_html())
        print('geschrieben:', ziel)
    else:
        print(text())
