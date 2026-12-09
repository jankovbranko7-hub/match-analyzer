#!/usr/bin/env python3
"""Gleicht nach dem Spiel die Meldungen ueber Ausfaelle und Rueckkehrer mit den tatsaechlichen Aufstellungen ab
(Abschnitt "Auswerten und Lernen" in SPIELBILD.md). Gehoert zu jeder Auswertung.

    python3 spielbild/newscheck.py ausgabe/2026-12-08                 (alle Spiele im Ordner)
    python3 spielbild/newscheck.py ausgabe/2026-12-08 8566306 8566305 (nur diese FootyStats-IDs)
    python3 spielbild/newscheck.py --af 1563313 "Sheffield United | Tanganga | fehlt | bestätigt"
                                                  (ohne Ordner: Spiel bei API-Football und Meldungen aus dem Protokoll)

Im Ordner liest das Skript je Spiel den Topf (<ID>_....json: Spiel bei API-Football) und die News-Datei
(news_<ID>.md: Tabelle mit den Spalten "Team", "Spieler / Thema", "Status" und "Erwartung"). Erwartung ist
eines von: fehlt · spielt · Bank · offen. Je Spieler steht, was im Spiel war: Startelf, eingewechselt, Bank
ohne Einsatz, nicht im Spieltagskader - und ob die Erwartung zutraf. Dazu die Ausfall-Liste von API-Football.
Das Skript ordnet nichts ein: Ob eine falsche Meldung das Bild getragen hat, entscheidet die Auswertung.
"""
import glob, json, os, re, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from topf import af, aehnlich, Quelle  # noqa: E402

ERWARTUNGEN = ('fehlt', 'spielt', 'bank', 'offen')


def teile(name):
    s = unicodedata.normalize('NFKD', str(name or '').lower().replace('ß', 'ss').replace('ø', 'o').replace('ł', 'l'))
    w = re.sub(r'[^a-z0-9]+', ' ', s.encode('ascii', 'ignore').decode()).split()
    return [x for x in w if len(x) > 1], [x[0] for x in w if len(x) == 1]


def passt(gesucht, spielername):
    """Alle Namensteile der Meldung stehen im Namen des Spielers; genannte Anfangsbuchstaben widersprechen nicht."""
    gw, gi = teile(gesucht)
    sw, si = teile(spielername)
    if not gw or not set(gw) <= set(sw):
        return False
    rest = [x[0] for x in sw if x not in gw] + si
    return not gi or not rest or bool(set(gi) & set(rest))


def spieltag(fid):
    """Je Team: Name, Startelf, Bank, Minuten je Spieler-ID, Saisonkader."""
    aufst = af('fixtures/lineups', fixture=fid)['response']
    minuten = {}
    for t in af('fixtures/players', fixture=fid)['response']:
        for p in t['players']:
            minuten[p['player']['id']] = (p['statistics'][0]['games'].get('minutes') or 0)
    aus = []
    for t in aufst:
        kader = []
        try:
            for k in af('players/squads', team=t['team']['id'])['response']:
                kader += [{'id': p['id'], 'name': p['name']} for p in k['players']]
        except Quelle:
            pass
        aus.append({'id': t['team']['id'], 'name': t['team']['name'],
                    'elf': [{'id': p['player']['id'], 'name': p['player']['name']} for p in t.get('startXI') or []],
                    'bank': [{'id': p['player']['id'], 'name': p['player']['name']} for p in t.get('substitutes') or []],
                    'kader': kader, 'minuten': minuten})
    return aus


