#!/usr/bin/env python3
"""System H („Schattenmarkt“) – eigenes Modell von Claude (01.12.2026, Auftrag des Nutzers: ein eigenständiges Modell auf den
FootyStats-Daten, nicht aus dem Netz zusammengesucht).

Eigener Gedanke: Der Hauptmarkt (Sieg, Über/Unter 2,5) ist nicht zu schlagen – das haben alle Prüfungen dieses Projekts gezeigt.
Aber jedes Spiel hat Märkte **im Schatten** des Hauptmarkts: Ecken, erste und zweite Halbzeit, Halbzeitstand. Dort setzen die
Anbieter weniger scharfe Preise, und in den Daten liegt viel, was bisher niemand hier genutzt hat. Das Modell

  1. liest aus dem scharfen Hauptmarkt, **wer das Spiel bestimmt und wie viel darin passiert** (Torbild: Tore gesamt, Abstand);
  2. kennt je Team, **wie aus Druck Ecken werden** (Ecken je gefährlichem Angriff, Ecken für/gegen, Anteil vor der Pause),
     wie viel es vor und nach der Pause trifft und kassiert, und wie lange es in Spielen führt oder zurückliegt
     (aus den Torminuten) – denn wer zurückliegt, drückt, und wer drückt, holt Ecken;
  3. liest die **Eckenleiter** (Quoten für über 7,5 bis 11,5) und die Halbzeit-Märkte **gegeneinander** und gegen das Torbild;
  4. startet beim Preis des Schattenmarkts selbst und lernt nur die Korrektur (Gradient Boosting mit dem Markt als
     Ausgangswert, wie in `g_verbund.py`). Findet es nichts, bleibt der Markt stehen.

Prüfung wie bei System G: lernen an A1 (2020/21–2022/23), Abbruchpunkt an A2 (2023/24–2024/25), Test an B (2025/26–2026/27).
Maß: Log-Verlust gegen den Markt und Ertrag je Einsatz, wenn Modell × Quote den Einsatz übersteigt (± 2 Standardfehler).

Daten: `h_daten.py holen --cache <Ordner>` (FootyStats `league-matches`, 46 Ligen, alle Felder).
Aufruf:  python3 -I werkzeuge/h_schatten.py --cache <Ordner>
Forschung – ändert keine Regel und kein System.
"""
import argparse
import collections
import math
import os
import re
import sys

import warnings

import numpy as np
from scipy.stats import poisson

warnings.filterwarnings("ignore", category=RuntimeWarning)      # Mittelwerte über leere Listen sind hier gewollt (→ NaN)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b_torsaetze as bt  # noqa: E402
import c_quer as cq  # noqa: E402
import g_verbund as gv  # noqa: E402

P = print
LINIEN = (7.5, 8.5, 9.5, 10.5, 11.5)
KEYS = ("cf", "ca", "fhc", "daf", "daa", "atf", "ata", "shf", "sha", "sof", "soa", "gkf", "gka", "thf", "fkf", "fof", "off", "poss", "lead",
        "trail", "htf", "hta", "g2f", "g2a", "gf", "ga", "xf", "xa")


