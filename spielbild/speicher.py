#!/usr/bin/env python3
"""Tipp-Speicher des Systems "Spielbild": Jeder Chat legt hier seinen Tipp ab - eine Datei je Spiel
im Ordner spielbild/tipps/ (Abschnitt "Tipp-Speicher" in SPIELBILD.md).

    python3 spielbild/speicher.py neu ausgabe/2026-12-19/8572550_Heim-Gast.json --tipp "Over 2.5" \\
            --preis gedeckt --pruefung "bestätigt · gerecht: ja" [--warnung "Grund des ⚠️"] \\
            [--bild "Bild in einem Satz, tragende Zahlen, wichtigstes Dagegen"] \\
            [--meldung "Team | Spieler | Erwartung | Status" ...] [--lehre "..."] [--ersetzen]
    python3 spielbild/speicher.py liste [--offen] [--von 2026-12-19] [--bis 2026-12-21]
    python3 spielbild/speicher.py ergebnis 8572550 --ergebnis "2:1 · xG 1,8 : 1,2 · SoT 5 : 4" \\
            --richtig ja --einordnung "Bild traf zu" [--text "Auswertung in ein paar Sätzen"]

Die sechs Tipps: Heimsieg, Auswärtssieg, Over 2.5, Under 2.5, BTTS Ja, BTTS Nein. Erlaubt sind auch
"Sieg Heim", "Sieg auswärts", "over 2,5", "BTTS yes", "BTTS no" - gespeichert wird immer der eine Name.

"neu" liest Spiel, Liga, Anpfiff, Quote des Tipps und das Spiel bei API-Football aus dem Topf (.json),
damit nichts abgetippt wird. Eine Datei je Spiel: Zwei Chats schreiben nie in dieselbe Datei. Besteht die
Datei schon, wird nichts ueberschrieben - ausser mit --ersetzen (nur der eigene Tipp, vor dem Anpfiff).
"liste --offen" zeigt die Tipps ohne Auswertung und die fertigen Aufrufe fuer ergebnis.py und newscheck.py.
"""
import glob, json, os, re, sys, time, unicodedata
from datetime import datetime, timezone

HIER = os.path.dirname(os.path.abspath(__file__))
ORDNER = os.path.join(HIER, 'tipps')
TIPPS = ['Heimsieg', 'Auswärtssieg', 'Over 2.5', 'Under 2.5', 'BTTS Ja', 'BTTS Nein']
QUOTENFELD = {'Heimsieg': 'odds_ft_1', 'Auswärtssieg': 'odds_ft_2', 'Over 2.5': 'odds_ft_over25',
              'Under 2.5': 'odds_ft_under25', 'BTTS Ja': 'odds_btts_yes', 'BTTS Nein': 'odds_btts_no'}
ANDERE_NAMEN = {'sieg heim': 'Heimsieg', 'heim': 'Heimsieg', '1': 'Heimsieg', 'sieg auswärts': 'Auswärtssieg',
                'sieg auswaerts': 'Auswärtssieg', 'auswärts': 'Auswärtssieg', 'auswaerts': 'Auswärtssieg',
                '2': 'Auswärtssieg', 'auswaertssieg': 'Auswärtssieg', 'over': 'Over 2.5', 'under': 'Under 2.5',
                'btts yes': 'BTTS Ja', 'btts no': 'BTTS Nein', 'btts': 'BTTS Ja'}
PREIS = ['nicht gedeckt', 'nicht lesbar', 'gedeckt', 'knapp']
FELDER = ['Spiel', 'FootyStats-ID', 'Datum', 'Anpfiff (UTC)', 'Anpfiff (unix)', 'Liga', 'Tipp', 'Quote', 'Nötig',
          'Preis', '⚠️', 'Prüfung', 'API-Football', 'Gespeichert', 'Ergebnis', 'Tipp richtig', 'Einordnung']


def wettart(text):
    """'under 2,5' -> 'Under 2.5', 'Sieg Heim' -> 'Heimsieg'. Nur die sechs Wettarten."""
    norm = ' '.join(text.strip().lower().replace(',', '.').split())
    for name in TIPPS:
        if norm.startswith(name.lower()):
            return name
    if norm in ANDERE_NAMEN:
        return ANDERE_NAMEN[norm]
    sys.exit(f"Unbekannter Tipp „{text}“ – erlaubt: {', '.join(TIPPS)}")


def komma(v):
    return str(v).replace('.', ',')


def zahl(text):
    m = re.match(r'\s*(\d+(?:[.,]\d+)?)', str(text or ''))
    return float(m.group(1).replace(',', '.')) if m else None


def kurz(text):
    s = unicodedata.normalize('NFKD', str(text).lower().replace('ß', 'ss')).encode('ascii', 'ignore').decode()
    return '-'.join(w.capitalize() for w in re.sub(r'[^a-z0-9]+', ' ', s).split())


def zelle(text):
    return ' '.join(str(text if text not in (None, '') else '–').replace('|', '/').split())


def pfad_zu(mid):
    treffer = sorted(glob.glob(os.path.join(ORDNER, f'*_{mid}_*.md')))
    return treffer[0] if treffer else None


