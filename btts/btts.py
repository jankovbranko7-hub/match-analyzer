#!/usr/bin/env python3
"""BTTS-Check - das Programm zu btts/BTTS.md.

    FOOTYSTATS_KEY="$APIKEY" python3 btts/btts.py tag 2026-12-12                 alle Ligaspiele des Tages pruefen
    FOOTYSTATS_KEY="$APIKEY" python3 btts/btts.py tag 2026-12-12 --bis 2026-12-14 bundesliga   Zeitraum, Filter (Liga/Team)
    FOOTYSTATS_KEY="$APIKEY" python3 btts/btts.py tag 2026-12-12 --quote 8572260=1.75      eigene Quote statt FootyStats
    FOOTYSTATS_KEY="$APIKEY" python3 btts/btts.py eintragen 2026-12-12 8572260 "8572261:Stammtorwart fehlt"
    FOOTYSTATS_KEY="$APIKEY" python3 btts/btts.py auswerten [--von 2026-12-01] [--bis 2026-12-31]

"tag" schreibt ausgabe/btts/DATUM.md (zum Lesen) und .json (dieselben Werte). "eintragen" uebernimmt Tipps
in btts/protokoll.csv, "auswerten" traegt Ergebnisse nach und rechnet Trefferquote, Gewinn/Verlust und ROI.
Das Programm entscheidet nur, was sich aus Zahlen pruefen laesst; die Handpruefung (Ausfaelle, Spielweise)
steht in jedem Tipp als offene Liste.
"""
import csv, json, os, sys, time
from datetime import datetime

import daten, regeln

PROTOKOLL = os.path.join(daten.HIER, 'protokoll.csv')
SPALTEN = ['datum', 'anpfiff', 'liga', 'spiel', 'match_id', 'saison_id', 'stufe', 'quote', 'einsatz', 'ergebnis',
           'treffer', 'gv', 'notiz']
HANDPRUEFUNG = [
    'Wichtigste Angreifer beider Teams dabei? Fehlt der Toptorschütze oder der wichtigste Vorbereiter: kein Tipp (S. 21).',
    'Stellt sich ein Team absehbar nur hinten rein (Außenseiter mit wenig Ballbesitz, defensive Aufstellung)? Dann kein Tipp (S. 21).',
    'Entscheidungsspiel, in dem beide vorsichtig spielen (Abstiegsendspiel, Relegation)? Dann vorsichtig (S. 5).',
    'Fehlen Stammverteidiger oder der Stammtorwart, spricht das für BTTS (S. 12) – nur notieren.',
]


def optionen(args):
    frei, opt = [], {'quote': {}}
    i = 0
    while i < len(args):
        a = args[i]
        if a in ('--bis', '--von'):
            opt[a[2:]] = args[i + 1]
            i += 1
        elif a == '--quote':
            mid, q = args[i + 1].split('=')
            opt['quote'][int(mid)] = float(q.replace(',', '.'))
            if opt['quote'][int(mid)] <= 1:
                sys.exit(f"Quote {q} für {mid} ist keine gültige Quote (muss über 1 liegen).")
            i += 1
        else:
            frei.append(a)
        i += 1
    return frei, opt


def pruefe_zeitraum(von_tag, bis_tag, filt, quoten):
    von, bis = daten.tag_grenzen(von_tag)[0], daten.tag_grenzen(bis_tag)[1]
    aus, ligen_mit = [], 0
    for liga in daten.ligen():
        spiele, verl, laufend, sid, ko = daten.liga_laden(liga, von, bis)
        if not spiele:
            continue
        ligen_mit += 1
        for s in sorted(spiele, key=lambda x: (x['date_unix'], x['id'])):
            if s.get('status') in ('canceled', 'cancelled', 'suspended', 'postponed'):
                continue
            text = f"{liga['name']} {s['home_name']} {s['away_name']}".lower()
            if filt and not all(f.lower() in text for f in filt):
                continue
            erg = daten.pruefe_spiel(s, verl, quoten.get(s['id']), mit_h2h=True, ko=s.get('roundID') in ko)
            b, n = daten.liga_rate(laufend, s['date_unix'])
            fertig = s.get('status') == 'complete'
            aus.append({'id': s['id'], 'saison_id': sid, 'liga': liga['name'], 'heim': s['home_name'],
                        'gast': s['away_name'], 'ts': s['date_unix'], 'status': s.get('status'),
                        'ergebnis': f"{s['homeGoalCount']}:{s['awayGoalCount']}" if fertig else None,
                        'btts': (s['homeGoalCount'] > 0 and s['awayGoalCount'] > 0) if fertig else None,
                        'liga_btts': [b, n], **erg})
    aus.sort(key=lambda x: (regeln.STUFEN.index(x['stufe']), x['ts'], x['id']))
    return aus, ligen_mit


