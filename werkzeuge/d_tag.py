#!/usr/bin/env python3
"""System D („PDF-Regeln-System“, Version 2.4) – Tagesliste und Auswertung. Regeln: `SYSTEM-D.md`.

Wendet die FootyStats-Wettsysteme (PDFs des Nutzers vom 29.11.2026) so an, wie sie dort stehen:
  Regel 1 Über/Unter 2,5 · Regel 3 Tor in der 1. Halbzeit · Regel 5 Heim-xG-Vorteil (1X).
Auf Wunsch des Nutzers entfallen: Regel 4 „0:0 zur Pause“ (seit 2.1 – keine Live-Wetten) und Regel 2 „Europa-League-Kater“ (seit 2.2).
Seit Version 2.3 (Wunsch des Nutzers vom 30.11.2026, „Weg A“) zeigt die Liste **je Spiel nur eine Wette** – die erste der festen
Rangfolge Regel 3 → Regel 5 (1X Favorit) → Regel 1 → Regel 5 (1X Außenseiter); das Tippbuch führt weiter alle Wetten (`auswahl`).
Seit Version 2.4 (Wunsch des Nutzers vom 30.11.2026) zeigt die Liste **nur noch die Stufe „trifft oft“**: Regel 3 mit Combined
≥ 90 %, sonst Regel 5 als 1X-Favorit mit xG-Abstand ≥ 1,0 (`d_test.oft`). `--weg-a` zeigt zusätzlich die übrigen Weg-A-Wetten.
`--liga` nimmt einen oder mehrere Teile von FootyStats-Liganamen, durch Komma getrennt (z. B. "Germany Bundesliga,Italy Serie A").

Aufruf:  python3 -I werkzeuge/d_tag.py liste --cache <Ordner> [--tag JJJJ-MM-TT] [--liga <Teil des Namens>] [--zeilen 40] [--weg-a] [--alle] [--eintragen]
         python3 -I werkzeuge/d_tag.py gespielt <Spiel-ID> <Regel 1, 3 oder 5> <Quote>     (der Nutzer hat zu dieser Quote gespielt)
         python3 -I werkzeuge/d_tag.py auswertung --cache <Ordner>
"""
import argparse
import collections
import datetime
import json
import math
import os
import sys
import zoneinfo

S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, S)
import d_daten as dd  # noqa: E402
import d_modell as dm  # noqa: E402
import d_test as dt  # noqa: E402

BERLIN = zoneinfo.ZoneInfo("Europe/Berlin")
BUCH = os.path.join(os.path.dirname(S), "system-d", "tipps.jsonl")
NAMEN = {1: "Regel 1 · Über/Unter 2,5", 3: "Regel 3 · Tor in der 1. Halbzeit",
         5: "Regel 5 · Heim-xG-Vorteil (1X)"}
RANGNAME = {r: n for r, _, n in dt.RANGFOLGE}


def rang(z):
    """Rang einer Wette nach Weg A: 1 = Regel 3, 2 = Regel 5 (1X Favorit), 3 = Regel 1, 4 = Regel 5 (1X Außenseiter)."""
    return {3: 1, 1: 3}.get(z["regel"]) or (2 if z.get("zweig") == "favorit" else 4)


def gilt_ab(z):
    return math.floor(100 / (z["vorteil"] + 1 / z["quote"])) / 100


def zeit(z):
    return datetime.datetime.fromtimestamp(z, BERLIN)


