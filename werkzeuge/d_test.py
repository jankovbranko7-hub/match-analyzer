#!/usr/bin/env python3
"""System D – Prüfung der fünf FootyStats-Wettsysteme (PDFs des Nutzers vom 29.11.2026) an alten Spielen.

Geprüft werden die Regeln so, wie sie in den PDFs stehen:
  1 Über/Unter 2,5   – Mittel aus „Heimteam daheim über 2,5 %“ und „Gast auswärts über 2,5 %“ gegen 1/Quote
  2 Europa-League-Kater – nach EL/ECL-Spiel im nächsten Ligaspiel auf den Gegner (Sieg) setzen
  3 Tore 1. Halbzeit – Mittel aus „Heimteam daheim Tor in 1. HZ %“ und „Gast auswärts …“ gegen 1/Quote (Über 0,5 1. HZ)
  4 0:0 zur Pause    – 0:0 zur Halbzeit und „AVG Goals“ ≥ 2,50 → mindestens 2 Tore in der 2. Halbzeit
  5 Heim-xG-Vorteil  – xG-Differenz daheim > xG-Differenz des Gastes auswärts → Doppelte Chance 1X (mit Quoten-Bedingung)

Festgelegt VOR dem Blick auf die Ergebnisse:
  - Zeitraum A = Spielzeiten 2020/21–2024/25 (Kalenderjahr-Ligen 2020–2024), Zeitraum B = 2025/26–2026/27 (2025–2026).
    Ein Befund zählt nur, wenn er in A UND B in dieselbe Richtung zeigt.
  - Alle Zahlen eines Teams nur aus Ligaspielen derselben Saison VOR dem Spiel.
  - Mindestspiele (die PDFs nennen nur einen Start-Spieltag): Regel 1 und 3 je Team ≥ 5 Spiele am Spielort; Regel 5 je Team
    ≥ 10 Saisonspiele und ≥ 4 Spiele am Spielort mit xG; Regel 4 je Team ≥ 11 Saisonspiele (so im PDF).
  - „Nachbau“ = dieselbe Liga und derselbe Zeitraum wie im PDF, mit dem dort genannten Start.
  - Kater: Europapokal ab Gruppen-/Ligaphase (ab 1.9., 2020 ab 15.10.); nächstes Ligaspiel höchstens 5 Tage später; kein Tipp,
    wenn auch der Gegner in den 5 Tagen davor EL/ECL spielte.
  - Doppelte Chance: Das FootyStats-Feld ist seit 2025/26 in rund einem Drittel der Spiele falsch belegt (geprüft gegen den
    Preis aus Sieg- und Remis-Quote). Gerechnet wird darum überall mit dem selbst gebauten Preis 1/(1/Sieg + 1/Remis); echte
    Quoten lagen in den sauberen Spielzeiten im Mittel rund 1,5 % höher.
Kennzahlen: Treffer, „Markt“ = Wahrscheinlichkeit aus den Quoten ohne Marge (Potenz-Umrechnung wie System C),
Lücke = Treffer − Markt (±2 Standardfehler, * = größer), Ertrag je Einsatz zu den FootyStats-Quoten (±2 Standardfehler).

Aufruf:  python3 -I werkzeuge/d_test.py --cache <Ordner>
"""
import argparse
import bisect
import collections
import datetime
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d_daten as dd  # noqa: E402
import d_modell as dm  # noqa: E402
from d_modell import ohne_marge  # noqa: E402

TAG = 86400
P = print


def zeile(name, w, mind=30):
    """w: Liste (gewonnen 0/1, markt_p oder None, quote oder None[, rückzahlung])."""
    n = len(w)
    if n < mind:
        return f"  - {name}: zu wenige ({n})"
    hit = sum(x[0] for x in w) / n
    t = f"  - {name}: {n} Wetten · Treffer {100 * hit:.1f} %"
    mp = [x for x in w if x[1] is not None]
    if len(mp) == n:
        m = sum(x[1] for x in w) / n
        se = math.sqrt(sum(x[1] * (1 - x[1]) for x in w)) / n
        t += f" · Markt {100 * m:.1f} % · Lücke {100 * (hit - m):+.1f} (±{200 * se:.1f}){' *' if abs(hit - m) > 2 * se else ''}"
    if all(x[2] for x in w):
        r = [(x[2] - 1) if x[0] else -1.0 for x in w]
        mr = sum(r) / n
        sd = math.sqrt(sum((y - mr) ** 2 for y in r) / n)
        t += f" · mittlere Quote {sum(x[2] for x in w) / n:.2f} · Ertrag {100 * mr:+.1f} % (±{200 * sd / math.sqrt(n):.1f})"
    return t


def ertrag(w):
    return sum((x[2] - 1) if x[0] else -1.0 for x in w) / len(w) if w else float("nan")


def datum(z):
    return datetime.datetime.fromtimestamp(z, datetime.timezone.utc).strftime("%Y-%m-%d")


def unix(j, m, t):
    return datetime.datetime(j, m, t, tzinfo=datetime.timezone.utc).timestamp()


def merkmale(m, H, A):
    """Zahlen eines Spiels aus den Saisonspielen beider Teams VOR dem Spiel (H, A = bisherige Ligaspiele der Saison)."""
    hh, aa = [x for x in H if x["heim"]], [x for x in A if not x["heim"]]
    fertig = m["status"] == "complete"
    gh, ga = (m["homeGoalCount"], m["awayGoalCount"]) if fertig else (0, 0)
    hth, hta = ((m["ht_goals_team_a"] or 0), (m["ht_goals_team_b"] or 0)) if fertig else (0, 0)

    def anteil(l, f):
        return sum(1 for x in l if f(x)) / len(l) if l else None

    def mittel(l, f):
        return sum(f(x) for x in l) / len(l) if l else None

    hhx, aax = [x for x in hh if x["xf"] > 0 and x["xa"] > 0], [x for x in aa if x["xf"] > 0 and x["xa"] > 0]
    return dict(m=m, per="A" if m["saison"] <= 4 else "B", nH=len(H), nA=len(A), nhh=len(hh), naa=len(aa),
                o25=(anteil(hh, lambda x: x["gf"] + x["ga"] > 2), anteil(aa, lambda x: x["gf"] + x["ga"] > 2)),
                fh=(anteil(hh, lambda x: x["hf"] + x["ha"] > 0), anteil(aa, lambda x: x["hf"] + x["ha"] > 0)),
                avg=(mittel(hh, lambda x: x["gf"] + x["ga"]), mittel(aa, lambda x: x["gf"] + x["ga"])),
                xgd=(mittel(hhx, lambda x: x["xf"] - x["xa"]), mittel(aax, lambda x: x["xf"] - x["xa"])), nx=(len(hhx), len(aax)),
                torlos5=(len(H) >= 5 and all(x["gf"] == 0 for x in H[-5:])) or (len(A) >= 5 and all(x["gf"] == 0 for x in A[-5:])),
                gh=gh, ga=ga, hth=hth, hta=hta)


def nachtragen(m, H, A):
    """Hängt ein beendetes Spiel an die Saisonlisten beider Teams an."""
    gh, ga = m["homeGoalCount"], m["awayGoalCount"]
    hth, hta = m["ht_goals_team_a"] or 0, m["ht_goals_team_b"] or 0
    xh, xa = m.get("team_a_xg") or 0, m.get("team_b_xg") or 0
    H.append(dict(heim=True, gf=gh, ga=ga, hf=hth, ha=hta, xf=xh, xa=xa))
    A.append(dict(heim=False, gf=ga, ga=gh, hf=hta, ha=hth, xf=xa, xa=xh))


