#!/usr/bin/env python3
"""System C („Zahlen-Check“) – Rechenkern. Eigenes System von Claude, aufgebaut auf Wunsch des Nutzers vom 28.11.2026.

Steht NEBEN dem Sports-Mole-Check (System B) und ändert dort nichts. Regeln: `SYSTEM-C.md`.

Idee: Jedes Team hat eine Angriffs- und eine Abwehrstärke, die nach jedem Ligaspiel ein Stück nachgeführt wird
(Tore und xG gemischt). Daraus entsteht je Spiel eine Tor-Erwartung für beide Teams und daraus die
Wahrscheinlichkeit jedes Marktes. Daneben steht die Wahrscheinlichkeit, die der Markt in seinen Quoten nennt.
Alles wird nur mit Daten von VOR dem Anpfiff gerechnet.

Daten: FootyStats `league-matches` (Ergebnisse, xG, Quoten). Der Schlüssel bleibt in der Umgebung (`fs.sh`).
"""
import collections
import json
import math
import os
import subprocess

S = os.path.dirname(os.path.abspath(__file__))

# Liga -> FS-Saison-IDs 2021/22 … 2026/27 (aus `league-list`, 28.11.2026)
LIGEN = {
    "Bundesliga": [6192, 7664, 9655, 12529, 14968, 17210], "2. Bundesliga": [6020, 7499, 9656, 12528, 14931, 17212],
    "Premier League": [6135, 7704, 9660, 12325, 15050, 17146], "Championship": [6089, 7593, 9663, 12451, 14930, 17184],
    "League One": [6017, 7570, 9582, 12446, 14934, 17180], "La Liga": [6211, 7665, 9665, 12316, 14956, 17199],
    "Serie A": [6198, 7608, 9697, 12530, 15068, 17084], "Ligue 1": [6019, 7500, 9674, 12337, 14932, 17102],
    "Eredivisie": [5951, 7482, 9653, 12322, 14936, 17097], "Liga Portugal": [6117, 7731, 9984, 12931, 15115, 17217],
    "Süper Lig": [6125, 7768, 9913, 12641, 14972, 17265], "Schottland Premiership": [5992, 7494, 9636, 12455, 15000, 17148],
}
JAHRE = ["2021/22", "2022/23", "2023/24", "2024/25", "2025/26", "2026/27"]
STUFE = {"2. Bundesliga": 2, "Championship": 2, "League One": 3}      # alle anderen: 1
MAERKTE = ("Heimsieg", "Auswärtssieg", "Über 2,5", "Unter 2,5", "Beide treffen – Ja", "Beide treffen – Nein")
QUOTENFELD = {"Heimsieg": "odds_ft_1", "Remis": "odds_ft_x", "Auswärtssieg": "odds_ft_2", "Über 2,5": "odds_ft_over25",
              "Unter 2,5": "odds_ft_under25", "Beide treffen – Ja": "odds_btts_yes", "Beide treffen – Nein": "odds_btts_no"}

# Festwerte des Modells – auf den Spielzeiten 2022/23–2024/25 bestimmt (`c_test.py --suche`), danach eingefroren.
FEST = dict(k=0.05, wxg=0.5, schrumpf=0.85, delta=0.4, rho=-0.05)


def lade(sid, cache, frisch=False):
    """Alle Spiele einer Saison, schlank. `frisch=True` holt die Saison neu (laufende Spielzeit)."""
    f = os.path.join(cache, f"lm_{sid}.json")
    if frisch or not os.path.exists(f) or os.path.getsize(f) < 1000:
        out = subprocess.run([S + "/fs.sh", "league-matches", f"season_id={sid}", "max_per_page=1000"],
                             capture_output=True, text=True).stdout
        if "__HTTP 200" in out:
            open(f, "w").write(out)
    t = open(f).read()
    d = json.loads(t[:t.rfind("__HTTP")])["data"]
    runden = collections.Counter(m.get("roundID") for m in d)
    out = []
    for m in d:
        if runden[m.get("roundID")] < 10 or m["status"] in ("canceled", "cancelled"):
            continue  # Play-offs/Relegation zählen nicht
        xh, xa = m.get("team_a_xg") or 0, m.get("team_b_xg") or 0
        q = {name: (m.get(feld) or 0) for name, feld in QUOTENFELD.items()}
        out.append(dict(id=m["id"], zeit=m["date_unix"], h=m["homeID"], a=m["awayID"], hn=m["home_name"], an=m["away_name"],
                        fertig=m["status"] == "complete", gh=m["homeGoalCount"], ga=m["awayGoalCount"],
                        xh=xh if xh > 0 and xa > 0 else 0, xa=xa if xh > 0 and xa > 0 else 0, q=q))
    return out


