#!/usr/bin/env python3
"""Welche Spiele zählen: 1. und 2. Liga eines Landes, ohne Jugend und ohne Frauen.

(Nutzer 12.12.2026: „Focus nur auf top Ligen weltweit 1. Liga und 2 keine jugen Spiele und
Frauen Fußball“.) Forebet nennt Ligen mit einem Kürzel: Länderkürzel + Stufe (De1, Es2, NI1 …).

Nicht Teil des Systems „Spielbild“ – siehe forebet/README.md.
"""
import re

LIGA = re.compile(r'^[A-Za-z]{2,3}[12]$')
LIGA_EXTRA = {'EPL', 'CH'}        # England: EPL = 1. Liga, CH = 2. Liga
LIGA_AUS = {'PL2'}                # passt aufs Muster, ist aber eine U23-Liga
JUGEND_FRAUEN = re.compile(
    r'U-?(1[5-9]|2[0-3])s?\b|\bW$|\(W\)|Women|Femen|Frauen|\bFem\b|Fém|Ladies|\bWFC\b', re.I)


def top_liga(s):
    """True, wenn das Spiel in die Auswahl gehört."""
    lg = s.get('lg') or ''
    if lg in LIGA_AUS or not (LIGA.match(lg) or lg in LIGA_EXTRA):
        return False
    return not (JUGEND_FRAUEN.search(s.get('h') or '') or JUGEND_FRAUEN.search(s.get('g') or ''))
