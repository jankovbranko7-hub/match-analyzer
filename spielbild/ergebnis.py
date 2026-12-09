#!/usr/bin/env python3
"""Holt zu beendeten Spielen das Ergebnis und die Spieldaten fuer die Auswertung (Abschnitt
"Auswerten und Lernen" in SPIELBILD.md) und sagt je Spiel, ob der Tipp richtig war.

    FOOTYSTATS_KEY="$APIKEY" python3 spielbild/ergebnis.py 8548713="Under 2.5" 8572550="BTTS Nein"
    FOOTYSTATS_KEY="$APIKEY" python3 spielbild/ergebnis.py 8548713="Under 2.5"@1,91   (mit Quote: Bilanz)
    FOOTYSTATS_KEY="$APIKEY" python3 spielbild/ergebnis.py 8548713            (ohne Tipp: alle sechs Maerkte)

Je Spiel: Endstand, Pause, Tore nach Minuten, xG, Schuesse, Schuesse aufs Tor, Ballbesitz, Elfmetertore,
Platzverweise - die Zahlen, mit denen das Spielbild nach dem Spiel verglichen wird. Die Einordnung
(Bild richtig / Bild falsch / News) trifft nicht dieses Skript, sondern die Auswertung.

Mit Quote (aus dem Protokoll) rechnet das Skript die Bilanz bei 1 Einheit je Tipp: richtig = Quote - 1,
falsch = -1. Die Bilanz ist Anzeige, keine Schwelle.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from topf import fs, f, zahl, zeit  # noqa: E402

TIPPS = ['Heimsieg', 'Auswärtssieg', 'Over 2.5', 'Under 2.5', 'BTTS Ja', 'BTTS Nein']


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


def spiel(mid, tipp, quote=None):
    """Gibt (richtig, Gewinn) zurück – None, wenn es keinen Tipp oder keinen Endstand gibt."""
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
    erg = maerkte(h, g)
    gewinn = None
    if tipp:
        zeile = f"  Tipp {tipp}: {'RICHTIG' if erg[tipp] else 'FALSCH'}"
        if quote:
            gewinn = round(quote - 1, 2) if erg[tipp] else -1.0
            zeile += (f" · Quote {f(quote)} (nötige Trefferquote {round(100 / quote)} %) · "
                      f"Bilanz {'+' if gewinn > 0 else '−'}{f(abs(gewinn))}")
        print(zeile)
    print("  Märkte: " + ' · '.join(f"{k} {'ja' if v else 'nein'}" for k, v in erg.items()))
    return (erg[tipp], gewinn) if tipp else None


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    ausgang = []
    for arg in sys.argv[1:]:
        mid, _, rest = arg.partition('=')
        tipp, _, q = rest.partition('@')
        if not mid.isdigit():
            sys.exit(f"„{arg}“: erwartet FOOTYSTATS-ID, ID=\"Tipp\" oder ID=\"Tipp\"@Quote.")
        r = spiel(int(mid), tipp_name(tipp) if tipp else None, quote_zahl(q) if q else None)
        if r:
            ausgang.append(r)
    mit_quote = [g for _, g in ausgang if g is not None]
    if ausgang:
        zeile = f"\nTipps mit Endstand: {len(ausgang)} · richtig {sum(1 for ok, _ in ausgang if ok)}"
        if mit_quote:
            summe = round(sum(mit_quote), 2)
            zeile += (f" · Bilanz bei 1 Einheit je Tipp ({len(mit_quote)} mit Quote): "
                      f"{'+' if summe > 0 else '−' if summe < 0 else ''}{f(abs(summe))}")
        print(zeile)