def vorbereiten(cache):
    sp = [m for m in dd.alle(cache) if m["status"] == "complete"]
    liga = [m for m in sp if m["art"] == "Liga"]
    runden = collections.Counter((m["liga"], m["saison"], m["roundID"]) for m in liga)
    hist = collections.defaultdict(list)
    zeilen = []
    for m in liga:
        if runden[(m["liga"], m["saison"], m["roundID"])] < 10:
            continue                                         # Play-offs/Relegation
        H, A = hist[(m["liga"], m["saison"], m["homeID"])], hist[(m["liga"], m["saison"], m["awayID"])]
        zeilen.append(merkmale(m, H, A))
        nachtragen(m, H, A)
    return sp, liga, zeilen


def beide(titel, zeilen, wette, filt=lambda z: True):
    """Gibt für A und B die Kennzahlen der Wetten aus; `wette(z)` liefert None oder ein Wett-Tupel."""
    P(f"- **{titel}**")
    for per, name in (("A", "A 2020/21–2024/25"), ("B", "B 2025/26–2026/27")):
        w = [x for x in (wette(z) for z in zeilen if z["per"] == per and filt(z)) if x]
        P(zeile(name, w))


# ---------------------------------------------------------------- Regel 1: Über/Unter 2,5
def r1(z, mind=5, kante=0.0, nur=None):
    m = z["m"]
    if z["nhh"] < mind or z["naa"] < mind:
        return None
    qo, qu = m.get("odds_ft_over25") or 0, m.get("odds_ft_under25") or 0
    if qo <= 1 or qu <= 1:
        return None
    k = (z["o25"][0] + z["o25"][1]) / 2
    pm = ohne_marge(qo, qu)
    tore = z["gh"] + z["ga"]
    if k - 1 / qo > kante and nur in (None, "über"):
        return (tore > 2, pm[0], qo, "über", k - 1 / qo)
    if (1 - k) - 1 / qu > kante and nur in (None, "unter"):
        return (tore < 3, pm[1], qu, "unter", (1 - k) - 1 / qu)
    return None


# ---------------------------------------------------------------- Regel 3: Tor in der 1. Halbzeit
def r3(z, mind=5, kante=0.0):
    m = z["m"]
    if z["nhh"] < mind or z["naa"] < mind:
        return None
    qo, qu = m.get("odds_1st_half_over05") or 0, m.get("odds_1st_half_under05") or 0
    if qo <= 1:
        return None
    k = (z["fh"][0] + z["fh"][1]) / 2
    pm = ohne_marge(qo, qu)
    if k - 1 / qo > kante:
        return (z["hth"] + z["hta"] > 0, pm[0] if pm else None, qo, "über", k - 1 / qo)
    return None


# ---------------------------------------------------------------- Regel 5: Heim-xG-Vorteil, Doppelte Chance 1X
def r5(z, zweig=None):
    m = z["m"]
    if z["nH"] < 10 or z["nA"] < 10 or z["nx"][0] < 4 or z["nx"][1] < 4:
        return None
    q1, qx, q2 = m.get("odds_ft_1") or 0, m.get("odds_ft_x") or 0, m.get("odds_ft_2") or 0
    if min(q1, qx, q2) <= 1:
        return None
    q1x, qx2 = 1 / (1 / q1 + 1 / qx), 1 / (1 / q2 + 1 / qx)
    d = z["xgd"][0] - z["xgd"][1]
    if d <= 0:
        return None
    pm = ohne_marge(m.get("odds_ft_1"), m.get("odds_ft_x"), m.get("odds_ft_2"))
    p = pm[0] + pm[1] if pm else None
    y = z["gh"] >= z["ga"]
    if q1x > qx2:                                   # 1X ist nicht der Favorit → immer
        return (y, p, q1x, "außenseiter", d) if zweig in (None, "außenseiter") else None
    if d > qx2 - q1x:                               # 1X Favorit → nur, wenn xG-Abstand > Quoten-Abstand
        return (y, p, q1x, "favorit", d) if zweig in (None, "favorit") else None
    return None


# ---------------------------------------------------------------- Weg A (Version 2.3): eine Wette je Spiel
RANGFOLGE = ((1, 3, "Regel 3"), (2, 5, "Regel 5, 1X ist Favorit"), (3, 1, "Regel 1"), (4, 5, "Regel 5, 1X ist Außenseiter"))


def wetten(z):
    """Alle Wetten eines Spiels nach den Regeln 1, 3 und 5: Liste (Rang nach Weg A, Regel, Wett-Tupel), nach Rang geordnet.
    Rangfolge = Ertrag je Einsatz in der Prüfung vom 29.11.2026 (die Regel mit dem kleinsten Minus zuerst)."""
    out = []
    for rang, x in ((1, r3(z)), (2, r5(z, "favorit")), (3, r1(z)), (4, r5(z, "außenseiter"))):
        if x:
            out.append((rang, RANGFOLGE[rang - 1][1], x))
    return out


# ---------------------------------------------------------------- Stufe „trifft oft“ (Version 2.4)
OFT_COMBINED, OFT_XG = 0.90, 1.0


def oft(z):
    """Stufe „trifft oft“: je Spiel höchstens eine Wette – Regel 3 mit Combined ≥ 90 %, sonst Regel 5 (1X Favorit) mit
    xG-Abstand ≥ 1,0. Rückgabe (Regel, Wett-Tupel) oder None. Im Rückblick trafen diese Wetten zu rund 78 % (Quote rund 1,23)."""
    x = r3(z)
    if x and (z["fh"][0] + z["fh"][1]) / 2 >= OFT_COMBINED - 1e-9:
        return 3, x
    x = r5(z, "favorit")
    if x and x[4] >= OFT_XG - 1e-9:
        return 5, x
    return None


