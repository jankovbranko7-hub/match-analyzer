#!/usr/bin/env python3
"""Quermarkt-Test, Teil 2: bester Preis vieler Anbieter gegen die scharfe Linie (Forschung, 30.11.2026 – Probe).

Auftrag des Nutzers: „den Weg finden, den nicht alle gehen“. Idee: Als Wahrheit gilt nicht eine Team-Statistik, sondern der
schärfste Preis am Markt (Pinnacle, ersatzweise die Mitte aller Anbieter). Gespielt würde nur, wo irgendein anderer Anbieter
**mehr zahlt als der faire Preis** – in den Hauptmärkten direkt, in den Nebenmärkten über das Torbild aus `c_quer.py`
(Beide treffen, Über/Unter 1,5 und 3,5, zu null) und in der Doppelten Chance über die Summe der scharfen Sieg-Wahrscheinlichkeiten.

Daten: FootyStats `match` (Feld `odds_comparison`, 16 bis 30 Anbieter je Spiel, auch für alte Spiele) – ein Abruf je Spiel.
  sammeln: Zufallsprobe (fester Startwert) aus zwölf Ligen, Spielzeiten 2024/25 bis 2026/27, in einen eigenen Cache-Ordner.
  auswerten: Ertrag je Einsatz zum besten Preis, wenn Preis × faire Wahrscheinlichkeit ≥ 1,00 / 1,02 / 1,05 – erste und zweite
             Hälfte der Probe (nach Datum) getrennt.
Die Eichung des Torbilds (Ergebnis aus logit(Torbild)) stammt nur aus den Spielzeiten 2020/21–2023/24 des großen Caches
(`e_daten.py`, Branch `system-e`) – die Probe selbst ist davon getrennt.

**Grenzen (wichtig):** (a) FootyStats nennt den Zeitpunkt der Quoten nicht; ob alle Anbieter zur selben Zeit so standen, ist
offen. (b) Ausreißer-Preise sind oft Fehler oder veraltet und am Schalter nicht zu bekommen – darum jede Zeile auch mit Deckel
(bester Preis höchstens 8 % über der Mitte der Anbieter). (c) Anbieter begrenzen Kunden, die dauerhaft beste Preise nehmen;
deutsche Wettsteuer 5,3 %. (d) Eine Probe von gut tausend Spielen kann 2–3 % Vorteil nicht nachweisen – sie zeigt nur, ob sich
eine große Sammlung lohnt.

Aufruf:  python3 -I werkzeuge/c_quer_preis.py sammeln --cache <e-Cache> --ziel <Ordner> --zahl 1300
         python3 -I werkzeuge/c_quer_preis.py auswerten --cache <e-Cache> --ziel <Ordner>
Ändert keine Regel und kein System. Im Sports-Mole-Check bleiben Quoten für die Tippwahl ausgeschlossen.
"""
import argparse
import collections
import concurrent.futures
import glob
import json
import math
import os
import random
import statistics
import subprocess
import sys

import numpy as np

S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, S)
import b_torsaetze as bt  # noqa: E402
import c_quer as cq  # noqa: E402

P = print
LIGEN = {"England Premier League", "Germany Bundesliga", "Spain La Liga", "Italy Serie A", "France Ligue 1", "Germany 2. Bundesliga",
         "England Championship", "Netherlands Eredivisie", "Portugal Liga NOS", "Turkey Süper Lig", "Belgium Pro League",
         "Scotland Premiership"}
SCHARF = {"Pinnacle"}
NICHT_WEICH = {"Pinnacle", "Betfair"}          # Betfair: Börse (Kommission) – nicht als „bester Preis“
GRUPPE = {"FT Result": "FT", "Goals Over/Under": "OU", "Over/Under": "OU", "Both Teams To Score": "BT", "Double Chance": "DC",
          "Clean Sheet - Home": "CSH", "Clean Sheet - Away": "CSA"}
WAHL = {"Home": "1", "Draw": "X", "Away": "2", "Home/Draw": "1X", "Home/Away": "12", "Draw/Away": "X2"}
DECKEL = 1.08