def noetig(q):
    return f"{100 / q:.1f} %" if q else 'fehlt'


def bericht(spiele, ligen_mit, von_tag, bis_tag):
    z = [f"# BTTS-Check – {von_tag}" + (f" bis {bis_tag}" if bis_tag != von_tag else ''), '',
         f"Geprüft: {len(spiele)} Ligaspiele aus {ligen_mit} Ligen · Stand {datetime.now(daten.BERLIN):%d.%m.%Y %H:%M} "
         f"· Regeln: `btts/BTTS.md`", '']
    vorn = [s for s in spiele if s['stufe'] != regeln.KEIN]
    zaehl = {st: sum(s['stufe'] == st for s in spiele) for st in regeln.STUFEN}
    z += ['## Übersicht', '', ' · '.join(f"{regeln.STUFE_TEXT[st]}: {zaehl[st]}" for st in regeln.STUFEN), '']
    if vorn:
        z += ['| Nr. | Spiel | Liga | Anpfiff | Stufe | Quote (nötig) | Warnzeichen | Ergebnis |', '|---|---|---|---|---|---|---|---|']
        for i, s in enumerate(vorn, 1):
            erg = f"{s['ergebnis']} {'✓' if s['btts'] else '✗'}" if s['ergebnis'] else ''
            q = f"{s['quote']:.2f} ({noetig(s['quote'])})" if s['quote'] else 'fehlt'
            z.append(f"| {i} | {s['heim']} – {s['gast']} | {s['liga']} | {daten.zeit(s['ts'])} | "
                     f"{regeln.STUFE_TEXT[s['stufe']]} | {q} | {len(s['warn']) or '–'} | {erg} |")
        z.append('')
    else:
        z += ['Kein Spiel erfüllt die Pflichtkriterien. Das Buch: keine Wette erzwingen (S. 30).', '']
    for i, s in enumerate(vorn, 1):
        if s['stufe'] == regeln.LIVE:
            continue
        z += [f"## {i} · {regeln.STUFE_TEXT[s['stufe']]} · {s['heim']} – {s['gast']}", '',
              f"{s['liga']} · {daten.zeit(s['ts'])} · FootyStats-ID {s['id']}"
              + (f" · Ergebnis {s['ergebnis']} (BTTS {'ja' if s['btts'] else 'nein'})" if s['ergebnis'] else ''), '']
        if s['quote']:
            z += [f"**Quote BTTS Ja {s['quote']:.2f}** ({s['quote_quelle']}) · nötige Trefferquote {noetig(s['quote'])} "
                  f"· Einsatz 1 Einheit", '']
        z += [f"| Pflicht | Soll | {s['heim']} | {s['gast']} | erfüllt | Buch |", '|---|---|---|---|---|---|']
        for p in s['pflicht']:
            ok = '✓' if p['ok'] else ('nicht prüfbar' if p['ok'] is None else '✗')
            z.append(f"| {p['text']} | {p['soll']} | {p['heim']} | {p['gast']} | {ok} | {p['seite']} |")
        z.append('')
        for g in s['gruende']:
            z.append(f"- {g}")
        if s['warn']:
            z += ['', '**Warnzeichen:**'] + [f"- ⚠️ {w}" for w in s['warn']]
        else:
            z += ['', '**Warnzeichen:** keine']
        if s['plus']:
            z += ['', '**Pluspunkte:**'] + [f"- {p}" for p in s['plus']]
        ho, go = s['heim_ort'], s['gast_ort']

        def xg(t):
            return 'fehlt' if t['xg'] is None or t['xga'] is None else f"{t['xg']:.2f} dafür / {t['xga']:.2f} dagegen"
        b, n = s['liga_btts']
        h2h = s.get('h2h')
        z += ['', '**Zur Einordnung (ändert die Stufe nicht):**',
              f"- {s['heim']} zu Hause (letzte {ho['n']}): BTTS {regeln.pz(ho['btts'], ho['n'])}, kassiert "
              f"{regeln.pro_spiel(ho['gegentore'], ho['n'])}, zu null {regeln.pz(ho['zu_null'], ho['n'])}",
              f"- {s['gast']} auswärts (letzte {go['n']}): BTTS {regeln.pz(go['btts'], go['n'])}, trifft in "
              f"{regeln.pz(go['getroffen'], go['n'])}, erzielt {regeln.pro_spiel(go['tore'], go['n'])}",
              f"- xG pro Spiel (letzte 10): {s['heim']} {xg(s['heim_werte'])} · {s['gast']} {xg(s['gast_werte'])}",
              f"- Over 2.5 in den letzten 10: {s['heim']} {regeln.pz(s['heim_werte']['over25'], s['heim_werte']['n'])} · "
              f"{s['gast']} {regeln.pz(s['gast_werte']['over25'], s['gast_werte']['n'])} · Kombi BTTS & Over 2.5 "
              f"nach S. 24: {'ja' if s['kombi'] else 'nein'}",
              f"- Direkter Vergleich: " + (f"BTTS in {h2h['btts']} der letzten {h2h['n']} Duelle" if h2h else 'fehlt'),
              f"- Liga diese Saison: BTTS in {regeln.pz(b, n)} der Spiele", '']
        if s['stufe'] in (regeln.TIPP, regeln.TIPP_WARN, regeln.QUOTE_FEHLT):
            z += ['**Handprüfung vor der Abgabe (aus heutigen Quellen, nie aus dem Gedächtnis):**']
            z += [f"- [ ] {h}" for h in HANDPRUEFUNG] + ['']
    live = [s for s in spiele if s['stufe'] == regeln.LIVE]
    if live:
        z += ['## Nur live beobachten', '',
              f"Statistik passt, Quote vor dem Spiel unter {regeln.QUOTE_VON:.2f}. Kein Tipp vor dem Spiel; live nur nach "
              f"der Live-Karte in `btts/BTTS.md` und erst ab Quote {regeln.LIVE_AB_QUOTE:.2f}.", '',
              '| Spiel | Liga | Anpfiff | Quote | Warnzeichen | Ergebnis |', '|---|---|---|---|---|---|']
        for s in live:
            erg = f"{s['ergebnis']} {'✓' if s['btts'] else '✗'}" if s['ergebnis'] else ''
            z.append(f"| {s['heim']} – {s['gast']} | {s['liga']} | {daten.zeit(s['ts'])} | {s['quote']:.2f} | "
                     f"{'; '.join(s['warn']) or '–'} | {erg} |")
        z.append('')
    rest = [s for s in spiele if s['stufe'] == regeln.KEIN]
    if rest:
        z += ['## Kein Tipp', '', '| Spiel | Liga | Anpfiff | Quote | Grund | Ergebnis |', '|---|---|---|---|---|---|']
        for s in rest:
            erg = f"{s['ergebnis']} {'✓' if s['btts'] else '✗'}" if s['ergebnis'] else ''
            z.append(f"| {s['heim']} – {s['gast']} | {s['liga']} | {daten.zeit(s['ts'])} | "
                     f"{s['quote'] and format(s['quote'], '.2f') or 'fehlt'} | {'; '.join(s['gruende'])} | {erg} |")
        z.append('')
    return '\n'.join(z)