def r4(z):
    """Vorab-Bedingung der Pausen-Regel: je Team ≥ 11 Saisonspiele, „AVG Goals“ ≥ 2,50, kein Team 5 Spiele ohne eigenes Tor.
    Rückgabe: AVG Goals oder None."""
    if z["nH"] < 11 or z["nA"] < 11 or not z["nhh"] or not z["naa"] or z["torlos5"]:
        return None
    avg = (z["avg"][0] + z["avg"][1]) / 2
    return avg if avg >= 2.5 else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--nur-auswahl", action="store_true", help="nur Abschnitt 10 (Weg A: eine Wette je Spiel)")
    ap.add_argument("--nur-sicher", action="store_true", help="nur Abschnitt 11 (erkennt ein Merkmal „sichere“ Wetten?)")
    arg = ap.parse_args()
    sp, liga, Z = vorbereiten(arg.cache)
    A, B = [z for z in Z if z["per"] == "A"], [z for z in Z if z["per"] == "B"]
    if arg.nur_auswahl:
        return auswahl_test(Z)
    if arg.nur_sicher:
        return sicher_test(Z)
    P("## Prüfung der fünf FootyStats-Systeme an alten Spielen")
    P(f"- abgeschlossene Spiele im Cache: {len(sp)} · davon Ligaspiele {len(liga)} · gewertet (ohne Play-off-Runden) {len(Z)} "
      f"(A {len(A)}, B {len(B)}) · Ligen {len(set(z['m']['liga'] for z in Z))}")

    # ============================================================ 1
    P("\n### 1 · Über/Unter 2,5 („Combined %“ gegen 1/Quote)")
    P("PDF: MLS 2021 ab Mai 221 Wetten, Treffer 76,0 %, Ertrag +50,5 % · MLS 2022 (Mai–22.8.) 193 Wetten, 78,8 %, +66,6 %.")
    P("- **Nachbau MLS** (gleiche Liga, gleicher Zeitraum; Mindestspiele am Spielort 1 – das PDF nennt keine)")
    for name, s, von, bis in (("MLS 2021 ab 1.5.", 1, unix(2021, 5, 1), unix(2021, 12, 31)),
                              ("MLS 2022 1.5.–22.8.", 2, unix(2022, 5, 1), unix(2022, 8, 23))):
        t = [z for z in Z if z["m"]["liga"] == "USA MLS" and z["m"]["saison"] == s and von <= z["m"]["date_unix"] < bis]
        P(f"  - Spiele im Zeitraum: {len(t)}")
        P(zeile(name + " – alle Wetten nach Regel", [x for x in (r1(z, 1) for z in t) if x]))
        P(zeile(name + " – nur Über", [x for x in (r1(z, 1, nur="über") for z in t) if x]))
        P(zeile(name + " – nur Unter", [x for x in (r1(z, 1, nur="unter") for z in t) if x]))
    beide("alle Ligen, Regel wie im PDF (≥ 5 Spiele am Spielort)", Z, r1)
    beide("nur Über-Wetten", Z, lambda z: r1(z, nur="über"))
    beide("nur Unter-Wetten", Z, lambda z: r1(z, nur="unter"))
    for lo, hi in ((0, .05), (.05, .10), (.10, .20), (.20, 9)):
        beide(f"„Vorteil“ laut Regel {int(lo * 100)}–{int(min(hi, 1) * 100)} Punkte", Z,
              lambda z, lo=lo, hi=hi: (lambda x: x if x and lo < x[4] <= hi else None)(r1(z)))
    beide("nur MLS (alle Spielzeiten)", Z, r1, lambda z: z["m"]["liga"] == "USA MLS")
    beide("zum Vergleich blind: Über 2,5 in jedem Spiel", Z, lambda z: (lambda m, pm: (z["gh"] + z["ga"] > 2, pm[0], m["odds_ft_over25"]) if pm else None)(z["m"], ohne_marge(z["m"].get("odds_ft_over25"), z["m"].get("odds_ft_under25"))))
    beide("zum Vergleich blind: Unter 2,5 in jedem Spiel", Z, lambda z: (lambda m, pm: (z["gh"] + z["ga"] < 3, pm[1], m["odds_ft_under25"]) if pm else None)(z["m"], ohne_marge(z["m"].get("odds_ft_over25"), z["m"].get("odds_ft_under25"))))
    ligen_test("Über/Unter-Regel", Z, r1)

    # ============================================================ 3
    P("\n### 3 · Tor in der 1. Halbzeit („Combined %“ gegen 1/Quote, Wette Über 0,5 Tore 1. Halbzeit)")
    P("PDF: Brasilien Série A 2021 ab Spieltag 8: 141 Wetten, Treffer 81,6 %, Ertrag +28,0 % · 2022 Spieltag 8–16: 43 Wetten, +25,3 %. "
      "(Série B ist nicht im Abo.)")
    P("- **Nachbau Brasilien Série A** (Spieltag laut FootyStats `game_week`)")
    for name, s, von, bis in (("Série A 2021 ab Spieltag 8", 1, 8, 99), ("Série A 2022 Spieltag 8–16", 2, 8, 16)):
        t = [z for z in Z if z["m"]["liga"] == "Brazil Serie A" and z["m"]["saison"] == s and von <= (z["m"].get("game_week") or 0) <= bis]
        P(f"  - Spiele im Zeitraum: {len(t)} · davon mit Tor in der 1. Halbzeit {100 * sum(z['hth'] + z['hta'] > 0 for z in t) / max(1, len(t)):.1f} %")
        P(zeile(name + " – Wetten nach Regel", [x for x in (r3(z, 2) for z in t) if x]))
    beide("alle Ligen, Regel wie im PDF (≥ 5 Spiele am Spielort)", Z, r3)
    for lo, hi in ((0, .05), (.05, .10), (.10, 9)):
        beide(f"„Vorteil“ laut Regel {int(lo * 100)}–{int(min(hi, 1) * 100)} Punkte", Z,
              lambda z, lo=lo, hi=hi: (lambda x: x if x and lo < x[4] <= hi else None)(r3(z)))
    beide("nur Brasilien Série A (alle Spielzeiten)", Z, r3, lambda z: z["m"]["liga"] == "Brazil Serie A")
    beide("zum Vergleich blind: Über 0,5 Tore 1. Halbzeit in jedem Spiel", Z, lambda z: (lambda m, pm: (z["hth"] + z["hta"] > 0, pm[0], m["odds_1st_half_over05"]) if pm else None)(z["m"], ohne_marge(z["m"].get("odds_1st_half_over05"), z["m"].get("odds_1st_half_under05"))))
    ligen_test("Halbzeit-Regel", Z, r3)

    # ============================================================ 5
    P("\n### 5 · Heim-xG-Vorteil (Doppelte Chance 1X)")
    P("PDF: fünf große Ligen 2021/22 ab Spieltag 11: 573 Wetten, Treffer 81,0 %, Ertrag +14,6 %.")
    top5 = ("England Premier League", "Spain La Liga", "Germany Bundesliga", "Italy Serie A", "France Ligue 1")
    t = [z for z in Z if z["m"]["liga"] in top5 and z["m"]["saison"] == 1]
    P("- **Nachbau fünf große Ligen 2021/22**")
    P(f"  - Spiele ab Spieltag 11: {sum(1 for z in t if z['nH'] >= 10 and z['nA'] >= 10)}")
    P(zeile("Wetten nach Regel", [x for x in (r5(z) for z in t) if x]))
    for l in top5:
        P(zeile(l, [x for x in (r5(z) for z in t if z["m"]["liga"] == l) if x], mind=10))
    beide("alle Ligen, Regel wie im PDF", Z, r5)
    beide("Zweig „1X ist Außenseiter“", Z, lambda z: r5(z, "außenseiter"))
    beide("Zweig „1X ist Favorit, xG-Abstand > Quoten-Abstand“", Z, lambda z: r5(z, "favorit"))
    beide("nur fünf große Ligen (alle Spielzeiten)", Z, r5, lambda z: z["m"]["liga"] in top5)

    def blind1x(z):
        m = z["m"]
        pm = ohne_marge(m.get("odds_ft_1"), m.get("odds_ft_x"), m.get("odds_ft_2"))
        return (z["gh"] >= z["ga"], pm[0] + pm[1], 1 / (1 / m["odds_ft_1"] + 1 / m["odds_ft_x"])) if pm and z["nH"] >= 10 and z["nA"] >= 10 else None
    beide("zum Vergleich blind: 1X in jedem Spiel ab Spieltag 11", Z, blind1x)
    beide("zum Vergleich: 1X, wenn das Heimteam KEINEN xG-Vorteil hat", Z,
          lambda z: blind1x(z) if z["nx"][0] >= 4 and z["nx"][1] >= 4 and z["xgd"][0] - z["xgd"][1] <= 0 else None)
    for lo, hi in ((0, .5), (.5, 1.0), (1.0, 1.5), (1.5, 9)):
        beide(f"1X blind, xG-Abstand {lo}–{hi if hi < 9 else '…'} (zeigt: weiß der xG-Abstand mehr als der Markt?)", Z,
              lambda z, lo=lo, hi=hi: blind1x(z) if z["nx"][0] >= 4 and z["nx"][1] >= 4 and lo < z["xgd"][0] - z["xgd"][1] <= hi else None)

    xr = []
    for z in Z:
        m = z["m"]
        pm = ohne_marge(m.get("odds_ft_1"), m.get("odds_ft_x"), m.get("odds_ft_2"))
        if pm and z["nH"] >= 10 and z["nA"] >= 10 and z["nx"][0] >= 4 and z["nx"][1] >= 4:
            xr.append((z["per"], z["xgd"][0] - z["xgd"][1], pm, (z["gh"] > z["ga"], z["gh"] == z["ga"], z["gh"] < z["ga"])))

    def xlv(teil, i, b):
        s = 0
        for _, d, pm, y in teil:
            p = 1 / (1 + math.exp(-(dm.logit(pm[i]) + b * d)))
            s -= math.log(p if y[i] else 1 - p)
        return s / len(teil)
    P("- **Weiß der xG-Abstand etwas, das der Markt nicht weiß?** (Zuschlag b · xG-Abstand auf die Markt-Wahrscheinlichkeit; "
      "bestes b auf A gesucht, auf B nachgeprüft; Log-Verlust, kleiner = besser)")
    xa, xb = [r for r in xr if r[0] == "A"], [r for r in xr if r[0] == "B"]
    for i, name in ((0, "Heimsieg"), (2, "Auswärtssieg")):
        b = min((xlv(xa, i, k / 100), k / 100) for k in range(-30, 31, 2))[1]
        bb = min((xlv(xb, i, k / 100), k / 100) for k in range(-30, 31, 2))[1]
        P(f"  - {name}: bestes b auf A {b:+.2f} · A: Markt allein {xlv(xa, i, 0):.5f}, mit Zuschlag {xlv(xa, i, b):.5f} · "
          f"B: Markt allein {xlv(xb, i, 0):.5f}, mit Zuschlag {xlv(xb, i, b):.5f} · bestes b auf B allein {bb:+.2f}")

    # ============================================================ 4
    P("\n### 4 · 0:0 zur Pause (Wette während des Spiels: mindestens 2 Tore in der 2. Halbzeit)")
    P("Das PDF nennt keine Ergebniszahlen. Quoten während des Spiels gibt es in den Daten nicht – gemessen wird, wie oft die Wette "
      "aufgeht und welche Quote dafür nötig wäre; als Anhalt dient die Vorab-Quote „2. Halbzeit über 1,5“.")
    for per, name in (("A", "A 2020/21–2024/25"), ("B", "B 2025/26–2026/27")):
        t = [z for z in Z if z["per"] == per and z["nH"] >= 11 and z["nA"] >= 11 and z["nhh"] >= 1 and z["naa"] >= 1]
        P(f"- **{name}** – Spiele ab 11 Saisonspielen je Team: {len(t)} · 0:0 zur Pause {100 * sum(z['hth'] + z['hta'] == 0 for z in t) / len(t):.1f} %")

        def block(titel, g):
            n = len(g)
            if n < 30:
                P(f"  - {titel}: zu wenige ({n})")
                return
            t2 = [z["gh"] + z["ga"] - z["hth"] - z["hta"] for z in g]
            p2, p1, p0 = sum(x >= 2 for x in t2) / n, sum(x == 1 for x in t2) / n, sum(x == 0 for x in t2) / n
            w = []
            for z in g:
                pm = ohne_marge(z["m"].get("odds_2nd_half_over15"), z["m"].get("odds_2nd_half_under15"))
                if pm:
                    w.append((z["gh"] + z["ga"] - z["hth"] - z["hta"] >= 2, pm[0], z["m"]["odds_2nd_half_over15"]))
            P(f"  - {titel}: {n} Spiele · 2+ Tore in 2. HZ {100 * p2:.1f} % · genau 1 Tor {100 * p1:.1f} % · kein Tor {100 * p0:.1f} % · "
              f"nötige Quote „über 1,5“ {1 / p2:.2f} · nötige Quote „asiatisch über 1“ {1 + p0 / p2:.2f}")
            P("  " + zeile("gegen die Vorab-Quote „2. HZ über 1,5“", w))
        nn = [z for z in t if z["hth"] + z["hta"] == 0]
        hoch = [z for z in nn if (z["avg"][0] + z["avg"][1]) / 2 >= 2.5]
        block("alle Spiele (egal welcher Pausenstand)", t)
        block("0:0 zur Pause, alle", nn)
        block("0:0 zur Pause, AVG Goals ≥ 2,50 (Regel)", hoch)
        block("0:0 zur Pause, AVG Goals ≥ 2,50 und kein Team 5 Spiele ohne Tor (Regel mit Formprüfung)", [z for z in hoch if not z["torlos5"]])
        block("0:0 zur Pause, AVG Goals ≥ 3,00", [z for z in nn if (z["avg"][0] + z["avg"][1]) / 2 >= 3.0])
        block("0:0 zur Pause, AVG Goals < 2,50", [z for z in nn if (z["avg"][0] + z["avg"][1]) / 2 < 2.5])

    # ============================================================ 2
    P("\n### 2 · Europa-League-Kater (im nächsten Ligaspiel auf den Gegner setzen)")
    P("PDF: EL 2020/21 und 2021/22 sowie ECL 2021/22: 379 Wetten, Treffer 32,45 %, Ertrag +25,7 %.")
    kater(sp, liga)

    # ============================================================ 6
    P("\n### 6 · Weiß die „Combined %“ etwas, das der Markt nicht weiß?")
    P("Gewicht w der PDF-Zahl neben dem Markt (0 = nur Markt, 1 = nur PDF-Zahl); bestes w auf Zeitraum A gesucht, auf B nachgeprüft. "
      "Log-Verlust: kleiner = besser.")

    def logit(p):
        p = min(max(p, 0.02), 0.98)
        return math.log(p / (1 - p))

    def gewicht(titel, daten):
        """daten: Liste (per, y, pm, k)."""
        def lv(teil, w):
            s = 0
            for _, y, pm, k in teil:
                p = 1 / (1 + math.exp(-((1 - w) * logit(pm) + w * logit(k))))
                s -= math.log(p if y else 1 - p)
            return s / len(teil)
        a, b = [d for d in daten if d[0] == "A"], [d for d in daten if d[0] == "B"]
        w = min((lv(a, i / 20), i / 20) for i in range(21))[1]
        P(f"- {titel}: bestes Gewicht **{w:.2f}** · A: Markt allein {lv(a, 0):.4f}, Mischung {lv(a, w):.4f}, PDF-Zahl allein {lv(a, 1):.4f} · "
          f"B: Markt allein {lv(b, 0):.4f}, Mischung {lv(b, w):.4f}, PDF-Zahl allein {lv(b, 1):.4f} ({len(a)} / {len(b)} Spiele)")
    d1, d3 = [], []
    for z in Z:
        m = z["m"]
        if z["nhh"] >= 5 and z["naa"] >= 5:
            pm = ohne_marge(m.get("odds_ft_over25"), m.get("odds_ft_under25"))
            if pm:
                d1.append((z["per"], z["gh"] + z["ga"] > 2, pm[0], (z["o25"][0] + z["o25"][1]) / 2))
            pm = ohne_marge(m.get("odds_1st_half_over05"), m.get("odds_1st_half_under05"))
            if pm:
                d3.append((z["per"], z["hth"] + z["hta"] > 0, pm[0], (z["fh"][0] + z["fh"][1]) / 2))
    gewicht("Über 2,5", d1)
    gewicht("Tor in der 1. Halbzeit", d3)
    P("- Wo PDF-Zahl und Markt auseinanderliegen – wer hat recht? (Über 2,5; PDF-Zahl minus Markt)")
    for lo, hi in ((-9, -.15), (-.15, -.05), (-.05, .05), (.05, .15), (.15, 9)):
        for per in "AB":
            g = [d for d in d1 if d[0] == per and lo < d[3] - d[2] <= hi]
            if g:
                P(f"  - {per}, Abstand {lo if lo > -9 else '…'} bis {hi if hi < 9 else '…'}: {len(g)} Spiele · PDF-Zahl im Mittel "
                  f"{100 * sum(x[3] for x in g) / len(g):.0f} % · Markt {100 * sum(x[2] for x in g) / len(g):.0f} % · eingetroffen {100 * sum(x[1] for x in g) / len(g):.0f} %")

    # ============================================================ 7
    P("\n### 7 · Preis-Karte: Was kostet blindes Spielen je Markt und Wahrscheinlichkeit? (Grundlage für ein neues System)")
    P("Je Markt und Spanne der Markt-Wahrscheinlichkeit: Ertrag je Einsatz in A | B.")
    preiskarte(Z)

    # ============================================================ 8
    P("\n### 8 · System D: Eichung der Markt-Wahrscheinlichkeiten und Probe der Mindestquoten")
    P("Je Markt p' = sigmoid(a + b · logit(Markt)); a und b auf Zeitraum A bestimmt, auf B nachgeprüft. „Ertrag zur fairen Quote“ = "
      "was ein Einsatz bringt, wenn genau 1/p' gezahlt wird (soll etwa 0 sein); „zur Mindestquote“ = mit 2 % Aufschlag (soll etwa +2 sein).")
    eichen(Z)

    # ============================================================ 9
    P("\n### 9 · Sind mehrere Regeln im selben Spiel einig besser als eine allein?")
    P("Über-2,5-Wetten nach Regel 1, getrennt danach, wie viele der beiden anderen Tor-Regeln dasselbe Spiel auch anzeigen "
      "(Regel 3 qualifiziert; Vorab-Bedingung der Regel 4 erfüllt). Ebenso die Halbzeit-Wetten nach Regel 3.")
    for n in (0, 1, 2):
        beide(f"Regel 1 sagt Über 2,5 · weitere Tor-Regeln einig: {n}", Z, lambda z: r1(z, nur="über"),
              lambda z, n=n: (r3(z) is not None) + (r4(z) is not None) == n)
    for n in (0, 1, 2):
        beide(f"Regel 3 (Tor in der 1. Halbzeit) · weitere Tor-Regeln einig: {n}", Z, r3,
              lambda z, n=n: (r1(z, nur="über") is not None) + (r4(z) is not None) == n)

    # ============================================================ 10
    auswahl_test(Z)

    # ============================================================ 11
    sicher_test(Z)