def alle_spiele(cache, frisch_laufend=False):
    """Alle Spiele aller Ligen und Spielzeiten in zeitlicher Reihenfolge."""
    sp = []
    for liga, ids in LIGEN.items():
        for i, sid in enumerate(ids):
            for m in lade(sid, cache, frisch=frisch_laufend and i == len(ids) - 1):
                m["liga"], m["saison"] = liga, i
                sp.append(m)
    sp.sort(key=lambda m: (m["zeit"], m["id"]))
    return sp


GRUPPEN = (("Heimsieg", "Remis", "Auswärtssieg"), ("Über 2,5", "Unter 2,5"), ("Beide treffen – Ja", "Beide treffen – Nein"))


def ohne_marge(q, namen, einfach=False):
    """Wahrscheinlichkeiten einer Marktgruppe aus den Quoten, ohne die Marge des Anbieters. None, wenn eine Quote fehlt.

    Standard ist die Potenz-Umrechnung: (1/Quote)^k mit k so, dass die Summe 1 ergibt. Sie nimmt bei Außenseitern mehr
    Marge heraus als bei Favoriten und traf im Rückblick genauer als das einfache Teilen durch die Summe
    (`einfach=True`; Favoriten mit „77 %“ trafen dort in 82 %, mit der Potenz-Umrechnung in 78 %)."""
    if any(q.get(n, 0) <= 1 for n in namen):
        return None
    if einfach:
        s = sum(1 / q[n] for n in namen)
        return {n: 1 / q[n] / s for n in namen}
    lo, hi = 0.5, 3.0
    for _ in range(50):
        k = (lo + hi) / 2
        if sum((1 / q[n]) ** k for n in namen) > 1:
            lo = k
        else:
            hi = k
    return {n: (1 / q[n]) ** k for n in namen}


def markt_wkt(q, einfach=False):
    """Wahrscheinlichkeiten, die der Markt nennt, für alle drei Marktgruppen. None, wenn Quoten fehlen."""
    out = {}
    for g in GRUPPEN:
        p = ohne_marge(q, g, einfach)
        if p is None:
            return None
        out.update(p)
    return out


