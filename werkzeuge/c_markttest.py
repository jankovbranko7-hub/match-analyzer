#!/usr/bin/env python3
"""Markttest (29.11.2026, Wunsch des Nutzers): drei vermutete Schwächen des Marktes an alten Spielen prüfen.
1 Serien · 2 Heim/Auswärts · 3 Abschlussglück (Tore gegen xG). Festgelegt VOR dem Blick auf die Ergebnisse:
Zeitraum A = 2021/22–2024/25 (Einstellen: nur die Glück-Grenzen), Zeitraum B = 2025/26–2026/27 (Nachprüfen).
Kennzahlen je Wette „Team gewinnt“: Zahl, Treffer, Markt-Wahrscheinlichkeit (ohne Marge), Lücke = Treffer − Markt
(±2 Standardfehler), Ertrag je Einsatz zu den FootyStats-Quoten (±2 Standardfehler)."""
import sys, math, collections
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c_modell as cm
CACHE = sys.argv[sys.argv.index("--cache") + 1] if "--cache" in sys.argv else sys.exit("Aufruf: python3 -I werkzeuge/c_markttest.py --cache <Ordner>")
sp = [m for m in cm.alle_spiele(CACHE) if m["fertig"]]
G3 = ("Heimsieg", "Remis", "Auswärtssieg")

def zeile(name, w):
    """w: Liste (gewonnen, markt_p, quote)."""
    n = len(w)
    if n < 30: return f"  {name}: zu wenige ({n})"
    hit = sum(x[0] for x in w) / n; mp = sum(x[1] for x in w) / n
    se = math.sqrt(sum(x[1] * (1 - x[1]) for x in w)) / n
    r = [(x[2] - 1) if x[0] else -1 for x in w]; mr = sum(r) / n
    sd = math.sqrt(sum((y - mr) ** 2 for y in r) / n)
    stern = " *" if abs(hit - mp) > 2 * se else ""
    return (f"  {name}: {n} Wetten · Treffer {100*hit:.1f} % · Markt {100*mp:.1f} % · Lücke {100*(hit-mp):+.1f} (±{200*se:.1f}){stern} · "
            f"Ertrag {100*mr:+.1f} % (±{200*sd/math.sqrt(n):.1f})")

# ---------- Vorlauf je Team und Saison ----------
hist = collections.defaultdict(list)   # (liga, saison, team) -> [(gf, ga, xgf, xga)]
zeilen = []
for m in sp:
    p = cm.ohne_marge(m["q"], G3)
    kh, ka = (m["liga"], m["saison"], m["h"]), (m["liga"], m["saison"], m["a"])
    def stand(k):
        h = hist[k]
        def lauf(bed):
            c = 0
            for x in reversed(h):
                if bed(x): c += 1
                else: break
            return c
        l10 = h[-10:]
        mitx = [x for x in l10 if x[2] > 0 and x[3] > 0]
        glueck = (sum((x[0] - x[1]) - (x[2] - x[3]) for x in mitx) / len(mitx)) if len(mitx) >= 8 else None
        def xgd_lauf(k_):
            t = [x for x in h[-k_:] if x[2] > 0] if k_ else []
            return sum(x[2] - x[3] for x in t) / len(t) if t else None
        w, l = lauf(lambda x: x[0] > x[1]), lauf(lambda x: x[0] < x[1])
        return dict(n=len(h), sieg=w, nied=l, ungeschl=lauf(lambda x: x[0] >= x[1]), sieglos=lauf(lambda x: x[0] <= x[1]),
                    glueck=glueck, xgd_serie=xgd_lauf(w) if w else (xgd_lauf(l) if l else None))
    if p:
        zeilen.append(dict(m=m, p=p, H=stand(kh), A=stand(ka), per="A" if m["saison"] <= 3 else "B"))
    hist[kh].append((m["gh"], m["ga"], m["xh"], m["xa"])); hist[ka].append((m["ga"], m["gh"], m["xa"], m["xh"]))

def wette(z, seite):
    m = z["m"]
    if seite == "H": return (m["gh"] > m["ga"], z["p"]["Heimsieg"], m["q"]["Heimsieg"])
    if seite == "A": return (m["ga"] > m["gh"], z["p"]["Auswärtssieg"], m["q"]["Auswärtssieg"])
    return (m["gh"] == m["ga"], z["p"]["Remis"], m["q"]["Remis"])

def beide_perioden(titel, wahl):
    """wahl(z) -> Liste von Seiten ('H'/'A'/'X'), auf die gewettet wird."""
    print(f"\n{titel}")
    for per, lab in (("A", "A 2021/22–2024/25"), ("B", "B 2025/26–2026/27")):
        w = [wette(z, s) for z in zeilen if z["per"] == per for s in wahl(z)]
        print(zeile(lab, w))

