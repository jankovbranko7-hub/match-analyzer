#!/usr/bin/env python3
"""System E („Filter-System“, Version 1.0) – Tagesliste und Auswertung. Regeln: `SYSTEM-E.md`, Rechnung: `e_regeln.py`.

Wendet die Suchfilter der drei FootyStats-PDFs (Nutzer, 30.11.2026) so an, wie sie dort stehen:
  Regel 1 Starkes Heimteam · Regel 2 Starkes Auswärtsteam · Regel 3 Beide treffen (Suche) ·
  Regel 4 Beide treffen (Prüfliste) · Regel 5 Tore satt.
`--liga` nimmt einen oder mehrere Teile von FootyStats-Liganamen, durch Komma getrennt (z. B. "Germany Bundesliga,Italy Serie A").

Aufruf:  python3 -I werkzeuge/e_tag.py liste --cache <Ordner> [--tag JJJJ-MM-TT] [--liga <Teil des Namens>] [--zeilen 8] [--eintragen]
         python3 -I werkzeuge/e_tag.py gespielt <Spiel-ID> <Regel 1–5> <Quote>     (der Nutzer hat zu dieser Quote gespielt)
         python3 -I werkzeuge/e_tag.py auswertung --cache <Ordner>
"""
import argparse
import collections
import datetime
import json
import os
import re
import sys
import zoneinfo

S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, S)
import e_daten as ed  # noqa: E402
import e_regeln as er  # noqa: E402

BERLIN = zoneinfo.ZoneInfo("Europe/Berlin")
BUCH = os.path.join(os.path.dirname(S), "system-e", "tipps.jsonl")
MINDEST = {1: er.Q_SIEG, 2: er.Q_SIEG, 3: er.Q_BTTS, 4: er.Q_BTTS_LISTE, 5: er.Q_UEBER}
FELD = {1: "odds_ft_1", 2: "odds_ft_2", 3: "odds_btts_yes", 4: "odds_btts_yes", 5: "odds_ft_over25"}
REIHE = {1: "mit der höchsten PPG daheim", 2: "mit der höchsten PPG auswärts", 3: "mit dem höchsten BTTS-Rang",
         4: "mit dem höchsten BTTS-Rang", 5: "mit den höchsten AVG Goals"}
RUECKBLICK = {1: "−5,4 % | −6,4 %", 2: "−6,9 % | −14,1 %", 3: "−3,9 % | −4,4 %", 4: "nur 37 Wetten in sechseinhalb Jahren – keine Aussage",
              5: "−6,6 % | −12,2 % (196 Wetten)"}


def komma(t):
    """Deutsche Schreibweise: 2.15 → 2,15 (nur zwischen Ziffern)."""
    return re.sub(r"(?<=\d)\.(?=\d)", ",", t)


def zeit(z):
    return datetime.datetime.fromtimestamp(z, BERLIN)


def treffer(regel, gh, ga):
    return {1: gh > ga, 2: ga > gh, 3: gh > 0 and ga > 0, 4: gh > 0 and ga > 0, 5: gh + ga > 2}[regel]


def tageszeilen(sp, tag, liga=None):
    """Alle Wetten des Tages nach den Regeln 1–5. Rückgabe (Zeilen, Zahl der Spiele, Spiele ohne Quote, Spiele mit zu wenig
    Spielen, Spiele mit Widerspruch zwischen Regel 1 und 2)."""
    runden = collections.Counter((m["liga"], m["roundID"]) for m in sp)
    ligen = [x.strip().lower() for x in liga.split(",") if x.strip()] if liga else []
    hist = collections.defaultdict(list)
    out, spiele, ohne_quote, zu_frueh, wider = [], 0, 0, 0, []
    for m in sp:
        H, A = hist[(m["liga"], m["homeID"])], hist[(m["liga"], m["awayID"])]
        regulaer = runden[(m["liga"], m["roundID"])] >= 10
        if m["status"] == "complete":
            if regulaer:
                er.nachtragen(m, H, A)
            continue
        if zeit(m["date_unix"]).strftime("%Y-%m-%d") != tag or (ligen and not any(x in m["liga"].lower() for x in ligen)):
            continue
        spiele += 1
        if not regulaer:
            continue
        z = er.merkmale(m, H, A)
        if "ppg" not in z or z["nhh"] < er.MIND_SPIELE or z["naa"] < er.MIND_SPIELE:
            zu_frueh += 1
            continue
        if not all((m.get(f) or 0) > 1 for f in ("odds_ft_1", "odds_ft_2", "odds_btts_yes", "odds_ft_over25")):
            ohne_quote += 1
        kopf = dict(id=m["id"], tag=tag, anstoss=zeit(m["date_unix"]).strftime("%H:%M"), liga=m["liga"],
                    paarung=f"{m['home_name']} – {m['away_name']}")
        if er.widerspruch(z):
            wider.append(f"{kopf['anstoss']} · {kopf['liga']} · {kopf['paarung']} (PPG daheim {z['ppg'][0]:.2f}, PPG auswärts {z['ppg'][1]:.2f})")
        punkte = sum(ok for _, ok in er.pruefliste(z))
        for r in (1, 2, 3, 4, 5):
            x = er.REGELN[r](z)
            if x:
                out.append(dict(kopf, regel=r, wette=er.WETTE[r], quote=x[2], zahl=round(x[3], 4), grund=er.grund(r, z),
                                **({"pruefliste": punkte} if r in (3, 4) else {})))
    return out, spiele, ohne_quote, zu_frueh, wider


