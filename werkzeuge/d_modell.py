#!/usr/bin/env python3
"""System D („Mindestquoten-Check“) – Rechenkern. Aufgebaut am 29.11.2026 auf Wunsch des Nutzers aus der Prüfung von fünf
FootyStats-Wettsystemen (`system-d/pruefung-2026-11-29.md`). Steht NEBEN Sports-Mole-Check und System C und ändert dort nichts.

Idee: Die PDFs sagen „wette, wenn deine Wahrscheinlichkeit größer ist als die der Quote“. Die Prüfung zeigt: Die
Wahrscheinlichkeit der PDFs („Combined %“) taugt nicht – die richtige ist die des Marktes (Quote ohne Marge), an alten Spielen
nachgeeicht. Daraus entsteht je Markt eine MINDESTQUOTE. Gespielt wird nur, wenn der eigene Anbieter mindestens sie zahlt.
"""
import math

# Eichung je Markt: p' = sigmoid(a + b · logit(p_markt)) – bestimmt auf Zeitraum A (2020/21–2024/25) mit
# `d_test.py` (Abschnitt 8), nachgeprüft auf Zeitraum B; danach eingefroren.
FEST = {
    "ueber25": (-0.0094, 0.973),     # Über 2,5 Tore
    "hz1": (0.0224, 0.97),           # mindestens ein Tor in der 1. Halbzeit
    "heim": (-0.025, 0.9959),        # Heimsieg
    "gast": (-0.001, 1.0141),        # Auswärtssieg
    "pause2": (-0.1275, 0.945),      # 0:0 zur Pause: mindestens 2 Tore in der 2. Halbzeit (aus Vorab-Markt „2. HZ über 1,5“)
    "pause0": (-1.3491, -0.9069),    # 0:0 zur Pause: kein Tor mehr
}
AUFSCHLAG = 1.02               # Sicherheitsaufschlag auf die faire Quote


def ohne_marge(*q):
    """Wahrscheinlichkeiten einer vollständigen Marktgruppe ohne Marge (Potenz-Umrechnung). None, wenn eine Quote fehlt."""
    if any((x or 0) <= 1 for x in q):
        return None
    if sum(1 / x for x in q) <= 1:          # keine Marge (Datenfehler) – einfach normieren
        s = sum(1 / x for x in q)
        return [1 / x / s for x in q]
    lo, hi = 0.5, 3.0
    for _ in range(50):
        k = (lo + hi) / 2
        if sum((1 / x) ** k for x in q) > 1:
            lo = k
        else:
            hi = k
    return [(1 / x) ** k for x in q]


def logit(p):
    p = min(max(p, 1e-6), 1 - 1e-6)
    return math.log(p / (1 - p))


def kal(p, name, fest=None):
    a, b = (fest or FEST)[name]
    return 1 / (1 + math.exp(-(a + b * logit(p))))


def dc_quote(m, seite):
    """Preis der Doppelten Chance (seite '1x' oder 'x2'), selbst gebaut aus Sieg- und Remis-Quote (Einsatz auf beide verteilt).
    Das FootyStats-Feld `odds_doublechance_*` wird nicht verwendet: Es ist seit 2025/26 in rund einem Drittel der Spiele falsch
    belegt. Echte Quoten der Doppelten Chance lagen in den sauberen Spielzeiten im Mittel rund 1,5 % über dem gebauten Preis."""
    q1, qx, q2 = m.get("odds_ft_1") or 0, m.get("odds_ft_x") or 0, m.get("odds_ft_2") or 0
    if min(q1, qx, q2) <= 1:
        return 0
    return round(1 / (1 / (q1 if seite == "1x" else q2) + 1 / qx), 3)


def wkt(m, fest=None):
    """Geeichte Wahrscheinlichkeiten eines Spiels je Markt aus den Vorab-Quoten. Fehlt eine Quotengruppe, fehlt der Markt."""
    out = {}
    p = ohne_marge(m.get("odds_ft_over25"), m.get("odds_ft_under25"))
    if p:
        u = kal(p[0], "ueber25", fest)
        out["Über 2,5"], out["Unter 2,5"] = u, 1 - u
    p = ohne_marge(m.get("odds_1st_half_over05"), m.get("odds_1st_half_under05"))
    if p:
        out["1. Halbzeit: Tor"] = kal(p[0], "hz1", fest)
    p = ohne_marge(m.get("odds_ft_1"), m.get("odds_ft_x"), m.get("odds_ft_2"))
    if p:
        out["1X"], out["X2"] = 1 - kal(p[2], "gast", fest), 1 - kal(p[0], "heim", fest)
    p = ohne_marge(m.get("odds_2nd_half_over15"), m.get("odds_2nd_half_under15"))
    if p:
        out["Pause2"], out["Pause0"] = kal(p[0], "pause2", fest), kal(p[0], "pause0", fest)
    return out


def fs_quote(m, markt):
    """Quote laut FootyStats für einen Vorab-Markt (0, wenn keine)."""
    if markt in ("1X", "X2"):
        return dc_quote(m, markt.lower())
    return m.get({"Über 2,5": "odds_ft_over25", "Unter 2,5": "odds_ft_under25", "1. Halbzeit: Tor": "odds_1st_half_over05"}[markt]) or 0


def mindest(p):
    """Mindestquote: faire Quote mit Sicherheitsaufschlag, auf zwei Stellen aufgerundet."""
    return math.ceil(AUFSCHLAG / p * 100 - 1e-9) / 100


def pause(w):
    """Mindestquoten für die Pause bei 0:0: (Über 1,5 Tore, asiatisch Über 1). None, wenn der Markt fehlt."""
    if "Pause2" not in w:
        return None
    p2, p0 = w["Pause2"], w["Pause0"]
    return mindest(p2), math.ceil((1 + p0 / p2) * AUFSCHLAG * 100 - 1e-9) / 100


def treffer(markt, gh, ga, hth, hta):
    return {"Über 2,5": gh + ga > 2, "Unter 2,5": gh + ga < 3, "1. Halbzeit: Tor": hth + hta > 0, "1X": gh >= ga, "X2": gh <= ga}[markt]