def tag(args):
    frei, opt = optionen(args)
    if not frei:
        sys.exit("Aufruf: btts.py tag JJJJ-MM-TT [--bis JJJJ-MM-TT] [Filter ...] [--quote ID=1.80]")
    von_tag, filt = frei[0], frei[1:]
    bis_tag = opt.get('bis', von_tag)
    spiele, ligen_mit = pruefe_zeitraum(von_tag, bis_tag, filt, opt['quote'])
    os.makedirs(daten.AUSGABE, exist_ok=True)
    name = von_tag + (f"_bis_{bis_tag}" if bis_tag != von_tag else '') + ('_' + '-'.join(filt) if filt else '')
    name = ''.join(c if c.isalnum() or c in '-_' else '_' for c in name)
    with open(os.path.join(daten.AUSGABE, name + '.md'), 'w', encoding='utf-8') as f:
        f.write(bericht(spiele, ligen_mit, von_tag, bis_tag))
    with open(os.path.join(daten.AUSGABE, name + '.json'), 'w', encoding='utf-8') as f:
        json.dump(spiele, f, ensure_ascii=False, indent=1)
    zaehl = {st: sum(s['stufe'] == st for s in spiele) for st in regeln.STUFEN}
    print(f"{len(spiele)} Ligaspiele aus {ligen_mit} Ligen geprüft ({daten.abrufe} API-Abrufe).")
    print(' · '.join(f"{regeln.STUFE_TEXT[st]}: {zaehl[st]}" for st in regeln.STUFEN))
    for s in spiele:
        if s['stufe'] == regeln.KEIN:
            continue
        q = f"{s['quote']:.2f}" if s['quote'] else 'fehlt'
        erg = f" | {s['ergebnis']} {'✓' if s['btts'] else '✗'}" if s['ergebnis'] else ''
        print(f"  {s['id']} | {daten.zeit(s['ts'])} | {s['liga']} | {s['heim']} – {s['gast']} | "
              f"{regeln.STUFE_TEXT[s['stufe']]} | Quote {q} | Warnzeichen {len(s['warn'])}{erg}")
    print(f"Bericht: ausgabe/btts/{name}.md")


