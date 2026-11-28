#!/usr/bin/env python3
"""Verbesserungssuche 1.5, Teil Feinsuche: das Nicht-Standardmäßige (Wunsch des Nutzers vom 29.11.2026).

Durchsucht alles, was FootyStats je Spiel führt (Torminuten, Schüsse, Schüsse aufs Tor, Ecken, Fouls, Karten, Ballbesitz,
gefährliche Angriffe, xG, Schiedsrichter, Anstoßzeit) nach kleinen Signalen:
  - Ansporn: Was steht für jedes Team auf dem Spiel (rechnerisch gerettet / abgestiegen / muss gewinnen)?
  - Warum trifft ein Team? (Schussbild, Chancenqualität, Glück/Pech gegenüber xG, späte Tore, erste Halbzeit …)
  - Warum ergibt genau diese Paarung viele oder wenige Tore? (Zusammenspiel der beiden Spielweisen, Schiedsrichter, Anstoß)
  - Was geschah im letzten Spiel? (spätes Gegentor, Platzverweis, Kantersieg …)

Strenge Regel gegen Zufallsfunde: Jedes Signal wird auf ZWEI getrennten Zeiträumen geprüft (2022/23–2024/25 und
2025/26–2026/27). Gezeigt wird (a) ob es allein etwas sagt und (b) ob es NEBEN der Quote noch etwas sagt. Nur was neben der
Quote auf beiden Zeiträumen in dieselbe Richtung zeigt (jeweils klar über der Zufallsschwankung), gilt als Fund.
Ändert keine Regel.  Aufruf:  python3 -I werkzeuge/b_fein.py --cache <Ordner>
"""
import argparse
import collections
import datetime
import json
import math
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c_modell as cm          # noqa: E402
from b_suche import ertrag     # noqa: E402

EIN, NACH = (1, 2, 3), (4, 5)
ZONE = collections.defaultdict(lambda: 3, {"Schottland Premiership": 2})   # Abstiegs-/Relegationsplätze (Näherung)


def minute(s):
    m = re.match(r"\s*(\d+)", str(s))
    return int(m.group(1)) if m else None


def zahl(v):
    return float(v) if isinstance(v, (int, float)) and v >= 0 else None


def pois_pkt(a, b):
    """Erwartete Punkte aus zwei xG-Werten (unabhängige Poisson-Verteilungen)."""
    pa = [math.exp(-a) * a ** i / math.factorial(i) for i in range(9)]
    pb = [math.exp(-b) * b ** i / math.factorial(i) for i in range(9)]
    w = sum(pa[i] * pb[j] for i in range(9) for j in range(i)); d = sum(pa[i] * pb[i] for i in range(9))
    return 3 * w + d


def mittel(sp, f):
    v = [f(x) for x in sp]
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if len(v) >= 4 else None


