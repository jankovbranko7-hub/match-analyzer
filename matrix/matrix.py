#!/usr/bin/env python3
"""Bet Builder Matrix - Bedienung (Ablauf und Regeln: matrix/MATRIX.md).

    python3 matrix/matrix.py spiele 2026-12-13 arsenal            Spiele eines Tages suchen (Nummer = erste Spalte)
    python3 matrix/matrix.py zettel 1557507 --buchmacher Bet365 --legs 4 --sr 80 --props 1-2 --quote 3.0-4.0
    python3 matrix/matrix.py redo 1557507                         ganz neuer Zettel aus anderen Maerkten
    python3 matrix/matrix.py quote 1557507 2.45                   echte Gesamtquote aus der App melden
    python3 matrix/matrix.py aufstellung 1557507                  kurz vor dem Anpfiff: Zettel gegen die Aufstellung pruefen
    python3 matrix/matrix.py auswerten                            beendete Zettel des Protokolls auswerten
    python3 matrix/pruefung.py 1557507                            unabhaengige Gegenrechnung des letzten Zettels

Der FootyStats-Schluessel kommt aus der Umgebung (APIKEY) und wird nie ausgegeben.
Dateien je Spiel: ausgabe/matrix/<Nummer>/ (Topf, Zettel, Kandidaten, Zustand). Das Protokoll liegt in matrix/.
"""
import argparse, json, os, sys, time
from datetime import datetime
from zoneinfo import ZoneInfo

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import daten, quellen, regeln  # noqa: E402

AUSGABE = os.path.join(quellen.WURZEL, 'ausgabe', 'matrix')
PROTOKOLL = os.path.join(HIER, 'protokoll.json')
BERLIN = ZoneInfo('Europe/Berlin')
LEG_FELDER = ['id', 'gruppe', 'art', 'stat', 'richtung', 'linie', 'seite', 'typ', 'pid', 'name', 'text', 'sr', 'marge', 'beleg',
              'quote', 'quote_art', 'ist_prop']


def einstellungen():
    with open(os.path.join(HIER, 'einstellungen.json')) as f:
        return json.load(f)


def ordner(fid):
    p = os.path.join(AUSGABE, str(fid))
    os.makedirs(p, exist_ok=True)
    return p


def lade(fid, name, sonst=None):
    p = os.path.join(ordner(fid), name)
    if not os.path.exists(p):
        return sonst
    with open(p) as f:
        return json.load(f)


def speichere(fid, name, d):
    with open(os.path.join(ordner(fid), name), 'w') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def zeit(ts):
    return datetime.fromtimestamp(ts, BERLIN).strftime('%d.%m.%Y %H:%M')


def konfig_aus(a):
    if not 2 <= a.legs <= 6:
        sys.exit("Die Zahl der Legs muss zwischen 2 und 6 liegen (R1).")
    if a.props.lower() in ('alle', 'all'):
        pmin = pmax = a.legs
    else:
        teile = a.props.replace('–', '-').split('-')
        pmin, pmax = int(teile[0]), int(teile[-1])
    if not 0 <= pmin <= pmax <= a.legs:
        sys.exit("Spieler-Props: Minimum und Maximum müssen zwischen 0 und der Zahl der Legs liegen (R2).")
    q = a.quote.replace('–', '-').split('-')
    lo, hi = float(q[0]), float(q[-1])
    if not 1 < lo <= hi:
        sys.exit("Ziel-Quote als Spanne angeben, z. B. 3.0-4.0.")
    if not 1 <= a.sr <= 100:
        sys.exit("Mindest-Trefferquote in Prozent angeben, z. B. 80.")
    return {'buchmacher': a.buchmacher, 'legs': a.legs, 'min_sr': a.sr, 'props_min': pmin, 'props_max': pmax,
            'quote_min': lo, 'quote_max': hi}


def schlank(leg):
    return {k: leg.get(k) for k in LEG_FELDER if leg.get(k) is not None}


# ---------- Ausgabe ----------

def protokoll_zeile(teil, art):
    if art == 'spieler':
        werte = ' · '.join(f"{e['af']}{'(−' + str(e['abzug']) + ')' if e['abzug'] else ''}{'' if e['t'] else '✗'}" for e in teil['eintraege'])
    else:
        werte = ' · '.join((f"{e['af']}" if e['af'] == e['fs'] or e['fs'] is None else f"{e['af']}|{e['fs']}") + ('' if e['t'] else '✗')
                           for e in teil['eintraege'])
    return f"{teil['name']}: {teil['treffer']}/{teil['n']} – {werte}"


