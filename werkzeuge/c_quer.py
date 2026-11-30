#!/usr/bin/env python3
"""Quermarkt-Test (Forschung, 30.11.2026 – Auftrag des Nutzers: „den Weg finden, den nicht alle gehen“).

Idee: nicht Teams gegen die Quote lesen, sondern **die Quoten gegeneinander**. Die Hauptmärkte (Sieg/Remis/Sieg und Über/Unter
2,5) sind die am schärfsten bepreisten. Aus ihnen folgt für jedes Spiel ein Torbild (erwartete Tore Heim und Gast), und daraus,
was die Nebenmärkte kosten müssten: Beide treffen, Über/Unter 1,5 und 3,5, Remis, zu null, Sieg zu null, Tor in der 1. Halbzeit.
Frage: Wenn ein Nebenmarkt von diesem Torbild abweicht – hat dann das Torbild recht (Lücke zum Preis, Ertrag)?

Rechnung je Spiel (nur aus Quoten, keine Team-Statistik):
  1. Markt-Wahrscheinlichkeiten ohne Marge (Potenz-Umrechnung) für Sieg/Remis/Sieg und Über/Unter 2,5.
  2. Torbild: Tore gesamt μ so, dass „über 2,5“ stimmt; Aufteilung Heim/Gast so, dass „Heimsieg minus Auswärtssieg“ stimmt
     (zwei unabhängige Poisson-Verteilungen).
  3. Daraus die Wahrscheinlichkeit jedes Nebenmarkts („Torbild“). Tor in der 1. Halbzeit: 1 − exp(−c·μ), c aus Zeitraum A1.
  4. Quer-Signal d = logit(Torbild) − logit(Markt des Nebenmarkts). Weil die einfache Rechnung je Markt eine feste Schieflage
     hat, zählt nicht die Höhe von d, sondern die Rangfolge: Fünftel-Grenzen aus Zeitraum A1.

Geprüft je Nebenmarkt und Seite – **festgelegt vor dem Lauf:**
  - Gewicht des Quer-Signals neben dem Markt (Logit-Rechnung „Ergebnis aus Markt und d“), je Zeitraum getrennt geschätzt;
  - Fünftel nach d (Grenzen aus A1): Treffer, Markt, Lücke, Ertrag in A1 | A2 | B;
  - Spielregel 1: nur das oberste Fünftel spielen; Spielregel 2: Rechnung aus A1 (für B aus A1+A2) sagt „Quote mindestens 3 % zu
    hoch“. Ein Befund zählt nur, wenn er in allen drei Zeiträumen in dieselbe Richtung zeigt.
  - Vermutung vorab (aus `system-e/verbesserungssuche-2026-11-30.md`: „Ja“ trifft bei hoher Quote öfter, als die Quote sagt):
    Am ehesten trägt das Quer-Signal bei „Beide treffen – Ja“.

Daten: Cache im Format von `e_daten.py` (Branch `system-e`), FootyStats `league-matches`, 46 Vereinsligen, 2020/21 bis heute.
Zeiträume: A1 2020/21–2022/23 · A2 2023/24–2024/25 · B 2025/26–2026/27. ± = 2 Standardfehler; * = über der Zufallsgrenze.
**Wichtige Grenze:** FootyStats nennt weder Anbieter noch Zeitpunkt der Quoten. Stammen Haupt- und Nebenmarkt nicht vom selben
Zeitpunkt, kann ein Vorteil im Rückblick entstehen, den es am Schalter nie gab. Ein Fund hier ist ein Hinweis, kein Nachweis.

Aufruf:  python3 -I werkzeuge/c_quer.py --cache <Ordner>
Ändert keine Regel und kein System. Im Sports-Mole-Check bleiben Quoten für die Tippwahl ausgeschlossen.
"""
import argparse
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b_torsaetze as bt  # noqa: E402

P = print
K = 14
FAKT = np.array([math.factorial(i) for i in range(K)], dtype=float)
PER = ("A1", "A2", "B")


