#!/usr/bin/env python3
"""Regeln des BTTS-Check (btts/BTTS.md) - nur Rechnen, kein Netz.

Jede Schwelle stammt aus dem Buch "The Ultimate Guide to BTTS Betting" und nennt ihre Seite im PDF.
Wo das Buch sich widerspricht oder nichts festlegt, steht die Entscheidung in btts/BTTS.md.

Eingabe von bewerten(): Zaehlwerte je Team aus einem Fenster von Ligaspielen
    {'n': Spiele, 'btts': Spiele mit Toren beider Teams, 'tore': eigene Tore, 'gegentore': Gegentore,
     'over25': Spiele mit 3+ Toren, 'getroffen': Spiele mit eigenem Tor, 'zu_null': Spiele ohne Gegentor,
     'torlos_serie': juengste Spiele in Folge ohne eigenes Tor, 'xg': Schnitt oder None, 'xga': Schnitt oder None}
"""

FENSTER = 10            # "last 10 games" - S. 6, 9, 19, 21
ORT_MINDESTENS = 5      # Festlegung des Programms: unter 5 Heim-/Auswaertsspielen gilt der Ortswert als nicht pruefbar

# Pflicht - "Pre-Match Checklist for BTTS Bets" (S. 21) und "Pre-Match Filters" (S. 19/20)
BTTS_PROZENT = 60       # beide Teams, letzte 10 Spiele
TORE_ZEHNTEL = 13       # jedes Team erzielt mindestens 1.3 Tore pro Spiel
GEGENTORE_ZEHNTEL = 10  # jedes Team kassiert mindestens 1.0 Tore pro Spiel (darunter: rote Flagge, S. 21)
QUOTE_VON, QUOTE_BIS = 1.60, 2.20       # S. 20/21
QUOTE_ROT_UNTER, QUOTE_ROT_UEBER = 1.50, 2.50   # rote Flagge, S. 21

# Warnzeichen - Heim/Auswaerts (S. 7, 10), Abwehr (S. 11, 21, 29), xG (S. 6)
# W5 (Heimteam kassiert zu Hause unter 1.0): Das Buch nennt "rarely concedes at home" ohne Zahl; die 1.0 ist
# die Schwelle fuer Gegentore insgesamt (S. 21, 29), hier auf Heimspiele uebertragen - Festlegung des Programms.
HEIM_BTTS_HEIM_PROZENT = 70     # S. 10
GAST_BTTS_AUSW_PROZENT = 60     # S. 10
GAST_TRIFFT_AUSW_PROZENT = 70   # S. 7
GAST_TORLOS_SERIE = 3           # S. 7
XG_MEIDEN_ZEHNTEL = 10          # xG unter 1.0 / xGA unter 1.0 meiden, S. 6

# Pluspunkte (nur Anzeige)
XG_STARK_ZEHNTEL = 15           # S. 11
XGA_STARK_ZEHNTEL = 13          # S. 11 (S. 6 nennt 1.2)
H2H_SPIELE, H2H_BTTS = 5, 4     # S. 10

# Kombi BTTS & Over 2.5 (S. 24)
KOMBI_PROZENT = 60
KOMBI_TORE_ZEHNTEL = 15
KOMBI_GEGENTORE_ZEHNTEL = 15

LIVE_AB_QUOTE = 2.00            # S. 22

TIPP, TIPP_WARN, LIVE, QUOTE_FEHLT, KEIN = 'TIPP', 'TIPP_WARN', 'LIVE', 'QUOTE_FEHLT', 'KEIN'
STUFEN = [TIPP, TIPP_WARN, LIVE, QUOTE_FEHLT, KEIN]
STUFE_TEXT = {TIPP: '✅ Tipp BTTS Ja', TIPP_WARN: '⚠️ Tipp BTTS Ja mit Warnzeichen',
              LIVE: '👀 Nur live beobachten', QUOTE_FEHLT: '❔ Statistik passt – Quote fehlt',
              KEIN: '❌ Kein Tipp'}


def anteil(z, n, prozent):
    """z von n ist mindestens prozent - ganzzahlig gerechnet."""
    return z * 100 >= prozent * n


def schnitt(summe, n, zehntel):
    """summe / n ist mindestens zehntel / 10 - ganzzahlig gerechnet."""
    return summe * 10 >= zehntel * n


def xg_ab(wert, zehntel):
    return round(wert * 100) >= zehntel * 10


def pz(z, n):
    return f"{z}/{n} = {100 * z / n:.0f} %" if n else 'fehlt'


