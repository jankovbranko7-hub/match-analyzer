#!/usr/bin/env python3
"""System E – Verbesserungssuche (30.11.2026, Wunsch des Nutzers: „dein Wissen einsetzen“).

Frage: Lässt sich aus den Zahlen der FootyStats-Seite – und aus weiteren Zahlen derselben Daten (xG, Schüsse aufs Tor,
Stärke-Rangliste über mehrere Spielzeiten, „Glück“ = Tore minus xG) – etwas bauen, das die Quote schlägt?

Aufbau (festgelegt VOR dem Blick auf die Ergebnisse):
  - Drei Zeiträume: A1 = 2020/21–2022/23 (Suchen), A2 = 2023/24–2024/25 (erstes Nachprüfen), B = 2025/26–2026/27 (zweites
    Nachprüfen). Ein Befund zählt nur, wenn er in A2 UND B in dieselbe Richtung zeigt wie in A1.
  - Alle Zahlen eines Teams nur aus Ligaspielen VOR dem Spiel (laufende Saison; die Stärke-Rangliste „Elo“ läuft über die
    Spielzeiten weiter). Jedes Team mindestens 5 Spiele am Spielort.
  - „Markt“ = Wahrscheinlichkeit aus den Quoten ohne Marge (Potenz-Umrechnung).
  - Teil 1 Preis-Karte: Was kostet welche Wette in welcher Wahrscheinlichkeits-Zone?
  - Teil 2 Wissen neben dem Markt: Rechnung „Ergebnis ~ Markt (+ Zahlen)“ – eingestellt auf A1, geprüft auf A2 und B;
    Maß: Log-Verlust (kleiner = besser) und der Ertrag der Wetten, die die Rechnung als „Quote zu hoch“ anzeigt.
  - Teil 3 Einzelne Vermutungen aus dem Fachwissen (Glück, xG-Stärke, Ausgeglichenheit, …) als einfache Filter.

Aufruf:  python3 werkzeuge/e_suche.py --cache <Ordner>          (braucht numpy; Cache mit den erweiterten Feldern)
"""
import argparse
import collections
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e_daten as ed  # noqa: E402
from e_regeln import ohne_marge  # noqa: E402

P = print
PERN = ("A1", "A2", "B")
PERNAME = {"A1": "A1 2020/21–2022/23", "A2": "A2 2023/24–2024/25", "B": "B 2025/26–2026/27"}


def per(s):
    return "A1" if s <= 2 else "A2" if s <= 4 else "B"


# ------------------------------------------------------------------ Daten
def _m(l, f):
    return sum(f(x) for x in l) / len(l) if l else float("nan")


