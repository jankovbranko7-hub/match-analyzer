#!/usr/bin/env python3
"""Schluesselt die Bilanz des Tipp-Protokolls auf: gesamt, freigegeben und mit Warnzeichen, je Wettart, je Liga,
je Team und je Preis-Vermerk (Abschnitt "Auswerten und Lernen" in SPIELBILD.md).

    FOOTYSTATS_KEY="$APIKEY" python3 spielbild/bilanz.py                         (alle ausgewerteten Tipps)
    FOOTYSTATS_KEY="$APIKEY" python3 spielbild/bilanz.py --von 2026-12-08 --bis 2026-12-14
    python3 spielbild/bilanz.py --ohne-abruf        (Liga nur aus der Spalte "Liga"; fehlt sie, steht "fehlt")

Gelesen werden der Tipp-Speicher (spielbild/tipps/, seit 16.12.2026 - eine Datei je Spiel) und spielbild/protokoll.md
(Batch 1 bis 4) - nur Tipps dieses Systems, kein altes Spiel wird nachgerechnet. --nur-speicher zaehlt nur den Speicher. Die
Liga steht seit dem 09.12.2026 als Spalte im Protokoll; bei aelteren Zeilen holt das Skript sie ueber die
FootyStats-Kennung des Spiels. Bilanz = 1 Einheit je Tipp, richtig = Quote - 1, falsch = -1. Alles hier ist
Anzeige: Aus einer Zeile wird kein Tipp, kein Warnzeichen und keine Schwelle; wenige Tipps je Zeile sagen wenig.
"""
import os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
TIPPS = ['Heimsieg', 'Auswärtssieg', 'Over 2.5', 'Under 2.5', 'BTTS Ja', 'BTTS Nein']
PREIS = ['nicht gedeckt', 'nicht lesbar', 'gedeckt', 'knapp']


def zellen(zeile):
    return [c.strip() for c in zeile.strip().strip('|').split('|')]


def lies(pfad, von=None, bis=None):
    """Alle ausgewerteten Tipps: Zeilen der Tabellen mit den Spalten 'Tipp', 'Quote (nötig)' und 'Tipp richtig'."""
    tipps, datum, batch, kopf, warnungen = [], None, None, None, []
    for zeile in open(pfad, encoding='utf-8'):
        m = re.match(r'## (\d{4}-\d{2}-\d{2}) · (Batch \d+)', zeile)
        if m:
            datum, batch, kopf = m.group(1), m.group(2), None
            continue
        if zeile.startswith('#'):
            datum = batch = kopf = None
            continue
        if not zeile.startswith('|'):
            kopf = None if not zeile.strip() else kopf
            continue
        z = zellen(zeile)
        if 'Tipp richtig' in z and 'Quote (nötig)' in z:
            kopf = z
            continue
        if not kopf or set(''.join(z)) <= set('-: ') or not datum:
            continue
        if len(z) != len(kopf):
            warnungen.append(f"{datum} {batch}: Zeile mit {len(z)} statt {len(kopf)} Spalten übersprungen – „{zeile[:60]}…“")
            continue
        r = dict(zip(kopf, z))
        ausgang = r['Tipp richtig'].replace('*', '').strip().lower()
        if ausgang not in ('richtig', 'falsch') or (von and datum < von) or (bis and datum > bis):
            continue
        wettart = next((t for t in TIPPS if r['Tipp'].lower().replace(',', '.').startswith(t.lower())), None)
        q = re.match(r'\s*(\d+(?:[.,]\d+)?)', r['Quote (nötig)'])
        spiel = re.match(r'(.*?)\s*\((\d+)\)\s*$', r['Spiel (ID)'])
        if not wettart or not spiel:
            warnungen.append(f"{datum} {batch} Nr. {r.get('Nr.')}: Tipp oder Spiel nicht lesbar – übersprungen")
            continue
        quote = float(q.group(1).replace(',', '.')) if q else None
        warn = r['⚠️'].strip()
        tipps.append({'datum': datum, 'batch': batch, 'nr': r.get('Nr.'), 'teams': [t.strip() for t in spiel.group(1).split(' – ')],
                      'id': int(spiel.group(2)), 'wettart': wettart, 'quote': quote, 'richtig': ausgang == 'richtig',
                      'frei': warn in ('–', '-', ''), 'liga': r.get('Liga') or None,
                      'preis': next((p for p in PREIS if p in r['Quote (nötig)'].lower()), None)})
    return tipps, warnungen


