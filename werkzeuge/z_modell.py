#!/usr/bin/env python3
"""System Z („Zwei-Quellen-Rechner“) – Rechenmodell für die sechs Märkte aus FootyStats-Zahlen.

Je Spiel: erwartete Tore Heim/Gast (Poisson-Regression auf zeitgewichtete Teamwerte: xG, Tore, Schüsse aufs Tor – gesamt und am
Spielort, jeweils im Verhältnis zum Ligaschnitt) -> Ergebnis-Verteilung (mit Dixon-Coles-Korrektur der niedrigen Ergebnisse) ->
Wahrscheinlichkeit für Heimsieg, Auswärtssieg, Beide treffen Ja/Nein, Über/Unter 2,5.

  python3 -I werkzeuge/z_modell.py test --cache DIR     Prüfung an alten Spielen (Lernteil 2020/21–2023/24, Nachprüf-Teil ab 2024/25)

Quoten (FootyStats `odds_*`) gehen NICHT in die Wahrscheinlichkeit ein; sie dienen dem Preisvergleich und der Abrechnung.
"""
import argparse
import collections
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h_schatten as hs  # noqa: E402

LIGEN = {"Germany Bundesliga": "Bundesliga", "Germany 2. Bundesliga": "2. Bundesliga", "Spain La Liga": "La Liga",
         "Italy Serie A": "Serie A", "France Ligue 1": "Ligue 1"}
MAERKTE = ("Heimsieg", "Auswärtssieg", "Beide treffen – Ja", "Beide treffen – Nein", "Über 2,5", "Unter 2,5")
QUOTE = {"Heimsieg": "odds_ft_1", "Auswärtssieg": "odds_ft_2", "Beide treffen – Ja": "odds_btts_yes", "Beide treffen – Nein": "odds_btts_no",
         "Über 2,5": "odds_ft_over25", "Unter 2,5": "odds_ft_under25"}
GEGEN = {"Heimsieg": ("odds_ft_x", "odds_ft_2"), "Auswärtssieg": ("odds_ft_1", "odds_ft_x"), "Beide treffen – Ja": ("odds_btts_no",),
         "Beide treffen – Nein": ("odds_btts_yes",), "Über 2,5": ("odds_ft_under25",), "Unter 2,5": ("odds_ft_over25",)}
HALB, FENSTER, K, NEU_AN, NEU_AB = 12.0, 40, 4.0, 0.85, 1.15  # Halbwertszeit (Spiele), Rückblick, Vorwissen (Spiele), Aufsteiger
GEGNER = 1.0  # Gegnerstärke herausrechnen: 0 = aus, 1 = voll (Hochzahl auf das Stärkeverhältnis des Gegners)
LERN_BIS = 3  # Saison-Index (0 = 2020/21): Lernteil bis einschließlich 2023/24


def lade5(cache, mit_offenen=False):
    return [m for m in hs.lade(cache, mit_offenen) if m["liga"] in LIGEN]


def _z(m, k):
    v = hs.zahl(m.get(k))
    return v


def _werte(m, heim):
    a, b = ("a", "b") if heim else ("b", "a")
    tore = (m["homeGoalCount"], m["awayGoalCount"]) if heim else (m["awayGoalCount"], m["homeGoalCount"])
    xf, xa = _z(m, f"team_{a}_xg"), _z(m, f"team_{b}_xg")
    sf, sa = _z(m, f"team_{a}_shotsOnTarget"), _z(m, f"team_{b}_shotsOnTarget")
    # fehlende xG/Schüsse: mit den Toren ersetzen (selten)
    return (float(tore[0]), float(tore[1]), xf if xf == xf and xf > 0 else float(tore[0]), xa if xa == xa and xa > 0 else float(tore[1]),
            sf if sf == sf else np.nan, sa if sa == sa else np.nan)


def _mittel(liste, vor, halb=HALB):
    """Zeitgewichtetes Mittel je Spalte, mit K Spielen Vorwissen `vor` gemischt. liste: jüngstes zuletzt."""
    if not liste:
        return np.array(vor), 0.0
    x = np.array(liste[-FENSTER:], dtype=float)
    w = 0.5 ** (np.arange(len(x))[::-1] / halb)
    out = []
    for j in range(x.shape[1]):
        ok = np.isfinite(x[:, j])
        out.append(((w[ok] * x[ok, j]).sum() + K * vor[j]) / (w[ok].sum() + K))
    return np.array(out), float(w.sum())