def zeilen(cache):
    sp = [m for m in ed.alle(cache) if m["status"] == "complete"]
    runden = collections.Counter((m["liga"], m["saison"], m["roundID"]) for m in sp)
    hist = collections.defaultdict(list)
    elo = {}
    liga_elo = collections.defaultdict(dict)
    out = []
    for m in sp:
        if runden[(m["liga"], m["saison"], m["roundID"])] < 10:
            continue
        L = m["liga"]
        for t in (m["homeID"], m["awayID"]):
            if t not in liga_elo[L]:
                v = sorted(liga_elo[L].values())
                liga_elo[L][t] = v[len(v) // 4] if len(v) >= 8 else 1500.0      # Neuling: unteres Viertel der Liga
        eh, ea = liga_elo[L][m["homeID"]], liga_elo[L][m["awayID"]]
        H, A = hist[(L, m["saison"], m["homeID"])], hist[(L, m["saison"], m["awayID"])]
        hh, aa = [x for x in H if x["heim"]], [x for x in A if not x["heim"]]
        gh, ga = m["homeGoalCount"], m["awayGoalCount"]
        if len(hh) >= 5 and len(aa) >= 5:
            Hx, Ax = [x for x in H if x["xf"] > 0 and x["xa"] > 0], [x for x in A if x["xf"] > 0 and x["xa"] > 0]
            Hs, As = [x for x in H if x["sf"] + x["sa"] > 0], [x for x in A if x["sf"] + x["sa"] > 0]
            pts = lambda l: _m(l, lambda x: 3 if x["gf"] > x["ga"] else 1 if x["gf"] == x["ga"] else 0)  # noqa: E731
            z = dict(m=m, per=per(m["saison"]), gh=gh, ga=ga, nH=len(H), nA=len(A),
                     # Zahlen der Seite (am Spielort)
                     ppgH=pts(hh), ppgA=pts(aa),
                     btts=(_m(hh, lambda x: x["gf"] > 0 and x["ga"] > 0) + _m(aa, lambda x: x["gf"] > 0 and x["ga"] > 0)) / 2,
                     o25=(_m(hh, lambda x: x["gf"] + x["ga"] > 2) + _m(aa, lambda x: x["gf"] + x["ga"] > 2)) / 2,
                     avg=(_m(hh, lambda x: x["gf"] + x["ga"]) + _m(aa, lambda x: x["gf"] + x["ga"])) / 2,
                     gegH=_m(hh, lambda x: x["ga"]), gegA=_m(aa, lambda x: x["ga"]),
                     torH=_m(hh, lambda x: x["gf"]), torA=_m(aa, lambda x: x["gf"]),
                     # Wissen: ganze Saison, xG, Schüsse aufs Tor, Stärke-Rangliste, letzte 5
                     ppgH_all=pts(H), ppgA_all=pts(A),
                     gdH=_m(H, lambda x: x["gf"] - x["ga"]), gdA=_m(A, lambda x: x["gf"] - x["ga"]),
                     gfH=_m(H, lambda x: x["gf"]), gaH=_m(H, lambda x: x["ga"]), gfA=_m(A, lambda x: x["gf"]), gaA=_m(A, lambda x: x["ga"]),
                     f5H=pts(H[-5:]), f5A=pts(A[-5:]), elo=eh - ea, nx=min(len(Hx), len(Ax)), ns=min(len(Hs), len(As)))
            if z["nx"] >= 5:
                z.update(xfH=_m(Hx, lambda x: x["xf"]), xaH=_m(Hx, lambda x: x["xa"]), xfA=_m(Ax, lambda x: x["xf"]), xaA=_m(Ax, lambda x: x["xa"]),
                         glH=_m(Hx, lambda x: (x["gf"] - x["ga"]) - (x["xf"] - x["xa"])), glA=_m(Ax, lambda x: (x["gf"] - x["ga"]) - (x["xf"] - x["xa"])))
            if z["ns"] >= 5:
                z.update(sdH=_m(Hs, lambda x: x["sf"] - x["sa"]), sdA=_m(As, lambda x: x["sf"] - x["sa"]))
            out.append(z)
        # nachtragen
        xh, xa = m.get("team_a_xg") or 0, m.get("team_b_xg") or 0
        sh, sa = max(m.get("team_a_shotsOnTarget") or 0, 0), max(m.get("team_b_shotsOnTarget") or 0, 0)
        H.append(dict(heim=True, gf=gh, ga=ga, xf=xh, xa=xa, sf=sh, sa=sa))
        A.append(dict(heim=False, gf=ga, ga=gh, xf=xa, xa=xh, sf=sa, sa=sh))
        erw = 1 / (1 + 10 ** (-(eh + 60 - ea) / 400))
        d = abs(gh - ga)
        k = 20 * (1 if d <= 1 else 1.5 if d == 2 else 1.75 + (d - 3) / 8)
        s = 1 if gh > ga else 0.5 if gh == ga else 0
        liga_elo[L][m["homeID"]] = eh + k * (s - erw)
        liga_elo[L][m["awayID"]] = ea - k * (s - erw)
    return out


# Märkte: Name → (Quotenfelder der Gruppe, Index der Seite, Treffer)
MAERKTE = {
    "Heimsieg": (("odds_ft_1", "odds_ft_x", "odds_ft_2"), 0, lambda h, a: h > a),
    "Remis": (("odds_ft_1", "odds_ft_x", "odds_ft_2"), 1, lambda h, a: h == a),
    "Auswärtssieg": (("odds_ft_1", "odds_ft_x", "odds_ft_2"), 2, lambda h, a: h < a),
    "Über 2,5": (("odds_ft_over25", "odds_ft_under25"), 0, lambda h, a: h + a > 2),
    "Unter 2,5": (("odds_ft_over25", "odds_ft_under25"), 1, lambda h, a: h + a < 3),
    "Beide treffen – Ja": (("odds_btts_yes", "odds_btts_no"), 0, lambda h, a: h > 0 and a > 0),
    "Beide treffen – Nein": (("odds_btts_yes", "odds_btts_no"), 1, lambda h, a: h == 0 or a == 0),
    "Über 1,5": (("odds_ft_over15", "odds_ft_under15"), 0, lambda h, a: h + a > 1),
    "Über 3,5": (("odds_ft_over35", "odds_ft_under35"), 0, lambda h, a: h + a > 3),
    "Unter 3,5": (("odds_ft_over35", "odds_ft_under35"), 1, lambda h, a: h + a < 4),
}


def markt(z, name):
    """(Quote, Markt-Wahrscheinlichkeit, Treffer 0/1) oder None."""
    felder, i, f = MAERKTE[name]
    c = z.setdefault("_pm", {})
    if felder not in c:
        q = [z["m"].get(x) or 0 for x in felder]
        pm = ohne_marge(*q)
        c[felder] = (q, pm) if pm and sum(1 / x for x in q) <= 1.25 else None     # unvollständig oder unglaubwürdige Marge
    if c[felder] is None:
        return None
    q, pm = c[felder]
    return q[i], pm[i], int(f(z["gh"], z["ga"]))


def kennz(w):
    """w: Liste (Treffer, Markt, Quote) → n, Treffer, Markt, Lücke, ±, Ertrag, ±"""
    n = len(w)
    hit, mk = sum(x[0] for x in w) / n, sum(x[1] for x in w) / n
    se = math.sqrt(sum(x[1] * (1 - x[1]) for x in w)) / n
    r = [x[2] * x[0] - 1 for x in w]
    mr = sum(r) / n
    sd = math.sqrt(sum((y - mr) ** 2 for y in r) / n) / math.sqrt(n)
    return n, hit, mk, hit - mk, 2 * se, mr, 2 * sd


def kurz(w, mind=40):
    if len(w) < mind:
        return f"zu wenige ({len(w)})"
    n, hit, mk, lu, se, mr, sd = kennz(w)
    return f"{n} · Treffer {100 * hit:.1f} % · Markt {100 * mk:.1f} % · Lücke {100 * lu:+.1f} (±{100 * se:.1f}){'*' if abs(lu) > se else ''} · Ertrag {100 * mr:+.1f} % (±{100 * sd:.1f})"


def drei(titel, Z, name, filt=lambda z: True, q_min=None, q_max=None):
    """Eine Wette in allen Spielen, die `filt` erfüllen – Kennzahlen je Zeitraum."""
    P(f"- **{titel}**")
    erg = {}
    for p in PERN:
        w = []
        for z in Z:
            if z["per"] != p or not filt(z):
                continue
            x = markt(z, name)
            if x and (q_min is None or x[0] >= q_min - 1e-9) and (q_max is None or x[0] < q_max):
                w.append((x[2], x[1], x[0]))
        erg[p] = w
        P(f"  - {PERNAME[p]}: {kurz(w)}")
    return erg


# ------------------------------------------------------------------ Rechnung
def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def fit(X, y, ridge=1e-4):
    X1 = np.column_stack([np.ones(len(X)), X])
    b = np.zeros(X1.shape[1])
    R = ridge * np.eye(X1.shape[1]) * len(y)
    R[0, 0] = 0
    for _ in range(40):
        p = 1 / (1 + np.exp(-X1 @ b))
        g = X1.T @ (y - p) - R @ b
        Hm = (X1 * (p * (1 - p))[:, None]).T @ X1 + R
        s = np.linalg.solve(Hm, g)
        b = b + s
        if np.max(np.abs(s)) < 1e-8:
            break
    return b, np.sqrt(np.diag(np.linalg.inv(Hm)))


def vorhersage(b, X):
    return 1 / (1 + np.exp(-(np.column_stack([np.ones(len(X)), X]) @ b)))


def logverlust(p, y):
    p = np.clip(p, 1e-9, 1 - 1e-9)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def rechnung(Z, name, merkmale, titel, kanten=(0.0, 0.03, 0.06)):
    """Ergebnis ~ logit(Markt) + Merkmale. Eingestellt auf A1 (und auf A1+A2 für B), geprüft auf A2 und B."""
    rows = []
    for z in Z:
        x = markt(z, name)
        if not x:
            continue
        try:
            f = [fn(z) for _, fn in merkmale]
        except KeyError:
            continue
        if any(v != v for v in f):
            continue
        rows.append((z["per"], x[0], x[1], x[2], f))
    if not rows:
        return
    pe = np.array([r[0] for r in rows])
    q = np.array([r[1] for r in rows])
    pm = np.array([r[2] for r in rows])
    y = np.array([r[3] for r in rows], dtype=float)
    F = np.array([r[4] for r in rows], dtype=float).reshape(len(rows), -1)
    a1 = pe == "A1"
    mu, sd = F[a1].mean(0), F[a1].std(0) + 1e-9
    Fz = (F - mu) / sd
    X0 = logit(pm)[:, None]
    X1 = np.column_stack([X0, Fz])
    P(f"- **{titel}** ({name}; Spiele A1 {int(a1.sum())}, A2 {int((pe == 'A2').sum())}, B {int((pe == 'B').sum())})")
    # Vorzeichen und Gewicht je Zeitraum
    for p in PERN:
        b, se = fit(X1[pe == p], y[pe == p])
        P(f"  - Gewichte {p}: Markt {b[1]:.2f} · " + " · ".join(
            f"{n} {b[i + 2]:+.3f}{'*' if abs(b[i + 2]) > 2 * se[i + 2] else ''}" for i, (n, _) in enumerate(merkmale)))
    for train, test in ((("A1",), "A2"), (("A1",), "B"), (("A1", "A2"), "B")):
        tr, te = np.isin(pe, train), pe == test
        b0, _ = fit(X0[tr], y[tr])
        b1, _ = fit(X1[tr], y[tr])
        p0, p1 = vorhersage(b0, X0[te]), vorhersage(b1, X1[te])
        l0, l1 = logverlust(p0, y[te]), logverlust(p1, y[te])
        t = f"  - eingestellt auf {'+'.join(train)}, geprüft auf {test}: Log-Verlust Markt allein {l0:.4f} → mit Zahlen {l1:.4f} ({'besser' if l1 < l0 else 'schlechter'} um {abs(l0 - l1):.4f})"
        for k in kanten:
            wahl = p1 * q[te] - 1 > k
            n = int(wahl.sum())
            if n < 40:
                t += f" · Kante >{100 * k:.0f} %: zu wenige ({n})"
                continue
            r = y[te][wahl] * q[te][wahl] - 1
            t += f" · Kante >{100 * k:.0f} %: {n} Wetten, Ertrag {100 * r.mean():+.1f} % (±{200 * r.std() / math.sqrt(n):.1f})"
        P(t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--teil", default="1234")
    arg = ap.parse_args()
    Z = zeilen(arg.cache)
    P("## Verbesserungssuche System E")
    P(f"- Spiele mit mindestens 5 Spielen je Team am Spielort: {len(Z)} (" + ", ".join(f"{p} {sum(z['per'] == p for z in Z)}" for p in PERN)
      + f") · davon mit xG beider Teams (≥ 5 Spiele): {sum(1 for z in Z if 'xfH' in z)} · mit Schüssen aufs Tor: {sum(1 for z in Z if 'sdH' in z)}")

    if "1" in arg.teil:
        P("\n### Teil 1 · Preis-Karte: Ertrag je Einsatz nach Markt und Wahrscheinlichkeit laut Markt")
        P("Jede Zeile: dieselbe Wette blind in allen Spielen der Zone. Zeigt, wo eine Wette am wenigsten kostet.")
        zonen = ((0.0, 0.2), (0.2, 0.3), (0.3, 0.4), (0.4, 0.5), (0.5, 0.6), (0.6, 0.7), (0.7, 0.8), (0.8, 1.01))
        for name in MAERKTE:
            P(f"- **{name}**")
            for lo, hi in zonen:
                t = []
                for p in PERN:
                    w = [(x[2], x[1], x[0]) for x in (markt(z, name) for z in Z if z["per"] == p) if x and lo <= x[1] < hi]
                    if len(w) >= 150:
                        n, hit, mk, lu, se, mr, sd = kennz(w)
                        t.append(f"{p} {100 * mr:+.1f} % (±{100 * sd:.1f}; {n})")
                if len(t) == 3:
                    P(f"  - Markt {100 * lo:.0f}–{100 * min(hi, 1):.0f} %: " + " · ".join(t))
        P("- **Marge je Liga** (Summe der Kehrwerte der Sieg-Quoten − 1, Mittel B) und Ertrag „Favorit blind“ (Sieg-Markt, Markt ≥ 60 %)")
        je = collections.defaultdict(list)
        for z in Z:
            q = [z["m"].get(f) or 0 for f in ("odds_ft_1", "odds_ft_x", "odds_ft_2")]
            if min(q) > 1:
                je[z["m"]["liga"]].append(sum(1 / x for x in q) - 1)
        rang = sorted(je, key=lambda l: sum(je[l]) / len(je[l]))
        drittel = {l: i * 3 // len(rang) for i, l in enumerate(rang)}
        P("  - Ligen mit der kleinsten Marge: " + ", ".join(f"{l} {100 * sum(je[l]) / len(je[l]):.1f} %" for l in rang[:8]))
        P("  - Ligen mit der größten Marge: " + ", ".join(f"{l} {100 * sum(je[l]) / len(je[l]):.1f} %" for l in rang[-5:]))
        for d, dn in enumerate(("Drittel mit kleiner Marge", "mittleres Drittel", "Drittel mit großer Marge")):
            for name in ("Heimsieg", "Auswärtssieg"):
                t = []
                for p in PERN:
                    w = [(x[2], x[1], x[0]) for z in Z if z["per"] == p and drittel[z["m"]["liga"]] == d for x in [markt(z, name)] if x and x[1] >= 0.6]
                    if len(w) >= 60:
                        n, hit, mk, lu, se, mr, sd = kennz(w)
                        t.append(f"{p} {100 * mr:+.1f} % (±{100 * sd:.1f}; {n})")
                P(f"  - {dn}, {name} als Favorit (Markt ≥ 60 %): " + " · ".join(t))

    seite_sieg = [("PPG-Abstand am Spielort", lambda z: z["ppgH"] - z["ppgA"])]
    wissen_sieg = [("PPG-Abstand Saison", lambda z: z["ppgH_all"] - z["ppgA_all"]), ("Tordifferenz", lambda z: z["gdH"] - z["gdA"]),
                   ("xG-Differenz", lambda z: (z["xfH"] - z["xaH"]) - (z["xfA"] - z["xaA"])), ("Glück", lambda z: z["glH"] - z["glA"]),
                   ("Schüsse aufs Tor", lambda z: z["sdH"] - z["sdA"]), ("Rangliste", lambda z: z["elo"]), ("letzte 5", lambda z: z["f5H"] - z["f5A"])]
    seite_tore = [("BTTS-Rang", lambda z: z["btts"]), ("Über-2,5-Rang", lambda z: z["o25"]), ("AVG Goals", lambda z: z["avg"]),
                  ("Gegentore Heim daheim", lambda z: z["gegH"]), ("Gegentore Gast auswärts", lambda z: z["gegA"])]
    wissen_tore = [("xG-Summe", lambda z: z["xfH"] + z["xaH"] + z["xfA"] + z["xaA"]), ("Tore-Summe Saison", lambda z: z["gfH"] + z["gaH"] + z["gfA"] + z["gaA"]),
                   ("schwächerer Angriff xG", lambda z: min(z["xfH"], z["xfA"])), ("stärkere Abwehr xG", lambda z: min(z["xaH"], z["xaA"])),
                   ("Tore über xG", lambda z: (z["gfH"] + z["gaH"] + z["gfA"] + z["gaA"]) - (z["xfH"] + z["xaH"] + z["xfA"] + z["xaA"])),
                   ("Stärke-Abstand", lambda z: abs(z["elo"]))]
    if "2" in arg.teil:
        P("\n### Teil 2 · Wissen neben dem Markt (Rechnung: Ergebnis ~ Markt + Zahlen)")
        P("„Gewichte“: Einfluss je Zahl neben dem Markt (* = größer als 2 Standardfehler). „Kante“: Wetten, bei denen die Rechnung "
          "eine um so viel zu hohe Quote sieht – Ertrag zur FootyStats-Quote.")
        for name in ("Heimsieg", "Auswärtssieg", "Remis"):
            rechnung(Z, name, seite_sieg, "nur die Zahl der Seite")
            rechnung(Z, name, seite_sieg + wissen_sieg, "Zahl der Seite + Wissen (xG, Glück, Schüsse, Rangliste, Form)")
        for name in ("Über 2,5", "Beide treffen – Ja"):
            rechnung(Z, name, seite_tore, "nur die Zahlen der Seite")
            rechnung(Z, name, seite_tore + wissen_tore, "Zahlen der Seite + Wissen (xG-Summe, schwächerer Angriff, Tore über xG, Stärke-Abstand)")
        for name in ("Unter 2,5", "Beide treffen – Nein"):
            rechnung(Z, name, seite_tore + wissen_tore, "Zahlen der Seite + Wissen")

    if "3" in arg.teil:
        P("\n### Teil 3 · Einzelne Vermutungen als einfache Filter")
        X = [z for z in Z if "xfH" in z]
        P("**Sieg-Markt**")
        drei("Heimteam mit Pech (Tore weit unter xG: Glück ≤ −0,5 je Spiel) – Heimsieg", X, "Heimsieg", lambda z: z["glH"] <= -0.5)
        drei("Gast mit Pech (Glück ≤ −0,5) – Auswärtssieg", X, "Auswärtssieg", lambda z: z["glA"] <= -0.5)
        drei("Heimteam mit Glück (Glück ≥ +0,5) – gegen das Heimteam: Auswärtssieg", X, "Auswärtssieg", lambda z: z["glH"] >= 0.5)
        drei("Gast mit Glück (Glück ≥ +0,5) – gegen den Gast: Heimsieg", X, "Heimsieg", lambda z: z["glA"] >= 0.5)
        drei("xG-Stärke: Heimteam xG-Differenz ≥ +0,5, Gast ≤ −0,3 – Heimsieg", X, "Heimsieg", lambda z: z["xfH"] - z["xaH"] >= 0.5 and z["xfA"] - z["xaA"] <= -0.3)
        drei("… dasselbe und Quote ≥ 1,80", X, "Heimsieg", lambda z: z["xfH"] - z["xaH"] >= 0.5 and z["xfA"] - z["xaA"] <= -0.3, q_min=1.80)
        drei("xG-Stärke: Gast xG-Differenz ≥ +0,5, Heimteam ≤ −0,3 – Auswärtssieg", X, "Auswärtssieg", lambda z: z["xfA"] - z["xaA"] >= 0.5 and z["xfH"] - z["xaH"] <= -0.3)
        drei("Starkes Heimteam (PPG ≥ 2,00) UND xG-Differenz ≥ +0,5, Quote ≥ 1,80 – Heimsieg", X, "Heimsieg", lambda z: z["ppgH"] >= 2 and z["xfH"] - z["xaH"] >= 0.5, q_min=1.80)
        drei("Starkes Heimteam (PPG ≥ 2,00), aber xG-Differenz ≤ 0 („Schein-Stärke“), Quote ≥ 1,80 – Heimsieg", X, "Heimsieg", lambda z: z["ppgH"] >= 2 and z["xfH"] - z["xaH"] <= 0, q_min=1.80)
        drei("Hoher Favorit daheim (Markt ≥ 75 %) – Heimsieg", Z, "Heimsieg", lambda z: (markt(z, "Heimsieg") or (0, 0))[1] >= 0.75)
        drei("Hoher Favorit auswärts (Markt ≥ 65 %) – Auswärtssieg", Z, "Auswärtssieg", lambda z: (markt(z, "Auswärtssieg") or (0, 0))[1] >= 0.65)
        P("**Beide treffen**")
        drei("BTTS-Rang ≥ 65 % – Ja, Quote ≥ 1,80", Z, "Beide treffen – Ja", lambda z: z["btts"] >= 0.65 - 1e-9, q_min=1.80)
        drei("BTTS-Rang ≥ 65 % und schwächerer Angriff xG ≥ 1,20 – Ja, Quote ≥ 1,80", X, "Beide treffen – Ja", lambda z: z["btts"] >= 0.65 - 1e-9 and min(z["xfH"], z["xfA"]) >= 1.2, q_min=1.80)
        drei("schwächerer Angriff xG ≥ 1,40 und beide Abwehren xG gegen ≥ 1,30 – Ja, Quote ≥ 1,70", X, "Beide treffen – Ja", lambda z: min(z["xfH"], z["xfA"]) >= 1.4 and min(z["xaH"], z["xaA"]) >= 1.3, q_min=1.70)
        drei("Ja blind, Quote ≥ 2,00", Z, "Beide treffen – Ja", q_min=2.00)
        drei("Ja blind, Quote 1,80–2,00", Z, "Beide treffen – Ja", q_min=1.80, q_max=2.00)
        drei("Nein blind, Quote ≥ 2,00", Z, "Beide treffen – Nein", q_min=2.00)
        drei("Nein: ein Angriff schwach (xG ≤ 0,90) – Quote ≥ 1,70", X, "Beide treffen – Nein", lambda z: min(z["xfH"], z["xfA"]) <= 0.9, q_min=1.70)
        P("**Tore**")
        drei("AVG Goals ≥ 3,50 – Über 2,5, Quote ≥ 1,85", Z, "Über 2,5", lambda z: z["avg"] >= 3.5 - 1e-9, q_min=1.85)
        drei("xG-Summe hoch (≥ 6,4 = je Team-Spiel 3,2) – Über 2,5, Quote ≥ 1,85", X, "Über 2,5", lambda z: z["xfH"] + z["xaH"] + z["xfA"] + z["xaA"] >= 6.4, q_min=1.85)
        drei("Tore weit über xG (≥ +1,0 in der Summe) – dagegen: Unter 2,5, Quote ≥ 1,85", X, "Unter 2,5", lambda z: (z["gfH"] + z["gaH"] + z["gfA"] + z["gaA"]) - (z["xfH"] + z["xaH"] + z["xfA"] + z["xaA"]) >= 1.0, q_min=1.85)
        drei("Tore weit unter xG (≤ −1,0) – dafür: Über 2,5, Quote ≥ 1,85", X, "Über 2,5", lambda z: (z["gfH"] + z["gaH"] + z["gfA"] + z["gaA"]) - (z["xfH"] + z["xaH"] + z["xfA"] + z["xaA"]) <= -1.0, q_min=1.85)
        drei("Über 1,5 als hoher Favorit (Markt ≥ 80 %)", Z, "Über 1,5", lambda z: (markt(z, "Über 1,5") or (0, 0))[1] >= 0.80)
        drei("Unter 3,5 als hoher Favorit (Markt ≥ 78 %)", Z, "Unter 3,5", lambda z: (markt(z, "Unter 3,5") or (0, 0))[1] >= 0.78)

    if "4" in arg.teil:
        X = [z for z in Z if "xfH" in z]
        ja = "Beide treffen – Ja"
        P("\n### Teil 4 · Stabilität der Stellen, die in Teil 3 in allen drei Zeiträumen hielten")
        P("Festgelegt vor diesem Lauf: Die Kern-Regel bleibt bei den Zahlen aus Teil 3 (BTTS-Rang ≥ 65 %, schwächerer Angriff xG ≥ 1,20, "
          "Quote ≥ 1,80). Die Nachbarn zeigen nur, ob das Ergebnis an einer einzelnen Schwelle hängt.")

        def wetten(filt, name=ja, q_min=1.80, q_max=None, Zs=X):
            out = []
            for z in Zs:
                if not filt(z):
                    continue
                x = markt(z, name)
                if x and x[0] >= q_min - 1e-9 and (q_max is None or x[0] < q_max):
                    out.append((x[2], x[1], x[0], z))
            return out

        def zeile3(titel, w):
            t = []
            for p in PERN:
                v = [x for x in w if x[3]["per"] == p]
                if len(v) < 40:
                    t.append(f"{p} zu wenige ({len(v)})")
                    continue
                n, hit, mk, lu, se, mr, sd = kennz(v)
                t.append(f"{p} {100 * mr:+.1f} % (±{100 * sd:.0f}; {n}; Lücke {100 * lu:+.1f}{'*' if abs(lu) > se else ''})")
            n, hit, mk, lu, se, mr, sd = kennz(w)
            P(f"  - {titel}: " + " · ".join(t) + f" · **zusammen {100 * mr:+.1f} % (±{100 * sd:.1f}; {n}; Lücke {100 * lu:+.1f} ±{100 * se:.1f})**")

        kern = lambda z: z["btts"] >= 0.65 - 1e-9 and min(z["xfH"], z["xfA"]) >= 1.2  # noqa: E731
        K = wetten(kern)
        P("- **Kern-Regel „Beide treffen – Ja“: BTTS-Rang ≥ 65 %, schwächerer Angriff xG ≥ 1,20, Quote ≥ 1,80**")
        zeile3("wie festgelegt", K)
        P("  - je Spielzeit: " + " · ".join(
            f"{ed.JAHRNAME[s]}: {100 * kennz(v)[5]:+.1f} % ({len(v)})" if len(v) >= 20 else f"{ed.JAHRNAME[s]}: ({len(v)})"
            for s in range(7) for v in [[x for x in K if x[3]['m']['saison'] == s]]))
        je = collections.defaultdict(list)
        for x in K:
            je[x[3]["m"]["liga"]].append(x)
        gr = [l for l in je if len(je[l]) >= 25]
        P(f"  - je Liga (mindestens 25 Wetten): {len(gr)} Ligen, davon im Plus {sum(1 for l in gr if kennz(je[l])[5] > 0)} · "
          + " · ".join(f"{l} {100 * kennz(je[l])[5]:+.0f} % ({len(je[l])})" for l in sorted(gr, key=lambda l: -len(je[l]))[:12]))
        rng = np.random.default_rng(7)
        r = np.array([x[2] * x[0] - 1 for x in K])
        bs = np.sort([r[rng.integers(0, len(r), len(r))].mean() for _ in range(4000)])
        P(f"  - Zufallsprobe (4000-mal neu gezogen): Ertrag zusammen zwischen {100 * bs[100]:+.1f} % und {100 * bs[3900]:+.1f} % (95 %); Anteil der Züge im Plus {100 * (bs > 0).mean():.0f} %")
        P(f"  - Wetten je Jahr: rund {len(K) / 6.4:.0f} · mittlere Quote {sum(x[2] for x in K) / len(K):.2f} · Treffer {100 * sum(x[0] for x in K) / len(K):.1f} % · "
          f"nötige Quote für die Null {len(K) / sum(x[0] for x in K):.2f}")
        P("- **Nachbarn der Kern-Regel** (eine Schwelle verändert, die anderen wie festgelegt)")
        for g in (1.0, 1.1, 1.3, 1.4):
            zeile3(f"schwächerer Angriff xG ≥ {g:.2f}", wetten(lambda z, g=g: z["btts"] >= 0.65 - 1e-9 and min(z["xfH"], z["xfA"]) >= g))
        for b in (0.55, 0.60, 0.70):
            zeile3(f"BTTS-Rang ≥ {100 * b:.0f} %", wetten(lambda z, b=b: z["btts"] >= b - 1e-9 and min(z["xfH"], z["xfA"]) >= 1.2))
        for q in (1.70, 1.75, 1.85, 1.90):
            zeile3(f"Quote ≥ {q:.2f}", wetten(kern, q_min=q))
        zeile3("Quote 1,80 bis unter 1,95", wetten(kern, q_max=1.95))
        zeile3("Quote ab 1,95", wetten(kern, q_min=1.95))
        zeile3("ohne BTTS-Rang (nur schwächerer Angriff xG ≥ 1,20, Quote ≥ 1,80)", wetten(lambda z: min(z["xfH"], z["xfA"]) >= 1.2))
        zeile3("ohne xG (nur BTTS-Rang ≥ 65 %, Quote ≥ 1,80)", wetten(lambda z: z["btts"] >= 0.65 - 1e-9, Zs=Z))
        zeile3("Gegenprobe: BTTS-Rang ≥ 65 %, aber schwächerer Angriff xG UNTER 1,20", wetten(lambda z: z["btts"] >= 0.65 - 1e-9 and min(z["xfH"], z["xfA"]) < 1.2))
        zeile3("statt xG: schwächerer Angriff TORE je Spiel ≥ 1,20", wetten(lambda z: z["btts"] >= 0.65 - 1e-9 and min(z["gfH"], z["gfA"]) >= 1.2))
        zeile3("Kern-Regel und zusätzlich Über-2,5-Rang ≥ 65 % (PDF)", wetten(lambda z: kern(z) and z["o25"] >= 0.65 - 1e-9))
        zeile3("Kern-Regel und beide kassieren am Spielort ≥ 1,50 (PDF)", wetten(lambda z: kern(z) and min(z["gegH"], z["gegA"]) >= 1.5 - 1e-9))
        zeile3("Kern-Regel, jedes Team mindestens 10 Saisonspiele", wetten(lambda z: kern(z) and min(z["nH"], z["nA"]) >= 10))

        P("- **Regel 1 (Starkes Heimteam, PPG daheim ≥ 2,00, Quote ≥ 1,80, ohne Widerspruch) nach xG-Differenz des Heimteams**")
        def r1(z):
            a, b = markt(z, "Heimsieg"), markt(z, "Auswärtssieg")
            return bool(a) and z["ppgH"] >= 2 - 1e-9 and not (z["ppgA"] >= 2 - 1e-9 and b[0] >= 1.80 - 1e-9)
        sieg = lambda f, **k: wetten(lambda z: r1(z) and f(z), name="Heimsieg", **k)  # noqa: E731
        zeile3("alle (mit xG-Daten)", sieg(lambda z: True))
        zeile3("xG-Differenz ≤ 0 („Schein-Stärke“)", sieg(lambda z: z["xfH"] - z["xaH"] <= 0))
        zeile3("xG-Differenz > 0", sieg(lambda z: z["xfH"] - z["xaH"] > 0))
        zeile3("xG-Differenz ≥ +0,25", sieg(lambda z: z["xfH"] - z["xaH"] >= 0.25))
        zeile3("xG-Differenz ≥ +0,50", sieg(lambda z: z["xfH"] - z["xaH"] >= 0.5))
        zeile3("xG-Differenz > 0 und Gast xG-Differenz < 0", sieg(lambda z: z["xfH"] - z["xaH"] > 0 and z["xfA"] - z["xaA"] < 0))
        zeile3("xG-Differenz > 0, Quote 1,80 bis unter 2,20", sieg(lambda z: z["xfH"] - z["xaH"] > 0, q_max=2.20))
        P("  - xG-Differenz > 0 je Spielzeit: " + " · ".join(
            f"{ed.JAHRNAME[s_]}: {100 * kennz(v)[5]:+.1f} % ({len(v)})" for s_ in range(7)
            for v in [[x for x in sieg(lambda z: z["xfH"] - z["xaH"] > 0) if x[3]['m']['saison'] == s_]] if len(v) >= 20))
        P("- **Regel 2 (Starkes Auswärtsteam, PPG auswärts ≥ 2,00, Quote ≥ 1,80, ohne Widerspruch) nach xG-Differenz des Gastes**")
        def r2(z):
            a, b = markt(z, "Auswärtssieg"), markt(z, "Heimsieg")
            return bool(a) and z["ppgA"] >= 2 - 1e-9 and not (z["ppgH"] >= 2 - 1e-9 and b[0] >= 1.80 - 1e-9)
        gast = lambda f, **k: wetten(lambda z: r2(z) and f(z), name="Auswärtssieg", **k)  # noqa: E731
        zeile3("alle (mit xG-Daten)", gast(lambda z: True))
        zeile3("xG-Differenz ≤ 0 („Schein-Stärke“)", gast(lambda z: z["xfA"] - z["xaA"] <= 0))
        zeile3("xG-Differenz > 0", gast(lambda z: z["xfA"] - z["xaA"] > 0))
        zeile3("xG-Differenz > 0, Quote 1,80 bis unter 2,20", gast(lambda z: z["xfA"] - z["xaA"] > 0, q_max=2.20))
        zeile3("xG-Differenz > 0, Quote unter 3,00", gast(lambda z: z["xfA"] - z["xaA"] > 0, q_max=3.0))
        P("- **Regel 1 mit xG-Differenz > 0 nach Quote**")
        zeile3("Quote 2,20 bis unter 3,00", sieg(lambda z: z["xfH"] - z["xaH"] > 0, q_min=2.20, q_max=3.0))
        zeile3("Quote ab 3,00", sieg(lambda z: z["xfH"] - z["xaH"] > 0, q_min=3.0))
        zeile3("Quote unter 3,00", sieg(lambda z: z["xfH"] - z["xaH"] > 0, q_max=3.0))
        P("- **Heimfavorit mit xG-Stärke (jede Quote): Heimteam xG-Differenz ≥ a, Gast ≤ b – Heimsieg**")
        for a_, b_ in ((0.3, 0.0), (0.5, -0.3), (0.5, 0.0), (0.7, -0.3), (0.7, -0.5)):
            zeile3(f"Heim ≥ {a_:+.1f}, Gast ≤ {b_:+.1f}", wetten(lambda z, a_=a_, b_=b_: z["xfH"] - z["xaH"] >= a_ and z["xfA"] - z["xaA"] <= b_, name="Heimsieg", q_min=1.01))
        zeile3("Heim ≥ +0,5, Gast ≤ −0,3, Quote ≥ 1,25", wetten(lambda z: z["xfH"] - z["xaH"] >= 0.5 and z["xfA"] - z["xaA"] <= -0.3, name="Heimsieg", q_min=1.25))


if __name__ == "__main__":
    main()