def protokoll_lesen():
    if not os.path.exists(PROTOKOLL):
        return []
    with open(PROTOKOLL, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter=';'))


def protokoll_schreiben(zeilen):
    with open(PROTOKOLL, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, SPALTEN, delimiter=';')
        w.writeheader()
        w.writerows(zeilen)


def eintragen(args):
    if len(args) < 2:
        sys.exit('Aufruf: btts.py eintragen BERICHT ID[:Notiz] ...   (BERICHT = Dateiname in ausgabe/btts ohne .json)')
    datei = os.path.join(daten.AUSGABE, args[0] + '.json')
    if not os.path.exists(datei):
        sys.exit(f"ausgabe/btts/{args[0]}.json fehlt – erst „btts.py tag …“ laufen lassen.")
    with open(datei, encoding='utf-8') as f:
        spiele = {s['id']: s for s in json.load(f)}
    zeilen = protokoll_lesen()
    schon = {z['match_id'] for z in zeilen}
    for a in args[1:]:
        mid, _, notiz = a.partition(':')
        s = spiele.get(int(mid))
        if not s:
            sys.exit(f"{mid} steht nicht in diesem Bericht.")
        if s['stufe'] not in (regeln.TIPP, regeln.TIPP_WARN):
            sys.exit(f"{mid} ({s['heim']} – {s['gast']}) ist kein Tipp, sondern „{regeln.STUFE_TEXT[s['stufe']]}“ – nicht eingetragen.")
        if s['status'] == 'complete' or s['ts'] <= time.time():
            sys.exit(f"{mid} ({s['heim']} – {s['gast']}) ist schon angepfiffen oder gespielt – nachträglich wird nichts eingetragen.")
        if str(s['id']) in schon:
            print(f"{mid} steht schon im Protokoll – übersprungen.")
            continue
        notiz = '; '.join(x for x in [notiz.strip(), f"{len(s['warn'])} Warnzeichen" if s['warn'] else ''] if x)
        zeilen.append({'datum': daten.zeit(s['ts'], '%Y-%m-%d'), 'anpfiff': daten.zeit(s['ts'], '%H:%M'),
                       'liga': s['liga'], 'spiel': f"{s['heim']} – {s['gast']}", 'match_id': s['id'],
                       'saison_id': s['saison_id'], 'stufe': s['stufe'], 'quote': f"{s['quote']:.2f}", 'einsatz': '1',
                       'ergebnis': '', 'treffer': '', 'gv': '', 'notiz': notiz.replace(';', ',')})
        print(f"eingetragen: {s['heim']} – {s['gast']} · BTTS Ja · Quote {s['quote']:.2f} · {s['stufe']}")
    protokoll_schreiben(zeilen)


