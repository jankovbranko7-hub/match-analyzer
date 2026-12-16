#!/usr/bin/env python3
"""Listet je Spiel die Zahlen einer Spielbild-Analyse, die im Topf des Spiels nicht vorkommen.

    python3 spielbild/zahlencheck.py ausgabe/2026-12-19/Spiel-8572550.md ausgabe/2026-12-19

Die Analyse hat je Spiel eine Ueberschrift mit "(Spiel FOOTYSTATS-ID)"; der Topf liegt im Ordner als
<ID>_....md (dazu die .json). Ein Treffer heisst nur: Die Zahl steht irgendwo im Topf - ob in der richtigen Zeile und
Spalte, prueft die Gegenpruefung im Chat. Nicht gefundene Zahlen sind entweder Fehler oder eigene Rechnungen;
Rechnungen muessen in der Analyse "berechnet" heissen (solche Zeilen werden uebersprungen).
"""
import glob, os, re, sys

ZAHL = re.compile(r'(?<![\w.,])-?\d+(?:[.,]\d+)?(?![\w]|[.,]\d)')
OHNE = re.compile(r'(Over|Under|O|U)\s*\d[.,]5|\b\d{1,2}\.\d{1,2}\.(\d{2,4})?|\b\d{1,2}:\d{2}\s*(UTC|Uhr)|'
                  r'(Batch|Nr\.|Spieltag|Frage|Rang)\s*\d+(?![.,]\d)|\bSpiel\s+\d{5,}|https?://\S+', re.I)


def zahlen(text):
    aus = set()
    for z in ZAHL.findall(OHNE.sub(' ', text)):
        aus.add(str(float(z.replace(',', '.'))).rstrip('0').rstrip('.'))
    return aus


def main(analyse, ordner):
    text = open(analyse, encoding='utf-8').read()
    teile = re.split(r'(?m)^(#{1,3} .*\(Spiel (\d+)\).*)$', text)
    if len(teile) < 4:
        sys.exit("Keine Überschrift mit „(Spiel FOOTYSTATS-ID)“ gefunden.")
    for i in range(1, len(teile), 3):
        kopf, mid, inhalt = teile[i], teile[i + 1], teile[i + 2]
        topf = glob.glob(os.path.join(ordner, f'{mid}_*.md'))
        print(f"\n{kopf.lstrip('# ')}")
        if not topf:
            print("  Topf fehlt im Ordner.")
            continue
        vorhanden = zahlen(open(topf[0], encoding='utf-8').read())
        if os.path.exists(topf[0][:-3] + '.json'):  # Werte, die die .md nicht zeigt (z. B. Spieler ab Rang 17)
            vorhanden |= zahlen(open(topf[0][:-3] + '.json', encoding='utf-8').read())
        fehlend = []
        for nr, zeile in enumerate(inhalt.split('\n'), 1):
            if zeile.lstrip('#* ').startswith('Prüfvermerk'):
                break  # der Vermerk nennt Zählwerte der Prüfung, keine Werte aus dem Topf
            if 'berechnet' in zeile.lower():
                continue
            nicht = sorted(zahlen(zeile) - vorhanden, key=float)
            if nicht:
                fehlend.append((nr, nicht, zeile.strip()[:140]))
        if not fehlend:
            print("  Alle Zahlen kommen im Topf vor.")
        for nr, nicht, zeile in fehlend:
            print(f"  Zeile {nr}: nicht im Topf: {', '.join(n.replace('.', ',') for n in nicht)}  ·  „{zeile}“")


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
