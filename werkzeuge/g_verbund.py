#!/usr/bin/env python3
"""System G („Verbund“) – eigenes Verbund-Modell von Claude (01.12.2026, Auftrag des Nutzers: die stärkste Kombination suchen,
die es so noch nicht gibt, und das Puzzle zusammensetzen).

Recherche (Stand der Veröffentlichungen): Die stärksten offenen Verfahren für Fußball-Vorhersagen sind Stärke-Ranglisten
(Pi-Ratings) als Merkmale für Gradient Boosting; die Form der Tor-Verteilung (Poisson, Dixon-Coles) zählt weit weniger als die
Tor-Erwartung selbst; und der Markt bleibt die Messlatte. Was in den gefundenen Arbeiten fehlt: ein Modell, das **vom Markt
ausgeht und nur dessen Fehler lernt**, und das dafür die Märkte auch **gegeneinander** liest.

Das Puzzle (vier Teile, alle nur aus dem, was vor dem Anstoß bekannt war):
  1. Ranglisten   – Pi-Ratings aus Toren, Pi-Ratings aus xG (Heim- und Auswärtswert je Team), Elo.
  2. Tor-Rechnung – erwartete Tore beider Teams aus Saisonwerten (Tore und xG, zum Liga-Schnitt geschrumpft) → Poisson →
                    Wahrscheinlichkeit jedes Marktes.
  3. Quermarkt    – das Torbild aus den Hauptmärkten (Sieg/Remis/Sieg, Über/Unter 2,5) und sein Abstand zu jedem Nebenmarkt
                    (eigener Befund vom 30.11.: die Hauptmärkte wissen mehr als die Nebenmärkte).
  4. Verbund      – Gradient Boosting, das bei der Markt-Wahrscheinlichkeit **startet** (Markt als Ausgangswert) und aus den
                    Teilen 1–3 nur die **Korrektur** lernt. Sagt es nichts dazu, bleibt genau der Markt stehen.

Prüfung: lernen an A1 (2020/21–2022/23), Abbruchpunkt an A2 (2023/24–2024/25), Test an B (2025/26–2026/27) – B sieht das Modell
nie. Zweiter Lauf: lernen an A1+A2 mit festem Abbruchpunkt, Test an B. Maß: Log-Verlust gegen den Markt und Ertrag je Einsatz,
wenn nur gespielt wird, wo Modell × Quote den Einsatz um 0 / 2 / 5 % übersteigt (FootyStats-Quoten, ± 2 Standardfehler).

Daten: Cache im Format von `e_daten.py` (FootyStats `league-matches`, 46 Ligen, 2020/21 bis heute).
Aufruf:  python3 -I werkzeuge/g_verbund.py --cache <Ordner>
Forschung – ändert keine Regel und kein System. Im Sports-Mole-Check bleiben Quoten für die Tippwahl ausgeschlossen.
"""
import argparse
import collections
import math
import os
import sys

import lightgbm as lgb
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b_torsaetze as bt  # noqa: E402
import c_quer as cq  # noqa: E402

P = print
PER = ("A1", "A2", "B")
LAM, GAM = 0.035, 0.7            # Pi-Rating: Lernrate, Übertrag auf den anderen Spielort


def erw(r):
    return math.copysign(10 ** (abs(r) / 3) - 1, r)


def pi_update(R, th, ta, diff):
    """Pi-Rating (Constantinou/Fenton): R[team] = [Heimwert, Auswärtswert]; diff = Tordifferenz (oder xG-Differenz) Heim − Gast."""
    rh, ra = R[th], R[ta]
    e = diff - (erw(rh[0]) - erw(ra[1]))
    psi = 3 * math.log10(1 + abs(e)) * (1 if e > 0 else -1)
    nh, na = rh[0] + psi * LAM, ra[1] - psi * LAM
    rh[1] += (nh - rh[0]) * GAM
    ra[0] += (na - ra[1]) * GAM
    rh[0], ra[1] = nh, na


