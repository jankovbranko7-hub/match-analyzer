#!/usr/bin/env python3
"""Handpruefung "Key attacking players are available" (Buch S. 21) mit Daten von API-Football.

    python3 btts/ausfaelle.py BERICHT [ID ...]      BERICHT = Dateiname in ausgabe/btts ohne .json

Ohne IDs: alle Tipps des Berichts. Je Spiel: Zuordnung zu API-Football (gleiche Anstosszeit, Namen),
gemeldete Ausfaelle, dazu je Team die besten Torschuetzen und Vorbereiter der Liga-Saison. Fehlt der beste
Torschuetze oder der beste Vorbereiter ("Missing Fixture"), nennt das Buch das eine rote Flagge: kein Tipp.
Fehlende Stammverteidiger / Stammtorwart werden nur genannt (Buch S. 12: spricht fuer BTTS).
API-Football braucht hier keinen Schluessel (verbundener Dienst). Die Liste der Ausfaelle ist nicht
vollstaendig - was dort nicht steht, ist nicht bestaetigt gesund.
"""
import difflib, json, os, re, sys, unicodedata, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone

import daten, regeln

AF = "https://v3.football.api-sports.io/"
MUELL = {'fc', 'cf', 'sc', 'sv', 'ac', 'as', 'afc', 'cd', 'ud', 'fk', 'sk', 'bk', 'if', 'club', 'de', 'the', 'vfb',
         'vfl', 'tsg', 'fsv', 'bsc', 'ss', 'us', 'ca', 'cp', 'nk', 'ks', '1'}


def af(pfad, **params):
    kopf = {'User-Agent': 'Mozilla/5.0'}
    if os.environ.get('API_FOOTBALL_KEY'):
        kopf['x-apisports-key'] = os.environ['API_FOOTBALL_KEY']
    try:
        with urllib.request.urlopen(urllib.request.Request(AF + pfad + "?" + urllib.parse.urlencode(params),
                                                           headers=kopf), timeout=60) as r:
            d = json.loads(r.read())
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ConnectionError) as e:
        raise RuntimeError(f"API-Football nicht erreichbar ({getattr(e, 'code', type(e).__name__)})")
    if d.get('errors'):
        raise RuntimeError(f"API-Football meldet: {json.dumps(d['errors'], ensure_ascii=False)[:120]}")
    return d


def norm(name):
    s = unicodedata.normalize('NFKD', str(name or '').lower().replace('ı', 'i').replace('ø', 'o').replace('ł', 'l')
                              .replace('ß', 'ss')).encode('ascii', 'ignore').decode()
    w = [x for x in re.sub(r'[^a-z0-9]+', ' ', s).split() if x not in MUELL]
    return ' '.join(w) or s


def aehnlich(a, b):
    a, b = norm(a), norm(b)
    if a in b or b in a:
        return 1.0
    return difflib.SequenceMatcher(None, a, b).ratio()


def zuordnen(s):
    tag = datetime.fromtimestamp(s['ts'], timezone.utc).strftime('%Y-%m-%d')
    gleich = [x for x in af('fixtures', date=tag)['response'] if x['fixture']['timestamp'] == s['ts']]
    bewertet = sorted(((min(aehnlich(s['heim'], x['teams']['home']['name']),
                            aehnlich(s['gast'], x['teams']['away']['name'])), x) for x in gleich), key=lambda t: -t[0])
    if not bewertet or bewertet[0][0] < 0.6 or (len(bewertet) > 1 and bewertet[1][0] >= bewertet[0][0] - 0.1):
        return None
    return bewertet[0][1]


def kader(team, saison, liga):
    aus, seite = {}, 1
    while seite <= 5:
        d = af('players', team=team, season=saison, league=liga, page=seite)
        for p in d['response']:
            e = aus.setdefault(p['player']['id'], {'id': p['player']['id'], 'name': p['player']['name'], 'pos': None,
                                                   'minuten': 0, 'tore': 0, 'vorlagen': 0})
            for st in p['statistics']:
                if st['team']['id'] != team:
                    continue
                e['pos'] = e['pos'] or st['games'].get('position')
                e['minuten'] += st['games'].get('minutes') or 0
                e['tore'] += st['goals'].get('total') or 0
                e['vorlagen'] += st['goals'].get('assists') or 0
        if seite >= (d.get('paging') or {}).get('total', 1):
            break
        seite += 1
    return list(aus.values())


