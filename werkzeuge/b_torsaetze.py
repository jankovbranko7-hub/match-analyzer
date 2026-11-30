#!/usr/bin/env python3
"""Prüfung der Tor-Sätze T1–T3 (Schritt 5, seit Version 1.6) an alten Spielen – 30.11.2026, Auftrag des Nutzers:
vier FootyStats-PDFs ansehen und etwas finden, das den Sports-Mole-Check „definitiv“ verbessert.

Frage: Was bringen die vier Tor-Märkte, wenn man sie genau dann spielt, wenn die Zahlen-Seite des Systems sie trägt
(Über 2,5 – T1 „viele“ und T2 nicht „wenige“ · Unter 2,5 – T1 „wenige“ und T2 nicht „viele“ · Beide treffen – Ja – T3
„trifft“ und weder T1 noch T2 „wenige“ · Beide treffen – Nein – T3 „trifft nicht“)? Vor allem: „Beide treffen – Ja“ gegen
„Beide treffen – Nein“ (Stand der Prüfung: Version 1.7.2 spielte nur noch „Nein“; seit 1.7.3 werden beide nur beobachtet).

Nachbau der Sätze aus `REGELN-KURZ.md`, Schritt 5 – ohne Teamnews, ohne Lage, ohne Kontrolle (wie die Vorprüfung):
  - Werte der Saison **am Spielort** vor dem Spiel (Heimteam daheim, Gast auswärts; mindestens 5 Spiele mit xG und Schüssen):
    xG, Schüsse aufs Tor, xG gegen, Schüsse aufs Tor gegen.
  - Vergleichswert: Liga-Schnitt derselben Lage (Heimteams bzw. Auswärtsteams, laufende Saison bis zum Spiel).
  - „über/unter dem Schnitt“: xG auf eine Nachkommastelle, Schüsse aufs Tor auf ganze Zahlen gelesen; gleich = am Schnitt.
  - „klar“: zusätzlich Platz im oberen bzw. unteren Drittel der Liga (am Spielort).
  - xG und Schüsse aufs Tor müssen dasselbe zeigen, sonst „keinem“.
  - T3: schwächerer Angriff = kleineres xG je Spiel der Saison gesamt; Abstand unter 0,1 → der Satz muss für beide gelten.
  - „klarer Favorit“ (Schritt 4b) nur als Näherung: Punkte je Spiel, xG-Differenz und Tordifferenz der Saison zeigen alle mit
    mindestens 0,5 Abstand zum selben Team (Baustein d und der Spielort fehlen) – nur als Zusatzzeile.

Daten: Cache-Ordner im Format von `e_daten.py` (Branch `system-e`): `league-list.json` und je Saison `e_<season_id>.json`
(FootyStats `league-matches`, 46 Vereinsligen, 2020/21 bis heute). Das Werkzeug liest nur; kein Abruf, kein Schlüssel.
Drei Zeiträume wie in der Verbesserungssuche von System E: A1 2020/21–2022/23 · A2 2023/24–2024/25 · B 2025/26–2026/27.
„Markt“ = Wahrscheinlichkeit aus den Quoten ohne Marge; Lücke = Treffer − Markt; Ertrag je Einsatz zu den FootyStats-Quoten;
± = 2 Standardfehler; * = Lücke über der Zufallsgrenze.

Aufruf:  python3 -I werkzeuge/b_torsaetze.py --cache <Ordner>
Ändert keine Regel. Quoten nur in dieser Prüfung – nicht für die Tippwahl.
"""
import argparse
import collections
import json
import math
import os

P = print
JAHRE = {"20202021": 0, "2020": 0, "20212022": 1, "2021": 1, "20222023": 2, "2022": 2, "20232024": 3, "2023": 3,
         "20242025": 4, "2024": 4, "20252026": 5, "2025": 5, "20262027": 6, "2026": 6}
AUSSEN = {"International UEFA Nations League", "Europe UEFA Champions League", "Europe UEFA Europa League",
          "Europe UEFA Europa Conference League"}
