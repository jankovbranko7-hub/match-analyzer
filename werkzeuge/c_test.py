#!/usr/bin/env python3
"""System C – Prüfung an alten Spielen: Ist die Rechnung besser als der Markt, und lohnt sich eine Spielregel?

Aufbau (damit nichts schöngerechnet wird):
  - Anlauf 2021/22 (nur zum Einschwingen der Teamstärken, nicht gewertet)
  - Einstellen auf 2022/23–2024/25 (Festwerte, Gewicht der Rechnung, Spielregel)
  - Nachprüfen auf 2025/26 und 2026/27 (bis heute) – diese Spiele hat die Einstellung nie gesehen.

Aufruf:  python3 -I werkzeuge/c_test.py --cache <Ordner> [--suche]
  --suche  sucht die Festwerte des Modells neu (nur auf den Einstell-Spielzeiten) und gibt sie aus.
"""
import argparse
import math
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c_modell as cm  # noqa: E402

GRUPPEN = (("Heimsieg", "Remis", "Auswärtssieg"), ("Über 2,5", "Unter 2,5"), ("Beide treffen – Ja", "Beide treffen – Nein"))
EIN, NACH = (1, 2, 3), (4, 5)


def logverlust(zeilen, quelle):
    """Mittlerer Log-Verlust über die drei Marktgruppen (kleiner = besser)."""
    s = n = 0
    for z in zeilen:
        p = quelle(z)
        if p is None:
            continue
        for g in GRUPPEN:
            s -= math.log(max(1e-9, sum(p[k] for k in g if z["y"][k])))
        n += 1
    return s / max(1, n)


def wetten(zeilen, quelle, schwelle, maerkte=cm.MAERKTE, hoechst=None):
    """Spielt je Spiel jeden Markt, bei dem Wahrscheinlichkeit × Quote − 1 ≥ Schwelle. Gibt Liste der Gewinne (Einsatz 1)."""
    out = []
    for z in zeilen:
        p = quelle(z)
        if p is None or z["markt"] is None:
            continue
        for k in maerkte:
            q = z["m"]["q"][k]
            if q <= 1 or (hoechst and q > hoechst):
                continue
            if p[k] * q - 1 >= schwelle:
                out.append((q - 1) if z["y"][k] else -1.0)
    return out