def sammeln(arg):
    os.makedirs(arg.ziel, exist_ok=True)
    sp = [m for m in bt.alle(arg.cache) if m["liga"] in LIGEN and m["saison"] >= 4]
    random.Random(1).shuffle(sp)
    sp = sp[:arg.zahl]

    def hole(m):
        f = os.path.join(arg.ziel, f"q_{m['id']}.json")
        if os.path.exists(f):
            return True
        out = subprocess.run([S + "/fs.sh", "match", f"match_id={m['id']}"], capture_output=True, text=True).stdout
        if "__HTTP 200" not in out:
            return False
        d = json.loads(out[:out.rfind("__HTTP")]).get("data") or {}
        json.dump(dict(id=m["id"], liga=m["liga"], saison=m["saison"], date_unix=m["date_unix"], gh=m["homeGoalCount"],
                       ga=m["awayGoalCount"], oc=d.get("odds_comparison") or {}), open(f + ".neu", "w"))
        os.replace(f + ".neu", f)
        return True
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        erg = list(ex.map(hole, sp))
    P(f"{sum(erg)} von {len(erg)} Spielen im Cache")


def lies(ziel):
    out = []
    for f in sorted(glob.glob(os.path.join(ziel, "q_*.json"))):
        d = json.load(open(f))
        q = collections.defaultdict(dict)        # (Gruppe, Wahl) → {Anbieter: Quote}
        for g, v in (d["oc"] or {}).items():
            if g not in GRUPPE or not isinstance(v, dict):
                continue
            for w, b in v.items():
                if not isinstance(b, dict):
                    continue
                for name, x in b.items():
                    try:
                        x = float(x)
                    except (TypeError, ValueError):
                        continue
                    if x > 1:
                        q[(GRUPPE[g], WAHL.get(w, w))]["Pinnacle" if name == "Pncl" else name] = x
        d["q"] = q
        out.append(d)
    out.sort(key=lambda d: (d["date_unix"], d["id"]))
    return out


def fair(q, seiten, anbieter=None):
    """Faire Wahrscheinlichkeiten einer vollständigen Gruppe: von einem Anbieter oder als Mitte aller (mindestens 5)."""
    if anbieter:
        x = [q.get(s, {}).get(anbieter) for s in seiten]
        if any(v is None for v in x):
            return None
        p = cq.potenz(np.array([x]))[0]
        return None if np.isnan(p[0]) else p
    gem = set.intersection(*[set(q.get(s, {})) for s in seiten]) if all(s in q for s in seiten) else set()
    if len(gem) < 5:
        return None
    pp = cq.potenz(np.array([[q[s][a] for s in seiten] for a in sorted(gem)]))
    pp = pp[~np.isnan(pp[:, 0])]
    if len(pp) < 5:
        return None
    p = np.median(pp, axis=0)
    return p / p.sum()


def bester(q, seite):
    """(bester weicher Preis, Anbieter, Mitte der weichen Preise, Zahl) oder None."""
    w = {a: x for a, x in q.get(seite, {}).items() if a not in NICHT_WEICH}
    if len(w) < 3:
        return None
    a = max(w, key=w.get)
    return w[a], a, statistics.median(w.values()), len(w)


def eichung(cache):
    """Ergebnis ~ a + b·logit(Torbild) je Nebenmarkt, nur Spielzeiten 2020/21–2023/24 des großen Caches."""
    sp = [m for m in bt.alle(cache) if m["saison"] <= 3]
    f = lambda k: np.array([float(m.get(k) or 0) for m in sp])  # noqa: E731
    p1, po = cq.potenz(np.column_stack([f("odds_ft_1"), f("odds_ft_x"), f("odds_ft_2")])), cq.potenz(np.column_stack([f("odds_ft_over25"), f("odds_ft_under25")]))
    ok = np.isfinite(p1[:, 0]) & np.isfinite(po[:, 0])
    gh, ga = f("homeGoalCount")[ok], f("awayGoalCount")[ok]
    mu, de = cq.torbild(p1[ok], po[ok, 0])
    out = {}
    for name, mod, y in zeilen_mod(mu, de, gh, ga):
        b, _ = cq.fit(np.column_stack([np.ones(len(y)), cq.logit(mod)]), y)
        out[name] = b
    return out, int(ok.sum())


