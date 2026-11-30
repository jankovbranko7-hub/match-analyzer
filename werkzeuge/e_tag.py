#!/usr/bin/env python3
"""System E („Filter-System“, Version 2.0) – Tagesliste und Auswertung. Regeln: `SYSTEM-E.md`, Rechnung: `e_regeln.py`.

Gespielt werden zwei Regeln (Suchfilter der FootyStats-PDFs, mit xG geschärft):
  Regel A Beide treffen (Kern) · Regel B Starkes Heimteam mit echter Stärke.
Nur beobachtet (ins Tippbuch, nicht in die Liste): die Regeln 1, 2, 3, 5 der Version 1.0, soweit sie nicht A oder B sind.
`--liga` nimmt einen oder mehrere Teile von FootyStats-Liganamen, durch Komma getrennt (z. B. "Germany Bundesliga,Italy Serie A").

Aufruf:  python3 -I werkzeuge/e_tag.py liste --cache <Ordner> [--tag JJJJ-MM-TT] [--liga <Teil des Namens>] [--zeilen 20] [--eintragen]
         python3 -I werkzeuge/e_tag.py gespielt <Spiel-ID> <Regel A oder B> <Quote>     (der Nutzer hat zu dieser Quote gespielt)
         python3 -I werkzeuge/e_tag.py auswertung --cache <Ordner>
"""
import argparse
import collections
import datetime
import json
import math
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
MINDEST = {"A": er.Q_KERN, "B": er.Q_SIEG}
NACHLASS = {"A": 0.05, "B": 0.0}       # so weit darf die eigene Quote unter der Listen-Quote liegen
RUECKBLICK = {"A": "+0,2 % | +5,9 % | +0,6 % – zusammen +1,5 % (±5,1; 1395 Wetten): um die Null",
              "B": "−2,6 % | −0,1 % | −2,8 % – zusammen −1,8 % (±3,8; 3736 Wetten): leichtes Minus"}
TREFFER = {"Heimsieg": lambda h, a: h > a, "Auswärtssieg": lambda h, a: a > h, "Beide treffen – Ja": lambda h, a: h > 0 and a > 0,
           "Über 2,5": lambda h, a: h + a > 2}


def komma(t):
    """Deutsche Schreibweise: 2.15 → 2,15 (nur zwischen Ziffern)."""
    return re.sub(r"(?<=\d)\.(?=\d)", ",", t)


def zeit(z):
    return datetime.datetime.fromtimestamp(z, BERLIN)


def eigene_mindestquote(regel, quote):
    """Preis-Regel: Regel A höchstens 0,05 unter der Listen-Quote, Regel B mindestens die Listen-Quote – nie unter der Mindestquote."""
    return max(MINDEST[regel], math.ceil((quote - NACHLASS[regel]) * 100 - 1e-9) / 100)


def tageszeilen(sp, tag, liga=None):
    """Alle Wetten des Tages. Rückgabe (Zeilen, Zahl der Spiele, Spiele ohne Quote, Spiele mit zu wenig Spielen, Spiele ohne xG,
    Spiele mit Widerspruch zwischen Regel 1 und 2). Zeilen mit art „spiel“ (Regel A, B) oder „beobachtung“."""
    runden = collections.Counter((m["liga"], m["roundID"]) for m in sp)
    ligen = [x.strip().lower() for x in liga.split(",") if x.strip()] if liga else []
    hist = collections.defaultdict(list)
    out, spiele, ohne_quote, zu_frueh, ohne_xg, wider = [], 0, 0, 0, 0, []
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
        if "xg" not in z:
            ohne_xg += 1
        if not all((m.get(f) or 0) > 1 for f in ("odds_ft_1", "odds_ft_2", "odds_btts_yes", "odds_btts_no")):
            ohne_quote += 1
        kopf = dict(id=m["id"], tag=tag, anstoss=zeit(m["date_unix"]).strftime("%H:%M"), liga=m["liga"],
                    paarung=f"{m['home_name']} – {m['away_name']}")
        if er.widerspruch(z):
            wider.append(f"{kopf['anstoss']} · {kopf['liga']} · {kopf['paarung']} (PPG daheim {z['ppg'][0]:.2f}, PPG auswärts {z['ppg'][1]:.2f})")
        for r, f in er.SPIEL.items():
            x = f(z)
            if x:
                out.append(dict(kopf, regel=r, art="spiel", wette=er.WETTE[r], quote=x[2], markt=round(x[1], 4), zahl=round(x[3], 4),
                                grund=er.grund(r, z), mindestquote=eigene_mindestquote(r, x[2])))
        for r, f in er.BEOBACHTUNG.items():
            x = f(z)
            if x:
                out.append(dict(kopf, regel="b" + r, art="beobachtung", wette=er.BEOB_WETTE[r], quote=x[2], zahl=round(x[3], 4)))
    return out, spiele, ohne_quote, zu_frueh, ohne_xg, wider


