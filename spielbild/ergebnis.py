#!/usr/bin/env python3
"""Holt zu beendeten Spielen das Ergebnis und die Spieldaten fuer die Auswertung (Abschnitt
"Auswerten und Lernen" in SPIELBILD.md) und sagt je Spiel, ob der Tipp richtig war.

    FOOTYSTATS_KEY="$APIKEY" python3 spielbild/ergebnis.py 8548713="Under 2.5" 8572550="BTTS Nein"
    FOOTYSTATS_KEY="$APIKEY" python3 spielbild/ergebnis.py 8548713="Under 2.5"@1,91   (mit Quote: Bilanz)
    FOOTYSTATS_KEY="$APIKEY" python3 spielbild/ergebnis.py 8548713            (ohne Tipp: alle sechs Maerkte)
    FOOTYSTATS_KEY="$APIKEY" python3 spielbild/ergebnis.py --ordner ausgabe/2026-12-08 8566306="BTTS Ja"@1,7
    FOOTYSTATS_KEY="$APIKEY" python3 spielbild/ergebnis.py 8566306,af=1563313="BTTS Ja"@1,7   (Spiel bei API-Football von Hand)

Je Spiel: Endstand, Pause, Tore nach Minuten, xG, Schuesse, Schuesse aufs Tor, Ballbesitz, Elfmetertore,
Platzverweise - die Zahlen, mit denen das Spielbild nach dem Spiel verglichen wird. Die Einordnung
(Bild richtig / Bild falsch / News) trifft nicht dieses Skript, sondern die Auswertung.

Zweite xG-Quelle: Mit --ordner (dort liegt der Topf mit dem Spiel bei API-Football) oder mit ,af=SPIEL
stehen die xG von API-Football neben denen von FootyStats, und das Skript sagt, ob beide Quellen dasselbe
zeigen: welche Seite nach xG vorn lag und die Summe je Quelle. Die beiden Anbieter rechnen xG verschieden.

Mit Quote (aus dem Protokoll) rechnet das Skript die Bilanz bei 1 Einheit je Tipp: richtig = Quote - 1,
falsch = -1. Die Bilanz ist Anzeige, keine Schwelle. Dazu steht die Quote, die FootyStats nach dem Spiel im
Datensatz fuehrt (die letzte vor dem Anpfiff), neben der Quote bei der Abgabe: ist sie gefallen, ging der Markt
nach der Abgabe mit dem Tipp, ist sie gestiegen, gegen ihn. Nur Anzeige.
"""
import glob, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from topf import af, fs, f, zahl, zeit, Quelle  # noqa: E402

TIPPS = ['Heimsieg', 'Auswärtssieg', 'Over 2.5', 'Under 2.5', 'BTTS Ja', 'BTTS Nein']
QUOTENFELD = {'Heimsieg': 'odds_ft_1', 'Auswärtssieg': 'odds_ft_2', 'Over 2.5': 'odds_ft_over25',
              'Under 2.5': 'odds_ft_under25', 'BTTS Ja': 'odds_btts_yes', 'BTTS Nein': 'odds_btts_no'}


def maerkte(h, g):
    return {'Heimsieg': h > g, 'Auswärtssieg': g > h, 'Over 2.5': h + g > 2, 'Under 2.5': h + g < 3,
            'BTTS Ja': h > 0 and g > 0, 'BTTS Nein': h == 0 or g == 0}


def tipp_name(t):
    """'under 2,5' -> 'Under 2.5'; bei Siegwetten darf der Teamname dahinter stehen."""
    norm = t.strip().lower().replace(',', '.').replace('ae', 'ä')
    for name in TIPPS:
        if norm.startswith(name.lower()):
            return name
    sys.exit(f"Unbekannter Tipp „{t}“ – erlaubt: {', '.join(TIPPS)}")


def paar(m, feld, einheit=''):
    a, b = zahl(m, f'team_a_{feld}'), zahl(m, f'team_b_{feld}')
    if a is None or b is None or (a < 0 or b < 0):
        return 'fehlt'
    return f"{f(a)} : {f(b)}{einheit}"


def quote_zahl(q):
    try:
        v = float(q.strip().replace(',', '.'))
    except ValueError:
        sys.exit(f"Quote „{q}“ ist keine Zahl (z. B. 1,91).")
    if v <= 1:
        sys.exit(f"Quote „{q}“ muss über 1 liegen.")
    return v


def af_spiel_aus_ordner(ordner, mid):
    for p in glob.glob(os.path.join(ordner or '', f'{mid}_*.json')):
        return (json.load(open(p, encoding='utf-8')).get('api_football') or {}).get('spiel_id')
    return None


def zweite_xg(fid, m):
    """xG von API-Football neben FootyStats: zeigen beide Quellen dasselbe Spiel?"""
    if not fid:
        print("  Zweite xG-Quelle (API-Football): fehlt – Spiel nicht zugeordnet (--ordner oder ,af=SPIEL).")
        return
    try:
        teams = af('fixtures/statistics', fixture=fid)['response']
        werte = [next((float(s['value']) for s in t['statistics'] if s['type'] == 'expected_goals' and s['value'] is not None), None)
                 for t in teams]
    except (Quelle, ValueError):
        werte = []
    if len(werte) != 2 or None in werte:
        print(f"  Zweite xG-Quelle (API-Football, Spiel {fid}): fehlt.")
        return
    a, b = zahl(m, 'team_a_xg'), zahl(m, 'team_b_xg')
    zeile = f"  Zweite xG-Quelle (API-Football, Spiel {fid}): xG {f(werte[0])} : {f(werte[1])} ({teams[0]['team']['name']} – {teams[1]['team']['name']})"
    if a is None or b is None or a < 0 or b < 0:
        print(zeile + " · FootyStats-xG fehlt, kein Vergleich.")
        return

    def vorn(x, y):
        return 'Heim' if x > y else 'Gast' if y > x else 'gleich'
    print(zeile)
    print(f"  Beide Quellen: vorn nach xG – FootyStats {vorn(a, b)}, API-Football {vorn(werte[0], werte[1])} "
          f"({'gleich' if vorn(a, b) == vorn(werte[0], werte[1]) else 'VERSCHIEDEN'}) · "
          f"Summe (berechnet) – FootyStats {f(round(a + b, 2))}, API-Football {f(round(werte[0] + werte[1], 2))}")