def merkmale(spiele, halb=HALB, gegner=None):
    """Je Spiel die Merkmale aus allem, was VOR dem Anstoß bekannt war. Gibt Liste von dicts (gleiche Reihenfolge)."""
    team = collections.defaultdict(lambda: {"alle": [], "ort": []})          # (liga, team_id)
    liga = collections.defaultdict(lambda: collections.deque(maxlen=400))    # liga -> (hg, ag, hxg, axg, hsot, asot)
    out = []
    gegner = GEGNER if gegner is None else gegner
    for m in spiele:
        L = m["liga"]
        if len(liga[L]) >= 30:
            lm = np.nanmean(np.array(liga[L], dtype=float), axis=0)
        else:
            lm = np.array([1.55, 1.25, 1.50, 1.20, 4.8, 4.0])
        h, a = team[(L, m["homeID"])], team[(L, m["awayID"])]
        g_all, x_all, s_all = (lm[0] + lm[1]) / 2, (lm[2] + lm[3]) / 2, (lm[4] + lm[5]) / 2
        vor_alle_neu = [g_all * NEU_AN, g_all * NEU_AB, x_all * NEU_AN, x_all * NEU_AB, s_all * NEU_AN, s_all * NEU_AB]
        vor_alle = [g_all, g_all, x_all, x_all, s_all, s_all]
        ha, nh = _mittel(h["alle"], vor_alle if h["alle"] else vor_alle_neu, halb)
        aa, na = _mittel(a["alle"], vor_alle if a["alle"] else vor_alle_neu, halb)
        # am Spielort: Vorwissen = eigenes Gesamtniveau, umgerechnet auf den Ort
        ort_h = [lm[0], lm[1], lm[2], lm[3], lm[4], lm[5]]
        ort_a = [lm[1], lm[0], lm[3], lm[2], lm[5], lm[4]]
        vh = [ha[j] / vor_alle[j] * ort_h[j] for j in range(6)]
        va = [aa[j] / vor_alle[j] * ort_a[j] for j in range(6)]
        ho, _ = _mittel([r[:6] for r in h["ort"] if r[6] == 1], vh, halb / 2)
        ao, _ = _mittel([r[:6] for r in a["ort"] if r[6] == 0], va, halb / 2)
        lg = np.log
        f = {
            "lig_h": lg(lm[0]), "lig_a": lg(lm[1]),
            "h_xf": lg(ha[2] / x_all), "h_gf": lg(ha[0] / g_all), "h_sf": lg(ha[4] / s_all), "h_xf_ort": lg(ho[2] / lm[2]),
            "h_xa": lg(ha[3] / x_all), "h_ga": lg(ha[1] / g_all), "h_sa": lg(ha[5] / s_all), "h_xa_ort": lg(ho[3] / lm[3]),
            "a_xf": lg(aa[2] / x_all), "a_gf": lg(aa[0] / g_all), "a_sf": lg(aa[4] / s_all), "a_xf_ort": lg(ao[2] / lm[3]),
            "a_xa": lg(aa[3] / x_all), "a_ga": lg(aa[1] / g_all), "a_sa": lg(aa[5] / s_all), "a_xa_ort": lg(ao[3] / lm[2]),
            "n_h": nh, "n_a": na,
            # für die Begründung im Klartext
            "roh": {"h": ha, "a": aa, "ho": ho, "ao": ao, "lm": lm},
        }
        out.append(f)
        if m["status"] == "complete":
            wh, wa = _werte(m, True), _werte(m, False)
            if gegner:
                # Werte um die Stärke des Gegners bereinigen (dessen xG-Verhältnis zum Ligaschnitt VOR diesem Spiel)
                an_h, ab_h = np.clip([ha[2] / x_all, ha[3] / x_all], 0.6, 1.7) ** gegner
                an_a, ab_a = np.clip([aa[2] / x_all, aa[3] / x_all], 0.6, 1.7) ** gegner
                bh_ = tuple(v / (ab_a if j % 2 == 0 else an_a) for j, v in enumerate(wh))
                ba_ = tuple(v / (ab_h if j % 2 == 0 else an_h) for j, v in enumerate(wa))
            else:
                bh_, ba_ = wh, wa
            h["alle"].append(bh_)
            a["alle"].append(ba_)
            h["ort"].append(bh_ + (1,))
            a["ort"].append(ba_ + (0,))
            liga[L].append((wh[0], wh[1], wh[2], wh[3], wh[4], wa[4]))
    return out


