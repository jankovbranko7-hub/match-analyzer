#!/usr/bin/env python3
"""System E – Prüfung der Regeln aus den drei FootyStats-PDFs (Nutzer, 30.11.2026) an alten Spielen.

Geprüft werden die Regeln so, wie sie in `e_regeln.py` stehen (dieselben Funktionen wie die Tagesliste).

Festgelegt VOR dem Blick auf die Ergebnisse:
  - Zeitraum A = Spielzeiten 2020/21–2024/25 (Kalenderjahr-Ligen 2020–2024), Zeitraum B = 2025/26–2026/27 (2025–2026).
    Ein Befund zählt nur, wenn er in A UND B in dieselbe Richtung zeigt.
  - Alle Zahlen eines Teams nur aus Ligaspielen derselben Saison VOR dem Spiel; Heimteam aus Heimspielen, Gast aus
    Auswärtsspielen; jedes Team mindestens 5 Spiele am Spielort.
  - Die Zahlen der Regeln (PPG ≥ 2,00; Quote ≥ 1,80; BTTS-Rang ≥ 65 %; Quote ≥ 1,60 bzw. 1,80; AVG Goals ≥ 3,50; Quote ≥ 1,85;
    Prüfliste) stehen in `e_regeln.py` und wurden vor dem ersten Lauf gesetzt. Andere Schwellen werden nur zum Vergleich gezeigt.
  - Widerspruch: Zeigen Regel 1 und Regel 2 im selben Spiel auf beide Sieger, gilt keine der beiden. (Diese Festlegung kam
    nach dem ersten Lauf dazu, als die erste Tagesliste den Fall zeigte – aus Gründen der Logik, nicht wegen des Ertrags; die
    Prüfung zeigt beide Fassungen.)
  - Play-off-/Relegationsrunden (Runden mit weniger als 10 Spielen) zählen nicht.
Kennzahlen: Treffer, „Markt“ = Wahrscheinlichkeit aus den Quoten ohne Marge (Potenz-Umrechnung),
Lücke = Treffer − Markt (±2 Standardfehler, * = größer), Ertrag je Einsatz zu den FootyStats-Quoten (±2 Standardfehler).

Aufruf:  python3 -I werkzeuge/e_test.py --cache <Ordner>
"""
import argparse
import collections
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e_daten as ed  # noqa: E402
import e_regeln as er  # noqa: E402

P = print
PER = (("A", "A 2020/21–2024/25"), ("B", "B 2025/26–2026/27"))


def zeile(name, w, mind=30):
    """w: Liste von Wett-Tupeln (Treffer, Markt-Wahrscheinlichkeit oder None, Quote, …)."""
    n = len(w)
    if n < mind:
        return f"  - {name}: zu wenige ({n})"
    hit = sum(x[0] for x in w) / n
    t = f"  - {name}: {n} Wetten · Treffer {100 * hit:.1f} %"
    mw = [x for x in w if x[1] is not None]          # Markt nur aus Spielen mit vollständiger Quotengruppe
    if len(mw) >= 0.9 * n:
        k = len(mw)
        m, h = sum(x[1] for x in mw) / k, sum(x[0] for x in mw) / k
        se = math.sqrt(sum(x[1] * (1 - x[1]) for x in mw)) / k
        t += f" · Markt {100 * m:.1f} % · Lücke {100 * (h - m):+.1f} (±{200 * se:.1f}){' *' if abs(h - m) > 2 * se else ''}"
    r = [(x[2] - 1) if x[0] else -1.0 for x in w]
    mr = sum(r) / n
    sd = math.sqrt(sum((y - mr) ** 2 for y in r) / n)
    t += f" · mittlere Quote {sum(x[2] for x in w) / n:.2f} · Ertrag {100 * mr:+.1f} % (±{200 * sd / math.sqrt(n):.1f})"
    return t


def ertrag(w):
    return sum((x[2] - 1) if x[0] else -1.0 for x in w) / len(w) if w else float("nan")


