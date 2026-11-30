#!/usr/bin/env python3
"""System E („Filter-System“) – die Regeln. Grundlage: drei FootyStats-PDFs des Nutzers vom 30.11.2026
(„Match Search“, „Betting on BTTS“, „Match Feed“). Regeln und Festlegungen: `SYSTEM-E.md`.

Tagesliste (`e_tag.py`) und Prüfung an alten Spielen (`e_test.py`) benutzen dieselben Funktionen – beide rechnen also gleich.

Alle Zahlen eines Teams stammen aus den Ligaspielen der laufenden Saison VOR dem Spiel, und zwar – wie auf FootyStats – für das
Heimteam aus seinen Heimspielen und für den Gast aus seinen Auswärtsspielen:
  PPG          Punkte je Spiel am Spielort (die farbigen Kästchen der Spielübersicht)
  BTTS-Rang    Mittel aus „Anteil der Heimspiele des Heimteams, in denen beide trafen“ und demselben Anteil des Gastes auswärts
  Über-2,5-Rang  dasselbe für Spiele mit 3+ Toren
  AVG Goals    Mittel aus „Tore je Heimspiel des Heimteams“ und „Tore je Auswärtsspiel des Gastes“ (beide Teams zusammen)
Dazu seit Version 2.0 aus allen Saisonspielen eines Teams (daheim und auswärts):
  xG, xG gegen   erwartete Tore je Spiel für und gegen das Team · xG-Differenz = xG − xG gegen

VERSION 2.0 (30.11.2026, Wunsch des Nutzers „dein Wissen einsetzen“; Grundlage `system-e/verbesserungssuche-2026-11-30.md`):
  A Beide treffen (Kern)       BTTS-Rang ≥ 65 % (PDF), schwächerer Angriff xG ≥ 1,20 (Wissen), Quote ≥ 1,80 (PDF)  → Beide treffen – Ja
  B Starkes Heimteam, echt     PPG daheim ≥ 2,00, Quote Heimsieg ≥ 1,80 (PDF), xG-Differenz des Heimteams > 0 (Wissen),
                               kein Widerspruch                                                                 → Heimsieg
Nur Beobachtung (wird gemessen, nicht gespielt): die Regeln 1, 2, 3, 5 der Version 1.0, soweit sie nicht A oder B sind.

VERSION 1.0 (bleibt für die Prüfung `e_test.py` und als Beobachtung; „PDF“ = steht so im PDF, „Festlegung“ = das PDF nennt keine Zahl):
  1 Starkes Heimteam        PPG daheim ≥ 2,00 (Festlegung) und Quote Heimsieg ≥ 1,80 (PDF)              → Heimsieg
  2 Starkes Auswärtsteam    PPG auswärts ≥ 2,00 (Festlegung) und Quote Auswärtssieg ≥ 1,80 (PDF)         → Auswärtssieg
  3 Beide treffen – Suche   BTTS-Rang ≥ 65 % (PDF) und Quote „Beide treffen – Ja“ ≥ 1,60 (PDF)           → Beide treffen – Ja
  4 Beide treffen – Prüfliste  BTTS-Rang ≥ 65 %, Über-2,5-Rang ≥ 65 %, Quote ≥ 1,80 (alle PDF), dazu die Prüfliste des
                            BTTS-PDFs: beide kassieren am Spielort ≥ 1,50 Tore je Spiel (PDF: „~1.50“), beide blieben am
                            Spielort in höchstens 20 % der Spiele ohne eigenes Tor und trafen in mindestens 4 der letzten 5
                            Spiele am Spielort (Festlegungen nach dem Beispiel des PDFs)                 → Beide treffen – Ja
  5 Tore satt               AVG Goals ≥ 3,50 (PDF) und Quote Über 2,5 ≥ 1,85 (PDF: „~1.90“)              → Über 2,5
Für alle Regeln: jedes Team mindestens 5 Spiele am Spielort (Festlegung; Filter „Matches Played“ des PDFs).
Widerspruch (Festlegung): Zeigen Regel 1 und Regel 2 im selben Spiel auf beide Sieger, gilt keine der beiden.
"""
MIND_SPIELE = 5
PPG_STARK = 2.00
Q_SIEG = 1.80
BTTS_RANG = 0.65
Q_BTTS = 1.60
Q_BTTS_LISTE = 1.80
O25_RANG = 0.65
GEGENTORE = 1.50
OHNE_TOR = 0.20
LETZTE5 = 4
AVG_TORE = 3.50
Q_UEBER = 1.85
# Version 2.0
Q_KERN = 1.80          # Regel A: Mindestquote „Beide treffen – Ja“
XG_ANGRIFF = 1.20      # Regel A: xG je Spiel des schwächeren Angriffs
MIND_XG = 5            # je Team mindestens so viele Saisonspiele mit xG-Wert
MARGE_MAX = 1.25       # Quotengruppe mit mehr als 25 % Marge gilt als Datenfehler
EPS = 1e-9

