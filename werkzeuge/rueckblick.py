#!/usr/bin/env python3
"""Rückblick-Test an alten Spielen (Wunsch des Nutzers vom 28.11.2026: „Ok teste es“).

Prüft an abgeschlossenen Spielzeiten, was sich vom Sports-Mole-Check mechanisch nachzählen lässt – und daneben eine
einfache Rechnung (Tor-Erwartung je Team) als Vergleich. Jedes Spiel wird nur mit dem bewertet, was VOR seinem Anpfiff
bekannt war (Tabelle, letzte 6 Ligaspiele, Bilanz am Spielort der laufenden Saison). Keine Quoten, keine FS-Vorab-Werte.

Das ist KEIN Teil des Tipp-Systems und ändert keine Regel. Grenzen (immer mitlesen):
  - Teamnews, Lage-Check, Zweitquelle und die Abwägung „sicherster Markt“ lassen sich nicht nachzählen – getestet wird
    nur die Zahlenseite.
  - Das System kennt keine Schwellen („deutlich besser“, im Zweifel „keinem“). Für den Test muss „deutlich“ in feste
    Grenzen übersetzt werden; darum laufen drei Strengen (mild / mittel / streng). Das ist eine Annäherung.
  - FS führt in `league-matches` nur Ligaspiele: „letzte 6 alle Wettbewerbe“ ist hier gleich „letzte 6 Liga“.
  - Ohne Quoten lässt sich nur messen, wie oft etwas eintrifft – nicht, ob es sich lohnt.

Aufruf (aus dem Repo-Wurzelordner):
  python3 -I werkzeuge/rueckblick.py --cache <Ordner für die Rohdaten> [--min 8]
Die Rohdaten (ein `league-matches`-Abruf je Saison) werden im Cache-Ordner abgelegt und nur geholt, wenn sie fehlen.
"""
import argparse
import collections
import json
import math
import os
import subprocess
import sys

S = os.path.dirname(os.path.abspath(__file__))

# Liga -> FS-Saison-IDs 2022/23, 2023/24, 2024/25, 2025/26 (aus `league-list`, 28.11.2026)
LIGEN = {
    "Bundesliga": [7664, 9655, 12529, 14968], "2. Bundesliga": [7499, 9656, 12528, 14931],
    "Premier League": [7704, 9660, 12325, 15050], "Championship": [7593, 9663, 12451, 14930],
    "League One": [7570, 9582, 12446, 14934], "La Liga": [7665, 9665, 12316, 14956],
    "Serie A": [7608, 9697, 12530, 15068], "Ligue 1": [7500, 9674, 12337, 14932],
    "Eredivisie": [7482, 9653, 12322, 14936], "Liga Portugal": [7731, 9984, 12931, 15115],
    "Süper Lig": [7768, 9913, 12641, 14972], "Schottland Premiership": [7494, 9636, 12455, 15000],
}
JAHR = ["2022/23", "2023/24", "2024/25", "2025/26"]

# „deutlich“ in drei Strengen: Tabelle (Punkte je Spiel), letzte 6 (Punkte), Gegnerstärke (Punkte je Spiel über Erwartung),
# Spielort (Punkte je Spiel daheim gegen auswärts). Vor dem Lauf festgelegt, nicht nachträglich angepasst.
STRENGE = {"mild": (0.4, 5, 0.50), "mittel": (0.6, 6, 0.67), "streng": (0.8, 8, 1.00)}
SPIELORT = 0.5
K_SCHRUMPF = 6      # Rechnung: Gewicht des Liga-Durchschnitts bei wenigen Spielen
XG_ANTEIL = 0.5     # Rechnung: halb Tore, halb xG (wo FS xG hat)


def lade(sid, cache):
    f = os.path.join(cache, f"lm_{sid}.json")
    if not os.path.exists(f) or os.path.getsize(f) < 1000:
        out = subprocess.run([S + "/fs.sh", "league-matches", f"season_id={sid}", "max_per_page=1000"],
                             capture_output=True, text=True).stdout
        open(f, "w").write(out)
    t = open(f).read()
    d = json.loads(t[:t.rfind("__HTTP")])["data"]
    runden = collections.Counter(m.get("roundID") for m in d)
    # Play-offs/Relegation (Runden mit wenigen Spielen) zählen nicht
    return sorted((m for m in d if m["status"] == "complete" and runden[m.get("roundID")] >= 10),
                  key=lambda m: (m["date_unix"], m["id"]))