def liste(arg):
    sp, fehl = ed.laufend(arg.cache, ligen=[x.strip().lower() for x in arg.liga.split(",") if x.strip()] if arg.liga else None)
    tag = arg.tag or datetime.datetime.now(BERLIN).strftime("%Y-%m-%d")
    zeilen, spiele, ohne_quote, zu_frueh, ohne_xg, wider = tageszeilen(sp, tag, arg.liga)

    def P(t=""):
        print(komma(t))
    print(f"# System E · Filter-System (Version 2.0) · {tag}" + (f" · {arg.liga}" if arg.liga else ""))
    print(f"Stand {datetime.datetime.now(BERLIN).strftime('%d.%m.%Y %H:%M')} · Ligaspiele des Tages: {spiele} · Wetten: "
          + " · ".join(f"Regel {r}: {sum(1 for z in zeilen if z['regel'] == r)}" for r in er.SPIEL)
          + (f" · {ohne_quote} Spiel(e) noch ohne vollständige Quoten (später noch einmal laufen lassen)" if ohne_quote else "")
          + (f" · {zu_frueh} Spiel(e) nicht bewertet (ein Team hat weniger als {er.MIND_SPIELE} Spiele am Spielort)" if zu_frueh else "")
          + (f" · {ohne_xg} Spiel(e) ohne xG-Werte (dort keine Wette möglich)" if ohne_xg else "")
          + (f" · ACHTUNG, nicht frisch abrufbar (alter Stand aus dem Cache, Quoten können veraltet sein): {', '.join(fehl)}" if fehl else ""))
    print("\nKein Gewinnversprechen: Im Rückblick (64.172 Spiele, 2020/21 bis 30.11.2026) lag Regel A zur FootyStats-Quote um die Null, "
      "Regel B leicht im Minus – keine der beiden schlägt die Quote sicher. Einsatz je Wette: eine Einheit. "
      "Preis-Regel: beim Anbieter mit der höchsten Quote spielen; unter der genannten eigenen Mindestquote keine Wette.")
    je_spiel = collections.defaultdict(list)
    for z in zeilen:
        if z["art"] == "spiel":
            je_spiel[z["id"]].append(z["regel"])
    for r in er.SPIEL:
        t = sorted((z for z in zeilen if z["regel"] == r), key=lambda z: (z["anstoss"], z["liga"], z["id"]))
        P(f"\n## {er.NAMEN[r]} → {er.WETTE[r]} – {len(t)} Wette(n)" + (f", gezeigt die ersten {arg.zeilen} nach Anstoß" if len(t) > arg.zeilen else ""))
        print(f"Rückblick: {RUECKBLICK[r]}")
        if not t:
            P("- keine")
        for z in t[:arg.zeilen]:
            auch = [x for x in je_spiel[z["id"]] if x != r]
            P(f"- {z['anstoss']} · {z['liga']} · {z['paarung']} · **{z['wette']}** · Quote {z['quote']:.2f} · {z['grund']}"
              f" · spiel nur ab eigener Quote {z['mindestquote']:.2f}" + (f" · im selben Spiel auch Regel {', '.join(auch)}" if auch else ""))
    b = collections.Counter(z["regel"] for z in zeilen if z["art"] == "beobachtung")
    P("\n## Nur Beobachtung (nicht spielen – wird im Tippbuch mitgemessen)")
    P("- " + " · ".join(f"{er.BEOB_NAMEN[r]}: {b['b' + r]}" for r in er.BEOBACHTUNG))
    if wider:
        P("\n## Beide Teams stark – keine Wette nach Regel B (Widerspruch)")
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
        if str(a["id"]) == str(arg.id) and a["regel"] == arg.regel.upper():
            a["gespielt"] = float(arg.quote.replace(",", "."))
            n += 1
    with open(BUCH, "w") as f:
        for a in alt:
            f.write(json.dumps(a, ensure_ascii=False) + "\n")
    print(f"{n} Zeile(n) als gespielt vermerkt (Quote {arg.quote}).")