def vorbereiten(cache):
    sp = [m for m in ed.alle(cache) if m["status"] == "complete"]
    runden = collections.Counter((m["liga"], m["saison"], m["roundID"]) for m in sp)
    hist = collections.defaultdict(list)
    zeilen = []
    for m in sp:
        if runden[(m["liga"], m["saison"], m["roundID"])] < 10:
            continue                                         # Play-offs/Relegation
        H, A = hist[(m["liga"], m["saison"], m["homeID"])], hist[(m["liga"], m["saison"], m["awayID"])]
        zeilen.append(er.merkmale(m, H, A))
        er.nachtragen(m, H, A)
    return sp, zeilen


def beide(titel, zeilen, wette, filt=lambda z: True):
    """Gibt für A und B die Kennzahlen der Wetten aus; `wette(z)` liefert None oder ein Wett-Tupel."""
    P(f"- **{titel}**")
    for per, name in PER:
        P(zeile(name, [x for x in (wette(z) for z in zeilen if z["per"] == per and filt(z)) if x]))


def blind(z, feld, treffer, q_min, gruppe):
    """Vergleich ohne Filter: dieselbe Wette in jedem Spiel mit Quote ≥ q_min."""
    m = z["m"]
    q = m.get(feld) or 0
    if q < q_min - er.EPS or "gh" not in z:
        return None
    pm = er.ohne_marge(*[m.get(f) for f in gruppe])
    return (treffer(z["gh"], z["ga"]), pm[gruppe.index(feld)] if pm else None, q)


def korr(paare):
    n = len(paare)
    mx, my = sum(a for a, _ in paare) / n, sum(b for _, b in paare) / n
    sx, sy = math.sqrt(sum((a - mx) ** 2 for a, _ in paare)), math.sqrt(sum((b - my) ** 2 for _, b in paare))
    return sum((a - mx) * (b - my) for a, b in paare) / (sx * sy)


def je_saison(titel, zeilen, wette):
    P(f"- **{titel} – je Spielzeit:** " + " · ".join(
        f"{ed.JAHRNAME[s]}: {100 * ertrag(w):+.1f} % ({len(w)})" if w else f"{ed.JAHRNAME[s]}: –"
        for s in range(7) for w in [[x for x in (wette(z) for z in zeilen if z["m"]["saison"] == s) if x]]))