SP_H = ("lig_h", "h_xf", "h_gf", "h_sf", "h_xf_ort", "a_xa", "a_ga", "a_sa", "a_xa_ort")
SP_A = ("lig_a", "a_xf", "a_gf", "a_sf", "a_xf_ort", "h_xa", "h_ga", "h_sa", "h_xa_ort")


def matrix(F, spalten):
    return np.column_stack([np.ones(len(F))] + [np.clip([f[s] for f in F], -1.5, 1.5) for s in spalten])


def poisson_fit(X, y, ridge=1.0):
    """Poisson-Regression (log-Link) per Newton-Verfahren, leichte Ridge-Strafe (nicht auf den Achsenabschnitt)."""
    b = np.zeros(X.shape[1])
    b[0] = math.log(max(y.mean(), 1e-6))
    R = np.eye(X.shape[1]) * ridge
    R[0, 0] = 0
    for _ in range(50):
        mu = np.exp(X @ b)
        g = X.T @ (y - mu) - R @ b
        H = X.T @ (X * mu[:, None]) + R
        s = np.linalg.solve(H, g)
        b += s
        if np.abs(s).max() < 1e-8:
            break
    return b


def raster(lh, la, rho, n=11):
    """Ergebnis-Verteilung n×n aus zwei Poisson-Mitteln mit Dixon-Coles-Korrektur."""
    i = np.arange(n)
    fak = np.array([math.factorial(k) for k in i], dtype=float)
    ph = np.exp(-lh) * lh ** i / fak
    pa = np.exp(-la) * la ** i / fak
    P = np.outer(ph, pa)
    P[0, 0] *= 1 - lh * la * rho
    P[0, 1] *= 1 + lh * rho
    P[1, 0] *= 1 + la * rho
    P[1, 1] *= 1 - rho
    P = np.clip(P, 0, None)
    return P / P.sum()


def maerkte(lh, la, rho):
    P = raster(lh, la, rho)
    n = P.shape[0]
    i, j = np.indices((n, n))
    heim, gast = P[i > j].sum(), P[i < j].sum()
    bj = P[(i > 0) & (j > 0)].sum()
    ue = P[i + j >= 3].sum()
    return np.array([heim, gast, bj, 1 - bj, ue, 1 - ue])


def ausgang(m):
    h, a = m["homeGoalCount"], m["awayGoalCount"]
    return np.array([h > a, a > h, h > 0 and a > 0, not (h > 0 and a > 0), h + a >= 3, h + a < 3], dtype=float)


def rho_fit(lh, la, hg, ag):
    best, wert = 0.0, -1e18
    for rho in np.arange(-0.15, 0.16, 0.01):
        ll = 0.0
        for x, y, h, a in zip(lh, la, hg, ag):
            t = 1.0
            if h == 0 and a == 0:
                t = 1 - x * y * rho
            elif h == 0 and a == 1:
                t = 1 + x * rho
            elif h == 1 and a == 0:
                t = 1 + y * rho
            elif h == 1 and a == 1:
                t = 1 - rho
            ll += math.log(max(t, 1e-9))
        if ll > wert:
            best, wert = rho, ll
    return float(best)


def kalib_fit(p, y):
    """Je Markt: logit(p) -> a + b·logit(p) (zwei Zahlen), per Newton."""
    x = np.log(p / (1 - p))
    X = np.column_stack([np.ones(len(x)), x])
    b = np.array([0.0, 1.0])
    for _ in range(50):
        q = 1 / (1 + np.exp(-(X @ b)))
        g = X.T @ (y - q)
        H = X.T @ (X * (q * (1 - q))[:, None]) + np.eye(2) * 1e-6
        s = np.linalg.solve(H, g)
        b += s
        if np.abs(s).max() < 1e-9:
            break
    return b


def kalib(p, b):
    x = np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
    return 1 / (1 + np.exp(-(b[0] + b[1] * x)))