def tageszeilen(sp, tag, liga=None):
    """Alle Wetten des Tages nach den Regeln 1, 3 und 5. Rückgabe (Zeilen, Zahl der Spiele des Tages)."""
    ligasp = [m for m in sp if m["art"] == "Liga"]
    runden = collections.Counter((m["liga"], m["roundID"]) for m in ligasp)
    ligen = [x.strip().lower() for x in liga.split(",") if x.strip()] if liga else []
    hist = collections.defaultdict(list)
    out, spiele = [], 0
    for m in ligasp:
        H, A = hist[(m["liga"], m["homeID"])], hist[(m["liga"], m["awayID"])]
        regulaer = runden[(m["liga"], m["roundID"])] >= 10
        if m["status"] == "complete":
            if regulaer:
                dt.nachtragen(m, H, A)
            continue
        if zeit(m["date_unix"]).strftime("%Y-%m-%d") != tag or (ligen and not any(x in m["liga"].lower() for x in ligen)):
            continue
        spiele += 1
        kopf = dict(id=m["id"], tag=tag, anstoss=zeit(m["date_unix"]).strftime("%H:%M"), liga=m["liga"],
                    paarung=f"{m['home_name']} – {m['away_name']}")
        if not regulaer:
            continue
        z = dt.merkmale(m, H, A)
        # ---- Regel 1: Über/Unter 2,5
        x = dt.r1(z)
        if x:
            k = (z["o25"][0] + z["o25"][1]) / 2
            ueber = x[3] == "über"
            out.append(dict(kopf, regel=1, wette="Über 2,5" if ueber else "Unter 2,5", quote=x[2], treffer_markt="Über 2,5" if ueber else "Unter 2,5",
                            grund=(f"Combined {100 * (k if ueber else 1 - k):.0f} % (Heim daheim {100 * (z['o25'][0] if ueber else 1 - z['o25'][0]):.0f} %, "
                                   f"Gast auswärts {100 * (z['o25'][1] if ueber else 1 - z['o25'][1]):.0f} %) gegen Quote {100 / x[2]:.0f} %"),
                            vorteil=round(x[4], 4), sort=x[4]))
        # ---- Regel 3: Tor in der 1. Halbzeit
        x = dt.r3(z)
        if x:
            k = (z["fh"][0] + z["fh"][1]) / 2
            out.append(dict(kopf, regel=3, wette="Über 0,5 Tore 1. Halbzeit", quote=x[2], treffer_markt="1. Halbzeit: Tor",
                            grund=(f"Combined {100 * k:.0f} % (Heim daheim {100 * z['fh'][0]:.0f} %, Gast auswärts {100 * z['fh'][1]:.0f} %) "
                                   f"gegen Quote {100 / x[2]:.0f} %"), vorteil=round(x[4], 4), sort=x[4]))
        # ---- Regel 5: Heim-xG-Vorteil
        x = dt.r5(z)
        if x:
            out.append(dict(kopf, regel=5, wette="Doppelte Chance 1X", quote=round(x[2], 2), treffer_markt="1X", zweig=x[3],
                            grund=(f"xG-Differenz Heim daheim {z['xgd'][0]:+.2f}, Gast auswärts {z['xgd'][1]:+.2f} (Abstand {x[4]:.2f}); "
                                   + ("1X ist der Außenseiter" if x[3] == "außenseiter" else "1X ist Favorit, xG-Abstand größer als Quoten-Abstand")),
                            vorteil=round(x[4], 3), sort=x[4]))
        oft_marke(m, z, [r for r in out if r["id"] == m["id"]])
    # ---- Weg A (seit 2.3): je Spiel ist genau eine Wette die Auswahl – die erste der Rangfolge
    erste = {}
    for z in out:
        z["rang"] = rang(z)
        if z["id"] not in erste or z["rang"] < erste[z["id"]]["rang"]:
            erste[z["id"]] = z
    for z in out:
        z["auswahl"] = erste[z["id"]] is z
    return out, spiele


def oft_marke(m, z, zeilen):
    """Setzt in den Zeilen eines Spiels `oft` (Stufe „trifft oft“, seit 2.4): höchstens eine Zeile je Spiel ist True."""
    x = dt.oft(z)
    for r in zeilen:
        r["oft"] = bool(x) and r["regel"] == x[0] and (x[0] != 5 or r.get("zweig") == "favorit")