def zettel_text(topf, konf, z, L, conf, conf_zeilen, runde, einst):
    sp = topf['spiel']
    h, g = sp['heim']['name'], sp['gast']['name']
    legs = z['legs']
    q = topf['quoten']
    A = []
    A.append("## 📊 BET BUILDER MATRIX – FUSSBALL")
    A.append("")
    A.append(f"* **SPIEL:** {h} – {g} ({sp['liga']}, {sp['runde']}, Anpfiff {zeit(sp['anstoss'])} Uhr deutscher Zeit)")
    if topf['umfeld'] == 'Liga':
        A.append("* **UMFELD:** Liga-Modus – gerechnet wird nur mit Ligaspielen dieses Wettbewerbs")
    else:
        A.append("* **UMFELD:** Pokal-Isolation – gerechnet wird nur mit Spielen dieses Wettbewerbs und dem direkten Vergleich, keine Ligadaten")
    if q.get('buchmacher'):
        A.append(f"* **BUCHMACHER:** {q['buchmacher']} – Quoten aus der API (Stand {q.get('stand') or 'unbekannt'}); ob jede Linie im Bet Builder der App steht, zeigt nur die App")
    else:
        A.append(f"* **BUCHMACHER:** {konf['buchmacher']} – in der API nicht geführt (dort: {', '.join(q.get('verfuegbar') or []) or 'keiner'}); Quoten nur als Richtwert, Linien in der App prüfen")
    A.append(f"* **VORGABEN:** {konf['legs']} Legs | Spieler-Props {konf['props_min']}–{konf['props_max']} | Mindest-Trefferquote {konf['min_sr']} % (90 % für jede Over-1.5-Linie)")
    richt = f"Richtwert {z['quote']:.2f} (Produkt der Einzelquoten" + (f", {z['ohne_quote']} Leg(s) ohne Quote nicht eingerechnet" if z['ohne_quote'] else '') + ")"
    A.append(f"* **ZIEL-QUOTE:** {konf['quote_min']:.2f}–{konf['quote_max']:.2f} → {richt}")
    A.append(f"* **MATRIX CONFIDENCE RATING:** {conf} / 100 🎯")
    A.append("")
    A.append("---")
    A.append("")
    A.append(f"### 📋 DER {konf['buchmacher'].upper()}-ZETTEL ({len(legs)} LEGS)" + (f" – Runde {runde}" if runde > 1 else ''))
    A.append("")
    for n, l in enumerate(legs, 1):
        quote = f"Quote {l['quote']:.2f}" + (' (geschätzt)' if l['quote_art'] == 'geschätzt' else ' (anderer Buchmacher)' if l['quote_art'] == 'anderer Buchmacher' else '') if l.get('quote') else 'Quote: in der App ablesen'
        A.append(f"* 🔸 **Leg {n}:** {l['text']} — **[SR: {l['sr']} %]** · {quote} · Beleg {l['beleg']}")
    if not legs:
        A.append("* Kein Leg besteht alle Filter.")
    A.append("")
    for p in z['probleme']:
        A.append(f"* ⚠️ {p}")
    if len(legs) < konf['legs'] and z.get('sperren'):
        A.append("* Häufigste Sperrgründe: " + '; '.join(f"{g} ({n}×)" for g, n in z['sperren']))
    if z['ueber_spanne']:
        A.append(f"* ⚠️ Richtwert liegt über der Obergrenze {konf['quote_max']:.2f}.")
    A.append("")
    A.append("---")
    A.append("")
    A.append("### 🧠 BEGRÜNDUNG IN ZAHLEN")
    A.append("")
    A.append("* **CONFIDENCE – so entsteht die Zahl:** " + '; '.join(conf_zeilen) + ". Das Rating ist eine offene Rechnung über die Filter, keine Gewinnwahrscheinlichkeit.")
    # Struktur
    teile = []
    if L['p']:
        teile.append(f"Siegchancen laut {L['p_quelle']} (Marge herausgerechnet): {h} {L['p'][0] * 100:.0f} %, Remis {L['p'][1] * 100:.0f} %, {g} {L['p'][2] * 100:.0f} %")
    if L['besitz_erwartet'] is not None:
        teile.append(f"Ballbesitz letzte 10: {h} {L['besitz']['heim']:.0f} %, {g} {L['besitz']['gast']:.0f} % → erwartet {L['besitz_erwartet']:.0f} : {100 - L['besitz_erwartet']:.0f}")
    for stat in ('schuesse', 'aufs_tor', 'ecken'):
        w = []
        for seite in ('heim', 'gast'):
            fuer, gegen = [], []
            for i in topf['log'][seite][:10]:
                m = topf['spiele'][str(i)]
                a, b = regeln.wert_im_spiel(m, 'af', sp[seite]['id'], 'eigen', stat), regeln.wert_im_spiel(m, 'af', sp[seite]['id'], 'zugelassen', stat)
                if a is not None and b is not None:
                    fuer.append(a)
                    gegen.append(b)
            if fuer:
                w.append(f"{sp[seite]['name']} {sum(fuer) / len(fuer):.1f} für / {sum(gegen) / len(gegen):.1f} gegen")
        if w:
            teile.append(f"{regeln.TEAM_STATS[stat]} je Spiel (letzte 10): " + ', '.join(w))
    if L['favorit']:
        teile.append(f"Spielverlauf-Falle aktiv: {sp[L['favorit']]['name']} ist klarer Favorit – dessen Tackle-/Foul-Props und die Schuss-Props des Gegners sind gesperrt")
    else:
        teile.append("Spielverlauf-Falle: kein klarer Favorit (unter der Schwelle), keine Sperre")
    teile.append("Tor-Kopplung: " + ('; '.join(z['kopplung']) if z['kopplung'] else 'kein Spieler-Prop bricht in den Spielen ein, in denen die gewählte Tor-Linie traf (oder es ist keine Tor-Linie mit Spieler-Prop im Zettel)'))
    A.append("* **STRUKTUR:** " + '. '.join(teile) + ".")
    # Anker
    A.append(f"* **TREFFERQUOTEN-ANKER ({konf['buchmacher']}):** Quellen: API-Football und FootyStats, Spiel für Spiel verglichen. Jede Zahl unten ist der Wert des Spiels (neuestes zuerst), ✗ = Linie verfehlt, a|b = die Quellen nennen verschiedene Werte, (−n) = Abzug aus der Summenprobe.")
    for n, l in enumerate(legs, 1):
        A.append(f"    * **Leg {n} – {l['text']}:** Beleg {l['beleg']} ({regeln.BELEG_TEXT[l['beleg']]}).")
        for t in l['teile']:
            A.append(f"        * {protokoll_zeile(t, l['art'])}")
        hh = l['h2h']
        A.append(f"        * Direkter Vergleich: " + (f"{hh['treffer']}/{hh['n']} – " + ' · '.join(f"{w['datum']}: {w['wert']}{'' if w['t'] else '✗'}" for w in hh['werte']) if hh['n'] else 'keine verwertbaren direkten Spiele') +
                 (f"; eine Stufe höher hielte die Linie {l['marge']} %" if l['art'] in ('spiel', 'team', 'spieler') else ''))
        if l['art'] == 'spieler':
            st = [e for e in l['teile'][0]['eintraege'] if e['start']]
            A.append(f"        * Einsatz: Minuten der letzten Startelf-Einsätze {', '.join(str(e['min']) for e in st[:5])}; Kader, Ausfall-Liste, Minuten-Untergrenze, Wechsel-Deckel und Rückkehr-Regel bestanden")
        for hw in l['hinweise']:
            A.append(f"        * Hinweis: {hw}")
    o15 = [l for l in legs if l.get('richtung') == 'over' and l.get('linie') == 1.5]
    A.append("    * Over-1.5-Linien im Zettel: " + (', '.join(f"{l['text']} ({l['sr']} %)" for l in o15) + ' – alle bei 90 % oder mehr' if o15 else 'keine'))
    if topf.get('aufstellung'):
        A.append("    * Aufstellung: offiziell bestätigt – jeder Spieler-Prop steht in der Startelf")
    else:
        A.append(f"    * Aufstellung: noch nicht veröffentlicht (noch {max(0, L['minuten_bis_anpfiff']) / 60:.0f} Stunden bis zum Anpfiff) – Spieler-Props gelten unter Vorbehalt, siehe `aufstellung`")
    # Lage
    lage = []
    if L['schiri']:
        s = L['schiri']
        lage.append(f"Schiedsrichter {s['name']}: {s['karten_pro_spiel']} Karten je Spiel, {s['fouls_pro_karte']} Fouls je Karte in seinen letzten {s['spiele']} Spielen"
                    + (f" (Liga: {topf['liga_schnitt']['karten_pro_spiel']} / {topf['liga_schnitt']['fouls_pro_karte']}, Faktor {s['faktor']})" if topf.get('liga_schnitt') and s.get('faktor') else ''))
    else:
        lage.append("Schiedsrichter: noch nicht angesetzt – Kartenlinien bleiben gesperrt, bis er feststeht")
    lage.append("Motivation: " + (f"Dead Rubber – der Tabellenplatz von {', '.join(sp[s]['name'] for s in L['dead'])} steht rechnerisch fest; die Vorlage rät, das Spiel auszulassen" if L['dead'] else 'kein Tabellenplatz steht rechnerisch fest'))
    lage.append(f"Ruhetage seit dem letzten Pflichtspiel: {h} {L['ruhetage'].get('heim')}, {g} {L['ruhetage'].get('gast')}")
    lage.append("Wetter, Platz, Reise: fehlt (keine Quelle)")
    lage.append("Linienbewegung: Eröffnungsquote fehlt; geprüft wurde jede API-Quote gegen den Median der anderen Buchmacher und – falls vorhanden – gegen den ersten Abruf dieses Spiels")
    lage.append(f"Quoten-Untergrenze {konf['quote_min']:.2f}: " + ('nach Richtwert erfüllt' if z['quote'] >= konf['quote_min'] else 'nicht erfüllt'))
    A.append("* **LAGE & QUOTE:** " + '. '.join(lage) + ".")
    A.append("")
    if z['schritte']:
        A.append(f"**Mikro-Eskalation:** {len(z['schritte'])} Schritte von den sichersten Linien bis zum Richtwert (→ nächste Stufe desselben Marktes, ⇄ Tausch gegen einen anderen geprüften Markt). Die letzten: " + ' | '.join(z['schritte'][-5:]))
        A.append("")
    if z['leiter']:
        A.append("**Nächste geprüfte Stufen, falls die App weniger zahlt als die Untergrenze:** " + ' | '.join(z['leiter']))
        A.append("")
    A.append("**Was den Quellen fehlt:** " + '; '.join(topf['fehlt']) + ".")
    A.append("")
    sr_produkt = 1.0
    for l in legs:
        sr_produkt *= l['sr'] / 100
    if legs:
        A.append(f"**Zur Einordnung:** Die Ziel-Quote verlangt, dass der ganze Zettel in {100 / max(z['quote'], 1.01):.0f} % der Fälle trifft (100 / Richtwert). "
                 f"Das Produkt der Einzel-Trefferquoten liegt bei {sr_produkt * 100:.0f} % – eine grobe Rechnung aus je 10 Spielen, die so tut, als hingen die Legs nicht zusammen.")
        A.append("")
    A.append("---")
    A.append("")
    A.append("> 💡 **Nicht zufrieden?** „REDO“ baut einen ganz neuen Zettel aus anderen Märkten.")
    A.append("")
    if z['probleme']:
        A.append("**STATUS: NICHT FREIGEGEBEN – die Vorgaben sind mit geprüften Linien nicht erfüllbar (siehe ⚠️) ⚡**")
    else:
        A.append("**STATUS: RECHNERISCH FREIGEGEBEN – echte Gesamtquote in der App ablesen und melden; Einsatz nur mit begrenztem Risiko ⚡**")
    return '\n'.join(A) + '\n'


