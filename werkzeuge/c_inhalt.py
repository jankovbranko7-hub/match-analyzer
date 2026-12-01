#!/usr/bin/env python3
"""Was steckt in den Quoten? (Forschung, 01.12.2026 – Frage des Nutzers: was in den Sieg-Quoten, in den Quoten für
Über/Unter 2,5 und für „Beide treffen“ Ja/Nein alles drinsteht.)

Vier Fragen je Markt, beantwortet an alten Spielen (FootyStats `league-matches`, 46 Ligen, 2020/21 bis heute):
  1. Preis: Wie viel behält der Anbieter ein (Marge), und wer zahlt sie – die wahrscheinliche oder die unwahrscheinliche Seite?
  2. Ehrlichkeit: Tritt ein, was die Quote sagt (Markt-Wahrscheinlichkeit gegen tatsächliche Häufigkeit)?
  3. Inhalt: Wie viel der Quote lässt sich aus öffentlichen Zahlen nachbauen – und aus welchen (Liga, langfristige Stärke,
     Saisonstärke, Form, Tor-Profil, Umstände)? Gelernt an 2020/21–2024/25, gemessen an 2025/26–2026/27.
  4. Mehrwissen: Was die Quote über diese Zahlen hinaus enthält – ist das echtes Wissen (sagt es Ergebnisse voraus)?
Dazu: Wie stark hängen die drei Märkte aneinander (lässt sich „Beide treffen“ aus Sieg- und Tor-Quote ableiten)?

Aufruf:  python3 -I werkzeuge/c_inhalt.py --cache <Ordner im Format von e_daten.py / h_daten.py>
Forschung – ändert keine Regel und kein System.
"""
import argparse
import math
import os
import sys

import lightgbm as lgb
import numpy as np
from sklearn.linear_model import Ridge

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c_quer as cq  # noqa: E402
import g_verbund as gv  # noqa: E402

P = print
GRUPPEN = {
    "Liga und Jahreszeit": ("liga_", "monat"),
    "langfristige Stärke (Ranglisten über Jahre)": ("pi_", "pix_", "elo_d"),
    "Stärke dieser Saison (Punkte, Tore, xG, Schüsse)": ("ppg_d", "gd_d", "xgd_d", "sot_d", "ppg_ort"),
    "Form der letzten 5 Spiele": ("f5_d",),
    "Tor-Profil beider Teams (Tore, xG, Tor-Rechnung)": ("tore_s", "xg_s", "bes_s", "pot_", "pox_"),
    "Umstände (Ruhetage, Saisonphase)": ("ruhe_", "nH", "nA"),
}