def lies(pfad):
    """Datei -> (Felder, Abschnitte). Felder aus der Tabelle oben, Abschnitte nach '## '."""
    felder, teile, name = {}, {}, None
    for zeile in open(pfad, encoding='utf-8').read().split('\n'):
        if zeile.startswith('## '):
            name = zeile[3:].strip()
            teile[name] = []
        elif name is not None:
            teile[name].append(zeile)
        elif zeile.startswith('|'):
            z = [c.strip() for c in zeile.strip().strip('|').split('|')]
            if len(z) == 2 and z[0] in FELDER:
                felder[z[0]] = z[1]
    return felder, {k: '\n'.join(v).strip() for k, v in teile.items()}


def schreibe(pfad, felder, teile):
    z = [f"# {felder['Spiel']} (Spiel {felder['FootyStats-ID']})", '', '| Feld | Wert |', '|---|---|']
    z += [f"| {k} | {zelle(felder.get(k))} |" for k in FELDER]
    for name in ('Bild und tragende Zahlen', 'Meldungen', 'Lehre auf Probe', 'Auswertung'):
        z += ['', f'## {name}', '', teile.get(name) or '–']
    os.makedirs(ORDNER, exist_ok=True)
    with open(pfad, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(z) + '\n')


def alle():
    aus = []
    for p in sorted(glob.glob(os.path.join(ORDNER, '*_*_*.md'))):
        felder, teile = lies(p)
        if felder.get('FootyStats-ID') and felder.get('Tipp'):
            aus.append((p, felder, teile))
    return aus


def ausgewertet(von=None, bis=None):
    """Die ausgewerteten Tipps in der Form, die bilanz.py zaehlt."""
    aus = []
    for p, f, _ in alle():
        ausgang = f.get('Tipp richtig', '').replace('*', '').strip().lower()
        if ausgang not in ('richtig', 'falsch') or (von and f['Datum'] < von) or (bis and f['Datum'] > bis):
            continue
        aus.append({'datum': f['Datum'], 'batch': 'Speicher', 'nr': None, 'teams': [t.strip() for t in f['Spiel'].split(' – ')],
                    'id': int(f['FootyStats-ID']), 'wettart': wettart(f['Tipp']), 'quote': zahl(f.get('Quote')),
                    'richtig': ausgang == 'richtig', 'frei': f.get('⚠️', '–') in ('–', '-', ''),
                    'liga': f.get('Liga') if f.get('Liga') not in (None, '–') else None,
                    'preis': next((x for x in PREIS if x in f.get('Preis', '').lower()), None)})
    return aus


def wert(args, name, mehrfach=False):
    aus = [args[i + 1] for i, a in enumerate(args[:-1]) if a == name]
    return aus if mehrfach else (aus[-1] if aus else None)


def neu(args):
    if not args or not os.path.exists(args[0]):
        sys.exit("Erst der Topf: python3 spielbild/speicher.py neu ausgabe/DATUM/ID_Heim-Gast.json --tipp …")
    d = json.load(open(args[0], encoding='utf-8'))
    k = d['footystats']['kopf']
    if not wert(args, '--tipp') or not wert(args, '--pruefung'):
        sys.exit("--tipp und --pruefung gehören zu jedem Eintrag (der Tipp wird erst nach der Gegenprüfung gespeichert).")
    art = wettart(wert(args, '--tipp'))
    tipp = art + (f" {k['home_name']}" if art == 'Heimsieg' else f" {k['away_name']}" if art == 'Auswärtssieg' else '')
    quote = zahl(wert(args, '--quote')) or (d['footystats'].get('markt') or {}).get(QUOTENFELD[art])
    preis = wert(args, '--preis')
    if preis and preis.lower() not in PREIS:
        sys.exit(f"--preis: eines von {', '.join(PREIS)}")
    datum = datetime.fromtimestamp(k['date_unix'], timezone.utc)
    alt = pfad_zu(k['id'])
    if alt and '--ersetzen' not in args:
        sys.exit(f"Zu Spiel {k['id']} steht schon ein Tipp im Speicher: {os.path.relpath(alt)}\n"
                 "Nichts überschrieben. Nur den eigenen Tipp vor dem Anpfiff ersetzen: --ersetzen")
    if alt:
        os.remove(alt)
    felder = {'Spiel': f"{k['home_name']} – {k['away_name']}", 'FootyStats-ID': k['id'], 'Datum': datum.strftime('%Y-%m-%d'),
              'Anpfiff (UTC)': datum.strftime('%d.%m.%Y %H:%M'), 'Anpfiff (unix)': k['date_unix'], 'Liga': d['footystats'].get('liga'),
              'Tipp': tipp, 'Quote': komma(quote) if quote else 'fehlt',
              'Nötig': f"{round(100 / quote)} % (berechnet: 100 / Quote)" if quote else 'fehlt',
              'Preis': (preis.lower() if preis else 'fehlt') + ' – nur Anzeige', '⚠️': wert(args, '--warnung') or '–',
              'Prüfung': wert(args, '--pruefung'), 'API-Football': (d.get('api_football') or {}).get('spiel_id') or 'fehlt',
              'Gespeichert': datetime.now(timezone.utc).strftime('%d.%m.%Y %H:%M') + ' UTC',
              'Ergebnis': 'offen', 'Tipp richtig': 'offen', 'Einordnung': 'offen'}
    meldungen = wert(args, '--meldung', mehrfach=True)
    for m in meldungen:
        if len(m.split('|')) != 4:
            sys.exit(f"„{m}“: erwartet \"Team | Spieler | Erwartung | Status\".")
    teile = {'Bild und tragende Zahlen': wert(args, '--bild'),
             'Meldungen': '\n'.join('- ' + ' | '.join(x.strip() for x in m.split('|')) for m in meldungen),
             'Lehre auf Probe': wert(args, '--lehre')}
    pfad = os.path.join(ORDNER, f"{felder['Datum']}_{k['id']}_{kurz(k['home_name'])}-{kurz(k['away_name'])}.md")
    schreibe(pfad, felder, teile)
    print(f"Gespeichert: {os.path.relpath(pfad)}\n  {felder['Spiel']} · {tipp} · Quote {felder['Quote']} · ⚠️ {felder['⚠️']}")
    if k['date_unix'] < time.time():
        print("  Hinweis: Der Anpfiff liegt schon zurück.")