def bauen(cache):
    schiri = collections.defaultdict(list)     # Schiedsrichter -> [(Tore, Karten)]
    duelle = collections.defaultdict(list)     # (TeamA, TeamB) sortiert -> [(heim, gh, ga)]
    Z = []
    saisons = []
    for liga, ids in cm.LIGEN.items():
        for i, sid in enumerate(ids):
            t = open(os.path.join(cache, f"lm_{sid}.json")).read()
            d = json.loads(t[:t.rfind("__HTTP")])["data"]
            runden = collections.Counter(m.get("roundID") for m in d)
            sp = sorted((m for m in d if runden[m.get("roundID")] >= 10 and m["status"] not in ("canceled", "cancelled")),
                        key=lambda m: (m["date_unix"], m["id"]))
            saisons.append((sp[0]["date_unix"] if sp else 0, liga, i, sp))
    saisons.sort(key=lambda s: s[0])   # zeitlich, damit Schiedsrichter und Duelle nur Vergangenes kennen
    for _, liga, si, sp in saisons:
        teams = {t for m in sp for t in (m["homeID"], m["awayID"])}
        gesamt = collections.Counter()
        for m in sp:
            gesamt[m["homeID"]] += 1; gesamt[m["awayID"]] += 1
        laenge = max(gesamt.values()); n = len(teams); k = ZONE[liga]
        hist = collections.defaultdict(list)
        for m in sp:
            if m["status"] != "complete":
                continue
            h, a, gh, ga = m["homeID"], m["awayID"], m["homeGoalCount"], m["awayGoalCount"]
            q = {name: (m.get(feld) or 0) for name, feld in cm.QUOTENFELD.items()}
            pk = cm.markt_wkt(q)
            if len(hist[h]) >= 6 and len(hist[a]) >= 6 and pk and si >= 1:
                pkt = {t: sum(x["p"] for x in hist[t]) for t in teams}
                td = {t: sum(x["gf"] - x["ga"] for x in hist[t]) for t in teams}
                rang = sorted(teams, key=lambda t: (-pkt[t], -td[t]))
                platz = {t: j + 1 for j, t in enumerate(rang)}

                def seite(t, heim):
                    s = hist[t]; l6 = s[-6:]; kk = len(s); R = laenge - kk
                    e = dict(k=kk, rest=R, platz=platz[t], ppg=pkt[t] / kk)
                    for name, f in (("gf", lambda x: x["gf"]), ("ga", lambda x: x["ga"]), ("xg", lambda x: x["xg"]), ("xga", lambda x: x["xga"]),
                                    ("sh", lambda x: x["sh"]), ("sha", lambda x: x["sha"]), ("sot", lambda x: x["sot"]), ("sota", lambda x: x["sota"]),
                                    ("co", lambda x: x["co"]), ("coa", lambda x: x["coa"]), ("fo", lambda x: x["fo"]), ("ka", lambda x: x["ka"]),
                                    ("rot", lambda x: x["rot"]), ("poss", lambda x: x["poss"]), ("da", lambda x: x["da"]), ("daa", lambda x: x["daa"]),
                                    ("spaet_f", lambda x: x["spaet_f"]), ("spaet_a", lambda x: x["spaet_a"]), ("h1_f", lambda x: x["h1_f"]),
                                    ("h1_a", lambda x: x["h1_a"]), ("erst", lambda x: x["erst"]), ("xpts", lambda x: x["xpts"]),
                                    ("p", lambda x: x["p"]), ("erw", lambda x: x["erw"])):
                        e[name] = mittel(s, f); e[name + "6"] = mittel(l6, f)
                    e["ue"] = sum(x["gf"] + x["ga"] > 2 for x in s) / kk; e["bt"] = sum(x["gf"] > 0 and x["ga"] > 0 for x in s) / kk
                    e["ue35"] = sum(x["gf"] + x["ga"] > 3 for x in s) / kk; e["nullnull"] = sum(x["gf"] + x["ga"] == 0 for x in s) / kk
                    e["zu0"] = sum(x["ga"] == 0 for x in s) / kk; e["ohne"] = sum(x["gf"] == 0 for x in s) / kk
                    e["remis"] = sum(x["p"] == 1 for x in s) / kk
                    hinten = [x for x in s if x["erst"] == 0]
                    e["dreht"] = (sum(x["p"] for x in hinten) / len(hinten)) if len(hinten) >= 4 else None
                    L = s[-1]
                    e["l_spaet_kassiert"] = bool(L["spaet_entsch"] == -1); e["l_spaet_getroffen"] = bool(L["spaet_entsch"] == 1)
                    e["l_rot"] = bool(L["rot"] and L["rot"] > 0); e["l_rot_gegner"] = bool(L["rota"] and L["rota"] > 0)
                    e["l_3plus"] = L["gf"] >= 3; e["l_3kassiert"] = L["ga"] >= 3; e["l_00"] = L["gf"] + L["ga"] == 0
                    e["l_pech"] = L["xg"] is not None and L["xg"] - L["xga"] >= 1.0 and L["p"] == 0   # klar besser nach xG, trotzdem verloren
                    e["l_glueck"] = L["xg"] is not None and L["xga"] - L["xg"] >= 1.0 and L["p"] == 3
                    # was auf dem Spiel steht (nur späte Saisonphase sinnvoll)
                    grenze_sicher = pkt[rang[n - k - 1]]; grenze_zone = pkt[rang[n - k]]; p6 = pkt[rang[min(5, n - 1)]]; p1 = pkt[rang[0]]; p2 = pkt[rang[1]]
                    e["abgestiegen"] = pkt[t] + 3 * R < grenze_sicher
                    e["gerettet"] = pkt[t] - grenze_zone > 3 * R
                    e["nichts"] = e["gerettet"] and p6 - pkt[t] > 3 * R
                    e["meister_fix"] = platz[t] == 1 and pkt[t] - p2 > 3 * R
                    e["kampf"] = (not e["abgestiegen"]) and pkt[t] - grenze_sicher <= 3 and R <= 8
                    e["titel"] = platz[t] <= 2 and p1 - pkt[t] <= 3 and R <= 8 and not e["meister_fix"]
                    return e
                H, A = seite(h, True), seite(a, False)
                r = schiri.get(m.get("refereeID") or 0, [])
                ref = dict(n=len(r), tore=sum(x[0] for x in r) / len(r) if len(r) >= 10 else None,
                           karten=sum(x[1] for x in r if x[1] is not None) / max(1, sum(1 for x in r if x[1] is not None)) if len(r) >= 10 else None)
                du = duelle.get(tuple(sorted((h, a))), [])
                dt = datetime.datetime.fromtimestamp(m["date_unix"], datetime.timezone.utc)
                Z.append(dict(liga=liga, saison=si, q=q, pk=pk, y=cm.ausgang(dict(gh=gh, ga=ga)), H=H, A=A, ref=ref,
                              du_tore=(sum(x[1] + x[2] for x in du) / len(du)) if len(du) >= 2 else None,
                              du_letzt=(du[-1][1] - du[-1][2]) * (1 if du[-1][0] == h else -1) if du else None,
                              wtag=dt.weekday(), stunde=dt.hour, monat=dt.month, rest=min(H["rest"], A["rest"])))
            # Spiel in die Historie
            hm = [minute(x) for x in (m.get("homeGoals") or [])]; am = [minute(x) for x in (m.get("awayGoals") or [])]
            zeiten = len(hm) == gh and len(am) == ga and all(x is not None for x in hm + am)
            def spaet_entsch(eig, geg, ge, gg):
                """+1: spätes eigenes Tor (ab 85.) brachte Punkte; −1: spätes Gegentor kostete Punkte."""
                if not zeiten:
                    return 0
                e85 = sum(1 for x in eig if x < 85); g85 = sum(1 for x in geg if x < 85)
                vor = 3 if e85 > g85 else 1 if e85 == g85 else 0; nach = 3 if ge > gg else 1 if ge == gg else 0
                return 1 if nach > vor else -1 if nach < vor else 0
            def erster(eig, geg):
                if not zeiten or not (eig or geg):
                    return None
                return 1 if eig and (not geg or min(eig) < min(geg)) else 0
            xh, xa = zahl(m.get("team_a_xg")), zahl(m.get("team_b_xg"))
            if not (xh and xa):
                xh = xa = None
            ph = 3 if gh > ga else 1 if gh == ga else 0; pa_ = 3 if ga > gh else 1 if gh == ga else 0
            def rec(heim):
                A_, B_ = ("a", "b") if heim else ("b", "a")
                eig, geg = (hm, am) if heim else (am, hm)
                gf_, ga_ = (gh, ga) if heim else (ga, gh)
                xf, xg_ = (xh, xa) if heim else (xa, xh)
                kar = zahl(m.get(f"team_{A_}_yellow_cards"))
                return dict(heim=heim, gf=gf_, ga=ga_, xg=xf, xga=xg_, p=ph if heim else pa_,
                            erw=(3 * pk["Heimsieg" if heim else "Auswärtssieg"] + pk["Remis"]) if pk else None,
                            xpts=pois_pkt(xf, xg_) if xf is not None else None,
                            sh=zahl(m.get(f"team_{A_}_shots")), sha=zahl(m.get(f"team_{B_}_shots")),
                            sot=zahl(m.get(f"team_{A_}_shotsOnTarget")), sota=zahl(m.get(f"team_{B_}_shotsOnTarget")),
                            co=zahl(m.get(f"team_{A_}_corners")), coa=zahl(m.get(f"team_{B_}_corners")),
                            fo=zahl(m.get(f"team_{A_}_fouls")), ka=kar, rot=zahl(m.get(f"team_{A_}_red_cards")), rota=zahl(m.get(f"team_{B_}_red_cards")),
                            poss=zahl(m.get(f"team_{A_}_possession")) or None,
                            da=zahl(m.get(f"team_{A_}_dangerous_attacks")) or None, daa=zahl(m.get(f"team_{B_}_dangerous_attacks")) or None,
                            spaet_f=sum(1 for x in eig if x >= 76) if zeiten else None, spaet_a=sum(1 for x in geg if x >= 76) if zeiten else None,
                            h1_f=sum(1 for x in eig if x <= 45) if zeiten else None, h1_a=sum(1 for x in geg if x <= 45) if zeiten else None,
                            erst=erster(eig, geg), spaet_entsch=spaet_entsch(eig, geg, gf_, ga_))
            hist[h].append(rec(True)); hist[a].append(rec(False))
            kg = [zahl(m.get("team_a_yellow_cards")), zahl(m.get("team_b_yellow_cards"))]
            if m.get("refereeID"):
                schiri[m["refereeID"]].append((gh + ga, (kg[0] + kg[1]) if None not in kg else None))
            duelle[tuple(sorted((h, a)))].append((h, gh, ga))
    return Z