print(f"Spiele mit 1X2-Quoten: {len(zeilen)} (A {sum(z['per']=='A' for z in zeilen)}, B {sum(z['per']=='B' for z in zeilen)})")
print("\n================ 2 · HEIM / REMIS / AUSWÄRTS (blind) ================")
beide_perioden("Blind Heimsieg", lambda z: ["H"])
beide_perioden("Blind Remis", lambda z: ["X"])
beide_perioden("Blind Auswärtssieg", lambda z: ["A"])
for lo, hi in ((1.0, 1.5), (1.5, 2.0), (2.0, 3.0), (3.0, 5.0), (5.0, 99)):
    beide_perioden(f"Heimsieg, Quote {lo}–{hi}", lambda z, lo=lo, hi=hi: ["H"] if lo <= z["m"]["q"]["Heimsieg"] < hi else [])
    beide_perioden(f"Auswärtssieg, Quote {lo}–{hi}", lambda z, lo=lo, hi=hi: ["A"] if lo <= z["m"]["q"]["Auswärtssieg"] < hi else [])

print("\n================ 1 · SERIEN (Liga, laufende Saison, vor dem Spiel) ================")
def serie(feld, k, gegner=False):
    def f(z):
        out = []
        if z["H"][feld] >= k: out.append("A" if gegner else "H")
        if z["A"][feld] >= k: out.append("H" if gegner else "A")
        return out
    return f
for feld, name in (("sieg", "Siegesserie"), ("nied", "Niederlagenserie"), ("ungeschl", "ungeschlagen"), ("sieglos", "sieglos")):
    for k in ((3, 5) if feld in ("sieg", "nied") else (6, 9)):
        beide_perioden(f"{name} ≥ {k}: auf das Serien-Team", serie(feld, k))
        beide_perioden(f"{name} ≥ {k}: auf den Gegner", serie(feld, k, True))
def serie_gegen_chancen(z):
    out = []
    for s, o in (("H", "A"), ("A", "H")):
        t = z[s]
        if t["sieg"] >= 3 and t["xgd_serie"] is not None and t["xgd_serie"] <= 0: out.append(o)      # gewinnt ohne Chancenplus → Gegner
        if t["nied"] >= 3 and t["xgd_serie"] is not None and t["xgd_serie"] >= 0: out.append(s)      # verliert trotz Chancen → Team
    return out
beide_perioden("Serie gegen Chancen (Siegesserie ≥3 ohne xG-Plus → Gegner; Niederlagenserie ≥3 ohne xG-Minus → Team)", serie_gegen_chancen)

print("\n================ 3 · ABSCHLUSSGLÜCK (letzte 10 Ligaspiele der Saison, mind. 8 mit xG) ================")
werte = sorted(t["glueck"] for z in zeilen if z["per"] == "A" for t in (z["H"], z["A"]) if t["glueck"] is not None)
q20, q80 = werte[int(0.2 * len(werte))], werte[int(0.8 * len(werte))]
print(f"Grenzen aus Zeitraum A: unteres Fünftel ≤ {q20:+.2f}, oberes Fünftel ≥ {q80:+.2f} (Tordifferenz minus xG-Differenz je Spiel)")
def glueck(seite_fn):
    def f(z):
        out = []
        for s, o in (("H", "A"), ("A", "H")):
            g = z[s]["glueck"]
            if g is None: continue
            out += seite_fn(g, s, o)
        return out
    return f
beide_perioden("Pech-Team (unteres Fünftel): auf das Team", glueck(lambda g, s, o: [s] if g <= q20 else []))
beide_perioden("Pech-Team: auf den Gegner", glueck(lambda g, s, o: [o] if g <= q20 else []))
beide_perioden("Glück-Team (oberes Fünftel): auf das Team", glueck(lambda g, s, o: [s] if g >= q80 else []))
beide_perioden("Glück-Team: auf den Gegner", glueck(lambda g, s, o: [o] if g >= q80 else []))
def pech_gegen_glueck(z):
    a, b = z["H"]["glueck"], z["A"]["glueck"]
    if a is None or b is None: return []
    if a <= q20 and b >= q80: return ["H"]
    if b <= q20 and a >= q80: return ["A"]
    return []
beide_perioden("Pech-Team gegen Glück-Team: auf das Pech-Team", pech_gegen_glueck)
print("\n(* = Lücke größer als 2 Standardfehler; ein Befund zählt nur, wenn er in A und B in dieselbe Richtung zeigt)")
