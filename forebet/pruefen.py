#!/usr/bin/env python3
"""Selbsttest der Forebet-Auswahl.

  python3 forebet/pruefen.py                    prüft Datensätze, Regeln und die drei Berichte
  python3 forebet/pruefen.py ORDNER_MIT_PDFS    liest zusätzlich alle Forebet-PDFs des Ordners neu
                                                und vergleicht sie mit den Datensätzen

Der zweite Aufruf ist die Probe nach jeder Änderung an parser.py oder seiten.py: Jedes
beendete Spiel der PDFs muss genau so im Datensatz stehen, wie es dort schon steht.
"""
import glob, os, sys
import analyse_1x2, analyse_btts, analyse_htft, daten, regeln, seiten
from ligen import top_liga
from parser import lies_pdf, seite_von

fehler = []


def pruefe(name, ok, was=''):
    print('%s  %s%s' % ('ok    ' if ok else 'FEHLER', name, (' – ' + str(was)) if was and not ok else ''))
    if not ok:
        fehler.append(name)


def datensaetze():
    for seite in seiten.ALLE:
        D = daten.roh(seite)
        pruefe('%s: Datensatz vorhanden (%d Spiele)' % (seite.name, len(D)), bool(D))
        pruefe('%s: alle Felder da' % seite.name, all(set(s) == set(seite.felder) for s in D))
        pruefe('%s: kein Spiel doppelt' % seite.name, len({daten.schluessel(s) for s in D}) == len(D))
        pruefe('%s: jedes Spiel beendet und vollständig' % seite.name,
               all(seite.vollstaendig(dict(s, status='FT')) for s in D))
    X = daten.roh(seiten.X12)
    pruefe('1X2: die drei Zahlen ergeben 99–101', all(99 <= s['p1'] + s['px'] + s['p2'] <= 101 for s in X))
    pruefe('1X2: der Tipp ist die größte Zahl',
           all(max(s['p1'], s['px'], s['p2']) == {'1': s['p1'], 'X': s['px'], '2': s['p2']}[s['tipp']] for s in X))
    B = daten.roh(seiten.BTTS)
    pruefe('Beide treffen: Nein + Ja ergeben 99–101', all(99 <= s['pn'] + s['pj'] <= 101 for s in B))
    # dieselben Spiele auf verschiedenen Seiten müssen denselben Endstand tragen (2 Abweichungen stammen von Forebet)
    P = daten.verknuepfe(X, daten.roh(seiten.HTFT))
    ungleich = sum(1 for a, b in P if a['ft'] != b['ft'])
    pruefe('1X2 und Halbzeit/Endstand: gleicher Endstand (%d gemeinsame Spiele, %d ungleich)' % (len(P), ungleich), ungleich <= 2)


def ligen():
    ja = [dict(lg='De1', h='Bayern', g='Dortmund'), dict(lg='EPL', h='Arsenal', g='Chelsea'), dict(lg='Dk1', h='Viborg FF', g='AGF')]
    nein = [dict(lg='De3', h='A', g='B'), dict(lg='PL2', h='A', g='B'), dict(lg='De1', h='Bayern U19', g='B'),
            dict(lg='Es1', h='Barcelona W', g='B'), dict(lg='EUC', h='A', g='B')]
    pruefe('Ligen: 1./2. Liga zählt', all(top_liga(s) for s in ja))
    pruefe('Ligen: 3. Liga, U23-Liga, Jugend, Frauen, Europapokal zählen nicht', not any(top_liga(s) for s in nein))