def lerne(spiele, F, maske):
    """Modell aus den Spielen mit maske=True (nur abgeschlossene)."""
    idx = [i for i, ok in enumerate(maske) if ok]
    Fl = [F[i] for i in idx]
    hg = np.array([spiele[i]["homeGoalCount"] for i in idx], dtype=float)
    ag = np.array([spiele[i]["awayGoalCount"] for i in idx], dtype=float)
    bh, ba = poisson_fit(matrix(Fl, SP_H), hg), poisson_fit(matrix(Fl, SP_A), ag)
    lh, la = np.exp(matrix(Fl, SP_H) @ bh), np.exp(matrix(Fl, SP_A) @ ba)
    rho = rho_fit(lh, la, hg, ag)
    P = np.array([maerkte(x, y, rho) for x, y in zip(lh, la)])
    Y = np.array([ausgang(spiele[i]) for i in idx])
    kal = [kalib_fit(np.clip(P[:, k], 1e-4, 1 - 1e-4), Y[:, k]) for k in range(6)]
    return {"bh": bh.tolist(), "ba": ba.tolist(), "rho": rho, "kal": [k.tolist() for k in kal]}


def aus_toren(modell, lh, la):
    """Erwartete Tore -> P[n,6], kalibriert, die Paare (Ja/Nein, Über/Unter) wieder auf 1 gebracht."""
    P = np.array([maerkte(x, y, modell["rho"]) for x, y in zip(lh, la)])
    for k in range(6):
        P[:, k] = kalib(P[:, k], modell["kal"][k])
    for a, b in ((2, 3), (4, 5)):
        s = P[:, a] + P[:, b]
        P[:, a], P[:, b] = P[:, a] / s, P[:, b] / s
    return P


def rechne(modell, F):
    """-> (lh, la, P[n,6])"""
    lh, la = np.exp(matrix(F, SP_H) @ np.array(modell["bh"])), np.exp(matrix(F, SP_A) @ np.array(modell["ba"]))
    return lh, la, aus_toren(modell, lh, la)


def quoten(m):
    """Je Markt (Quote, Markt-Wahrscheinlichkeit ohne Marge) oder (nan, nan)."""
    out = []
    for name in MAERKTE:
        q = hs.zahl(m.get(QUOTE[name]))
        g = [hs.zahl(m.get(k)) for k in GEGEN[name]]
        if not (q == q and q > 1.01 and all(x == x and x > 1.01 for x in g)):
            out.append((np.nan, np.nan))
            continue
        out.append((q, (1 / q) / (1 / q + sum(1 / x for x in g))))
    return np.array(out)


# ---------------------------------------------------------------- Tippregel (fest, vor dem Nachprüf-Teil gewählt)
P_MIN = 0.60   # Tipp nur, wenn das Modell dem Markt mindestens diese Wahrscheinlichkeit gibt


def tipp(p, q=None):
    """Der wahrscheinlichste der sechs Märkte; „spielen“ nur ab P_MIN. -> (Index, spielen)"""
    k = int(np.argmax(p))
    return k, bool(p[k] >= P_MIN)


def logloss(p, y):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return float(-(y * np.log(p) + (1 - y) * np.log(1 - p)).mean())


