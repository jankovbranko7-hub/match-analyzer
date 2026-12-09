#!/usr/bin/env python3
"""Rueckpruefung des BTTS-Check an beendeten Spielen: Was haetten die Regeln getippt, und wie ging es aus?

    FOOTYSTATS_KEY="$APIKEY" python3 btts/rueckpruefung.py [--ab 2023] [Filter Liga ...]

Jedes beendete Ligaspiel mit Quote wird genauso bewertet wie im Tagesbetrieb (dieselbe Funktion, nur Spiele
VOR dem Anpfiff zaehlen). Die Schwellen bleiben die des Buchs - hier wird gemessen, nicht angepasst.
Ergebnis: ausgabe/btts/rueckpruefung.md und .json. Einsatz 1 Einheit je Tipp, Quote aus FootyStats.
"""
import json, math, os, sys

import daten, regeln


def kennzahlen(zeilen):
    n = len(zeilen)
    if not n:
        return None
    gv = [(z['quote'] - 1) if z['btts'] else -1.0 for z in zeilen]
    treffer = sum(z['btts'] for z in zeilen)
    mittel = sum(gv) / n
    streu = math.sqrt(sum((x - mittel) ** 2 for x in gv) / (n - 1)) if n > 1 else 0.0
    p = treffer / n
    # Wilson-Bereich (95 %) der Trefferquote
    zz = 1.96
    mitte = (p + zz * zz / (2 * n)) / (1 + zz * zz / n)
    halb = zz * math.sqrt(p * (1 - p) / n + zz * zz / (4 * n * n)) / (1 + zz * zz / n)
    return {'n': n, 'treffer': treffer, 'quote_treffer': 100 * p, 'von': 100 * (mitte - halb), 'bis': 100 * (mitte + halb),
            'quote_mittel': sum(z['quote'] for z in zeilen) / n,
            'noetig': 100 * sum(1 / z['quote'] for z in zeilen) / n,
            'gv': sum(gv), 'roi': 100 * mittel, 'roi_fehler': 100 * streu / math.sqrt(n)}


def zeile(name, k):
    if not k:
        return f"| {name} | 0 | – | – | – | – | – | – |"
    return (f"| {name} | {k['n']} | {k['quote_treffer']:.1f} % ({k['von']:.1f}–{k['bis']:.1f}) | {k['noetig']:.1f} % | "
            f"{k['quote_mittel']:.2f} | {k['gv']:+.1f} | {k['roi']:+.1f} % | ±{1.96 * k['roi_fehler']:.1f} |")


KOPF = ["| Gruppe | Spiele | Trefferquote (95-%-Bereich) | nötig | Ø-Quote | G/V Einheiten | ROI | ROI-Unsicherheit (95 %) |",
        "|---|---|---|---|---|---|---|---|"]


