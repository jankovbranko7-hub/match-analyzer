#!/usr/bin/env python3
"""Nimmt beendete Spiele aus Forebet-PDFs in die Datensätze auf.

  python3 forebet/aufnehmen.py DATEI.pdf [DATEI.pdf …]

Jede Seite geht in ihren Datensatz (forebet/daten/htft.json, btts.json, x12.json – erkannt
an der Titelzeile). Aufgenommen wird nur, was beendet ist (Status FT) und vollständig gelesen
wurde; Spiele, die schon im Datensatz stehen, werden nicht doppelt gezählt. Nicht beendete
Spieltage bringen nichts – die erst nach den Spielen exportieren.
"""
import os, sys
import daten, seiten
from parser import lies_pdf, seite_von


def main(pdfs):
    welche = {p: seite_von(p) for p in pdfs}
    for seite in seiten.ALLE:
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


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
