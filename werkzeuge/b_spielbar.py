#!/usr/bin/env python3
"""Was kosten die vier Märkte, die seit Version 1.7.3 noch gespielt werden – Heimsieg, Auswärtssieg, Über 2,5, Unter 2,5 –,
wenn die Zahlen-Seite des Systems sie trägt? Prüfung an alten Spielen, 30.11.2026 (Auftrag des Nutzers: tiefer graben).

Nachbau der Zahlen-Seite aus `REGELN-KURZ.md` (Schritt 4b, 5, 6, 8) – ohne Teamnews, Lage, Gegenangaben und Kontrolle:
  - Sieg-Markt „zum Tipp“: Bausteine (a) Punkte je Spiel, (b) xG-Differenz je Spiel, (c) Tordifferenz je Spiel der Saison zeigen
    **alle** zu diesem Team, und der Spielort (Heimteam daheim gegen Gast auswärts, Punkte je Spiel) zeigt nicht zum anderen.
    Das System kennt keine Schwellen („deutlich“, im Zweifel „keinem“); hier drei Stufen zum Vergleich: jeder der drei Abstände
    mindestens 0,25 / 0,50 / 0,75 je Spiel. Baustein (d) Gegnerstärke der letzten 6 fehlt (nicht nachbaubar).
    Spielort „zum anderen“: Abstand der Punkte je Spiel am Spielort mindestens 0,5 gegen das Team.
  - Über 2,5 / Unter 2,5: Tor-Sätze T1 und T2 wie in `b_torsaetze.py`.
  - Feste Unter-Gegenangabe und Favoriten-Bedingung (Über 2,5): „mehrfach 3+ eigene Tore in den letzten 6“ – hier aus den
    letzten 6 **Ligaspielen** (Pokal- und Europapokalspiele führt der Cache nicht).

**Vermutungen, festgelegt vor dem Lauf** (ein Befund zählt nur, wenn er in allen drei Zeiträumen in dieselbe Richtung zeigt):
  H1  Der Favorit daheim ist billiger als der Favorit auswärts (Verbesserungssuche 28.11., Vorschlag 5 – dort 12 Ligen).
  H2  Je deutlicher die drei Bausteine, desto billiger der Sieg-Tipp.
  H3  Spät in der Saison (beide Teams 20+ Spiele) trägt die Zahlen-Seite besser als früh (unter 10).
  H4  Zeigt auch der Spielort zum Favoriten, ist der Sieg-Tipp billiger.
  H5  Über 2,5 ist besser, wenn T1 **und** T2 „viele Chancen“ lauten, als wenn nur T1 es tut.
  H6  Die feste Unter-Gegenangabe (ein Team mehrfach 3+ Tore) macht Unter 2,5 schlechter.
  H7  Über 2,5 beim klaren Favoriten ist mit der Favoriten-Bedingung besser als ohne.
  H8  Ballbesitz-Duell (Summe der Saison-Ballbesitzwerte ab 112 %) → Über 2,5 trifft öfter, als der Markt sagt (Fund vom 29.11.).
  H9  Schüsse aufs Tor bestätigen den Favoriten (Abstand „für minus gegen“ mindestens 1,0 je Spiel) → billiger.

Daten und Kennzahlen wie `b_torsaetze.py` (Cache im Format von `e_daten.py`, Branch `system-e`; drei Zeiträume A1 | A2 | B).
Aufruf:  python3 -I werkzeuge/b_spielbar.py --cache <Ordner>
Ändert keine Regel. Quoten nur in dieser Prüfung – nicht für die Tippwahl.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b_torsaetze as bt  # noqa: E402

P = print
bt.MAERKTE.update({
    "Heimsieg": (("odds_ft_1", "odds_ft_x", "odds_ft_2"), 0, lambda h, a: h > a),
    "Auswärtssieg": (("odds_ft_1", "odds_ft_x", "odds_ft_2"), 2, lambda h, a: h < a),
})
STUFEN = (0.25, 0.50, 0.75)


def heim(z, s):
    return all(x >= s for x in z["d"]) and z["ort"] > -0.5


def gast(z, s):
    return all(x <= -s for x in z["d"]) and z["ort"] < 0.5


def ueber(z):
    return z["t1"] == "viele" and z["t2"] != "wenige"


def unter(z):
    return z["t1"] == "wenige" and z["t2"] != "viele"


def zeile(titel, Z, name, filt):
    """Eine Zeile: A1 | A2 | B | zusammen – je Ertrag (Wetten), dazu Lücke zusammen."""
    t = []
    for p in bt.PERN:
        w = bt.wetten(Z, name, filt, p)
        t.append(f"{100 * bt.kennz(w)[5]:+.1f} % ({len(w)})" if len(w) >= 40 else f"– ({len(w)})")
    w = bt.wetten(Z, name, filt)
    if len(w) >= 40:
        n, hit, mk, lu, se, mr, sd = bt.kennz(w)
        ges = f"**{100 * mr:+.1f} %** (±{100 * sd:.1f}; {n}) · Treffer {100 * hit:.1f} % · Markt {100 * mk:.1f} % · Lücke {100 * lu:+.1f} (±{100 * se:.1f}){'*' if abs(lu) > se else ''}"
    else:
        ges = f"– ({len(w)})"
    P(f"- {titel}: {' | '.join(t)} → {ges}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    arg = ap.parse_args()
    Z = bt.zeilen(arg.cache)
    P("## Die vier gespielten Märkte an alten Spielen (Zahlen-Seite des Systems)")
    P(f"- Spiele: {len(Z)} · je Zeile: Ertrag je Einsatz A1 | A2 | B (Zahl der Wetten) → zusammen")

    P("\n### 0 · Blind")
    for name in ("Heimsieg", "Auswärtssieg", "Über 2,5", "Unter 2,5"):
        zeile(name, Z, name, lambda z: True)

    P("\n### 1 · Sieg-Markt, wenn (a), (b), (c) alle zum Team zeigen und der Spielort nicht zum anderen (H1, H2)")
    for s in STUFEN:
        zeile(f"Heimsieg – Abstand je Baustein ≥ {s:.2f}", Z, "Heimsieg", lambda z, s=s: heim(z, s))
        zeile(f"Auswärtssieg – Abstand je Baustein ≥ {s:.2f}", Z, "Auswärtssieg", lambda z, s=s: gast(z, s))
    P("- Gegenprobe – nur zwei von drei Bausteinen zeigen deutlich (≥ 0,50) zum Team, der dritte nicht:")
    zeile("  Heimsieg", Z, "Heimsieg", lambda z: sum(x >= 0.5 for x in z["d"]) == 2 and z["ort"] > -0.5)
    zeile("  Auswärtssieg", Z, "Auswärtssieg", lambda z: sum(x <= -0.5 for x in z["d"]) == 2 and z["ort"] < 0.5)

    P("\n### 2 · Saisonphase (H3) – Abstand ≥ 0,50")
    for lab, f in (("unter 10 Spiele", lambda z: z["n"] < 10), ("10 bis 19 Spiele", lambda z: 10 <= z["n"] < 20), ("20 und mehr", lambda z: z["n"] >= 20)):
        zeile(f"Heimsieg – {lab}", Z, "Heimsieg", lambda z, f=f: heim(z, 0.5) and f(z))
        zeile(f"Auswärtssieg – {lab}", Z, "Auswärtssieg", lambda z, f=f: gast(z, 0.5) and f(z))

    P("\n### 3 · Spielort (H4) – Abstand ≥ 0,50")
    zeile("Heimsieg – Spielort zeigt auch zum Heimteam (≥ 0,5)", Z, "Heimsieg", lambda z: heim(z, 0.5) and z["ort"] >= 0.5)
    zeile("Heimsieg – Spielort zeigt zu keinem", Z, "Heimsieg", lambda z: heim(z, 0.5) and z["ort"] < 0.5)
    zeile("Auswärtssieg – Spielort zeigt auch zum Gast (≤ −0,5)", Z, "Auswärtssieg", lambda z: gast(z, 0.5) and z["ort"] <= -0.5)
    zeile("Auswärtssieg – Spielort zeigt zu keinem", Z, "Auswärtssieg", lambda z: gast(z, 0.5) and z["ort"] > -0.5)
    zeile("Auswärtssieg – ohne Spielort-Probe (Spielort zeigt zum Heimteam)", Z, "Auswärtssieg", lambda z: all(x <= -0.5 for x in z["d"]) and z["ort"] >= 0.5)

    P("\n### 4 · Schüsse aufs Tor bestätigen (H9) – Abstand ≥ 0,50")
    zeile("Heimsieg – Schüsse aufs Tor (für minus gegen) ≥ 1,0 besser", Z, "Heimsieg", lambda z: heim(z, 0.5) and z["sd"] >= 1.0)
    zeile("Heimsieg – Schüsse bestätigen nicht", Z, "Heimsieg", lambda z: heim(z, 0.5) and z["sd"] < 1.0)
    zeile("Auswärtssieg – Schüsse aufs Tor ≥ 1,0 besser", Z, "Auswärtssieg", lambda z: gast(z, 0.5) and z["sd"] <= -1.0)
    zeile("Auswärtssieg – Schüsse bestätigen nicht", Z, "Auswärtssieg", lambda z: gast(z, 0.5) and z["sd"] > -1.0)

    P("\n### 5 · Fünf große Ligen und die übrigen – Abstand ≥ 0,50")
    zeile("Heimsieg – fünf große Ligen", Z, "Heimsieg", lambda z: heim(z, 0.5) and z["gross"])
    zeile("Heimsieg – übrige Ligen", Z, "Heimsieg", lambda z: heim(z, 0.5) and not z["gross"])
    zeile("Auswärtssieg – fünf große Ligen", Z, "Auswärtssieg", lambda z: gast(z, 0.5) and z["gross"])
    zeile("Auswärtssieg – übrige Ligen", Z, "Auswärtssieg", lambda z: gast(z, 0.5) and not z["gross"])

    P("\n### 6 · Über 2,5 und Unter 2,5 (H5–H8)")
    zeile("Über 2,5 – T1 „viele“, T2 nicht „wenige“ (Regel)", Z, "Über 2,5", ueber)
    zeile("Über 2,5 – T1 und T2 „viele“", Z, "Über 2,5", lambda z: z["t1"] == "viele" and z["t2"] == "viele")
    zeile("Über 2,5 – nur T1 „viele“ (T2 „keinem“)", Z, "Über 2,5", lambda z: z["t1"] == "viele" and z["t2"] is None)
    zeile("Über 2,5 – nur T2 „viele“ (T1 „keinem“; trägt nach der Regel nicht)", Z, "Über 2,5", lambda z: z["t2"] == "viele" and z["t1"] is None)
    zeile("Unter 2,5 – T1 „wenige“, T2 nicht „viele“ (Regel)", Z, "Unter 2,5", unter)
    zeile("Unter 2,5 – T1 und T2 „wenige“", Z, "Unter 2,5", lambda z: z["t1"] == "wenige" and z["t2"] == "wenige")
    zeile("Unter 2,5 – nur T1 „wenige“", Z, "Unter 2,5", lambda z: z["t1"] == "wenige" and z["t2"] is None)
    zeile("Unter 2,5 – nur T2 „wenige“ (trägt nach der Regel nicht)", Z, "Unter 2,5", lambda z: z["t2"] == "wenige" and z["t1"] is None)
    P("- Feste Unter-Gegenangabe (H6):")
    zeile("  Unter 2,5 (Regel) – kein Team mehrfach 3+ Tore in den letzten 6", Z, "Unter 2,5", lambda z: unter(z) and z["dreiH"] < 2 and z["dreiA"] < 2)
    zeile("  Unter 2,5 (Regel) – ein Team mehrfach 3+ Tore", Z, "Unter 2,5", lambda z: unter(z) and (z["dreiH"] >= 2 or z["dreiA"] >= 2))
    zeile("  Unter 2,5 blind – kein Team mehrfach 3+ Tore", Z, "Unter 2,5", lambda z: z["dreiH"] < 2 and z["dreiA"] < 2)
    zeile("  Unter 2,5 blind – ein Team mehrfach 3+ Tore", Z, "Unter 2,5", lambda z: z["dreiH"] >= 2 or z["dreiA"] >= 2)
    P("- Favoriten-Bedingung (H7; „klarer Favorit“ = Sieg-Seite mit Abstand ≥ 0,50):")
    favH, favA = (lambda z: heim(z, 0.5)), (lambda z: gast(z, 0.5))
    zeile("  Über 2,5 beim klaren Favoriten – Favorit mehrfach 3+ Tore", Z, "Über 2,5",
          lambda z: (favH(z) and z["dreiH"] >= 2) or (favA(z) and z["dreiA"] >= 2))
    zeile("  Über 2,5 beim klaren Favoriten – Bedingung nicht erfüllt", Z, "Über 2,5",
          lambda z: (favH(z) and z["dreiH"] < 2) or (favA(z) and z["dreiA"] < 2))
    zeile("  Über 2,5 (Regel) ohne klaren Favoriten", Z, "Über 2,5", lambda z: ueber(z) and not favH(z) and not favA(z))
    zeile("  Über 2,5 (Regel) mit klarem Favoriten und erfüllter Bedingung", Z, "Über 2,5",
          lambda z: ueber(z) and ((favH(z) and z["dreiH"] >= 2) or (favA(z) and z["dreiA"] >= 2)))
    P("- Ballbesitz-Duell (H8):")
    zeile("  Über 2,5 – Summe Ballbesitz ≥ 112 %", Z, "Über 2,5", lambda z: z["bes"] is not None and z["bes"] >= 112)
    zeile("  Über 2,5 (Regel) und Summe Ballbesitz ≥ 105 %", Z, "Über 2,5", lambda z: ueber(z) and z["bes"] is not None and z["bes"] >= 105)

    P("\n### 7 · Je Spielzeit (2020/21 … 2026/27): Ertrag (Wetten)")
    for titel, name, f in (("Heimsieg ≥ 0,50", "Heimsieg", lambda z: heim(z, 0.5)), ("Heimsieg ≥ 0,75", "Heimsieg", lambda z: heim(z, 0.75)),
                           ("Auswärtssieg ≥ 0,50", "Auswärtssieg", lambda z: gast(z, 0.5)), ("Auswärtssieg ≥ 0,75", "Auswärtssieg", lambda z: gast(z, 0.75)),
                           ("Über 2,5 (Regel)", "Über 2,5", ueber), ("Unter 2,5 (Regel)", "Unter 2,5", unter)):
        t = []
        for s in range(7):
            w = bt.wetten([x for x in Z if x["m"]["saison"] == s], name, f)
            t.append(f"{100 * bt.kennz(w)[5]:+.1f} % ({len(w)})" if len(w) >= 40 else f"– ({len(w)})")
        P(f"- {titel}: " + " · ".join(t))

    P("\n### 8 · Wo liegen diese Tipps im Markt? Sieg-Tipps (Abstand ≥ 0,50) nach Markt-Wahrscheinlichkeit")
    for lab, lo, hi in (("unter 50 %", 0, 0.5), ("50–60 %", 0.5, 0.6), ("60–70 %", 0.6, 0.7), ("70–80 %", 0.7, 0.8), ("80 % und mehr", 0.8, 1.01)):
        zeile(f"Heimsieg – Markt {lab}", Z, "Heimsieg", lambda z, lo=lo, hi=hi: heim(z, 0.5) and lo <= (bt.markt(z, "Heimsieg") or (0, -1))[1] < hi)
    for lab, lo, hi in (("unter 50 %", 0, 0.5), ("50–60 %", 0.5, 0.6), ("60–70 %", 0.6, 0.7), ("70 % und mehr", 0.7, 1.01)):
        zeile(f"Auswärtssieg – Markt {lab}", Z, "Auswärtssieg", lambda z, lo=lo, hi=hi: gast(z, 0.5) and lo <= (bt.markt(z, "Auswärtssieg") or (0, -1))[1] < hi)

    P("\n### 9 · Je Liga: Heim-Favorit gegen Auswärts-Favorit (Abstand ≥ 0,50; Ligen mit mindestens 60 Wetten je Seite)")
    ligen = sorted({z["m"]["liga"] for z in Z})
    besser, zeilen_l = 0, []
    for L in ligen:
        wh = bt.wetten([z for z in Z if z["m"]["liga"] == L], "Heimsieg", lambda z: heim(z, 0.5))
        wa = bt.wetten([z for z in Z if z["m"]["liga"] == L], "Auswärtssieg", lambda z: gast(z, 0.5))
        if len(wh) < 60 or len(wa) < 60:
            continue
        eh, ea = bt.kennz(wh)[5], bt.kennz(wa)[5]
        besser += eh > ea
        zeilen_l.append(f"{L}: Heim {100 * eh:+.1f} % ({len(wh)}) · Auswärts {100 * ea:+.1f} % ({len(wa)})")
    P(f"- Heim-Favorit billiger als Auswärts-Favorit in **{besser} von {len(zeilen_l)} Ligen**")
    for t in zeilen_l:
        P(f"  - {t}")


if __name__ == "__main__":
    main()
