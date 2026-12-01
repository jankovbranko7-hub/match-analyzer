#!/usr/bin/env python3
"""System F („Spielfilm“) – Probe: Sagt der Spielfilm besser voraus als ein gewöhnlicher Stärkevergleich?

Ablauf wie im Ernstfall: Der Chancenwert wird nur aus der Saison 2025/26 gelernt; geprüft wird jedes Spiel der Saison 2026/27,
vorhergesagt allein aus Spielen davor (beide Teams mit mindestens 6 gewerteten Spielen). Vier Vorhersagen für dasselbe Spiel:
  Tore       – gewöhnlicher Stärkevergleich aus Toren (gleiche Schrumpfung, gleichbleibende Raten)
  Chancen    – Stärkevergleich aus dem eigenen Chancenwert (gleichbleibende Raten)
  Spielfilm  – Chancenwert je Spielstand und je Kanal, Ablaufrechnung mit Zeitprofil
  Markt      – die bei ESPN geführte Quote (ein Anbieter, ohne Marge) – nur als Messlatte
Maß: Log-Verlust (kleiner = besser) für Sieg/Remis/Sieg, Über/Unter 2,5, Beide treffen, Remis ja/nein; Unterschied zweier
Vorhersagen mit ± 2 Standardfehlern aus den Spiel-Paaren.

Aufruf:  python3 -I werkzeuge/f_probe.py --cache <Ordner>
"""
import argparse
import collections
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import f_daten as fd  # noqa: E402
import f_modell as fm  # noqa: E402

P = print
LERN, TEST = 2025, 2026
ARTEN = ("tore", "chancen", "film")
NAME = {"tore": "Tore", "chancen": "Chancen", "film": "Spielfilm", "markt": "Markt"}


def ohne_marge(q):
    inv = [1 / x for x in q]
    s = sum(inv)
    return [x / s for x in inv]


def ll(p, y):
    return -math.log(min(max(p if y else 1 - p, 1e-9), 1.0))