def auswahl_test(Z):
    """Abschnitt 10: Weg A (eine Wette je Spiel nach fester Rangfolge) gegen alle Wetten und gegen andere Auswahlwege."""
    P("\n### 10 · Eine Wette je Spiel (Weg A, Version 2.3): bringt die Auswahl etwas?")
    P("Je Spiel alle Wetten nach den Regeln 1, 3 und 5; Weg A zeigt davon nur die erste der Rangfolge "
      "Regel 3 → Regel 5 (1X Favorit) → Regel 1 → Regel 5 (1X Außenseiter).")
    W = [(z["per"], wetten(z)) for z in Z]
    W = [(per, w) for per, w in W if w]
    namen = (("A", "A 2020/21–2024/25"), ("B", "B 2025/26–2026/27"))

    def block(titel, nimm):
        P(f"- **{titel}**")
        for per, name in namen:
            P(zeile(name, [x for p, w in W if p == per for x in nimm(w)]))
    for per, name in namen:
        t = [w for p, w in W if p == per]
        P(f"- {name}: Spiele mit mindestens einer Wette {len(t)} · Wetten zusammen {sum(len(w) for w in t)} · "
          f"Spiele mit 2 Wetten {sum(len(w) == 2 for w in t)} · mit 3 Wetten {sum(len(w) == 3 for w in t)}")
    block("alle Wetten nach den drei Regeln (wie bis Version 2.2 gezeigt)", lambda w: [x[2] for x in w])
    block("Weg A – eine Wette je Spiel nach Rangfolge", lambda w: [w[0][2]])
    block("zum Vergleich: die bei Weg A NICHT gezeigten Wetten", lambda w: [x[2] for x in w[1:]])
    for rang, _, name in RANGFOLGE:
        block(f"Weg A, gezeigte Wette ist Rang {rang} ({name})", lambda w, rang=rang: [w[0][2]] if w[0][0] == rang else [])
    block("zum Vergleich Weg B – je Spiel die Wette mit der niedrigsten Quote", lambda w: [min(w, key=lambda x: x[2][2])[2]])
    block("zum Vergleich Weg C – je Spiel die Wette mit der höchsten Quote", lambda w: [max(w, key=lambda x: x[2][2])[2]])
    block("nur Spiele mit 2 oder 3 Wetten: Weg A", lambda w: [w[0][2]] if len(w) > 1 else [])
    block("nur Spiele mit 2 oder 3 Wetten: die nicht gezeigten", lambda w: [x[2] for x in w[1:]] if len(w) > 1 else [])