def kandidaten_text(topf, konf, kand):
    A = [f"# Kandidaten – {topf['spiel']['heim']['name']} – {topf['spiel']['gast']['name']}", '',
         f"{len(kand)} Linien geprüft, {sum(1 for k in kand if k['ok'])} bestehen alle Filter (Mindest-Trefferquote {konf['min_sr']} %).", '',
         "## Bestanden", '', "| SR | Stufe höher | Beleg | Quote | Linie | H2H |", "|---|---|---|---|---|---|"]
    for k in sorted((k for k in kand if k['ok']), key=regeln.guete):
        A.append(f"| {k['sr']} % | {k['marge']} % | {k['beleg']} | {k['quote'] or '–'}{' (gesch.)' if k['quote_art'] == 'geschätzt' else ''} | {k['text']} | {k['h2h']['treffer']}/{k['h2h']['n']} |")
    A += ['', f"## Gesperrt trotz Trefferquote ab {konf['min_sr']} %", '', "| SR | Linie | Gründe |", "|---|---|---|"]
    for k in sorted((k for k in kand if not k['ok'] and k['sr'] >= konf['min_sr']), key=regeln.guete):
        A.append(f"| {k['sr']} % | {k['text']} | {' / '.join(k['gruende'])} |")
    return '\n'.join(A) + '\n'