def zeilen_mod(mu, de, gh, ga):
    lh, la = (mu + de) / 2, (mu - de) / 2
    return (("BT", (1 - np.exp(-lh)) * (1 - np.exp(-la)), ((gh > 0) & (ga > 0)).astype(float)),
            ("O15", 1 - np.exp(-mu) * (1 + mu), (gh + ga > 1.5).astype(float)),
            ("O35", 1 - np.exp(-mu) * (1 + mu + mu * mu / 2 + mu ** 3 / 6), (gh + ga > 3.5).astype(float)),
            ("CSH", np.exp(-la), (ga == 0).astype(float)),
            ("CSA", np.exp(-lh), (gh == 0).astype(float)))


def kurz(w, mind=30):
    """w: Liste (Treffer, faire Wahrscheinlichkeit, Quote)"""
    n = len(w)
    if n < mind:
        return f"– ({n})"
    r = [q * y - 1 for y, p, q in w]
    mr = sum(r) / n
    sd = math.sqrt(sum((x - mr) ** 2 for x in r) / n) / math.sqrt(n)
    return (f"{100 * mr:+.1f} % (±{200 * sd:.1f}; {n}) · Treffer {100 * sum(y for y, p, q in w) / n:.1f} % · fair "
            f"{100 * sum(p for y, p, q in w) / n:.1f} %")