def liste(args):
    von, bis, offen = wert(args, '--von'), wert(args, '--bis'), '--offen' in args
    zeilen = []
    for p, f, teile in alle():
        if (von and f['Datum'] < von) or (bis and f['Datum'] > bis) or (offen and f.get('Tipp richtig') != 'offen'):
            continue
        zeilen.append((f, teile))
    if not zeilen:
        print("Keine offenen Tipps im Speicher." if offen else "Keine Tipps im Speicher (im Zeitraum).")
        return
    print("| Datum | Spiel (ID) | Liga | Tipp | Quote | ⚠️ | Ergebnis | Tipp richtig |\n|---|---|---|---|---|---|---|---|")
    for f, _ in zeilen:
        print(f"| {f['Datum']} | {f['Spiel']} ({f['FootyStats-ID']}) | {f.get('Liga', '–')} | {f['Tipp']} | {f.get('Quote', 'fehlt')} | "
              f"{f.get('⚠️', '–')} | {f.get('Ergebnis', 'offen')} | {f.get('Tipp richtig', 'offen')} |")
    if not offen:
        return
    jetzt = time.time()
    for f, teile in zeilen:
        anpfiff = int(f.get('Anpfiff (unix)') or 0)
        print(f"\n{f['Spiel']} ({f['FootyStats-ID']}) – Anpfiff {f.get('Anpfiff (UTC)')} UTC: "
              + ("noch nicht angepfiffen." if anpfiff > jetzt else "angepfiffen – auswerten, sobald das Spiel beendet ist:"))
        if anpfiff > jetzt:
            continue
        af = f.get('API-Football') if str(f.get('API-Football', '')).isdigit() else None
        art = wettart(f['Tipp'])
        q = f"@{f['Quote']}" if zahl(f.get('Quote')) else ''
        print(f"  FOOTYSTATS_KEY=\"$APIKEY\" python3 spielbild/ergebnis.py {f['FootyStats-ID']}{',af=' + af if af else ''}=\"{art}\"{q}")
        meld = [z[2:] for z in (teile.get('Meldungen') or '').split('\n') if z.startswith('- ') and z.count('|') == 3]
        if af:
            print(f"  python3 spielbild/newscheck.py --af {af} " + ' '.join(f'"{m}"' for m in meld))
        else:
            print("  newscheck.py: nicht möglich – Spiel bei API-Football fehlt.")


def ergebnis(args):
    if not args or not args[0].isdigit():
        sys.exit(__doc__)
    pfad = pfad_zu(args[0])
    if not pfad:
        sys.exit(f"Zu Spiel {args[0]} steht kein Tipp im Speicher.")
    richtig = (wert(args, '--richtig') or '').lower()
    if richtig not in ('ja', 'nein') or not wert(args, '--ergebnis') or not wert(args, '--einordnung'):
        sys.exit("--ergebnis, --richtig ja|nein und --einordnung gehören zu jeder Auswertung.")
    felder, teile = lies(pfad)
    felder.update({'Ergebnis': wert(args, '--ergebnis'), 'Tipp richtig': 'richtig' if richtig == 'ja' else '**falsch**',
                   'Einordnung': wert(args, '--einordnung')})
    if wert(args, '--text'):
        teile['Auswertung'] = (datetime.now(timezone.utc).strftime('Ausgewertet %d.%m.%Y %H:%M UTC. ') + wert(args, '--text'))
    for name in list(teile):
        if teile[name] == '–':
            teile[name] = None
    schreibe(pfad, felder, teile)
    print(f"Eingetragen: {os.path.relpath(pfad)} · {felder['Tipp']} · {felder['Ergebnis']} · {felder['Tipp richtig'].strip('*')}")


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] not in ('neu', 'liste', 'ergebnis'):
        sys.exit(__doc__)
    {'neu': neu, 'liste': liste, 'ergebnis': ergebnis}[a[0]](a[1:])