def pois(lam, k):
    return math.exp(-lam) * lam ** k / math.factorial(k)


def rechnung(lh, la):
    """Wahrscheinlichkeiten aus zwei unabhängigen Tor-Erwartungen."""
    ph = [pois(lh, i) for i in range(11)]
    pa = [pois(la, i) for i in range(11)]
    heim = sum(ph[i] * pa[j] for i in range(11) for j in range(11) if i > j)
    remis = sum(ph[i] * pa[i] for i in range(11))
    ueber = 1 - sum(ph[i] * pa[j] for i in range(3) for j in range(3) if i + j <= 2)
    btts = (1 - ph[0]) * (1 - pa[0])
    return heim, remis, 1 - heim - remis, ueber, btts


class Team:
    def __init__(self):
        self.sp = []  # je Spiel: (heim?, tore, gegentore, gegner, xg, xga)

    def pkt(self, sp=None):
        return sum(3 if g > a else 1 if g == a else 0 for _, g, a, *_ in (self.sp if sp is None else sp))


def zeile_bauen(m, teams, liga, jahr, lig):
    h, a = teams[m["homeID"]], teams[m["awayID"]]
    n = len(teams)
    # Tabelle vor dem Spiel
    rang = sorted(teams, key=lambda t: (-teams[t].pkt(), -sum(x[1] - x[2] for x in teams[t].sp), -sum(x[1] for x in teams[t].sp)))
    platz = {t: i + 1 for i, t in enumerate(rang)}
    oben = {t for t in teams if platz[t] <= n / 2}
    # Erwartung gegen obere/untere Hälfte: Punkte, die Teams dieser Hälfte bisher je Spiel abgaben
    def abgabe(menge):
        sp = [x for t in menge for x in teams[t].sp]
        return sum(3 if x[2] > x[1] else 1 if x[1] == x[2] else 0 for x in sp) / max(1, len(sp))
    erw = {True: abgabe(oben), False: abgabe(set(teams) - oben)}

    def block(t, heimteam):
        l6 = t.sp[-6:]
        ort = [x for x in t.sp if x[0] == heimteam]
        return dict(
            ppg=t.pkt() / len(t.sp), p6=t.pkt(l6), td6=sum(x[1] - x[2] for x in l6),
            ue6=sum(1 for x in l6 if x[1] + x[2] > 2), bt6=sum(1 for x in l6 if x[1] > 0 and x[2] > 0),
            d3=sum(1 for x in l6 if x[1] >= 3),
            geg=sum((3 if x[1] > x[2] else 1 if x[1] == x[2] else 0) - erw[x[3] in oben] for x in l6) / 6,
            ort_ppg=(t.pkt(ort) / len(ort)) if len(ort) >= 3 else None,
            ue_s=sum(1 for x in t.sp if x[1] + x[2] > 2) / len(t.sp),
            bt_s=sum(1 for x in t.sp if x[1] > 0 and x[2] > 0) / len(t.sp),
            ue_o=(sum(1 for x in ort if x[1] + x[2] > 2) / len(ort)) if len(ort) >= 4 else None,
            bt_o=(sum(1 for x in ort if x[1] > 0 and x[2] > 0) / len(ort)) if len(ort) >= 4 else None,
        )
    H, A = block(h, True), block(a, False)
    gh, ga = m["homeGoalCount"], m["awayGoalCount"]
    z = dict(liga=liga, jahr=jahr, gh=gh, ga=ga, H=H, A=A, platz_h=platz[m["homeID"]], platz_a=platz[m["awayID"]])

    # einfache Rechnung: Tor-Erwartung aus Saisonwerten bis zu diesem Spiel
    def staerke(t):
        k = len(t.sp)
        f = sum(XG_ANTEIL * x[4] + (1 - XG_ANTEIL) * x[1] if x[4] else x[1] for x in t.sp) / k
        g = sum(XG_ANTEIL * x[5] + (1 - XG_ANTEIL) * x[2] if x[5] else x[2] for x in t.sp) / k
        m_ = (lig["th"] + lig["ta"]) / (2 * lig["n"])  # Tore je Team und Spiel in der Liga bisher
        return (k * f / m_ + K_SCHRUMPF) / (k + K_SCHRUMPF), (k * g / m_ + K_SCHRUMPF) / (k + K_SCHRUMPF)
    (ah, dh), (aa, da) = staerke(h), staerke(a)
    z["lam"] = (lig["th"] / lig["n"] * ah * da, lig["ta"] / lig["n"] * aa * dh)
    z["p"] = rechnung(*z["lam"])
    z["basis"] = (lig["h"] / lig["n"], lig["u"] / lig["n"], lig["a"] / lig["n"], lig["ue"] / lig["n"], lig["bt"] / lig["n"])
    return z