# ---------- Ablauf ----------

def rechne(fid, konf, zustand, frisch_topf=True):
    einst = einstellungen()
    topf = daten.baue_topf(fid, konf['buchmacher']) if frisch_topf else lade(fid, 'topf.json')
    if topf['spiel']['status'] != 'NS':
        print(f"Hinweis: Das Spiel hat laut API-Football den Status {topf['spiel']['status']} – ein Zettel ist nur vor dem Anpfiff sinnvoll.")
    speichere(fid, 'topf.json', topf)
    if not zustand.get('quoten_start'):
        zustand['quoten_start'] = dict(topf['quoten']['ziel'])
        zustand['quoten_start_zeit'] = topf['stand']
    kand, L = regeln.kandidaten(topf, konf, einst, zustand.get('quoten_start'))
    return einst, topf, kand, L


def gib_aus(fid, konf, zustand, einst, topf, kand, L, z):
    zaehler = {}
    for k in kand:
        for g in k['gruende']:
            if not g.startswith('R3'):
                kurz = g.split(' (')[0][:90]
                zaehler[kurz] = zaehler.get(kurz, 0) + 1
    z['sperren'] = sorted(zaehler.items(), key=lambda x: -x[1])[:4]
    conf, zeilen = regeln.confidence(z, L, topf, einst)
    runde = len(zustand['runden']) + 1
    text = zettel_text(topf, konf, z, L, conf, zeilen, runde, einst)
    zustand['runden'].append({'zeit': int(time.time()), 'legs': [schlank(l) for l in z['legs']], 'quote': z['quote'],
                              'ohne_quote': z['ohne_quote'], 'confidence': conf, 'probleme': z['probleme'], 'quote_app': None})
    speichere(fid, 'zustand.json', zustand)
    with open(os.path.join(ordner(fid), f'zettel_{runde}.md'), 'w') as f:
        f.write(text)
    with open(os.path.join(ordner(fid), 'kandidaten.md'), 'w') as f:
        f.write(kandidaten_text(topf, konf, kand))
    print(text)
    print(f"[Dateien: ausgabe/matrix/{fid}/zettel_{runde}.md, kandidaten.md, topf.json · Abrufe: API-Football {quellen.ZAEHLER['af']}, FootyStats {quellen.ZAEHLER['fs']}]")