def team_text(name, spieler, ausfaelle):
    """Liefert (zeilen, schluessel_fehlt, schluessel_fraglich)."""
    art = {a['id']: a for a in ausfaelle}

    def stand(p):
        a = art.get(p['id'])
        if not a:
            return 'nicht als Ausfall gemeldet'
        return ('FEHLT' if a['art'] == 'Missing Fixture' else 'fraglich') + f" ({a['grund']})"
    tore = sorted((p for p in spieler if p['tore'] > 0), key=lambda p: (-p['tore'], -p['minuten']))
    vorl = sorted((p for p in spieler if p['vorlagen'] > 0), key=lambda p: (-p['vorlagen'], -p['minuten']))
    schluessel = {p['id']: p for p in tore if p['tore'] == tore[0]['tore']} if tore else {}
    schluessel.update({p['id']: p for p in vorl if p['vorlagen'] == vorl[0]['vorlagen']} if vorl else {})
    z = [f"**{name}**"]
    if not spieler:
        z.append("- Kader von API-Football fehlt – Angreifer von Hand prüfen")
    z += [f"- Torschütze: {p['name']} ({p['tore']} Tore) – {stand(p)}" for p in tore[:3]]
    z += [f"- Vorbereiter: {p['name']} ({p['vorlagen']} Vorlagen) – {stand(p)}" for p in vorl[:3]]
    stamm = sorted((p for p in spieler if p['pos'] == 'Defender'), key=lambda p: -p['minuten'])[:4] + \
        sorted((p for p in spieler if p['pos'] == 'Goalkeeper'), key=lambda p: -p['minuten'])[:1]
    for p in stamm:
        a = art.get(p['id'])
        if a:
            fehlt_sicher = a['art'] == 'Missing Fixture'
            z.append(f"- Abwehr: {p['name']} ({'Torwart' if p['pos'] == 'Goalkeeper' else 'Verteidiger'}, "
                     f"{p['minuten']} Minuten) {'FEHLT' if fehlt_sicher else 'fraglich'} ({a['grund']})"
                     + (" – spricht laut Buch für BTTS (S. 12)" if fehlt_sicher else ''))
    sonst = [a for a in ausfaelle if a['id'] not in {p['id'] for p in tore[:3] + vorl[:3] + stamm}]
    if sonst:
        z.append("- weitere gemeldete Ausfälle: " + ', '.join(
            f"{a['name']} ({'fehlt' if a['art'] == 'Missing Fixture' else 'fraglich'})" for a in sonst))
    fehlt = [p['name'] for p in schluessel.values() if art.get(p['id'], {}).get('art') == 'Missing Fixture']
    fraglich = [p['name'] for p in schluessel.values() if p['id'] in art and p['name'] not in fehlt]
    return z, fehlt, fraglich


def main(args):
    if not args:
        sys.exit(__doc__)
    datei = os.path.join(daten.AUSGABE, args[0] + '.json')
    if not os.path.exists(datei):
        sys.exit(f"ausgabe/btts/{args[0]}.json fehlt – erst „btts.py tag …“ laufen lassen.")
    with open(datei, encoding='utf-8') as f:
        spiele = json.load(f)
    ids = {int(a) for a in args[1:]}
    wahl = [s for s in spiele if (s['id'] in ids if ids else s['stufe'] in (regeln.TIPP, regeln.TIPP_WARN, regeln.QUOTE_FEHLT))]
    out = [f"# Ausfälle zu den Tipps – {args[0]}", '',
           f"Quelle: API-Football, gelesen {datetime.now(daten.BERLIN):%d.%m.%Y %H:%M}. Nicht vollständig: wer hier nicht "
           "steht, ist nicht bestätigt gesund.", '']
    for s in wahl:
        out += [f"## {s['heim']} – {s['gast']} ({s['liga']}, {daten.zeit(s['ts'])}, ID {s['id']})", '']
        try:
            fx = zuordnen(s)
            if not fx:
                out += ["Nicht zugeordnet: bei API-Football kein eindeutiges Spiel zur selben Anstoßzeit – Ausfälle von Hand prüfen.", '']
                continue
            out += [f"API-Football: {fx['teams']['home']['name']} – {fx['teams']['away']['name']} "
                    f"({fx['league']['name']}, Spiel {fx['fixture']['id']})", '']
            verletzt = af('injuries', fixture=fx['fixture']['id'])['response']
            urteil = []
            for seite, name in (('home', s['heim']), ('away', s['gast'])):
                tid = fx['teams'][seite]['id']
                aus = [{'id': x['player']['id'], 'name': x['player']['name'], 'art': x['player'].get('type'),
                        'grund': x['player'].get('reason')} for x in verletzt if x['team']['id'] == tid]
                z, fehlt, fraglich = team_text(name, kader(tid, fx['league']['season'], fx['league']['id']), aus)
                out += z + ['']
                urteil += [f"🚩 {name}: {n} fehlt – bester Torschütze/Vorbereiter. Buch: rote Flagge, kein Tipp (S. 21)."
                           for n in fehlt]
                urteil += [f"❔ {name}: {n} ist fraglich – vor der Abgabe klären." for n in fraglich]
            if not verletzt:
                urteil = ["Ergebnis: NICHT GEKLÄRT – API-Football meldet zu diesem Spiel keinen einzigen Ausfall; das heißt "
                          "meist nur, dass noch keine Daten da sind. Angreifer von Hand prüfen."]
            out += (urteil or ["Ergebnis: Kein bester Torschütze oder Vorbereiter als Ausfall gemeldet."]) + ['']
        except RuntimeError as e:
            out += [f"{e} – Ausfälle von Hand prüfen.", '']
    text = '\n'.join(out)
    with open(os.path.join(daten.AUSGABE, args[0] + '_ausfaelle.md'), 'w', encoding='utf-8') as f:
        f.write(text)
    print(text)
    print(f"Datei: ausgabe/btts/{args[0]}_ausfaelle.md")


if __name__ == '__main__':
    main(sys.argv[1:])