def ligen_nachtragen(tipps):
    from topf import fs, saisons  # erst hier: ohne Abruf braucht das Skript keinen Schlüssel
    namen = saisons()
    for t in tipps:
        if not t['liga']:
            m = fs('match', match_id=t['id'])
            m = m[0] if isinstance(m, list) else m
            t['liga'] = namen.get(m.get('competition_id'), (None,))[0]


def zeile(label, teil):
    mit = [t for t in teil if t['quote']]
    summe = round(sum(t['quote'] - 1 if t['richtig'] else -1 for t in mit), 2)
    n, ok = len(teil), sum(t['richtig'] for t in teil)
    bilanz = (('+' if summe > 0 else '−' if summe < 0 else '') + f"{abs(summe):.2f}".replace('.', ',')) if mit else 'fehlt'
    noetig = f"{round(sum(100 / t['quote'] for t in mit) / len(mit))} %" if mit else 'fehlt'
    return f"| {label} | {n} | {ok} | {round(100 * ok / n)} % | {noetig} | {bilanz} |"


def tabelle(titel, gruppen):
    print(f"\n**{titel}**\n\n| | Tipps | richtig | Trefferquote | nötig im Mittel | Bilanz (Einheiten) |\n|---|---|---|---|---|---|")
    for label, teil in gruppen:
        if teil:
            print(zeile(label, teil))


if __name__ == '__main__':
    args = sys.argv[1:]
    if '-h' in args or '--help' in args:
        sys.exit(__doc__)
    von = args[args.index('--von') + 1] if '--von' in args else None
    bis = args[args.index('--bis') + 1] if '--bis' in args else None
    import speicher
    tipps, warnungen = ([], []) if '--nur-speicher' in args else lies(os.path.join(HIER, 'protokoll.md'), von, bis)
    tipps += speicher.ausgewertet(von, bis)
    if not tipps:
        sys.exit("Keine ausgewerteten Tipps im Zeitraum.")
    if '--ohne-abruf' not in args:
        ligen_nachtragen(tipps)
    print(f"Bilanz aus Tipp-Speicher und Protokoll – {len(tipps)} ausgewertete Tipps"
          + (f", {von or 'Anfang'} bis {bis or 'heute'}" if von or bis else '')
          + ". 1 Einheit je Tipp. Nur Anzeige – wenige Tipps je Zeile sagen wenig.")
    tabelle("Gesamt", [('alle Tipps', tipps), ('freigegeben (ohne ⚠️)', [t for t in tipps if t['frei']]),
                       ('mit ⚠️', [t for t in tipps if not t['frei']])])
    tabelle("Je Wettart", [(w, [t for t in tipps if t['wettart'] == w]) for w in TIPPS])
    ligen = sorted({t['liga'] or 'fehlt' for t in tipps})
    tabelle("Je Liga", [(l, [t for t in tipps if (t['liga'] or 'fehlt') == l]) for l in ligen])
    teams = sorted({n for t in tipps for n in t['teams']}, key=lambda n: (-sum(n in t['teams'] for t in tipps), n))
    mehrfach = [(n, [t for t in tipps if n in t['teams']]) for n in teams if sum(n in t['teams'] for t in tipps) > 1]
    if mehrfach:
        tabelle("Je Team (nur Teams mit mehr als einem Tipp)", mehrfach)
    else:
        print("\nJe Team: noch kein Team mit mehr als einem Tipp.")
    if any(t['preis'] for t in tipps):
        tabelle("Je Preis-Vermerk (seit 09.12.2026)", [(p, [t for t in tipps if t['preis'] == p]) for p in PREIS]
                + [('ohne Vermerk', [t for t in tipps if not t['preis']])])
    for w in warnungen:
        print(f"\nHinweis: {w}")
