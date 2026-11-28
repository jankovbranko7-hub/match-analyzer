#!/usr/bin/env python3
"""Verbesserungssuche 1.5, Teil Lage: Was der Lage-Check (Rang 1) zählt, an alten Spielen nachgeprüft.

Für jeden zählbaren Lage-Faktor (Serien, Dringlichkeit, Trainerwechsel, Belastung, Aufsteiger) wird gefragt:
  1. Gewinnt das betroffene Team öfter oder seltener, als seine Saisonstärke erwarten lässt? (Ist der Faktor echt?)
  2. Gewinnt es öfter oder seltener, als der Markt erwartet? (Weiß die Quote das schon?)
  3. Was bringt ein Einsatz auf das Team bzw. auf den Gegner?
Dazu: Form-Zeiträume (3, 6, 10, 15 Spiele, Saison), „Form gegen Erwartung“ und Tor-Serien für die Tor-Märkte.

„Saisonstärke“ = Schätzung aus xG-Differenz, Tordifferenz, Punkten je Spiel der Saison und Heimrecht (auf 2022/23–2024/25
eingestellt). „Markt“ = Wahrscheinlichkeit aus der Quote ohne Marge. Ändert keine Regel.

Aufruf:  python3 -I werkzeuge/b_lage.py --cache <Ordner>
"""
import argparse
import bisect
import collections
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c_modell as cm          # noqa: E402
from b_suche import logit_fit, logit_p, ll, ertrag  # noqa: E402

EIN, NACH = (1, 2, 3), (4, 5)
TAG = 86400


def roh(cache, sid):
    t = open(os.path.join(cache, f"lm_{sid}.json")).read()
    d = json.loads(t[:t.rfind("__HTTP")])["data"]
    runden = collections.Counter(m.get("roundID") for m in d)
    return [m for m in d if runden[m.get("roundID")] >= 10 or sid in EP_IDS]


EP_IDS = set()


