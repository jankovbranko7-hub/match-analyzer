#!/usr/bin/env python3
"""System C, Forschung – Bester-Preis-Test (29.11.2026, Wunsch des Nutzers): Was bringt der Quotenvergleich?
Daten aus `c_preis_sammeln.py`. Nicht Teil des Sports-Mole-Checks. Aufruf: python3 -I werkzeuge/c_preis_auswerten.py --cache <Ordner>
 OddAlerts odds/history (Eröffnung/Schluss je Anbieter).
Maßstab = Pinnacle-Schlussquote ohne Marge. A = Spiele bis 30.06.2025, B = danach (Nachprüfen)."""
import sys, json, math, os, collections, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c_modell as cm
def _cache():
    if "--cache" not in sys.argv: sys.exit("Aufruf: python3 -I werkzeuge/c_preis_auswerten.py --cache <Ordner>")
    p = sys.argv[sys.argv.index("--cache") + 1]; os.makedirs(p, exist_ok=True); return p.rstrip("/") + "/"
P = _cache()
fx = {f["id"]: f for f in json.load(open(P + "fixtures.json"))}
GRENZE = datetime.datetime(2025, 7, 1, tzinfo=datetime.timezone.utc).timestamp()
SOFT = ("Bet365", "WilliamHill", "1xBet", "Kambi Group", "Betano", "FanDuel")
MARKT = {"ft_result": ("home", "draw", "away"), "total_goals": ("over_25", "under_25"), "btts": ("yes", "no")}
def fl(x):
    try:
        v = float(x); return v if v > 1.0 else None
    except Exception: return None
def gewonnen(f, mk, o):
    hg, ag = f["hg"], f["ag"]
    return {"home": hg > ag, "draw": hg == ag, "away": ag > hg, "over_25": hg + ag > 2, "under_25": hg + ag < 3,
            "yes": hg > 0 and ag > 0, "no": hg == 0 or ag == 0}[o]
zeilen = []   # je Spiel/Markt/Ausgang
for z in open(P + "quoten.jsonl"):
    d = json.loads(z); f = fx.get(d["id"])
    if not f: continue
    per = "A" if (f["unix"] or 0) < GRENZE else "B"
    t = collections.defaultdict(dict)     # (markt, buch) -> {ausgang: (open, close)}
    for mk, o, b, op, cl in d["q"]:
        t[(mk, b)][o] = (fl(op), fl(cl))
    for mk, outs in MARKT.items():
        pin = t.get((mk, "Pinnacle"), {})
        if not all(o in pin and pin[o][1] for o in outs): continue
        p_close = cm.ohne_marge({o: pin[o][1] for o in outs}, outs)
        p_open = cm.ohne_marge({o: pin[o][0] for o in outs}, outs) if all(pin[o][0] for o in outs) else None
        for o in outs:
            sc = {b: t[(mk, b)][o][1] for b in SOFT if (mk, b) in t and o in t[(mk, b)] and t[(mk, b)][o][1]}
            so = {b: t[(mk, b)][o][0] for b in SOFT if (mk, b) in t and o in t[(mk, b)] and t[(mk, b)][o][0]}
            if not sc: continue
            bb = max(sc, key=sc.get)
            zeilen.append(dict(per=per, mk=mk, o=o, w=gewonnen(f, mk, o), p=p_close[o], pin=pin[o][1], po=(p_open[o] if p_open else None),
                               best=sc[bb], buch=bb, avg=sum(sc.values()) / len(sc), nb=len(sc),
                               best_open=(max(so.values()) if so else None), buch_open=(max(so, key=so.get) if so else None)))
def ertrag(w):   # w: [(gewonnen, quote)]
    n = len(w)
    if n < 30: return f"zu wenige ({n})"
    r = [(q - 1) if g else -1 for g, q in w]; m = sum(r) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in r) / n)
    return f"{100*m:+.1f} % (±{200*sd/math.sqrt(n):.1f}; {n} Wetten, Treffer {100*sum(g for g,_ in w)/n:.0f} %)"