class Modell:
    def __init__(self, k, wxg, schrumpf, delta, rho):
        self.k, self.wxg, self.schrumpf, self.delta, self.rho = k, wxg, schrumpf, delta, rho
        self.ang = {}; self.abw = {}          # Stärken je Team (0 = Liga-Durchschnitt)
        self.zuletzt = {}                     # Team -> (Liga, Saison)
        self.spiele = collections.Counter()   # Team -> Zahl der gewerteten Spiele
        self.mh = collections.defaultdict(lambda: 1.50)   # Tore je Heimteam in der Liga (gleitend)
        self.ma = collections.defaultdict(lambda: 1.20)

    def _team(self, t, liga, saison):
        st = STUFE.get(liga, 1)
        if t not in self.ang:
            v = -self.delta if st == 1 else 0.0      # neu in einer ersten Liga = Aufsteiger
            self.ang[t] = self.abw[t] = v
        else:
            l0, s0 = self.zuletzt[t]
            if s0 < saison:                          # neue Spielzeit: Stärke ein Stück zur Mitte
                self.ang[t] *= self.schrumpf; self.abw[t] *= self.schrumpf
                st0 = STUFE.get(l0, 1)
                if l0 != liga and st0 != st:         # Auf- oder Abstieg zwischen zwei erfassten Ligen
                    v = self.delta if st > st0 else -self.delta
                    self.ang[t] += v; self.abw[t] += v
        self.zuletzt[t] = (liga, saison)

    def erwartung(self, m):
        self._team(m["h"], m["liga"], m["saison"]); self._team(m["a"], m["liga"], m["saison"])
        lh = self.mh[m["liga"]] * math.exp(self.ang[m["h"]] - self.abw[m["a"]])
        la = self.ma[m["liga"]] * math.exp(self.ang[m["a"]] - self.abw[m["h"]])
        return lh, la

    def nachfuehren(self, m, lh, la):
        mh, ma = self.mh[m["liga"]], self.ma[m["liga"]]
        oh = self.wxg * m["xh"] + (1 - self.wxg) * min(m["gh"], 5) if m["xh"] else min(m["gh"], 5)
        oa = self.wxg * m["xa"] + (1 - self.wxg) * min(m["ga"], 5) if m["xa"] else min(m["ga"], 5)
        eh, ea = (oh - lh) / mh, (oa - la) / ma
        self.ang[m["h"]] += self.k * eh; self.abw[m["a"]] -= self.k * eh
        self.ang[m["a"]] += self.k * ea; self.abw[m["h"]] -= self.k * ea
        self.mh[m["liga"]] += 0.004 * (m["gh"] - mh); self.ma[m["liga"]] += 0.004 * (m["ga"] - ma)
        self.spiele[m["h"]] += 1; self.spiele[m["a"]] += 1

    def wkt(self, lh, la):
        """Wahrscheinlichkeit je Markt aus den zwei Tor-Erwartungen (mit kleiner Korrektur für torarme Ergebnisse)."""
        ph = [math.exp(-lh) * lh ** i / math.factorial(i) for i in range(10)]
        pa = [math.exp(-la) * la ** i / math.factorial(i) for i in range(10)]
        g = [[ph[i] * pa[j] for j in range(10)] for i in range(10)]
        r = self.rho
        g[0][0] *= max(0.0, 1 - lh * la * r); g[0][1] *= max(0.0, 1 + lh * r)
        g[1][0] *= max(0.0, 1 + la * r); g[1][1] *= max(0.0, 1 - r)
        s = sum(map(sum, g))
        heim = sum(g[i][j] for i in range(10) for j in range(i)) / s
        gast = sum(g[i][j] for i in range(10) for j in range(i + 1, 10)) / s
        unter = sum(g[i][j] for i in range(3) for j in range(3 - i)) / s
        nein = (sum(g[0]) + sum(g[i][0] for i in range(1, 10))) / s
        return {"Heimsieg": heim, "Remis": 1 - heim - gast, "Auswärtssieg": gast, "Über 2,5": 1 - unter, "Unter 2,5": unter,
                "Beide treffen – Ja": 1 - nein, "Beide treffen – Nein": nein}


def ausgang(m):
    gh, ga = m["gh"], m["ga"]
    return {"Heimsieg": gh > ga, "Remis": gh == ga, "Auswärtssieg": gh < ga, "Über 2,5": gh + ga > 2, "Unter 2,5": gh + ga < 3,
            "Beide treffen – Ja": gh > 0 and ga > 0, "Beide treffen – Nein": not (gh > 0 and ga > 0)}


def mischen(pm, pk, w):
    """Rechnung (pm) und Markt (pk) verbinden: w = Gewicht der Rechnung (0 = nur Markt)."""
    out = {}
    for gruppe in (("Heimsieg", "Remis", "Auswärtssieg"), ("Über 2,5", "Unter 2,5"), ("Beide treffen – Ja", "Beide treffen – Nein")):
        roh = {n: pm[n] ** w * pk[n] ** (1 - w) for n in gruppe}
        s = sum(roh.values())
        out.update({n: v / s for n, v in roh.items()})
    return out


def durchlauf(sp, **par):
    """Geht alle Spiele in zeitlicher Reihenfolge durch; liefert je beendetem Spiel die Vorhersage von vor dem Anpfiff."""
    mod = Modell(**par)
    out = []
    for m in sp:
        if not m["fertig"]:
            continue
        lh, la = mod.erwartung(m)
        if min(mod.spiele[m["h"]], mod.spiele[m["a"]]) >= 10:
            out.append(dict(m=m, lam=(lh, la), p=mod.wkt(lh, la), markt=markt_wkt(m["q"]),
                            markt_einfach=markt_wkt(m["q"], einfach=True), y=ausgang(m)))
        mod.nachfuehren(m, lh, la)
    return out, mod