def r2(y, p):
    return 1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    arg = ap.parse_args()
    X, namen, ziele, per, genug, ids, saison = gv.merkmale(arg.cache)
    idx = {k: i for i, k in enumerate(namen)}
    liga = X[:, idx["liga"]].astype(int)
    D = np.zeros((len(X), liga.max() + 1))
    D[np.arange(len(X)), liga] = 1
    stat = [k for k in namen if not k.startswith(("m_", "q_", "mu", "de", "rand", "liga", "saison"))]
    F = np.column_stack([np.nan_to_num(X[:, [idx[k] for k in stat]], nan=0.0), D])
    fn = stat + [f"liga_{i}" for i in range(D.shape[1])]
    lern, test = genug & np.isin(per, ("A1", "A2")), genug & (per == "B")
    mu_, sd_ = F[lern].mean(axis=0), F[lern].std(axis=0) + 1e-9
    F = (F - mu_) / sd_
    gh_ga = {n: z for n, z in ziele.items()}
    P("## Was steckt in den Quoten?")
    P(f"- Spiele: {len(X)} · mit mindestens 5 Saisonspielen je Team: {int(genug.sum())} · gelernt an {int(lern.sum())} (2020/21–2024/25), gemessen an {int(test.sum())} (2025/26–2026/27)")

    maerkte = (("Heimsieg", "Heimsieg"), ("Auswärtssieg", "Auswärtssieg"), ("Über 2,5", "Über 2,5"), ("Beide treffen – Ja", "Beide treffen – Ja"))
    P("\n### 1 · Preis: die Marge und wer sie zahlt (Ertrag je Einsatz bei blindem Spielen, alle Spiele)")
    for name in ("Heimsieg", "Remis", "Auswärtssieg", "Über 2,5", "Beide treffen – Ja"):
        y, pm, q_ja, q_nein = ziele[name]
        seiten = [(name, y.astype(float), pm, q_ja)]
        if q_nein is not None:
            seiten.append((name.replace("Über", "Unter").replace("– Ja", "– Nein"), 1 - y.astype(float), 1 - pm, q_nein))
        for lab, yy, pp, qq in seiten:
            ok = np.isfinite(pp) & (qq > 1)
            z = []
            for lo, hi in ((0, .25), (.25, .4), (.4, .55), (.55, .7), (.7, 1.01)):
                m = ok & (pp >= lo) & (pp < hi)
                z.append(f"{100 * lo:.0f}–{100 * min(hi, 1):.0f} %: {100 * (qq[m] * yy[m] - 1).mean():+.1f} % ({int(m.sum())})" if m.sum() >= 300 else f"{100 * lo:.0f}–{100 * min(hi, 1):.0f} %: –")
            P(f"- {lab}: gesamt {100 * (qq[ok] * yy[ok] - 1).mean():+.1f} % · nach Markt-Wahrscheinlichkeit: " + " · ".join(z))
    f = lambda a, b: np.where((a > 1) & (b > 1), 1 / np.where(a > 1, a, 1) + 1 / np.where(b > 1, b, 1), np.nan)  # noqa: E731
    q1, qx, q2 = ziele["Heimsieg"][2], ziele["Remis"][2], ziele["Auswärtssieg"][2]
    ok3 = (q1 > 1) & (qx > 1) & (q2 > 1)
    P(f"- Aufschlag des Anbieters (Summe der Kehrwerte minus 1): Sieg/Remis/Sieg {100 * np.nanmean((1 / q1 + 1 / qx + 1 / q2)[ok3] - 1):.1f} % · "
      f"Über/Unter 2,5 {100 * np.nanmean(f(ziele['Über 2,5'][2], ziele['Über 2,5'][3]) - 1):.1f} % · Beide treffen {100 * np.nanmean(f(ziele['Beide treffen – Ja'][2], ziele['Beide treffen – Ja'][3]) - 1):.1f} %")

    P("\n### 2 · Ehrlichkeit: Markt-Wahrscheinlichkeit gegen tatsächliche Häufigkeit (alle Spiele)")
    for name in ("Heimsieg", "Remis", "Auswärtssieg", "Über 2,5", "Beide treffen – Ja"):
        y, pm, _, _ = ziele[name]
        ok = np.isfinite(pm)
        kanten = np.quantile(pm[ok], [0, .1, .3, .5, .7, .9, 1.0])
        z = []
        for lo, hi in zip(kanten[:-1], kanten[1:]):
            m = ok & (pm >= lo) & (pm <= hi)
            z.append(f"{100 * pm[m].mean():.0f} → {100 * y[m].mean():.0f}")
        P(f"- {name} (Markt sagt % → eingetroffen %): " + " · ".join(z))

    P("\n### 3 · Inhalt: Wie viel der Quote lässt sich aus öffentlichen Zahlen nachbauen? (Anteil erklärt, gemessen am ungesehenen Zeitraum)")
    reste = {}
    for name, _ in maerkte:
        y, pm, _, _ = ziele[name]
        ok = np.isfinite(pm)
        t = cq.logit(pm)
        ml, mt = lern & ok, test & ok
        lin = Ridge(alpha=10.0).fit(F[ml], t[ml])
        g = lgb.train(dict(objective="regression", learning_rate=0.05, num_leaves=31, min_data_in_leaf=200, feature_fraction=0.8, verbose=-1, seed=7, num_threads=4),
                      lgb.Dataset(np.column_stack([X[ml][:, [idx[k] for k in stat]], liga[ml]]), label=t[ml], categorical_feature=[len(stat)]), num_boost_round=600)
        pg = g.predict(np.column_stack([X[:, [idx[k] for k in stat]], liga]))
        reste[name] = (t - pg, pg, ok)
        P(f"- **{name}**: aus allen Zahlen zusammen erklärt {100 * r2(t[mt], lin.predict(F[mt])):.0f} % (einfache Rechnung) bzw. {100 * r2(t[mt], pg[mt]):.0f} % (lernendes Modell)")
        for gname, praef in GRUPPEN.items():
            sp = [i for i, k in enumerate(fn) if k.startswith(praef)]
            rest = [i for i in range(len(fn)) if i not in sp]
            allein = Ridge(alpha=10.0).fit(F[ml][:, sp], t[ml])
            ohne = Ridge(alpha=10.0).fit(F[ml][:, rest], t[ml])
            P(f"  - {gname}: allein {100 * r2(t[mt], allein.predict(F[mt][:, sp])):.0f} % · fehlt sie, sinkt das Ganze um "
              f"{100 * (r2(t[mt], lin.predict(F[mt])) - r2(t[mt], ohne.predict(F[mt][:, rest]))):.1f} Punkte")

    P("\n### 4 · Mehrwissen: Was die Quote über die Zahlen hinaus enthält – sagt es Ergebnisse voraus? (ungesehener Zeitraum)")
    for name, _ in maerkte:
        y, pm, _, _ = ziele[name]
        rest, pg, ok = reste[name]
        mt = test & ok
        yy = y[mt].astype(float)
        b, se = cq.fit(np.column_stack([np.ones(mt.sum()), pg[mt], rest[mt]]), yy)
        ps = 1 / (1 + np.exp(-pg[mt]))
        ll_s, ll_m = gv.ll(ps, yy).mean(), gv.ll(pm[mt], yy).mean()
        ll_0 = gv.ll(np.full(mt.sum(), yy.mean()), yy).mean()
        P(f"- {name}: Gewicht des Nachbaus {b[1]:.2f} · Gewicht des Mehrwissens {b[2]:.2f} (±{2 * se[2]:.2f}) – 1,00 hieße: voll zu glauben. "
          f"Vorhersagegüte: ohne alles {ll_0:.4f} · Nachbau aus Zahlen {ll_s:.4f} · Quote {ll_m:.4f} → von dem, was die Quote weiß, steckt "
          f"{100 * (ll_0 - ll_s) / (ll_0 - ll_m):.0f} % schon in den Zahlen")
        gross = np.abs(rest[mt]) >= np.quantile(np.abs(rest[mt]), 0.9)
        hoch = gross & (rest[mt] > 0)
        tief = gross & (rest[mt] < 0)
        P(f"  - wo die Quote am weitesten vom Nachbau abweicht (je 5 % der Spiele): Quote höher – Nachbau {100 * ps[hoch].mean():.0f} %, Quote {100 * pm[mt][hoch].mean():.0f} %, "
          f"eingetroffen {100 * yy[hoch].mean():.0f} % · Quote tiefer – Nachbau {100 * ps[tief].mean():.0f} %, Quote {100 * pm[mt][tief].mean():.0f} %, eingetroffen {100 * yy[tief].mean():.0f} %")

    P("\n### 5 · Wie hängen die drei Märkte aneinander? (alle Spiele mit allen Quoten)")
    mH, mD, mA = (ziele[k][1] for k in ("Heimsieg", "Remis", "Auswärtssieg"))
    mO, mB = ziele["Über 2,5"][1], ziele["Beide treffen – Ja"][1]
    ok = np.isfinite(mH) & np.isfinite(mO) & np.isfinite(mB)
    lg = cq.logit
    def anteil(ziel, *eing):
        A = np.column_stack([np.ones(ok.sum())] + [e[ok] for e in eing])
        k, *_ = np.linalg.lstsq(A, ziel[ok], rcond=None)
        return 100 * r2(ziel[ok], A @ k)
    fav = np.abs(lg(mH) - lg(mA))
    P(f"- „Beide treffen“ aus der Tor-Quote allein: {anteil(lg(mB), lg(mO)):.0f} % · aus Tor-Quote und Sieg-Quoten: {anteil(lg(mB), lg(mO), fav, fav ** 2, lg(mD)):.0f} %")
    P(f"- Tor-Quote aus den Sieg-Quoten allein: {anteil(lg(mO), fav, fav ** 2, lg(mD)):.0f} % · Remis-Quote aus Tor-Quote und Abstand der Sieg-Quoten: {anteil(lg(mD), lg(mO), fav, fav ** 2):.0f} %")
    P(f"- Sieg-Quote (Heim gegen Gast) aus der Tor-Quote allein: {anteil(lg(mH) - lg(mA), lg(mO)):.0f} %")
    for lab, m in (("ausgeglichenes Spiel (Sieg-Quoten nah beieinander)", fav < np.nanquantile(fav[ok], 0.33)), ("klarer Favorit", fav > np.nanquantile(fav[ok], 0.67))):
        mm = ok & m
        P(f"  - {lab}: Markt sagt Über 2,5 {100 * mO[mm].mean():.0f} %, Beide treffen {100 * mB[mm].mean():.0f} %, Remis {100 * mD[mm].mean():.0f} %")


if __name__ == "__main__":
    main()
