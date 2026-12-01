#!/usr/bin/env python3
"""System F („Spielfilm“) – Modell. Eigenes Modell von Claude, ohne FootyStats und ohne fremde Kennzahlen.

Gedanke: Ein Spiel ist kein Stärkevergleich, sondern ein Ablauf. Drei Dinge, die ein Stärkevergleich nicht sieht:
  1. **Chancen statt Tore** – jeder Schuss bekommt einen eigenen Chancenwert (aus Ort, Winkel, Kopfball, Entstehung, Vorlage).
  2. **Spielstand** – Teams spielen bei Rückstand, Gleichstand und Führung verschieden (nachlegen oder verwalten, einbrechen oder
     aufdrehen). Das Modell kennt je Team Angriff und Abwehr für jeden der drei Spielstände.
  3. **Entstehung** – Chancen aus dem Spiel, nach ruhendem Ball (Ecke, Standard, Freistoß) und aus Kontern werden getrennt
     geführt; in der Paarung trifft die Stärke des einen auf die Schwäche des anderen im selben Kanal.
Daraus wird das Spiel Minute für Minute durchgerechnet (alle Spielstände, exakt, ohne Würfeln): Erst das Tor ändert den
Spielstand, der Spielstand ändert das Verhalten beider Teams. Ergebnis ist die Verteilung aller Endstände – und daraus jede
Wette samt Mindestquote.

Bausteine (alle nur aus Spielen **vor** dem Anstoß; laufende Saison Gewicht 1, Vorsaison 0,5; alles zum Liga-Schnitt geschrumpft):
  chancenwert()  – eigene Schätzung „Tor ja/nein“ je Schuss (Logit aus Abstand, Torwinkel, Kopfball, Entstehung, Vorlage).
  Profil         – je Team: Chancenwert für/gegen je Spielstand und je Kanal, bezogen auf den Liga-Schnitt derselben Lage.
  spielfilm()    – Ablaufrechnung über 90 Minuten in 15-Minuten-Abschnitten mit Zeitprofil der Liga.
"""
import collections
import math

import numpy as np

ZUST = ("Rückstand", "Gleichstand", "Führung")
KANAL = ("Spiel", "ruhender Ball", "Konter")
K_GES, K_ZUST, K_KANAL = 4.0, 2.5, 2.5          # Schrumpfung in Chancenwert-Einheiten (rund 3 bzw. 2 Spiele)
G_VOR = 0.5                                     # Gewicht der Vorsaison
MAXT = 9


def minute(sek, per):
    return min(sek, 2700.0) / 60 if per == 1 else 45 + min(max(sek - 2700.0, 0.0), 2700.0) / 60


def geometrie(x, y):
    dx, dy = (100 - x) * 1.05, (y - 50) * 0.68
    d = math.hypot(dx, dy)
    w = math.atan2(7.32 * max(dx, 0.3), dx * dx + dy * dy - 3.66 ** 2)
    return d, (w if w > 0 else w + math.pi)


def merkmale(s):
    d, w = geometrie(s["x"], s["y"]) if s.get("x") is not None and s.get("y") is not None else (18.0, 0.35)
    d = min(d, 45.0) / 10.0
    return [1.0, d, w, d * w, float(s["k"]), float(s["en"] == "konter"), float(s["en"] in ("ecke", "standard")), float(s["en"] == "freistoss"),
            float(s["v"] == "flanke"), float(s["v"] == "steil"), float(s.get("x") is None)]


def lerne_chancenwert(spiele):
    """Logit „Tor“ über alle Schüsse ohne Elfmeter. Rückgabe: Gewichte."""
    X, y = [], []
    for m in spiele:
        for s in m["sch"]:
            if s["en"] != "elfer":
                X.append(merkmale(s))
                y.append(float(s["e"] == "tor"))
    X, y = np.array(X), np.array(y)
    b = np.zeros(X.shape[1])
    b[0] = math.log(y.mean() / (1 - y.mean()))
    R = 1.0 * np.eye(X.shape[1])
    R[0, 0] = 0.0
    for _ in range(60):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        schritt = np.linalg.solve(X.T @ (X * (p * (1 - p))[:, None]) + R, X.T @ (y - p) - R @ b)
        n = np.linalg.norm(schritt)
        b = b + schritt * min(1.0, 1.0 / max(n, 1e-9))            # gedämpft: höchstens Schrittlänge 1
        if n < 1e-7:
            break
    return b