def liga_auswahl(titel, zeilen, wette, mind=50):
    """Ligen, die in A im Plus lagen – wie liefen sie in B?"""
    a, b = collections.defaultdict(list), collections.defaultdict(list)
    for z in zeilen:
        x = wette(z)
        if x:
            (a if z["per"] == "A" else b)[z["m"]["liga"]].append(x)
    gross = [l for l in a if len(a[l]) >= mind]
    plus = [l for l in gross if ertrag(a[l]) > 0]
    P(f"- **Liga-Auswahl ({titel}):** Ligen mit mindestens {mind} Wetten in A: {len(gross)} · davon in A im Plus: {len(plus)}")
    for name, ls in (("Ligen in A im Plus", plus), ("Ligen in A im Minus", [l for l in gross if l not in plus])):
        wa, wb = [x for l in ls for x in a[l]], [x for l in ls for x in b[l]]
        if wa:
            P(f"  - {name}: A {100 * ertrag(wa):+.1f} % ({len(wa)} Wetten) → B "
              + (f"{100 * ertrag(wb):+.1f} % ({len(wb)} Wetten)" if wb else "keine Wetten"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    arg = ap.parse_args()
    sp, Z = vorbereiten(arg.cache)
    Z = [z for z in Z if "ppg" in z]
    P("## Prüfung der Regeln von System E an alten Spielen")
    P(f"- abgeschlossene Ligaspiele im Cache: {len(sp)} · gewertet (ohne Play-off-Runden, beide Teams schon mit Spiel am Spielort): "
      f"{len(Z)} (A {sum(z['per'] == 'A' for z in Z)}, B {sum(z['per'] == 'B' for z in Z)}) · Ligen {len({m['liga'] for m in sp})}")
    G = [z for z in Z if z["nhh"] >= er.MIND_SPIELE and z["naa"] >= er.MIND_SPIELE]
    P(f"- mit mindestens {er.MIND_SPIELE} Spielen je Team am Spielort: {len(G)} (A {sum(z['per'] == 'A' for z in G)}, B {sum(z['per'] == 'B' for z in G)})")

    P("\n### 0 · Stimmen die eigenen Zahlen mit denen der FootyStats-Seite überein?")
    for name, eig, feld, fak in (("PPG Heimteam daheim", lambda z: z["ppg"][0], "pre_match_home_ppg", 1),
                                 ("PPG Gast auswärts", lambda z: z["ppg"][1], "pre_match_away_ppg", 1),
                                 ("BTTS-Rang", lambda z: z["btts_rang"], "btts_potential", 100),
                                 ("Über-2,5-Rang", lambda z: z["o25_rang"], "o25_potential", 100),
                                 ("AVG Goals", lambda z: z["avg_tore"], "avg_potential", 1)):
        pa = [(eig(z) * fak, z["m"][feld]) for z in G if (z["m"].get(feld) or 0) > 0]
        nah = sum(1 for a, b in pa if abs(a - b) <= (2 if fak == 100 else 0.06)) / len(pa)
        P(f"- {name}: {len(pa)} Spiele mit FootyStats-Wert · Korrelation {korr(pa):.3f} · gleich (bis auf Rundung) in {100 * nah:.0f} %")

    H25 = ("odds_ft_over25", "odds_ft_under25")
    HB = ("odds_btts_yes", "odds_btts_no")
    H1X2 = ("odds_ft_1", "odds_ft_x", "odds_ft_2")

    P("\n### 1 · Regel 1 – Starkes Heimteam (PPG daheim ≥ 2,00, Quote Heimsieg ≥ 1,80)")
    P("PDF „Match Search“: „… show strong home teams … games where the odds for a home victory are 1.80 or higher. Doing this "
      "search will yield incredible results“ – eine Zahl zum Ertrag nennt das PDF nicht.")
    beide("Regel wie festgelegt", G, er.r1)
    for a, b in ((1.80, 2.20), (2.20, 3.00), (3.00, None)):
        beide(f"davon Quote {a:.2f} bis {'unter %.2f' % b if b else 'offen'}", G, lambda z, a=a, b=b: er.r1(z, q_min=a, q_max=b))
    for p in (1.80, 2.20, 2.50):
        beide(f"zum Vergleich PPG daheim ≥ {p:.2f}", G, lambda z, p=p: er.r1(z, ppg=p))
    beide("zum Vergleich: starkes Heimteam trifft auf schwachen Gast (PPG auswärts ≤ 1,00)", G, er.r1, lambda z: z["ppg"][1] <= 1.0 + er.EPS)
    beide("zum Vergleich: ohne die Widerspruchs-Festlegung (auch Spiele, in denen Regel 2 den Gast anzeigt)", G, lambda z: er.r1(z, allein=False))
    beide("zum Vergleich: nur die Spiele mit Widerspruch (beide Teams stark, beide Quoten ≥ 1,80)", G, lambda z: er.r1(z, allein=False), er.widerspruch)
    beide("zum Vergleich: starkes Heimteam OHNE Quoten-Grenze (jede Quote)", G, lambda z: er.r1(z, q_min=1.01))
    beide("zum Vergleich blind: Heimsieg in jedem Spiel mit Quote ≥ 1,80", G, lambda z: blind(z, "odds_ft_1", lambda h, a: h > a, er.Q_SIEG, H1X2))
    je_saison("Regel 1", G, er.r1)
    liga_auswahl("Regel 1", G, er.r1)

    P("\n### 2 · Regel 2 – Starkes Auswärtsteam (PPG auswärts ≥ 2,00, Quote Auswärtssieg ≥ 1,80)")
    P("PDF „Match Search“: „You can also flip this search for away teams.“")
    beide("Regel wie festgelegt", G, er.r2)
    for a, b in ((1.80, 2.20), (2.20, 3.00), (3.00, None)):
        beide(f"davon Quote {a:.2f} bis {'unter %.2f' % b if b else 'offen'}", G, lambda z, a=a, b=b: er.r2(z, q_min=a, q_max=b))
    for p in (1.80, 2.20, 2.50):
        beide(f"zum Vergleich PPG auswärts ≥ {p:.2f}", G, lambda z, p=p: er.r2(z, ppg=p))
    beide("zum Vergleich: ohne die Widerspruchs-Festlegung (auch Spiele, in denen Regel 1 das Heimteam anzeigt)", G, lambda z: er.r2(z, allein=False))
    beide("zum Vergleich: nur die Spiele mit Widerspruch (beide Teams stark, beide Quoten ≥ 1,80)", G, lambda z: er.r2(z, allein=False), er.widerspruch)
    beide("zum Vergleich: starkes Auswärtsteam OHNE Quoten-Grenze (jede Quote)", G, lambda z: er.r2(z, q_min=1.01))
    beide("zum Vergleich blind: Auswärtssieg in jedem Spiel mit Quote ≥ 1,80", G, lambda z: blind(z, "odds_ft_2", lambda h, a: a > h, er.Q_SIEG, H1X2))
    je_saison("Regel 2", G, er.r2)
    liga_auswahl("Regel 2", G, er.r2)

    P("\n### 3 · Regel 3 – Beide treffen, Suche (BTTS-Rang ≥ 65 %, Quote ≥ 1,60)")
    P("PDF „Match Search“: „… all games that has a BTTS ranking of 65% or more … where the odds are 1.60 or more.“ "
      "PDF „Betting on BTTS“: Beispiel Brechin – Raith Rovers, BTTS-Rang 75 %, Quote 1,91 („Incredible really“).")
    beide("Regel wie festgelegt", G, er.r3)
    for a, b in ((0.65, 0.75), (0.75, 0.85), (0.85, None)):
        beide(f"davon BTTS-Rang {100 * a:.0f} bis {'unter %.0f' % (100 * b) if b else '100'} %", G, lambda z, a=a, b=b: er.r3(z, rang=a, rang_max=b))
    for q in (1.80, 1.90, 2.00):
        beide(f"zum Vergleich Quote ≥ {q:.2f}", G, lambda z, q=q: er.r3(z, q_min=q))
    beide("wie das Beispiel des PDFs: BTTS-Rang ≥ 75 % und Quote ≥ 1,90", G, lambda z: er.r3(z, rang=0.75, q_min=1.90))
    beide("zum Vergleich: BTTS-Rang ≥ 65 % OHNE Quoten-Grenze", G, lambda z: er.r3(z, q_min=1.01))
    beide("zum Vergleich blind: Beide treffen – Ja in jedem Spiel mit Quote ≥ 1,60", G, lambda z: blind(z, "odds_btts_yes", lambda h, a: h > 0 and a > 0, er.Q_BTTS, HB))
    beide("zum Vergleich blind: Beide treffen – Ja in jedem Spiel mit Quote ≥ 1,80", G, lambda z: blind(z, "odds_btts_yes", lambda h, a: h > 0 and a > 0, 1.80, HB))
    beide("zum Vergleich: BTTS-Rang UNTER 50 % und Quote ≥ 1,60", G, lambda z: blind(z, "odds_btts_yes", lambda h, a: h > 0 and a > 0, er.Q_BTTS, HB), lambda z: z["btts_rang"] < 0.5)
    je_saison("Regel 3", G, er.r3)
    liga_auswahl("Regel 3", G, er.r3)

    P("\n### 4 · Regel 4 – Beide treffen, Prüfliste (PDF „Betting on BTTS“)")
    P("BTTS-Rang ≥ 65 % und Quote ≥ 1,80, dazu Schritt für Schritt die Punkte der Prüfliste:")
    namen = ["nur BTTS-Rang ≥ 65 % und Quote ≥ 1,80"] + [f"+ {n}" for n, _ in er.pruefliste(G[0])]
    for i, n in enumerate(namen):
        beide(n + (" = Regel 4 wie festgelegt" if i == len(namen) - 1 else ""), G, lambda z, i=i: er.r4(z, punkte=i))
    beide("zum Vergleich: Prüfliste ohne BTTS-Rang und ohne Quoten-Grenze (alle sieben Punkte erfüllt)", G,
          lambda z: blind(z, "odds_btts_yes", lambda h, a: h > 0 and a > 0, 1.01, HB), lambda z: all(ok for _, ok in er.pruefliste(z)))
    beide("zum Vergleich: nur „beide kassieren ≥ 1,50“, Quote ≥ 1,80", G,
          lambda z: blind(z, "odds_btts_yes", lambda h, a: h > 0 and a > 0, er.Q_BTTS_LISTE, HB), lambda z: min(z["gegen"]) >= er.GEGENTORE - er.EPS)
    w4 = [x for x in (er.r4(z) for z in G) if x]
    P("- **Regel 4 wie festgelegt, A und B zusammen**")
    P(zeile("2020/21–2026/27", w4))
    P(f"  - das sind {len(w4)} Wetten in {len(G)} Spielen – rund {len(w4) / 6.4:.0f} im Jahr über alle 46 Ligen")
    je_saison("Regel 4", G, er.r4)

    P("\n### 5 · Regel 5 – Tore satt (AVG Goals ≥ 3,50, Quote Über 2,5 ≥ 1,85)")
    P("PDF „Match Search“: „In many cases, we have found games with 3.50+ goals on average where the odds are ~1.90 for Over 2.5 Goals.“")
    beide("Regel wie festgelegt", G, er.r5)
    for a in (3.00, 3.25, 4.00):
        beide(f"zum Vergleich AVG Goals ≥ {a:.2f}", G, lambda z, a=a: er.r5(z, avg=a))
    for q in (1.70, 1.90, 2.00):
        beide(f"zum Vergleich Quote ≥ {q:.2f}", G, lambda z, q=q: er.r5(z, q_min=q))
    beide("zum Vergleich: AVG Goals ≥ 3,50 OHNE Quoten-Grenze", G, lambda z: er.r5(z, q_min=1.01))
    beide("zum Vergleich blind: Über 2,5 in jedem Spiel mit Quote ≥ 1,85", G, lambda z: blind(z, "odds_ft_over25", lambda h, a: h + a > 2, er.Q_UEBER, H25))
    je_saison("Regel 5", G, er.r5)
    liga_auswahl("Regel 5", G, er.r5)

    P("\n### 6 · Der fünfte Schnellfilter „Low-Scoring Games“ (das PDF nennt dazu keine Regel – nur zur Ansicht)")
    for a in (2.00, 2.25):
        beide(f"AVG Goals ≤ {a:.2f} und Quote Unter 2,5 ≥ 1,85", G, lambda z: blind(z, "odds_ft_under25", lambda h, a: h + a < 3, er.Q_UEBER, tuple(reversed(H25))),
              lambda z, a=a: z["avg_tore"] <= a + er.EPS)
    beide("zum Vergleich blind: Unter 2,5 in jedem Spiel mit Quote ≥ 1,85", G, lambda z: blind(z, "odds_ft_under25", lambda h, a: h + a < 3, er.Q_UEBER, tuple(reversed(H25))))

    P("\n### 7 · Weiß die Zahl der Seite etwas, das die Quote nicht weiß?")
    P("Je Gruppe der Seiten-Zahl: wie oft es eintraf, was der Markt (Quote ohne Marge) sagte, und die Lücke. Alle Spiele mit Quote, ohne Quoten-Grenze.")
    for titel, wert, feld, treffer, gruppe, grenzen, fmt in (
            ("Heimsieg nach PPG daheim", lambda z: z["ppg"][0], "odds_ft_1", lambda h, a: h > a, H1X2, (0, 1.0, 1.5, 2.0, 2.5, 3.01), "{:.2f}"),
            ("Auswärtssieg nach PPG auswärts", lambda z: z["ppg"][1], "odds_ft_2", lambda h, a: a > h, H1X2, (0, 1.0, 1.5, 2.0, 2.5, 3.01), "{:.2f}"),
            ("Beide treffen nach BTTS-Rang", lambda z: z["btts_rang"], "odds_btts_yes", lambda h, a: h > 0 and a > 0, HB, (0, 0.35, 0.5, 0.65, 0.75, 1.01), "{:.0%}"),
            ("Über 2,5 nach AVG Goals", lambda z: z["avg_tore"], "odds_ft_over25", lambda h, a: h + a > 2, H25, (0, 2.0, 2.5, 3.0, 3.5, 99), "{:.2f}")):
        P(f"- **{titel}**")
        for lo, hi in zip(grenzen, grenzen[1:]):
            for per, name in PER:
                w = [x for x in (blind(z, feld, treffer, 1.01, gruppe) for z in G if z["per"] == per and lo - er.EPS <= wert(z) < hi - er.EPS) if x]
                bis = "und mehr" if hi > 50 else f"bis {fmt.format(3.0)}" if hi == 3.01 else f"bis {fmt.format(1.0)}" if hi == 1.01 else f"bis unter {fmt.format(hi)}"
                P(zeile(f"{fmt.format(lo)} {bis} · {name}", w))

    P("\n### 8 · Mehrere Regeln im selben Spiel")
    def mehrfach(z):
        t = [r for r in (1, 2, 3, 5) if er.REGELN[r](z)]
        return t
    for per, name in PER:
        c = collections.Counter(len(mehrfach(z)) for z in G if z["per"] == per)
        P(f"- {name}: Spiele mit 0 / 1 / 2 / 3 Regeln (1, 2, 3, 5): {c[0]} / {c[1]} / {c[2]} / {c[3]}")
    beide("Regel 3 und Regel 5 im selben Spiel – Wette Beide treffen", G, er.r3, lambda z: er.r5(z))
    beide("Regel 3 und Regel 5 im selben Spiel – Wette Über 2,5", G, er.r5, lambda z: er.r3(z))

    P("\n### 9 · Version 2.0 – Regel A und Regel B mit den Funktionen der Tagesliste (drei Zeiträume wie in der Verbesserungssuche)")
    P("Gegenrechnung zu `e_suche.py` Teil 4: zwei getrennt geschriebene Rechnungen müssen dieselben Wetten finden.")
    drei = (("A1 2020/21–2022/23", (0, 1, 2)), ("A2 2023/24–2024/25", (3, 4)), ("B 2025/26–2026/27", (5, 6)), ("zusammen", tuple(range(7))))
    for titel, f in (("Regel A · Beide treffen (Kern): BTTS-Rang ≥ 65 %, schwächerer Angriff xG ≥ 1,20, Quote ≥ 1,80", er.rA),
                     ("Regel B · Starkes Heimteam mit echter Stärke: PPG daheim ≥ 2,00, xG-Differenz > 0, Quote ≥ 1,80", er.rB),
                     ("Beobachtung · Regel 1 ohne echte Stärke", er.BEOBACHTUNG["1"]), ("Beobachtung · Regel 2", er.BEOBACHTUNG["2"]),
                     ("Beobachtung · Regel 3 ohne Kern-Bedingung", er.BEOBACHTUNG["3"]), ("Beobachtung · Regel 5", er.BEOBACHTUNG["5"])):
        P(f"- **{titel}**")
        for name, saisons in drei:
            P(zeile(name, [x for x in (f(z) for z in G if z["m"]["saison"] in saisons) if x]))


if __name__ == "__main__":
    main()