def potenz(q):
    """q: (N, k) Quoten → Wahrscheinlichkeiten ohne Marge (Potenz-Umrechnung), NaN wenn unvollständig/unglaubwürdig."""
    q = np.asarray(q, dtype=float)
    ok = (q > 1).all(axis=1)
    inv = np.where(ok[:, None], 1 / np.where(q > 1, q, 2.0), 0.5)
    s = inv.sum(axis=1)
    ok &= s <= 1.25
    lo, hi = np.full(len(q), 0.5), np.full(len(q), 3.0)
    for _ in range(50):
        k = (lo + hi) / 2
        gross = (inv ** k[:, None]).sum(axis=1) > 1
        lo, hi = np.where(gross, k, lo), np.where(gross, hi, k)
    p = inv ** ((lo + hi) / 2)[:, None]
    p = np.where((s <= 1)[:, None], inv / s[:, None], p)
    p[~ok] = np.nan
    return p


def pmf(lam):
    i = np.arange(K)
    return np.exp(-lam[:, None]) * lam[:, None] ** i / FAKT


def sieg_diff(mu, de):
    """P(Heimsieg) − P(Auswärtssieg) und P(Remis) für Tore gesamt mu und Abstand de."""
    ph, pa = pmf((mu + de) / 2), pmf((mu - de) / 2)
    ca = np.cumsum(pa, axis=1)
    heimsieg = (ph[:, 1:] * ca[:, :-1]).sum(axis=1)
    remis = (ph * pa).sum(axis=1)
    return heimsieg - (1 - heimsieg - remis), remis


def torbild(p1x2, po25):
    n = len(po25)
    lo, hi = np.full(n, 0.3), np.full(n, 7.0)
    for _ in range(45):
        mu = (lo + hi) / 2
        zu_hoch = 1 - np.exp(-mu) * (1 + mu + mu * mu / 2) > po25
        lo, hi = np.where(zu_hoch, lo, mu), np.where(zu_hoch, mu, hi)
    mu = (lo + hi) / 2
    ziel = p1x2[:, 0] - p1x2[:, 2]
    lo, hi = -mu + 0.02, mu - 0.02
    for _ in range(45):
        de = (lo + hi) / 2
        zu_hoch = sieg_diff(mu, de)[0] > ziel
        lo, hi = np.where(zu_hoch, lo, de), np.where(zu_hoch, de, hi)
    return mu, (lo + hi) / 2


def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def fit(X, y):
    b = np.zeros(X.shape[1])
    for _ in range(30):
        p = 1 / (1 + np.exp(-X @ b))
        H = X.T @ (X * (p * (1 - p))[:, None]) + 1e-6 * np.eye(X.shape[1])
        b = b + np.linalg.solve(H, X.T @ (y - p))
    p = 1 / (1 + np.exp(-X @ b))
    se = np.sqrt(np.diag(np.linalg.inv(X.T @ (X * (p * (1 - p))[:, None]) + 1e-6 * np.eye(X.shape[1]))))
    return b, se


def kurz(y, pm, q, mind=40):
    n = len(y)
    if n < mind:
        return f"– ({n})"
    hit, mk = y.mean(), pm.mean()
    se = math.sqrt((pm * (1 - pm)).sum()) / n
    r = q * y - 1
    return (f"{100 * r.mean():+.1f} % (±{200 * r.std() / math.sqrt(n):.1f}; {n}) · Lücke {100 * (hit - mk):+.1f}"
            f"{'*' if abs(hit - mk) > 2 * se else ''}")