def zahl(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return np.nan
    return x if x >= 0 else np.nan


def minuten(liste):
    out = []
    for t in liste or []:
        m = re.match(r"\s*(\d+)", str(t))
        if m:
            out.append(min(90, int(m.group(1))))
    return out


def fuehrung(m):
    """Minuten, die Heim bzw. Gast führen (aus den Torminuten); NaN, wenn die Torminuten nicht zur Torzahl passen."""
    th, ta = minuten(m.get("homeGoals")), minuten(m.get("awayGoals"))
    if len(th) != m["homeGoalCount"] or len(ta) != m["awayGoalCount"]:
        return np.nan, np.nan
    ev = sorted([(t, 1) for t in th] + [(t, -1) for t in ta])
    d, t0, lh, la = 0, 0, 0.0, 0.0
    for t, s in ev + [(90, 0)]:
        lh += (t - t0) * (d > 0)
        la += (t - t0) * (d < 0)
        d, t0 = d + s, t
    return lh, la


def lam_aus(p, linie):
    """Mittelwert einer Poisson-Verteilung, bei der „über <linie>“ die Wahrscheinlichkeit p hat (je Zeile)."""
    lo, hi = np.full(len(p), 0.5), np.full(len(p), 25.0)
    for _ in range(40):
        mid = (lo + hi) / 2
        zu_hoch = poisson.sf(math.floor(linie), mid) > p
        lo, hi = np.where(zu_hoch, lo, mid), np.where(zu_hoch, mid, hi)
    out = (lo + hi) / 2
    out[~np.isfinite(p)] = np.nan
    return out


def lade(cache, mit_offenen=False):
    """Alle abgeschlossenen Ligaspiele im Cache (wie `b_torsaetze.alle`); mit `mit_offenen` auch die noch nicht gespielten."""
    import json
    import time
    out, jetzt = [], time.time()
    for l in json.load(open(os.path.join(cache, "league-list.json")))["data"]:
        if l["name"] in bt.AUSSEN:
            continue
        for x in l["season"]:
            f = os.path.join(cache, f"e_{x['id']}.json")
            if str(x["year"]) not in bt.JAHRE or not os.path.exists(f):
                continue
            for m in json.load(open(f)):
                offen = mit_offenen and m["status"] == "incomplete" and (m.get("date_unix") or 0) > jetzt - 3 * 3600
                if m["status"] != "complete" and not offen:
                    continue
                m["liga"], m["saison"] = l["name"], bt.JAHRE[str(x["year"])]
                out.append(m)
    out.sort(key=lambda m: (m["date_unix"], m["id"]))
    return out


ECKEN = ("Ecken über 8,5", "Ecken über 9,5", "Ecken über 10,5", "Ecken: Heim mehr", "Ecken: Gast mehr")


def merkmale(cache, mit_offenen=False):
    sp = lade(cache, mit_offenen)
    runden = collections.Counter((m["liga"], m["saison"], m["roundID"]) for m in sp)
    sp = [m for m in sp if runden[(m["liga"], m["saison"], m["roundID"])] >= 10]
    f = lambda k: np.array([float(m.get(k) or 0) for m in sp])  # noqa: E731
    z = lambda k: np.array([zahl(m.get(k)) for m in sp])  # noqa: E731
    paar = lambda a, b: cq.potenz(np.column_stack([f(a), f(b)]))  # noqa: E731
    drei = lambda a, b, c: cq.potenz(np.column_stack([f(a), f(b), f(c)]))  # noqa: E731
    lg = cq.logit
    p1 = drei("odds_ft_1", "odds_ft_x", "odds_ft_2")
    po = paar("odds_ft_over25", "odds_ft_under25")
    ok = np.isfinite(p1[:, 0]) & np.isfinite(po[:, 0])
    mu, de = np.full(len(sp), np.nan), np.full(len(sp), np.nan)
    mu[ok], de[ok] = cq.torbild(p1[ok], po[ok, 0])
    M = dict(mu=mu, de=de, m_H=p1[:, 0], m_D=p1[:, 1], m_A=p1[:, 2])
    # Eckenleiter
    pc = {L: paar(f"odds_corners_over_{str(L).replace('.', '')}", f"odds_corners_under_{str(L).replace('.', '')}") for L in LINIEN}
    lam = {L: lam_aus(pc[L][:, 0], L) for L in LINIEN}
    M["e_lam"] = lam[9.5]
    for L in LINIEN:
        M[f"e_p{int(L * 10)}"] = pc[L][:, 0]
        if L != 9.5:
            M[f"e_leiter{int(L * 10)}"] = lam[L] - lam[9.5]
    pcx = drei("odds_corners_1", "odds_corners_x", "odds_corners_2")
    M.update(e_1=pcx[:, 0], e_2=pcx[:, 2], e_quer=lg(pcx[:, 0] / (pcx[:, 0] + pcx[:, 2])) - lg(p1[:, 0] / (p1[:, 0] + p1[:, 2])))
    # Halbzeit-Märkte
    h1 = {L: paar(f"odds_1st_half_over{L}", f"odds_1st_half_under{L}") for L in ("05", "15")}
    h2 = {L: paar(f"odds_2nd_half_over{L}", f"odds_2nd_half_under{L}") for L in ("05", "15")}
    r1, r2 = drei("odds_1st_half_result_1", "odds_1st_half_result_x", "odds_1st_half_result_2"), drei("odds_2nd_half_result_1", "odds_2nd_half_result_x", "odds_2nd_half_result_2")
    M.update(h1_o05=h1["05"][:, 0], h1_o15=h1["15"][:, 0], h2_o05=h2["05"][:, 0], h2_o15=h2["15"][:, 0], r1_1=r1[:, 0], r1_x=r1[:, 1], r1_2=r1[:, 2],
             r2_1=r2[:, 0], r2_x=r2[:, 1], r2_2=r2[:, 2])
    m1, m2 = 0.44 * mu, 0.56 * mu
    M.update(q_h1o05=lg(1 - np.exp(-m1)) - lg(h1["05"][:, 0]), q_h1o15=lg(1 - np.exp(-m1) * (1 + m1)) - lg(h1["15"][:, 0]),
             q_h2o15=lg(1 - np.exp(-m2) * (1 + m2)) - lg(h2["15"][:, 0]), q_h1h2=lg(h1["05"][:, 0]) - lg(h2["05"][:, 0]))

    hist = collections.defaultdict(list)
    liga_s = collections.defaultdict(lambda: np.zeros(4))      # (liga, saison) → [n, Ecken, HZ-Tore, Tore]
    ligacode = {L: i for i, L in enumerate(sorted({m["liga"] for m in sp}))}
    Z = []
    mit = lambda l, k: float(np.nanmean([x[k] for x in l])) if l and not all(np.isnan(x[k]) for x in l) else np.nan  # noqa: E731
    for m in sp:
        L, S = m["liga"], m["saison"]
        H, A = hist[(L, S, m["homeID"])], hist[(L, S, m["awayID"])]
        hh, aa = [x for x in H if x["heim"]], [x for x in A if not x["heim"]]
        zl = dict(liga=ligacode[L], monat=__import__("time").gmtime(m["date_unix"]).tm_mon, nH=len(H), nA=len(A))
        for k in KEYS:
            zl[f"H_{k}"], zl[f"A_{k}"] = mit(H, k), mit(A, k)
        for k in ("cf", "ca", "gf", "ga", "htf", "hta", "daf", "daa"):
            zl[f"Ho_{k}"], zl[f"Ao_{k}"] = mit(hh, k), mit(aa, k)
        zl["erw_eh"] = np.nanmean([zl["Ho_cf"], zl["Ao_ca"]]) if hh and aa else np.nan
        zl["erw_ea"] = np.nanmean([zl["Ao_cf"], zl["Ho_ca"]]) if hh and aa else np.nan
        zl["erw_e"], zl["erw_ed"] = zl["erw_eh"] + zl["erw_ea"], zl["erw_eh"] - zl["erw_ea"]
        zl["H_eda"] = zl["H_cf"] / zl["H_daf"] if zl["H_daf"] and zl["H_daf"] > 0 else np.nan     # Ecken je gefährlichem Angriff
        zl["A_eda"] = zl["A_cf"] / zl["A_daf"] if zl["A_daf"] and zl["A_daf"] > 0 else np.nan
        zl["erw_hz"] = np.nanmean([zl["H_htf"], zl["A_hta"]]) + np.nanmean([zl["A_htf"], zl["H_hta"]]) if H and A else np.nan
        zl["erw_2h"] = np.nanmean([zl["H_g2f"], zl["A_g2a"]]) + np.nanmean([zl["A_g2f"], zl["H_g2a"]]) if H and A else np.nan
        ls = liga_s[(L, S)]
        zl["liga_e"], zl["liga_hz"] = (ls[1] / ls[0], ls[2] / max(ls[3], 1)) if ls[0] >= 20 else (np.nan, np.nan)
        Z.append(zl)
        if m["status"] != "complete":
            continue
        # --- nachtragen ---
        g = lambda k: (zahl(m.get(f"team_a_{k}")), zahl(m.get(f"team_b_{k}")))  # noqa: E731
        (ch, ca), (fh, fa), (dh, da), (ath, ata), (sh, sa), (soh, soa) = g("corners"), g("fh_corners"), g("dangerous_attacks"), g("attacks"), g("shots"), g("shotsOnTarget")
        (gkh, gka), (thh, tha), (fkh, fka), (foh, foa), (ofh, ofa), (bh, ba), (xh, xa) = (g("goalkicks"), g("throwins"), g("freekicks"), g("fouls"), g("offsides"),
                                                                                         g("possession"), g("xg"))
        null = lambda v: np.nan if v == 0 else v  # noqa: E731       (0 heißt bei diesen Zählern meist „nicht erfasst“)
        dh, da, ath, ata, gkh, gka, thh, tha, fkh, fka, bh, ba, xh, xa = map(null, (dh, da, ath, ata, gkh, gka, thh, tha, fkh, fka, bh, ba, xh, xa))
        gh, ga = m["homeGoalCount"], m["awayGoalCount"]
        hth, hta, g2h, g2a = zahl(m.get("ht_goals_team_a")), zahl(m.get("ht_goals_team_b")), zahl(m.get("goals_2hg_team_a")), zahl(m.get("goals_2hg_team_b"))
        if not (hth + g2h == gh and hta + g2a == ga):
            hth = hta = g2h = g2a = np.nan
        lh, la = fuehrung(m)
        H.append(dict(heim=True, cf=ch, ca=ca, fhc=fh / ch if ch and ch > 0 else np.nan, daf=dh, daa=da, atf=ath, ata=ata, shf=sh, sha=sa, sof=soh, soa=soa,
                      gkf=gkh, gka=gka, thf=thh, fkf=fkh, fof=foh, off=ofh, poss=bh, lead=lh, trail=la, htf=hth, hta=hta, g2f=g2h, g2a=g2a, gf=gh, ga=ga, xf=xh, xa=xa))
        A.append(dict(heim=False, cf=ca, ca=ch, fhc=fa / ca if ca and ca > 0 else np.nan, daf=da, daa=dh, atf=ata, ata=ath, shf=sa, sha=sh, sof=soa, soa=soh,
                      gkf=gka, gka=gkh, thf=tha, fkf=fka, fof=foa, off=ofa, poss=ba, lead=la, trail=lh, htf=hta, hta=hth, g2f=g2a, g2a=g2h, gf=ga, ga=gh, xf=xa, xa=xh))
        if not np.isnan(ch + ca):
            ls += np.array([1, ch + ca, 0 if np.isnan(hth + hta) else hth + hta, 0 if np.isnan(hth + hta) else gh + ga])
    namen = sorted({k for zl in Z for k in zl})
    X = np.array([[zl.get(k, np.nan) for k in namen] for zl in Z], float)
    for k, v in M.items():
        namen.append(k)
        X = np.column_stack([X, v])
    ch, ca = z("team_a_corners"), z("team_b_corners")
    hth, hta, g2h, g2a = z("ht_goals_team_a"), z("ht_goals_team_b"), z("goals_2hg_team_a"), z("goals_2hg_team_b")
    gh, ga = f("homeGoalCount"), f("awayGoalCount")
    hz_ok = (hth + g2h == gh) & (hta + g2a == ga)
    e_ok = np.isfinite(ch + ca) & (ch + ca > 0)
    ziele = {}
    for L in (8.5, 9.5, 10.5):
        s = str(L).replace(".", "")
        ziele[f"Ecken über {L}".replace(".", ",")] = ((ch + ca > L), pc[L][:, 0], f(f"odds_corners_over_{s}"), f(f"odds_corners_under_{s}"), e_ok)
    ziele["Ecken: Heim mehr"] = (ch > ca, pcx[:, 0], f("odds_corners_1"), None, e_ok)
    ziele["Ecken: Gast mehr"] = (ch < ca, pcx[:, 2], f("odds_corners_2"), None, e_ok)
    ziele["1. Halbzeit über 0,5"] = (hth + hta > 0.5, h1["05"][:, 0], f("odds_1st_half_over05"), f("odds_1st_half_under05"), hz_ok)
    ziele["1. Halbzeit über 1,5"] = (hth + hta > 1.5, h1["15"][:, 0], f("odds_1st_half_over15"), f("odds_1st_half_under15"), hz_ok)
    ziele["2. Halbzeit über 0,5"] = (g2h + g2a > 0.5, h2["05"][:, 0], f("odds_2nd_half_over05"), f("odds_2nd_half_under05"), hz_ok)
    ziele["2. Halbzeit über 1,5"] = (g2h + g2a > 1.5, h2["15"][:, 0], f("odds_2nd_half_over15"), f("odds_2nd_half_under15"), hz_ok)
    ziele["Pause: Heim führt"] = (hth > hta, r1[:, 0], f("odds_1st_half_result_1"), None, hz_ok)
    ziele["Pause: Remis"] = (hth == hta, r1[:, 1], f("odds_1st_half_result_x"), None, hz_ok)
    ziele["Pause: Gast führt"] = (hth < hta, r1[:, 2], f("odds_1st_half_result_2"), None, hz_ok)
    ziele["2. Halbzeit: Heim gewinnt"] = (g2h > g2a, r2[:, 0], f("odds_2nd_half_result_1"), None, hz_ok)
    ziele["2. Halbzeit: Remis"] = (g2h == g2a, r2[:, 1], f("odds_2nd_half_result_x"), None, hz_ok)
    ziele["2. Halbzeit: Gast gewinnt"] = (g2h < g2a, r2[:, 2], f("odds_2nd_half_result_2"), None, hz_ok)
    per = np.array([bt.per(m["saison"]) for m in sp])
    genug = np.array([zl["nH"] >= 5 and zl["nA"] >= 5 for zl in Z])
    return X, namen, ziele, per, genug, np.array([m["saison"] for m in sp]), sp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--preise", default="", help="Ordner mit dem Quotenvergleich einzelner Anbieter (c_quer_preis.py sammeln)")
    ap.add_argument("--speichern", default="", help="Endmodell der Ecken-Märkte in diesen Ordner schreiben (statt der Probe)")
    arg = ap.parse_args()
    if arg.speichern:
        return endmodell(arg.cache, arg.speichern)
    X, namen, ziele, per, genug, saison, sp = merkmale(arg.cache)
    P("## System H („Schattenmarkt“) · Probe")
    P(f"- Spiele: {len(X)} · mit mindestens 5 Saisonspielen je Team: {int(genug.sum())} · Merkmale: {len(namen)}")
    alle_sp, pool, vorh = list(range(len(namen))), [], {}
    ids = np.array([m["id"] for m in sp])
    liga = np.array([m["liga"] for m in sp])
    nur_markt = [i for i, k in enumerate(namen) if k.startswith(("m_", "q_", "mu", "de", "e_", "h1_", "h2_", "r1_", "r2_", "liga"))]
    for name, (y, pm, q_ja, q_nein, gut) in ziele.items():
        y, g = np.where(gut, y, False).astype(float), genug & gut
        if (g & np.isfinite(pm) & (q_ja > 1) & (per == "A1")).sum() < 3000:
            P(f"\n### {name}\n- zu wenige Spiele mit Quote in A1 – ausgelassen")
            continue
        P(f"\n### {name}")
        mod, runden, mt, p = gv.lauf(X, namen, y, pm, q_ja, q_nein, per, g, ("A1",), ("A2",), ("B",), alle_sp)
        base = gv.ll(pm[mt], y[mt])
        d = gv.ll(p, y[mt]) - base
        P(f"- gelernt an A1, Abbruch an A2 nach {runden} Runden · Test B ({int(mt.sum())} Spiele): Log-Verlust Markt {base.mean():.5f} → Verbund {d.mean():+.5f} "
          f"(±{2 * d.std() / math.sqrt(len(d)):.5f}){'*' if abs(d.mean()) > 2 * d.std() / math.sqrt(len(d)) else ''}")
        _, _, mt2, p2 = gv.lauf(X, namen, y, pm, q_ja, q_nein, per, g, ("A1", "A2"), None, ("B",), alle_sp, runden=runden)
        d2 = gv.ll(p2, y[mt2]) - base
        P(f"- gelernt an A1+A2 · Test B: {d2.mean():+.5f} (±{2 * d2.std() / math.sqrt(len(d2)):.5f}){'*' if abs(d2.mean()) > 2 * d2.std() / math.sqrt(len(d2)) else ''}")
        _, r3, mt3, p3 = gv.lauf(X, namen, y, pm, q_ja, q_nein, per, g, ("A1",), ("A2",), ("B",), nur_markt)
        d3 = gv.ll(p3, y[mt3]) - base
        P(f"  - Gegenprobe nur Märkte gegeneinander (ohne Team-Merkmale): {d3.mean():+.5f} (±{2 * d3.std() / math.sqrt(len(d3)):.5f}; {r3} Runden)")
        vorh[name] = dict(zip(ids[mt2].tolist(), zip(p2.tolist(), y[mt2].tolist(), q_ja[mt2].tolist(), (q_nein[mt2] if q_nein is not None else np.zeros(int(mt2.sum()))).tolist())))
        for seite, pp, yy, qq in (("ja", p2, y[mt2], q_ja[mt2]),) + ((("nein", 1 - p2, 1 - y[mt2], q_nein[mt2]),) if q_nein is not None else ()):
            w = (qq > 1) & (pp * qq >= 1.0)
            pool += [(name, seite, int(sa), float(a), float(b), float(c), str(lg_)) for sa, a, b, c, lg_ in zip(saison[mt2][w], yy[w], qq[w], pp[w] * qq[w] - 1, liga[mt2][w])]
        for s in (0.0, 0.02, 0.05):
            zeile = f"  - Vorteil ≥ {100 * s:.0f} %: Ja-Seite {gv.ertrag(p2, y[mt2], q_ja[mt2], s)}"
            if q_nein is not None:
                zeile += f" · Nein-Seite {gv.ertrag(1 - p2, 1 - y[mt2], q_nein[mt2], s)}"
            P(zeile)
        P(f"  - blind: Ja-Seite {gv.ertrag(np.ones(int(mt2.sum())), y[mt2], q_ja[mt2], -1.0)}"
          + (f" · Nein-Seite {gv.ertrag(np.ones(int(mt2.sum())), 1 - y[mt2], q_nein[mt2], -1.0)}" if q_nein is not None else ""))
        imp = sorted(zip(mod.feature_importance("gain"), namen), reverse=True)
        ges = sum(x for x, _ in imp) or 1
        P("- wichtigste Merkmale: " + " · ".join(f"{k} {100 * x / ges:.0f} %" for x, k in imp[:8] if x > 0))

    def kurz(T):
        if len(T) < 40:
            return f"– ({len(T)})"
        r = np.array([t[4] * t[3] - 1 for t in T])
        return f"{100 * r.mean():+.1f} % (±{200 * r.std() / math.sqrt(len(r)):.1f}; {len(r)})"
    P("\n### Alle Schattenmärkte zusammen – jede Wette auf B, bei der Modell × Quote den Einsatz übersteigt")
    for s in (0.0, 0.02, 0.05):
        T = [t for t in pool if t[5] >= s]
        P(f"- Vorteil ≥ {100 * s:.0f} %: {kurz(T)} · 2025/26 {kurz([t for t in T if t[2] == 5])} · 2026/27 {kurz([t for t in T if t[2] == 6])}")
    for gruppe, start in (("Ecken", "Ecken"), ("1. Halbzeit und Pause", ("1. Halbzeit", "Pause")), ("2. Halbzeit", "2. Halbzeit")):
        for s in (0.0, 0.02):
            T = [t for t in pool if t[0].startswith(start) and t[5] >= s]
            P(f"- {gruppe}, Vorteil ≥ {100 * s:.0f} %: {kurz(T)} · 2025/26 {kurz([t for t in T if t[2] == 5])} · 2026/27 {kurz([t for t in T if t[2] == 6])}")

    import c_quer_preis as cp
    gross = {"England Premier League", "Germany Bundesliga", "Spain La Liga", "Italy Serie A", "France Ligue 1", "Germany 2. Bundesliga",
             "England Championship", "Netherlands Eredivisie", "Portugal Liga NOS", "Turkey Süper Lig", "Belgium Pro League", "Scotland Premiership"}
    E = [t for t in pool if t[0].startswith("Ecken")]
    P("\n### Ecken-Wetten nach Liga (Vorteil ≥ 0 %, FootyStats-Feld)")
    P(f"- zwölf große Ligen (die der Preis-Probe): {kurz([t for t in E if t[6] in gross])} · übrige 34 Ligen: {kurz([t for t in E if t[6] not in gross])}")
    je = sorted(((np.mean([t[4] * t[3] - 1 for t in E if t[6] == L]), L, sum(1 for t in E if t[6] == L)) for L in {t[6] for t in E}), reverse=True)
    je = [x for x in je if x[2] >= 100]
    P(f"- Ligen mit mindestens 100 Wetten: {len(je)} · davon im Plus: {sum(1 for x in je if x[0] > 0)}")
    P("- beste: " + " · ".join(f"{L} {100 * r:+.0f} % ({n})" for r, L, n in je[:6]))
    P("- schwächste: " + " · ".join(f"{L} {100 * r:+.0f} % ({n})" for r, L, n in je[-6:]))
    if arg.preise:
        echte_preise(arg.preise, vorh)


def endmodell(cache, ziel):
    """Endmodell für die Tagesliste: Zahl der Lernrunden wie in der Probe (gelernt an A1, Abbruch an A2), dann mit dieser
    festen Rundenzahl an ALLEN abgeschlossenen Spielen gelernt und abgelegt."""
    import json
    import time
    import lightgbm as lgb
    os.makedirs(ziel, exist_ok=True)
    X, namen, ziele, per, genug, saison, sp = merkmale(cache)
    alle_sp = list(range(len(namen)))
    cat = [namen.index("liga")]
    meta = dict(namen=namen, ligen=sorted({m["liga"] for m in sp}), runden={}, spiele=len(sp), bis=time.strftime("%Y-%m-%d", time.gmtime(max(m["date_unix"] for m in sp))),
                erstellt=time.strftime("%Y-%m-%d %H:%M", time.gmtime()), version="0.2")
    for i, name in enumerate(ECKEN):
        y, pm, q_ja, q_nein, gut = ziele[name]
        y, g = np.where(gut, y, False).astype(float), genug & gut
        _, runden, _, _ = gv.lauf(X, namen, y, pm, q_ja, q_nein, per, g, ("A1",), ("A2",), ("B",), alle_sp)
        ok = np.isfinite(pm) & g & (q_ja > 1)
        ds = lgb.Dataset(X[ok], label=y[ok], init_score=cq.logit(pm[ok]), categorical_feature=cat, free_raw_data=False)
        mod = lgb.train(gv.PARAM, ds, num_boost_round=runden)
        mod.save_model(os.path.join(ziel, f"ecken_{i}.txt"))
        meta["runden"][name] = runden
        P(f"- {name}: {runden} Runden, gelernt an {int(ok.sum())} Spielen")
    json.dump(meta, open(os.path.join(ziel, "meta.json"), "w"), ensure_ascii=False, indent=1)
    P(f"Endmodell abgelegt in {ziel} (Spiele bis {meta['bis']}).")


def echte_preise(ordner, vorh):
    """Gegenprobe zu echten Anbieter-Preisen: Für die Spiele des Zeitraums B, die in der Preis-Probe liegen, wird jede Ecken-Wette
    des Modells zum Preis einzelner Anbieter aus dem Quotenvergleich nachgerechnet (statt zum FootyStats-Feld)."""
    import glob
    import json
    import statistics
    NAME = {"Ecken über 8,5": ("Over 8.5", "Under 8.5"), "Ecken über 9,5": ("Over 9.5", "Under 9.5"), "Ecken über 10,5": ("Over 10.5", "Under 10.5"),
            "Ecken: Heim mehr": (("Home", "1"), None), "Ecken: Gast mehr": (("Away", "2"), None)}
    HIESIG = {"bet365", "bwin", "Tipico", "Interwetten", "Betway", "Cashpoint", "888Sport", "Betsson", "Unibet"}
    T, n_sp = collections.defaultdict(list), 0

    def num(x):
        try:
            return float(x)
        except (TypeError, ValueError):
            return 0.0
    for f in glob.glob(os.path.join(ordner, "q_*.json")):
        d = json.load(open(f))
        oc = d.get("oc") or {}
        if d["id"] not in vorh.get("Ecken über 9,5", {}):
            continue
        n_sp += 1
        for name, (kj, kn) in NAME.items():
            if d["id"] not in vorh.get(name, {}):
                continue
            pj, y, fs_ja, fs_nein = vorh[name][d["id"]]
            gruppen = ("Corners", "Corners Over Under") if "über" in name else ("Corners 1X2", "Corners 1x2")
            for key, pp, yy, fsq in ((kj, pj, y, fs_ja), (kn, 1 - pj, 1 - y, fs_nein)):
                if key is None:
                    continue
                keys = key if isinstance(key, tuple) else (key,)
                w = {}
                for g in gruppen:
                    for k in keys:
                        for a, x in ((oc.get(g) or {}).get(k) or {}).items():
                            if num(x) > 1:
                                w["Pinnacle" if a == "Pncl" else a] = num(x)
                if fsq > 1 and pp * fsq >= 1.0:
                    T["FootyStats-Feld (nur Spiele der Probe)"].append((yy, fsq))
                if len(w) < 2:
                    continue
                for lab, q in (("bester Preis aller genannten Anbieter", max(w.values())), ("Mitte der genannten Anbieter", statistics.median(w.values())),
                               ("Pinnacle", w.get("Pinnacle")), ("1xbet", w.get("1xbet")), ("Unibet", w.get("Unibet")), ("Tipico", w.get("Tipico")),
                               ("bester Preis hiesiger Anbieter", max([x for a, x in w.items() if a in HIESIG], default=None))):
                    if q and pp * q >= 1.0:
                        T[lab].append((yy, q))
                    if q and pp * q >= 1.02:
                        T[lab + " · Vorteil ≥ 2 %"].append((yy, q))

    def kurz(L):
        if len(L) < 40:
            return f"– ({len(L)})"
        r = np.array([q * y - 1 for y, q in L])
        return f"{100 * r.mean():+.1f} % (±{200 * r.std() / math.sqrt(len(r)):.1f}; {len(r)})"
    P(f"\n### Gegenprobe zu echten Anbieter-Preisen – Ecken-Wetten des Modells, Spiele aus B in der Preis-Probe: {n_sp}")
    for lab in sorted(T):
        P(f"- {lab}: {kurz(T[lab])}")


if __name__ == "__main__":
    main()