PERN = ("A1", "A2", "B")
PERNAME = {"A1": "A1 2020/21–2022/23", "A2": "A2 2023/24–2024/25", "B": "B 2025/26–2026/27"}
GROSS = ("England Premier League", "Germany Bundesliga", "Spain La Liga", "Italy Serie A", "France Ligue 1")
MAERKTE = {
    "Über 2,5": (("odds_ft_over25", "odds_ft_under25"), 0, lambda h, a: h + a > 2),
    "Unter 2,5": (("odds_ft_over25", "odds_ft_under25"), 1, lambda h, a: h + a < 3),
    "Beide treffen – Ja": (("odds_btts_yes", "odds_btts_no"), 0, lambda h, a: h > 0 and a > 0),
    "Beide treffen – Nein": (("odds_btts_yes", "odds_btts_no"), 1, lambda h, a: h == 0 or a == 0),
}


def per(s):
    return "A1" if s <= 2 else "A2" if s <= 4 else "B"


def alle(cache):
    out = []
    for l in json.load(open(os.path.join(cache, "league-list.json")))["data"]:
        if l["name"] in AUSSEN:
            continue
        for x in l["season"]:
            if str(x["year"]) not in JAHRE:
                continue
            f = os.path.join(cache, f"e_{x['id']}.json")
            if not os.path.exists(f):
                continue
            for m in json.load(open(f)):
                if m["status"] != "complete":
                    continue
                m["liga"], m["saison"] = l["name"], JAHRE[str(x["year"])]
                out.append(m)
    out.sort(key=lambda m: (m["date_unix"], m["id"]))
    return out


def ohne_marge(*q):
    if any((x or 0) <= 1 for x in q):
        return None
    s = sum(1 / x for x in q)
    if s <= 1:
        return [1 / x / s for x in q]
    lo, hi = 0.5, 3.0
    for _ in range(50):
        k = (lo + hi) / 2
        if sum((1 / x) ** k for x in q) > 1:
            lo = k
        else:
            hi = k
    return [(1 / x) ** k for x in q]


def r1(x):
    return math.floor(x * 10 + 0.5) / 10


def r0(x):
    return math.floor(x + 0.5)


def mittel(l, k):
    return sum(x[k] for x in l) / len(l)


def lage(wert, schnitt, rund, alle_werte):
    """+2 klar über · +1 über · 0 am Schnitt · −1 unter · −2 klar unter (Platz im oberen/unteren Drittel nach Wert)."""
    a, b = rund(wert), rund(schnitt)
    if a == b:
        return 0
    n = len(alle_werte)
    drittel = max(1, round(n / 3))
    platz = 1 + sum(1 for v in alle_werte if v > wert)          # 1 = höchster Wert
    if a > b:
        return 2 if platz <= drittel else 1
    return -2 if platz > n - drittel else -1


