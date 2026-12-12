#!/usr/bin/env python3
"""Nimmt beendete Spiele aus Forebet-PDFs in die Datensätze auf.

  python3 forebet/aufnehmen.py DATEI.pdf [DATEI.pdf …]

„Halbzeit/Endstand“-Seiten gehen nach forebet/daten/htft.json, „Beide treffen“-Seiten nach
forebet/daten/btts.json (erkannt am Dateinamen). Aufgenommen wird nur, was beendet ist (Status
FT) und vollständig gelesen wurde; Spiele, die schon im Datensatz stehen, werden nicht doppelt
gezählt. Nicht beendete Spieltage bringen nichts – die erst nach den Spielen exportieren.
"""
import json, os, sys
from parser import lies_pdf, art_von
from regeln import HTFT, BTTS, norm

FELDER = {
    'h': ('tag', 'zeit', 'lg', 'h', 'g', 'p', 'tht', 'tft', 'ts', 'ft', 'ht'),
    'b': ('tag', 'zeit', 'lg', 'h', 'g', 'pn', 'pj', 'tipp', 'ts', 'avg', 'ft', 'ht'),
}


def vollstaendig(s, art):
    if s['status'] != 'FT' or not s['ft'] or not s['ts']:
        return False
    if art == 'h':
        return s['p'] is not None and s['tht'] and s['tft'] and bool(s['ht'])
    return s['pj'] is not None and s['pn'] is not None and bool(s['tipp'])


def main(pdfs):
    for art, pfad in (('h', HTFT), ('b', BTTS)):
        dateien = [p for p in pdfs if art_von(p) == art]
        if not dateien:
            continue
        D = json.load(open(pfad, encoding='utf-8')) if os.path.exists(pfad) else []
        da = {(s['tag'], norm(s['h']), norm(s['g'])) for s in D}
        for pdf in dateien:
            G = lies_pdf(pdf, art)
            neu = schon = offen = 0
            for s in G:
                if not vollstaendig(s, art):
                    offen += 1
                    continue
                k = (s['tag'], norm(s['h']), norm(s['g']))
                if k in da:
                    schon += 1
                    continue
                da.add(k)
                D.append({f: s[f] for f in FELDER[art]})
                neu += 1
            print('%s: %d Zeilen · neu aufgenommen %d · schon vorhanden %d · nicht beendet/unvollständig %d'
                  % (os.path.basename(pdf), len(G), neu, schon, offen))
        D.sort(key=lambda s: (s['tag'][6:], s['tag'][3:5], s['tag'][:2], s['zeit'] or '', s['h']))
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(pfad, 'w', encoding='utf-8') as f:
            f.write('[\n' + ',\n'.join(json.dumps(s, ensure_ascii=False) for s in D) + '\n]\n')
        print('%s: %d Spiele' % (os.path.relpath(pfad), len(D)))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
