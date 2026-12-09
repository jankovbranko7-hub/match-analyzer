#!/usr/bin/env python3
"""Probelauf an bereits gespielten Spielen: Was haette die Matrix vor dem Anpfiff gebaut, und was kam heraus?

    python3 matrix/rueckblick.py 39 2026 --spiele 20 --buchmacher Bet365 --legs 5 --sr 80 --props 1-2 --quote 2.5-4.0

39 = Liga-Nummer bei API-Football (steht in `matrix.py spiele`-Zeilen nicht; siehe MATRIX.md), 2026 = Saison.
Je Spiel wird der Topf so gebaut, als waere es der Tag vor dem Anpfiff: nur Spiele davor, keine Aufstellung,
keine Ausfall-Liste (beides stand damals noch nicht fest). Die Quoten sind die letzten, die die API noch fuehrt -
fuer aeltere Spiele fehlen sie; dann wird das Spiel uebersprungen.

Das ist eine Funktionsprobe, kein Beweis: wenige Spiele, Richtwert-Quoten statt echter Bet-Builder-Quoten.
"""
import argparse, os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import daten, matrix, quellen, regeln  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument('liga', type=int); p.add_argument('saison', type=int); p.add_argument('--spiele', type=int, default=10)
    p.add_argument('--buchmacher', default='Bet365'); p.add_argument('--legs', type=int, default=5)
    p.add_argument('--sr', type=int, default=80); p.add_argument('--props', default='1-2'); p.add_argument('--quote', default='2.5-4.0')
    a = p.parse_args()
    konf, einst = matrix.konfig_aus(a), matrix.einstellungen()
    plan = [f for f in quellen.af('fixtures', ttl=1800, league=a.liga, season=a.saison) if f['fixture']['status']['short'] in daten.BEENDET]
    plan = sorted(plan, key=lambda f: -f['fixture']['timestamp'])[:a.spiele]
    zettel = gewonnen = legs_n = legs_t = ohne_quote = unvollstaendig = 0
    bilanz, nach_sr = 0.0, {}
    for f in reversed(plan):
        fid = f['fixture']['id']
        name = f"{f['teams']['home']['name']} – {f['teams']['away']['name']}"
        topf = daten.baue_topf(fid, konf['buchmacher'])
        topf.update(stand=topf['spiel']['anstoss'] - 86400, aufstellung=None, ausfaelle=None)
        if not topf['quoten']['ziel'] and not topf['quoten']['andere']:
            ohne_quote += 1
            print(f"{name}: keine Quoten mehr in der API – übersprungen")
            continue
        kand, L = regeln.kandidaten(topf, konf, einst)
        z = regeln.baue_zettel(topf, kand, konf, einst)
        if z['probleme']:
            unvollstaendig += 1
            print(f"{name}: kein vollständiger Zettel ({z['probleme'][0]})")
            continue
        sp = daten.details([fid])[fid]
        sp['fs'] = None
        erg = [matrix.leg_ergebnis(matrix.schlank(l), sp, sp['heim'])[0] for l in z['legs']]
        zettel += 1
        ok = 'verfehlt' not in erg
        gewonnen += ok
        bilanz += (z['quote'] - 1) if ok else -1
        for l, e in zip(z['legs'], erg):
            if e in ('getroffen', 'verfehlt'):
                legs_n += 1
                legs_t += e == 'getroffen'
                s = nach_sr.setdefault(l['sr'], [0, 0])
                s[0] += e == 'getroffen'
                s[1] += 1
        print(f"{name}: Richtwert {z['quote']:.2f}, Confidence {regeln.confidence(z, L, topf, einst)[0]} → {'GEWONNEN' if ok else 'verloren'} "
              f"({sum(1 for e in erg if e == 'getroffen')}/{len(erg)} Legs; verfehlt: {', '.join(l['text'] for l, e in zip(z['legs'], erg) if e == 'verfehlt') or '–'})")
    print(f"\n{len(plan)} Spiele · {zettel} vollständige Zettel · {unvollstaendig} ohne vollständigen Zettel · {ohne_quote} ohne Quoten")
    if zettel:
        print(f"Zettel gewonnen: {gewonnen} von {zettel} ({gewonnen * 100 // zettel} %) · Bilanz nach Richtwert-Quote: {bilanz:+.2f} Einheiten")
        print(f"Einzelne Legs getroffen: {legs_t} von {legs_n} ({legs_t * 100 // max(legs_n, 1)} %)")
        for sr in sorted(nach_sr, reverse=True):
            print(f"  Legs mit {sr} % im Protokoll: {nach_sr[sr][0]} von {nach_sr[sr][1]} getroffen")
    print(f"[Abrufe: API-Football {quellen.ZAEHLER['af']}, FootyStats {quellen.ZAEHLER['fs']}]")


if __name__ == '__main__':
    try:
        main()
    except quellen.Quelle as e:
        sys.exit(f"Abbruch: {e}")