def regelwerk():
    stand = regeln.Stand(daten)
    for r in regeln.REGELN:
        pruefe('Regel „%s: %s“ hat Spiele (%d)' % (r.seite.name, r.name, len(stand.gruppe(r))), bool(stand.gruppe(r)))
    X = stand.je[seiten.X12][0]
    stark = dict(X, tipp='1', p1=70, px=20, p2=10, pt=70, d=60)
    w = regeln.sieg_wette({seiten.X12: stark}, stand)
    pruefe('1X2 Tipp 1 mit 70 % → Heimsieg', bool(w) and w.wette == 'Heimsieg' and not w.doppelt)
    pruefe('1X2 Tipp 1 mit 67 % → nicht spielen', regeln.sieg_wette({seiten.X12: dict(stark, p1=67, pt=67)}, stand) is None)
    pruefe('1X2 Tipp X → nicht spielen', regeln.sieg_wette({seiten.X12: dict(stark, tipp='X', px=70, p1=20, pt=70)}, stand) is None)
    H = stand.je[seiten.HTFT][0]
    w = regeln.sieg_wette({seiten.HTFT: dict(H, kl='2/2', p=33)}, stand)
    pruefe('Halbzeit/Endstand 2/2 mit 33 % → Auswärtssieg', bool(w) and w.wette == 'Auswärtssieg')
    pruefe('Halbzeit/Endstand 2/2 mit 31 % → nicht spielen', regeln.sieg_wette({seiten.HTFT: dict(H, kl='2/2', p=31)}, stand) is None)
    pruefe('Halbzeit/Endstand X/1 mit 40 % → nicht spielen', regeln.sieg_wette({seiten.HTFT: dict(H, kl='X/1', p=40)}, stand) is None)
    w = regeln.sieg_wette({seiten.X12: stark, seiten.HTFT: dict(H, kl='1/1', p=35)}, stand)
    pruefe('beide Seiten zeigen Heimsieg → doppelt bestätigt', bool(w) and w.doppelt)
    B = stand.je[seiten.BTTS][0]
    ja = dict(B, pj=64, pn=36)
    pruefe('Beide treffen Ja 64 % → BTTS Ja', bool(regeln.btts_wette({seiten.BTTS: ja}, stand)))
    pruefe('Beide treffen Ja 72 % → nicht spielen', regeln.btts_wette({seiten.BTTS: dict(ja, pj=72)}, stand) is None)
    pruefe('Beide treffen Ja 64 %, 1X2 mit klarem Favoriten → nicht spielen',
           regeln.btts_wette({seiten.BTTS: ja, seiten.X12: stark}, stand) is None)
    pruefe('Beide treffen Ja 64 %, 1X2 ohne klaren Favoriten → BTTS Ja',
           bool(regeln.btts_wette({seiten.BTTS: ja, seiten.X12: dict(stark, d=10)}, stand)))


def berichte():
    for name, modul in (('1X2', analyse_1x2), ('Halbzeit/Endstand', analyse_htft), ('Beide treffen', analyse_btts)):
        b = modul.baue()
        md, html = b.markdown(), b.html()
        pruefe('Bericht %s lässt sich bauen (Markdown und HTML)' % name, '## 1 ·' in md and '</html>' in html)
        pruefe('%s ist auf dem Stand der Daten' % os.path.relpath(modul.ZIEL),
               os.path.exists(modul.ZIEL) and open(modul.ZIEL, encoding='utf-8').read() == md,
               'python3 forebet/%s.py laufen lassen' % modul.__name__)


def pdfs(ordner):
    dateien = sorted(glob.glob(os.path.join(ordner, '*.pdf')))
    pruefe('PDFs gefunden (%d)' % len(dateien), bool(dateien))
    soll = {seite: {daten.schluessel(s): s for s in daten.roh(seite)} for seite in seiten.ALLE}
    gelesen = {seite: {} for seite in seiten.ALLE}
    zeilen = 0
    for pdf in dateien:
        seite = seite_von(pdf)
        G = lies_pdf(pdf, seite)
        zeilen += len(G)
        for s in G:
            if seite.vollstaendig(s):
                gelesen[seite].setdefault(daten.schluessel(s), {f: s[f] for f in seite.felder})
    print('       %d Zeilen aus %d PDFs gelesen' % (zeilen, len(dateien)))
    for seite in seiten.ALLE:
        if not gelesen[seite]:
            continue
        anders = [k for k, s in gelesen[seite].items() if soll[seite].get(k) != s]
        pruefe('%s: %d beendete Spiele neu gelesen, alle wie im Datensatz' % (seite.name, len(gelesen[seite])),
               not anders, '%d weichen ab, z. B. %s' % (len(anders), anders[:2]))


if __name__ == '__main__':
    datensaetze(); ligen(); regelwerk(); berichte()
    if len(sys.argv) > 1:
        pdfs(sys.argv[1])
    print('\n%s' % ('ALLES IN ORDNUNG' if not fehler else '%d FEHLER' % len(fehler)))
    sys.exit(1 if fehler else 0)