print(f"Spiele mit Pinnacle-Schlussquote (Sieg-Markt): {sum(1 for z in zeilen if z['mk'] == 'ft_result') // 3}")
print(f"Zeilen (Spiel × Markt × Ausgang): {len(zeilen)} · A {sum(z['per']=='A' for z in zeilen)} · B {sum(z['per']=='B' for z in zeilen)}")
print("Anbieter je Zeile (weiche Anbieter):", sorted(collections.Counter(z["nb"] for z in zeilen).items()))
NAME = {"ft_result": "Sieg/Remis/Sieg", "total_goals": "Über/Unter 2,5", "btts": "Beide treffen"}
print("\n===== 1 · Blind wetten: Ertrag je nach Preis =====")
for mk in MARKT:
    for per in "AB":
        s = [z for z in zeilen if z["mk"] == mk and z["per"] == per]
        print(f"{NAME[mk]} · {per}: Pinnacle {ertrag([(z['w'], z['pin']) for z in s])} | Schnitt weiche Anbieter {ertrag([(z['w'], z['avg']) for z in s])} | bester weicher Preis {ertrag([(z['w'], z['best']) for z in s])} | bester Preis aller {ertrag([(z['w'], max(z['best'], z['pin'])) for z in s])}")
print("\n===== 2 · Nur wetten, wenn der beste weiche Schlusspreis über dem fairen Pinnacle-Schlusspreis liegt =====")
for mk in MARKT:
    for x in (0.0, 0.02, 0.05):
        for per in "AB":
            s = [z for z in zeilen if z["mk"] == mk and z["per"] == per and z["best"] * z["p"] >= 1 + x]
            alle = sum(1 for z in zeilen if z["mk"] == mk and z["per"] == per)
            print(f"{NAME[mk]} · Vorteil ≥ {100*x:.0f} % · {per}: {ertrag([(z['w'], z['best']) for z in s])} · Anteil {100*len(s)/max(alle,1):.1f} % der Ausgänge · erwartet {100*(sum(z['best']*z['p'] for z in s)/max(len(s),1)-1):+.1f} %")
print("\n===== 2b · dasselbe ohne Außenseiter (Quote höchstens 3,0) und ohne 1xBet =====")
for mk in MARKT:
    for x in (0.0, 0.02):
        for per in "AB":
            s = [z for z in zeilen if z["mk"] == mk and z["per"] == per and z["best"] * z["p"] >= 1 + x and z["best"] <= 3.0 and z["buch"] != "1xBet"]
            print(f"{NAME[mk]} · Vorteil ≥ {100*x:.0f} % · {per}: {ertrag([(z['w'], z['best']) for z in s])}")
print("\n===== 3 · Klare Favoriten (Pinnacle ≥ 75 %, Sieg-Markt) =====")
for per in "AB":
    s = [z for z in zeilen if z["mk"] == "ft_result" and z["o"] != "draw" and z["per"] == per and z["p"] >= 0.75]
    print(f"{per}: Pinnacle {ertrag([(z['w'], z['pin']) for z in s])} | Schnitt weich {ertrag([(z['w'], z['avg']) for z in s])} | bester weicher Preis {ertrag([(z['w'], z['best']) for z in s])}")
print("\n===== 4 · Zeitpunkt: zum Eröffnungspreis wetten, wenn er über dem fairen Pinnacle-ERÖFFNUNGSpreis liegt =====")
for mk in MARKT:
    for x in (0.0, 0.02, 0.05):
        for per in "AB":
            s = [z for z in zeilen if z["mk"] == mk and z["per"] == per and z["po"] and z["best_open"] and z["best_open"] * z["po"] >= 1 + x]
            clv = sum(z["best_open"] * z["p"] - 1 for z in s) / max(len(s), 1)
            print(f"{NAME[mk]} · Vorteil ≥ {100*x:.0f} % · {per}: {ertrag([(z['w'], z['best_open']) for z in s])} · Abstand zur fairen Schlussquote {100*clv:+.1f} %")
print("\n===== 5 · Wer hat den besten weichen Schlusspreis? =====")
print(collections.Counter(z["buch"] for z in zeilen).most_common())
print("bei Vorteil ≥ 2 %:", collections.Counter(z["buch"] for z in zeilen if z["best"] * z["p"] >= 1.02).most_common())
