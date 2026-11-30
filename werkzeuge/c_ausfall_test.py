#!/usr/bin/env python3
"""System C, Forschung – Test „Gewicht der Ausfälle“ (29.11.2026, Wunsch des Nutzers).
Frage: Sind Teams, deren heutige Startelf viel von der bisherigen Stamm-Spielzeit (und den bisherigen Toren) fehlt, vom Markt
falsch bepreist? Daten: Aufstellungen aus `b_aufstellung.py laden` (FootyStats `match`), Quoten aus FootyStats; wenn
`--oa <Ordner>` angegeben ist, zusätzlich Pinnacle-Eröffnung und -Schluss aus dem Bester-Preis-Test.
Festgelegt vor dem Blick auf die Ergebnisse: ab dem 7. Ligaspiel des Teams; „fehlendes Gewicht“ = 1 − (bisherige Saison-Minuten
der heutigen Startelf / bisherige Minuten der elf meistgespielten Spieler); „fehlende Tore“ = Anteil der bisherigen Team-Tore
von Spielern, die heute nicht in der Startelf stehen. Klassen-Grenzen (Fünftel) nur aus Zeitraum A (2023/24–2024/25);
B = 2025/26–2026/27 zum Nachprüfen. Beobachtbar ist nur die Startelf – Verletzung, Sperre und Schonung sind nicht trennbar.
Aufruf: python3 -I werkzeuge/c_ausfall_test.py --cache <Ordner> [--oa <Ordner>]"""
import sys, os, json, math, re, collections, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c_modell as cm
import datenblatt as db
def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
C, OA = arg("--cache"), arg("--oa")
if not C: sys.exit(__doc__)
LIGEN = ("Bundesliga", "Premier League", "La Liga", "Serie A")
OA_LIGA = {"Bundesliga": "Germany Bundesliga", "Premier League": "England Premier League", "La Liga": "Spain La Liga", "Serie A": "Italy Serie A"}
G3 = ("Heimsieg", "Remis", "Auswärtssieg")
def minute(s):
    m = re.match(r"\s*(\d+)", str(s or ""))
    return min(int(m.group(1)), 90) if m else None
# ---------- OddAlerts-Quoten (optional): Pinnacle Eröffnung/Schluss je Spiel ----------
oa = collections.defaultdict(list)
if OA and os.path.exists(os.path.join(OA, "quoten.jsonl")):
    fx = {f["id"]: f for f in json.load(open(os.path.join(OA, "fixtures.json")))}
    for z in open(os.path.join(OA, "quoten.jsonl")):
        d = json.loads(z); f = fx.get(d["id"])
        if not f: continue
        pin = {o: (op, cl) for mk, o, b, op, cl in d["q"] if mk == "ft_result" and b == "Pinnacle"}
        try:
            op = {n: float(pin[k][0]) for n, k in zip(G3, ("home", "draw", "away"))}
            cl = {n: float(pin[k][1]) for n, k in zip(G3, ("home", "draw", "away"))}
        except Exception: continue
        oa[(f["liga"], datetime.datetime.fromtimestamp(f["unix"], datetime.timezone.utc).date().toordinal() if f.get("unix") else 0)].append((f["h"], f["a"], op, cl))
def oa_suche(liga, m):
    tag = datetime.datetime.fromtimestamp(m["zeit"], datetime.timezone.utc).date().toordinal()
    best = None
    for t in (tag, tag - 1, tag + 1):
        for h, a, op, cl in oa.get((OA_LIGA[liga], t), []):
            x, y = db.name_wert(h, m["hn"]), db.name_wert(a, m["an"])
            w = x[0] + x[1] + y[0] + y[1]
            if (x[0] + x[1]) >= 1 and (y[0] + y[1]) >= 1 and (best is None or w > best[0]): best = (w, op, cl)
    return best
# ---------- Zeilen bauen ----------
zeilen = []; ohne_aufst = 0; oa_treffer = 0
for liga in LIGEN:
    for s_idx in (2, 3, 4, 5):
        sid = cm.LIGEN[liga][s_idx]
        f = os.path.join(C, f"aufst_{sid}.json")
        if not os.path.exists(f): continue
        auf = json.load(open(f))
        mins = collections.defaultdict(lambda: collections.Counter()); tore = collections.defaultdict(lambda: collections.Counter()); n_sp = collections.Counter()
        for m in sorted([x for x in cm.lade(sid, C) if x["fertig"]], key=lambda x: x["zeit"]):
            a = auf.get(str(m["id"]))
            if not a or len(a["start"]["team_a"]) != 11 or len(a["start"]["team_b"]) != 11:
                ohne_aufst += 1; continue
            p = cm.ohne_marge(m["q"], G3)
            info = {}
            for seite, tid in (("team_a", m["h"]), ("team_b", m["a"])):
                start = a["start"][seite]
                if n_sp[tid] >= 6:
                    top11 = sum(v for _, v in mins[tid].most_common(11))
                    heute = sum(mins[tid][pid] for pid in start)
                    gt = sum(tore[tid].values())
                    info[seite] = dict(fehlt=1 - heute / top11 if top11 else None,
                                       tore_fehlen=(sum(v for pid, v in tore[tid].items() if pid not in start) / gt) if gt >= 6 else None)
            if p and "team_a" in info and "team_b" in info and info["team_a"]["fehlt"] is not None and info["team_b"]["fehlt"] is not None:
                o = oa_suche(liga, m) if oa else None
                if o: oa_treffer += 1
                zeilen.append(dict(per="A" if s_idx <= 3 else "B", m=m, p=p, H=info["team_a"], A=info["team_b"],
                                   po=(cm.ohne_marge(o[1], G3) if o else None), pc=(cm.ohne_marge(o[2], G3) if o else None),
                                   qo=(o[1] if o else None), qc=(o[2] if o else None)))
            # nach dem Spiel fortschreiben
            for seite, tid in (("team_a", m["h"]), ("team_b", m["a"])):
                raus = {}
                for ein, aus, t in a["ein"][seite]:
                    mi = minute(t)
                    if aus not in (None, -1) and mi is not None: raus[aus] = mi; mins[tid][ein] += 90 - mi
                for pid in a["start"][seite]: mins[tid][pid] += raus.get(pid, 90)
                for pid, t, extra in a["tore"][seite]:
                    if pid: tore[tid][pid] += 1
                n_sp[tid] += 1