def chancenwert(s, b):
    return 1 / (1 + math.exp(-float(np.dot(merkmale(s), b))))


def kanal(s):
    return 2 if s["en"] == "konter" else 1 if s["en"] in ("ecke", "standard", "freistoss") else 0


def zerlege(m, b):
    """Ein Spiel → je Seite: Minuten je (Spielstand, Abschnitt), Chancenwert je Spielstand und je Kanal, Tore, Elfmeter-Tore."""
    ev = sorted([(minute(t[0], t[1]), "tor", t[2]) for t in m["tore"]] + [(minute(s["s"], s["p"]), "sch", s) for s in m["sch"]],
                key=lambda e: (e[0], e[1] == "tor"))
    out = {s: dict(minuten=np.zeros((3, 6)), cw_z=np.zeros(3), cw_k=np.zeros(3), tore_z=np.zeros(3), elfer=0, tore=0) for s in "ha"}
    diff, t0 = 0, 0.0

    def buche(bis):
        nonlocal t0
        t = t0
        while t < bis - 1e-9:
            ab = min(5, int(t // 15))
            ende = min(bis, (ab + 1) * 15.0 if ab < 5 else 90.0)
            if ende <= t:
                break
            zh = 1 + (diff > 0) - (diff < 0)
            out["h"]["minuten"][zh, ab] += ende - t
            out["a"]["minuten"][2 - zh, ab] += ende - t
            t = ende
        t0 = bis
    for t, art, x in ev:
        buche(min(t, 90.0))
        zh = 1 + (diff > 0) - (diff < 0)
        if art == "sch":
            z = zh if x["t"] == "h" else 2 - zh
            o = out[x["t"]]
            if x["en"] == "elfer":
                o["elfer"] += x["e"] == "tor"
            else:
                c = chancenwert(x, b)
                o["cw_z"][z] += c
                o["cw_k"][kanal(x)] += c
        else:
            z = zh if x == "h" else 2 - zh
            out[x]["tore_z"][z] += 1
            out[x]["tore"] += 1
            diff += 1 if x == "h" else -1
    buche(90.0)
    return out


class Liga:
    """Laufende Summen einer Liga; `dazu()` nach jedem Spiel, `profile()` vor einem Spiel."""

    def __init__(self):
        self.saisons = {}          # saison → Liga-Summen je Spielort
        self.roh = []              # (Spiel, Zerlegung)

    def _gew(self, saison):
        return [((1.0 if s == saison else G_VOR), x) for s, x in self.saisons.items()]

    def schnitt(self, saison):
        """Liga-Schnitt je Spielort: Chancenwert je Minute je Spielstand und gesamt, Kanal-Anteile, Tore je Chancenwert, Elfmeter-Tore
        je Spiel; dazu das Zeitprofil der Liga (sechs Abschnitte, Mittel 1)."""
        L = {}
        for v in "ha":
            cw, mi, ck, tore, elf, n = (sum(w * x[v][k] for w, x in self._gew(saison)) for k in ("cw_z", "min_z", "cw_k", "tore", "elfer", "spiele"))
            L[v] = dict(rate=cw / np.maximum(mi.sum(axis=1), 1e-9), rate_ges=cw.sum() / max(mi.sum(), 1e-9), anteil=ck / max(ck.sum(), 1e-9),
                        umsatz=(tore - elf) / max(cw.sum(), 1e-9), elfer=elf / max(n, 1e-9), n=n)
        zeit = sum(w * x["zeit"] for w, x in self._gew(saison))
        mins = sum(w * x["h"]["min_z"].sum(axis=0) for w, x in self._gew(saison))
        prof = zeit / np.maximum(mins, 1e-9)
        L["zeit"] = prof / max(prof.mean(), 1e-9)
        return L

    def dazu(self, m, z):
        S = self.saisons.setdefault(m["saison"], dict(h=dict(cw_z=np.zeros(3), min_z=np.zeros((3, 6)), cw_k=np.zeros(3), tore=0.0, elfer=0.0, spiele=0.0),
                                                      a=dict(cw_z=np.zeros(3), min_z=np.zeros((3, 6)), cw_k=np.zeros(3), tore=0.0, elfer=0.0, spiele=0.0),
                                                      zeit=np.zeros(6)))
        for v in "ha":
            S[v]["cw_z"] += z[v]["cw_z"]
            S[v]["min_z"] += z[v]["minuten"]
            S[v]["cw_k"] += z[v]["cw_k"]
            S[v]["tore"] += z[v]["tore"]
            S[v]["elfer"] += z[v]["elfer"]
            S[v]["spiele"] += 1
        for s in m["sch"]:
            if s["en"] != "elfer":
                S["zeit"][min(5, int(minute(s["s"], s["p"]) // 15))] += 1.0
        self.roh.append((m, z))

    def profile(self, saison, bis=None):
        """Team-Profile aus allen bisherigen Spielen, bezogen auf den heutigen Liga-Schnitt."""
        L = self.schnitt(saison)
        P = collections.defaultdict(lambda: dict(n=0.0, cw_z=np.zeros(3), erw_z=np.zeros(3), cw_k=np.zeros(3), erw_k=np.zeros(3), geg_z=np.zeros(3),
                                                 gerw_z=np.zeros(3), geg_k=np.zeros(3), gerw_k=np.zeros(3), tore=0.0, erw_t=0.0, gt=0.0, erw_gt=0.0))
        for m, z in self.roh:
            w = 1.0 if m["saison"] == saison else G_VOR
            for v, g in (("h", "a"), ("a", "h")):
                p = P[m[v]["id"]]
                erw = (z[v]["minuten"] * L["zeit"][None, :]).sum(axis=1) * L[v]["rate"]            # eigener Angriff, je eigenem Spielstand
                gerw = (z[g]["minuten"] * L["zeit"][None, :]).sum(axis=1) * L[g]["rate"]            # Angriff des Gegners, je dessen Spielstand
                p["n"] += w
                p["cw_z"] += w * z[v]["cw_z"]
                p["erw_z"] += w * erw
                p["cw_k"] += w * z[v]["cw_k"]
                p["erw_k"] += w * erw.sum() * L[v]["anteil"]
                p["geg_z"] += w * z[g]["cw_z"][::-1]                                                # nach EIGENEM Spielstand geordnet
                p["gerw_z"] += w * gerw[::-1]
                p["geg_k"] += w * z[g]["cw_k"]
                p["gerw_k"] += w * gerw.sum() * L[g]["anteil"]
                tore_erw = erw.sum() * L[v]["umsatz"] + L[v]["elfer"]
                gt_erw = gerw.sum() * L[g]["umsatz"] + L[g]["elfer"]
                p["tore"] += w * z[v]["tore"]
                p["erw_t"] += w * tore_erw
                p["gt"] += w * z[g]["tore"]
                p["erw_gt"] += w * gt_erw
        return L, P


def staerken(p):
    """Verhältniszahlen eines Teams zum Liga-Schnitt (1,00 = Schnitt), geschrumpft."""
    A = (p["cw_z"].sum() + K_GES) / (p["erw_z"].sum() + K_GES)
    D = (p["geg_z"].sum() + K_GES) / (p["gerw_z"].sum() + K_GES)
    return dict(n=p["n"], A=A, D=D,
                A_z=(p["cw_z"] + K_ZUST * A) / (p["erw_z"] + K_ZUST) / A, D_z=(p["geg_z"] + K_ZUST * D) / (p["gerw_z"] + K_ZUST) / D,
                A_k=(p["cw_k"] + K_KANAL * A) / (p["erw_k"] + K_KANAL), D_k=(p["geg_k"] + K_KANAL * D) / (p["gerw_k"] + K_KANAL),
                T=(p["tore"] + K_GES) / (p["erw_t"] + K_GES), G=(p["gt"] + K_GES) / (p["erw_gt"] + K_GES))


def raten(L, sh, sa, art="film"):
    """Tor-Raten je Minute: r[seite][eigener Spielstand] (ohne Zeitprofil). art: 'film' (Spielstand + Kanäle), 'chancen' (nur
    Chancenwert gesamt, ohne Spielstand), 'tore' (nur Tore, ohne Spielstand)."""
    out = {}
    for v, eig, geg in (("h", sh, sa), ("a", sa, sh)):
        elf = L[v]["elfer"] / 90.0
        gesamt = L[v]["rate_ges"] * L[v]["umsatz"] + elf
        if art == "tore":
            out[v] = np.full(3, gesamt * eig["T"] * geg["G"])
        elif art == "chancen":
            out[v] = np.full(3, gesamt * eig["A"] * geg["D"])
        else:
            paarung = float((L[v]["anteil"] * eig["A_k"] * geg["D_k"]).sum())          # Stärke gegen Schwäche je Kanal
            out[v] = L[v]["rate"] * L[v]["umsatz"] * paarung * eig["A_z"] * geg["D_z"][::-1] + elf * eig["A"] * geg["D"]
    return out


def spielfilm(r, zeit, konstant=False):
    """Exakte Ablaufrechnung. r[seite][Spielstand] Tore je Minute, zeit[6] Zeitprofil. Rückgabe: (Endstand-Matrix, Pausen-Matrix)."""
    P = np.zeros((MAXT + 1, MAXT + 1))
    P[0, 0] = 1.0
    pause = None
    i, j = np.indices(P.shape)
    zh = 1 + (i > j).astype(int) - (i < j).astype(int)
    for t in range(90):
        f = 1.0 if konstant else zeit[min(5, t // 15)]
        lh = (r["h"][1] if konstant else r["h"][zh]) * f
        la = (r["a"][1] if konstant else r["a"][2 - zh]) * f
        N = P * (1 - lh - la)
        N[1:, :] += (P * lh)[:-1, :]
        N[:, 1:] += (P * la)[:, :-1]
        N[MAXT, :] += (P * lh)[MAXT, :]
        N[:, MAXT] += (P * la)[:, MAXT]
        P = N
        if t == 44:
            pause = P.copy()
    return P, pause


def ankern(r, zeit, ziel_diff, ziel_ueber, linie, konstant=False):
    """Stärke vom Markt, Form vom Modell: Beide Raten werden so gestreckt (Faktor gesamt) und gegeneinander gekippt (Faktor
    Heim/Gast), dass „Heimsieg minus Auswärtssieg“ und „über <linie>“ der Vorgabe entsprechen. Das Verhalten je Spielstand
    (und damit die Form der Verteilung) bleibt das des Modells. Rückgabe: (Endstand-Matrix, Pausen-Matrix)."""
    i, j = np.indices((MAXT + 1, MAXT + 1))

    def lauf(ges, kipp):
        return spielfilm({"h": r["h"] * ges * kipp, "a": r["a"] * ges / kipp}, zeit, konstant)
    ges, kipp = 1.0, 1.0
    for _ in range(4):
        lo, hi = 0.3, 3.0
        for _ in range(18):
            ges = math.sqrt(lo * hi)
            Pm = lauf(ges, kipp)[0]
            lo, hi = (lo, ges) if Pm[i + j > linie].sum() > ziel_ueber else (ges, hi)
        lo, hi = 0.3, 3.0
        for _ in range(18):
            kipp = math.sqrt(lo * hi)
            Pm = lauf(ges, kipp)[0]
            lo, hi = (lo, kipp) if Pm[i > j].sum() - Pm[i < j].sum() > ziel_diff else (kipp, hi)
    return lauf(ges, kipp)


def maerkte(P, pause=None):
    i, j = np.indices(P.shape)
    m = {"Heimsieg": P[i > j].sum(), "Remis": P[i == j].sum(), "Auswärtssieg": P[i < j].sum(),
         "Beide treffen – Ja": P[(i > 0) & (j > 0)].sum(), "Heim zu null": P[j == 0].sum(), "Gast zu null": P[i == 0].sum(),
         "Tore Heim": float((P * i).sum()), "Tore Gast": float((P * j).sum())}
    for linie in (0.5, 1.5, 2.5, 3.5, 4.5):
        m[f"Über {linie}".replace(".", ",")] = P[i + j > linie].sum()
    m["Beide treffen – Nein"] = 1 - m["Beide treffen – Ja"]
    if pause is not None:
        m["1. Halbzeit über 0,5"] = 1 - pause[0, 0]
        m["1. Halbzeit Remis"] = pause[i == j].sum()
    return {k: float(v) for k, v in m.items()}