def vorhersagen(spiele, b, mind=6.0):
    """Walk-forward über alle Ligen. Rückgabe: Liste dict(m, maerkte je Art, markt)."""
    out = []
    ligen = collections.defaultdict(fm.Liga)
    for m in spiele:
        lg = ligen[m["liga"]]
        z = fm.zerlege(m, b)
        if m["saison"] == TEST and lg.roh:
            L, Pr = lg.profile(m["saison"])
            sh, sa = fm.staerken(Pr[m["h"]["id"]]), fm.staerken(Pr[m["a"]["id"]])
            if sh["n"] >= mind and sa["n"] >= mind:
                e = dict(m=m, sh=sh, sa=sa)
                for art in ARTEN:
                    r = fm.raten(L, sh, sa, art)
                    Pm, pause = fm.spielfilm(r, L["zeit"], konstant=(art != "film"))
                    e[art] = fm.maerkte(Pm, pause)
                out.append(e)
        lg.dazu(m, z)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    arg = ap.parse_args()
    sp = fd.mit_verlauf(fd.alle(arg.cache))
    b = fm.lerne_chancenwert([m for m in sp if m["saison"] == LERN])
    V = vorhersagen(sp, b)
    P("## System F · Probe")
    P(f"- Spiele im Cache mit Spielverlauf: {len(sp)} (2025/26: {sum(m['saison'] == LERN for m in sp)}, 2026/27: {sum(m['saison'] == TEST for m in sp)})"
      f" · geprüft (2026/27, beide Teams ≥ 6 Spiele): {len(V)}")
    cw = [(fm.chancenwert(s, b), s["e"] == "tor") for m in sp if m["saison"] == TEST for s in m["sch"] if s["en"] != "elfer"]
    P(f"- Eigener Chancenwert auf ungesehenen Schüssen (2026/27): {len(cw)} Schüsse · erwartet {sum(c for c, _ in cw):.0f} Tore · gefallen {sum(t for _, t in cw)}")
    for lo, hi in ((0, .03), (.03, .07), (.07, .15), (.15, .30), (.30, 1.01)):
        t = [(c, y) for c, y in cw if lo <= c < hi]
        if t:
            P(f"  - Chancenwert {100 * lo:.0f}–{100 * min(hi, 1):.0f} %: {len(t)} Schüsse · erwartet {100 * sum(c for c, _ in t) / len(t):.1f} % · Tor {100 * sum(y for _, y in t) / len(t):.1f} %")

    def ziele(m):
        gh, ga = m["gh"], m["ga"]
        return {"1X2": 0 if gh > ga else 1 if gh == ga else 2, "Über 2,5": gh + ga > 2.5, "Beide treffen – Ja": gh > 0 and ga > 0,
                "Remis": gh == ga, "Über 3,5": gh + ga > 3.5, "Über 1,5": gh + ga > 1.5}

    def verlust(e, art, markt):
        y = ziele(e["m"])
        if markt == "1X2":
            p = [e[art]["Heimsieg"], e[art]["Remis"], e[art]["Auswärtssieg"]]
            return -math.log(max(p[y["1X2"]], 1e-9))
        return ll(e[art][markt], y[markt])

    P("\n### 1 · Log-Verlust je Vorhersage (kleiner = besser)")
    for markt in ("1X2", "Über 2,5", "Beide treffen – Ja", "Remis", "Über 1,5", "Über 3,5"):
        z = {a: [verlust(e, a, markt) for e in V] for a in ARTEN}
        d1 = np.array(z["film"]) - np.array(z["tore"])
        d2 = np.array(z["film"]) - np.array(z["chancen"])
        P(f"- {markt}: " + " · ".join(f"{NAME[a]} {np.mean(z[a]):.4f}" for a in ARTEN)
          + f" → Spielfilm gegen Tore {d1.mean():+.4f} (±{2 * d1.std() / math.sqrt(len(d1)):.4f}), gegen Chancen {d2.mean():+.4f} (±{2 * d2.std() / math.sqrt(len(d2)):.4f})")

    Q = [e for e in V if e["m"].get("quote") and e["m"]["quote"].get("x")]
    P(f"\n### 2 · Gegen die Messlatte Markt (Spiele mit Quote: {len(Q)})")
    if Q:
        zm, zf, zt = [], [], []
        for e in Q:
            q = e["m"]["quote"]
            pm = ohne_marge([q["h"], q["x"], q["a"]])
            y = ziele(e["m"])["1X2"]
            zm.append(-math.log(pm[y]))
            zf.append(verlust(e, "film", "1X2"))
            zt.append(verlust(e, "tore", "1X2"))
        d = np.array(zf) - np.array(zm)
        P(f"- 1X2: Markt {np.mean(zm):.4f} · Spielfilm {np.mean(zf):.4f} · Tore {np.mean(zt):.4f} → Spielfilm gegen Markt {d.mean():+.4f} (±{2 * d.std() / math.sqrt(len(d)):.4f})")
        for w in (0.1, 0.2, 0.3):
            zb = []
            for e in Q:
                q = e["m"]["quote"]
                pm = ohne_marge([q["h"], q["x"], q["a"]])
                pf = [e["film"]["Heimsieg"], e["film"]["Remis"], e["film"]["Auswärtssieg"]]
                mix = [a ** (1 - w) * c ** w for a, c in zip(pm, pf)]
                mix = [x / sum(mix) for x in mix]
                zb.append(-math.log(mix[ziele(e["m"])["1X2"]]))
            dd = np.array(zb) - np.array(zm)
            P(f"  - Mischung Markt {100 * (1 - w):.0f} % / Spielfilm {100 * w:.0f} %: {np.mean(zb):.4f} → gegen Markt {dd.mean():+.4f} (±{2 * dd.std() / math.sqrt(len(dd)):.4f})")
        ou = [e for e in Q if e["m"]["quote"].get("linie") in (1.5, 2.5, 3.5) and e["m"]["quote"].get("ueber") and e["m"]["quote"].get("unter")]
        if ou:
            zm, zf = [], []
            for e in ou:
                q = e["m"]["quote"]
                pm = ohne_marge([q["ueber"], q["unter"]])[0]
                y = e["m"]["gh"] + e["m"]["ga"] > q["linie"]
                zm.append(ll(pm, y))
                zf.append(ll(e["film"][f"Über {q['linie']}".replace(".", ",")], y))
            d = np.array(zf) - np.array(zm)
            P(f"- Über/Unter an der Linie des Anbieters ({len(ou)} Spiele): Markt {np.mean(zm):.4f} · Spielfilm {np.mean(zf):.4f} → {d.mean():+.4f} (±{2 * d.std() / math.sqrt(len(d)):.4f})")

    P("\n### 3 · Trifft die Form des Spiels? Vorhersage gegen Wirklichkeit (Spielfilm | Chancen | tatsächlich)")
    for markt in ("Remis", "Über 2,5", "Beide treffen – Ja", "Über 3,5"):
        P(f"- {markt}: {100 * np.mean([e['film'][markt] for e in V]):.1f} % | {100 * np.mean([e['chancen'][markt] for e in V]):.1f} % | "
          f"{100 * np.mean([ziele(e['m'])[markt] for e in V]):.1f} %")
    P("- Wo Spielfilm und Chancen-Vergleich am weitesten auseinanderliegen (je ein Fünftel der Spiele) – wer hat recht?")
    for markt in ("Über 2,5", "Beide treffen – Ja", "Remis"):
        d = np.array([e["film"][markt] - e["chancen"][markt] for e in V])
        lo, hi = np.quantile(d, [0.2, 0.8])
        for lab, mask in (("Spielfilm sieht es seltener", d <= lo), ("Spielfilm sieht es öfter", d >= hi)):
            t = [e for e, k in zip(V, mask) if k]
            P(f"  - {markt} · {lab}: Spielfilm {100 * np.mean([e['film'][markt] for e in t]):.1f} % · Chancen {100 * np.mean([e['chancen'][markt] for e in t]):.1f} % · "
              f"tatsächlich {100 * np.mean([ziele(e['m'])[markt] for e in t]):.1f} % ({len(t)} Spiele)")

    geankert(sp, b)
    elf(fd.alle(arg.cache))