def main(args):
    ab, filt = 2023, []
    i = 0
    while i < len(args):
        if args[i] == '--ab':
            ab = int(args[i + 1])
            i += 1
        else:
            filt.append(args[i].lower())
        i += 1
    zeilen, ohne_quote, ligen_n, playoff = [], 0, 0, 0
    for liga in daten.ligen():
        if filt and not any(f in liga['name'].lower() for f in filt):
            continue
        s = liga['saisons']
        erste = next((j for j, (jahr, _) in enumerate(s) if jahr >= ab), None)
        if erste is None:
            continue
        ligen_n += 1
        lade = s[max(erste - 1, 0):]        # eine Saison davor nur zum Fuellen der Fenster
        je_saison = [(jahr, daten.saison_spiele(sid, daten.FRISCH_H if (jahr, sid) == s[-1] else daten.ALT_H))
                     for jahr, sid in lade]
        for nr, (jahr, sp) in enumerate(je_saison):
            if jahr < ab:
                continue
            # wie im Tagesbetrieb: Fenster nur aus dieser und der vorigen Saison, ohne Playoff-/K.-o.-Runden
            verl = daten.verlauf((je_saison[nr - 1][1] if nr else []) + sp)
            ko = daten.ko_runden(sp)
            for x in sp:
                if x.get('status') != 'complete' or not isinstance(x.get('homeGoalCount'), int):
                    continue
                if x.get('roundID') in ko:
                    playoff += 1
                    continue
                if daten.quote_btts(x) is None:
                    ohne_quote += 1
                    continue
                e = daten.pruefe_spiel(x, verl)
                stat_ok = all(p['ok'] is True for p in e['pflicht'][:3])
                zeilen.append({'id': x['id'], 'liga': liga['name'], 'jahr': jahr, 'ts': x['date_unix'],
                               'stufe': e['stufe'], 'quote': e['quote'], 'warn': len(e['warn']), 'stat_ok': stat_ok,
                               'kombi': e['kombi'], 'btts': x['homeGoalCount'] > 0 and x['awayGoalCount'] > 0,
                               'over25': x['homeGoalCount'] + x['awayGoalCount'] >= 3})
        print(f"{liga['name']}: {sum(z['liga'] == liga['name'] for z in zeilen)} Spiele", file=sys.stderr)
    if not zeilen:
        sys.exit("Keine Spiele gefunden.")
    im_fenster = [z for z in zeilen if regeln.QUOTE_VON <= z['quote'] <= regeln.QUOTE_BIS]
    tipp = [z for z in zeilen if z['stufe'] == regeln.TIPP]
    warn = [z for z in zeilen if z['stufe'] == regeln.TIPP_WARN]
    live = [z for z in zeilen if z['stufe'] == regeln.LIVE]
    out = [f"# Rückprüfung BTTS-Check – Saisons ab {ab}", '',
           f"{len(zeilen)} beendete Ligaspiele mit Quote aus {ligen_n} Ligen ({ohne_quote} ohne Quote und {playoff} Playoff-/K.-o.-Spiele ausgelassen). "
           f"Stand {daten.zeit(int(__import__('time').time()), '%d.%m.%Y %H:%M')}. Einsatz 1 Einheit je Spiel auf BTTS Ja, "
           "Quote aus FootyStats. „nötig“ = Trefferquote, ab der die Quote sich trägt.", '',
           '## Ergebnis', ''] + KOPF + [
        zeile('Alle Spiele (Vergleich)', kennzahlen(zeilen)),
        zeile(f'Alle Spiele mit Quote {regeln.QUOTE_VON:.2f}–{regeln.QUOTE_BIS:.2f} (Vergleich)', kennzahlen(im_fenster)),
        zeile('✅ Tipp (Pflicht erfüllt, kein Warnzeichen)', kennzahlen(tipp)),
        zeile('⚠️ Tipp mit Warnzeichen', kennzahlen(warn)),
        zeile('Tipps zusammen', kennzahlen(tipp + warn)),
        zeile(f'👀 Nur live (Statistik passt, Quote unter {regeln.QUOTE_VON:.2f}) – zur Quote vor dem Spiel', kennzahlen(live)),
        zeile('Statistik passt, jede Quote', kennzahlen([z for z in zeilen if z['stat_ok']])),
        zeile('Statistik passt nicht, Quote im Fenster', kennzahlen([z for z in im_fenster if not z['stat_ok']])),
        '', '## Tipps nach Zahl der Warnzeichen', ''] + KOPF
    for w, name in ((0, 'keins'), (1, 'eins'), (2, 'zwei'), (3, 'drei und mehr')):
        out.append(zeile(name, kennzahlen([z for z in tipp + warn if (z['warn'] == w if w < 3 else z['warn'] >= 3)])))
    out += ['', '## Tipps (mit und ohne Warnzeichen) nach Saison', ''] + KOPF
    for jahr in sorted({z['jahr'] for z in zeilen}):
        out.append(zeile(f"Saison ab {jahr}", kennzahlen([z for z in tipp + warn if z['jahr'] == jahr])))
    out += ['', '## Tipps (mit und ohne Warnzeichen) nach Liga', ''] + KOPF
    for liga in sorted({z['liga'] for z in zeilen}):
        out.append(zeile(liga, kennzahlen([z for z in tipp + warn if z['liga'] == liga])))
    kombi = [z for z in tipp + warn if z['kombi']]
    out += ['', '## Kombi-Merkmal (S. 24) unter den Tipps', '',
            f"{len(kombi)} Tipps tragen das Merkmal „BTTS & Over 2.5“. Davon BTTS: "
            f"{sum(z['btts'] for z in kombi)}, BTTS und Over 2.5 zugleich: {sum(z['btts'] and z['over25'] for z in kombi)}. "
            "Eine Quote für die Kombiwette liefert FootyStats nicht – kein ROI.", '']
    text = '\n'.join(out)
    os.makedirs(daten.AUSGABE, exist_ok=True)
    with open(os.path.join(daten.AUSGABE, 'rueckpruefung.md'), 'w', encoding='utf-8') as f:
        f.write(text)
    with open(os.path.join(daten.AUSGABE, 'rueckpruefung.json'), 'w', encoding='utf-8') as f:
        json.dump(zeilen, f)
    print(text)
    print(f"\n({daten.abrufe} API-Abrufe) Bericht: ausgabe/btts/rueckpruefung.md")


if __name__ == '__main__':
    main(sys.argv[1:])