def spiel(mid, tipp, quote=None, fid=None):
    """Gibt (richtig, Gewinn, Quotenbewegung) zurück – None, wenn es keinen Tipp oder keinen Endstand gibt."""
    m = fs('match', match_id=mid)
    m = m[0] if isinstance(m, list) else m
    print(f"\nSpiel {mid} – {m.get('home_name')} – {m.get('away_name')} · {zeit(m.get('date_unix'))} UTC")
    if m.get('status') != 'complete':
        print(f"  Status: {m.get('status')} – noch kein Endstand, keine Auswertung.")
        return None
    h, g = int(m['homeGoalCount']), int(m['awayGoalCount'])
    print(f"  Endstand {h}:{g} (Pause {m.get('ht_goals_team_a')}:{m.get('ht_goals_team_b')})")
    print(f"  Tore nach Minuten: Heim {', '.join(m.get('homeGoals') or []) or '–'} · "
          f"Gast {', '.join(m.get('awayGoals') or []) or '–'}")
    print(f"  xG {paar(m, 'xg')} · Schüsse aufs Tor {paar(m, 'shotsOnTarget')} · Schüsse {paar(m, 'shots')} · "
          f"Ballbesitz {paar(m, 'possession', ' %')}")
    print(f"  Elfmetertore {paar(m, 'penalty_goals')} · Platzverweise {paar(m, 'red_cards')}", end='')
    rot = [f"{seite} {c.get('time')}." for seite, k in (('Heim', 'team_a_card_details'), ('Gast', 'team_b_card_details'))
           for c in (m.get(k) or []) if 'yellow' != str(c.get('card_type', '')).lower()]
    print(f" ({', '.join(rot)})" if rot else '')
    zweite_xg(fid, m)
    erg = maerkte(h, g)
    gewinn = bewegung = None
    if tipp:
        zeile = f"  Tipp {tipp}: {'RICHTIG' if erg[tipp] else 'FALSCH'}"
        if quote:
            gewinn = round(quote - 1, 2) if erg[tipp] else -1.0
            zeile += (f" · Quote {f(quote)} (nötige Trefferquote {round(100 / quote)} %) · "
                      f"Bilanz {'+' if gewinn > 0 else '−'}{f(abs(gewinn))}")
        print(zeile)
        schluss = zahl(m, QUOTENFELD[tipp])
        if quote and schluss and schluss > 1:
            bewegung = 'gefallen' if schluss < quote else 'gestiegen' if schluss > quote else 'gleich'
            print(f"  Quote nach der Abgabe: bei Abgabe {f(quote)} · im Datensatz nach dem Spiel {f(schluss)} – {bewegung}"
                  + {'gefallen': ' (der Markt ging mit dem Tipp)', 'gestiegen': ' (der Markt ging gegen den Tipp)',
                     'gleich': ''}[bewegung] + " · nur Anzeige")
        elif quote:
            print("  Quote nach der Abgabe: fehlt im Datensatz.")
    print("  Märkte: " + ' · '.join(f"{k} {'ja' if v else 'nein'}" for k, v in erg.items()))
    return (erg[tipp], gewinn, bewegung) if tipp else None


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    ausgang, args, ordner = [], sys.argv[1:], None
    if '--ordner' in args:
        i = args.index('--ordner')
        ordner, args = args[i + 1], args[:i] + args[i + 2:]
    for arg in args:
        if ',af=' in arg.split('=', 1)[0] + '=':
            kopf, _, rest = arg.partition(',af=')
            fid, _, rest = rest.partition('=')
            mid = kopf
        else:
            mid, _, rest = arg.partition('=')
            fid = None
        tipp, _, q = rest.partition('@')
        if not mid.isdigit() or (fid is not None and not fid.isdigit()):
            sys.exit(f"„{arg}“: erwartet FOOTYSTATS-ID, ID=\"Tipp\", ID=\"Tipp\"@Quote oder ID,af=SPIEL=\"Tipp\"@Quote.")
        r = spiel(int(mid), tipp_name(tipp) if tipp else None, quote_zahl(q) if q else None,
                  int(fid) if fid else af_spiel_aus_ordner(ordner, mid))
        if r:
            ausgang.append(r)
    mit_quote = [g for _, g, _ in ausgang if g is not None]
    if ausgang:
        zeile = f"\nTipps mit Endstand: {len(ausgang)} · richtig {sum(1 for ok, _, _ in ausgang if ok)}"
        if mit_quote:
            summe = round(sum(mit_quote), 2)
            zeile += (f" · Bilanz bei 1 Einheit je Tipp ({len(mit_quote)} mit Quote): "
                      f"{'+' if summe > 0 else '−' if summe < 0 else ''}{f(abs(summe))}")
        print(zeile)
        wege = [b for _, _, b in ausgang if b]
        if wege:
            print(f"Quote nach der Abgabe ({len(wege)} Tipps mit beiden Quoten): gefallen {wege.count('gefallen')} · "
                  f"gestiegen {wege.count('gestiegen')} · gleich {wege.count('gleich')} – nur Anzeige")