print(f"Spiele mit Aufstellung und Quote (ab 7. Saisonspiel beider Teams): {len(zeilen)} · A {sum(z['per']=='A' for z in zeilen)} · B {sum(z['per']=='B' for z in zeilen)}"
      f" · ohne vollständige Aufstellung übersprungen: {ohne_aufst} · mit Pinnacle-Quoten: {oa_treffer}")
def kennz(w):   # w: [(gewonnen, markt_p, quote)]
    n = len(w)
    if n < 40: return f"zu wenige ({n})"
    hit = sum(x[0] for x in w) / n; mp = sum(x[1] for x in w) / n
    se = math.sqrt(sum(x[1] * (1 - x[1]) for x in w)) / n
    r = [(x[2] - 1) if x[0] else -1 for x in w]; mr = sum(r) / n; sd = math.sqrt(sum((y - mr) ** 2 for y in r) / n)
    return f"{n} · Treffer {100*hit:.1f} % · Markt {100*mp:.1f} % · Lücke {100*(hit-mp):+.1f} (±{200*se:.1f}){' *' if abs(hit-mp) > 2*se else ''} · Ertrag {100*mr:+.1f} % (±{200*sd/math.sqrt(n):.1f})"
def team_wetten(z, seite, preis="fs"):
    """(gewonnen, markt_p, quote) für 'Team gewinnt' und 'Gegner gewinnt'."""
    m = z["m"]; hw, aw = m["gh"] > m["ga"], m["ga"] > m["gh"]
    if preis == "fs": p, q = z["p"], m["q"]
    elif preis == "open": p, q = z["po"], z["qo"]
    else: p, q = z["pc"], z["qc"]
    if not p: return None
    if seite == "H": return (hw, p["Heimsieg"], q["Heimsieg"]), (aw, p["Auswärtssieg"], q["Auswärtssieg"])
    return (aw, p["Auswärtssieg"], q["Auswärtssieg"]), (hw, p["Heimsieg"], q["Heimsieg"])
def klassen(feld, titel):
    werte = sorted(z[s][feld] for z in zeilen if z["per"] == "A" for s in "HA" if z[s][feld] is not None)
    if len(werte) < 200: print(titel, "– zu wenige Daten"); return
    g = [werte[int(q * len(werte))] for q in (0.2, 0.4, 0.6, 0.8)]
    print(f"\n===== {titel} · Fünftel-Grenzen aus A: {', '.join(f'{x:.2f}' for x in g)} =====")
    namen = ["1 (fast alles da)", "2", "3", "4", "5 (am meisten fehlt)"]
    for preis, lab in (("fs", "FootyStats-Quote"), ("open", "Pinnacle Eröffnung"), ("close", "Pinnacle Schluss")):
        if preis != "fs" and not oa: continue
        print(f"-- Preis: {lab}")
        for k in range(5):
            for per in "AB":
                tw, gw = [], []
                for z in zeilen:
                    if z["per"] != per: continue
                    for s in "HA":
                        v = z[s][feld]
                        if v is None: continue
                        kl = sum(v > x for x in g)
                        if kl != k: continue
                        w = team_wetten(z, s, preis)
                        if w: tw.append(w[0]); gw.append(w[1])
                print(f"   Klasse {namen[k]} · {per}: auf das Team {kennz(tw)} || auf den Gegner {kennz(gw)}")
klassen("fehlt", "Fehlendes Gewicht (Spielminuten) der heutigen Startelf")
klassen("tore_fehlen", "Anteil der bisherigen Team-Tore, der heute nicht in der Startelf steht")
# Unterschied zwischen beiden Teams
print("\n===== Unterschied: beim einen Team fehlt viel (oberstes Fünftel), beim anderen wenig (unterste zwei Fünftel) → auf das vollständigere Team =====")
werte = sorted(z[s]["fehlt"] for z in zeilen if z["per"] == "A" for s in "HA")
if len(werte) < 200: sys.exit("zu wenige Daten in Zeitraum A – erst alle Saisons laden")
g2, g4 = werte[int(0.4 * len(werte))], werte[int(0.8 * len(werte))]
for preis, lab in (("fs", "FootyStats-Quote"), ("open", "Pinnacle Eröffnung"), ("close", "Pinnacle Schluss")):
    if preis != "fs" and not oa: continue
    for per in "AB":
        w = []
        for z in zeilen:
            if z["per"] != per: continue
            a, b = z["H"]["fehlt"], z["A"]["fehlt"]
            s = "H" if (b > g4 and a <= g2) else "A" if (a > g4 and b <= g2) else None
            if s:
                x = team_wetten(z, s, preis)
                if x: w.append(x[0])
        print(f"   {lab} · {per}: {kennz(w)}")
print("\n(* = Lücke größer als 2 Standardfehler; ein Befund zählt nur, wenn er in A und B in dieselbe Richtung zeigt)")