def sicher_test(Z):
    """Abschnitt 11: Erkennt irgendein Merkmal unter den Weg-A-Wetten „sichere“ Wetten (mehr Treffer, als die Quote sagt)?"""
    P("\n### 11 · Gibt es ein Merkmal, an dem das System „sichere“ Wetten erkennt?")
    P("Nur die nach Weg A gezeigten Wetten (eine je Spiel). „Sicher“ im Sinn von Gewinn hieße: Lücke deutlich über 0 und Ertrag "
      "nicht im Minus – in A und in B.")
    W = [(z, w) for z, w in ((z, wetten(z)) for z in Z) if w]

    def block(titel, filt):
        P(f"- **{titel}**")
        for per in "AB":
            P(zeile(per, [w[0][2] for z, w in W if z["per"] == per and filt(z, w)]))

    def zahl(w):          # Zahl der Regel der gezeigten Wette: Combined % (Regel 1, 3) bzw. xG-Abstand (Regel 5)
        _, regel, x = w[0]
        return x[4] + 1 / x[2] if regel in (1, 3) else x[4]

    def ort(z):
        return min(z["nhh"], z["naa"])
    P("- Quote der gezeigten Wette")
    for lo, hi in ((1, 1.15), (1.15, 1.25), (1.25, 1.35), (1.35, 1.5), (1.5, 1.8), (1.8, 99)):
        block(f"Quote über {lo} bis {hi}", lambda z, w, lo=lo, hi=hi: lo < w[0][2][2] <= hi)
    P("- Regel 3 gezeigt: Combined %")
    for lo, hi in ((0, .7), (.7, .8), (.8, .9), (.9, 1.01)):
        block(f"Combined {100 * lo:.0f}–{min(100, 100 * hi):.0f} %", lambda z, w, lo=lo, hi=hi: w[0][1] == 3 and lo <= zahl(w) < hi)
    P("- Regel 3 gezeigt: Vorteil laut Regel")
    for lo, hi in ((0, .05), (.05, .1), (.1, .2), (.2, 1)):
        block(f"Vorteil {100 * lo:.0f}–{100 * hi:.0f} Punkte", lambda z, w, lo=lo, hi=hi: w[0][1] == 3 and lo <= w[0][2][4] < hi)
    P("- Regel 5 (1X Favorit) gezeigt: xG-Abstand")
    for lo, hi in ((0, .5), (.5, 1), (1, 1.5), (1.5, 9)):
        block(f"xG-Abstand {lo}–{hi}", lambda z, w, lo=lo, hi=hi: w[0][0] == 2 and lo <= zahl(w) < hi)
    P("- Zahl der Regeln, die im Spiel eine Wette anzeigen")
    for n in (1, 2, 3):
        block(f"{n} Regel(n)", lambda z, w, n=n: len(w) == n)
    P("- Spiele am Spielort (das Team mit weniger Spielen)")
    for lo, hi in ((0, 5), (5, 8), (8, 12), (12, 99)):
        block(f"{lo} bis unter {hi} Spiele", lambda z, w, lo=lo, hi=hi: lo <= ort(z) < hi)
    P("- Kombinationen")
    block("Regel 3 gezeigt, Combined ≥ 80 % und Vorteil ≥ 5 Punkte und ≥ 8 Spiele am Spielort",
          lambda z, w: w[0][1] == 3 and zahl(w) >= .8 and w[0][2][4] >= .05 and ort(z) >= 8)
    block("Regel 3 gezeigt und Regel 1 sagt Über 2,5 und Regel 5 zeigt an",
          lambda z, w: w[0][1] == 3 and len(w) == 3 and any(x[1] == 1 and x[2][3] == "über" for x in w))
    block("Regel 3 gezeigt und Regel 1 sagt Über 2,5", lambda z, w: w[0][1] == 3 and any(x[1] == 1 and x[2][3] == "über" for x in w))
    block("Regel 3 gezeigt und Regel 1 sagt Unter 2,5", lambda z, w: w[0][1] == 3 and any(x[1] == 1 and x[2][3] == "unter" for x in w))
    block("Regel 5 (1X Favorit) gezeigt, xG-Abstand ≥ 1,0 und ≥ 8 Spiele am Spielort", lambda z, w: w[0][0] == 2 and zahl(w) >= 1 and ort(z) >= 8)
    block("Quote höchstens 1,20 (Markt rund 80 % und mehr)", lambda z, w: w[0][2][2] <= 1.20)
    block("Regel 1 oder 3 gezeigt, Vorteil ≥ 10 Punkte und Quote höchstens 1,35", lambda z, w: w[0][1] in (1, 3) and w[0][2][4] >= .10 and w[0][2][2] <= 1.35)
    block("Vorschlag „trifft oft“: Regel 3 mit Combined ≥ 90 % ODER Regel 5 (1X Favorit) mit xG-Abstand ≥ 1,0",
          lambda z, w: (w[0][1] == 3 and zahl(w) >= .9) or (w[0][0] == 2 and zahl(w) >= 1))
    P("- **Stufe „trifft oft“, wie seit Version 2.4 eingebaut** (je Spiel: Regel 3 mit Combined ≥ 90 %, sonst Regel 5 als "
      "1X-Favorit mit xG-Abstand ≥ 1,0 – auch wenn Weg A in dem Spiel eine andere Wette zeigen würde)")
    namen = ["2020/21", "2021/22", "2022/23", "2023/24", "2024/25", "2025/26", "2026/27"]
    for per in "AB":
        t = [(z, oft(z)) for z in Z if z["per"] == per]
        t = [(z, x) for z, x in t if x]
        P(zeile(per, [x[1] for _, x in t]) + f" · das sind {100 * len(t) / sum(1 for z, w in W if z['per'] == per):.0f} % der Spiele mit Wette")
        P(zeile(per + ", davon Regel 3", [x[1] for _, x in t if x[0] == 3]))
        P(zeile(per + ", davon Regel 5", [x[1] for _, x in t if x[0] == 5]))
        for s in sorted({z["m"]["saison"] for z, _ in t}):
            P(zeile(f"{per}, Spielzeit {namen[s]}", [x[1] for z, x in t if z["m"]["saison"] == s]))
    # Wie laufen Serien? Tage mit n Wetten: wie oft treffen alle?
    P("- **Stufe „trifft oft“: wie oft geht an einem Tag alles auf?** (alle Wetten eines Kalendertags zusammen betrachtet)")
    for per in "AB":
        tage = collections.defaultdict(list)
        for z in Z:
            x = oft(z) if z["per"] == per else None
            if x:
                tage[datum(z["m"]["date_unix"])].append((x[1][0], x[1][2]))
        for lo, hi in ((1, 1), (2, 3), (4, 6), (7, 99)):
            g = [v for v in tage.values() if lo <= len(v) <= hi]
            if g:
                P(f"  - {per}, Tage mit {lo}{'' if lo == hi else '–' + (str(hi) if hi < 99 else '…')} Wetten: {len(g)} Tage · alle getroffen an "
                  f"{100 * sum(all(a for a, _ in v) for v in g) / len(g):.0f} % der Tage · Tage im Plus "
                  f"{100 * sum(sum((q - 1) if a else -1 for a, q in v) > 0 for v in g) / len(g):.0f} %")