def im_spiel(name, teams):
    """(Lage, Text) - Lage: elf, eingewechselt, bank, nicht_im_kader, unbekannt, mehrdeutig."""
    treffer = []
    for t in teams:
        for art, liste in (('elf', t['elf']), ('bank', t['bank'])):
            for p in liste:
                if passt(name, p['name']):
                    m = t['minuten'].get(p['id'], 0)
                    if art == 'elf':
                        treffer.append(('elf', f"Startelf, {m} Min ({t['name']}: {p['name']})"))
                    elif m:
                        treffer.append(('eingewechselt', f"eingewechselt, {m} Min ({t['name']}: {p['name']})"))
                    else:
                        treffer.append(('bank', f"Bank ohne Einsatz ({t['name']}: {p['name']})"))
    if len(treffer) == 1:
        return treffer[0]
    if len(treffer) > 1:
        return 'mehrdeutig', "mehrere Spieler passen – von Hand prüfen: " + '; '.join(x[1] for x in treffer)
    im_kader = [f"{t['name']}: {p['name']}" for t in teams for p in t['kader'] if passt(name, p['name'])]
    if len(im_kader) == 1:
        return 'nicht_im_kader', f"nicht im Spieltagskader ({im_kader[0]})"
    if im_kader:
        return 'mehrdeutig', "mehrere Spieler im Kader passen – von Hand prüfen: " + '; '.join(im_kader)
    return 'unbekannt', "Name weder im Spieltagskader noch im Kader gefunden – von Hand prüfen"


def urteil(erwartung, lage):
    if erwartung not in ('fehlt', 'spielt', 'bank') or lage in ('unbekannt', 'mehrdeutig'):
        return None
    tafel = {'fehlt': {'nicht_im_kader': 'trifft zu', 'bank': 'teils', 'eingewechselt': 'TRIFFT NICHT ZU', 'elf': 'TRIFFT NICHT ZU'},
             'spielt': {'elf': 'trifft zu', 'eingewechselt': 'teils', 'bank': 'teils', 'nicht_im_kader': 'TRIFFT NICHT ZU'},
             'bank': {'bank': 'trifft zu', 'eingewechselt': 'trifft zu', 'elf': 'TRIFFT NICHT ZU', 'nicht_im_kader': 'TRIFFT NICHT ZU'}}
    return tafel[erwartung][lage]


def meldungen_aus_datei(pfad):
    """Zeilen der News-Liste: (Team, Spieler/Thema, Erwartung, Status)."""
    aus, spalten = [], None
    for zeile in open(pfad, encoding='utf-8'):
        if not zeile.lstrip().startswith('|'):
            spalten = None if aus or spalten else spalten
            continue
        zellen = [z.strip() for z in zeile.strip().strip('|').split('|')]
        klein = [z.lower() for z in zellen]
        if spalten is None:
            if any(z.startswith('spieler') for z in klein) and 'status' in klein:
                spalten = {'team': klein.index('team') if 'team' in klein else None,
                           'spieler': next(i for i, z in enumerate(klein) if z.startswith('spieler')),
                           'status': klein.index('status'),
                           'erwartung': klein.index('erwartung') if 'erwartung' in klein else None}
            continue
        if set(''.join(zellen)) <= set('-: ') or len(zellen) <= spalten['status']:
            continue
        erw = zellen[spalten['erwartung']].lower() if spalten['erwartung'] is not None and len(zellen) > spalten['erwartung'] else ''
        aus.append((zellen[spalten['team']] if spalten['team'] is not None else '', zellen[spalten['spieler']],
                    next((e for e in ERWARTUNGEN if erw.startswith(e)), ''), zellen[spalten['status']]))
    return aus


def namen(zelle):
    """'R. Donovan, T. Chong' -> zwei Namen; Themen ohne Spieler fallen spaeter als 'unbekannt' heraus."""
    return [n.strip() for n in re.split(r',|;|/| und | oder ', re.sub(r'\(.*?\)', '', zelle)) if n.strip()]