def ertrag(g):
    if not g:
        return "– (0 Wetten)"
    n = len(g); m = sum(g) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in g) / n)
    return f"{100 * m:+.1f} % je Einsatz ({n} Wetten, Treffer {100 * sum(x > 0 for x in g) / n:.0f} %; ±{200 * sd / math.sqrt(n):.1f})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--suche", action="store_true")
    arg = ap.parse_args()
    sp = cm.alle_spiele(arg.cache)
    par = dict(cm.FEST)
    P = print

    if arg.suche:
        raster = dict(k=[0.02, 0.03, 0.04, 0.05, 0.07, 0.10], wxg=[0.0, 0.3, 0.5, 0.6, 0.7, 0.85, 1.0],
                      schrumpf=[0.6, 0.7, 0.8, 0.85, 0.9, 1.0], delta=[0.0, 0.1, 0.2, 0.3, 0.4], rho=[0.0, -0.03, -0.05, -0.08, -0.12])
        def guete(p):
            z, _ = cm.durchlauf(sp, **p)
            return logverlust([x for x in z if x["m"]["saison"] in EIN], lambda x: x["p"])
        best = guete(par)
        for runde in range(2):
            for name, werte in raster.items():
                for w in werte:
                    v = guete({**par, name: w})
                    if v < best - 1e-7:
                        best, par = v, {**par, name: w}
            P(f"Runde {runde + 1}: {par} · Log-Verlust (Einstellen) {best:.5f}")
        P("→ diese Werte in c_modell.FEST eintragen, wenn sie von dort abweichen.")

    zeilen, _ = cm.durchlauf(sp, **par)
    zeilen = [z for z in zeilen if z["markt"] is not None]
    ein = [z for z in zeilen if z["m"]["saison"] in EIN]
    nach = [z for z in zeilen if z["m"]["saison"] in NACH]
    P(f"## System C – Prüfung · Festwerte {par}")
    P(f"- Spiele mit Quoten: Einstellen (2022/23–2024/25) {len(ein)} · Nachprüfen (2025/26 und 2026/27 bis heute) {len(nach)}")

    P("\n### 1 · Wer sagt besser vorher – Rechnung oder Markt? (Log-Verlust über alle drei Marktgruppen, kleiner = besser)")
    basis = {}
    for name, teil in (("Einstellen", ein), ("Nachprüfen", nach)):
        n = len(teil)
        gw = {k: sum(z["y"][k] for z in teil) / n for g in GRUPPEN for k in g}
        basis[name] = gw
        P(f"- {name}: Grundwerte {logverlust(teil, lambda z: gw):.4f} · Rechnung {logverlust(teil, lambda z: z['p']):.4f} · "
          f"Markt {logverlust(teil, lambda z: z['markt']):.4f} (Markt einfach umgerechnet {logverlust(teil, lambda z: z['markt_einfach']):.4f})")

    P("\n### 2 · Weiß die Rechnung etwas, das der Markt nicht weiß? (Gewicht der Rechnung neben dem Markt)")
    beste = min((logverlust(ein, lambda z, w=w: cm.mischen(z["p"], z["markt"], w)), w) for w in [i / 20 for i in range(0, 21)])
    w = beste[1]
    P(f"- bestes Gewicht der Rechnung auf den Einstell-Spielzeiten: **{w:.2f}** (0 = nur Markt, 1 = nur Rechnung)")
    for name, teil in (("Einstellen", ein), ("Nachprüfen", nach)):
        P(f"- {name}: Markt allein {logverlust(teil, lambda z: z['markt']):.4f} · Mischung {logverlust(teil, lambda z: cm.mischen(z['p'], z['markt'], w)):.4f}")

    P("\n### 3 · Blind spielen (jeden Markt in jedem Spiel, Einsatz 1) – zeigt die Marge und wo sie am größten ist")
    def blind(teil, k, lo, hi):
        return [((z["m"]["q"][k] - 1) if z["y"][k] else -1.0) for z in teil if lo <= z["m"]["q"][k] < hi]
    for k in cm.MAERKTE + ("Remis",):
        P(f"- {k}: " + ertrag(blind(zeilen, k, 1.01, 99)))
    P("- nach Quote (alle sieben Märkte zusammen):")
    for lo, hi in ((1.01, 1.4), (1.4, 1.7), (1.7, 2.0), (2.0, 2.5), (2.5, 3.5), (3.5, 6.0), (6.0, 99)):
        g = [x for k in cm.MAERKTE + ("Remis",) for x in blind(zeilen, k, lo, hi)]
        P(f"  - Quote {lo:.2f}–{hi:.2f}: " + ertrag(g))

    P("\n### 4 · Spielregel „nur wenn die Rechnung einen Vorteil sieht“ (Wahrscheinlichkeit × Quote − 1 ≥ Schwelle)")
    for titel, quelle in (("Rechnung allein", lambda z: z["p"]), (f"Mischung (Gewicht {w:.2f})", lambda z: cm.mischen(z["p"], z["markt"], w))):
        P(f"- **{titel}**")
        for s in (0.00, 0.03, 0.05, 0.08, 0.12, 0.20):
            P(f"  - Schwelle {100 * s:.0f} %: Einstellen {ertrag(wetten(ein, quelle, s))} · Nachprüfen {ertrag(wetten(nach, quelle, s))}")
    P("- **Rechnung allein, je Markt (Schwelle 5 %)**")
    for k in cm.MAERKTE:
        P(f"  - {k}: Einstellen {ertrag(wetten(ein, lambda z: z['p'], 0.05, (k,)))} · Nachprüfen {ertrag(wetten(nach, lambda z: z['p'], 0.05, (k,)))}")
    P("- **Rechnung allein, nur Quoten bis 2,50 (Schwelle 5 %)**")
    P(f"  - Einstellen {ertrag(wetten(ein, lambda z: z['p'], 0.05, hoechst=2.5))} · Nachprüfen {ertrag(wetten(nach, lambda z: z['p'], 0.05, hoechst=2.5))}")

    P("\n### 5 · Stimmen die Wahrscheinlichkeiten? (alle gewerteten Spiele; Spanne der genannten Wahrscheinlichkeit → eingetroffen)")
    for titel, quelle in (("Markt (Potenz-Umrechnung)", lambda z: z["markt"]), ("Markt einfach umgerechnet", lambda z: z["markt_einfach"]),
                          ("Rechnung", lambda z: z["p"])):
        P(f"- **{titel}**")
        for k in cm.MAERKTE:
            teile = []
            for lo, hi in ((0.3, 0.4), (0.4, 0.5), (0.5, 0.6), (0.6, 0.7), (0.7, 0.8), (0.8, 1.01)):
                sub = [z for z in zeilen if lo <= quelle(z)[k] < hi]
                if len(sub) >= 30:
                    teile.append(f"{int(lo * 100)}–{int(min(hi, 1) * 100)} %: {100 * sum(z['y'][k] for z in sub) / len(sub):.0f} % ({len(sub)})")
            P(f"  - {k}: " + " · ".join(teile))

    P("\n### 6 · Trefferliste: der Ausgang, den der Markt am wahrscheinlichsten nennt (ohne Remis) – Treffer und Ertrag")
    for lo, hi in ((0.50, 0.55), (0.55, 0.60), (0.60, 0.65), (0.65, 0.70), (0.70, 0.75), (0.75, 0.80), (0.80, 1.01)):
        g = []
        for z in zeilen:
            k = max(cm.MAERKTE, key=lambda k: z["markt"][k])
            if lo <= z["markt"][k] < hi:
                g.append((z["m"]["q"][k] - 1) if z["y"][k] else -1.0)
        P(f"- Markt nennt {int(lo * 100)}–{int(min(hi, 1) * 100)} %: " + ertrag(g))

    P("\n### 7 · Stufen von System C (Einstellen | Nachprüfen)")
    P("„Preis“ = Markt-Wahrscheinlichkeit × Quote − 1: was ein Einsatz im Schnitt bringt, wenn der Markt recht hat (0 = fairer Preis).")
    def band(teil, lo, hi, maerkte, plo=-9, phi=9):
        return [((z["m"]["q"][k] - 1) if z["y"][k] else -1.0) for z in teil for k in maerkte
                if lo <= z["markt"][k] < hi and plo <= z["markt"][k] * z["m"]["q"][k] - 1 < phi]
    sieg, tore = ("Heimsieg", "Auswärtssieg"), ("Über 2,5", "Unter 2,5", "Beide treffen – Ja", "Beide treffen – Nein")
    P(f"- **Stufe A** – Sieg-Markt, Markt ab 75 %, Preis ab −2 %: {ertrag(band(ein, 0.75, 9, sieg, -0.02))} | {ertrag(band(nach, 0.75, 9, sieg, -0.02))}")
    P(f"- **Stufe B** – Sieg-Markt, Markt ab 75 %, Preis unter −2 %: {ertrag(band(ein, 0.75, 9, sieg, -9, -0.02))} | {ertrag(band(nach, 0.75, 9, sieg, -9, -0.02))}")
    P("- zum Vergleich, alles Stufe C:")
    for lo, hi in ((0.50, 0.65), (0.65, 0.70), (0.70, 0.75)):
        P(f"  - Sieg-Markt, Markt {int(lo * 100)}–{int(hi * 100)} %: {ertrag(band(ein, lo, hi, sieg))} | {ertrag(band(nach, lo, hi, sieg))}")
    P(f"  - Sieg-Markt, Markt unter 50 %: {ertrag(band(ein, 0, 0.50, sieg))} | {ertrag(band(nach, 0, 0.50, sieg))}")
    for lo, hi in ((0.50, 0.65), (0.65, 0.75), (0.75, 9)):
        P(f"  - Tor-Markt, Markt {int(lo * 100)}–{int(min(hi, 1) * 100)} %: {ertrag(band(ein, lo, hi, tore))} | {ertrag(band(nach, lo, hi, tore))}")
    def stufe(z):
        k = max(sieg, key=lambda k: z["markt"][k])
        return "übrige" if z["markt"][k] < 0.75 else "Stufe A" if z["markt"][k] * z["m"]["q"][k] - 1 >= -0.02 else "Stufe B"
    lauf = [stufe(z) for z in zeilen if z["m"]["saison"] == 5]
    P("- Häufigkeit in der laufenden Spielzeit 2026/27 (Spiele mit Quoten): " + " · ".join(f"{s} {lauf.count(s)}" for s in ("Stufe A", "Stufe B", "übrige")))

    P("\n### 8 · Wo Rechnung und Markt auseinanderliegen: Wer hat recht? (Sieg-Märkte, alle gewerteten Spiele)")
    for lo, hi, titel in ((0.05, 0.10, "Rechnung 5–10 Punkte über dem Markt"), (0.10, 1, "Rechnung mehr als 10 Punkte über dem Markt"),
                          (-0.10, -0.05, "Rechnung 5–10 Punkte unter dem Markt"), (-1, -0.10, "Rechnung mehr als 10 Punkte unter dem Markt")):
        sub = [(z, k) for z in zeilen for k in sieg if lo <= z["p"][k] - z["markt"][k] < hi]
        n = len(sub)
        P(f"- {titel}: {n} Fälle · Rechnung im Mittel {100 * sum(z['p'][k] for z, k in sub) / n:.0f} % · Markt {100 * sum(z['markt'][k] for z, k in sub) / n:.0f} %"
          f" · eingetroffen {100 * sum(z['y'][k] for z, k in sub) / n:.0f} %")


if __name__ == "__main__":
    sys.exit(main())