def bauen(cache):
    ep = json.load(open(os.path.join(cache, "europapokal.json")))
    for ids in ep.values():
        EP_IDS.update(i for i in ids if i)
    # alle Spieltermine je Team (Liga + Europapokal), für Ruhetage
    termine = collections.defaultdict(list)
    ep_termine = collections.defaultdict(list)
    for sid in EP_IDS:
        for m in roh(cache, sid):
            if m["status"] in ("canceled", "cancelled"):
                continue
            for t in (m["homeID"], m["awayID"]):
                termine[t].append(m["date_unix"]); ep_termine[t].append(m["date_unix"])
    saisons = {}
    for liga, ids in cm.LIGEN.items():
        for i, sid in enumerate(ids):
            sp = sorted((m for m in roh(cache, sid) if m["status"] not in ("canceled", "cancelled")), key=lambda m: (m["date_unix"], m["id"]))
            saisons[(liga, i)] = sp
            for m in sp:
                termine[m["homeID"]].append(m["date_unix"]); termine[m["awayID"]].append(m["date_unix"])
    for t in termine:
        termine[t].sort()
    for t in ep_termine:
        ep_termine[t].sort()

    Z = []
    for (liga, si), sp in saisons.items():
        if si == 0:
            continue
        vor = {t for m in saisons[(liga, si - 1)] for t in (m["homeID"], m["awayID"])}
        teams = {t for m in sp for t in (m["homeID"], m["awayID"])}
        gesamt = collections.Counter()
        for m in sp:
            gesamt[m["homeID"]] += 1; gesamt[m["awayID"]] += 1
        laenge = max(gesamt.values())
        hist = collections.defaultdict(list)
        for m in sp:
            if m["status"] != "complete":
                continue
            h, a, gh, ga = m["homeID"], m["awayID"], m["homeGoalCount"], m["awayGoalCount"]
            q = {name: (m.get(feld) or 0) for name, feld in cm.QUOTENFELD.items()}
            pk = cm.markt_wkt(q)
            xh, xa = m.get("team_a_xg") or 0, m.get("team_b_xg") or 0
            if not (xh > 0 and xa > 0):
                xh = xa = 0
            if len(hist[h]) >= 6 and len(hist[a]) >= 6 and pk:
                pkt = {t: sum(x["p"] for x in hist[t]) for t in teams}
                td = {t: sum(x["gf"] - x["ga"] for x in hist[t]) for t in teams}
                rang = sorted(teams, key=lambda t: (-pkt[t], -td[t]))
                platz = {t: i + 1 for i, t in enumerate(rang)}
                n = len(teams)
                ab_grenze = pkt[rang[n - 4]]         # Punkte des letzten sicheren Platzes (drei Absteiger angenommen)
                eu_grenze = pkt[rang[min(5, n - 1)]]  # Punkte von Platz 6

                def seite(t, heim, coach, gegner):
                    sp_ = hist[t]; k = len(sp_)
                    def folge(bed):
                        c = 0
                        for x in reversed(sp_):
                            if not bed(x):
                                break
                            c += 1
                        return c
                    ort = [x for x in sp_ if x["heim"] == heim]
                    def folge_ort(bed):
                        c = 0
                        for x in reversed(ort):
                            if not bed(x):
                                break
                            c += 1
                        return c
                    xs = [x for x in sp_ if x["xg"] > 0]
                    def fenster(w, f):
                        s = sp_[-w:]
                        return sum(f(x) for x in s) / len(s)
                    i = bisect.bisect_left(termine[t], m["date_unix"])
                    davor = termine[t][i - 1] if i > 0 else None
                    j = bisect.bisect_right(termine[t], m["date_unix"])
                    danach = termine[t][j] if j < len(termine[t]) else None
                    e = ep_termine.get(t, [])
                    ei = bisect.bisect_left(e, m["date_unix"])
                    ep_davor = e[ei - 1] if ei > 0 else None
                    ej = bisect.bisect_right(e, m["date_unix"])
                    ep_danach = e[ej] if ej < len(e) else None
                    coaches = [x["coach"] for x in sp_]
                    neu_tr = None
                    if coach and all(coaches[-3:]):
                        c = 0
                        for x in reversed(coaches):
                            if x != coach:
                                break
                            c += 1
                        if c < k:           # es gab in dieser Saison schon einen anderen Trainer
                            neu_tr = c       # so viele Spiele hat der jetzige Trainer schon
                    return dict(
                        k=k, rest=laenge - k, platz=platz[t], pkt=pkt[t], letzter=platz[t] == n,
                        ppg=pkt[t] / k, td=td[t] / k,
                        xd=(sum(x["xg"] - x["xga"] for x in xs) / len(xs)) if len(xs) >= 4 else td[t] / k,
                        sieglos=folge(lambda x: x["p"] < 3), ungeschl=folge(lambda x: x["p"] > 0),
                        siege=folge(lambda x: x["p"] == 3), niederl=folge(lambda x: x["p"] == 0),
                        ohne_tor=folge(lambda x: x["gf"] == 0), mit_tor=folge(lambda x: x["gf"] > 0),
                        mit_gegentor=folge(lambda x: x["ga"] > 0), zu_null=folge(lambda x: x["ga"] == 0),
                        ort_ungeschl=folge_ort(lambda x: x["p"] > 0), ort_sieglos=folge_ort(lambda x: x["p"] < 3),
                        ort_siege=folge_ort(lambda x: x["p"] == 3), ort_n=len(ort),
                        letzt=sp_[-1]["gf"] - sp_[-1]["ga"],
                        abstand_ab=pkt[t] - ab_grenze, abstand_eu=pkt[t] - eu_grenze,
                        tage=(m["date_unix"] - davor) / TAG if davor else None,
                        tage_danach=(danach - m["date_unix"]) / TAG if danach else None,
                        ep_davor=(m["date_unix"] - ep_davor) / TAG if ep_davor else None,
                        ep_danach=(ep_danach - m["date_unix"]) / TAG if ep_danach else None,
                        neu_trainer=neu_tr, aufsteiger=t not in vor,
                        p3=fenster(3, lambda x: x["p"]), p6=fenster(6, lambda x: x["p"]), p10=fenster(10, lambda x: x["p"]),
                        p15=fenster(15, lambda x: x["p"]),
                        xd3=fenster(3, lambda x: x["xg"] - x["xga"] if x["xg"] else x["gf"] - x["ga"]),
                        xd6=fenster(6, lambda x: x["xg"] - x["xga"] if x["xg"] else x["gf"] - x["ga"]),
                        xd10=fenster(10, lambda x: x["xg"] - x["xga"] if x["xg"] else x["gf"] - x["ga"]),
                        xd15=fenster(15, lambda x: x["xg"] - x["xga"] if x["xg"] else x["gf"] - x["ga"]),
                        heiss6=sum(x["p"] - x["erw"] for x in sp_[-6:] if x["erw"] is not None) / 6,
                        heiss3=sum(x["p"] - x["erw"] for x in sp_[-3:] if x["erw"] is not None) / 3,
                        ue6=sum(x["gf"] + x["ga"] > 2 for x in sp_[-6:]) / 6, bt6=sum(x["gf"] > 0 and x["ga"] > 0 for x in sp_[-6:]) / 6,
                        ue=sum(x["gf"] + x["ga"] > 2 for x in sp_) / k, bt=sum(x["gf"] > 0 and x["ga"] > 0 for x in sp_) / k)
                Z.append(dict(liga=liga, saison=si, q=q, pk=pk, gh=gh, ga=ga,
                              y=cm.ausgang(dict(gh=gh, ga=ga)),
                              H=seite(h, True, m.get("coach_a_ID") or 0, a), A=seite(a, False, m.get("coach_b_ID") or 0, h)))
            ph = gh > ga and 3 or (gh == ga and 1 or 0); pa = ga > gh and 3 or (gh == ga and 1 or 0)
            eh = (3 * pk["Heimsieg"] + pk["Remis"]) if pk else None
            ea = (3 * pk["Auswärtssieg"] + pk["Remis"]) if pk else None
            hist[h].append(dict(heim=True, gf=gh, ga=ga, xg=xh, xga=xa, p=ph, erw=eh, coach=m.get("coach_a_ID") or 0))
            hist[a].append(dict(heim=False, gf=ga, ga=gh, xg=xa, xga=xh, p=pa, erw=ea, coach=m.get("coach_b_ID") or 0))
    return Z


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    arg = ap.parse_args()
    Z = bauen(arg.cache)
    ein = [z for z in Z if z["saison"] in EIN]
    P = print
    P("## Verbesserungssuche 1.5 · Lage-Faktoren an alten Spielen")
    P(f"- {len(Z)} Ligaspiele mit Quoten (zwölf Ligen, 2022/23 bis 28.11.2026), beide Teams mit mindestens 6 Saisonspielen.")

    # Saisonstärke als Vergleich
    X = lambda teil: np.array([[z["H"]["xd"] - z["A"]["xd"], z["H"]["td"] - z["A"]["td"], z["H"]["ppg"] - z["A"]["ppg"]] for z in teil])
    wh = logit_fit(X(ein), np.array([float(z["y"]["Heimsieg"]) for z in ein]))
    wa = logit_fit(X(ein), np.array([float(z["y"]["Auswärtssieg"]) for z in ein]))
    bh, ba = logit_p(wh, X(Z)), logit_p(wa, X(Z))
    for z, a, b in zip(Z, bh, ba):
        z["basis"] = {"H": float(a), "A": float(b)}

    def faktor(name, bed):
        """bed(z, seite, eigene, gegner) -> True, wenn der Faktor für dieses Team gilt."""
        tr = erw_b = erw_m = var_m = 0.0; n = 0; auf = []; gegen = []
        for z in Z:
            for s, o, ks, ko in (("H", "A", "Heimsieg", "Auswärtssieg"), ("A", "H", "Auswärtssieg", "Heimsieg")):
                if bed(z, s, z[s], z[o]):
                    n += 1; tr += z["y"][ks]; erw_b += z["basis"][s]; erw_m += z["pk"][ks]; var_m += z["pk"][ks] * (1 - z["pk"][ks])
                    auf.append((z["q"][ks] - 1) if z["y"][ks] else -1.0)
                    gegen.append((z["q"][ko] - 1) if z["y"][ko] else -1.0)
        if n < 80:
            P(f"- {name}: nur {n} Fälle – zu wenige"); return
        zwert = (tr - erw_m) / math.sqrt(var_m)
        merk = " ⚠ weicht vom Markt ab" if abs(zwert) >= 2 else ""
        P(f"- {name}: {n} Fälle · Team gewinnt {100 * tr / n:.1f} % · nach Saisonstärke erwartet {100 * erw_b / n:.1f} % · Markt erwartete {100 * erw_m / n:.1f} %"
          f" · Einsatz auf das Team {100 * sum(auf) / n:+.1f} % · auf den Gegner {100 * sum(gegen) / n:+.1f} %{merk}")

    P("\nLesehilfe: „nach Saisonstärke erwartet“ zeigt, ob der Faktor über die Saisonzahlen hinaus etwas sagt; „Markt erwartete“ zeigt,")
    P("ob die Quote es schon weiß. ⚠ = der Unterschied zum Markt ist größer als die doppelte Zufallsschwankung.")

    P("\n### 1 · Serien (Liga, laufende Saison – wie im Lage-Check gezählt)")
    faktor("sieglos seit 4 oder mehr Ligaspielen", lambda z, s, e, g: e["sieglos"] >= 4)
    faktor("sieglos seit 6 oder mehr", lambda z, s, e, g: e["sieglos"] >= 6)
    faktor("ungeschlagen seit 5 oder mehr", lambda z, s, e, g: e["ungeschl"] >= 5)
    faktor("ungeschlagen seit 8 oder mehr", lambda z, s, e, g: e["ungeschl"] >= 8)
    faktor("3 oder mehr Siege in Folge", lambda z, s, e, g: e["siege"] >= 3)
    faktor("5 oder mehr Siege in Folge", lambda z, s, e, g: e["siege"] >= 5)
    faktor("3 oder mehr Niederlagen in Folge", lambda z, s, e, g: e["niederl"] >= 3)
    faktor("4 oder mehr Niederlagen in Folge", lambda z, s, e, g: e["niederl"] >= 4)
    faktor("Heimteam daheim ungeschlagen seit 5 oder mehr", lambda z, s, e, g: s == "H" and e["ort_ungeschl"] >= 5)
    faktor("Heimteam daheim sieglos seit 4 oder mehr", lambda z, s, e, g: s == "H" and e["ort_sieglos"] >= 4)
    faktor("Gast auswärts sieglos seit 5 oder mehr", lambda z, s, e, g: s == "A" and e["ort_sieglos"] >= 5)
    faktor("Gast auswärts 3 oder mehr Siege in Folge", lambda z, s, e, g: s == "A" and e["ort_siege"] >= 3)
    faktor("letztes Spiel mit 3 oder mehr Toren Unterschied verloren", lambda z, s, e, g: e["letzt"] <= -3)
    faktor("letztes Spiel mit 3 oder mehr Toren Unterschied gewonnen", lambda z, s, e, g: e["letzt"] >= 3)
    faktor("Serie gegen Serie: Team ungeschlagen seit 5+, Gegner sieglos seit 4+", lambda z, s, e, g: e["ungeschl"] >= 5 and g["sieglos"] >= 4)

    P("\n### 2 · Dringlichkeit der Punkte (letztes Saisondrittel)")
    spaet = lambda e: e["rest"] <= e["k"] / 2
    kampf = lambda e: spaet(e) and e["abstand_ab"] <= 3
    nichts = lambda e: spaet(e) and e["abstand_ab"] >= 8 and e["abstand_eu"] <= -8
    faktor("Team im Abstiegskampf (höchstens 3 Punkte über dem Strich)", lambda z, s, e, g: kampf(e))
    faktor("Team im Abstiegskampf gegen Team, für das es um nichts geht", lambda z, s, e, g: kampf(e) and nichts(g))
    faktor("Team, für das es um nichts geht (8+ Punkte von Abstieg und Platz 6)", lambda z, s, e, g: nichts(e))
    faktor("Team unter den ersten 3 im letzten Saisondrittel", lambda z, s, e, g: spaet(e) and e["platz"] <= 3)
    faktor("Abstiegskampf in den letzten 5 Spielen der Saison", lambda z, s, e, g: e["rest"] <= 5 and e["abstand_ab"] <= 3)
    faktor("Abstiegskampf daheim (letztes Saisondrittel)", lambda z, s, e, g: s == "H" and kampf(e))

    P("\n### 3 · Trainerwechsel in der laufenden Saison (wo FS die Trainer führt)")
    faktor("1. Spiel unter dem neuen Trainer", lambda z, s, e, g: e["neu_trainer"] == 0)
    faktor("2. bis 4. Spiel unter dem neuen Trainer", lambda z, s, e, g: e["neu_trainer"] in (1, 2, 3))
    faktor("5. bis 10. Spiel unter dem neuen Trainer", lambda z, s, e, g: e["neu_trainer"] is not None and 4 <= e["neu_trainer"] <= 9)

    P("\n### 4 · Belastung (Ruhetage aus Liga- und Europapokalspielen; nationale Pokalspiele führt FS nicht)")
    faktor("höchstens 3 Tage seit dem letzten Spiel", lambda z, s, e, g: e["tage"] is not None and e["tage"] <= 3.5)
    faktor("höchstens 3 Tage Pause, Gegner mindestens 6", lambda z, s, e, g: e["tage"] is not None and e["tage"] <= 3.5 and g["tage"] is not None and g["tage"] >= 5.5)
    faktor("Europapokal in den 4 Tagen davor", lambda z, s, e, g: e["ep_davor"] is not None and e["ep_davor"] <= 4.5)
    faktor("Europapokal davor, Gegner ohne Europapokal davor", lambda z, s, e, g: e["ep_davor"] is not None and e["ep_davor"] <= 4.5 and not (g["ep_davor"] is not None and g["ep_davor"] <= 4.5))
    faktor("Europapokal davor und auswärts", lambda z, s, e, g: s == "A" and e["ep_davor"] is not None and e["ep_davor"] <= 4.5)
    faktor("Europapokal in den 4 Tagen danach", lambda z, s, e, g: e["ep_danach"] is not None and e["ep_danach"] <= 4.5)
    faktor("Europapokal davor UND danach", lambda z, s, e, g: e["ep_davor"] is not None and e["ep_davor"] <= 4.5 and e["ep_danach"] is not None and e["ep_danach"] <= 4.5)
    faktor("mindestens 10 Tage Pause (z. B. nach Länderspielpause)", lambda z, s, e, g: e["tage"] is not None and e["tage"] >= 10)

    P("\n### 5 · Aufsteiger und Tabellenlage")
    faktor("Aufsteiger (erste Saison in der Liga), daheim", lambda z, s, e, g: s == "H" and e["aufsteiger"])
    faktor("Aufsteiger, auswärts", lambda z, s, e, g: s == "A" and e["aufsteiger"])
    faktor("Tabellenführer", lambda z, s, e, g: e["platz"] == 1)
    faktor("Tabellenletzter", lambda z, s, e, g: e["letzter"])
    faktor("Spitzenspiel: beide unter den ersten 4 – Heimteam", lambda z, s, e, g: s == "H" and e["platz"] <= 4 and g["platz"] <= 4)

    # ---------- Form-Zeiträume ----------
    P("\n### 6 · Wie viele letzte Spiele sollen zählen? (Heimsieg ja/nein, Fehlermaß auf den Nachprüf-Spielen, kleiner = besser)")
    lang = [z for z in Z if min(z["H"]["k"], z["A"]["k"]) >= 15]
    le = [z for z in lang if z["saison"] in EIN]; ln = [z for z in lang if z["saison"] in NACH]
    ye = np.array([float(z["y"]["Heimsieg"]) for z in le]); yn = np.array([float(z["y"]["Heimsieg"]) for z in ln])
    P(f"(nur Spiele, in denen beide Teams mindestens 15 Saisonspiele hatten: Einstellen {len(le)}, Nachprüfen {len(ln)})")
    def test(namen_f):
        Xe = np.array([[f(z) for f in namen_f] for z in le]); Xn = np.array([[f(z) for f in namen_f] for z in ln])
        return ll(logit_p(logit_fit(Xe, ye), Xn), yn)
    P(f"- Grundwert: {ll(np.full(len(ln), ye.mean()), yn):.4f}")
    for w in ("3", "6", "10", "15"):
        P(f"- letzte {w}: Punkte {test([lambda z, w=w: z['H']['p' + w] - z['A']['p' + w]]):.4f} · xG-Differenz {test([lambda z, w=w: z['H']['xd' + w] - z['A']['xd' + w]]):.4f}")
    P(f"- ganze Saison: Punkte {test([lambda z: z['H']['ppg'] - z['A']['ppg']]):.4f} · xG-Differenz {test([lambda z: z['H']['xd'] - z['A']['xd']]):.4f}")
    P(f"- Saison-xG-Differenz + xG-Differenz der letzten 6: {test([lambda z: z['H']['xd'] - z['A']['xd'], lambda z: z['H']['xd6'] - z['A']['xd6']]):.4f}")
    P(f"- Markt: {ll(np.array([z['pk']['Heimsieg'] for z in ln]), yn):.4f}")

    P("\n### 7 · „Heiß“ oder „kalt“: Form gegen die Erwartung (Punkte der letzten 6 minus die Punkte, die der Markt in diesen Spielen erwartete)")
    faktor("heiß: in den letzten 6 mindestens 4 Punkte mehr als erwartet", lambda z, s, e, g: e["heiss6"] * 6 >= 4)
    faktor("sehr heiß: mindestens 6 Punkte mehr als erwartet", lambda z, s, e, g: e["heiss6"] * 6 >= 6)
    faktor("kalt: mindestens 4 Punkte weniger als erwartet", lambda z, s, e, g: e["heiss6"] * 6 <= -4)
    faktor("sehr kalt: mindestens 6 Punkte weniger als erwartet", lambda z, s, e, g: e["heiss6"] * 6 <= -6)
    faktor("heiß gegen kalt (Team +4, Gegner −4)", lambda z, s, e, g: e["heiss6"] * 6 >= 4 and g["heiss6"] * 6 <= -4)
    lg = lambda p: math.log(p / (1 - p))
    Xm = np.array([[lg(z["pk"]["Heimsieg"]), z["H"]["heiss6"] - z["A"]["heiss6"]] for z in Z])
    w = logit_fit(Xm, np.array([float(z["y"]["Heimsieg"]) for z in Z]))
    P(f"- Gewicht der Form neben dem Markt (Heimsieg; 0 = der Markt weiß schon alles): {w[2]:+.3f} je Punkt Unterschied je Spiel (Markt-Gewicht {w[1]:.2f})")

    # ---------- Tor-Serien ----------
    P("\n### 8 · Tor-Serien und Tor-Märkte (eingetroffen · vom Markt erwartet · Ertrag)")
    def tor(name, bed, k):
        sub = [z for z in Z if bed(z)]
        if len(sub) < 80:
            P(f"- {name}: nur {len(sub)} Fälle – zu wenige"); return
        tr = sum(z["y"][k] for z in sub); erw = sum(z["pk"][k] for z in sub); var = sum(z["pk"][k] * (1 - z["pk"][k]) for z in sub)
        merk = " ⚠ weicht vom Markt ab" if abs(tr - erw) / math.sqrt(var) >= 2 else ""
        P(f"- {name} → {k}: {len(sub)} Fälle · eingetroffen {100 * tr / len(sub):.1f} % · Markt erwartete {100 * erw / len(sub):.1f} % · "
          f"{ertrag([(z['q'][k] - 1) if z['y'][k] else -1.0 for z in sub])}{merk}")
    tor("ein Team seit 2+ Spielen ohne Tor", lambda z: max(z["H"]["ohne_tor"], z["A"]["ohne_tor"]) >= 2, "Beide treffen – Nein")
    tor("ein Team seit 3+ Spielen ohne Tor", lambda z: max(z["H"]["ohne_tor"], z["A"]["ohne_tor"]) >= 3, "Beide treffen – Nein")
    tor("ein Team seit 3+ Spielen ohne Tor", lambda z: max(z["H"]["ohne_tor"], z["A"]["ohne_tor"]) >= 3, "Unter 2,5")
    tor("beide Teams treffen seit 6+ Spielen immer", lambda z: min(z["H"]["mit_tor"], z["A"]["mit_tor"]) >= 6, "Beide treffen – Ja")
    tor("beide Teams kassieren seit 6+ Spielen immer", lambda z: min(z["H"]["mit_gegentor"], z["A"]["mit_gegentor"]) >= 6, "Beide treffen – Ja")
    tor("beide Teams kassieren seit 6+ Spielen immer", lambda z: min(z["H"]["mit_gegentor"], z["A"]["mit_gegentor"]) >= 6, "Über 2,5")
    tor("ein Team seit 3+ Spielen zu null", lambda z: max(z["H"]["zu_null"], z["A"]["zu_null"]) >= 3, "Beide treffen – Nein")
    tor("ein Team seit 3+ Spielen zu null", lambda z: max(z["H"]["zu_null"], z["A"]["zu_null"]) >= 3, "Unter 2,5")
    tor("Heimteam trifft seit 8+ Spielen, Gast kassiert seit 8+ Spielen", lambda z: z["H"]["mit_tor"] >= 8 and z["A"]["mit_gegentor"] >= 8, "Über 2,5")
    tor("gegensätzliche Profile (ein Team 5+ von 6 über, das andere höchstens 1 von 6)", lambda z: max(z["H"]["ue6"], z["A"]["ue6"]) >= 5 / 6 - 1e-9 and min(z["H"]["ue6"], z["A"]["ue6"]) <= 1 / 6 + 1e-9, "Über 2,5")
    tor("Europapokal davor bei einem Team", lambda z: any(e["ep_davor"] is not None and e["ep_davor"] <= 4.5 for e in (z["H"], z["A"])), "Über 2,5")
    tor("letztes Saisondrittel, für beide geht es um nichts", lambda z: all(e["rest"] <= e["k"] / 2 and e["abstand_ab"] >= 8 and e["abstand_eu"] <= -8 for e in (z["H"], z["A"])), "Über 2,5")
    tor("letzte 3 Spieltage der Saison", lambda z: max(z["H"]["rest"], z["A"]["rest"]) <= 3, "Über 2,5")
    for k, k6, ks in (("Über 2,5", "ue6", "ue"), ("Beide treffen – Ja", "bt6", "bt")):
        Xm = np.array([[lg(z["pk"][k]), z["H"][k6] + z["A"][k6], z["H"][ks] + z["A"][ks]] for z in Z])
        w = logit_fit(Xm, np.array([float(z["y"][k]) for z in Z]))
        P(f"- Gewicht neben dem Markt für {k}: letzte 6 beider Teams {w[2]:+.3f} · Saison beider Teams {w[3]:+.3f} (Markt-Gewicht {w[1]:.2f}; 0 = der Markt weiß es schon)")

    # ---------- Gegenprobe ----------
    P("\n### 9 · Gegenprobe der auffälligen Befunde: hält es auf beiden Zeiträumen? (Einstellen 2022/23–2024/25 | Nachprüfen 2025/26–2026/27)")
    P("Je Zeile: eingetroffen / vom Markt erwartet / Ertrag. Nur was auf BEIDEN Zeiträumen in dieselbe Richtung zeigt, ist ernst zu nehmen.")
    def probe(name, wetten):
        """wetten(z) -> Liste von Märkten bzw. (Seite) die in diesem Spiel gespielt würden."""
        teile = []
        for per in (EIN, NACH):
            g = []; tr = erw = 0.0
            for z in Z:
                if z["saison"] not in per:
                    continue
                for k in wetten(z):
                    g.append((z["q"][k] - 1) if z["y"][k] else -1.0); tr += z["y"][k]; erw += z["pk"][k]
            n = len(g)
            teile.append(f"{100 * tr / n:.1f} % / {100 * erw / n:.1f} % / {ertrag(g)}" if n else "–")
        P(f"- {name}: " + " | ".join(teile))
    sieg = {"H": "Heimsieg", "A": "Auswärtssieg"}
    def team(bed, gegner=False):
        def w(z):
            out = []
            for s, o in (("H", "A"), ("A", "H")):
                if bed(z, s, z[s], z[o]):
                    out.append(sieg[o] if gegner else sieg[s])
            return out
        return w
    probe("Beide treffen – Ja, wenn ein Team seit 2+ Spielen ohne Tor ist", lambda z: ["Beide treffen – Ja"] if max(z["H"]["ohne_tor"], z["A"]["ohne_tor"]) >= 2 else [])
    probe("Beide treffen – Nein im selben Fall", lambda z: ["Beide treffen – Nein"] if max(z["H"]["ohne_tor"], z["A"]["ohne_tor"]) >= 2 else [])
    probe("Über 2,5, wenn ein Team seit 2+ Spielen ohne Tor ist", lambda z: ["Über 2,5"] if max(z["H"]["ohne_tor"], z["A"]["ohne_tor"]) >= 2 else [])
    probe("Sieg des Teams, das seit 2+ Spielen ohne Tor ist", team(lambda z, s, e, g: e["ohne_tor"] >= 2))
    probe("Über 2,5 an den letzten 3 Spieltagen der Saison", lambda z: ["Über 2,5"] if max(z["H"]["rest"], z["A"]["rest"]) <= 3 else [])
    probe("Beide treffen – Ja an den letzten 3 Spieltagen", lambda z: ["Beide treffen – Ja"] if max(z["H"]["rest"], z["A"]["rest"]) <= 3 else [])
    probe("Sieg gegen ein Team mit 3+ Niederlagen in Folge", team(lambda z, s, e, g: e["niederl"] >= 3, gegner=True))
    probe("Sieg des Heimteams, das daheim seit 5+ ungeschlagen ist", team(lambda z, s, e, g: s == "H" and e["ort_ungeschl"] >= 5))
    probe("Sieg gegen ein Heimteam, das daheim seit 4+ sieglos ist", team(lambda z, s, e, g: s == "H" and e["ort_sieglos"] >= 4, gegner=True))
    probe("Sieg gegen einen Aufsteiger, der auswärts spielt", team(lambda z, s, e, g: s == "A" and e["aufsteiger"], gegner=True))
    probe("Sieg des „heißen“ Teams gegen ein „kaltes“ (+4 / −4 Punkte gegen die Erwartung)", team(lambda z, s, e, g: e["heiss6"] * 6 >= 4 and g["heiss6"] * 6 <= -4))
    probe("Sieg gegen ein „sehr kaltes“ Team (−6 Punkte gegen die Erwartung)", team(lambda z, s, e, g: e["heiss6"] * 6 <= -6, gegner=True))
    probe("Sieg des Teams mit höchstens 3 Tagen Pause gegen ausgeruhten Gegner", team(lambda z, s, e, g: e["tage"] is not None and e["tage"] <= 3.5 and g["tage"] is not None and g["tage"] >= 5.5))
    probe("Sieg des Tabellenführers", team(lambda z, s, e, g: e["platz"] == 1))
    probe("Sieg eines Teams unter den ersten 3 im letzten Saisondrittel", team(lambda z, s, e, g: e["rest"] <= e["k"] / 2 and e["platz"] <= 3))
    probe("Über 2,5, wenn beide Teams seit 6+ Spielen immer kassieren", lambda z: ["Über 2,5"] if min(z["H"]["mit_gegentor"], z["A"]["mit_gegentor"]) >= 6 else [])
    probe("Unter 2,5, wenn beide Teams seit 6+ Spielen immer kassieren", lambda z: ["Unter 2,5"] if min(z["H"]["mit_gegentor"], z["A"]["mit_gegentor"]) >= 6 else [])

    # ---------- Profile der Tor-Märkte ----------
    P("\n### 10 · Tor-Profile: Überschätzt der Markt „Tor-Teams“ und „Minimalisten“? (Einstellen | Nachprüfen)")
    probe("Über 2,5, wenn beide Teams in der Saison mindestens 65 % über 2,5 haben", lambda z: ["Über 2,5"] if min(z["H"]["ue"], z["A"]["ue"]) >= 0.65 else [])
    probe("Unter 2,5 im selben Fall", lambda z: ["Unter 2,5"] if min(z["H"]["ue"], z["A"]["ue"]) >= 0.65 else [])
    probe("Unter 2,5, wenn beide Teams in der Saison höchstens 40 % über 2,5 haben", lambda z: ["Unter 2,5"] if max(z["H"]["ue"], z["A"]["ue"]) <= 0.40 else [])
    probe("Über 2,5 im selben Fall", lambda z: ["Über 2,5"] if max(z["H"]["ue"], z["A"]["ue"]) <= 0.40 else [])
    probe("Beide treffen – Ja, wenn bei beiden Teams in der Saison mindestens 65 % beide trafen", lambda z: ["Beide treffen – Ja"] if min(z["H"]["bt"], z["A"]["bt"]) >= 0.65 else [])
    probe("Beide treffen – Nein, wenn bei beiden höchstens 40 %", lambda z: ["Beide treffen – Nein"] if max(z["H"]["bt"], z["A"]["bt"]) <= 0.40 else [])
    probe("Beide treffen – Ja im selben Fall (höchstens 40 %)", lambda z: ["Beide treffen – Ja"] if max(z["H"]["bt"], z["A"]["bt"]) <= 0.40 else [])
    probe("Über 2,5, wenn beide in den letzten 6 mindestens 5-mal über lagen", lambda z: ["Über 2,5"] if min(z["H"]["ue6"], z["A"]["ue6"]) >= 5 / 6 - 1e-9 else [])
    probe("Unter 2,5, wenn beide in den letzten 6 höchstens 1-mal über lagen", lambda z: ["Unter 2,5"] if max(z["H"]["ue6"], z["A"]["ue6"]) <= 1 / 6 + 1e-9 else [])

    # ---------- je Liga ----------
    P("\n### 11 · Hält das Wichtigste in jeder Liga? (alle Spielzeiten)")
    P("Je Liga: (a) Fehlermaß Heimsieg mit Saison-xG-Differenz gegen Punkte der letzten 6 – kleiner = besser; (b) Beide treffen – Nein nach Tor-Flaute (2+ Spiele ohne Tor): eingetroffen / Markt erwartete / Ertrag")
    for liga in cm.LIGEN:
        sub = [z for z in Z if z["liga"] == liga]
        y = np.array([float(z["y"]["Heimsieg"]) for z in sub])
        a = np.array([[z["H"]["xd"] - z["A"]["xd"]] for z in sub]); b = np.array([[z["H"]["p6"] - z["A"]["p6"]] for z in sub])
        fl = [z for z in sub if max(z["H"]["ohne_tor"], z["A"]["ohne_tor"]) >= 2]
        k = "Beide treffen – Nein"
        P(f"- {liga}: (a) Saison {ll(logit_p(logit_fit(a, y), a), y):.4f} gegen letzte 6 {ll(logit_p(logit_fit(b, y), b), y):.4f}"
          f" · (b) {100 * sum(z['y'][k] for z in fl) / len(fl):.0f} % / {100 * sum(z['pk'][k] for z in fl) / len(fl):.0f} % / "
          f"{100 * sum((z['q'][k] - 1) if z['y'][k] else -1.0 for z in fl) / len(fl):+.0f} % ({len(fl)} Spiele)")


if __name__ == "__main__":
    sys.exit(main())
