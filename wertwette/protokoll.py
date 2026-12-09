#!/usr/bin/env python3
"""Protokoll von "Wertwette": jeder Tipp, spaeter mit Ergebnis (Buch: Prompts 71-100).

    FOOTYSTATS_KEY="$APIKEY" python3 wertwette/protokoll.py           # offene Zeilen abrechnen, dann Bilanz
    python3 wertwette/protokoll.py --stand                            # nur Bilanz, ohne Abruf
    python3 wertwette/protokoll.py --stand --bank 1000                # dazu die Einheit in Euro (2 % der Bank)

Eingetragen wird ueber analyse.py --eintragen. Arten: "Wette" (Variante hat die Rueckrechnung bestanden),
"Plus" (in beiden Zeitraeumen im Plus, genug Wetten, nicht gesichert), "Plus dünn" (im Plus auf zu wenigen
Wetten). Jede Zeile zaehlt 1 Einheit zur Quote vom Tag der Analyse - das Protokoll zeigt, ob das Plus haelt.
"""
import csv, os, sys
from datetime import datetime
from zoneinfo import ZoneInfo

import daten, modell

HIER = os.path.dirname(os.path.abspath(__file__))
DATEI = os.path.join(HIER, 'protokoll.csv')
SPALTEN = ['eingetragen', 'anstoss', 'liga', 'saison_id', 'spiel_id', 'heim', 'gast', 'art', 'strategie', 'markt',
           'quote', 'modell', 'markt_wk', 'stand', 'ergebnis', 'gewinn']
ANTEIL_BANK = 0.02     # 1 Einheit = 2 % der Bank (Buch, Prompt 99: 2-5 %; hier das untere Ende)


def lesen():
    if not os.path.exists(DATEI):
        return []
    with open(DATEI, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def schreiben(zeilen):
    with open(DATEI + '.tmp', 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=SPALTEN)
        w.writeheader()
        w.writerows(zeilen)
    os.replace(DATEI + '.tmp', DATEI)


def eintragen(neu):
    """Haengt Zeilen an; (Spiel, Markt) gibt es nur einmal - eine Wette zaehlt eine Einheit, egal wie viele
    Regeln sie tragen. Liefert die Zahl der neuen Zeilen."""
    alt = lesen()
    da = {(z['spiel_id'], z['markt']) for z in alt}
    jetzt = datetime.now(ZoneInfo('Europe/Berlin')).strftime('%Y-%m-%d %H:%M')
    n = 0
    for p in neu:
        k = (str(p['spiel_id']), p['markt'])
        if k in da:
            continue
        da.add(k)
        alt.append({'eingetragen': jetzt, 'anstoss': p['anstoss'], 'liga': p['liga'], 'saison_id': p['saison_id'],
                    'spiel_id': p['spiel_id'], 'heim': p['heim'], 'gast': p['gast'], 'art': p['art'],
                    'strategie': p['strategie'], 'markt': p['markt'], 'quote': f"{p['quote']:.2f}",
                    'modell': f"{p['modell']:.4f}", 'markt_wk': '' if p['markt_wk'] is None else f"{p['markt_wk']:.4f}",
                    'stand': 'offen', 'ergebnis': '', 'gewinn': ''})
        n += 1
    if n:
        schreiben(alt)
    return n


def abrechnen_zeile(z, m):
    """Traegt das Ergebnis eines Spiels in eine Protokollzeile ein. Liefert True, wenn sich etwas aendert."""
    if m is None:
        return False
    if m['status'] in ('canceled', 'cancelled'):
        z.update(stand='ausgefallen', ergebnis='', gewinn='0.00')
        return True
    t = modell.getroffen(m, z['markt'])
    if t is None:
        return False
    hz = '' if m.get('ht_goals_team_a') is None else f" ({m['ht_goals_team_a']}:{m['ht_goals_team_b']})"
    z.update(stand='gewonnen' if t else 'verloren', ergebnis=f"{m['homeGoalCount']}:{m['awayGoalCount']}{hz}",
             gewinn=f"{(float(z['quote']) - 1) if t else -1.0:.2f}")
    return True


def abrechnen():
    zeilen = lesen()
    offen = [z for z in zeilen if z['stand'] == 'offen']
    n = 0
    for sid in sorted({z['saison_id'] for z in offen}):
        spiele = {str(m['id']): m for m in daten.saison(int(sid), frisch=True)}
        for z in offen:
            if z['saison_id'] == sid and abrechnen_zeile(z, spiele.get(z['spiel_id'])):
                n += 1
    if n:
        schreiben(zeilen)
    return n, len(offen) - n


def kennzahlen(zeilen):
    """Bilanz abgerechneter Zeilen (gewonnen/verloren), in der Reihenfolge des Anstosses."""
    z = sorted((x for x in zeilen if x['stand'] in ('gewonnen', 'verloren')), key=lambda x: (x['anstoss'], x['spiel_id']))
    if not z:
        return None
    gew = [float(x['gewinn']) for x in z]
    lauf = spitze = tief = 0.0
    serie = laengste = 0
    for g in gew:
        lauf += g
        spitze = max(spitze, lauf)
        tief = max(tief, spitze - lauf)
        serie = serie + 1 if g < 0 else 0
        laengste = max(laengste, serie)
    n = len(z)
    return {'n': n, 'treffer': sum(1 for g in gew if g > 0) / n, 'noetig': sum(1 / float(x['quote']) for x in z) / n,
            'einheiten': sum(gew), 'ertrag': sum(gew) / n, 'rueckgang': tief, 'serie': laengste}


def bilanz_text(zeilen, bank=None):
    p = lambda x: f"{100 * x:.1f} %".replace('.', ',')
    aus = [f"Protokoll: {len(zeilen)} Zeilen, davon {sum(1 for z in zeilen if z['stand'] == 'offen')} offen.\n",
           "| | Zeilen | Treffer | nötig | Einheiten | Ertrag | größter Rückgang | längste Verlustserie |\n|---|---|---|---|---|---|---|---|"]
    gruppen = [('Wette (bestanden)', lambda z: z['art'] == 'Wette'), ('Plus (nicht gesichert)', lambda z: z['art'] == 'Plus'),
               ('Plus dünn (zu wenige Wetten)', lambda z: z['art'] == 'Plus dünn'), ('**alles zusammen**', lambda z: True)]
    gruppen += [(f"– {s}", lambda z, s=s: z['strategie'] == s) for s in sorted({z['strategie'] for z in zeilen})]
    for name, test in gruppen:
        k = kennzahlen([z for z in zeilen if test(z)])
        aus.append(f"| {name} | 0 | – | – | – | – | – | – |" if not k else
                   f"| {name} | {k['n']} | {p(k['treffer'])} | {p(k['noetig'])} | {k['einheiten']:+.2f} | "
                   f"{100 * k['ertrag']:+.1f} % | {k['rueckgang']:.2f} | {k['serie']} |".replace('.', ','))
    if bank:
        aus.append(f"\nBank {bank:.2f} → 1 Einheit = {bank * ANTEIL_BANK:.2f} (2 % der Bank).")
    return "\n".join(aus)


def main():
    arg = sys.argv[1:]
    if '--stand' not in arg:
        n, rest = abrechnen()
        print(f"Abgerechnet: {n} Zeilen, noch offen: {rest}.\n")
    bank = float(arg[arg.index('--bank') + 1]) if '--bank' in arg else None
    print(bilanz_text(lesen(), bank))


if __name__ == '__main__':
    main()