def cmd_spiele(a):
    for f in daten.finde_spiele(a.datum, a.teile):
        print(f"{f['fixture']['id']}  {zeit(f['fixture']['timestamp'])}  {f['league']['country']} · {f['league']['name']}  "
              f"{f['teams']['home']['name']} – {f['teams']['away']['name']}  [{f['fixture']['status']['short']}]")


def cmd_zettel(a):
    konf = konfig_aus(a)
    alt = lade(a.spiel, 'zustand.json') or {}
    zustand = {'konf': konf, 'runden': [], 'gesperrt': [], 'quoten_start': alt.get('quoten_start'),
               'quoten_start_zeit': alt.get('quoten_start_zeit')}
    einst, topf, kand, L = rechne(a.spiel, konf, zustand)
    gib_aus(a.spiel, konf, zustand, einst, topf, kand, L, regeln.baue_zettel(topf, kand, konf, einst))


def cmd_redo(a):
    zustand = lade(a.spiel, 'zustand.json')
    if not zustand or not zustand['runden']:
        sys.exit("Für dieses Spiel gibt es noch keinen Zettel – erst `zettel` aufrufen.")
    konf = zustand['konf']
    einst, topf, kand, L = rechne(a.spiel, konf, zustand)  # zweite Datenpruefung: Topf neu aus den Quellen
    benutzt = {l['gruppe'] for r in zustand['runden'] for l in r['legs']}
    gib_aus(a.spiel, konf, zustand, einst, topf, kand, L, regeln.baue_zettel(topf, kand, konf, einst, ausgeschlossen=benutzt))