def logit(X, y, ridge=1e-3):
    X = np.column_stack([np.ones(len(X)), X]); w = np.zeros(X.shape[1])
    for _ in range(30):
        p = 1 / (1 + np.exp(-X @ w))
        Hm = (X * (p * (1 - p))[:, None]).T @ X + ridge * np.eye(X.shape[1])
        w -= np.linalg.solve(Hm, X.T @ (p - y) + ridge * w)
    p = 1 / (1 + np.exp(-X @ w))
    Hm = (X * (p * (1 - p))[:, None]).T @ X + ridge * np.eye(X.shape[1])
    return w, w / np.sqrt(np.diag(np.linalg.inv(Hm)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    arg = ap.parse_args()
    Z = bauen(arg.cache)
    P = print
    P("## Feinsuche: das Nicht-Standardmäßige an alten Spielen")
    P(f"- {len(Z)} Ligaspiele mit Quoten (zwölf Ligen, 2022/23 bis 28.11.2026), beide Teams mit mindestens 6 Saisonspielen.")
    P("- Zwei getrennte Zeiträume: I = 2022/23–2024/25, II = 2025/26–2026/27. Zahlen in Klammern = Stärke des Zusammenhangs")
    P("  (ab etwa 2 klar über der Zufallsschwankung; das Vorzeichen zeigt die Richtung).")

    def s(f):   # Summe / Differenz zweier Team-Werte, None-sicher
        return f
    g = lambda e, k: e.get(k)
    def summe(k):
        return lambda z: None if g(z["H"], k) is None or g(z["A"], k) is None else g(z["H"], k) + g(z["A"], k)
    def diff(k):
        return lambda z: None if g(z["H"], k) is None or g(z["A"], k) is None else g(z["H"], k) - g(z["A"], k)
    def kombi(f):
        def w(z):
            try:
                return f(z["H"], z["A"])
            except TypeError:
                return None
        return w

    tor_kand = {
        "xG beider Teams (für + gegen), Saison": kombi(lambda h, a: h["xg"] + h["xga"] + a["xg"] + a["xga"]),
        "Tore beider Teams (für + gegen), Saison": kombi(lambda h, a: h["gf"] + h["ga"] + a["gf"] + a["ga"]),
        "Tore über xG (beide Teams, Saison) – „zu viele Tore für die Chancen“": kombi(lambda h, a: h["gf"] + h["ga"] + a["gf"] + a["ga"] - h["xg"] - h["xga"] - a["xg"] - a["xga"]),
        "Tore über xG, letzte 6": kombi(lambda h, a: h["gf6"] + h["ga6"] + a["gf6"] + a["ga6"] - h["xg6"] - h["xga6"] - a["xg6"] - a["xga6"]),
        "xG beider Teams, letzte 6": kombi(lambda h, a: h["xg6"] + h["xga6"] + a["xg6"] + a["xga6"]),
        "Schüsse beider Teams (für + gegen)": kombi(lambda h, a: h["sh"] + h["sha"] + a["sh"] + a["sha"]),
        "Schüsse aufs Tor beider Teams (für + gegen)": kombi(lambda h, a: h["sot"] + h["sota"] + a["sot"] + a["sota"]),
        "Chancenqualität: xG je Schuss (beide Teams)": kombi(lambda h, a: (h["xg"] + a["xg"]) / (h["sh"] + a["sh"])),
        "Ecken beider Teams (für + gegen)": kombi(lambda h, a: h["co"] + h["coa"] + a["co"] + a["coa"]),
        "Fouls beider Teams": summe("fo"), "Gelbe Karten beider Teams": summe("ka"), "Platzverweise beider Teams": summe("rot"),
        "gefährliche Angriffe beider Teams (für + gegen)": kombi(lambda h, a: h["da"] + h["daa"] + a["da"] + a["daa"]),
        "späte Tore (ab 76.) in Spielen beider Teams": kombi(lambda h, a: h["spaet_f"] + h["spaet_a"] + a["spaet_f"] + a["spaet_a"]),
        "Tore der ersten Halbzeit in Spielen beider Teams": kombi(lambda h, a: h["h1_f"] + h["h1_a"] + a["h1_f"] + a["h1_a"]),
        "Angriff trifft auf Abwehr: Heim-xG + Gast-xG-gegen": kombi(lambda h, a: h["xg"] + a["xga"]),
        "Angriff trifft auf Abwehr: Gast-xG + Heim-xG-gegen": kombi(lambda h, a: a["xg"] + h["xga"]),
        "die schwächere der beiden Tor-Erwartungen (wer trifft eher nicht?)": kombi(lambda h, a: min(h["xg"] + a["xga"], a["xg"] + h["xga"])),
        "Anteil Spiele „beide treffen“ (beide Teams)": summe("bt"), "Anteil über 2,5 (beide Teams)": summe("ue"),
        "Anteil über 3,5 (beide Teams)": summe("ue35"), "Anteil 0:0 (beide Teams)": summe("nullnull"),
        "Anteil zu null (beide Teams)": summe("zu0"), "Anteil ohne eigenes Tor (beide Teams)": summe("ohne"),
        "Anteil Remis (beide Teams)": summe("remis"),
        "Ungleichheit: Abstand der Punkte je Spiel": kombi(lambda h, a: abs(h["ppg"] - a["ppg"])),
        "Ungleichheit: Abstand im Ballbesitz": kombi(lambda h, a: abs(h["poss"] - a["poss"])),
        "Ballbesitz beider Teams zusammen (zwei Ballbesitz-Teams?)": summe("poss"),
        "Schiedsrichter: Tore je Spiel bisher": lambda z: z["ref"]["tore"], "Schiedsrichter: Gelbe Karten je Spiel bisher": lambda z: z["ref"]["karten"],
        "Direktvergleich: Tore je Spiel in früheren Duellen": lambda z: z["du_tore"],
        "Saisonphase: verbleibende Spiele": lambda z: float(z["rest"]),
        "wer zuerst trifft, gewinnt? Anteil „traf zuerst“ (beide Teams)": summe("erst"),
    }
    sieg_kand = {
        "xG-Differenz, Saison": kombi(lambda h, a: (h["xg"] - h["xga"]) - (a["xg"] - a["xga"])),
        "Tordifferenz, Saison": kombi(lambda h, a: (h["gf"] - h["ga"]) - (a["gf"] - a["ga"])),
        "Punkte je Spiel, Saison": diff("ppg"),
        "Pech: Punkte nach xG minus echte Punkte, Saison": kombi(lambda h, a: (h["xpts"] - h["p"]) - (a["xpts"] - a["p"])),
        "Pech: Punkte nach xG minus echte Punkte, letzte 6": kombi(lambda h, a: (h["xpts6"] - h["p6"]) - (a["xpts6"] - a["p6"])),
        "Abschlussglück: Tore minus xG, Saison": kombi(lambda h, a: (h["gf"] - h["xg"]) - (a["gf"] - a["xg"])),
        "Torwart-/Abwehrglück: xG-gegen minus Gegentore, Saison": kombi(lambda h, a: (h["xga"] - h["ga"]) - (a["xga"] - a["ga"])),
        "Punkte gegen die Markt-Erwartung, Saison": kombi(lambda h, a: (h["p"] - h["erw"]) - (a["p"] - a["erw"])),
        "Punkte gegen die Markt-Erwartung, letzte 6": kombi(lambda h, a: (h["p6"] - h["erw6"]) - (a["p6"] - a["erw6"])),
        "Schüsse aufs Tor (für − gegen)": kombi(lambda h, a: (h["sot"] - h["sota"]) - (a["sot"] - a["sota"])),
        "Schüsse (für − gegen)": kombi(lambda h, a: (h["sh"] - h["sha"]) - (a["sh"] - a["sha"])),
        "Ecken (für − gegen)": kombi(lambda h, a: (h["co"] - h["coa"]) - (a["co"] - a["coa"])),
        "gefährliche Angriffe (für − gegen)": kombi(lambda h, a: (h["da"] - h["daa"]) - (a["da"] - a["daa"])),
        "Ballbesitz": diff("poss"), "Fouls": diff("fo"), "Gelbe Karten": diff("ka"),
        "späte Tore (ab 76.): für − gegen": kombi(lambda h, a: (h["spaet_f"] - h["spaet_a"]) - (a["spaet_f"] - a["spaet_a"])),
        "erste Halbzeit: Tore für − gegen": kombi(lambda h, a: (h["h1_f"] - h["h1_a"]) - (a["h1_f"] - a["h1_a"])),
        "trifft zuerst (Anteil)": diff("erst"), "dreht Rückstände (Punkte je Spiel nach 0:1)": diff("dreht"),
        "Chancenverwertung: Tore je Schuss aufs Tor": kombi(lambda h, a: h["gf"] / h["sot"] - a["gf"] / a["sot"]),
        "Direktvergleich: Tordifferenz im letzten Duell": lambda z: None if z["du_letzt"] is None else float(z["du_letzt"]),
    }
    lg = lambda p: math.log(p / (1 - p))

    def durchsuchen(titel, kand, ziele):
        P(f"\n### {titel}")
        funde = []
        for ziel in ziele:
            zeilen = []
            for name, f in kand.items():
                erg = []
                for per in (EIN, NACH):
                    rows = [(f(z), z) for z in Z if z["saison"] in per]
                    rows = [(v, z) for v, z in rows if v is not None]
                    x = np.array([v for v, _ in rows]); x = (x - x.mean()) / (x.std() or 1)
                    y = np.array([float(z["y"][ziel]) for _, z in rows]); mk = np.array([lg(z["pk"][ziel]) for _, z in rows])
                    _, z_allein = logit(x[:, None], y)
                    _, z_neben = logit(np.column_stack([mk, x]), y)
                    erg.append((z_allein[1], z_neben[2], len(rows)))
                zeilen.append((name, erg))
            P(f"\n**Ziel: {ziel}** – je Signal: allein (I / II) · neben der Quote (I / II)")
            for name, erg in sorted(zeilen, key=lambda t: -min(abs(t[1][0][1]), abs(t[1][1][1])) * (1 if t[1][0][1] * t[1][1][1] > 0 else 0)):
                fund = erg[0][1] * erg[1][1] > 0 and min(abs(erg[0][1]), abs(erg[1][1])) >= 2
                if fund:
                    funde.append((ziel, name, erg))
                P(f"- {'★ ' if fund else ''}{name}: allein {erg[0][0]:+.1f} / {erg[1][0]:+.1f} · neben der Quote {erg[0][1]:+.1f} / {erg[1][1]:+.1f}")
        return funde

    funde = durchsuchen("1 · Warum ergibt die Paarung viele oder wenige Tore? (alle Signale)", tor_kand, ("Über 2,5", "Beide treffen – Ja"))
    funde += durchsuchen("2 · Wer gewinnt? (alle Signale; positiv = spricht für das Heimteam)", sieg_kand, ("Heimsieg", "Auswärtssieg"))
    P("\n### 3 · Funde: Signale, die NEBEN der Quote auf beiden Zeiträumen halten (★)")
    if not funde:
        P("- keines")
    for ziel, name, erg in funde:
        P(f"- {ziel} ← {name}: neben der Quote {erg[0][1]:+.1f} / {erg[1][1]:+.1f}")

    # ---------- Ja/Nein-Faktoren ----------
    sieg = {"H": "Heimsieg", "A": "Auswärtssieg"}
    def probe(name, wetten):
        teile = []; ok = []
        for per in (EIN, NACH):
            gw = []; tr = erw = var = 0.0
            for z in Z:
                if z["saison"] not in per:
                    continue
                for k in wetten(z):
                    gw.append((z["q"][k] - 1) if z["y"][k] else -1.0); tr += z["y"][k]; erw += z["pk"][k]; var += z["pk"][k] * (1 - z["pk"][k])
            nn = len(gw)
            teile.append(f"{100 * tr / nn:.1f} % / {100 * erw / nn:.1f} % / {100 * sum(gw) / nn:+.1f} % ({nn})" if nn >= 40 else f"zu wenige ({nn})")
            ok.append((tr - erw) / math.sqrt(var) if nn >= 40 else 0)
        stern = "★ " if ok[0] * ok[1] > 0 and min(abs(ok[0]), abs(ok[1])) >= 1.5 else ""
        P(f"- {stern}{name}: {teile[0]} | {teile[1]}")
    def team(bed, gegner=False):
        def w(z):
            out = []
            for s_, o in (("H", "A"), ("A", "H")):
                if bed(z, s_, z[s_], z[o]):
                    out.append(sieg[o] if gegner else sieg[s_])
            return out
        return w
    def spiel(bed, k):
        return lambda z: [k] if bed(z) else []

    P("\n### 4 · Ansporn: Was steht auf dem Spiel? (letzte 8 Spieltage; eingetroffen / Markt erwartete / Ertrag (Fälle), Zeitraum I | II)")
    P("★ = weicht auf beiden Zeiträumen in dieselbe Richtung vom Markt ab.")
    probe("Sieg des Teams im Abstiegskampf (höchstens 3 Punkte über dem Strich)", team(lambda z, s_, e, g_: e["kampf"]))
    probe("… gegen ein Team, für das es rechnerisch um nichts mehr geht", team(lambda z, s_, e, g_: e["kampf"] and g_["nichts"]))
    probe("… daheim gegen ein solches Team", team(lambda z, s_, e, g_: s_ == "H" and e["kampf"] and g_["nichts"]))
    probe("Sieg des Teams, für das es um nichts mehr geht (rechnerisch gerettet, Platz 6 außer Reichweite)", team(lambda z, s_, e, g_: e["nichts"]))
    probe("Sieg GEGEN ein Team, für das es um nichts mehr geht", team(lambda z, s_, e, g_: e["nichts"], gegner=True))
    probe("Sieg des rechnerisch schon abgestiegenen Teams", team(lambda z, s_, e, g_: e["abgestiegen"]))
    probe("Sieg gegen ein schon abgestiegenes Team", team(lambda z, s_, e, g_: e["abgestiegen"], gegner=True))
    probe("Sieg des Teams im Titelrennen (Platz 1–2, höchstens 3 Punkte Abstand)", team(lambda z, s_, e, g_: e["titel"]))
    probe("Sieg des schon feststehenden Meisters", team(lambda z, s_, e, g_: e["meister_fix"]))
    probe("Kellerduell: beide im Abstiegskampf – Heimsieg", spiel(lambda z: z["H"]["kampf"] and z["A"]["kampf"], "Heimsieg"))
    probe("Kellerduell: beide im Abstiegskampf – Unter 2,5", spiel(lambda z: z["H"]["kampf"] and z["A"]["kampf"], "Unter 2,5"))
    probe("für beide geht es um nichts mehr – Über 2,5", spiel(lambda z: z["H"]["nichts"] and z["A"]["nichts"], "Über 2,5"))
    probe("für mindestens ein Team geht es um nichts mehr – Über 2,5", spiel(lambda z: z["H"]["nichts"] or z["A"]["nichts"], "Über 2,5"))
    probe("ein Team schon abgestiegen – Über 2,5", spiel(lambda z: z["H"]["abgestiegen"] or z["A"]["abgestiegen"], "Über 2,5"))
    probe("ein Team im Abstiegskampf – Beide treffen – Nein", spiel(lambda z: z["H"]["kampf"] or z["A"]["kampf"], "Beide treffen – Nein"))
    probe("letzter Spieltag – Über 2,5", spiel(lambda z: z["rest"] <= 1, "Über 2,5"))
    probe("letzte 3 Spieltage – Über 2,5", spiel(lambda z: z["rest"] <= 3, "Über 2,5"))
    probe("erste Saisonhälfte, Spieltage 7–10 – Über 2,5", spiel(lambda z: max(z["H"]["k"], z["A"]["k"]) <= 10, "Über 2,5"))

    P("\n### 5 · Was im letzten Spiel geschah (Zeitraum I | II)")
    probe("Sieg des Teams, das zuletzt durch ein spätes Gegentor (ab 85.) Punkte verlor", team(lambda z, s_, e, g_: e["l_spaet_kassiert"]))
    probe("Sieg des Teams, das zuletzt durch ein spätes Tor Punkte gewann", team(lambda z, s_, e, g_: e["l_spaet_getroffen"]))
    probe("Sieg des Teams, das zuletzt einen Platzverweis hatte", team(lambda z, s_, e, g_: e["l_rot"]))
    probe("Sieg des Teams, das zuletzt klar besser war (xG +1,0) und trotzdem verlor", team(lambda z, s_, e, g_: e["l_pech"]))
    probe("Sieg GEGEN das Team, das zuletzt klar schlechter war (xG −1,0) und trotzdem gewann", team(lambda z, s_, e, g_: e["l_glueck"], gegner=True))
    probe("Sieg des Teams, das zuletzt 3+ Tore schoss", team(lambda z, s_, e, g_: e["l_3plus"]))
    probe("Sieg des Teams, das zuletzt 3+ Tore kassierte", team(lambda z, s_, e, g_: e["l_3kassiert"]))
    probe("Über 2,5, wenn ein Team zuletzt 0:0 spielte", spiel(lambda z: z["H"]["l_00"] or z["A"]["l_00"], "Über 2,5"))
    probe("Über 2,5, wenn beide Teams zuletzt 3+ Tore kassierten", spiel(lambda z: z["H"]["l_3kassiert"] and z["A"]["l_3kassiert"], "Über 2,5"))
    probe("Beide treffen – Ja, wenn beide Teams zuletzt 3+ Tore schossen", spiel(lambda z: z["H"]["l_3plus"] and z["A"]["l_3plus"], "Beide treffen – Ja"))

    P("\n### 6 · Glück und Pech gegenüber den Chancen (xG) – Zeitraum I | II")
    def pech(e):
        return None if e["xpts"] is None else (e["xpts"] - e["p"]) * e["k"]
    probe("Sieg des Teams mit viel Pech (nach xG mindestens 5 Punkte mehr verdient)", team(lambda z, s_, e, g_: pech(e) is not None and pech(e) >= 5))
    probe("Sieg des Teams mit viel Glück (mindestens 5 Punkte mehr als verdient)", team(lambda z, s_, e, g_: pech(e) is not None and pech(e) <= -5))
    probe("Pech-Team gegen Glück-Team (+4 / −4)", team(lambda z, s_, e, g_: pech(e) is not None and pech(g_) is not None and pech(e) >= 4 and pech(g_) <= -4))
    def ueber_xg(e):
        return None if e["xg"] is None else (e["gf"] + e["ga"] - e["xg"] - e["xga"])
    probe("Unter 2,5, wenn beide Teams deutlich mehr Tore als Chancen hatten (je +0,5 je Spiel)", spiel(lambda z: (ueber_xg(z["H"]) or 0) >= 0.5 and (ueber_xg(z["A"]) or 0) >= 0.5, "Unter 2,5"))
    probe("Über 2,5, wenn beide Teams deutlich weniger Tore als Chancen hatten (je −0,5)", spiel(lambda z: (ueber_xg(z["H"]) if ueber_xg(z["H"]) is not None else 0) <= -0.5 and (ueber_xg(z["A"]) if ueber_xg(z["A"]) is not None else 0) <= -0.5, "Über 2,5"))
    probe("Beide treffen – Ja, wenn beide Teams viele Chancen zulassen (xG-gegen je 1,6+)", spiel(lambda z: min(z["H"]["xga"] or 0, z["A"]["xga"] or 0) >= 1.6, "Beide treffen – Ja"))
    probe("Beide treffen – Nein, wenn ein Team kaum Chancen hat (xG unter 0,9)", spiel(lambda z: min(z["H"]["xg"] or 9, z["A"]["xg"] or 9) < 0.9, "Beide treffen – Nein"))

    P("\n### 7 · Anstoß, Schiedsrichter, Direktvergleich (Zeitraum I | II)")
    probe("Über 2,5 am Freitag oder Montag", spiel(lambda z: z["wtag"] in (0, 4), "Über 2,5"))
    probe("Über 2,5 unter der Woche (Dienstag bis Donnerstag)", spiel(lambda z: z["wtag"] in (1, 2, 3), "Über 2,5"))
    probe("Über 2,5 bei frühem Anstoß (vor 13 Uhr Weltzeit)", spiel(lambda z: z["stunde"] < 13, "Über 2,5"))
    probe("Über 2,5 bei spätem Anstoß (ab 19 Uhr Weltzeit)", spiel(lambda z: z["stunde"] >= 19, "Über 2,5"))
    probe("Über 2,5 im August/September", spiel(lambda z: z["monat"] in (8, 9), "Über 2,5"))
    probe("Über 2,5 im Dezember/Januar", spiel(lambda z: z["monat"] in (12, 1), "Über 2,5"))
    probe("Über 2,5 bei Schiedsrichter mit 3,2+ Toren je Spiel", spiel(lambda z: (z["ref"]["tore"] or 0) >= 3.2, "Über 2,5"))
    probe("Unter 2,5 bei Schiedsrichter mit höchstens 2,4 Toren je Spiel", spiel(lambda z: z["ref"]["tore"] is not None and z["ref"]["tore"] <= 2.4, "Unter 2,5"))
    probe("Über 2,5, wenn frühere Duelle im Schnitt 3,5+ Tore hatten", spiel(lambda z: (z["du_tore"] or 0) >= 3.5, "Über 2,5"))
    probe("Unter 2,5, wenn frühere Duelle im Schnitt höchstens 1,5 Tore hatten", spiel(lambda z: z["du_tore"] is not None and z["du_tore"] <= 1.5, "Unter 2,5"))
    probe("Sieg des Teams, das das letzte Duell mit 2+ Toren Unterschied verlor („Revanche“)", lambda z: [] if z["du_letzt"] is None else (["Heimsieg"] if z["du_letzt"] <= -2 else ["Auswärtssieg"] if z["du_letzt"] >= 2 else []))

    # ---------- der eine Fund genauer ----------
    P("\n### 8 · Der Fund genauer: Ballbesitz-Duell und Über 2,5 (eingetroffen / Markt erwartete / Ertrag (Fälle; Abweichung vom Markt))")
    def bb(z):
        return None if z["H"]["poss"] is None or z["A"]["poss"] is None else z["H"]["poss"] + z["A"]["poss"]
    ZZ = [z for z in Z if bb(z) is not None]
    g10 = float(np.percentile([bb(z) for z in ZZ if z["saison"] in EIN], 90))
    def zl(sub, k="Über 2,5"):
        nn = len(sub)
        if nn < 25:
            return f"zu wenige ({nn})"
        tr = sum(z["y"][k] for z in sub); em = sum(z["pk"][k] for z in sub); var = sum(z["pk"][k] * (1 - z["pk"][k]) for z in sub)
        return (f"{100 * tr / nn:.1f} % / {100 * em / nn:.1f} % / {100 * sum((z['q'][k] - 1) if z['y'][k] else -1.0 for z in sub) / nn:+.1f} %"
                f" ({nn}; {(tr - em) / math.sqrt(var):+.1f})")
    P(f"- „Ballbesitz-Duell“ = Summe der Saison-Ballbesitzwerte beider Teams in den obersten 10 % (ab {g10:.0f} %, Schwelle aus Zeitraum I)")
    for si in range(1, 6):
        P(f"  - {cm.JAHRE[si]}: {zl([z for z in ZZ if z['saison'] == si and bb(z) >= g10])}")
    for liga in cm.LIGEN:
        P(f"  - {liga}: {zl([z for z in ZZ if z['liga'] == liga and bb(z) >= g10])}")
    for titel, bed in (("beide Teams je mindestens 52 % Ballbesitz", lambda z: min(z["H"]["poss"], z["A"]["poss"]) >= 52),
                       ("beide je mindestens 54 %", lambda z: min(z["H"]["poss"], z["A"]["poss"]) >= 54),
                       ("Einbahnstraße: ein Team ab 58 %, das andere höchstens 45 %", lambda z: max(z["H"]["poss"], z["A"]["poss"]) >= 58 and min(z["H"]["poss"], z["A"]["poss"]) <= 45)):
        P(f"- {titel}: I {zl([z for z in ZZ if z['saison'] in EIN and bed(z)])} | II {zl([z for z in ZZ if z['saison'] in NACH and bed(z)])}")
    e = [z for z in ZZ if z["saison"] in EIN]; n2 = [z for z in ZZ if z["saison"] in NACH]
    mu = np.mean([bb(z) for z in e]); sd = np.std([bb(z) for z in e])
    X = lambda teil: np.column_stack([[lg(z["pk"]["Über 2,5"]) for z in teil], [(bb(z) - mu) / sd for z in teil]])
    w, _ = logit(X(e), np.array([float(z["y"]["Über 2,5"]) for z in e]))
    P("- Sauberer Test: „Quote + Ballbesitz“ nur auf Zeitraum I eingestellt, dann als Spielregel „Über 2,5, wenn mindestens 2 % Vorteil“:")
    for name, teil in (("Zeitraum I (eingestellt)", e), ("Zeitraum II (ungesehen)", n2)):
        p = 1 / (1 + np.exp(-(np.column_stack([np.ones(len(teil)), X(teil)]) @ w)))
        P(f"  - {name}: {ertrag([(z['q']['Über 2,5'] - 1) if z['y']['Über 2,5'] else -1.0 for z, pi in zip(teil, p) if pi * z['q']['Über 2,5'] - 1 >= 0.02])}")


if __name__ == "__main__":
    sys.exit(main())