def liste(arg):
    sp, fehl = ed.laufend(arg.cache, ligen=[x.strip().lower() for x in arg.liga.split(",") if x.strip()] if arg.liga else None)
    tag = arg.tag or datetime.datetime.now(BERLIN).strftime("%Y-%m-%d")
    zeilen, spiele, ohne_quote, zu_frueh, wider = tageszeilen(sp, tag, arg.liga)

    def P(t=""):
        print(komma(t))
    P(f"# System E · Filter-System · {tag}" + (f" · {arg.liga}" if arg.liga else ""))
    print(f"Stand {datetime.datetime.now(BERLIN).strftime('%d.%m.%Y %H:%M')} · Ligaspiele des Tages: {spiele} · Wetten nach den Regeln: "
      + " · ".join(f"Regel {r}: {sum(1 for z in zeilen if z['regel'] == r)}" for r in (1, 2, 3, 4, 5))
      + (f" · {ohne_quote} Spiel(e) noch ohne vollständige Quoten (später noch einmal laufen lassen)" if ohne_quote else "")
      + (f" · {zu_frueh} Spiel(e) nicht bewertet (ein Team hat weniger als {er.MIND_SPIELE} Spiele am Spielort)" if zu_frueh else "")
      + (f" · ACHTUNG, nicht frisch abrufbar (alter Stand aus dem Cache, Quoten können veraltet sein): {', '.join(fehl)}" if fehl else ""))
    P("\nDie Regeln sind die Suchfilter aus den FootyStats-PDFs (Match Search · Betting on BTTS · Match Feed). Kein Gewinnversprechen: "
      "Im Rückblick (64.172 Spiele, 2020/21 bis 30.11.2026) lag jede der Regeln zur FootyStats-Quote im Minus. Einsatz je Wette: eine Einheit.")
    je_spiel = collections.defaultdict(list)
    for z in zeilen:
        je_spiel[z["id"]].append(z)
    for r in (1, 2, 3, 4, 5):
        t = sorted((z for z in zeilen if z["regel"] == r), key=lambda z: (-z["zahl"], z["anstoss"], z["id"]))
        P(f"\n## {er.NAMEN[r]} → {er.WETTE[r]} – {len(t)} Wette(n)" + (f", gezeigt die {arg.zeilen} {REIHE[r]}" if len(t) > arg.zeilen else "")
          + f" · Rückblick: {RUECKBLICK[r]}")
        if not t:
            P("- keine")
        for z in t[:arg.zeilen]:
            auch = [f"Regel {x['regel']}" for x in je_spiel[z["id"]] if x["regel"] != r]
            P(f"- {z['anstoss']} · {z['liga']} · {z['paarung']} · **{z['wette']}** · Quote {z['quote']:.2f} · {z['grund']}"
              + (f" · Prüfliste {z['pruefliste']} von 7" if r == 3 else "")
              + f" · gilt nur, wenn deine Quote mindestens {MINDEST[r]:.2f} ist"
              + (f" · im selben Spiel auch {', '.join(auch)}" if auch else ""))
    if wider:
        P("\n## Beide Teams stark – keine Wette nach Regel 1 und 2 (Widerspruch)")
        for w in wider:
            P(f"- {w}")
    if arg.eintragen:
        os.makedirs(os.path.dirname(BUCH), exist_ok=True)
        alt = [json.loads(x) for x in open(BUCH)] if os.path.exists(BUCH) else []
        neu = {(z["id"], z["regel"]): z for z in zeilen}
        behalten = [a for a in alt if (a["id"], a["regel"]) not in neu or a.get("gespielt") or a.get("fertig")]
        fest = {(a["id"], a["regel"]) for a in behalten}
        with open(BUCH, "w") as f:
            for a in behalten + [v for k, v in neu.items() if k not in fest]:
                f.write(json.dumps(a, ensure_ascii=False) + "\n")
        P(f"\nTippbuch: {len(neu)} Zeilen des Tages eingetragen oder aufgefrischt (system-e/tipps.jsonl).")