def bilanz(zeilen):
    """Kennzahlen einer Liste ausgewerteter Zeilen."""
    n = len(zeilen)
    if not n:
        return None
    treffer = sum(z['treffer'] == 'ja' for z in zeilen)
    einsatz = sum(float(z['einsatz']) for z in zeilen)
    gv = sum(float(z['gv']) for z in zeilen)
    return {'n': n, 'treffer': treffer, 'quote_treffer': 100 * treffer / n,
            'quote_mittel': sum(float(z['quote']) for z in zeilen) / n,
            'noetig': 100 * sum(1 / float(z['quote']) for z in zeilen) / n, 'gv': gv, 'roi': 100 * gv / einsatz}


def bilanz_text(name, b):
    if not b:
        return f"{name}: keine ausgewerteten Tipps"
    return (f"{name}: {b['treffer']} von {b['n']} richtig = {b['quote_treffer']:.1f} % (nötig {b['noetig']:.1f} %) · "
            f"Ø-Quote {b['quote_mittel']:.2f} · {b['gv']:+.2f} Einheiten · ROI {b['roi']:+.1f} %")


def auswerten(args):
    _, opt = optionen(args)
    zeilen = protokoll_lesen()
    offen = [z for z in zeilen if not z['ergebnis']]
    neu = 0
    for sid in sorted({z['saison_id'] for z in offen}):
        spiele = {str(s['id']): s for s in daten.saison_spiele(int(sid), 0)}
        for z in offen:
            s = spiele.get(z['match_id'])
            if z['saison_id'] != sid or not s or s.get('status') != 'complete':
                continue
            h, a = s['homeGoalCount'], s['awayGoalCount']
            ja = h > 0 and a > 0
            z.update(ergebnis=f"{h}:{a}", treffer='ja' if ja else 'nein',
                     gv=f"{(float(z['quote']) - 1) * float(z['einsatz']) if ja else -float(z['einsatz']):.2f}")
            neu += 1
            print(f"{z['datum']} {z['spiel']}: {h}:{a} → BTTS {'ja ✓' if ja else 'nein ✗'} ({z['gv']} Einheiten)")
    if neu:
        protokoll_schreiben(zeilen)
    fertig = [z for z in zeilen if z['ergebnis'] and opt.get('von', '0') <= z['datum'] <= opt.get('bis', '9')]
    print(f"\n{neu} Ergebnis(se) neu eingetragen · {sum(not z['ergebnis'] for z in zeilen)} Tipp(s) noch offen\n")
    print(bilanz_text('Tipps ohne Warnzeichen', bilanz([z for z in fertig if z['stufe'] == regeln.TIPP])))
    print(bilanz_text('Tipps mit Warnzeichen', bilanz([z for z in fertig if z['stufe'] == regeln.TIPP_WARN])))
    print(bilanz_text('Alle Tipps', bilanz(fertig)))
    for liga in sorted({z['liga'] for z in fertig}):
        print('  ' + bilanz_text(liga, bilanz([z for z in fertig if z['liga'] == liga])))


def main(args):
    befehle = {'tag': tag, 'eintragen': eintragen, 'auswerten': auswerten}
    if not args or args[0] not in befehle:
        sys.exit(__doc__)
    befehle[args[0]](args[1:])


if __name__ == '__main__':
    main(sys.argv[1:])