def auswertung(arg):
    alt = [json.loads(x) for x in open(BUCH)] if os.path.exists(BUCH) else []
    offen = sorted({a["liga"].lower() for a in alt if not a.get("fertig")})
    sp, fehl = ed.laufend(arg.cache, ligen=offen) if offen else ([], [])
    je = {m["id"]: m for m in sp}
    for a in alt:
        m = je.get(a["id"])
        if not m or m["status"] != "complete":
            continue
        gh, ga = m["homeGoalCount"], m["awayGoalCount"]
        a["fertig"], a["ergebnis"], a["treffer"] = True, f"{gh}:{ga}", bool(TREFFER[a["wette"]](gh, ga))
    if alt:
        with open(BUCH, "w") as f:
            for a in alt:
                f.write(json.dumps(a, ensure_ascii=False) + "\n")

    def P(t=""):
        print(komma(t))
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
    for r in er.SPIEL:
        t = [a for a in alt if a.get("fertig") and a["regel"] == r]
        P(f"\n## {er.NAMEN[r]}")
        P(f"- alle Wetten nach Regel (zur Listen-Quote): {summe(t)}" if t else "- noch keine ausgewertete Wette")
        if t and all("markt" in a for a in t):
            P(f"  - erwartet laut Markt: {sum(a['markt'] for a in t):.1f} Treffer – eingetroffen {sum(a['treffer'] for a in t)}")
    P("\n## Nur Beobachtung (nicht gespielt)")
    for r in er.BEOBACHTUNG:
        t = [a for a in alt if a.get("fertig") and a["regel"] == "b" + r]
        P(f"- {er.BEOB_NAMEN[r]}: " + (summe(t) if t else "noch keine ausgewertete Wette"))
    g = [a for a in alt if a.get("fertig") and a.get("gespielt")]
    og = sum(1 for a in alt if a.get("gespielt") and not a.get("fertig"))
    P(f"\n## Vom Nutzer gespielt: {len(g)}" + (f" (dazu {og} noch offen)" if og else ""))
    if g:
        P(f"- Wetten {summe(g, lambda a: a['gespielt'])}")
    for a in g:
        P(f"  - {a['tag']} · {a['paarung']} · Regel {a['regel']} {a['wette']} · gespielt {a['gespielt']:.2f} · Ergebnis {a['ergebnis']} · {'Treffer' if a['treffer'] else 'verloren'}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="was", required=True)
    a = sub.add_parser("liste")
    a.add_argument("--cache", required=True); a.add_argument("--tag"); a.add_argument("--liga")
    a.add_argument("--zeilen", type=int, default=20); a.add_argument("--eintragen", action="store_true")
    a = sub.add_parser("gespielt")
    a.add_argument("id"); a.add_argument("regel"); a.add_argument("quote")
    a = sub.add_parser("auswertung")
    a.add_argument("--cache", required=True)
    arg = ap.parse_args()
    {"liste": liste, "gespielt": gespielt, "auswertung": auswertung}[arg.was](arg)


if __name__ == "__main__":
    main()