def ligen_test(titel, Z, regel):
    """Ligen, die in A im Plus lagen: Wie liefen sie in B? (zeigt, ob „die richtige Liga wählen“ trägt)"""
    je = collections.defaultdict(lambda: {"A": [], "B": []})
    for z in Z:
        x = regel(z)
        if x:
            je[z["m"]["liga"]][z["per"]].append(x)
    plus = [l for l, d in je.items() if len(d["A"]) >= 100 and ertrag(d["A"]) > 0]
    minus = [l for l, d in je.items() if len(d["A"]) >= 100 and ertrag(d["A"]) <= 0]
    P(f"- **Liga-Auswahl ({titel}):** Ligen mit mindestens 100 Wetten in A: {len(plus) + len(minus)} · davon in A im Plus: {len(plus)}")
    if plus:
        best = sorted(plus, key=lambda l: -ertrag(je[l]["A"]))[:5]
        P("  - die fünf besten Ligen in A → dieselben Ligen in B: " + " · ".join(
            f"{l} {100 * ertrag(je[l]['A']):+.1f} % → {100 * ertrag(je[l]['B']):+.1f} % ({len(je[l]['B'])})" for l in best))
    for name, gruppe in (("in A im Plus", plus), ("in A im Minus", minus)):
        wa = [x for l in gruppe for x in je[l]["A"]]
        wb = [x for l in gruppe for x in je[l]["B"]]
        if wa and wb:
            P(f"  - Ligen {name}: A {100 * ertrag(wa):+.1f} % ({len(wa)} Wetten) → B {100 * ertrag(wb):+.1f} % ({len(wb)} Wetten)")