NAMEN = {1: "Regel 1 · Starkes Heimteam", 2: "Regel 2 · Starkes Auswärtsteam", 3: "Regel 3 · Beide treffen (Suche)",
         4: "Regel 4 · Beide treffen (Prüfliste)", 5: "Regel 5 · Tore satt"}
WETTE = {1: "Heimsieg", 2: "Auswärtssieg", 3: "Beide treffen – Ja", 4: "Beide treffen – Ja", 5: "Über 2,5",
         "A": "Beide treffen – Ja", "B": "Heimsieg"}
NAMEN.update({"A": "Regel A · Beide treffen (Kern)", "B": "Regel B · Starkes Heimteam mit echter Stärke"})


def ohne_marge(*q):
    """Wahrscheinlichkeiten einer vollständigen Marktgruppe ohne Marge (Potenz-Umrechnung). None, wenn eine Quote fehlt."""
    if any((x or 0) <= 1 for x in q):
        return None
    s = sum(1 / x for x in q)
    if s <= 1:                               # keine Marge (Datenfehler) – einfach normieren
        return [1 / x / s for x in q]
    lo, hi = 0.5, 3.0
    for _ in range(50):
        k = (lo + hi) / 2
        if sum((1 / x) ** k for x in q) > 1:
            lo = k
        else:
            hi = k
    return [(1 / x) ** k for x in q]


def nachtragen(m, H, A):
    """Hängt ein beendetes Spiel an die Saisonlisten beider Teams an (gf = eigene Tore, ga = Gegentore)."""
    gh, ga = m["homeGoalCount"], m["awayGoalCount"]
    xh, xa = m.get("team_a_xg") or 0, m.get("team_b_xg") or 0
    H.append(dict(heim=True, gf=gh, ga=ga, xf=xh, xa=xa))
    A.append(dict(heim=False, gf=ga, ga=gh, xf=xa, xa=xh))


def _anteil(l, f):
    return sum(1 for x in l if f(x)) / len(l)


def _mittel(l, f):
    return sum(f(x) for x in l) / len(l)


def _ppg(l):
    return sum(3 if x["gf"] > x["ga"] else 1 if x["gf"] == x["ga"] else 0 for x in l) / len(l)


