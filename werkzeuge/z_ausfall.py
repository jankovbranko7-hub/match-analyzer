#!/usr/bin/env python3
"""System Z – Prüfung der Sportmonks-Ausfalldaten an alten Spielen (je freigeschalteter Liga).

  python3 -I werkzeuge/z_ausfall.py --cache DIR

1) Verlässlichkeit, gemessen an den echten Aufstellungen (Maß des Nutzers „ab 70 % je Liga“):
   Von den Stammspielern, die NEU fehlten (im Spiel davor noch im Kader, jetzt nicht) – wie viele standen in der Ausfallliste?
   Und umgekehrt: Von den gelisteten Spielern – wie viele standen wirklich nicht im Kader?
2) Beitrag zum Modell: Erklären fehlende Stammspieler die Tore über das hinaus, was das Zahlenmodell schon erwartet?
   Einmal mit der Sportmonks-Liste, einmal mit den wirklich Fehlenden (Obergrenze: perfekte Teamnews).

Vorbehalt: Alte Ausfalleinträge können bei Sportmonks nachträglich ergänzt worden sein (Enddatum erst im Nachhinein bekannt) –
die Rückschau zeigt die Liste also eher zu gut. Das echte Maß entsteht nur vorwärts (`z_tag.py` legt die Listen ab).
"""
import argparse
import collections
import difflib
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z_modell as zm  # noqa: E402
import z_sportmonks as zs  # noqa: E402

FS_NAME = {v: k for k, v in zm.LIGEN.items()}
P = print


def aktiv(a, datum):
    return (not a["von"] or a["von"] <= datum) and (not a["bis"] or a["bis"] >= datum)


def stamm_und_fehlende(spiele, abgaenge_raus=True):
    """Je Spiel und Seite: Stammspieler (≥5 Starts in den letzten 8), davon nicht im Kader / neu nicht im Kader / gelistet."""
    hist = collections.defaultdict(list)   # (team, saison) -> [(startelf, kader)] – Vorgeschichte beginnt je Saison neu
    out = {}
    jetzt = __import__("time").time()
    # Spieler, die das Team verlassen haben (ab diesem Spiel in dieser Saison nie wieder im Kader), zählen nicht als „fehlend“
    spaeter = collections.defaultdict(dict)   # (team, saison) -> {player_id: letzte Zeit im Kader}
    for m in spiele:
        if m["aufstellung"] and (m["zeit"] or 0) < jetzt:
            for l in m["aufstellung"]:
                spaeter[(l["pid"], m.get("saison"))][l["player_id"]] = m["zeit"]
    for m in spiele:
        if not m["aufstellung"] or (m["zeit"] or 0) >= jetzt:
            continue
        for seite, tid0 in (("h", m["heim_id"]), ("a", m["gast_id"])):
            tid = tid0
            noch_da = {p for p, t in spaeter[(tid0, m.get("saison"))].items() if t > m["zeit"]}
            letzte = max(spaeter[(tid0, m.get("saison"))].values(), default=0)
            start = {l["player_id"] for l in m["aufstellung"] if l["pid"] == tid and l["typ"] == zs.START}
            kader = {l["player_id"] for l in m["aufstellung"] if l["pid"] == tid}
            liste = {a["player_id"] for a in m["ausfaelle"] if a["pid"] == tid and aktiv(a, m["datum"])}
            h = hist[(tid, m.get("saison"))]
            if len(h) >= 5 and len(start) == 11:
                z = collections.Counter(p for s, _ in h[-8:] for p in s)
                stamm = {p for p, n in z.items() if n >= 5}
                if abgaenge_raus and m["zeit"] < letzte:   # beim jüngsten Spiel ist „kommt nie wieder“ noch nicht erkennbar
                    # nicht gelistet und nie wieder im Kader = vermutlich Abgang (kann auch eine lange, nie gemeldete Verletzung sein)
                    stamm = {p for p in stamm if p in noch_da or p in kader or p in liste}
                fehlt = stamm - kader
                neu = {p for p in fehlt if p in h[-1][1]}
                out[(m["id"], seite)] = {"stamm": stamm, "fehlt": fehlt, "neu": neu, "liste": liste, "kader": kader}
            if len(start) == 11:
                h.append((start, kader))
    return out