def kater(sp, liga):
    def grenze(s):
        return unix(2020, 10, 15) if s == 0 else unix(2020 + s, 9, 1)
    euro = collections.defaultdict(list)       # team -> [(zeit, art)]
    for m in sp:
        if m["art"] in ("EL", "ECL", "CL") and m["date_unix"] >= grenze(m["saison"]):
            euro[m["homeID"]].append((m["date_unix"], m["art"], m["saison"]))
            euro[m["awayID"]].append((m["date_unix"], m["art"], m["saison"]))
    for l in euro.values():
        l.sort()
    je_team = collections.defaultdict(list)
    for m in liga:
        je_team[m["homeID"]].append(m)
        je_team[m["awayID"]].append(m)
    zeiten = {t: [m["date_unix"] for m in l] for t, l in je_team.items()}

    def spielte(team, vor, arten, tage=5):
        return any(vor - tage * TAG <= z < vor and a in arten for z, a, _ in euro.get(team, ()))

    def sammle(arten, max_tage=5, strenger=False):
        out, gesehen = [], set()
        for team, l in euro.items():
            if team not in je_team:
                continue
            for z, art, s in l:
                if art not in arten:
                    continue
                i = bisect.bisect_right(zeiten[team], z)
                if i >= len(je_team[team]):
                    continue
                m = je_team[team][i]
                dt = (m["date_unix"] - z) / TAG
                if dt > max_tage or (m["id"], team) in gesehen:
                    continue
                gesehen.add((m["id"], team))
                heim = m["homeID"] == team
                gegner = m["awayID"] if heim else m["homeID"]
                if spielte(gegner, m["date_unix"], ("EL", "ECL", "CL") if strenger else ("EL", "ECL")):
                    continue
                pm = ohne_marge(m.get("odds_ft_1"), m.get("odds_ft_x"), m.get("odds_ft_2"))
                if not pm:
                    continue
                gh, ga = m["homeGoalCount"], m["awayGoalCount"]
                gt, gg = (gh, ga) if heim else (ga, gh)
                q_team, q_geg = (m["odds_ft_1"], m["odds_ft_2"]) if heim else (m["odds_ft_2"], m["odds_ft_1"])
                p_team, p_geg = (pm[0], pm[2]) if heim else (pm[2], pm[0])
                out.append(dict(m=m, art=art, s=m["saison"], per="A" if m["saison"] <= 4 else "B", heim=heim, dt=dt,
                                gegner=(gg > gt, p_geg, q_geg), team=(gt > gg, p_team, q_team), remis=(gt == gg, pm[1], m["odds_ft_x"])))
        return out

    K = sammle(("EL", "ECL"))
    orig = [k for k in K if (k["art"] == "EL" and k["s"] in (0, 1)) or (k["art"] == "ECL" and k["s"] == 1)]
    P("- **Nachbau** (EL 2020/21, EL 2021/22, ECL 2021/22; alle Ligen des Abos, nächstes Ligaspiel höchstens 5 Tage später)")
    P(zeile("auf den Gegner", [k["gegner"] for k in orig]))
    P(zeile("zum Vergleich: auf das Europapokal-Team", [k["team"] for k in orig]))
    top5 = ("England Premier League", "Spain La Liga", "Germany Bundesliga", "Italy Serie A", "France Ligue 1")
    P(zeile("auf den Gegner, nur fünf große Ligen", [k["gegner"] for k in orig if k["m"]["liga"] in top5]))

    def bl(titel, filt=lambda k: True, feld="gegner", quelle=K):
        P(f"- **{titel}**")
        for per, name in (("A", "A 2020/21–2024/25"), ("B", "B 2025/26–2026/27")):
            P(zeile(name, [k[feld] for k in quelle if k["per"] == per and filt(k)]))
    bl("alle Fälle: auf den Gegner (Regel wie im PDF)")
    bl("alle Fälle: auf das Europapokal-Team", feld="team")
    bl("alle Fälle: auf Remis", feld="remis")
    bl("Europapokal-Team spielt in der Liga auswärts: auf den Gegner (Heimteam)", lambda k: not k["heim"])
    bl("Europapokal-Team spielt in der Liga daheim: auf den Gegner (Gast)", lambda k: k["heim"])
    bl("Abstand höchstens 3 Tage (z. B. Donnerstag → Sonntag): auf den Gegner", lambda k: k["dt"] <= 3.2)
    bl("Europapokal-Team ist in der Liga Favorit (Markt ≥ 50 %): auf den Gegner", lambda k: k["team"][1] >= 0.5)
    bl("Europapokal-Team ist in der Liga Favorit (Markt ≥ 50 %): auf das Team", lambda k: k["team"][1] >= 0.5, feld="team")
    bl("nur fünf große Ligen: auf den Gegner", lambda k: k["m"]["liga"] in top5)
    bl("Gegner spielte auch nicht Champions League: auf den Gegner", quelle=sammle(("EL", "ECL"), strenger=True))
    bl("zum Vergleich nach Champions League: auf den Gegner", quelle=sammle(("CL",), strenger=True))
    KC = sammle(("CL",), strenger=True)
    bl("Gegenprobe zur Favoriten-Zeile: Champions-League-Team ist in der Liga Favorit (Markt ≥ 50 %): auf das Team",
       lambda k: k["team"][1] >= 0.5, feld="team", quelle=KC)
    jf = collections.defaultdict(list)
    for k in K + KC:
        if k["team"][1] >= 0.5:
            jf[dd.JAHRNAME[k["s"]]].append(k["team"])
    P("- je Spielzeit (Europapokal-Team EL/ECL/CL ist Favorit, auf das Team): " + " · ".join(
        f"{s}: {100 * ertrag(w):+.1f} % ({len(w)})" for s, w in sorted(jf.items())))
    je = collections.defaultdict(list)
    for k in K:
        je[dd.JAHRNAME[k["s"]]].append(k["gegner"])
    P("- je Spielzeit (auf den Gegner): " + " · ".join(f"{s}: {100 * ertrag(w):+.1f} % ({len(w)})" for s, w in sorted(je.items())))


def preiskarte(Z):
    def paar(o, u, treffer_o):
        def f(z):
            m = z["m"]
            pm = ohne_marge(m.get(o), m.get(u))
            return [(treffer_o(z), pm[0], m[o]), (not treffer_o(z), pm[1], m[u])] if pm else []
        return f

    def dc(z):
        m = z["m"]
        pm = ohne_marge(m.get("odds_ft_1"), m.get("odds_ft_x"), m.get("odds_ft_2"))
        out = []
        if pm:
            out.append((z["gh"] >= z["ga"], pm[0] + pm[1], 1 / (1 / m["odds_ft_1"] + 1 / m["odds_ft_x"])))
            out.append((z["gh"] <= z["ga"], pm[1] + pm[2], 1 / (1 / m["odds_ft_2"] + 1 / m["odds_ft_x"])))
        return out

    def sieg(z):
        m = z["m"]
        pm = ohne_marge(m.get("odds_ft_1"), m.get("odds_ft_x"), m.get("odds_ft_2"))
        return [(z["gh"] > z["ga"], pm[0], m["odds_ft_1"]), (z["gh"] < z["ga"], pm[2], m["odds_ft_2"])] if pm else []
    gruppen = (("Sieg (Heim oder Gast)", sieg), ("Doppelte Chance (1X oder X2; Preis aus Sieg- und Remis-Quote gebaut)", dc),
               ("Über/Unter 1,5 Tore", paar("odds_ft_over15", "odds_ft_under15", lambda z: z["gh"] + z["ga"] > 1)),
               ("Über/Unter 2,5 Tore", paar("odds_ft_over25", "odds_ft_under25", lambda z: z["gh"] + z["ga"] > 2)),
               ("Über/Unter 3,5 Tore", paar("odds_ft_over35", "odds_ft_under35", lambda z: z["gh"] + z["ga"] > 3)),
               ("Beide treffen Ja/Nein", paar("odds_btts_yes", "odds_btts_no", lambda z: z["gh"] > 0 and z["ga"] > 0)),
               ("1. Halbzeit Über/Unter 0,5", paar("odds_1st_half_over05", "odds_1st_half_under05", lambda z: z["hth"] + z["hta"] > 0)),
               ("1. Halbzeit Über/Unter 1,5", paar("odds_1st_half_over15", "odds_1st_half_under15", lambda z: z["hth"] + z["hta"] > 1)),
               ("2. Halbzeit Über/Unter 0,5", paar("odds_2nd_half_over05", "odds_2nd_half_under05", lambda z: z["gh"] + z["ga"] - z["hth"] - z["hta"] > 0)),
               ("2. Halbzeit Über/Unter 1,5", paar("odds_2nd_half_over15", "odds_2nd_half_under15", lambda z: z["gh"] + z["ga"] - z["hth"] - z["hta"] > 1)))
    for name, f in gruppen:
        w = {"A": [], "B": []}
        for z in Z:
            w[z["per"]] += f(z)
        P(f"- **{name}**")
        for lo, hi in ((0, .3), (.3, .5), (.5, .6), (.6, .7), (.7, .8), (.8, .9), (.9, 1.01)):
            t = []
            for per in "AB":
                g = [x for x in w[per] if lo <= x[1] < hi]
                if len(g) < 100:
                    t.append(f"{per} – ({len(g)})")
                    continue
                r = [(x[2] - 1) if x[0] else -1.0 for x in g]
                mr = sum(r) / len(r)
                sd = math.sqrt(sum((y - mr) ** 2 for y in r) / len(r))
                hit, mp = sum(x[0] for x in g) / len(g), sum(x[1] for x in g) / len(g)
                t.append(f"{per} {100 * mr:+.1f} % (±{200 * sd / math.sqrt(len(r)):.1f}; {len(g)} Wetten, Treffer {100 * hit:.1f} %, Markt {100 * mp:.1f} %)")
            P(f"  - Markt {int(lo * 100)}–{int(min(hi, 1) * 100)} %: " + " | ".join(t))