def geankert(sp, b):
    """Kernidee: Stärke vom Markt, Form vom Modell. Beide Rechnungen werden auf dieselbe Markt-Vorgabe geankert (Heimsieg minus
    Auswärtssieg, Über/Unter an der Linie des Anbieters); verglichen wird nur noch die Form der Verteilung."""
    ligen, R = collections.defaultdict(fm.Liga), []
    for m in sp:
        lg, z, q = ligen[m["liga"]], fm.zerlege(m, b), m.get("quote") or {}
        if m["saison"] == TEST and lg.roh and q.get("x") and q.get("linie") in (1.5, 2.5, 3.5) and q.get("ueber") and q.get("unter"):
            L, Pr = lg.profile(m["saison"])
            sh, sa = fm.staerken(Pr[m["h"]["id"]]), fm.staerken(Pr[m["a"]["id"]])
            if sh["n"] >= 6 and sa["n"] >= 6:
                p1, po = ohne_marge([q["h"], q["x"], q["a"]]), ohne_marge([q["ueber"], q["unter"]])[0]
                e = dict(m=m, p1=p1)
                for art, konst in (("film", False), ("chancen", True)):
                    e[art] = fm.maerkte(*fm.ankern(fm.raten(L, sh, sa, art), L["zeit"], p1[0] - p1[2], po, q["linie"], konst))
                R.append(e)
        lg.dazu(m, z)
    P(f"\n### 4 · Stärke vom Markt, Form vom Modell ({len(R)} Spiele): geankerter Spielfilm gegen geankerte gleichbleibende Raten")
    Z = {"Remis": lambda m: m["gh"] == m["ga"], "Beide treffen – Ja": lambda m: m["gh"] > 0 and m["ga"] > 0, "Über 1,5": lambda m: m["gh"] + m["ga"] > 1.5,
         "Über 3,5": lambda m: m["gh"] + m["ga"] > 3.5, "Heim zu null": lambda m: m["ga"] == 0, "Gast zu null": lambda m: m["gh"] == 0}
    for k, y in Z.items():
        a, c = np.array([ll(e["film"][k], y(e["m"])) for e in R]), np.array([ll(e["chancen"][k], y(e["m"])) for e in R])
        d = a - c
        P(f"- {k}: Spielfilm {a.mean():.4f} · gleichbleibend {c.mean():.4f} → {d.mean():+.4f} (±{2 * d.std() / math.sqrt(len(d)):.4f}) · im Mittel "
          f"{100 * np.mean([e['film'][k] for e in R]):.1f} % / {100 * np.mean([e['chancen'][k] for e in R]):.1f} % / tatsächlich {100 * np.mean([y(e['m']) for e in R]):.1f} %")
    mk = np.array([ll(e["p1"][1], e["m"]["gh"] == e["m"]["ga"]) for e in R])
    a = np.array([ll(e["film"]["Remis"], e["m"]["gh"] == e["m"]["ga"]) for e in R])
    P(f"- Remis gegen den Markt selbst: Markt {mk.mean():.4f} · geankerter Spielfilm {a.mean():.4f} → {(a - mk).mean():+.4f} (±{2 * (a - mk).std() / math.sqrt(len(R)):.4f})")


