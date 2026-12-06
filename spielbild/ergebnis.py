#!/usr/bin/env python3
"""Holt zu beendeten Spielen das Ergebnis und die Spieldaten fuer die Auswertung (Abschnitt
"Auswerten und Lernen" in SPIELBILD.md) und sagt je Spiel, ob der Tipp richtig war.

    FOOTYSTATS_KEY="$APIKEY" python3 spielbild/ergebnis.py 8548713="Under 2.5" 8572550="BTTS Nein"
    FOOTYSTATS_KEY="$APIKEY" python3 spielbild/ergebnis.py 8548713            (ohne Tipp: alle sechs Maerkte)

Je Spiel: Endstand, Pause, Tore nach Minuten, xG, Schuesse, Schuesse aufs Tor, Ballbesitz, Elfmetertore,
Platzverweise - die Zahlen, mit denen das Spielbild nach dem Spiel verglichen wird. Die Einordnung
(Bild richtig / Bild falsch / News) trifft nicht dieses Skript, sondern die Auswertung.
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


def spiel(mid, tipp):
    m = fs('match', match_id=mid)
    m = m[0] if isinstance(m, list) else m
    print(f"\nSpiel {mid} – {m.get('home_name')} – {m.get('away_name')} · {zeit(m.get('date_unix'))} UTC")
    if m.get('status') != 'complete':
        print(f"  Status: {m.get('status')} – noch kein Endstand, keine Auswertung.")
        return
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
    if tipp:
        print(f"  Tipp {tipp}: {'RICHTIG' if erg[tipp] else 'FALSCH'}")
    print("  Märkte: " + ' · '.join(f"{k} {'ja' if v else 'nein'}" for k, v in erg.items()))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for arg in sys.argv[1:]:
        mid, _, tipp = arg.partition('=')
        if not mid.isdigit():
            sys.exit(f"„{arg}“: erwartet FOOTYSTATS-ID oder ID=\"Tipp\".")
        spiel(int(mid), tipp_name(tipp) if tipp else None)