def merkmale(m, H, A):
    """Zahlen eines Spiels aus den Saisonspielen beider Teams VOR dem Spiel (H, A = bisherige Ligaspiele der Saison).
    Paare sind immer (Heimteam in seinen Heimspielen, Gast in seinen Auswärtsspielen)."""
    hh, aa = [x for x in H if x["heim"]], [x for x in A if not x["heim"]]
    z = dict(m=m, per="A" if m["saison"] <= 4 else "B", nhh=len(hh), naa=len(aa))
    if m["status"] == "complete":
        z["gh"], z["ga"] = m["homeGoalCount"], m["awayGoalCount"]
    if not hh or not aa:
        return z
    z.update(ppg=(_ppg(hh), _ppg(aa)),
             btts=(_anteil(hh, lambda x: x["gf"] > 0 and x["ga"] > 0), _anteil(aa, lambda x: x["gf"] > 0 and x["ga"] > 0)),
             o25=(_anteil(hh, lambda x: x["gf"] + x["ga"] > 2), _anteil(aa, lambda x: x["gf"] + x["ga"] > 2)),
             avg=(_mittel(hh, lambda x: x["gf"] + x["ga"]), _mittel(aa, lambda x: x["gf"] + x["ga"])),
             tore=(_mittel(hh, lambda x: x["gf"]), _mittel(aa, lambda x: x["gf"])),
             gegen=(_mittel(hh, lambda x: x["ga"]), _mittel(aa, lambda x: x["ga"])),
             ohne=(_anteil(hh, lambda x: x["gf"] == 0), _anteil(aa, lambda x: x["gf"] == 0)),
             l5=(sum(1 for x in hh[-5:] if x["gf"] > 0), sum(1 for x in aa[-5:] if x["gf"] > 0)))
    z["btts_rang"], z["o25_rang"], z["avg_tore"] = sum(z["btts"]) / 2, sum(z["o25"]) / 2, sum(z["avg"]) / 2
    # Version 2.0: xG aus allen Saisonspielen (daheim und auswärts), nur Spiele mit xG-Wert
    Hx, Ax = [x for x in H if x["xf"] > 0 and x["xa"] > 0], [x for x in A if x["xf"] > 0 and x["xa"] > 0]
    z["nx"] = (len(Hx), len(Ax))
    if len(Hx) >= MIND_XG and len(Ax) >= MIND_XG:
        z["xg"] = (_mittel(Hx, lambda x: x["xf"]), _mittel(Ax, lambda x: x["xf"]))          # Angriff Heim, Gast
        z["xg_gegen"] = (_mittel(Hx, lambda x: x["xa"]), _mittel(Ax, lambda x: x["xa"]))
        z["xgd"] = (z["xg"][0] - z["xg_gegen"][0], z["xg"][1] - z["xg_gegen"][1])
    return z


def _genug(z, mind):
    return "ppg" in z and z["nhh"] >= mind and z["naa"] >= mind


def _erg(z, f):
    """Treffer (True/False) bei beendetem Spiel, sonst None."""
    return f(z["gh"], z["ga"]) if "gh" in z else None


# Jede Regel liefert None oder (Treffer oder None, Markt-Wahrscheinlichkeit ohne Marge oder None, Quote, Zahl der Regel).
def _sieg(z, seite, ppg, q_min, q_max, mind):
    """Rohfassung der Regeln 1 (seite 0 = Heim) und 2 (seite 1 = Gast), ohne die Widerspruchs-Festlegung."""
    m = z["m"]
    q = m.get(("odds_ft_1", "odds_ft_2")[seite]) or 0
    if not _genug(z, mind) or z["ppg"][seite] < ppg - EPS or q < q_min - EPS or (q_max and q >= q_max):
        return None
    pm = ohne_marge(m.get("odds_ft_1"), m.get("odds_ft_x"), m.get("odds_ft_2"))
    return (_erg(z, (lambda h, a: h > a) if seite == 0 else (lambda h, a: a > h)), pm[2 * seite] if pm else None, q, z["ppg"][seite])


def widerspruch(z):
    """Beide Teams „stark“ mit Quote ≥ 1,80: Regel 1 und Regel 2 würden im selben Spiel auf beide Sieger zeigen."""
    return bool(_sieg(z, 0, PPG_STARK, Q_SIEG, None, MIND_SPIELE) and _sieg(z, 1, PPG_STARK, Q_SIEG, None, MIND_SPIELE))


def r1(z, ppg=PPG_STARK, q_min=Q_SIEG, q_max=None, mind=MIND_SPIELE, allein=True):
    """`allein` (Festlegung): keine Wette, wenn im selben Spiel auch Regel 2 den Gast anzeigt."""
    x = _sieg(z, 0, ppg, q_min, q_max, mind)
    return None if x and allein and widerspruch(z) else x