def liste(arg):
    sp, fehl = dd.laufend(arg.cache, ligen=[x.strip().lower() for x in arg.liga.split(",") if x.strip()] if arg.liga else None)
    tag = arg.tag or datetime.datetime.now(BERLIN).strftime("%Y-%m-%d")
    zeilen, spiele = tageszeilen(sp, tag, arg.liga)
    P = print
    P(f"# System D · PDF-Regeln-System · {tag}" + (f" · {arg.liga}" if arg.liga else ""))
    wahl = sorted((z for z in zeilen if z["auswahl"]), key=lambda z: (z["rang"], z["anstoss"], z["liga"], z["id"]))
    oft = sorted((z for z in zeilen if z["oft"]), key=lambda z: (z["anstoss"], z["liga"], z["id"]))
    P(f"Stand {datetime.datetime.now(BERLIN).strftime('%d.%m.%Y %H:%M')} · Ligaspiele des Tages: {spiele} · gezeigt: {len(oft)} "
      f"(Stufe „trifft oft“) · Spiele mit Wette nach Weg A: {len(wahl)} · Wetten nach den Regeln zusammen: {len(zeilen)} ("
      + " · ".join(f"Regel {r}: {sum(1 for z in zeilen if z['regel'] == r)}" for r in (1, 3, 5)) + ")"
      + (f" · ACHTUNG, nicht frisch abrufbar (alter Stand aus dem Cache, Quoten können veraltet sein): {', '.join(fehl)}" if fehl else ""))
    P("\nDie Regeln stammen aus den FootyStats-PDFs (Über/Unter 2,5 · Tor 1. Halbzeit · Heim-xG-Vorteil). Kein Gewinnversprechen: Im Rückblick (94.077 Spiele) lag jede der Regeln "
      "zur üblichen Quote im Minus. Einsatz je Wette: eine Einheit.")
    P("\nGezeigt wird nur die Stufe „trifft oft“: Regel 3 mit Combined ab 90 %, sonst Regel 5 als 1X-Favorit mit xG-Abstand ab 1,0 – "
      "je Spiel höchstens eine Wette. Im Rückblick trafen diese Wetten zu rund 78 % bei einer mittleren Quote um 1,23; der Ertrag je "
      "Einsatz lag trotzdem im Minus (−3,2 % | −5,2 %). Eine verlorene Wette kostet den Gewinn von rund vier gewonnenen. "
      "Alle anderen Wetten stehen weiter im Tippbuch.")

    def text(z):
        return (f"- {z['anstoss']} · {z['liga']} · {z['paarung']} · **{z['wette']}** · Quote {z['quote']:.2f}"
                + (" (aus Sieg- und Remis-Quote gebaut)" if z["regel"] == 5 else "") + f" · Regel {z['regel']} · {z['grund']}"
                + (f" · Vorteil laut Regel {100 * z['vorteil']:+.0f} Punkte · gilt, solange deine Quote über {gilt_ab(z):.2f} liegt"
                   if z["regel"] in (1, 3) else ""))
    P(f"\n## Stufe „trifft oft“ – {len(oft)} Wette(n)" + (f", gezeigt die ersten {arg.zeilen}" if len(oft) > arg.zeilen else "") + " (nach Anstoß)")
    if not oft:
        P("- keine – an diesem Tag erfüllt kein Spiel die Bedingung")
    for z in oft[:arg.zeilen]:
        P(text(z))
    oft_ids = {z["id"] for z in oft}
    rest = sorted((z for z in wahl if z["id"] not in oft_ids), key=lambda z: (z["anstoss"], z["liga"], z["id"]))
    P(f"\nNicht gezeigt: {len(rest)} weitere Spiel(e), in denen die Regeln eine Wette anzeigen, die Bedingung „trifft oft“ aber nicht erfüllt ist.")
    if arg.weg_a:
        P(f"\n## Zum Nachsehen: die übrigen Wetten nach Weg A – {len(rest)}")
        for z in rest[:arg.zeilen]:
            P(text(z))
    if arg.alle:
        for r in (1, 3, 5):
            t = sorted((z for z in zeilen if z["regel"] == r), key=lambda z: -z["sort"])
            P(f"\n## Zum Nachsehen: alle Wetten nach {NAMEN[r]} – {len(t)}")
            if not t:
                P("- keine")
            for z in t:
                P(text(z) + (" · gezeigt (trifft oft)" if z["oft"] else ""))
    if arg.eintragen:
        os.makedirs(os.path.dirname(BUCH), exist_ok=True)
        alt = [json.loads(x) for x in open(BUCH)] if os.path.exists(BUCH) else []
        neu = {(z["id"], z["regel"]): {k: v for k, v in z.items() if k != "sort"} for z in zeilen}
        behalten = [a for a in alt if (a["id"], a["regel"]) not in neu or a.get("gespielt") or a.get("fertig")]
        fest = {(a["id"], a["regel"]) for a in behalten}
        with open(BUCH, "w") as f:
            for a in behalten + [v for k, v in neu.items() if k not in fest]:
                f.write(json.dumps(a, ensure_ascii=False) + "\n")
        P(f"\nTippbuch: {len(neu)} Zeilen des Tages eingetragen oder aufgefrischt (system-d/tipps.jsonl).")


def gespielt(arg):
    alt = [json.loads(x) for x in open(BUCH)]
    n = 0
    for a in alt:
        if str(a["id"]) == str(arg.id) and a["regel"] == int(arg.regel):
            a["gespielt"] = float(arg.quote)
            n += 1
    with open(BUCH, "w") as f:
        for a in alt:
            f.write(json.dumps(a, ensure_ascii=False) + "\n")
    print(f"{n} Zeile(n) als gespielt vermerkt (Quote {arg.quote}).")


