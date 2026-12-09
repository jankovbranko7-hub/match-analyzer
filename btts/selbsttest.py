#!/usr/bin/env python3
"""Selbsttest des BTTS-Check.

    python3 btts/selbsttest.py                      Regeln, Zaehlen, Fenster, Rechnen - ohne Netz
    FOOTYSTATS_KEY="$APIKEY" python3 btts/selbsttest.py --api [SAISON-ID ...]
                                                    zusaetzlich: eigene Zaehlung gegen die Teamwerte von FootyStats

Teil 1 prueft die Regeln an den Beispielen des Buchs und an den Grenzen jeder Schwelle.
Teil 2 prueft, dass nur Spiele VOR dem Anpfiff zaehlen und dass richtig gezaehlt wird.
Teil 3 (--api) vergleicht die aus den Einzelspielen gezaehlten Saisonwerte jedes Teams (Spiele, Tore,
Gegentore, BTTS, zu null, ohne eigenes Tor, Over 2.5 - gesamt, zu Hause, auswaerts) mit den Werten,
die FootyStats selbst fuer das Team ausweist.
"""
import sys

import daten, regeln
from regeln import TIPP, TIPP_WARN, LIVE, QUOTE_FEHLT, KEIN

fehler, geprueft = [], 0


def gleich(name, ist, soll):
    global geprueft
    geprueft += 1
    if ist != soll:
        fehler.append(f"{name}: ist {ist!r}, soll {soll!r}")


def team(n=20, btts=14, tore=2.0, gegentore=1.5, over25=14, getroffen=None, zu_null=None, serie=0, xg=1.4, xga=1.2):
    """Zaehlwerte aus Quoten wie im Buch (n=20, damit 65 % darstellbar sind)."""
    return {'n': n, 'btts': btts, 'tore': round(tore * n), 'gegentore': round(gegentore * n), 'over25': over25,
            'getroffen': n - 2 if getroffen is None else getroffen, 'zu_null': 2 if zu_null is None else zu_null,
            'torlos_serie': serie, 'xg': xg, 'xga': xga}


def stufe(heim, gast, quote, heim_ort=None, gast_ort=None, h2h=None):
    return regeln.bewerten(heim, gast, heim_ort or team(n=10, btts=8, gegentore=1.5),
                           gast_ort or team(n=10, btts=7), quote, h2h)