def cmd_quote(a):
    zustand = lade(a.spiel, 'zustand.json')
    if not zustand or not zustand['runden']:
        sys.exit("Für dieses Spiel gibt es noch keinen Zettel.")
    konf, runde = zustand['konf'], zustand['runden'][-1]
    runde['quote_app'] = a.quote
    speichere(a.spiel, 'zustand.json', zustand)
    if a.quote >= konf['quote_min']:
        if runde['probleme'] and len(runde['legs']) < konf['legs']:
            sys.exit("Der Zettel ist unvollständig (zu wenige geprüfte Legs) und wird nicht ins Protokoll geschrieben.")
        topf = lade(a.spiel, 'topf.json')
        ins_protokoll(a.spiel, topf, konf, runde)
        ueber = f" Sie liegt über der Obergrenze {konf['quote_max']:.2f} – das ist erlaubt, die Vorlage erzwingt nur die Untergrenze." if a.quote > konf['quote_max'] else ''
        print(f"Echte Quote {a.quote:.2f} erfüllt die Untergrenze {konf['quote_min']:.2f}.{ueber} Zettel steht im Protokoll (matrix/protokoll.md).")
        return
    # unter der Untergrenze: eine weitere gepruefte Stufe
    einst, topf, kand, L = rechne(a.spiel, konf, zustand, frisch_topf=False)
    nach_id = {k['id']: k for k in kand}
    legs = [nach_id[l['id']] for l in runde['legs'] if l['id'] in nach_id]
    moeglich = regeln.stufen(legs, kand, zustand.get('gesperrt', []))
    if moeglich:
        alt, neu = moeglich[0]
        schritt = f"{alt['text']} → {neu['text']} ({neu['sr']} %)"
    else:
        pool = [k for k in kand if k['ok']]
        tausch = regeln._tausch(legs, pool, konf)
        if not tausch:
            print(f"Echte Quote {a.quote:.2f} liegt unter der Untergrenze {konf['quote_min']:.2f}, und es gibt keine weitere geprüfte Stufe. "
                  "Der Zettel wird nicht mit Ungeprüftem aufgefüllt (R5). Möglich: mehr Legs, niedrigere Ziel-Quote oder REDO.")
            return
        alt, neu = tausch
        schritt = f"{alt['text']} ⇄ {neu['text']} ({neu['sr']} %)"
    legs = [neu if l is alt else l for l in legs]
    q, ohne = regeln.gesamtquote(legs)
    z = {'legs': legs, 'quote': q, 'ohne_quote': ohne, 'schritte': [schritt], 'kopplung': [r for _, r in regeln.tor_kopplung(topf, legs, konf)],
         'probleme': [], 'ueber_spanne': q > konf['quote_max'],
         'leiter': [f"{x['text']} → {n['text']} ({n['sr']} %)" for x, n in regeln.stufen(legs, kand)[:6]]}
    if z['kopplung']:
        z['probleme'].append('Tor-Kopplung verletzt: ' + '; '.join(z['kopplung']))
    print(f"Echte Quote {a.quote:.2f} liegt unter der Untergrenze {konf['quote_min']:.2f} – eine weitere geprüfte Stufe:\n")
    gib_aus(a.spiel, konf, zustand, einst, topf, kand, L, z)


def cmd_aufstellung(a):
    zustand = lade(a.spiel, 'zustand.json')
    if not zustand or not zustand['runden']:
        sys.exit("Für dieses Spiel gibt es noch keinen Zettel.")
    konf, runde = zustand['konf'], zustand['runden'][-1]
    quellen.FRISCH = True
    einst, topf, kand, L = rechne(a.spiel, konf, zustand)
    nach_id = {k['id']: k for k in kand}
    print(f"Prüfung des Zettels (Runde {len(zustand['runden'])}) – noch {L['minuten_bis_anpfiff']:.0f} Minuten bis zum Anpfiff; "
          f"Aufstellung: {'offiziell bestätigt' if topf.get('aufstellung') else 'noch nicht veröffentlicht'}; "
          f"Schiedsrichter: {topf['spiel']['schiedsrichter'] or 'nicht angesetzt'}\n")
    kaputt = 0
    for l in runde['legs']:
        k = nach_id.get(l['id'])
        if k and k['ok']:
            print(f"  ✅ {l['text']} – {k['sr']} %")
        else:
            kaputt += 1
            print(f"  ❌ {l['text']} – " + (' / '.join(k['gruende']) if k else 'Linie nicht mehr im Kandidatenfeld'))
    if kaputt:
        print(f"\n{kaputt} Leg(s) bestehen die Prüfung nicht mehr → `redo` baut einen neuen Zettel aus dem aktuellen Stand.")
    elif not topf.get('aufstellung') and any(l.get('ist_prop') for l in runde['legs']):
        print("\nAlle Legs halten – die Spieler-Props bleiben aber unter Vorbehalt, bis die Aufstellung da ist (meist 60 bis 20 Minuten vor Anpfiff).")
    else:
        print("\nAlle Legs halten.")