def favorit(z, strenge):
    """+1 Heim / -1 Gast / 0 nach den drei zählbaren Bausteinen und dem Spielort; None = kein klarer Favorit."""
    t_ppg, t_p6, t_geg = STRENGE[strenge]
    H, A = z["H"], z["A"]
    def zeigt(d, grenze):
        return 1 if d >= grenze else -1 if d <= -grenze else 0
    a = zeigt(H["ppg"] - A["ppg"], t_ppg)
    c = zeigt(H["p6"] - A["p6"], t_p6)
    if c and (H["td6"] - A["td6"]) * c <= 0:
        c = 0  # Punkte und Tore der letzten 6 müssen in dieselbe Richtung zeigen
    d = zeigt(H["geg"] - A["geg"], t_geg)
    ort = 0 if H["ort_ppg"] is None or A["ort_ppg"] is None else zeigt(H["ort_ppg"] - A["ort_ppg"], SPIELORT)
    if a and a == c == d and ort != -a:
        return a
    return None


def anteil(treffer, n):
    if not n:
        return "– (0 Spiele)"
    p = treffer / n
    return f"{100 * p:.1f} % ({treffer} von {n}; ±{200 * math.sqrt(p * (1 - p) / n):.1f})"


def brier(paare):
    return sum((p - y) ** 2 for p, y in paare) / len(paare)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--min", type=int, default=8, help="Mindestzahl Saisonspiele beider Teams vor dem Spiel")
    arg = ap.parse_args()
    os.makedirs(arg.cache, exist_ok=True)

    Z, alle = [], 0
    for liga, ids in LIGEN.items():
        for jahr, sid in zip(JAHR, ids):
            teams = collections.defaultdict(Team)
            lig = dict(n=0, th=0, ta=0, h=0, u=0, a=0, ue=0, bt=0)
            sp = lade(sid, arg.cache)
            alle += len(sp)
            for t in {m["homeID"] for m in sp} | {m["awayID"] for m in sp}:
                teams[t]
            for m in sp:
                gh, ga = m["homeGoalCount"], m["awayGoalCount"]
                if len(teams[m["homeID"]].sp) >= arg.min and len(teams[m["awayID"]].sp) >= arg.min and lig["n"] >= 40:
                    Z.append(zeile_bauen(m, teams, liga, jahr, lig))
                xh, xa = m.get("team_a_xg") or 0, m.get("team_b_xg") or 0
                if not (xh > 0 and xa > 0):
                    xh = xa = 0
                teams[m["homeID"]].sp.append((True, gh, ga, m["awayID"], xh, xa))
                teams[m["awayID"]].sp.append((False, ga, gh, m["homeID"], xa, xh))
                lig["n"] += 1; lig["th"] += gh; lig["ta"] += ga
                lig["h"] += gh > ga; lig["u"] += gh == ga; lig["a"] += gh < ga
                lig["ue"] += gh + ga > 2; lig["bt"] += gh > 0 and ga > 0

    N = len(Z)
    heim = sum(z["gh"] > z["ga"] for z in Z); rem = sum(z["gh"] == z["ga"] for z in Z)
    ue = sum(z["gh"] + z["ga"] > 2 for z in Z); bt = sum(z["gh"] > 0 and z["ga"] > 0 for z in Z)
    P = print
    P(f"## Rückblick-Test · {len(LIGEN)} Ligen × 4 Spielzeiten (2022/23–2025/26)")
    P(f"- Ligaspiele gesamt: {alle}; ausgewertet (beide Teams mit mindestens {arg.min} Saisonspielen vor dem Anpfiff): **{N}**")
    P(f"- Grundwerte dieser Spiele: Heimsieg {anteil(heim, N)} · Remis {anteil(rem, N)} · Auswärtssieg {anteil(N - heim - rem, N)}")
    P(f"- Über 2,5 {anteil(ue, N)} · Beide treffen – Ja {anteil(bt, N)}")
    P("- In Klammern: Treffer von Spielen; ± = grobe Schwankungsbreite in Prozentpunkten (2 Standardfehler).")

    def sieger(z):
        return 1 if z["gh"] > z["ga"] else -1 if z["gh"] < z["ga"] else 0

    P("\n### 1 · „Der Tabellenhöhere gewinnt“ (Vergleichswert, Merkmal 10)")
    hoch = [(1 if z["platz_h"] < z["platz_a"] else -1) for z in Z]
    P(f"- alle Spiele: {anteil(sum(sieger(z) == f for z, f in zip(Z, hoch)), N)}")
    for s, (t_ppg, _, _) in STRENGE.items():
        sub = [(z, 1 if z["H"]["ppg"] > z["A"]["ppg"] else -1) for z in Z if abs(z["H"]["ppg"] - z["A"]["ppg"]) >= t_ppg]
        P(f"- nur Tabelle, Abstand ≥ {t_ppg} Punkte je Spiel: {anteil(sum(sieger(z) == f for z, f in sub), len(sub))}")

    P("\n### 2 · „Klarer Favorit“ nach Schritt 4b (Tabelle, letzte 6, Gegnerstärke gleich gerichtet, Spielort nicht dagegen)")
    fav_sets = {}
    for s in STRENGE:
        sub = [(z, favorit(z, s)) for z in Z]
        sub = [(z, f) for z, f in sub if f]
        fav_sets[s] = sub
        n = len(sub)
        P(f"- **{s}** – {n} Spiele ({100 * n / N:.1f} % aller): Favorit gewinnt {anteil(sum(sieger(z) == f for z, f in sub), n)}"
          f" · Remis {anteil(sum(sieger(z) == 0 for z, f in sub), n)} · Favorit verliert {anteil(sum(sieger(z) == -f for z, f in sub), n)}")
        hh = [(z, f) for z, f in sub if f == 1]; aa = [(z, f) for z, f in sub if f == -1]
        P(f"  - Favorit daheim: {anteil(sum(sieger(z) == 1 for z, f in hh), len(hh))} · Favorit auswärts: {anteil(sum(sieger(z) == -1 for z, f in aa), len(aa))}")
        # gleich viele Spiele nur nach Tabelle
        top = sorted(Z, key=lambda z: -abs(z["H"]["ppg"] - z["A"]["ppg"]))[:n]
        P(f"  - zum Vergleich die {n} Spiele mit dem größten Tabellenabstand (nur Tabelle): Tabellenhöherer gewinnt "
          f"{anteil(sum(sieger(z) == (1 if z['H']['ppg'] > z['A']['ppg'] else -1) for z in top), n)}")
        topm = sorted(Z, key=lambda z: -max(z["p"][0], z["p"][2]))[:n]
        P(f"  - und die {n} Spiele mit der höchsten Sieg-Wahrscheinlichkeit der einfachen Rechnung: Favorit gewinnt "
          f"{anteil(sum(sieger(z) == (1 if z['p'][0] > z['p'][2] else -1) for z in topm), n)}")
    P("- je Spielzeit (Strenge mittel): " + " · ".join(
        f"{j} {anteil(sum(sieger(z) == f for z, f in fav_sets['mittel'] if z['jahr'] == j), sum(1 for z, f in fav_sets['mittel'] if z['jahr'] == j))}" for j in JAHR))

    P("\n### 3 · Ausschlüsse bei „klarer Favorit“ (Strenge mittel)")
    sub = fav_sets["mittel"]; n = len(sub)
    P(f"- Beide treffen – Ja: {anteil(sum(z['gh'] > 0 and z['ga'] > 0 for z, f in sub), n)} – in allen Spielen {100 * bt / N:.1f} %")
    P(f"- Über 2,5: {anteil(sum(z['gh'] + z['ga'] > 2 for z, f in sub), n)} – in allen Spielen {100 * ue / N:.1f} %")
    m3 = [(z, f) for z, f in sub if (z["H"] if f == 1 else z["A"])["d3"] >= 2]
    o3 = [(z, f) for z, f in sub if (z["H"] if f == 1 else z["A"])["d3"] < 2]
    P(f"  - Favorit schoss in den letzten 6 mehrfach 3+ Tore: Über 2,5 {anteil(sum(z['gh'] + z['ga'] > 2 for z, f in m3), len(m3))}")
    P(f"  - Favorit schoss höchstens einmal 3+ Tore: Über 2,5 {anteil(sum(z['gh'] + z['ga'] > 2 for z, f in o3), len(o3))}")
    P(f"- Favorit bleibt zu null: {anteil(sum((z['ga'] if f == 1 else z['gh']) == 0 for z, f in sub), n)} · Außenseiter trifft: "
      f"{anteil(sum((z['ga'] if f == 1 else z['gh']) > 0 for z, f in sub), n)}")

    P("\n### 4 · Feste Unter-2,5-Gegenangabe (ein Team mit mehrfach 3+ eigenen Toren in den letzten 6)")
    mit = [z for z in Z if max(z["H"]["d3"], z["A"]["d3"]) >= 2]; ohne = [z for z in Z if max(z["H"]["d3"], z["A"]["d3"]) < 2]
    P(f"- mit: Unter 2,5 {anteil(sum(z['gh'] + z['ga'] < 3 for z in mit), len(mit))}")
    P(f"- ohne: Unter 2,5 {anteil(sum(z['gh'] + z['ga'] < 3 for z in ohne), len(ohne))}")

    P("\n### 5 · Tor-Märkte nach den letzten 6 beider Teams (wie Vorprüfung: alle Blöcke zeigen zum selben Markt)")
    def tor(name, bed, treffer):
        sub = [z for z in Z if bed(z)]
        P(f"- {name}: {anteil(sum(treffer(z) for z in sub), len(sub))}")
    ueb = lambda z: z["gh"] + z["ga"] > 2
    btt = lambda z: z["gh"] > 0 and z["ga"] > 0
    tor("Über 2,5 – beide Teams 4+ von 6 über", lambda z: min(z["H"]["ue6"], z["A"]["ue6"]) >= 4, ueb)
    tor("Über 2,5 – beide Teams 5+ von 6 über", lambda z: min(z["H"]["ue6"], z["A"]["ue6"]) >= 5, ueb)
    tor("Unter 2,5 – beide Teams höchstens 2 von 6 über", lambda z: max(z["H"]["ue6"], z["A"]["ue6"]) <= 2, lambda z: not ueb(z))
    tor("Unter 2,5 – beide Teams höchstens 1 von 6 über", lambda z: max(z["H"]["ue6"], z["A"]["ue6"]) <= 1, lambda z: not ueb(z))
    tor("Beide treffen – Ja – bei beiden Teams 4+ von 6", lambda z: min(z["H"]["bt6"], z["A"]["bt6"]) >= 4, btt)
    tor("Beide treffen – Ja – bei beiden Teams 5+ von 6", lambda z: min(z["H"]["bt6"], z["A"]["bt6"]) >= 5, btt)
    tor("Beide treffen – Nein – bei beiden Teams höchstens 2 von 6", lambda z: max(z["H"]["bt6"], z["A"]["bt6"]) <= 2, lambda z: not btt(z))
    tor("Beide treffen – Nein – bei beiden Teams höchstens 1 von 6", lambda z: max(z["H"]["bt6"], z["A"]["bt6"]) <= 1, lambda z: not btt(z))
    P(f"- Grundwerte: Über 2,5 {100 * ue / N:.1f} % · Unter 2,5 {100 - 100 * ue / N:.1f} % · Beide treffen – Ja {100 * bt / N:.1f} % · Nein {100 - 100 * bt / N:.1f} %")

    P("\n### 6 · Was sagt Tore besser vorher: letzte 6 (Rang 2), Saison (Rang 3) oder die einfache Rechnung?")
    P("Fehlermaß (Brier, kleiner = besser; 0,25 = Münzwurf). „Grundwert“ = immer der bisherige Liga-Anteil.")
    for name, y, k6, ks, ko, ip in (("Über 2,5", ueb, "ue6", "ue_s", "ue_o", 3), ("Beide treffen – Ja", btt, "bt6", "bt_s", "bt_o", 4)):
        r2 = [((z["H"][k6] + z["A"][k6]) / 12, y(z)) for z in Z]
        r3 = [((z["H"][ks] + z["A"][ks]) / 2, y(z)) for z in Z]
        ro = [(((z["H"][ko] if z["H"][ko] is not None else z["H"][ks]) + (z["A"][ko] if z["A"][ko] is not None else z["A"][ks])) / 2, y(z)) for z in Z]
        P(f"- {name}: Grundwert {brier([(z['basis'][ip], y(z)) for z in Z]):.4f} · letzte 6 {brier(r2):.4f} · Saison gesamt {brier(r3):.4f}"
          f" · Saison am Spielort {brier(ro):.4f} · einfache Rechnung {brier([(z['p'][ip], y(z)) for z in Z]):.4f}")
    b_basis = sum((z["basis"][0] - (sieger(z) == 1)) ** 2 + (z["basis"][1] - (sieger(z) == 0)) ** 2 + (z["basis"][2] - (sieger(z) == -1)) ** 2 for z in Z) / N
    b_mod = sum((z["p"][0] - (sieger(z) == 1)) ** 2 + (z["p"][1] - (sieger(z) == 0)) ** 2 + (z["p"][2] - (sieger(z) == -1)) ** 2 for z in Z) / N
    P(f"- Sieg/Remis/Niederlage (Summe über drei Ausgänge; 0,667 = Raten): Grundwert {b_basis:.4f} · einfache Rechnung {b_mod:.4f}")

    P("\nWie stark verschiebt ein typischer Unterschied die Wahrscheinlichkeit, wenn beide Angaben zugleich gelten?")
    P("(Gemeinsame Schätzung über alle Spiele; Wert = Prozentpunkte je typischem Unterschied, d. h. je Standardabweichung.)")

    def gewichte(x1, x2, y):
        """Kleinste Quadrate y ~ 1 + x1 + x2; gibt die Wirkung je Standardabweichung in Prozentpunkten zurück."""
        n = len(y)
        m1, m2, my = sum(x1) / n, sum(x2) / n, sum(y) / n
        s11 = sum((a - m1) ** 2 for a in x1); s22 = sum((b - m2) ** 2 for b in x2)
        s12 = sum((a - m1) * (b - m2) for a, b in zip(x1, x2))
        s1y = sum((a - m1) * (c - my) for a, c in zip(x1, y)); s2y = sum((b - m2) * (c - my) for b, c in zip(x2, y))
        det = s11 * s22 - s12 ** 2
        b1, b2 = (s1y * s22 - s2y * s12) / det, (s2y * s11 - s1y * s12) / det
        return 100 * b1 * math.sqrt(s11 / n), 100 * b2 * math.sqrt(s22 / n)
    for name, y, k6, ks in (("Über 2,5", ueb, "ue6", "ue_s"), ("Beide treffen – Ja", btt, "bt6", "bt_s")):
        w6, ws = gewichte([(z["H"][k6] + z["A"][k6]) / 12 for z in Z], [(z["H"][ks] + z["A"][ks]) / 2 for z in Z], [float(y(z)) for z in Z])
        P(f"- {name}: letzte 6 beider Teams {w6:+.1f} · Saison beider Teams {ws:+.1f}")
    w6, ws = gewichte([(z["H"]["p6"] - z["A"]["p6"]) / 6 for z in Z], [z["H"]["ppg"] - z["A"]["ppg"] for z in Z], [float(sieger(z) == 1) for z in Z])
    P(f"- Heimsieg: Punkte der letzten 6 (Heim minus Gast) {w6:+.1f} · Punkte je Spiel der Saison (Heim minus Gast) {ws:+.1f}")

    P("\n### 7 · Einfache Rechnung: stimmt die genannte Wahrscheinlichkeit?")
    P("Je Markt: Spiele, in denen die Rechnung den Markt in dieser Spanne sah, und wie oft er eintraf.")
    spannen = [(0.50, 0.55), (0.55, 0.60), (0.60, 0.65), (0.65, 0.70), (0.70, 1.01)]
    maerkte = (("Heimsieg", lambda z: z["p"][0], lambda z: sieger(z) == 1), ("Auswärtssieg", lambda z: z["p"][2], lambda z: sieger(z) == -1),
               ("Über 2,5", lambda z: z["p"][3], ueb), ("Unter 2,5", lambda z: 1 - z["p"][3], lambda z: not ueb(z)),
               ("Beide treffen – Ja", lambda z: z["p"][4], btt), ("Beide treffen – Nein", lambda z: 1 - z["p"][4], lambda z: not btt(z)))
    for name, pf, yf in maerkte:
        teile = []
        for lo, hi in spannen:
            sub = [z for z in Z if lo <= pf(z) < hi]
            if sub:
                teile.append(f"{int(lo * 100)}–{int(min(hi, 1) * 100)} %: {100 * sum(yf(z) for z in sub) / len(sub):.0f} % ({len(sub)})")
        P(f"- {name}: " + " · ".join(teile))

    P("\n### 8 · Je Liga: „klarer Favorit“ (mittel) gewinnt")
    for liga in LIGEN:
        sub = [(z, f) for z, f in fav_sets["mittel"] if z["liga"] == liga]
        P(f"- {liga}: {anteil(sum(sieger(z) == f for z, f in sub), len(sub))}")


if __name__ == "__main__":
    sys.exit(main())