def elf(spiele):
    """Elf statt Team: Stammelf = die elf Spieler mit den meisten Startelf-Einsätzen der letzten 5 Ligaspiele. Wie schneidet ein
    Team gegen die Markt-Erwartung ab, wenn Stammspieler nicht beginnen („neu“ = stand zuletzt in der Startelf, heute nicht)?"""
    hist, Z = collections.defaultdict(list), []
    for m in spiele:
        if not (m["kader"].get("h") and m["kader"].get("a")):
            continue
        q = m.get("quote") or {}
        for v in "ha":
            start = {x[0] for x in m["kader"][v] if x[3]}
            H = hist[(m["liga"], m[v]["id"])]
            if len(H) >= 5 and q.get("x") and len(start) == 11:
                c = collections.Counter(p for s in H[-5:] for p in s)
                stamm = [p for p, _ in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:11]]
                p1 = ohne_marge([q["h"], q["x"], q["a"]])
                Z.append(dict(saison=m["saison"], fehlt=sum(1 for p in stamm if p not in start), neu=sum(1 for p in stamm if p in H[-1] and p not in start),
                              pm=p1[0] if v == "h" else p1[2], y=float(m["gh"] > m["ga"] if v == "h" else m["ga"] > m["gh"])))
        for v in "ha":
            hist[(m["liga"], m[v]["id"])].append({x[0] for x in m["kader"][v] if x[3]})

    def kurz(T):
        if len(T) < 40:
            return f"– ({len(T)})"
        y, pm = np.array([t["y"] for t in T]), np.array([t["pm"] for t in T])
        se = math.sqrt((pm * (1 - pm)).sum()) / len(T)
        return f"{len(T)} · gewinnt {100 * y.mean():.1f} % · Markt {100 * pm.mean():.1f} % · Lücke {100 * (y.mean() - pm.mean()):+.1f} (±{200 * se:.1f}){'*' if abs(y.mean() - pm.mean()) > 2 * se else ''}"
    P(f"\n### 5 · Elf statt Team ({len(Z)} Team-Spiele, acht Ligen, 2025/26 | 2026/27 → zusammen)")
    for lab, f in (("0–1 der Stammelf fehlen", lambda z: z["fehlt"] <= 1), ("2–3 fehlen", lambda z: 2 <= z["fehlt"] <= 3), ("4 und mehr fehlen", lambda z: z["fehlt"] >= 4),
                   ("neu fehlen 0–1", lambda z: z["neu"] <= 1), ("neu fehlen 2", lambda z: z["neu"] == 2), ("neu fehlen 3 und mehr", lambda z: z["neu"] >= 3),
                   ("neu fehlen 4 und mehr", lambda z: z["neu"] >= 4)):
        P(f"- {lab}: {kurz([z for z in Z if f(z) and z['saison'] == LERN])} | {kurz([z for z in Z if f(z) and z['saison'] == TEST])} → {kurz([z for z in Z if f(z)])}")


if __name__ == "__main__":
    main()