def zuordnen(sm, fs):
    """Sportmonks-Spiel -> FootyStats-Spiel (gleiche Anstoßzeit ±3 h, ähnlichster Heimname)."""
    nach_tag = collections.defaultdict(list)
    for i, m in enumerate(fs):
        nach_tag[m["date_unix"] // 86400].append(i)
    out = {}
    for m in sm:
        if not m["zeit"]:
            continue
        kand = [i for d in (-1, 0, 1) for i in nach_tag.get(m["zeit"] // 86400 + d, []) if abs(fs[i]["date_unix"] - m["zeit"]) <= 3 * 3600]
        if not kand:
            continue
        def aehnlich(i):
            return (difflib.SequenceMatcher(None, (m["heim"] or "").lower(), fs[i]["home_name"].lower()).ratio()
                    + difflib.SequenceMatcher(None, (m["gast"] or "").lower(), fs[i]["away_name"].lower()).ratio())
        b = max(kand, key=aehnlich)
        if aehnlich(b) >= 0.9:
            out[m["id"]] = b
    return out


def poisson_zusatz(y, lam, X):
    """Poisson-Regression mit festem Vorwert log(lam): y ~ lam · exp(b0 + X·b). -> (b, Standardfehler)"""
    X = np.column_stack([np.ones(len(y)), X])
    b = np.zeros(X.shape[1])
    for _ in range(50):
        mu = lam * np.exp(X @ b)
        H = X.T @ (X * mu[:, None])
        s = np.linalg.solve(H, X.T @ (y - mu))
        b += s
        if np.abs(s).max() < 1e-9:
            break
    return b, np.sqrt(np.diag(np.linalg.inv(H)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    arg = ap.parse_args()
    alle = [m for m in zm.lade5(arg.cache) if m["status"] == "complete"]
    F = zm.merkmale(alle)
    t0 = min(m["date_unix"] for m in alle) + 70 * 86400
    modell = zm.lerne(alle, F, [m["date_unix"] >= t0 and m["saison"] <= zm.LERN_BIS for m in alle])
    lh, la, _ = zm.rechne(modell, F)
    for liga, spiele in zs.lade(arg.cache).items():
        spiele = [m for m in spiele if m["aufstellung"]]
        info = stamm_und_fehlende(spiele)
        streng = stamm_und_fehlende(spiele, abgaenge_raus=False)
        P(f"\n===== {liga}: {len(spiele)} Spiele mit Aufstellung =====")
        P("1) Verlässlichkeit je Saison (Vorgeschichte je Saison neu; Spanne: untere Zahl zählt nie zurückgekehrte, nicht gelistete")
        P("   Spieler als verpasst, obere nimmt sie als Abgänge heraus)")
        for saison in sorted({m["saison"] for m in spiele}):
            ids = {m["id"] for m in spiele if m["saison"] == saison}
            def q(inf):
                n = sum(len(v["neu"]) for (i, _), v in inf.items() if i in ids)
                g = sum(len(v["neu"] & v["liste"]) for (i, _), v in inf.items() if i in ids)
                return n, g
            (n1, g1), (n2, g2) = q(streng), q(info)
            gel = sum(len(v["liste"]) for (i, _), v in info.items() if i in ids)
            P(f"  SPANNE {saison}: {g1} von {n1} = {g1 / max(n1, 1):.0%} bis {g2} von {n2} = {g2 / max(n2, 1):.0%}; Einträge im Archiv: {gel}")
        P("   Einzelwerte (obere Lesart):")
        for saison in sorted({m["saison"] for m in spiele}):
            ids = {m["id"] for m in spiele if m["saison"] == saison}
            neu = sum(len(v["neu"]) for (i, _), v in info.items() if i in ids)
            neu_gel = sum(len(v["neu"] & v["liste"]) for (i, _), v in info.items() if i in ids)
            fe = sum(len(v["fehlt"]) for (i, _), v in info.items() if i in ids)
            fe_gel = sum(len(v["fehlt"] & v["liste"]) for (i, _), v in info.items() if i in ids)
            gel = sum(len(v["liste"]) for (i, _), v in info.items() if i in ids)
            gel_ok = sum(len(v["liste"] - v["kader"]) for (i, _), v in info.items() if i in ids)
            P(f"  {saison}: neu fehlende Stammspieler {neu}, davon gelistet {neu_gel} = {neu_gel / max(neu, 1):.0%}"
              f" | alle fehlenden Stammspieler {fe}, gelistet {fe_gel} = {fe_gel / max(fe, 1):.0%}"
              f" | Gelistete {gel}, wirklich nicht im Kader {gel_ok} = {gel_ok / max(gel, 1):.0%}")
        # 2) Beitrag
        fs_idx = [i for i, m in enumerate(alle) if m["liga"] == FS_NAME[liga]]
        zu = zuordnen(spiele, [alle[i] for i in fs_idx])
        rows = []
        for m in spiele:
            if m["id"] in zu and (m["id"], "h") in info and (m["id"], "a") in info:
                i = fs_idx[zu[m["id"]]]
                if alle[i]["saison"] <= zm.LERN_BIS:
                    continue  # nur Spiele, die das Modell nicht gelernt hat
                h, a = info[(m["id"], "h")], info[(m["id"], "a")]
                rows.append((alle[i]["homeGoalCount"], alle[i]["awayGoalCount"], lh[i], la[i],
                             len(h["stamm"] & h["liste"]), len(a["stamm"] & a["liste"]), len(h["fehlt"]), len(a["fehlt"])))
        R = np.array(rows, dtype=float)
        P(f"2) Beitrag zum Modell: {len(R)} Spiele ab 2024/25 (zugeordnet {len(zu)} von {len(spiele)})")
        if len(R) < 200:
            P("   zu wenige Spiele für eine Aussage")
            continue
        y = np.concatenate([R[:, 0], R[:, 1]])
        lam = np.concatenate([R[:, 2], R[:, 3]])
        for titel, eig, geg in (("Sportmonks-Liste (gelistete Stammspieler)", (4, 5), (5, 4)),
                                ("wirklich fehlende Stammspieler (Obergrenze)", (6, 7), (7, 6))):
            X = np.column_stack([np.concatenate([R[:, eig[0]], R[:, eig[1]]]), np.concatenate([R[:, geg[0]], R[:, geg[1]]])])
            b, se = poisson_zusatz(y, lam, X)
            P(f"   {titel}: im Mittel {X[:, 0].mean():.2f} je Team")
            P(f"     je eigenem fehlenden Stammspieler: eigene Tore {np.expm1(b[1]):+.1%} (±{1.96 * se[1]:.1%})")
            P(f"     je fehlendem Stammspieler des Gegners: eigene Tore {np.expm1(b[2]):+.1%} (±{1.96 * se[2]:.1%})")


if __name__ == "__main__":
    main()