def pruefe(name, per, y, pm, q, pmod, vermerk=""):
    """Ein Nebenmarkt, eine Seite. y Ergebnis 0/1, pm Markt ohne Marge, q Quote, pmod Torbild."""
    ok = np.isfinite(pm) & np.isfinite(pmod) & (q > 1) & np.isfinite(y)
    per, y, pm, q, pmod = per[ok], y[ok], pm[ok], q[ok], pmod[ok]
    d = logit(pmod) - logit(pm)
    P(f"\n#### {name}{vermerk}")
    P(f"- Spiele: {len(y)} · blind: " + " | ".join(kurz(y[per == p], pm[per == p], q[per == p]) for p in PER))
    g = []
    for p in PER:
        m = per == p
        b, se = fit(np.column_stack([np.ones(m.sum()), logit(pm[m]), d[m]]), y[m])
        g.append(f"{b[2]:+.2f} (±{2 * se[2]:.2f}){'*' if abs(b[2]) > 2 * se[2] else ''}")
    P("- Gewicht des Quer-Signals neben dem Markt (0 = weiß nichts Zusätzliches): " + " | ".join(g))
    gr = np.quantile(d[per == "A1"], [0.2, 0.4, 0.6, 0.8])
    stufe = np.searchsorted(gr, d)
    for s, lab in enumerate(("unterstes Fünftel (Torbild am tiefsten unter dem Preis)", "2. Fünftel", "3. Fünftel", "4. Fünftel",
                             "oberstes Fünftel (Torbild am höchsten über dem Preis)")):
        P(f"  - {lab}: " + " | ".join(kurz(y[(per == p) & (stufe == s)], pm[(per == p) & (stufe == s)], q[(per == p) & (stufe == s)]) for p in PER))
    zehn = np.quantile(d[per == "A1"], 0.9)
    P("- Spielregel 1 – oberstes Zehntel: " + " | ".join(kurz(y[(per == p) & (d >= zehn)], pm[(per == p) & (d >= zehn)], q[(per == p) & (d >= zehn)]) for p in PER)
      + " → zusammen " + kurz(y[d >= zehn], pm[d >= zehn], q[d >= zehn]))
    # Spielregel 2: Rechnung aus früheren Zeiträumen
    t = []
    for lern, test in ((("A1",), "A2"), (("A1", "A2"), "B")):
        ml, mt = np.isin(per, lern), per == test
        b, _ = fit(np.column_stack([np.ones(ml.sum()), logit(pm[ml]), d[ml]]), y[ml])
        ph = 1 / (1 + np.exp(-(np.column_stack([np.ones(mt.sum()), logit(pm[mt]), d[mt]]) @ b)))
        w = ph * q[mt] >= 1.03
        t.append(f"{test}: " + kurz(y[mt][w], pm[mt][w], q[mt][w]))
    P("- Spielregel 2 – Rechnung aus den früheren Zeiträumen sagt „Quote mindestens 3 % zu hoch“: " + " | ".join(t))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    arg = ap.parse_args()
    sp = bt.alle(arg.cache)
    import collections
    runden = collections.Counter((m["liga"], m["saison"], m["roundID"]) for m in sp)
    sp = [m for m in sp if runden[(m["liga"], m["saison"], m["roundID"])] >= 10]
    f = lambda k: np.array([float(m.get(k) or 0) for m in sp])  # noqa: E731
    per = np.array([bt.per(m["saison"]) for m in sp])
    gh, ga = f("homeGoalCount"), f("awayGoalCount")
    p1x2 = potenz(np.column_stack([f("odds_ft_1"), f("odds_ft_x"), f("odds_ft_2")]))
    pou = potenz(np.column_stack([f("odds_ft_over25"), f("odds_ft_under25")]))
    ok = np.isfinite(p1x2[:, 0]) & np.isfinite(pou[:, 0])
    sp = [m for m, o in zip(sp, ok) if o]
    per, gh, ga, p1x2, pou = per[ok], gh[ok], ga[ok], p1x2[ok], pou[ok]
    f = lambda k: np.array([float(m.get(k) or 0) for m in sp])  # noqa: E731
    mu, de = torbild(p1x2, pou[:, 0])
    lh, la = (mu + de) / 2, (mu - de) / 2
    remis_mod = sieg_diff(mu, de)[1]
    P("## Quermarkt-Test: Nebenmärkte gegen das Torbild der Hauptmärkte")
    P(f"- Spiele mit Quoten für Sieg/Remis/Sieg und Über/Unter 2,5: {len(sp)} (A1 {(per == 'A1').sum()}, A2 {(per == 'A2').sum()}, B {(per == 'B').sum()})")
    P(f"- Torbild im Mittel: Tore gesamt {mu.mean():.2f} (tatsächlich {(gh + ga).mean():.2f}) · Heim {lh.mean():.2f} ({gh.mean():.2f}) · Gast {la.mean():.2f} ({ga.mean():.2f})")
    P("- je Zeile: Ertrag je Einsatz (± 2 Standardfehler; Wetten) · Lücke Treffer − Markt, A1 | A2 | B")

    def paar(fa, fb):
        p = potenz(np.column_stack([f(fa), f(fb)]))
        return p[:, 0], p[:, 1], f(fa), f(fb)

    P("\n### 1 · Beide treffen")
    pj, pn, qj, qn = paar("odds_btts_yes", "odds_btts_no")
    yj = ((gh > 0) & (ga > 0)).astype(float)
    mod = (1 - np.exp(-lh)) * (1 - np.exp(-la))
    pruefe("Beide treffen – Ja", per, yj, pj, qj, mod)
    pruefe("Beide treffen – Nein", per, 1 - yj, pn, qn, 1 - mod)
    hoch = qj >= 2.0
    pruefe("Beide treffen – Ja, nur Quote ab 2,00", per[hoch], yj[hoch], pj[hoch], qj[hoch], mod[hoch])

    P("\n### 2 · Über/Unter 1,5 und 3,5 (aus dem Torbild von Über/Unter 2,5)")
    for linie, feld, kum in ((1.5, "15", lambda m: np.exp(-m) * (1 + m)), (3.5, "35", lambda m: np.exp(-m) * (1 + m + m * m / 2 + m ** 3 / 6))):
        po, pu, qo, qu = paar(f"odds_ft_over{feld}", f"odds_ft_under{feld}")
        yo = (gh + ga > linie).astype(float)
        pruefe(f"Über {linie:.1f}".replace(".", ","), per, yo, po, qo, 1 - kum(mu))
        pruefe(f"Unter {linie:.1f}".replace(".", ","), per, 1 - yo, pu, qu, kum(mu))

    P("\n### 3 · Remis (aus Torzahl und Abstand)")
    pruefe("Remis", per, (gh == ga).astype(float), p1x2[:, 1], f("odds_ft_x"), remis_mod)

    P("\n### 4 · Zu null und Sieg zu null")
    for seite, feld, y, modp in (("Heimteam zu null – Ja", "a", (ga == 0).astype(float), np.exp(-la)),
                                 ("Gast zu null – Ja", "b", (gh == 0).astype(float), np.exp(-lh))):
        pjj, pnn, qjj, qnn = paar(f"odds_team_{feld}_cs_yes", f"odds_team_{feld}_cs_no")
        pruefe(seite, per, y, pjj, qjj, modp)
        pruefe(seite.replace("– Ja", "– Nein"), per, 1 - y, pnn, qnn, 1 - modp)
    for seite, feld, y, modp in (("Heimsieg zu null", "1", ((gh > 0) & (ga == 0)).astype(float), (1 - np.exp(-lh)) * np.exp(-la)),
                                 ("Auswärtssieg zu null", "2", ((ga > 0) & (gh == 0)).astype(float), np.exp(-lh) * (1 - np.exp(-la)))):
        q = f(f"odds_win_to_nil_{feld}")
        pm = np.where(q > 1, 1 / np.where(q > 1, q, 2) / 1.08, np.nan)       # kein Gegenmarkt: Marge pauschal 8 %
        pruefe(seite, per, y, pm, q, modp, " (kein Gegenmarkt – „Markt“ mit pauschal 8 % Marge)")

    P("\n### 5 · Tor in der 1. Halbzeit")
    ht = np.array([(m.get("ht_goals_team_a"), m.get("ht_goals_team_b")) for m in sp], dtype=object)
    hat = np.array([a is not None and b is not None and a >= 0 and b >= 0 for a, b in ht])
    yh = np.array([float((a or 0) + (b or 0) > 0) if h else np.nan for (a, b), h in zip(ht, hat)])
    a1 = (per == "A1") & hat
    c = min(np.arange(0.30, 0.60, 0.005), key=lambda c: -(yh[a1] * np.log(1 - np.exp(-c * mu[a1])) + (1 - yh[a1]) * (-c * mu[a1])).sum())
    P(f"- Anteil der Tore vor der Pause (aus A1 geschätzt): {c:.3f}")
    po, pu, qo, qu = paar("odds_1st_half_over05", "odds_1st_half_under05")
    pruefe("1. Halbzeit über 0,5", per, yh, po, qo, 1 - np.exp(-c * mu))
    pruefe("1. Halbzeit unter 0,5", per, 1 - yh, pu, qu, np.exp(-c * mu))


if __name__ == "__main__":
    main()