def zeilen(cache):
    sp = alle(cache)
    runden = collections.Counter((m["liga"], m["saison"], m["roundID"]) for m in sp)
    heim = collections.defaultdict(lambda: collections.defaultdict(list))   # (liga, saison) → team → Heimspiele mit Werten
    ausw = collections.defaultdict(lambda: collections.defaultdict(list))
    ges = collections.defaultdict(lambda: collections.defaultdict(list))    # alle Spiele (Punkte, Tore, xG)
    out = []
    for m in sp:
        if runden[(m["liga"], m["saison"], m["roundID"])] < 10:
            continue
        key = (m["liga"], m["saison"])
        H, A = heim[key], ausw[key]
        th, ta = m["homeID"], m["awayID"]
        gh, ga = m["homeGoalCount"], m["awayGoalCount"]
        hh, aa = H[th], A[ta]
        if len(hh) >= 5 and len(aa) >= 5:
            # Liga-Schnitt derselben Lage und Werte aller Teams am Spielort (mindestens 3 Spiele dort)
            LH = [x for t in H.values() for x in t]
            LA = [x for t in A.values() for x in t]
            wH = {k: [mittel(t, k) for t in H.values() if len(t) >= 3] for k in ("xf", "sf", "xa", "sa")}
            wA = {k: [mittel(t, k) for t in A.values() if len(t) >= 3] for k in ("xf", "sf", "xa", "sa")}
            sH = {k: mittel(LH, k) for k in ("xf", "sf", "xa", "sa")}
            sA = {k: mittel(LA, k) for k in ("xf", "sf", "xa", "sa")}
            rund = {"xf": r1, "xa": r1, "sf": r0, "sa": r0}
            lh = {k: lage(mittel(hh, k), sH[k], rund[k], wH[k]) for k in rund}   # Heimteam daheim
            la = {k: lage(mittel(aa, k), sA[k], rund[k], wA[k]) for k in rund}   # Gast auswärts

            def satz(att, dfn):
                """Angriff gegen Abwehr gegenüber → 'viele' / 'wenige' / None."""
                if att["xf"] == 2 and att["sf"] == 2 and dfn["xa"] == 2 and dfn["sa"] == 2:
                    return "viele"
                if att["xf"] == -2 and att["sf"] == -2 and dfn["xa"] == -2 and dfn["sa"] == -2:
                    return "wenige"
                return None

            def trifft(att, dfn):
                """schwächerer Angriff → 'trifft' / 'nicht' / None."""
                if att["xf"] >= 0 and att["sf"] >= 0 and dfn["xa"] != -2 and dfn["sa"] != -2:
                    return "trifft"
                if att["xf"] == -2 and att["sf"] == -2 and dfn["xa"] == -2 and dfn["sa"] == -2:
                    return "nicht"
                return None

            t1, t2 = satz(lh, la), satz(la, lh)
            gH, gA = ges[key][th], ges[key][ta]
            xh, xa = mittel(gH, "xf"), mittel(gA, "xf")
            if abs(xh - xa) < 0.1:
                a, b = trifft(lh, la), trifft(la, lh)
                t3 = a if a == b else None
            else:
                t3 = trifft(lh, la) if xh < xa else trifft(la, lh)
            pk = lambda l: sum(3 if x["gf"] > x["ga"] else 1 if x["gf"] == x["ga"] else 0 for x in l) / len(l)  # noqa: E731
            d = (pk(gH) - pk(gA), (xh - mittel(gH, "xa")) - (xa - mittel(gA, "xa")),
                 (mittel(gH, "gf") - mittel(gH, "ga")) - (mittel(gA, "gf") - mittel(gA, "ga")))
            fav = all(x >= 0.5 for x in d) or all(x <= -0.5 for x in d)
            # Zahlen der PDFs (am Spielort): Anteil „beide treffen“ und Gegentore je Spiel
            btts = (sum(1 for x in hh if x["gf"] > 0 and x["ga"] > 0) / len(hh) + sum(1 for x in aa if x["gf"] > 0 and x["ga"] > 0) / len(aa)) / 2
            out.append(dict(m=m, per=per(m["saison"]), gh=gh, ga=ga, t1=t1, t2=t2, t3=t3, fav=fav, lh=lh, la=la, btts=btts,
                            xmin=min(mittel(hh, "xf"), mittel(aa, "xf")), gegH=mittel(hh, "ga"), gegA=mittel(aa, "ga"),
                            gross=m["liga"] in GROSS,
                            # für `b_spielbar.py`: Bausteine (a) Punkte je Spiel, (b) xG-Differenz, (c) Tordifferenz – Heim minus Gast
                            d=d, ort=pk(hh) - pk(aa), n=min(len(gH), len(gA)),
                            sd=(mittel(gH, "sf") - mittel(gH, "sa")) - (mittel(gA, "sf") - mittel(gA, "sa")),
                            dreiH=sum(1 for x in gH[-6:] if x["gf"] >= 3), dreiA=sum(1 for x in gA[-6:] if x["gf"] >= 3),
                            bes=(mittel(gH, "bp") + mittel(gA, "bp")) if all(x["bp"] > 0 for x in gH + gA) else None))
        xfh, xfa = m.get("team_a_xg") or 0, m.get("team_b_xg") or 0
        sh, sa = max(m.get("team_a_shotsOnTarget") or 0, 0), max(m.get("team_b_shotsOnTarget") or 0, 0)
        if xfh > 0 and xfa > 0 and sh + sa > 0:
            eh = dict(gf=gh, ga=ga, xf=xfh, xa=xfa, sf=sh, sa=sa, bp=max(m.get("team_a_possession") or 0, 0))
            ea = dict(gf=ga, ga=gh, xf=xfa, xa=xfh, sf=sa, sa=sh, bp=max(m.get("team_b_possession") or 0, 0))
            H[th].append(eh)
            A[ta].append(ea)
            ges[key][th].append(eh)
            ges[key][ta].append(ea)
    return out