def poisson_maerkte(lh, la):
    k = np.arange(12)
    fak = np.array([math.factorial(i) for i in k], float)
    ph, pa = np.exp(-lh) * lh ** k / fak, np.exp(-la) * la ** k / fak
    M = np.outer(ph, pa)
    i, j = np.indices(M.shape)
    return dict(H=M[i > j].sum(), D=M[i == j].sum(), A=M[i < j].sum(), O25=M[i + j > 2].sum(), BT=M[(i > 0) & (j > 0)].sum(),
                O15=M[i + j > 1].sum(), O35=M[i + j > 3].sum())


def merkmale(cache):
    sp = bt.alle(cache)
    runden = collections.Counter((m["liga"], m["saison"], m["roundID"]) for m in sp)
    sp = [m for m in sp if runden[(m["liga"], m["saison"], m["roundID"])] >= 10]
    f = lambda k: np.array([float(m.get(k) or 0) for m in sp])  # noqa: E731
    paar = lambda a, b: cq.potenz(np.column_stack([f(a), f(b)]))  # noqa: E731
    p1 = cq.potenz(np.column_stack([f("odds_ft_1"), f("odds_ft_x"), f("odds_ft_2")]))
    po, pb, p15, p35, p1h = (paar("odds_ft_over25", "odds_ft_under25"), paar("odds_btts_yes", "odds_btts_no"), paar("odds_ft_over15", "odds_ft_under15"),
                             paar("odds_ft_over35", "odds_ft_under35"), paar("odds_1st_half_over05", "odds_1st_half_under05"))
    ok = np.isfinite(p1[:, 0]) & np.isfinite(po[:, 0])
    mu, de = np.full(len(sp), np.nan), np.full(len(sp), np.nan)
    mu[ok], de[ok] = cq.torbild(p1[ok], po[ok, 0])
    lh_m, la_m = (mu + de) / 2, (mu - de) / 2
    lg = cq.logit
    quer = dict(q_bt=lg((1 - np.exp(-lh_m)) * (1 - np.exp(-la_m))) - lg(pb[:, 0]), q_o15=lg(1 - np.exp(-mu) * (1 + mu)) - lg(p15[:, 0]),
                q_o35=lg(1 - np.exp(-mu) * (1 + mu + mu ** 2 / 2 + mu ** 3 / 6)) - lg(p35[:, 0]),
                q_1h=lg(1 - np.exp(-0.44 * mu)) - lg(p1h[:, 0]))
    rem = np.full(len(sp), np.nan)
    rem[ok] = cq.sieg_diff(mu[ok], de[ok])[1]
    quer["q_x"] = lg(rem) - lg(p1[:, 1])

    pi_t, pi_x, elo = collections.defaultdict(lambda: [0.0, 0.0]), collections.defaultdict(lambda: [0.0, 0.0]), {}
    hist = collections.defaultdict(list)             # (liga, saison, team) → Spiele der Saison
    letzt = {}                                       # (liga, team) → Datum des letzten Spiels
    liga_s = collections.defaultdict(lambda: np.zeros(5))   # (liga, saison) → [n, Heimtore, Gasttore, Heim-xG, Gast-xG]
    ligacode = {L: i for i, L in enumerate(sorted({m["liga"] for m in sp}))}
    Z = []
    for n, m in enumerate(sp):
        L, S, th, ta = m["liga"], m["saison"], (m["liga"], m["homeID"]), (m["liga"], m["awayID"])
        for t in (th, ta):
            if t not in elo:
                v = sorted(x for (l, _), x in elo.items() if l == L)
                elo[t] = v[len(v) // 4] if len(v) >= 8 else 1500.0
        H, A = hist[(L, S, m["homeID"])], hist[(L, S, m["awayID"])]
        hh, aa = [x for x in H if x["heim"]], [x for x in A if not x["heim"]]
        mit = lambda l, k: (sum(x[k] for x in l) / len(l)) if l else np.nan  # noqa: E731
        pk = lambda l: mit([dict(p=3 if x["gf"] > x["ga"] else 1 if x["gf"] == x["ga"] else 0) for x in l], "p")  # noqa: E731
        z = dict(liga=ligacode[L], saison=S, monat=__import__("time").gmtime(m["date_unix"]).tm_mon, nH=len(H), nA=len(A),
                 pi_h=pi_t[th][0], pi_a=pi_t[ta][1], pi_d=erw(pi_t[th][0]) - erw(pi_t[ta][1]), pi_hg=pi_t[th][1], pi_ag=pi_t[ta][0],
                 pix_h=pi_x[th][0], pix_a=pi_x[ta][1], pix_d=erw(pi_x[th][0]) - erw(pi_x[ta][1]), elo_d=elo[th] - elo[ta],
                 ppg_d=pk(H) - pk(A), ppg_ort=pk(hh) - pk(aa), gd_d=mit(H, "gd") - mit(A, "gd"), xgd_d=mit(H, "xgd") - mit(A, "xgd"),
                 sot_d=mit(H, "sd") - mit(A, "sd"), tore_s=mit(H, "gf") + mit(A, "gf") + mit(H, "ga") + mit(A, "ga"),
                 xg_s=mit(H, "xf") + mit(A, "xf") + mit(H, "xa") + mit(A, "xa"), f5_d=pk(H[-5:]) - pk(A[-5:]),
                 bes_s=mit(H, "bp") + mit(A, "bp"), ruhe_h=min(14.0, (m["date_unix"] - letzt.get(th, m["date_unix"] - 14 * 86400)) / 86400),
                 ruhe_a=min(14.0, (m["date_unix"] - letzt.get(ta, m["date_unix"] - 14 * 86400)) / 86400))
        # Tor-Rechnung: Saisonwerte zum Liga-Schnitt geschrumpft (4 Spiele), einmal aus Toren, einmal aus xG
        ls = liga_s[(L, S)]
        if ls[0] >= 20 and len(H) >= 3 and len(A) >= 3:
            for name, kf, ka, ih, ia in (("t", "gf", "ga", 1, 2), ("x", "xf", "xa", 3, 4)):
                sh, sa = ls[ih] / ls[0], ls[ia] / ls[0]
                mid = (sh + sa) / 2
                if mid <= 0 or (name == "x" and (any(x["xf"] <= 0 for x in H + A))):
                    continue
                att = lambda l: (sum(x[kf] for x in l) + 4 * mid) / (len(l) + 4) / mid  # noqa: E731
                dfn = lambda l: (sum(x[ka] for x in l) + 4 * mid) / (len(l) + 4) / mid  # noqa: E731
                pm = poisson_maerkte(sh * att(H) * dfn(A), sa * att(A) * dfn(H))
                for k, v in pm.items():
                    z[f"po{name}_{k}"] = v
        Z.append(z)
        # --- nachtragen ---
        gh, ga = m["homeGoalCount"], m["awayGoalCount"]
        xh, xa = m.get("team_a_xg") or 0, m.get("team_b_xg") or 0
        sh_, sa_ = max(m.get("team_a_shotsOnTarget") or 0, 0), max(m.get("team_b_shotsOnTarget") or 0, 0)
        bh, ba = max(m.get("team_a_possession") or 0, 0), max(m.get("team_b_possession") or 0, 0)
        hatx = xh > 0 and xa > 0
        H.append(dict(heim=True, gf=gh, ga=ga, gd=gh - ga, xf=xh, xa=xa, xgd=(xh - xa) if hatx else np.nan, sd=sh_ - sa_, bp=bh if bh > 0 else np.nan))
        A.append(dict(heim=False, gf=ga, ga=gh, gd=ga - gh, xf=xa, xa=xh, xgd=(xa - xh) if hatx else np.nan, sd=sa_ - sh_, bp=ba if ba > 0 else np.nan))
        ls += np.array([1, gh, ga, xh if hatx else 0, xa if hatx else 0])
        pi_update(pi_t, th, ta, gh - ga)
        if hatx:
            pi_update(pi_x, th, ta, xh - xa)
        e = 1 / (1 + 10 ** (-(elo[th] + 60 - elo[ta]) / 400))
        d = abs(gh - ga)
        kk = 20 * (1 if d <= 1 else 1.5 if d == 2 else 1.75 + (d - 3) / 8)
        s = 1 if gh > ga else 0.5 if gh == ga else 0
        elo[th] += kk * (s - e)
        elo[ta] -= kk * (s - e)
        letzt[th] = letzt[ta] = m["date_unix"]
    namen = sorted({k for z in Z for k in z})
    X = np.array([[z.get(k, np.nan) for k in namen] for z in Z], float)
    markt = dict(mu=mu, de=de, m_H=p1[:, 0], m_D=p1[:, 1], m_A=p1[:, 2], m_O25=po[:, 0], m_BT=pb[:, 0], m_O15=p15[:, 0], m_O35=p35[:, 0],
                 rand_1x2=1 / np.where(f("odds_ft_1") > 1, f("odds_ft_1"), np.nan) + 1 / np.where(f("odds_ft_x") > 1, f("odds_ft_x"), np.nan)
                 + 1 / np.where(f("odds_ft_2") > 1, f("odds_ft_2"), np.nan), **quer)
    for k, v in markt.items():
        namen.append(k)
        X = np.column_stack([X, v])
    gh, ga = f("homeGoalCount"), f("awayGoalCount")
    ziele = {"Heimsieg": (gh > ga, p1[:, 0], f("odds_ft_1"), None), "Remis": (gh == ga, p1[:, 1], f("odds_ft_x"), None),
             "Auswärtssieg": (gh < ga, p1[:, 2], f("odds_ft_2"), None), "Über 2,5": (gh + ga > 2.5, po[:, 0], f("odds_ft_over25"), f("odds_ft_under25")),
             "Beide treffen – Ja": ((gh > 0) & (ga > 0), pb[:, 0], f("odds_btts_yes"), f("odds_btts_no")),
             "Über 1,5": (gh + ga > 1.5, p15[:, 0], f("odds_ft_over15"), f("odds_ft_under15")),
             "Über 3,5": (gh + ga > 3.5, p35[:, 0], f("odds_ft_over35"), f("odds_ft_under35"))}
    per = np.array([bt.per(m["saison"]) for m in sp])
    genug = np.array([z["nH"] >= 5 and z["nA"] >= 5 for z in Z])
    return X, namen, ziele, per, genug, np.array([m["id"] for m in sp]), np.array([m["saison"] for m in sp])


PARAM = dict(objective="binary", learning_rate=0.02, num_leaves=8, min_data_in_leaf=400, feature_fraction=0.7, bagging_fraction=0.7,
             bagging_freq=1, lambda_l2=10.0, verbose=-1, seed=7, num_threads=4)


def ll(p, y):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def ertrag(p, y, q, schwelle):
    w = (q > 1) & (p * q >= 1 + schwelle)
    if w.sum() < 40:
        return f"– ({int(w.sum())})"
    r = q[w] * y[w] - 1
    return f"{100 * r.mean():+.1f} % (±{200 * r.std() / math.sqrt(w.sum()):.1f}; {int(w.sum())})"


def lauf(X, namen, y, pm, q_ja, q_nein, per, genug, lern, halt, test, spalten, runden=None):
    ok = np.isfinite(pm) & genug & (q_ja > 1)
    cat = [spalten.index(namen.index("liga"))] if namen.index("liga") in spalten else []
    def satz(p):
        m = ok & np.isin(per, p)
        return lgb.Dataset(X[m][:, spalten], label=y[m].astype(float), init_score=cq.logit(pm[m]), categorical_feature=cat, free_raw_data=False), m
    dl, _ = satz(lern)
    if runden is None:
        dh, mh = satz(halt)
        mod = lgb.train(PARAM, dl, num_boost_round=1500, valid_sets=[dh], callbacks=[lgb.early_stopping(100, verbose=False)])
        runden = max(mod.best_iteration, 1)
    else:
        mod = lgb.train(PARAM, dl, num_boost_round=runden)
    mt = ok & np.isin(per, test)
    p = 1 / (1 + np.exp(-(cq.logit(pm[mt]) + mod.predict(X[mt][:, spalten], num_iteration=runden, raw_score=True))))
    return mod, runden, mt, p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--preise", default="", help="Ordner mit dem Quotenvergleich vieler Anbieter (c_quer_preis.py sammeln)")
    arg = ap.parse_args()
    X, namen, ziele, per, genug, ids, saison = merkmale(arg.cache)
    pool, vorh = [], {}
    P("## System G („Verbund“) · Probe")
    P(f"- Spiele: {len(X)} · mit mindestens 5 Saisonspielen je Team: {int(genug.sum())} (A1 {int((genug & (per == 'A1')).sum())}, A2 {int((genug & (per == 'A2')).sum())}, "
      f"B {int((genug & (per == 'B')).sum())}) · Merkmale: {len(namen)}")
    alle_sp = list(range(len(namen)))
    nur_markt = [i for i, k in enumerate(namen) if k.startswith(("m_", "q_", "mu", "de", "rand", "liga"))]
    ohne_quer = [i for i, k in enumerate(namen) if not k.startswith("q_")]
    for name, (y, pm, q_ja, q_nein) in ziele.items():
        y = y.astype(float)
        P(f"\n### {name}")
        mod, runden, mt, p = lauf(X, namen, y, pm, q_ja, q_nein, per, genug, ("A1",), ("A2",), ("B",), alle_sp)
        base, verb = ll(pm[mt], y[mt]), ll(p, y[mt])
        d = verb - base
        P(f"- gelernt an A1, Abbruch an A2 nach {runden} Runden · Test B ({int(mt.sum())} Spiele): Log-Verlust Markt {base.mean():.5f} · Verbund {verb.mean():.5f} → "
          f"{d.mean():+.5f} (±{2 * d.std() / math.sqrt(len(d)):.5f}){'*' if abs(d.mean()) > 2 * d.std() / math.sqrt(len(d)) else ''}")
        _, _, mt2, p2 = lauf(X, namen, y, pm, q_ja, q_nein, per, genug, ("A1", "A2"), None, ("B",), alle_sp, runden=runden)
        d2 = ll(p2, y[mt2]) - base
        P(f"- gelernt an A1+A2 ({runden} Runden) · Test B: Verbund {ll(p2, y[mt2]).mean():.5f} → {d2.mean():+.5f} (±{2 * d2.std() / math.sqrt(len(d2)):.5f})"
          f"{'*' if abs(d2.mean()) > 2 * d2.std() / math.sqrt(len(d2)) else ''}")
        for lab, sp_ in (("nur Markt und Quermarkt (ohne Ranglisten und Tor-Rechnung)", nur_markt), ("ohne Quermarkt", ohne_quer)):
            _, r3, mt3, p3 = lauf(X, namen, y, pm, q_ja, q_nein, per, genug, ("A1",), ("A2",), ("B",), sp_)
            d3 = ll(p3, y[mt3]) - base
            P(f"  - Gegenprobe {lab}: {d3.mean():+.5f} (±{2 * d3.std() / math.sqrt(len(d3)):.5f}; {r3} Runden)")
        vorh[name] = dict(zip(ids[mt2].tolist(), p2.tolist()))
        for seite, pp, yy, qq in (("ja", p2, y[mt2], q_ja[mt2]),) + ((("nein", 1 - p2, 1 - y[mt2], q_nein[mt2]),) if q_nein is not None else ()):
            w = (qq > 1) & (pp * qq >= 1.0)
            pool += [(name, seite, int(sa), float(a), float(b_), float(c)) for sa, a, b_, c in zip(saison[mt2][w], yy[w], qq[w], pp[w] * qq[w] - 1)]
        P("- Ertrag auf B, wenn Modell × Quote den Einsatz übersteigt (Modell aus A1+A2):")
        for s in (0.0, 0.02, 0.05):
            z = f"  - Vorteil ≥ {100 * s:.0f} %: Ja-Seite {ertrag(p2, y[mt2], q_ja[mt2], s)}"
            if q_nein is not None:
                z += f" · Nein-Seite {ertrag(1 - p2, 1 - y[mt2], q_nein[mt2], s)}"
            P(z)
        P(f"  - zum Vergleich blind: Ja-Seite {ertrag(np.ones(int(mt2.sum())), y[mt2], q_ja[mt2], -1.0)}"
          + (f" · Nein-Seite {ertrag(np.ones(int(mt2.sum())), 1 - y[mt2], q_nein[mt2], -1.0)}" if q_nein is not None else ""))
        imp = sorted(zip(mod.feature_importance("gain"), [namen[i] for i in alle_sp]), reverse=True)[:8]
        ges = sum(g for g, _ in sorted(zip(mod.feature_importance("gain"), namen), reverse=True)) or 1
        P("- wichtigste Merkmale (Anteil am Lerngewinn): " + " · ".join(f"{k} {100 * g / ges:.0f} %" for g, k in imp if g > 0))

    def kurz(T):
        if len(T) < 40:
            return f"– ({len(T)})"
        r = np.array([q * y - 1 for _, _, _, y, q, _ in T])
        return f"{100 * r.mean():+.1f} % (±{200 * r.std() / math.sqrt(len(r)):.1f}; {len(r)})"
    P("\n### Alle Märkte zusammen – jede Wette auf B, bei der Modell × Quote den Einsatz übersteigt (FootyStats-Quote)")
    for s in (0.0, 0.02, 0.05):
        T = [t for t in pool if t[5] >= s]
        P(f"- Vorteil ≥ {100 * s:.0f} %: {kurz(T)} · 2025/26 {kurz([t for t in T if t[2] == 5])} · 2026/27 {kurz([t for t in T if t[2] == 6])}")
    P("- nach Markt (Vorteil ≥ 0 %): " + " · ".join(f"{n} {kurz([t for t in pool if t[0] == n])}" for n in ziele))
    if arg.preise:
        import statistics
        import c_quer_preis as cp
        KEY = {"Heimsieg": (("FT", "1"), None), "Remis": (("FT", "X"), None), "Auswärtssieg": (("FT", "2"), None),
               "Über 2,5": (("OU", "Over 2.5"), ("OU", "Under 2.5")), "Beide treffen – Ja": (("BT", "Yes"), ("BT", "No")),
               "Über 1,5": (("OU", "Over 1.5"), ("OU", "Under 1.5")), "Über 3,5": (("OU", "Over 3.5"), ("OU", "Under 3.5"))}
        D = cp.lies(arg.preise)
        T, n_sp = collections.defaultdict(list), 0
        for d in D:
            if d["id"] not in vorh["Heimsieg"]:
                continue
            n_sp += 1
            gh, ga = d["gh"], d["ga"]
            y = {"Heimsieg": gh > ga, "Remis": gh == ga, "Auswärtssieg": gh < ga, "Über 2,5": gh + ga > 2.5, "Beide treffen – Ja": gh > 0 and ga > 0,
                 "Über 1,5": gh + ga > 1.5, "Über 3,5": gh + ga > 3.5}
            for name, (kj, kn) in KEY.items():
                pj = vorh[name].get(d["id"])
                if pj is None:
                    continue
                for key, pp, yy in ((kj, pj, y[name]), (kn, 1 - pj, not y[name])):
                    if key is None:
                        continue
                    w = {a: x for a, x in d["q"].get(key, {}).items() if a not in cp.NICHT_WEICH}
                    if len(w) < 3:
                        continue
                    qb, mitte = max(w.values()), statistics.median(w.values())
                    hies = [x for a, x in w.items() if a in cp.HIESIG]
                    for lab, q in (("bester Preis (mit Deckel 8 %)", qb if qb <= 1.08 * mitte else None), ("Mitte der Anbieter", mitte),
                                   ("bester Preis hiesiger Anbieter", max(hies) if len(hies) >= 2 and max(hies) <= 1.08 * mitte else None)):
                        if q and pp * q >= 1.0:
                            T[lab].append((name, "", 0, float(yy), q, pp * q - 1))
                            T[lab + " · Vorteil ≥ 2 %"] += [(name, "", 0, float(yy), q, pp * q - 1)] if pp * q >= 1.02 else []
        P(f"\n### Verbund und Preisvergleich zusammen – Spiele des Zeitraums B in der Preis-Probe: {n_sp}")
        for lab in sorted(T):
            P(f"- {lab}: {kurz(T[lab])}")
        P("- nach Markt (bester Preis mit Deckel, Vorteil ≥ 0 %): " + " · ".join(f"{n} {kurz([t for t in T['bester Preis (mit Deckel 8 %)'] if t[0] == n])}" for n in KEY))


if __name__ == "__main__":
    main()