def auswerten(arg):
    D = lies(arg.ziel)
    eich, n_eich = eichung(arg.cache)
    halb = D[len(D) // 2]["date_unix"]
    P("## Bester Preis vieler Anbieter gegen die scharfe Linie (Probe)")
    P(f"- Spiele in der Probe: {len(D)} · erste Hälfte bis {__import__('time').strftime('%d.%m.%Y', __import__('time').gmtime(halb))}, zweite danach"
      f" · Eichung des Torbilds aus {n_eich} Spielen (2020/21–2023/24)")
    wetten = collections.defaultdict(list)      # (Markt, Bezug, Schwelle, Deckel) → [(Hälfte, Treffer, fair, Quote)]
    blind = collections.defaultdict(list)       # (Markt, 'best'/'mitte') → …
    wer = collections.Counter()
    n_pin = collections.Counter()
    for d in D:
        q, gh, ga, h = d["q"], d["gh"], d["ga"], int(d["date_unix"] >= halb)
        bezug = {}
        for name, anb in (("Pinnacle", "Pinnacle"), ("Mitte", None)):
            p1 = fair(q, [("FT", "1"), ("FT", "X"), ("FT", "2")], anb)
            po = fair(q, [("OU", "Over 2.5"), ("OU", "Under 2.5")], anb)
            if name == "Pinnacle" and p1 is not None and po is None:        # Pinnacle nur im Sieg-Markt: Über/Unter aus der Mitte
                po = fair(q, [("OU", "Over 2.5"), ("OU", "Under 2.5")], None)
            if p1 is None:
                continue
            n_pin[name] += 1
            fp = {("FT", "1"): (p1[0], gh > ga), ("FT", "X"): (p1[1], gh == ga), ("FT", "2"): (p1[2], gh < ga),
                  ("DC", "1X"): (p1[0] + p1[1], gh >= ga), ("DC", "12"): (p1[0] + p1[2], gh != ga), ("DC", "X2"): (p1[1] + p1[2], gh <= ga)}
            if po is not None:
                fp[("OU", "Over 2.5")], fp[("OU", "Under 2.5")] = (po[0], gh + ga > 2.5), (po[1], gh + ga < 2.5)
                mu, de = cq.torbild(np.array([p1]), np.array([po[0]]))
                for kurzname, mod, _ in zeilen_mod(mu, de, np.array([gh]), np.array([ga])):
                    a, b = eich[kurzname]
                    pj = float(1 / (1 + math.exp(-(a + b * cq.logit(mod)[0]))))
                    ja, nein, y = {"BT": (("BT", "Yes"), ("BT", "No"), gh > 0 and ga > 0),
                                   "O15": (("OU", "Over 1.5"), ("OU", "Under 1.5"), gh + ga > 1.5),
                                   "O35": (("OU", "Over 3.5"), ("OU", "Under 3.5"), gh + ga > 3.5),
                                   "CSH": (("CSH", "Yes"), ("CSH", "No"), ga == 0),
                                   "CSA": (("CSA", "Yes"), ("CSA", "No"), gh == 0)}[kurzname]
                    fp[ja], fp[nein] = (pj, y), (1 - pj, not y)
            bezug[name] = fp
        for name, fp in bezug.items():
            for seite, (p, y) in fp.items():
                b = bester(q, seite)
                if not b:
                    continue
                qb, anb, mitte, _ = b
                markt = {"FT": "Sieg/Remis/Sieg", "DC": "Doppelte Chance", "BT": "Beide treffen", "CSH": "Zu null", "CSA": "Zu null"}.get(
                    seite[0], "Über/Unter 2,5" if "2.5" in seite[1] else "Über/Unter 1,5 und 3,5")
                if name == "Mitte":
                    blind[(markt, "best")].append((h, int(y), p, qb))
                    blind[(markt, "mitte")].append((h, int(y), p, mitte))
                for s in (0.0, 0.02, 0.05):
                    if qb * p >= 1 + s:
                        wetten[(markt, name, s, False)].append((h, int(y), p, qb))
                        if name == "Pinnacle" and s == 0.02:
                            wer[anb] += 1
                        if qb <= DECKEL * mitte:
                            wetten[(markt, name, s, True)].append((h, int(y), p, qb))
    P(f"- Spiele mit scharfer Sieg-Linie von Pinnacle: {n_pin['Pinnacle']} · mit Mitte aus mindestens 5 Anbietern: {n_pin['Mitte']}")
    maerkte = ("Sieg/Remis/Sieg", "Doppelte Chance", "Über/Unter 2,5", "Über/Unter 1,5 und 3,5", "Beide treffen", "Zu null")
    P("\n### 1 · Blind: jede Seite zum besten Preis und zur Mitte der Anbieter")
    for m in maerkte:
        P(f"- {m}: bester Preis {kurz([x[1:] for x in blind[(m, 'best')]])} · Mitte {kurz([x[1:] for x in blind[(m, 'mitte')]])}")
    for name in ("Pinnacle", "Mitte"):
        P(f"\n### 2 · Nur spielen, wenn der beste Preis über dem fairen Preis liegt – Bezug: {name}")
        for m in maerkte:
            P(f"- **{m}**")
            for s in (0.0, 0.02, 0.05):
                for deckel in (False, True):
                    w = wetten[(m, name, s, deckel)]
                    P(f"  - Vorteil ≥ {100 * s:.0f} %{' · mit Deckel' if deckel else ''}: 1. Hälfte {kurz([x[1:] for x in w if x[0] == 0])} | "
                      f"2. Hälfte {kurz([x[1:] for x in w if x[0] == 1])} → zusammen {kurz([x[1:] for x in w])}")
    P("\n### 3 · Wer den besten Preis hatte (Bezug Pinnacle, Vorteil ≥ 2 %)")
    ges = sum(wer.values()) or 1
    P("- " + " · ".join(f"{a} {100 * n / ges:.0f} %" for a, n in wer.most_common(10)))
    for erlaubt, titel in ((None, "alle Anbieter außer Pinnacle und Betfair"), (HIESIG, "nur " + ", ".join(sorted(HIESIG)))):
        zusatz(D, eich, halb, erlaubt, titel)


HIESIG = {"bet365", "bwin", "Tipico", "Interwetten", "Betway", "Cashpoint", "888Sport", "Betsson", "Unibet"}


def zusatz(D, eich, halb, erlaubt, titel):
    """Nebenmärkte über das Torbild (Bezug Pinnacle; Über/Unter 2,5 ersatzweise Mitte), Vorteil ≥ 0 %, mit Deckel – je Seite."""
    W, wer = collections.defaultdict(list), collections.Counter()
    for d in D:
        q, gh, ga, h = d["q"], d["gh"], d["ga"], int(d["date_unix"] >= halb)
        p1 = fair(q, [("FT", "1"), ("FT", "X"), ("FT", "2")], "Pinnacle")
        po = fair(q, [("OU", "Over 2.5"), ("OU", "Under 2.5")], "Pinnacle")
        pin = po is not None
        if po is None:
            po = fair(q, [("OU", "Over 2.5"), ("OU", "Under 2.5")], None)
        if p1 is None or po is None:
            continue
        mu, de = cq.torbild(np.array([p1]), np.array([po[0]]))
        for k, mod, _ in zeilen_mod(mu, de, np.array([gh]), np.array([ga])):
            if k not in ("BT", "O15", "O35"):
                continue
            a, b = eich[k]
            pj = float(1 / (1 + math.exp(-(a + b * cq.logit(mod)[0]))))
            ja, nein, y = {"BT": (("BT", "Yes"), ("BT", "No"), gh > 0 and ga > 0), "O15": (("OU", "Over 1.5"), ("OU", "Under 1.5"), gh + ga > 1.5),
                           "O35": (("OU", "Over 3.5"), ("OU", "Under 3.5"), gh + ga > 3.5)}[k]
            for seite, p, yy in ((ja, pj, y), (nein, 1 - pj, not y)):
                alle_w = {x: v for x, v in q.get(seite, {}).items() if x not in NICHT_WEICH}
                w = {x: v for x, v in alle_w.items() if erlaubt is None or x in erlaubt}
                if len(w) < (3 if erlaubt is None else 2):
                    continue
                anb = max(w, key=w.get)
                if w[anb] * p >= 1.0 and w[anb] <= DECKEL * statistics.median(alle_w.values()):
                    name = {"BT Yes": "Beide treffen – Ja", "BT No": "Beide treffen – Nein", "OU Over 1.5": "Über 1,5", "OU Under 1.5": "Unter 1,5",
                            "OU Over 3.5": "Über 3,5", "OU Under 3.5": "Unter 3,5"}[seite[0] + " " + seite[1]]
                    for key in (name, "alle sechs Seiten", "Über/Unter 2,5 von Pinnacle" if pin else "Über/Unter 2,5 aus der Mitte"):
                        W[key].append((h, int(yy), p, w[anb]))
                    wer[anb] += 1
    P(f"\n### 4 · Nebenmärkte über das Torbild, Vorteil ≥ 0 %, mit Deckel – {titel}")
    for key in ("alle sechs Seiten", "Unter 3,5", "Beide treffen – Nein", "Beide treffen – Ja", "Unter 1,5", "Über 3,5", "Über 1,5",
                "Über/Unter 2,5 von Pinnacle", "Über/Unter 2,5 aus der Mitte"):
        w = W[key]
        mq = f" · mittlere Quote {statistics.mean(x[3] for x in w):.2f}" if w else ""
        P(f"- {key}: 1. Hälfte {kurz([x[1:] for x in w if x[0] == 0])} | 2. Hälfte {kurz([x[1:] for x in w if x[0] == 1])} → zusammen {kurz([x[1:] for x in w])}{mq}")
    ges = sum(wer.values()) or 1
    P("- bester Preis bei: " + " · ".join(f"{a} {100 * n / ges:.0f} %" for a, n in wer.most_common(8)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("was", choices=("sammeln", "auswerten"))
    ap.add_argument("--cache", required=True)
    ap.add_argument("--ziel", required=True)
    ap.add_argument("--zahl", type=int, default=1300)
    arg = ap.parse_args()
    (sammeln if arg.was == "sammeln" else auswerten)(arg)


if __name__ == "__main__":
    main()
