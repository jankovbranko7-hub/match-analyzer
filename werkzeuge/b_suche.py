#!/usr/bin/env python3
"""Verbesserungssuche für den Sports-Mole-Check 1.5 an alten Spielen (Wunsch des Nutzers vom 28.11.2026: „tief graben“).

Fragt an gut 18.000 Ligaspielen mit Quoten: Welche Zahlen des Datenblatts sagen wirklich etwas vorher? Welche zählbaren
Regeln von 1.5 halten – nach Treffern UND am Preis? Ändert keine Regel; liefert nur Befunde.

Aufbau wie bei System C: Einstellen auf 2022/23–2024/25, Nachprüfen auf 2025/26 und 2026/27 (bis heute).
Aufruf:  python3 -I werkzeuge/b_suche.py --cache <Ordner>
"""
import argparse
import collections
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c_modell as cm  # noqa: E402

EIN, NACH = (1, 2, 3), (4, 5)
SIEG = ("Heimsieg", "Auswärtssieg")


def zeilen_bauen(sp, mindest=6):
    """Je beendetem Spiel mit Quoten: Kennzahlen beider Teams aus der laufenden Saison VOR dem Spiel."""
    hist = collections.defaultdict(list)   # (liga, saison, team) -> [(heim?, tore, gegentore, xg, xga)]
    out = []
    for m in sp:
        if not m["fertig"]:
            continue
        kh, ka = (m["liga"], m["saison"], m["h"]), (m["liga"], m["saison"], m["a"])
        H, A = hist[kh], hist[ka]
        pk = cm.markt_wkt(m["q"])
        if len(H) >= mindest and len(A) >= mindest and pk and m["saison"] >= 1:
            def k(sp_, heim):
                n = len(sp_)
                pkt = lambda s: sum(3 if x[1] > x[2] else 1 if x[1] == x[2] else 0 for x in s)
                l6 = sp_[-6:]
                ort = [x for x in sp_ if x[0] == heim]
                xs = [x for x in sp_ if x[3] > 0]
                return dict(
                    n=n, ppg=pkt(sp_) / n, td=sum(x[1] - x[2] for x in sp_) / n,
                    xd=(sum(x[3] - x[4] for x in xs) / len(xs)) if len(xs) >= 4 else sum(x[1] - x[2] for x in sp_) / n,
                    tore=sum(x[1] + x[2] for x in sp_) / n,
                    xtore=(sum(x[3] + x[4] for x in xs) / len(xs)) if len(xs) >= 4 else sum(x[1] + x[2] for x in sp_) / n,
                    p6=pkt(l6) / 6, td6=sum(x[1] - x[2] for x in l6) / 6,
                    ue6=sum(x[1] + x[2] > 2 for x in l6) / 6, bt6=sum(x[1] > 0 and x[2] > 0 for x in l6) / 6,
                    d3=sum(x[1] >= 3 for x in l6),
                    ue=sum(x[1] + x[2] > 2 for x in sp_) / n, bt=sum(x[1] > 0 and x[2] > 0 for x in sp_) / n,
                    ort=(pkt(ort) / len(ort)) if len(ort) >= 3 else pkt(sp_) / n,
                    trifft=sum(x[1] > 0 for x in sp_) / n, kassiert=sum(x[2] > 0 for x in sp_) / n)
            out.append(dict(m=m, H=k(H, True), A=k(A, False), pk=pk, y=cm.ausgang(m)))
        hist[kh].append((True, m["gh"], m["ga"], m["xh"], m["xa"]))
        hist[ka].append((False, m["ga"], m["gh"], m["xa"], m["xh"]))
    return out


def logit_fit(X, y, ridge=1e-3):
    """Logistische Regression (Newton), X ohne Konstante; gibt Gewichte inkl. Konstante zurück."""
    X = np.column_stack([np.ones(len(X)), X])
    w = np.zeros(X.shape[1])
    for _ in range(30):
        p = 1 / (1 + np.exp(-X @ w))
        g = X.T @ (p - y) + ridge * w
        Hm = (X * (p * (1 - p))[:, None]).T @ X + ridge * np.eye(X.shape[1])
        w -= np.linalg.solve(Hm, g)
    return w


def logit_p(w, X):
    return 1 / (1 + np.exp(-(np.column_stack([np.ones(len(X)), X]) @ w)))


def ll(p, y):
    p = np.clip(p, 1e-9, 1 - 1e-9)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def ertrag(g):
    if not g:
        return "– (0)"
    n = len(g); m = sum(g) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in g) / n)
    return f"{100 * m:+.1f} % je Einsatz ({n} Wetten, Treffer {100 * sum(x > 0 for x in g) / n:.0f} %; ±{200 * sd / math.sqrt(n):.1f})"