def markt(z, name):
    felder, i, f = MAERKTE[name]
    c = z.setdefault("_pm", {})
    if felder not in c:
        q = [z["m"].get(x) or 0 for x in felder]
        pm = ohne_marge(*q)
        c[felder] = (q, pm) if pm and sum(1 / x for x in q) <= 1.25 else None
    if c[felder] is None:
        return None
    q, pm = c[felder]
    return q[i], pm[i], int(f(z["gh"], z["ga"]))


def kennz(w):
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
    return (f"{n} · Treffer {100 * hit:.1f} % · Markt {100 * mk:.1f} % · Lücke {100 * lu:+.1f} (±{100 * se:.1f}){'*' if abs(lu) > se else ''}"
            f" · Ertrag {100 * mr:+.1f} % (±{100 * sd:.1f})")


def wetten(Z, name, filt, p=None, q_min=None):
    w = []
    for z in Z:
        if (p and z["per"] != p) or not filt(z):
            continue
        x = markt(z, name)
        if x and (q_min is None or x[0] >= q_min - 1e-9):
            w.append((x[2], x[1], x[0]))
    return w


def drei(titel, Z, name, filt=lambda z: True, q_min=None):
    P(f"- **{titel}**")
    for p in PERN:
        P(f"  - {PERNAME[p]}: {kurz(wetten(Z, name, filt, p, q_min))}")
    P(f"  - zusammen: {kurz(wetten(Z, name, filt, None, q_min))}")