# ---------- Protokoll ----------

def protokoll_lesen():
    if not os.path.exists(PROTOKOLL):
        return []
    with open(PROTOKOLL) as f:
        return json.load(f)


def protokoll_schreiben(eintraege):
    with open(PROTOKOLL, 'w') as f:
        json.dump(eintraege, f, ensure_ascii=False, indent=1)
    Z = ["# Protokoll – Bet Builder Matrix", '',
         "Jeder Zettel, dessen echte Quote gemeldet wurde. 1 Einheit je Zettel. Ergebnis je Leg aus API-Football, gegengeprüft mit FootyStats.", '']
    fertig = [e for e in eintraege if e['status'] in ('gewonnen', 'verloren')]
    if fertig:
        gew = sum(1 for e in fertig if e['status'] == 'gewonnen')
        bilanz = sum((e['quote_app'] - 1) if e['status'] == 'gewonnen' else -1 for e in fertig)
        legs = [l for e in fertig for l in e['legs'] if l.get('ergebnis') in ('getroffen', 'verfehlt')]
        Z += [f"**Bilanz:** {gew} von {len(fertig)} Zetteln gewonnen · {bilanz:+.2f} Einheiten · einzelne Legs: "
              f"{sum(1 for l in legs if l['ergebnis'] == 'getroffen')} von {len(legs)} getroffen", '']
    Z += ["| Datum | Spiel | Vorgaben | Legs | Quote App | Confidence | Status |", "|---|---|---|---|---|---|---|"]
    for e in eintraege:
        legs = '<br>'.join(f"{l['text']} [{l['sr']} %]" + {'getroffen': ' ✅', 'verfehlt': ' ❌', 'ungültig': ' ⚪'}.get(l.get('ergebnis'), '') +
                           (f" ({l['wert']})" if l.get('wert') is not None else '') for l in e['legs'])
        k = e['konf']
        Z.append(f"| {e['datum']} | {e['spiel']} | {k['buchmacher']}, {k['legs']} Legs, SR {k['min_sr']} %, Props {k['props_min']}–{k['props_max']}, "
                 f"Quote {k['quote_min']}–{k['quote_max']} | {legs} | {e['quote_app']} | {e['confidence']} | {e['status']} |")
    with open(os.path.join(HIER, 'protokoll.md'), 'w') as f:
        f.write('\n'.join(Z) + '\n')


def ins_protokoll(fid, topf, konf, runde):
    eintraege = [e for e in protokoll_lesen() if e['af_id'] != fid]
    sp = topf['spiel']
    eintraege.append({'af_id': fid, 'datum': zeit(sp['anstoss']), 'anstoss': sp['anstoss'], 'spiel': f"{sp['heim']['name']} – {sp['gast']['name']}",
                      'liga': sp['liga'], 'heim_id': sp['heim']['id'], 'gast_id': sp['gast']['id'], 'konf': konf, 'legs': runde['legs'],
                      'quote_richtwert': runde['quote'], 'quote_app': runde['quote_app'], 'confidence': runde['confidence'], 'status': 'offen'})
    protokoll_schreiben(sorted(eintraege, key=lambda e: e['anstoss']))


def leg_ergebnis(l, m, heim_id):
    """Trifft das Leg im beendeten Spiel? Rueckgabe (Ergebnis, Wert, Wert der zweiten Quelle)."""
    spec = l
    if spec['art'] == 'spieler':
        team = heim_id if spec['seite'] == 'heim' else m['gast']
        p = next((x for x in (m.get('spieler') or {}).get(regeln.sicht(m, team)) or [] if x['id'] == spec['pid']), None)
        if not p or p['min'] <= 0:
            return 'ungültig', None, None
        return ('getroffen' if p[spec['stat']] > spec['linie'] else 'verfehlt'), p[spec['stat']], None
    stat = 'tore' if spec['art'] == 'ergebnis' else spec['stat']
    seite = spec.get('seite') or 'heim'
    team = m[seite]
    rolle = {'spiel': 'summe', 'team': 'eigen', 'rennen': 'mehr', 'ergebnis': 'mehr'}[spec['art']]
    w, w2 = regeln.wert_im_spiel(m, 'af', team, rolle, stat), regeln.wert_im_spiel(m, 'fs', team, rolle, stat)
    if w is None:
        w, w2 = w2, None
    if w is None:
        return 'offen', None, None
    return ('getroffen' if regeln.trifft(spec, w, spec.get('linie'), seite) else 'verfehlt'), w, w2