def teil_regeln():
    gut = team()
    # Beispiele des Buchs
    e = stufe(team(btts=14, tore=2.1, gegentore=1.5), team(btts=13, tore=1.8, gegentore=1.7), 1.75)
    gleich('Dortmund – Union Berlin, S. 21 („Perfect BTTS bet“)', e['stufe'], TIPP)
    e = stufe(team(btts=4, tore=1.4, gegentore=0.6), team(btts=6, tore=0.7, gegentore=1.2), 1.80,
              heim_ort=team(n=10, btts=2, gegentore=0.2, zu_null=8), gast_ort=team(n=10, btts=3, getroffen=3))
    gleich('Atlético – Getafe, S. 10/29 („Bad BTTS Bet“)', e['stufe'], KEIN)
    e = stufe(team(btts=10, tore=3.0, gegentore=0.8), team(btts=10, tore=1.1, gegentore=1.8), 1.50,
              heim_ort=team(n=10, btts=3, gegentore=0.3, zu_null=7), gast_ort=team(n=10, btts=4, getroffen=4))
    gleich('Bayern – Augsburg, S. 28 („Bad BTTS Bet“)', e['stufe'], KEIN)
    e = stufe(team(btts=8, tore=2.6, gegentore=0.6), team(btts=9, tore=0.6, gegentore=1.9), 1.70)
    gleich('Man City – Burnley, S. 27 („Bad BTTS Bet“)', e['stufe'], KEIN)
    e = stufe(team(btts=14, tore=1.4, gegentore=1.6), team(btts=13, tore=1.5, gegentore=1.5), 1.85,
              heim_ort=team(n=10, btts=7, gegentore=1.6, zu_null=2), gast_ort=team(n=10, btts=7, zu_null=2))
    gleich('Fulham – Brentford, S. 29 („Good Bet“)', e['stufe'], TIPP)
    e = stufe(team(btts=14, tore=2.0, gegentore=1.5), team(btts=14, tore=1.9, gegentore=1.4), 2.20,
              heim_ort=team(n=10, btts=8, gegentore=1.5), gast_ort=team(n=10, btts=7))
    gleich('Leipzig – Leverkusen, S. 24 (Quote der Kombi 2.20)', e['stufe'], TIPP)
    gleich('Leipzig – Leverkusen: Kombi-Merkmal nein (kassieren unter 1.5 Gegentore … 1.4)', e['kombi'], False)
    e = stufe(team(tore=2.0, gegentore=1.5, over25=13), team(tore=1.9, gegentore=1.5, over25=14), 1.75)
    gleich('Kombi-Merkmal ja bei 60 %/60 %/1.5/1.5 (S. 24)', e['kombi'], True)
    k = dict(btts=12, tore=1.5, gegentore=1.5, over25=12)
    gleich('Kombi genau an allen Grenzen', stufe(team(**k), team(**k), 1.75)['kombi'], True)
    for feld, wert in (('btts', 11), ('over25', 11), ('tore', 1.45), ('gegentore', 1.45)):
        gleich(f'Kombi fällt bei {feld} knapp darunter', stufe(team(**k), team(**{**k, feld: wert}), 1.75)['kombi'], False)

    # Grenzen der Pflicht
    for btts, soll in ((12, TIPP), (11, KEIN)):
        gleich(f'BTTS {btts}/20 beim Gast', stufe(gut, team(btts=btts), 1.75)['stufe'], soll)
    for btts, soll in ((6, TIPP), (5, KEIN)):
        gleich(f'BTTS {btts}/10 beim Heimteam', stufe(team(n=10, btts=btts, over25=6), gut, 1.75)['stufe'], soll)
    for tore, soll in ((13, TIPP), (12, KEIN)):
        t = dict(team(n=10, btts=6, over25=6), tore=tore)
        gleich(f'{tore} Tore in 10 Spielen', stufe(t, gut, 1.75)['stufe'], soll)
    for geg, soll in ((10, TIPP), (9, KEIN)):
        t = dict(team(n=10, btts=6, over25=6), gegentore=geg)
        gleich(f'{geg} Gegentore in 10 Spielen', stufe(gut, t, 1.75)['stufe'], soll)
    for q, soll in ((1.60, TIPP), (2.20, TIPP), (1.59, LIVE), (1.49, LIVE), (2.21, KEIN), (2.51, KEIN),
                    (None, QUOTE_FEHLT), (0, QUOTE_FEHLT)):
        gleich(f'Quote {q}', stufe(gut, gut, q)['stufe'], soll)
    gleich('Quote 1.49 nennt die rote Flagge', 'rote Flagge' in ' '.join(stufe(gut, gut, 1.49)['gruende']), True)
    gleich('Quote 1.55 nennt keine rote Flagge', 'rote Flagge' in ' '.join(stufe(gut, gut, 1.55)['gruende']), False)
    gleich('Quote 2.60 nennt die rote Flagge', 'rote Flagge' in ' '.join(stufe(gut, gut, 2.60)['gruende']), True)
    gleich('Quote 2.51 nennt die rote Flagge', 'rote Flagge' in ' '.join(stufe(gut, gut, 2.51)['gruende']), True)
    gleich('Quote 2.50 nennt keine rote Flagge', 'rote Flagge' in ' '.join(stufe(gut, gut, 2.50)['gruende']), False)
    gleich('Quote 1.50 nennt keine rote Flagge', 'rote Flagge' in ' '.join(stufe(gut, gut, 1.50)['gruende']), False)
    gleich('„Nur live“ nennt die Einstiegsquote 2.00', 'auf 2.00 steigt' in ' '.join(stufe(gut, gut, 1.55)['gruende']), True)
    gleich('Handquote 1.596 wird nicht aufgerundet', stufe(gut, gut, 1.596)['stufe'], LIVE)
    gleich('Handquote 2.204 wird nicht abgerundet', stufe(gut, gut, 2.204)['stufe'], KEIN)
    gleich('nur 9 Ligaspiele: nicht prüfbar', stufe(team(n=9, btts=9, over25=9), gut, 1.75)['stufe'], KEIN)
    gleich('Statistik fällt durch, Quote gut: kein Tipp', stufe(team(btts=2), gut, 1.75)['stufe'], KEIN)

    # Warnzeichen: jedes einzeln an seiner Grenze
    def warnzahl(heim_ort=None, gast_ort=None, heim=None, gast=None):
        e = stufe(heim or gut, gast or gut, 1.75, heim_ort, gast_ort)
        return e['stufe'], len(e['warn'])
    gleich('ohne Warnzeichen', warnzahl(), (TIPP, 0))
    gleich('Heim-BTTS zu Hause 7/10', warnzahl(heim_ort=team(n=10, btts=7)), (TIPP, 0))
    gleich('Heim-BTTS zu Hause 6/10', warnzahl(heim_ort=team(n=10, btts=6)), (TIPP_WARN, 1))
    gleich('Gast-BTTS auswärts 6/10', warnzahl(gast_ort=team(n=10, btts=6)), (TIPP, 0))
    gleich('Gast-BTTS auswärts 5/10', warnzahl(gast_ort=team(n=10, btts=5)), (TIPP_WARN, 1))
    gleich('Gast trifft auswärts in 7/10', warnzahl(gast_ort=team(n=10, btts=7, getroffen=7)), (TIPP, 0))
    gleich('Gast trifft auswärts in 6/10', warnzahl(gast_ort=team(n=10, btts=6, getroffen=6)), (TIPP_WARN, 1))
    gleich('Gast 2 Auswärtsspiele ohne Tor', warnzahl(gast_ort=team(n=10, btts=7, serie=2)), (TIPP, 0))
    gleich('Gast 3 Auswärtsspiele ohne Tor', warnzahl(gast_ort=team(n=10, btts=7, serie=3)), (TIPP_WARN, 1))
    gleich('Heim kassiert zu Hause 1.0', warnzahl(heim_ort=team(n=10, btts=7, gegentore=1.0)), (TIPP, 0))
    gleich('Heim kassiert zu Hause 0.9', warnzahl(heim_ort=team(n=10, btts=7, gegentore=0.9)), (TIPP_WARN, 1))
    gleich('nur 4 Heimspiele', warnzahl(heim_ort=team(n=4, btts=4)), (TIPP_WARN, 1))
    gleich('nur 4 Auswärtsspiele', warnzahl(gast_ort=team(n=4, btts=4)), (TIPP_WARN, 1))
    gleich('5 Heimspiele reichen', warnzahl(heim_ort=team(n=5, btts=4)), (TIPP, 0))
    gleich('5 Auswärtsspiele reichen', warnzahl(gast_ort=team(n=5, btts=4, getroffen=5)), (TIPP, 0))
    gleich('xG-Werte fehlen: Warnzeichen, kein stiller Tipp', warnzahl(heim=team(xg=None, xga=None)), (TIPP_WARN, 1))
    gleich('xG 1.00 beim Heimteam', warnzahl(heim=team(xg=1.0, xga=1.4)), (TIPP, 0))
    gleich('xG 0.99 beim Heimteam', warnzahl(heim=team(xg=0.99, xga=1.4)), (TIPP_WARN, 1))
    gleich('xGA 0.95 beim Gast', warnzahl(gast=team(xg=1.6, xga=0.95)), (TIPP_WARN, 1))

    # Pluspunkte
    e = stufe(team(xg=1.5, xga=1.3), team(xg=1.7, xga=1.4), 1.75, h2h={'n': 5, 'btts': 4})
    gleich('Pluspunkte xG und direkter Vergleich', len(e['plus']), 2)
    e = stufe(team(xg=1.49, xga=1.3), team(xg=1.7, xga=1.4), 1.75, h2h={'n': 5, 'btts': 3})
    gleich('keine Pluspunkte knapp darunter', len(e['plus']), 0)
    e = stufe(team(xg=1.5, xga=1.29), team(xg=1.7, xga=1.4), 1.75)
    gleich('kein xG-Pluspunkt bei zugelassenen xG 1.29', len(e['plus']), 0)
    e = stufe(gut, gut, 1.75, h2h={'n': 4, 'btts': 4})
    gleich('direkter Vergleich mit nur 4 Duellen zählt nicht', len(e['plus']), 0)