def newton(daten):
    """Logistische Anpassung y ~ a + b·x. daten: Liste (x, y)."""
    a, b = 0.0, 1.0
    for _ in range(40):
        ga = gb = haa = hab = hbb = 0.0
        for x, y in daten:
            p = 1 / (1 + math.exp(-(a + b * x)))
            w = p * (1 - p)
            ga += y - p; gb += (y - p) * x; haa += w; hab += w * x; hbb += w * x * x
        det = haa * hbb - hab * hab
        a += (hbb * ga - hab * gb) / det
        b += (haa * gb - hab * ga) / det
    return a, b


def eichen(Z):
    def paar(o, u):
        return lambda z: (lambda p: p[0] if p else None)(ohne_marge(z["m"].get(o), z["m"].get(u)))

    def drei(i):
        return lambda z: (lambda p: p[i] if p else None)(ohne_marge(z["m"].get("odds_ft_1"), z["m"].get("odds_ft_x"), z["m"].get("odds_ft_2")))
    t2 = lambda z: z["gh"] + z["ga"] - z["hth"] - z["hta"]                      # noqa: E731
    null = lambda z: z["hth"] + z["hta"] == 0                                     # noqa: E731
    alle = lambda z: True                                                          # noqa: E731
    maerkte = (("ueber25", "Über 2,5", paar("odds_ft_over25", "odds_ft_under25"), lambda z: z["gh"] + z["ga"] > 2, alle),
               ("hz1", "1. Halbzeit: Tor", paar("odds_1st_half_over05", "odds_1st_half_under05"), lambda z: z["hth"] + z["hta"] > 0, alle),
               ("heim", "Heimsieg", drei(0), lambda z: z["gh"] > z["ga"], alle),
               ("gast", "Auswärtssieg", drei(2), lambda z: z["gh"] < z["ga"], alle),
               ("pause2", "0:0 zur Pause → 2+ Tore in 2. HZ", paar("odds_2nd_half_over15", "odds_2nd_half_under15"), lambda z: t2(z) >= 2, null),
               ("pause0", "0:0 zur Pause → kein Tor mehr", paar("odds_2nd_half_over15", "odds_2nd_half_under15"), lambda z: t2(z) == 0, null))
    fest = {}
    for name, titel, pf, yf, filt in maerkte:
        d = [(z["per"], pf(z), yf(z)) for z in Z if filt(z)]
        d = [x for x in d if x[1] is not None]
        a, b = newton([(dm.logit(p), y) for per, p, y in d if per == "A"])
        fest[name] = (round(a, 4), round(b, 4))
        P(f"- **{titel}** · a = {a:+.4f}, b = {b:.4f} ({sum(1 for x in d if x[0] == 'A')} Spiele in A, {sum(1 for x in d if x[0] == 'B')} in B)")
        for lo, hi in ((0, .2), (.2, .35), (.35, .5), (.5, .6), (.6, .7), (.7, .8), (.8, 1.01)):
            teile = []
            for per in "AB":
                g = [(dm.kal(p, name, fest), p, y) for q, p, y in d if q == per]
                g = [x for x in g if lo <= x[0] < hi]
                if len(g) < 150:
                    continue
                n = len(g); e = sum(x[0] for x in g) / n; hit = sum(x[2] for x in g) / n
                se = math.sqrt(sum(x[0] * (1 - x[0]) for x in g)) / n
                fair = sum((1 / x[0] - 1) if x[2] else -1.0 for x in g) / n
                teile.append(f"{per}: {n} · Markt roh {100 * sum(x[1] for x in g) / n:.1f} % · geeicht {100 * e:.1f} % · eingetroffen {100 * hit:.1f} % "
                             f"(±{200 * se:.1f}){' *' if abs(hit - e) > 2 * se else ''} · Ertrag zur fairen Quote {100 * fair:+.1f} %")
            if teile:
                P(f"  - geeicht {int(lo * 100)}–{int(min(hi, 1) * 100)} %: " + " | ".join(teile))
    P(f"- Festwerte für `d_modell.FEST`: {fest}")
    P("- Stand in `d_modell.FEST`: " + ("**stimmt überein**" if all(abs(dm.FEST[k][0] - v[0]) < 5e-4 and abs(dm.FEST[k][1] - v[1]) < 5e-4 for k, v in fest.items()) else "**weicht ab – eintragen!**"))
    P("- **Probe der Vorab-Mindestquoten auf Zeitraum B** (Festwerte aus A; je Spiel die Märkte, die System D listet: wahrscheinlichere "
      "Seite von Über/Unter 2,5, Tor in der 1. Halbzeit, wahrscheinlichere Seite von 1X/X2; nur geeichte Wahrscheinlichkeit 55–90 %)")
    je = collections.defaultdict(lambda: {"A": [], "B": []})
    for z in Z:
        w = dm.wkt(z["m"], fest)
        for gruppe in (("Über 2,5", "Unter 2,5"), ("1. Halbzeit: Tor",), ("1X", "X2")):
            k = max((x for x in gruppe if x in w), key=lambda x: w[x], default=None)
            if k is None or not 0.55 <= w[k] <= 0.90:
                continue
            y = dm.treffer(k, z["gh"], z["ga"], z["hth"], z["hta"])
            q = dm.fs_quote(z["m"], k)
            je[" / ".join(gruppe)][z["per"]].append((y, w[k], q))
    for g, d in je.items():
        for per in "AB":
            w = d[per]; n = len(w)
            hit, e = sum(x[0] for x in w) / n, sum(x[1] for x in w) / n
            fair = sum((1 / x[1] - 1) if x[0] else -1.0 for x in w) / n
            mq = sum((dm.mindest(x[1]) - 1) if x[0] else -1.0 for x in w) / n
            fsq = sum((x[2] - 1) if x[0] else -1.0 for x in w) / n
            sd = math.sqrt(sum((((1 / x[1] - 1) if x[0] else -1.0) - fair) ** 2 for x in w) / n)
            ab = sum(dm.mindest(x[1]) / x[2] - 1 for x in w) / n
            P(f"  - {g} · {per}: {n} Zeilen · geeicht {100 * e:.1f} % · eingetroffen {100 * hit:.1f} % · Ertrag zur fairen Quote {100 * fair:+.1f} % "
              f"(±{200 * sd / math.sqrt(n):.1f}) · zur Mindestquote {100 * mq:+.1f} % · zur FootyStats-Quote {100 * fsq:+.1f} % · "
              f"Mindestquote liegt im Mittel {100 * ab:.1f} % über der FootyStats-Quote")


if __name__ == "__main__":
    main()