def cmd_auswerten(a):
    eintraege = protokoll_lesen()
    offen = [e for e in eintraege if e['status'] == 'offen' and (not a.spiel or e['af_id'] == a.spiel)]
    if not offen:
        print("Kein offener Zettel im Protokoll.")
    for e in offen:
        sp = daten.details([e['af_id']]).get(e['af_id'])
        if not sp or sp['status'] not in daten.BEENDET:
            print(f"{e['spiel']}: noch nicht beendet.")
            continue
        if not sp['af'] or not sp['spieler']:
            print(f"{e['spiel']}: beendet, aber die Statistik fehlt noch bei API-Football – später erneut auswerten.")
            continue
        try:  # zweite Quelle
            ziel = quellen.af('fixtures', ttl=0, id=e['af_id'])[0]
            plan = quellen.af('fixtures', ttl=1800, league=ziel['league']['id'], season=ziel['league']['season'])
            sid = daten.fs_saison_finden(ziel, plan)
            if sid:
                fsm = quellen.fs('league-matches', ttl=0, season_id=sid, max_per_page=1000)
                daten.fs_anhaengen({e['af_id']: sp}, fsm, daten.team_zuordnung(plan, fsm))
        except quellen.Quelle:
            pass
        ergebnisse = []
        for l in e['legs']:
            l['ergebnis'], l['wert'], l['wert_fs'] = leg_ergebnis(l, sp, e['heim_id'])
            ergebnisse.append(l['ergebnis'])
            abw = f" (FootyStats: {l['wert_fs']})" if l['wert_fs'] is not None and l['wert_fs'] != l['wert'] else ''
            print(f"  {l['ergebnis']:<10} {l['text']} – Wert {l['wert']}{abw}")
        if 'offen' in ergebnisse:
            print(f"{e['spiel']}: einzelne Werte fehlen noch.")
            continue
        e['status'] = 'verloren' if 'verfehlt' in ergebnisse else 'gewonnen'
        e['endstand'] = f"{sp['tore']['heim']}:{sp['tore']['gast']}"
        hinweis = ' (ungültige Legs zählen beim Buchmacher meist als gestrichen – Quote dort prüfen)' if 'ungültig' in ergebnisse else ''
        print(f"{e['spiel']} {e['endstand']}: Zettel {e['status']}{hinweis}\n")
    protokoll_schreiben(eintraege)
    fertig = [e for e in eintraege if e['status'] in ('gewonnen', 'verloren')]
    if fertig:
        gew = sum(1 for e in fertig if e['status'] == 'gewonnen')
        bilanz = sum((e['quote_app'] - 1) if e['status'] == 'gewonnen' else -1 for e in fertig)
        print(f"Bilanz: {gew} von {len(fertig)} Zetteln gewonnen, {bilanz:+.2f} Einheiten.")


def main():
    p = argparse.ArgumentParser(description="Bet Builder Matrix")
    sub = p.add_subparsers(dest='befehl', required=True)
    s = sub.add_parser('spiele'); s.add_argument('datum'); s.add_argument('teile', nargs='*'); s.set_defaults(f=cmd_spiele)
    s = sub.add_parser('zettel'); s.add_argument('spiel', type=int)
    s.add_argument('--buchmacher', required=True); s.add_argument('--legs', type=int, required=True)
    s.add_argument('--sr', type=int, required=True); s.add_argument('--props', required=True); s.add_argument('--quote', required=True)
    s.set_defaults(f=cmd_zettel)
    s = sub.add_parser('redo'); s.add_argument('spiel', type=int); s.set_defaults(f=cmd_redo)
    s = sub.add_parser('quote'); s.add_argument('spiel', type=int); s.add_argument('quote', type=float); s.set_defaults(f=cmd_quote)
    s = sub.add_parser('aufstellung'); s.add_argument('spiel', type=int); s.set_defaults(f=cmd_aufstellung)
    s = sub.add_parser('auswerten'); s.add_argument('spiel', type=int, nargs='?'); s.set_defaults(f=cmd_auswerten)
    a = p.parse_args()
    try:
        a.f(a)
    except quellen.Quelle as e:
        sys.exit(f"Abbruch: {e}")
    except BrokenPipeError:
        sys.stderr.close()


if __name__ == '__main__':
    main()