def spiel(mid, ts, heim, gast, th, tg, status='complete', xh=None, xg=None, quote=1.75):
    return {'id': mid, 'date_unix': ts, 'homeID': heim, 'awayID': gast, 'home_name': f'T{heim}', 'away_name': f'T{gast}',
            'homeGoalCount': th, 'awayGoalCount': tg, 'status': status, 'team_a_xg': xh, 'team_b_xg': xg,
            'odds_btts_yes': quote}


def teil_zaehlen():
    # Team 1 spielt abwechselnd zu Hause und auswaerts; Ergebnisse bekannt
    erg = [(2, 1), (0, 0), (1, 1), (3, 0), (0, 2), (1, 2), (2, 2), (0, 1), (4, 1), (1, 0), (2, 3), (0, 0)]
    spiele = []
    for i, (eigen, gegner) in enumerate(erg):
        heim = i % 2 == 0
        spiele.append(spiel(100 + i, 1000 + i, 1 if heim else 2, 2 if heim else 1,
                            eigen if heim else gegner, gegner if heim else eigen, xh=1.5, xg=1.0))
    spiele.append(spiel(200, 1012, 1, 2, -1, -1, status='incomplete'))       # das zu pruefende Spiel
    spiele.append(spiel(201, 1013, 1, 2, 5, 5))                               # liegt danach: darf nie zaehlen
    v = daten.verlauf(spiele)
    w = daten.werte(daten.fenster(v[1], 1012))
    gleich('Fenster: 10 Spiele', w['n'], 10)
    letzte = erg[2:12]
    gleich('Fenster: Tore', w['tore'], sum(a for a, _ in letzte))
    gleich('Fenster: Gegentore', w['gegentore'], sum(b for _, b in letzte))
    gleich('Fenster: BTTS', w['btts'], sum(a > 0 and b > 0 for a, b in letzte))
    gleich('Fenster: Over 2.5', w['over25'], sum(a + b >= 3 for a, b in letzte))
    gleich('Fenster: getroffen', w['getroffen'], sum(a > 0 for a, _ in letzte))
    gleich('Fenster: zu null', w['zu_null'], sum(b == 0 for _, b in letzte))
    gleich('Fenster: Serie ohne eigenes Tor', w['torlos_serie'], 1)
    gleich('Spiel danach zählt nicht', all(x['ts'] < 1012 for x in daten.fenster(v[1], 1012)), True)
    gleich('Spiel zur selben Zeit zählt nicht', len(daten.fenster(v[1], 1011)), 10)
    gleich('… und endet vor dem Anpfiff', daten.fenster(v[1], 1011)[-1]['ts'], 1010)
    gleich('unfertiges Spiel fehlt im Verlauf', any(x['id'] == 200 for x in v[1]), False)
    heimspiele = daten.fenster(v[1], 1012, heim=True)
    gleich('Heimfenster: nur Heimspiele', (len(heimspiele), all(x['heim'] for x in heimspiele)), (6, True))
    ausw = daten.werte(daten.fenster(v[1], 1012, heim=False))
    gleich('Auswärtsfenster: Spiele', ausw['n'], 6)
    gleich('Auswärtsfenster: Serie ohne Tor (0:0, 1:0 davor getroffen)', ausw['torlos_serie'], 1)
    gleich('Gegenseite: Tore von Team 2 = Gegentore von Team 1',
           daten.werte(daten.fenster(v[2], 1012))['tore'], w['gegentore'])
    gleich('xG-Schnitt Heimspiele', daten.werte(heimspiele)['xg'], 1.5)
    # pruefe_spiel muss dem Heimteam seine Heimspiele und dem Gast seine Auswaertsspiele geben
    p = daten.pruefe_spiel(spiele[-2], v)
    gleich('Heimteam bekommt Heimspiele', p['heim_ort'], daten.werte(daten.fenster(v[1], 1012, heim=True)))
    gleich('Gastteam bekommt Auswärtsspiele', p['gast_ort'], daten.werte(daten.fenster(v[2], 1012, heim=False)))
    gleich('… und die unterscheiden sich von seinen Heimspielen', p['gast_ort'] != daten.werte(daten.fenster(v[2], 1012, heim=True)), True)
    gleich('Gesamtfenster Heim/Gast nicht vertauscht', (p['heim_werte']['tore'], p['gast_werte']['tore']),
           (w['tore'], w['gegentore']))
    # Playoff-/K.-o.-Runden zaehlen nicht als Ligaspiele
    liga = [dict(spiel(300 + i, 2000 + i, 1 + i % 4, 1 + (i + 1 + i // 4) % 4, 1, 1), roundID=10) for i in range(16)]
    liga = [x for x in liga if x['homeID'] != x['awayID']]
    finale = [dict(spiel(400, 3000, 1, 2, 5, 0), roundID=11), dict(spiel(401, 3001, 2, 1, 0, 5), roundID=11),
              dict(spiel(402, 3002, 1, 2, 3, 3), roundID=11)]
    gleich('K.-o.-Runde erkannt (höchstens 3 Spiele je Team)', daten.ko_runden(liga + finale), {11})
    gleich('K.-o.-Spiele fehlen im Verlauf', any(x['id'] >= 400 for x in daten.verlauf(liga + finale)[1]), False)
    gleich('K.-o.-Spiel wird nie getippt', daten.pruefe_spiel(spiele[-2], v, ko=True)['stufe'], KEIN)
    gleich('xG fehlt bei fehlenden Werten', daten.werte(daten.fenster(daten.verlauf(
        [spiel(1, 1, 1, 2, 1, 1), spiel(2, 2, 1, 2, 1, 1)])[1], 99))['xg'], None)
    gleich('Quote 0 gilt als fehlend', daten.quote_btts({'odds_btts_yes': 0}), None)
    gleich('Quote -1 gilt als fehlend', daten.quote_btts({'odds_btts_yes': -1}), None)
    gleich('Saisonjahr 20262027', daten.startjahr(20262027), 2026)
    gleich('Saisonjahr 2026', daten.startjahr(2026), 2026)
    # Dasselbe Spiel ueber pruefe_spiel: das Ergebnis des Spiels selbst darf nichts aendern
    a = daten.pruefe_spiel(spiele[-2], v)
    spiele[-2].update(homeGoalCount=7, awayGoalCount=7, status='complete')
    b = daten.pruefe_spiel(spiele[-2], daten.verlauf(spiele))
    gleich('Bewertung hängt nicht vom eigenen Ergebnis ab', (a['stufe'], a['heim_werte']), (b['stufe'], b['heim_werte']))


def teil_rechnen():
    import btts
    gleich('Akku 1.75 × 1.80 × 1.65 (S. 25: 5.20)', round(1.75 * 1.80 * 1.65, 2), 5.2)
    gleich('1 % von 500 / 1000 / 5000 (S. 31)', [x // 100 for x in (500, 1000, 5000)], [5, 10, 50])
    z = [{'treffer': 'ja', 'quote': '1.75', 'einsatz': '1', 'gv': '0.75'},
         {'treffer': 'nein', 'quote': '1.50', 'einsatz': '1', 'gv': '-1.00'}]
    b = btts.bilanz(z)
    gleich('Bilanz wie die Tabelle S. 32 (+7.50 und −10 bei 10 Einsatz)', (b['n'], b['treffer'], round(b['gv'], 2), round(b['roi'], 1)),
           (2, 1, -0.25, -12.5))
    gleich('nötige Trefferquote bei 1.60', btts.noetig(1.60), '62.5 %')


def zahl(v):
    return len(v) if isinstance(v, list) else v


def teil_api(saisons):
    for sid in saisons:
        spiele = daten.saison_spiele(sid)
        v = daten.verlauf(spiele, mit_ko=True)      # FootyStats zaehlt Playoffs in seinen Teamwerten mit
        teams = daten.fs('league-teams', season_id=sid, include='stats')
        ab = 0
        for t in teams:
            st = t.get('stats') or {}
            for ort, heim in (('overall', None), ('home', True), ('away', False)):
                w = daten.werte(daten.fenster(v.get(t['id']), 10 ** 12, heim=heim, n=10 ** 6))
                paare = [('Spiele', w['n'], 'seasonMatchesPlayed_'), ('Tore', w['tore'], 'seasonScoredNum_'),
                         ('Gegentore', w['gegentore'], 'seasonConcededNum_'), ('BTTS', w['btts'], 'seasonBTTS_'),
                         ('zu null', w['zu_null'], 'seasonCS_'), ('ohne eigenes Tor', w['n'] - w['getroffen'], 'seasonFTS_'),
                         ('Over 2.5', w['over25'], 'seasonOver25Num_')]
                for name, ist, feld in paare:
                    soll = zahl(st.get(feld + ort))
                    if soll is None:
                        fehler.append(f"Saison {sid}: Feld {feld + ort} fehlt bei {t.get('name')}")
                        continue
                    global geprueft
                    geprueft += 1
                    if ist != soll:
                        ab += 1
                        fehler.append(f"Saison {sid}, {t.get('name')}, {name} {ort}: gezählt {ist}, FootyStats {soll}")
        print(f"Saison {sid}: {len(teams)} Teams gegen FootyStats verglichen, {ab} Abweichungen")


def main(args):
    teil_regeln()
    teil_zaehlen()
    teil_rechnen()
    if args and args[0] == '--api':
        teil_api([int(a) for a in args[1:]] or [17210, 17097, 17146])
    if fehler:
        print(f"{len(fehler)} FEHLER bei {geprueft} Prüfungen:")
        for f in fehler[:60]:
            print("  ✗", f)
        sys.exit(1)
    print(f"Selbsttest bestanden: {geprueft} Prüfungen, kein Fehler.")


if __name__ == '__main__':
    main(sys.argv[1:])