def gespielt(arg):
    alt = [json.loads(x) for x in open(BUCH)] if os.path.exists(BUCH) else []
    n = 0
    for a in alt:
        if str(a["id"]) == str(arg.id) and a["regel"] == int(arg.regel):
            a["gespielt"] = float(arg.quote.replace(",", "."))
            n += 1
    with open(BUCH, "w") as f:
        for a in alt:
            f.write(json.dumps(a, ensure_ascii=False) + "\n")
    print(f"{n} Zeile(n) als gespielt vermerkt (Quote {arg.quote}).")


def auswertung(arg):
    alt = [json.loads(x) for x in open(BUCH)] if os.path.exists(BUCH) else []
    sp, fehl = ed.laufend(arg.cache, ligen=sorted({a["liga"].lower() for a in alt if not a.get("fertig")})) if any(not a.get("fertig") for a in alt) else ([], [])
    je = {m["id"]: m for m in sp}
    for a in alt:
        m = je.get(a["id"])
        if not m or m["status"] != "complete":
            continue
        gh, ga = m["homeGoalCount"], m["awayGoalCount"]
        a["fertig"], a["ergebnis"], a["treffer"] = True, f"{gh}:{ga}", bool(treffer(a["regel"], gh, ga))
    if alt:
        with open(BUCH, "w") as f:
            for a in alt:
                f.write(json.dumps(a, ensure_ascii=False) + "\n")
    P = print
    P("# System E · Auswertung")
    if fehl:
        P(f"- ACHTUNG, nicht frisch abrufbar (Ergebnisse können fehlen): {', '.join(fehl)}")
    P(f"- Zeilen im Tippbuch: {len(alt)} · ausgewertet: {sum(1 for a in alt if a.get('fertig'))} · offen: {sum(1 for a in alt if not a.get('fertig'))}")

    def gewinn(a, q):
        return (q - 1) if a["treffer"] else -1.0

    def summe(t, q=lambda a: a["quote"]):
        w = [gewinn(a, q(a)) for a in t]
        return (f"{len(t)} · Treffer {sum(a['treffer'] for a in t)} ({100 * sum(a['treffer'] for a in t) / len(t):.0f} %) · "
                f"mittlere Quote {sum(q(a) for a in t) / len(t):.2f} · Gewinn/Verlust {sum(w):+.2f} Einheiten ({100 * sum(w) / len(w):+.1f} % je Einsatz)")
    for r in (1, 2, 3, 4, 5):
        t = [a for a in alt if a.get("fertig") and a["regel"] == r]
        P(f"\n## {er.NAMEN[r]}")
        if not t:
            P("- noch keine ausgewertete Wette")
            continue
        P(f"- alle Wetten nach Regel: {summe(t)}")
        if r == 3:
            for name, f in (("davon Quote ≥ 1,80", lambda a: a["quote"] >= 1.80 - er.EPS), ("davon Prüfliste 5–7 von 7", lambda a: a.get("pruefliste", 0) >= 5)):
                u = [a for a in t if f(a)]
                if u:
                    P(f"  - {name}: {summe(u)}")
    g = [a for a in alt if a.get("fertig") and a.get("gespielt")]
    P(f"\n## Vom Nutzer gespielt: {len(g)}" + (f" (dazu {sum(1 for a in alt if a.get('gespielt') and not a.get('fertig'))} noch offen)" if any(a.get("gespielt") and not a.get("fertig") for a in alt) else ""))
    if g:
        P(f"- Wetten {summe(g, lambda a: a['gespielt'])}")
    for a in g:
        P(f"  - {a['tag']} · {a['paarung']} · Regel {a['regel']} {a['wette']} · gespielt {a['gespielt']:.2f} · Ergebnis {a['ergebnis']} · {'Treffer' if a['treffer'] else 'verloren'}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="was", required=True)
    a = sub.add_parser("liste")
    a.add_argument("--cache", required=True); a.add_argument("--tag"); a.add_argument("--liga")
    a.add_argument("--zeilen", type=int, default=8); a.add_argument("--eintragen", action="store_true")
    a = sub.add_parser("gespielt")
    a.add_argument("id"); a.add_argument("regel"); a.add_argument("quote")
    a = sub.add_parser("auswertung")
    a.add_argument("--cache", required=True)
    arg = ap.parse_args()
    {"liste": liste, "gespielt": gespielt, "auswertung": auswertung}[arg.was](arg)


if __name__ == "__main__":
    main()