def bericht(spiele, P, idx, titel):
    P_ = print
    Y = np.array([ausgang(spiele[i]) for i in idx])
    Q = np.array([quoten(spiele[i]) for i in idx])
    Pm = P[idx]
    P_(f"\n=== {titel}: {len(idx)} Spiele ===")
    P_("Güte je Markt (Log-Verlust, kleiner ist besser) – Modell | Markt (Quote ohne Marge) | Grundrate")
    for k, name in enumerate(MAERKTE):
        ok = np.isfinite(Q[:, k, 1])
        gr = np.full(ok.sum(), Y[ok, k].mean())
        P_(f"  {name:22s} {logloss(Pm[ok, k], Y[ok, k]):.4f} | {logloss(Q[ok, k, 1], Y[ok, k]):.4f} | {logloss(gr, Y[ok, k]):.4f}   (n={ok.sum()})")
    P_("Wahrscheinlichster Markt je Spiel, nach Schwelle: Tipps | Treffer | Gewinn/Verlust je Einsatz")
    best = Pm.argmax(axis=1)
    pb = Pm[np.arange(len(idx)), best]
    for lo in (0.50, 0.55, 0.60, 0.65, 0.70, 0.75):
        s = (pb >= lo) & np.isfinite(Q[np.arange(len(idx)), best, 0])
        if s.sum() == 0:
            continue
        tr = Y[np.arange(len(idx)), best][s]
        gv = (tr * Q[np.arange(len(idx)), best, 0][s] - 1)
        P_(f"  ab {lo:.0%}: {s.sum():5d} | {tr.mean():6.1%} | {gv.mean():+.1%}")
    P_(f"Tippregel (ab {P_MIN:.0%}) je Markt: Tipps | Treffer | mittlere Quote | Gewinn/Verlust je Einsatz")
    for k, name in enumerate(MAERKTE):
        s = (best == k) & (pb >= P_MIN) & np.isfinite(Q[:, k, 0])
        if s.sum():
            P_(f"  {name:22s} {s.sum():5d} | {Y[s, k].mean():6.1%} | {Q[s, k, 0].mean():.2f} | {(Y[s, k] * Q[s, k, 0] - 1).mean():+.1%}")
    P_("Preis-Regel (Modell × Quote, bester Markt je Spiel, Modell ≥ 50 %): Tipps | Treffer | Gewinn/Verlust je Einsatz")
    ev = np.where(np.isfinite(Q[:, :, 0]) & (Pm >= 0.5), Pm * Q[:, :, 0], -1)
    bk = ev.argmax(axis=1)
    be = ev[np.arange(len(idx)), bk]
    for lo in (1.00, 1.05, 1.10, 1.15):
        s = be >= lo
        if s.sum():
            tr = Y[np.arange(len(idx)), bk][s]
            P_(f"  Vorteil ≥ {lo - 1:.0%}: {s.sum():5d} | {tr.mean():6.1%} | {(tr * Q[np.arange(len(idx)), bk, 0][s] - 1).mean():+.1%}")
    P_("Treffsicherheit der Wahrscheinlichkeiten (alle Märkte zusammen): Stufe | Fälle | vorhergesagt | eingetroffen")
    for lo, hi in ((0.5, 0.6), (0.6, 0.7), (0.7, 0.8), (0.8, 1.0)):
        s = (Pm >= lo) & (Pm < hi)
        if s.sum():
            P_(f"  {lo:.0%}–{hi:.0%}: {s.sum():5d} | {Pm[s].mean():.1%} | {Y[s].mean():.1%}")


def test(cache):
    sp = [m for m in lade5(cache) if m["status"] == "complete"]
    F = merkmale(sp)
    t0 = min(m["date_unix"] for m in sp) + 70 * 86400   # Anlaufzeit ohne Vorgeschichte nicht lernen
    warm = [m["date_unix"] >= t0 for m in sp]
    # 1) innere Probe: lernen 2020/21–2022/23, prüfen 2023/24
    m1 = lerne(sp, F, [w and m["saison"] <= LERN_BIS - 1 for w, m in zip(warm, sp)])
    _, _, P1 = rechne(m1, F)
    bericht(sp, P1, [i for i, m in enumerate(sp) if m["saison"] == LERN_BIS], "Innere Probe 2023/24 (Modell kennt nur 2020/21–2022/23)")
    # 2) Nachprüf-Teil: lernen bis 2023/24, prüfen ab 2024/25
    m2 = lerne(sp, F, [w and m["saison"] <= LERN_BIS for w, m in zip(warm, sp)])
    _, _, P2 = rechne(m2, F)
    nach = [i for i, m in enumerate(sp) if m["saison"] > LERN_BIS]
    bericht(sp, P2, nach, "NACHPRÜF-TEIL ab 2024/25 (Modell kennt nur 2020/21–2023/24)")
    for L, kurz in LIGEN.items():
        idx = [i for i in nach if sp[i]["liga"] == L]
        Y = np.array([ausgang(sp[i]) for i in idx])
        Q = np.array([quoten(sp[i]) for i in idx])
        best = P2[idx].argmax(axis=1)
        pb = P2[idx][np.arange(len(idx)), best]
        s = (pb >= P_MIN) & np.isfinite(Q[np.arange(len(idx)), best, 0])
        tr = Y[np.arange(len(idx)), best][s]
        print(f"  {kurz:14s} Tippregel: {s.sum():4d} Tipps | {tr.mean():6.1%} Treffer | {(tr * Q[np.arange(len(idx)), best, 0][s] - 1).mean():+.1%}")
    print("\nGewichte Heimtore:", dict(zip(("1",) + SP_H, np.round(m2["bh"], 2))))
    print("Gewichte Gasttore:", dict(zip(("1",) + SP_A, np.round(m2["ba"], 2))), "rho", m2["rho"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("was", choices=("test",))
    ap.add_argument("--cache", required=True)
    a = ap.parse_args()
    test(a.cache)