def r2(z, ppg=PPG_STARK, q_min=Q_SIEG, q_max=None, mind=MIND_SPIELE, allein=True):
    x = _sieg(z, 1, ppg, q_min, q_max, mind)
    return None if x and allein and widerspruch(z) else x


def r3(z, rang=BTTS_RANG, q_min=Q_BTTS, mind=MIND_SPIELE, rang_max=None):
    m = z["m"]
    q = m.get("odds_btts_yes") or 0
    if not _genug(z, mind) or z["btts_rang"] < rang - EPS or q < q_min - EPS or (rang_max and z["btts_rang"] >= rang_max - EPS):
        return None
    pm = ohne_marge(m.get("odds_btts_yes"), m.get("odds_btts_no"))
    return (_erg(z, lambda h, a: h > 0 and a > 0), pm[0] if pm else None, q, z["btts_rang"])


def pruefliste(z):
    """Die Punkte der Prüfliste des BTTS-PDFs: Liste von (Name, erfüllt)."""
    return [("Über-2,5-Rang ≥ 65 %", z["o25_rang"] >= O25_RANG - EPS),
            ("Heimteam kassiert daheim ≥ 1,50", z["gegen"][0] >= GEGENTORE - EPS),
            ("Gast kassiert auswärts ≥ 1,50", z["gegen"][1] >= GEGENTORE - EPS),
            ("Heimteam daheim höchstens 20 % ohne Tor", z["ohne"][0] <= OHNE_TOR + EPS),
            ("Gast auswärts höchstens 20 % ohne Tor", z["ohne"][1] <= OHNE_TOR + EPS),
            ("Heimteam traf in ≥ 4 der letzten 5 Heimspiele", z["l5"][0] >= LETZTE5),
            ("Gast traf in ≥ 4 der letzten 5 Auswärtsspiele", z["l5"][1] >= LETZTE5)]


def r4(z, q_min=Q_BTTS_LISTE, mind=MIND_SPIELE, punkte=None):
    """`punkte`: nur diese Punkte der Prüfliste verlangen (Zahl 0–7 = die ersten n; None = alle)."""
    x = r3(z, q_min=q_min, mind=mind)
    if not x:
        return None
    liste = pruefliste(z)
    if not all(ok for _, ok in (liste if punkte is None else liste[:punkte])):
        return None
    return x


def r5(z, avg=AVG_TORE, q_min=Q_UEBER, mind=MIND_SPIELE):
    m = z["m"]
    q = m.get("odds_ft_over25") or 0
    if not _genug(z, mind) or z["avg_tore"] < avg - EPS or q < q_min - EPS:
        return None
    pm = ohne_marge(m.get("odds_ft_over25"), m.get("odds_ft_under25"))
    return (_erg(z, lambda h, a: h + a > 2), pm[0] if pm else None, q, z["avg_tore"])


# ---------------------------------------------------------------- Version 2.0
def _gruppe(m, *felder):
    """Markt ohne Marge für eine vollständige, glaubwürdige Quotengruppe – sonst None."""
    q = [m.get(f) or 0 for f in felder]
    pm = ohne_marge(*q)
    return pm if pm and sum(1 / x for x in q) <= MARGE_MAX else None


def rA(z, rang=BTTS_RANG, angriff=XG_ANGRIFF, q_min=Q_KERN, mind=MIND_SPIELE):
    """Kern-Regel: BTTS-Rang hoch, auch der schwächere Angriff erarbeitet sich genug Chancen, und die Quote ist hoch."""
    m = z["m"]
    q = m.get("odds_btts_yes") or 0
    if not _genug(z, mind) or "xg" not in z or z["btts_rang"] < rang - EPS or min(z["xg"]) < angriff - EPS or q < q_min - EPS:
        return None
    pm = _gruppe(m, "odds_btts_yes", "odds_btts_no")
    if not pm:
        return None
    return (_erg(z, lambda h, a: h > 0 and a > 0), pm[0], q, min(z["xg"]))