TRAGEN = {
    "Über 2,5": lambda z: z["t1"] == "viele" and z["t2"] != "wenige",
    "Unter 2,5": lambda z: z["t1"] == "wenige" and z["t2"] != "viele",
    "Beide treffen – Ja": lambda z: z["t3"] == "trifft" and z["t1"] != "wenige" and z["t2"] != "wenige",
    "Beide treffen – Nein": lambda z: z["t3"] == "nicht",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    arg = ap.parse_args()
    Z = zeilen(arg.cache)
    P("## Tor-Sätze T1–T3 an alten Spielen")
    P(f"- Spiele mit mindestens 5 Spielen je Team am Spielort (mit xG und Schüssen aufs Tor): {len(Z)} "
      f"(A1 {sum(z['per'] == 'A1' for z in Z)}, A2 {sum(z['per'] == 'A2' for z in Z)}, B {sum(z['per'] == 'B' for z in Z)})")
    c = collections.Counter((z["t1"], z["t2"], z["t3"]) for z in Z)
    P(f"- T1: viele {sum(v for k, v in c.items() if k[0] == 'viele')} · wenige {sum(v for k, v in c.items() if k[0] == 'wenige')} · "
      f"T2: viele {sum(v for k, v in c.items() if k[1] == 'viele')} · wenige {sum(v for k, v in c.items() if k[1] == 'wenige')} · "
      f"T3: trifft {sum(v for k, v in c.items() if k[2] == 'trifft')} · trifft nicht {sum(v for k, v in c.items() if k[2] == 'nicht')}")

    P("\n### 1 · Blind: jeder Markt in allen diesen Spielen")
    for name in MAERKTE:
        drei(name, Z, name)

    P("\n### 2 · Der Markt, wenn die Tor-Sätze ihn tragen (Zahlen-Seite „zum Tipp“)")
    for name, f in TRAGEN.items():
        drei(name, Z, name, f)

    P("\n### 3 · Beide treffen – genauer")
    drei("Ja – T3 „trifft“, ohne „klaren Favoriten“ (Näherung 4b)", Z, "Beide treffen – Ja", lambda z: TRAGEN["Beide treffen – Ja"](z) and not z["fav"])
    drei("Ja – T3 „trifft“, mit „klarem Favoriten“ (Näherung; im System nicht erlaubt)", Z, "Beide treffen – Ja",
         lambda z: TRAGEN["Beide treffen – Ja"](z) and z["fav"])
    drei("Ja – T3 „trifft“, Quote ab 1,80", Z, "Beide treffen – Ja", TRAGEN["Beide treffen – Ja"], q_min=1.80)
    drei("Ja – T3 „trifft“, Quote unter 1,80", Z, "Beide treffen – Ja",
         lambda z: TRAGEN["Beide treffen – Ja"](z) and (markt(z, "Beide treffen – Ja") or (9,))[0] < 1.80)
    drei("Nein – T3 „trifft nicht“, ohne „klaren Favoriten“ (Näherung)", Z, "Beide treffen – Nein", lambda z: z["t3"] == "nicht" and not z["fav"])
    drei("Nein – T3 „trifft nicht“, mit „klarem Favoriten“ (Näherung)", Z, "Beide treffen – Nein", lambda z: z["t3"] == "nicht" and z["fav"])
    drei("Gegenprobe: Ja, wenn T3 „trifft nicht“ lautet", Z, "Beide treffen – Ja", lambda z: z["t3"] == "nicht")
    drei("Gegenprobe: Nein, wenn T3 „trifft“ lautet", Z, "Beide treffen – Nein", TRAGEN["Beide treffen – Ja"])
    drei("Nein – schwächerer Angriff klar unter dem Schnitt (xG und Schüsse), Abwehr gegenüber egal", Z, "Beide treffen – Nein",
         lambda z: (z["lh"]["xf"] == -2 and z["lh"]["sf"] == -2) or (z["la"]["xf"] == -2 and z["la"]["sf"] == -2))

    P("\n### 4 · Fünf große Ligen (Premier League, Bundesliga, La Liga, Serie A, Ligue 1)")
    for name, f in TRAGEN.items():
        drei(name, Z, name, lambda z, f=f: z["gross"] and f(z))

    P("\n### 5 · Sätze der PDFs in denselben Spielen")
    drei("PDF „Betting on BTTS“: beide kassieren am Spielort ≥ 1,50 je Spiel → Ja", Z, "Beide treffen – Ja",
         lambda z: z["gegH"] >= 1.5 and z["gegA"] >= 1.5)
    drei("PDF „Match Search“: BTTS-Rang ≥ 65 % → Ja", Z, "Beide treffen – Ja", lambda z: z["btts"] >= 0.65)
    drei("BTTS-Rang ≥ 65 % und T3 „trifft“ → Ja", Z, "Beide treffen – Ja", lambda z: z["btts"] >= 0.65 and TRAGEN["Beide treffen – Ja"](z))
    drei("BTTS-Rang unter 50 % und T3 „trifft“ → Ja", Z, "Beide treffen – Ja", lambda z: z["btts"] < 0.50 and TRAGEN["Beide treffen – Ja"](z))
    drei("BTTS-Rang ≤ 35 % → Nein", Z, "Beide treffen – Nein", lambda z: z["btts"] <= 0.35)

    P("\n### 6 · Je Spielzeit: Ertrag der vier Märkte, wenn die Sätze sie tragen")
    for name, f in TRAGEN.items():
        z = []
        for s in range(7):
            w = wetten([x for x in Z if x["m"]["saison"] == s], name, f)
            z.append(f"{100 * kennz(w)[5]:+.1f} % ({len(w)})" if len(w) >= 40 else f"– ({len(w)})")
        P(f"- {name}: " + " · ".join(z))


if __name__ == "__main__":
    main()