def abgleich(fid, meldungen, titel):
    print(f"\n{titel} · API-Football-Spiel {fid}")
    try:
        teams = spieltag(fid)
    except Quelle as e:
        print(f"  API-Football nicht erreichbar ({e}) – kein Abgleich.")
        return []
    if not teams or not any(t['elf'] for t in teams):
        print("  Keine Aufstellung bei API-Football – kein Abgleich.")
        return []
    zaehler = []
    print("  Meldungen der News-Liste:" if meldungen else "  Keine Meldungen mitgegeben.")
    for team, zelle, erwartung, status in meldungen:
        eigene = [t for t in teams if aehnlich(team, t['name']) >= 0.6] or teams
        for name in namen(zelle):
            lage, text = im_spiel(name, eigene)
            if lage == 'unbekannt' and not erwartung:
                continue  # Thema ohne Spieler (Aufstellung, Belastung ...)
            u = urteil(erwartung, lage)
            print(f"    {team or '–'} · {name} · Status {status or 'fehlt'} · Erwartung {erwartung or 'nicht angegeben'} → {text}"
                  + (f" → {u}" if u else ''))
            if u:
                zaehler.append((status.lower(), u))
    try:
        verletzte = af('injuries', fixture=fid)['response']
    except Quelle:
        verletzte = []
    if verletzte:
        print("  Ausfall-Liste von API-Football:")
        for x in verletzte:
            eigene = [t for t in teams if t['id'] == x['team']['id']] or teams
            lage, text = im_spiel(x['player']['name'], eigene)
            art = x['player'].get('type') or 'fehlt'
            u = urteil('fehlt', lage) if art == 'Missing Fixture' else None
            print(f"    {x['team']['name']} · {x['player']['name']} · {art} → {text}" + (f" → {u}" if u else ''))
            if u:
                zaehler.append(('api-football „missing fixture“', u))
    return zaehler


def summe(zaehler):
    if not zaehler:
        return
    print("\nZusammen (nur Meldungen mit Erwartung und eindeutigem Spieler):")
    for status in sorted({s for s, _ in zaehler}):
        teil = [u for s, u in zaehler if s == status]
        print(f"  {status}: {len(teil)} · trifft zu {teil.count('trifft zu')} · teils {teil.count('teils')} · "
              f"trifft nicht zu {teil.count('TRIFFT NICHT ZU')}")
    print("Jede Meldung „TRIFFT NICHT ZU“, auf der Bild oder Tipp standen, wird in der Auswertung als News-Fehler erforscht.")


def main(args):
    zaehler = []
    if args[0] == '--af':
        if len(args) < 2 or not args[1].isdigit():
            sys.exit(__doc__)
        meld = []
        for m in args[2:]:
            z = [x.strip() for x in m.split('|')]
            if len(z) != 4:
                sys.exit(f"„{m}“: erwartet \"Team | Spieler | Erwartung | Status\".")
            meld.append((z[0], z[1], next((e for e in ERWARTUNGEN if z[2].lower().startswith(e)), ''), z[3]))
        zaehler += abgleich(int(args[1]), meld, "Abgleich von Hand")
    else:
        ordner, ids = args[0], args[1:]
        toepfe = sorted(glob.glob(os.path.join(ordner, '*_*.json')))
        if ids:
            toepfe = [p for i in ids for p in toepfe if os.path.basename(p).startswith(i + '_')]
        if not toepfe:
            sys.exit("Kein Topf im Ordner. Ohne Ordner: --af SPIEL \"Team | Spieler | Erwartung | Status\" …")
        for p in toepfe:
            d = json.load(open(p, encoding='utf-8'))
            mid = os.path.basename(p).split('_')[0]
            k = d['footystats']['kopf']
            titel = f"Spiel {mid} – {k['home_name']} – {k['away_name']}"
            fid = (d.get('api_football') or {}).get('spiel_id')
            if not fid:
                print(f"\n{titel}\n  API-Football nicht zugeordnet – kein Abgleich (Spiel von Hand mit --af angeben).")
                continue
            news = os.path.join(ordner, f'news_{mid}.md')
            meld = meldungen_aus_datei(news) if os.path.exists(news) else []
            if not os.path.exists(news):
                print(f"\n{titel}\n  news_{mid}.md fehlt – nur die Ausfall-Liste von API-Football wird abgeglichen.", end='')
            zaehler += abgleich(fid, meld, titel)
    summe(zaehler)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