def pro_spiel(summe, n):
    return f"{summe / n:.2f} ({summe} in {n})" if n else 'fehlt'


def _beide(heim, gast, fn):
    """True, wenn fn fuer beide gilt; None, wenn ein Fenster zu klein ist."""
    if heim['n'] < FENSTER or gast['n'] < FENSTER:
        return None
    return fn(heim) and fn(gast)


def bewerten(heim, gast, heim_ort, gast_ort, quote, h2h=None):
    """Liefert {'stufe', 'pflicht': [...], 'warn': [...], 'plus': [...], 'kombi', 'gruende': [...]}.

    heim / gast:        letzte 10 Ligaspiele des Teams (alle Orte)
    heim_ort/gast_ort:  letzte 10 Heimspiele des Heimteams / Auswaertsspiele des Gastteams
    quote:              Quote BTTS Ja oder None
    h2h:                {'n': Spiele, 'btts': davon BTTS} der letzten direkten Vergleiche oder None
    """
    pflicht = [
        {'id': 'P1', 'text': f'BTTS in den letzten {FENSTER} Ligaspielen', 'soll': f'beide ≥ {BTTS_PROZENT} %',
         'heim': pz(heim['btts'], heim['n']), 'gast': pz(gast['btts'], gast['n']), 'seite': 'S. 21',
         'ok': _beide(heim, gast, lambda t: anteil(t['btts'], t['n'], BTTS_PROZENT))},
        {'id': 'P2', 'text': 'Eigene Tore pro Spiel', 'soll': f'beide ≥ {TORE_ZEHNTEL / 10:.1f}',
         'heim': pro_spiel(heim['tore'], heim['n']), 'gast': pro_spiel(gast['tore'], gast['n']), 'seite': 'S. 21',
         'ok': _beide(heim, gast, lambda t: schnitt(t['tore'], t['n'], TORE_ZEHNTEL))},
        {'id': 'P3', 'text': 'Gegentore pro Spiel', 'soll': f'beide ≥ {GEGENTORE_ZEHNTEL / 10:.1f}',
         'heim': pro_spiel(heim['gegentore'], heim['n']), 'gast': pro_spiel(gast['gegentore'], gast['n']),
         'seite': 'S. 21',
         'ok': _beide(heim, gast, lambda t: schnitt(t['gegentore'], t['n'], GEGENTORE_ZEHNTEL))},
    ]
    q = quote if quote else None
    pflicht.append({'id': 'P4', 'text': 'Quote BTTS Ja', 'soll': f'{QUOTE_VON:.2f} bis {QUOTE_BIS:.2f}',
                    'heim': f'{q:.2f}' if q else 'fehlt', 'gast': '', 'seite': 'S. 21',
                    'ok': None if q is None else QUOTE_VON <= q <= QUOTE_BIS})

    warn = []
    if heim_ort['n'] < ORT_MINDESTENS:
        warn.append(f"Heimwerte nicht prüfbar: nur {heim_ort['n']} Heimspiele in der Liga")
    else:
        if not anteil(heim_ort['btts'], heim_ort['n'], HEIM_BTTS_HEIM_PROZENT):
            warn.append(f"Heimteam: BTTS zu Hause {pz(heim_ort['btts'], heim_ort['n'])} – Buch will ≥ "
                        f"{HEIM_BTTS_HEIM_PROZENT} % (S. 10)")
        if not schnitt(heim_ort['gegentore'], heim_ort['n'], GEGENTORE_ZEHNTEL):
            warn.append(f"Heimteam kassiert zu Hause nur {pro_spiel(heim_ort['gegentore'], heim_ort['n'])} pro Spiel, "
                        f"zu null {pz(heim_ort['zu_null'], heim_ort['n'])} – „rarely concedes at home“ (S. 11, 21; Schwelle 1.0 von S. 21/29 übertragen)")
    if gast_ort['n'] < ORT_MINDESTENS:
        warn.append(f"Auswärtswerte nicht prüfbar: nur {gast_ort['n']} Auswärtsspiele in der Liga")
    else:
        if not anteil(gast_ort['btts'], gast_ort['n'], GAST_BTTS_AUSW_PROZENT):
            warn.append(f"Gastteam: BTTS auswärts {pz(gast_ort['btts'], gast_ort['n'])} – Buch will ≥ "
                        f"{GAST_BTTS_AUSW_PROZENT} % (S. 10)")
        if not anteil(gast_ort['getroffen'], gast_ort['n'], GAST_TRIFFT_AUSW_PROZENT):
            warn.append(f"Gastteam trifft auswärts nur in {pz(gast_ort['getroffen'], gast_ort['n'])} der Spiele – "
                        f"Buch will ≥ {GAST_TRIFFT_AUSW_PROZENT} % (S. 7)")
        if gast_ort['torlos_serie'] >= GAST_TORLOS_SERIE:
            warn.append(f"Gastteam seit {gast_ort['torlos_serie']} Auswärtsspielen ohne Tor (S. 7)")
    for name, t in (('Heimteam', heim), ('Gastteam', gast)):
        if t.get('xg') is None or t.get('xga') is None:
            warn.append(f"{name}: xG-Werte fehlen – „xG unter 1.0 meiden“ (S. 6) nicht prüfbar")
            continue
        if t.get('xg') is not None and not xg_ab(t['xg'], XG_MEIDEN_ZEHNTEL):
            warn.append(f"{name}: xG nur {t['xg']:.2f} pro Spiel – unter 1.0 meiden (S. 6)")
        if t.get('xga') is not None and not xg_ab(t['xga'], XG_MEIDEN_ZEHNTEL):
            warn.append(f"{name}: lässt nur {t['xga']:.2f} xG pro Spiel zu – unter 1.0 meiden (S. 6)")

    plus = []
    if all(t.get('xg') is not None and t.get('xga') is not None for t in (heim, gast)):
        if all(xg_ab(t['xg'], XG_STARK_ZEHNTEL) and xg_ab(t['xga'], XGA_STARK_ZEHNTEL) for t in (heim, gast)):
            plus.append(f"xG: beide ≥ {XG_STARK_ZEHNTEL / 10:.1f} dafür und ≥ {XGA_STARK_ZEHNTEL / 10:.1f} dagegen (S. 11)")
    if h2h and h2h['n'] >= H2H_SPIELE and h2h['btts'] >= H2H_BTTS:
        plus.append(f"Direkter Vergleich: BTTS in {h2h['btts']} der letzten {h2h['n']} Duelle (S. 10)")

    kombi = _beide(heim, gast, lambda t: anteil(t['btts'], t['n'], KOMBI_PROZENT)
                   and anteil(t['over25'], t['n'], KOMBI_PROZENT)
                   and schnitt(t['tore'], t['n'], KOMBI_TORE_ZEHNTEL)
                   and schnitt(t['gegentore'], t['n'], KOMBI_GEGENTORE_ZEHNTEL)) is True

    gruende = []
    for p in pflicht[:3]:
        if p['ok'] is None:
            gruende.append(f"{p['text']}: nicht prüfbar (Heim {heim['n']}, Gast {gast['n']} Ligaspiele, nötig {FENSTER})")
            break
        if not p['ok']:
            gruende.append(f"{p['text']}: Heim {p['heim']}, Gast {p['gast']} – Buch will {p['soll']}")
    statistik_ok = all(p['ok'] is True for p in pflicht[:3])
    if not statistik_ok:
        stufe = KEIN
        if q is not None and not QUOTE_VON <= q <= QUOTE_BIS:
            gruende.append(f"Quote {q:.2f} außerhalb {QUOTE_VON:.2f}–{QUOTE_BIS:.2f}")
    elif q is None:
        stufe = QUOTE_FEHLT
        gruende.append(f"Quote fehlt in den Daten – beim eigenen Buchmacher nachsehen: nur zwischen "
                       f"{QUOTE_VON:.2f} und {QUOTE_BIS:.2f} ist es ein Tipp")
    elif q < QUOTE_VON:
        stufe = LIVE
        gruende.append(f"Quote {q:.2f} unter {QUOTE_VON:.2f}"
                       + (f" (unter {QUOTE_ROT_UNTER:.2f}: rote Flagge „too low, no value“)" if q < QUOTE_ROT_UNTER else '')
                       + f" – vor dem Spiel kein Tipp; live erst, wenn die Quote auf {LIVE_AB_QUOTE:.2f} steigt (S. 22)")
    elif q > QUOTE_BIS:
        stufe = KEIN
        gruende.append(f"Quote {q:.2f} über {QUOTE_BIS:.2f}"
                       + (f" (über {QUOTE_ROT_UEBER:.2f}: rote Flagge „bookies expect a low chance“)" if q > QUOTE_ROT_UEBER else '')
                       + " – außerhalb des Fensters (S. 21)")
    else:
        stufe = TIPP_WARN if warn else TIPP
    return {'stufe': stufe, 'pflicht': pflicht, 'warn': warn, 'plus': plus, 'kombi': kombi, 'gruende': gruende}
