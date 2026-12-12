#!/usr/bin/env python3
"""Sagt, was an einem Spieltag gespielt wird: eine kurze Liste „Spiel → Wette“.

  python3 forebet/auswahl.py DATEI.pdf [DATEI.pdf …]

Übergeben werden die Forebet-Seiten eines Spieltags als PDF – „1X2“, „Halbzeit/Endstand“,
„Beide treffen“, einzeln oder zusammen (die Seite wird erkannt). Ausgegeben werden nur
Spiele aus 1. und 2. Ligen (ohne Jugend und Frauen), auf die eine der Regeln aus regeln.py
passt. Alles andere wird nicht gespielt.

„Bisher“ zeigt, wie oft diese Wette bei solchen Spielen bisher aufging. Ist ein Spiel der
Datei schon beendet, steht das Ergebnis dabei – so lässt sich eine alte Seite nachprüfen.
"""
import os, sys
import daten, regeln, seiten
from ligen import top_liga
from parser import lies_pdf, seite_von
from zahlen import WETTEN, spieltage


def lies_spieltag(pdfs):
    """PDFs -> {Spiel: {Seite: Angaben}}, gelesene Spiele je Seite, Zahl der Lesefehler."""
    spiele, gelesen, fehler = {}, {s: 0 for s in seiten.ALLE}, 0
    for pdf in pdfs:
        seite = seite_von(pdf)
        for s in lies_pdf(pdf, seite):
            if not seite.gelesen(s):
                fehler += 1
                continue
            e = spiele.setdefault(daten.schluessel(s), {})
            if seite not in e:
                e[seite] = daten.ergaenze(s, seite)
                gelesen[seite] += 1
    return spiele, gelesen, fehler


def eins(e):
    """Irgendeine der Seiten des Spiels – für Zeit, Liga, Namen, Ergebnis."""
    return next(iter(e.values()))


def tabelle(titel, zeilen, mit_ergebnis):
    print('\n## %s (%d)\n' % (titel, len(zeilen)))
    if not zeilen:
        print('Heute nichts.')
        return
    kopf = ['Zeit', 'Liga', 'Spiel', 'Wette', 'Warum', 'Bisher'] + (['Ergebnis'] if mit_ergebnis else [])
    print('| ' + ' | '.join(kopf) + ' |')
    print('|' + '---|' * len(kopf))
    for s, w in zeilen:
        zeile = [s['zeit'] or '?', s['lg'], '%s – %s' % (s['h'], s['g']),
                 '**%s**%s' % (w.wette, ' ★' if w.doppelt else ''), w.warum,
                 '%d von 100' % w.bisher.q if w.bisher.n else '–']
        if mit_ergebnis:
            zeile.append('%s %s' % (s['ft'].replace('-', ':'), '✓' if WETTEN[w.wette](s) else '✗') if s.get('ft') else '–')
        print('| ' + ' | '.join(zeile) + ' |')


def main(pdfs):
    stand = regeln.Stand(daten)
    alle, gelesen, fehler = lies_spieltag(pdfs)
    spiele = sorted((e for e in alle.values() if top_liga(eins(e))), key=lambda e: daten.zeit_key(eins(e)))
    sieg = [(eins(e), w) for e in spiele for w in [regeln.sieg_wette(e, stand)] if w]
    btts = [(eins(e), w) for e in spiele for w in [regeln.btts_wette(e, stand)] if w]
    sieg.sort(key=lambda sw: (not sw[1].doppelt, daten.zeit_key(sw[0])))
    mit_ergebnis = any(eins(e).get('ft') for e in spiele)

    print('# Spielen am %s' % ', '.join(spieltage([eins(e) for e in alle.values()])))
    print()
    print('Gelesen: ' + ' · '.join('%s (%d Spiele)' % (s.name, gelesen[s]) for s in (seiten.X12, seiten.HTFT, seiten.BTTS) if gelesen[s])
          + ' · davon 1./2. Liga ohne Jugend und Frauen: %d' % len(spiele) + (' · nicht lesbar: %d' % fehler if fehler else ''))
    if gelesen[seiten.X12] or gelesen[seiten.HTFT]:
        tabelle('Sieg-Wetten', sieg, mit_ergebnis)
        if any(w.doppelt for _, w in sieg):
            print('\n★ = beide Seiten („1X2“ und „Halbzeit/Endstand“) zeigen dieselbe Wette.')
    if gelesen[seiten.BTTS]:
        tabelle('BTTS Ja – schwächer', btts, mit_ergebnis)
    fehlt = [s.name for s in (seiten.X12, seiten.HTFT, seiten.BTTS) if not gelesen[s]]
    print('\nAlles andere an diesem Tag: nicht spielen.' + (' Nicht geschickt: Seite „%s“.' % '“, „'.join(fehlt) if fehlt else ''))
    print('„Bisher“ = wie oft diese Wette bei solchen Spielen bisher aufging – nicht, ob sie sich bei der Quote lohnt.')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