def auswertung(arg):
    alt = [json.loads(x) for x in open(BUCH)] if os.path.exists(BUCH) else []
    sp, fehl = dd.laufend(arg.cache, ligen=sorted({a["liga"].lower() for a in alt if not a.get("fertig")})) if alt else ([], [])
    je = {m["id"]: m for m in sp}
    for a in alt:
        m = je.get(a["id"])
        if not m or m["status"] != "complete":
            continue
        gh, ga, hth, hta = m["homeGoalCount"], m["awayGoalCount"], m["ht_goals_team_a"] or 0, m["ht_goals_team_b"] or 0
        a["fertig"], a["ergebnis"], a["pause"] = True, f"{gh}:{ga}", f"{hth}:{hta}"
        if a["regel"] in NAMEN:
            a["treffer"] = bool(dm.treffer(a["treffer_markt"], gh, ga, hth, hta))
    if alt:
        with open(BUCH, "w") as f:
            for a in alt:
                f.write(json.dumps(a, ensure_ascii=False) + "\n")
    P = print
    P("# System D · Auswertung")
    if fehl:
        P(f"- ACHTUNG, nicht frisch abrufbar (Ergebnisse können fehlen): {', '.join(fehl)}")
    P(f"- Zeilen im Tippbuch: {len(alt)} · ausgewertet: {sum(1 for a in alt if a.get('fertig'))}")

    def gewinn(a, q):
        return (q - 1) if a["treffer"] else -1.0

    def summe(name, t):
        if not t:
            return P(f"- {name}: noch keine ausgewertete Wette")
        w = [gewinn(a, a["quote"]) for a in t]
        P(f"- {name}: {len(t)} · Treffer {sum(a['treffer'] for a in t)} ({100 * sum(a['treffer'] for a in t) / len(t):.0f} %) · "
          f"mittlere Quote {sum(a['quote'] for a in t) / len(t):.2f} · Gewinn/Verlust {sum(w):+.2f} Einheiten ({100 * sum(w) / len(w):+.1f} % je Einsatz)")
    neu = [a for a in alt if a.get("fertig") and "auswahl" in a]
    P("\n## Stufe „trifft oft“ (gezeigt seit Version 2.4)")
    summe("gezeigte Wetten", [a for a in neu if a.get("oft")])
    summe("davon Regel 3 (Combined ab 90 %)", [a for a in neu if a.get("oft") and a["regel"] == 3])
    summe("davon Regel 5 (1X Favorit, xG-Abstand ab 1,0)", [a for a in neu if a.get("oft") and a["regel"] == 5])
    P("\n## Zum Vergleich: eine Wette je Spiel nach Weg A (nicht mehr gezeigt, im Tippbuch mitgeführt)")
    summe("Weg-A-Wetten", [a for a in neu if a["auswahl"]])
    summe("Weg-A-Wetten in Spielen ohne „trifft oft“", [a for a in neu if a["auswahl"] and not any(
        b.get("oft") for b in neu if b["id"] == a["id"])])
    summe("alle übrigen Wetten nach den Regeln", [a for a in neu if not a["auswahl"] and not a.get("oft")])
    for r in (1, 2, 3, 4):
        summe(f"Weg A, Rang {r} ({RANGNAME[r]})", [a for a in neu if a["auswahl"] and a.get("rang") == r])
    for r in (1, 3, 5):
        t = [a for a in alt if a.get("fertig") and a["regel"] == r]
        P(f"\n## {NAMEN[r]}")
        if not t:
            P("- noch keine ausgewertete Wette")
            continue
        w = [gewinn(a, a["quote"]) for a in t]
        P(f"- alle Wetten nach Regel: {len(t)} · Treffer {sum(a['treffer'] for a in t)} ({100 * sum(a['treffer'] for a in t) / len(t):.0f} %) · "
          f"mittlere Quote {sum(a['quote'] for a in t) / len(t):.2f} · Gewinn/Verlust {sum(w):+.2f} Einheiten ({100 * sum(w) / len(w):+.1f} % je Einsatz)")
    g = [a for a in alt if a.get("fertig") and a.get("gespielt")]
    P(f"\n## Vom Nutzer gespielt: {len(g)}")
    w = [gewinn(a, a["gespielt"]) for a in g]
    if w:
        P(f"- Wetten {len(w)} · Treffer {sum(x > 0 for x in w)} · Gewinn/Verlust {sum(w):+.2f} Einheiten ({100 * sum(w) / len(w):+.1f} % je Einsatz)")
    for a in g:
        P(f"  - {a['tag']} · {a['paarung']} · Regel {a['regel']} {a['wette']} · gespielt {a['gespielt']:.2f} · Ergebnis {a['ergebnis']} (Pause {a['pause']})")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="was", required=True)
    a = sub.add_parser("liste")
    a.add_argument("--cache", required=True); a.add_argument("--tag"); a.add_argument("--liga")
    a.add_argument("--zeilen", type=int, default=40); a.add_argument("--eintragen", action="store_true")
    a.add_argument("--weg-a", action="store_true", help="zusätzlich die übrigen Weg-A-Wetten zeigen (zum Nachsehen)")
    a.add_argument("--alle", action="store_true", help="zusätzlich alle Wetten je Regel zeigen (zum Nachsehen)")
    a = sub.add_parser("gespielt")
    a.add_argument("id"); a.add_argument("regel"); a.add_argument("quote")
    a = sub.add_parser("auswertung")
    a.add_argument("--cache", required=True)
    arg = ap.parse_args()
    {"liste": liste, "gespielt": gespielt, "auswertung": auswertung}[arg.was](arg)


if __name__ == "__main__":
    main()