def gewinn(z, k):
    return (z["m"]["q"][k] - 1) if z["y"][k] else -1.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    arg = ap.parse_args()
    Z = zeilen_bauen(cm.alle_spiele(arg.cache))
    ein = [z for z in Z if z["m"]["saison"] in EIN]; nach = [z for z in Z if z["m"]["saison"] in NACH]
    P = print
    P("## Verbesserungssuche für den Sports-Mole-Check 1.5 – Befunde aus alten Spielen")
    P(f"- Spiele mit Quoten, beide Teams mit mindestens 6 Saisonspielen: Einstellen {len(ein)} · Nachprüfen {len(nach)}")
    P("- Alle Kennzahlen stammen aus der laufenden Saison vor dem jeweiligen Anpfiff. ± = grobe Schwankungsbreite.")

    def spalte(teil, f):
        return np.array([f(z) for z in teil], dtype=float)

    # ---------- 1. Sieg: welche Kennzahl sagt am meisten? ----------
    P("\n### 1 · Sieg-Richtung: Welche Zahl des Datenblatts sagt am meisten? (Heimsieg ja/nein, Fehlermaß auf den Nachprüf-Spielen, kleiner = besser)")
    kenn = {
        "Punkte je Spiel, Saison (Tabelle)": lambda z: z["H"]["ppg"] - z["A"]["ppg"],
        "Tordifferenz je Spiel, Saison": lambda z: z["H"]["td"] - z["A"]["td"],
        "xG-Differenz je Spiel, Saison": lambda z: z["H"]["xd"] - z["A"]["xd"],
        "Punkte der letzten 6": lambda z: z["H"]["p6"] - z["A"]["p6"],
        "Tordifferenz der letzten 6": lambda z: z["H"]["td6"] - z["A"]["td6"],
        "Bilanz am Spielort (Heim daheim / Gast auswärts)": lambda z: z["H"]["ort"] - z["A"]["ort"],
    }
    yh_e, yh_n = spalte(ein, lambda z: z["y"]["Heimsieg"]), spalte(nach, lambda z: z["y"]["Heimsieg"])
    P(f"- nur Grundwert (immer der Heimsieg-Anteil): {ll(np.full(len(nach), yh_e.mean()), yh_n):.4f}")
    for name, f in kenn.items():
        w = logit_fit(spalte(ein, f)[:, None], yh_e)
        P(f"- {name}: {ll(logit_p(w, spalte(nach, f)[:, None]), yh_n):.4f}")
    alle = lambda teil: np.column_stack([spalte(teil, f) for f in kenn.values()])
    w_alle = logit_fit(alle(ein), yh_e)
    P(f"- alle sechs zusammen: {ll(logit_p(w_alle, alle(nach)), yh_n):.4f}")
    sd = alle(ein).std(axis=0)
    P("  - Gewicht je typischem Unterschied, wenn alle sechs zugleich gelten: " + " · ".join(
        f"{n.split(',')[0].split(' (')[0]} {w_alle[i + 1] * sd[i]:+.2f}" for i, n in enumerate(kenn)))
    saison3 = lambda teil: np.column_stack([spalte(teil, kenn[k]) for k in list(kenn)[:3]])
    P(f"- nur die drei Saisonwerte zusammen (ohne letzte 6, ohne Spielort): {ll(logit_p(logit_fit(saison3(ein), yh_e), saison3(nach)), yh_n):.4f}")
    P(f"- zum Vergleich der Markt: {ll(spalte(nach, lambda z: z['pk']['Heimsieg']), yh_n):.4f}")

    # ---------- 2. Favoriten-Auswahl nach verschiedenen Maßstäben ----------
    P("\n### 2 · Favoriten auswählen: gleich viele Spiele je Maßstab, nur Nachprüf-Spiele (Treffer und Ertrag am Preis)")
    ya_e = spalte(ein, lambda z: z["y"]["Auswärtssieg"])
    def staerke(spalten):
        Xe = np.column_stack([spalte(ein, kenn[k]) for k in spalten]); Xn = np.column_stack([spalte(nach, kenn[k]) for k in spalten])
        ph, pa = logit_p(logit_fit(Xe, yh_e), Xn), logit_p(logit_fit(Xe, ya_e), Xn)
        return [("Heimsieg", a) if a >= b else ("Auswärtssieg", b) for a, b in zip(ph, pa)]
    namen = list(kenn)
    mass = {
        "Tabelle (Punkte je Spiel)": staerke(namen[:1]),
        "xG-Differenz der Saison": staerke(namen[2:3]),
        "letzte 6 (Punkte)": staerke(namen[3:4]),
        "Tabelle + Spielort": staerke([namen[0], namen[5]]),
        "alle sechs Kennzahlen": staerke(namen),
        "Markt": [max(((k, z["pk"][k]) for k in SIEG), key=lambda t: t[1]) for z in nach],
    }
    for anteil in (0.10, 0.20):
        n = int(len(nach) * anteil)
        P(f"- die {n} klarsten Spiele ({int(anteil * 100)} %):")
        for name, wahl in mass.items():
            idx = sorted(range(len(nach)), key=lambda i: -wahl[i][1])[:n]
            P(f"  - {name}: {ertrag([gewinn(nach[i], wahl[i][0]) for i in idx])}")

    # ---------- 3. 4b-Näherung am Preis ----------
    P("\n### 3 · „Klarer Favorit“ wie in Schritt 4b (Näherung: Tabelle ≥ 0,6 Punkte je Spiel, letzte 6 ≥ 6 Punkte mit gleicher Torrichtung, Spielort nicht dagegen) – am Preis")
    def fav4b(z):
        H, A = z["H"], z["A"]
        a = 1 if H["ppg"] - A["ppg"] >= 0.6 else -1 if H["ppg"] - A["ppg"] <= -0.6 else 0
        c = 1 if (H["p6"] - A["p6"]) * 6 >= 6 else -1 if (H["p6"] - A["p6"]) * 6 <= -6 else 0
        if c and (H["td6"] - A["td6"]) * c <= 0:
            c = 0
        ort = 1 if H["ort"] - A["ort"] >= 0.5 else -1 if H["ort"] - A["ort"] <= -0.5 else 0
        return a if a and a == c and ort != -a else 0
    for name, teil in (("Einstellen", ein), ("Nachprüfen", nach)):
        fh = [gewinn(z, "Heimsieg") for z in teil if fav4b(z) == 1]; fa = [gewinn(z, "Auswärtssieg") for z in teil if fav4b(z) == -1]
        P(f"- {name}: alle {ertrag(fh + fa)} · Favorit daheim {ertrag(fh)} · Favorit auswärts {ertrag(fa)}")
    alle_f = [(z, fav4b(z)) for z in Z if fav4b(z)]
    P(f"- in diesen Spielen: Beide treffen – Ja {ertrag([gewinn(z, 'Beide treffen – Ja') for z, f in alle_f])} · Beide treffen – Nein {ertrag([gewinn(z, 'Beide treffen – Nein') for z, f in alle_f])}")
    P(f"  Über 2,5 {ertrag([gewinn(z, 'Über 2,5') for z, f in alle_f])} · Unter 2,5 {ertrag([gewinn(z, 'Unter 2,5') for z, f in alle_f])}")
    m3 = [(z, f) for z, f in alle_f if (z["H"] if f == 1 else z["A"])["d3"] >= 2]
    P(f"  Über 2,5, wenn der Favorit mehrfach 3+ Tore schoss: {ertrag([gewinn(z, 'Über 2,5') for z, f in m3])}")

    # ---------- 4. Tor-Märkte ----------
    P("\n### 4 · Tor-Märkte: Welche Zahl sagt am meisten? (Fehlermaß auf den Nachprüf-Spielen, kleiner = besser)")
    for titel, ykey, k6, ks in (("Über 2,5", "Über 2,5", "ue6", "ue"), ("Beide treffen – Ja", "Beide treffen – Ja", "bt6", "bt")):
        ye, yn = spalte(ein, lambda z: z["y"][ykey]), spalte(nach, lambda z: z["y"][ykey])
        fk = {
            "letzte 6 (Anteil beider Teams)": lambda z: z["H"][k6] + z["A"][k6],
            "Saison (Anteil beider Teams)": lambda z: z["H"][ks] + z["A"][ks],
            "Tore je Spiel der Saison (beide Teams)": lambda z: z["H"]["tore"] + z["A"]["tore"],
            "xG je Spiel der Saison (beide Teams)": lambda z: z["H"]["xtore"] + z["A"]["xtore"],
        }
        teile = [f"Grundwert {ll(np.full(len(nach), ye.mean()), yn):.4f}"]
        for name, f in fk.items():
            teile.append(f"{name} {ll(logit_p(logit_fit(spalte(ein, f)[:, None], ye), spalte(nach, f)[:, None]), yn):.4f}")
        Xe = np.column_stack([spalte(ein, f) for f in fk.values()]); Xn = np.column_stack([spalte(nach, f) for f in fk.values()])
        teile.append(f"alle vier {ll(logit_p(logit_fit(Xe, ye), Xn), yn):.4f}")
        teile.append(f"Markt {ll(spalte(nach, lambda z: z['pk'][ykey]), yn):.4f}")
        P(f"- {titel}: " + " · ".join(teile))

    P("\n### 5 · Tor-Muster der letzten 6 am Preis (alle Spiele)")
    muster = (
        ("Über 2,5 – beide Teams 4+ von 6 über", "Über 2,5", lambda z: min(z["H"]["ue6"], z["A"]["ue6"]) >= 4 / 6 - 1e-9),
        ("Unter 2,5 – beide Teams höchstens 2 von 6 über", "Unter 2,5", lambda z: max(z["H"]["ue6"], z["A"]["ue6"]) <= 2 / 6 + 1e-9),
        ("Beide treffen – Ja – bei beiden 4+ von 6", "Beide treffen – Ja", lambda z: min(z["H"]["bt6"], z["A"]["bt6"]) >= 4 / 6 - 1e-9),
        ("Beide treffen – Nein – bei beiden höchstens 2 von 6", "Beide treffen – Nein", lambda z: max(z["H"]["bt6"], z["A"]["bt6"]) <= 2 / 6 + 1e-9),
        ("Unter 2,5 – kein Team mit mehrfach 3+ Toren (feste Gegenangabe greift nicht)", "Unter 2,5", lambda z: max(z["H"]["d3"], z["A"]["d3"]) < 2),
        ("Unter 2,5 – ein Team mit mehrfach 3+ Toren (Gegenangabe greift)", "Unter 2,5", lambda z: max(z["H"]["d3"], z["A"]["d3"]) >= 2),
    )
    for name, k, bed in muster:
        P(f"- {name}: {ertrag([gewinn(z, k) for z in Z if bed(z)])}")

    # ---------- 6. Was kostet welcher Markt? ----------
    P("\n### 6 · Was kostet welcher Markt? Preis im Mittel (wenn der Markt recht hat) und tatsächlicher Ertrag bei blindem Spielen")
    for k in cm.MAERKTE:
        P(f"- {k}: Preis {100 * np.mean([z['pk'][k] * z['m']['q'][k] - 1 for z in Z]):+.1f} % · tatsächlich {ertrag([gewinn(z, k) for z in Z])}")

    # ---------- 7. Saisonphase ----------
    P("\n### 7 · Ab wann trägt die Tabelle? „Der Tabellenhöhere gewinnt“ nach Zahl der Saisonspiele (Spiele mit Abstand ≥ 0,6 Punkte je Spiel)")
    for lo, hi in ((6, 10), (10, 15), (15, 22), (22, 30), (30, 99)):
        sub = [z for z in Z if lo <= min(z["H"]["n"], z["A"]["n"]) < hi and abs(z["H"]["ppg"] - z["A"]["ppg"]) >= 0.6]
        tr = sum(z["y"]["Heimsieg" if z["H"]["ppg"] > z["A"]["ppg"] else "Auswärtssieg"] for z in sub)
        P(f"- {lo} bis {hi - 1 if hi < 99 else '…'} Saisonspiele: {100 * tr / max(1, len(sub)):.1f} % ({tr} von {len(sub)})")

    # ---------- 8. Ligen ----------
    P("\n### 8 · Ligen: Wie oft gibt es einen hohen Favoriten, und wie oft gewinnt der Tabellenhöhere?")
    for liga in cm.LIGEN:
        sub = [z for z in Z if z["m"]["liga"] == liga]
        hoch = sum(max(z["pk"][k] for k in SIEG) >= 0.70 for z in sub)
        th = sum(z["y"]["Heimsieg" if z["H"]["ppg"] >= z["A"]["ppg"] else "Auswärtssieg"] for z in sub)
        rem = sum(z["y"]["Remis"] for z in sub)
        P(f"- {liga}: Favorit ab 70 % laut Markt in {100 * hoch / len(sub):.0f} % der Spiele · Tabellenhöherer gewinnt {100 * th / len(sub):.0f} % · Remis {100 * rem / len(sub):.0f} %")

    # ---------- 9. Remis ----------
    P("\n### 9 · Remis-Risiko bei Sieg-Tipps: Wie oft endet es unentschieden, je nach Markt-Wahrscheinlichkeit des Favoriten?")
    for lo, hi in ((0.40, 0.50), (0.50, 0.60), (0.60, 0.70), (0.70, 0.80), (0.80, 1.01)):
        sub = [z for z in Z if lo <= max(z["pk"][k] for k in SIEG) < hi]
        fav = sum(z["y"][max(SIEG, key=lambda k: z["pk"][k])] for z in sub)
        P(f"- Favorit {int(lo * 100)}–{int(min(hi, 1) * 100)} %: Favorit gewinnt {100 * fav / len(sub):.0f} % · Remis {100 * sum(z['y']['Remis'] for z in sub) / len(sub):.0f} %"
          f" · Favorit verliert {100 * (len(sub) - fav - sum(z['y']['Remis'] for z in sub)) / len(sub):.0f} % ({len(sub)} Spiele)")


if __name__ == "__main__":
    sys.exit(main())