def rB(z, ppg=PPG_STARK, q_min=Q_SIEG, mind=MIND_SPIELE):
    """Starkes Heimteam (Regel 1), aber nur, wenn die Stärke auch in den Chancen steht: xG-Differenz der Saison > 0."""
    x = r1(z, ppg=ppg, q_min=q_min, mind=mind)
    if not x or "xgd" not in z or z["xgd"][0] <= 0 or not _gruppe(z["m"], "odds_ft_1", "odds_ft_x", "odds_ft_2"):
        return None
    return (x[0], x[1], x[2], z["xgd"][0])


SPIEL = {"A": rA, "B": rB}
# Nur Beobachtung: die Regeln der Version 1.0, soweit sie nicht schon A oder B sind (Regel 4 entfällt – 37 Wetten in 6,5 Jahren).
BEOBACHTUNG = {
    "1": lambda z: None if rB(z) else r1(z),          # starkes Heimteam ohne positive xG-Differenz („Schein-Stärke“) oder ohne xG
    "2": r2,
    "3": lambda z: None if rA(z) else r3(z),
    "5": r5,
}
BEOB_NAMEN = {"1": "Regel 1 ohne echte Stärke (xG-Differenz ≤ 0)", "2": "Regel 2 Starkes Auswärtsteam",
              "3": "Regel 3 Beide treffen ohne Kern-Bedingung", "5": "Regel 5 Tore satt"}
BEOB_WETTE = {"1": "Heimsieg", "2": "Auswärtssieg", "3": "Beide treffen – Ja", "5": "Über 2,5"}

REGELN = {1: r1, 2: r2, 3: r3, 4: r4, 5: r5}


def grund(r, z):
    """Die Zahlen der Regel als Satz für die Tagesliste."""
    if r == "A":
        return (f"BTTS-Rang {100 * z['btts_rang']:.0f} % (Heim daheim {100 * z['btts'][0]:.0f} %, Gast auswärts {100 * z['btts'][1]:.0f} %) · "
                f"xG je Spiel Heim {z['xg'][0]:.2f}, Gast {z['xg'][1]:.2f}")
    if r == "B":
        return (f"PPG daheim {z['ppg'][0]:.2f} ({z['nhh']} Heimspiele) · xG-Differenz Heimteam {z['xgd'][0]:+.2f}, Gast {z['xgd'][1]:+.2f} · "
                f"Gast PPG auswärts {z['ppg'][1]:.2f}")
    if r == 1:
        return f"PPG daheim {z['ppg'][0]:.2f} ({z['nhh']} Heimspiele) · Gast auswärts {z['ppg'][1]:.2f}"
    if r == 2:
        return f"PPG auswärts {z['ppg'][1]:.2f} ({z['naa']} Auswärtsspiele) · Heimteam daheim {z['ppg'][0]:.2f}"
    if r == 3:
        return (f"BTTS-Rang {100 * z['btts_rang']:.0f} % (Heim daheim {100 * z['btts'][0]:.0f} %, Gast auswärts {100 * z['btts'][1]:.0f} %)")
    if r == 4:
        return (f"BTTS-Rang {100 * z['btts_rang']:.0f} %, Über-2,5-Rang {100 * z['o25_rang']:.0f} %, Gegentore Heim daheim "
                f"{z['gegen'][0]:.2f} / Gast auswärts {z['gegen'][1]:.2f}, ohne Tor {100 * z['ohne'][0]:.0f} % / {100 * z['ohne'][1]:.0f} %, "
                f"getroffen in {z['l5'][0]} bzw. {z['l5'][1]} der letzten 5 am Spielort")
    return f"AVG Goals {z['avg_tore']:.2f} (Heim daheim {z['avg'][0]:.2f}, Gast auswärts {z['avg'][1]:.2f})"
