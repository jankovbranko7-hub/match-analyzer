#!/usr/bin/env python3
"""System D („Mindestquoten-Check“) – Tagesliste und Auswertung. Regeln: `SYSTEM-D.md`.

Aufruf:  python3 -I werkzeuge/d_tag.py liste --cache <Ordner> [--tag JJJJ-MM-TT] [--liga <Teil des Namens>] [--zeilen 15] [--eintragen]
         python3 -I werkzeuge/d_tag.py gespielt <Spiel-ID> "<Markt>" <Quote>      (der Nutzer hat zu dieser Quote gespielt)
         python3 -I werkzeuge/d_tag.py auswertung --cache <Ordner>

Teil 1 (vor dem Spiel): je Spiel die wahrscheinlichere Seite von Über/Unter 2,5, „Tor in der 1. Halbzeit“ und 1X/X2 – mit
geeichter Wahrscheinlichkeit, Mindestquote, üblicher Quote (FootyStats) und dem, was Spielen zur üblichen Quote kostet.
Teil 2 (Pause): je Spiel die Mindestquote für „noch mindestens 2 Tore“, falls es zur Halbzeit 0:0 steht.
Gespielt wird nur, wenn der eigene Anbieter mindestens die Mindestquote zahlt.
"""
import argparse
import datetime
import json
import os
import sys
import zoneinfo

S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, S)
import d_daten as dd  # noqa: E402
import d_modell as dm  # noqa: E402

BERLIN = zoneinfo.ZoneInfo("Europe/Berlin")
BUCH = os.path.join(os.path.dirname(S), "system-d", "tipps.jsonl")
GRUPPEN = (("Über 2,5", "Unter 2,5"), ("1. Halbzeit: Tor",), ("1X", "X2"))
VON, BIS = 0.55, 0.90


def zeit(m):
    return datetime.datetime.fromtimestamp(m["date_unix"], BERLIN)


def zeilen_des_tages(sp, tag, liga=None):
    vorab, pausen, ohne = [], [], 0
    for m in sorted(sp, key=lambda m: (m["date_unix"], m["id"])):
        if zeit(m).strftime("%Y-%m-%d") != tag or m["status"] in ("canceled", "cancelled", "suspended"):
            continue
        if liga and liga.lower() not in m["liga"].lower():
            continue
        w = dm.wkt(m)
        if not w:
            ohne += 1
            continue
        kopf = dict(id=m["id"], tag=tag, anstoss=zeit(m).strftime("%H:%M"), liga=m["liga"], paarung=f"{m['home_name']} – {m['away_name']}")
        for g in GRUPPEN:
            k = max((x for x in g if x in w), key=lambda x: w[x], default=None)
            q = dm.fs_quote(m, k) if k else 0
            if k is None or not VON <= w[k] <= BIS or q <= 1:
                continue
            vorab.append(dict(kopf, markt=k, p=round(w[k], 4), mindest=dm.mindest(w[k]), fsq=q,
                              kostet=round(w[k] * q - 1, 4), abstand=round(dm.mindest(w[k]) / q - 1, 4)))
        ps = dm.pause(w)
        if ps:
            pausen.append(dict(kopf, markt="Pause 0:0", p2=round(w["Pause2"], 4), p0=round(w["Pause0"], 4), mindest=ps[0], mindest_asiatisch=ps[1]))
    return vorab, pausen, ohne


def liste(arg):
    sp, fehl = dd.laufend(arg.cache)
    tag = arg.tag or datetime.datetime.now(BERLIN).strftime("%Y-%m-%d")
    vorab, pausen, ohne = zeilen_des_tages(sp, tag, arg.liga)
    P = print
    P(f"# System D · Mindestquoten-Check · {tag}")
    P(f"Stand {datetime.datetime.now(BERLIN).strftime('%d.%m.%Y %H:%M')} · Spiele mit Quoten: {len(pausen) or len(set(v['id'] for v in vorab))} · "
      f"ohne Quoten: {ohne}" + (f" · nicht abrufbar: {', '.join(fehl)}" if fehl else ""))
    P("\n**Regel:** Gespielt wird nur, wenn der eigene Anbieter mindestens die Mindestquote zahlt. Zur üblichen Quote kostet jede Zeile "
      "Geld (Spalte „kostet“). Kein Gewinnversprechen. „Üblich“ = Quote aus dem FootyStats-Datenstrom; bei 1X/X2 der Preis, der sich aus "
      "Sieg- und Remis-Quote ergibt (echte Quoten liegen dort meist rund 1,5 % höher).")
    P(f"\n## Teil 1 · vor dem Spiel – die {arg.zeilen} Zeilen, die der Mindestquote am nächsten sind (von {len(vorab)})")
    for v in sorted(vorab, key=lambda v: v["abstand"])[:arg.zeilen]:
        P(f"- {v['anstoss']} · {v['liga']} · {v['paarung']} · **{v['markt']}** · Markt {100 * v['p']:.0f} % · Mindestquote **{v['mindest']:.2f}** · "
          f"üblich {v['fsq']:.2f} · kostet dort {100 * v['kostet']:+.1f} %")
    P(f"\n## Teil 2 · Pause – falls es zur Halbzeit 0:0 steht ({len(pausen)} Spiele)")
    P("Wette „noch mindestens 2 Tore“ (Über 1,5 Tore) nur ab der Mindestquote; „asiatisch Über 1“ (Geld zurück bei genau einem Tor) nur ab der zweiten Zahl.")
    for v in pausen:
        P(f"- {v['anstoss']} · {v['liga']} · {v['paarung']} · 2+ Tore {100 * v['p2']:.0f} % · Mindestquote **{v['mindest']:.2f}** · asiatisch Über 1 ab **{v['mindest_asiatisch']:.2f}**")
    if arg.eintragen:
        os.makedirs(os.path.dirname(BUCH), exist_ok=True)
        alt = [json.loads(z) for z in open(BUCH)] if os.path.exists(BUCH) else []
        neu = {(v["id"], v["markt"]): v for v in vorab + pausen}
        behalten = [a for a in alt if (a["id"], a["markt"]) not in neu or a.get("gespielt") or a.get("fertig")]
        fest = {(a["id"], a["markt"]) for a in behalten}
        with open(BUCH, "w") as f:
            for a in behalten + [v for k, v in neu.items() if k not in fest]:
                f.write(json.dumps(a, ensure_ascii=False) + "\n")
        P(f"\nTippbuch: {len(neu)} Zeilen des Tages eingetragen oder aufgefrischt ({BUCH.split('/')[-2]}/{BUCH.split('/')[-1]}).")


def gespielt(arg):
    alt = [json.loads(z) for z in open(BUCH)]
    n = 0
    for a in alt:
        if str(a["id"]) == str(arg.id) and a["markt"] == arg.markt:
            a["gespielt"] = float(arg.quote)
            n += 1
    with open(BUCH, "w") as f:
        for a in alt:
            f.write(json.dumps(a, ensure_ascii=False) + "\n")
    print(f"{n} Zeile(n) als gespielt vermerkt (Quote {arg.quote}).")


def auswertung(arg):
    sp, _ = dd.laufend(arg.cache)
    je = {m["id"]: m for m in sp}
    alt = [json.loads(z) for z in open(BUCH)] if os.path.exists(BUCH) else []
    for a in alt:
        m = je.get(a["id"])
        if not m or m["status"] != "complete":
            continue
        gh, ga, hth, hta = m["homeGoalCount"], m["awayGoalCount"], m["ht_goals_team_a"] or 0, m["ht_goals_team_b"] or 0
        a["fertig"], a["ergebnis"], a["pause"] = True, f"{gh}:{ga}", f"{hth}:{hta}"
        if a["markt"] == "Pause 0:0":
            a["null_null"] = hth + hta == 0
            a["tore_2hz"] = gh + ga - hth - hta
        else:
            a["treffer"] = bool(dm.treffer(a["markt"], gh, ga, hth, hta))
    if alt:
        with open(BUCH, "w") as f:
            for a in alt:
                f.write(json.dumps(a, ensure_ascii=False) + "\n")
    P = print
    v = [a for a in alt if a.get("fertig") and a["markt"] != "Pause 0:0"]
    P("# System D · Auswertung")
    P(f"- Zeilen im Tippbuch: {len(alt)} · ausgewertet: {sum(1 for a in alt if a.get('fertig'))}")
    P("\n## Teil 1 · vor dem Spiel (alle gelisteten Zeilen – zeigt, ob die Wahrscheinlichkeiten stimmen)")
    for g in GRUPPEN + (None,):
        t = [a for a in v if g is None or a["markt"] in g]
        if not t:
            continue
        n = len(t)
        P(f"- {' / '.join(g) if g else 'alle'}: {n} Zeilen · erwartete Treffer {sum(a['p'] for a in t):.1f} · Treffer {sum(a['treffer'] for a in t)} · "
          f"Ertrag zur Mindestquote {100 * sum((a['mindest'] - 1) if a['treffer'] else -1 for a in t) / n:+.1f} % · "
          f"zur üblichen Quote {100 * sum((a['fsq'] - 1) if a['treffer'] else -1 for a in t) / n:+.1f} %")
    g = [a for a in alt if a.get("fertig") and a.get("gespielt")]
    P(f"\n## Gespielt (vom Nutzer gemeldet): {len(g)}")
    if g:
        def gewinn(a):
            if a["markt"] != "Pause 0:0":
                return (a["gespielt"] - 1) if a["treffer"] else -1
            return None if not a["null_null"] else ((a["gespielt"] - 1) if a["tore_2hz"] >= 2 else -1)
        w = [x for x in map(gewinn, g) if x is not None]
        if w:
            P(f"- Wetten {len(w)} · Treffer {sum(x > 0 for x in w)} · Gewinn/Verlust {sum(w):+.2f} Einheiten ({100 * sum(w) / len(w):+.1f} % je Einsatz)")
        for a in g:
            P(f"  - {a['tag']} {a['paarung']} · {a['markt']} · gespielt {a['gespielt']:.2f} (Mindestquote {a['mindest']:.2f}) · Ergebnis {a['ergebnis']} (Pause {a['pause']})")
    p = [a for a in alt if a.get("fertig") and a["markt"] == "Pause 0:0"]
    nn = [a for a in p if a["null_null"]]
    P(f"\n## Teil 2 · Pause: {len(p)} Spiele ausgewertet · davon 0:0 zur Halbzeit {len(nn)}")
    if nn:
        P(f"- erwartet „2+ Tore“ {sum(a['p2'] for a in nn):.1f} · eingetroffen {sum(a['tore_2hz'] >= 2 for a in nn)} · "
          f"erwartet „kein Tor“ {sum(a['p0'] for a in nn):.1f} · eingetroffen {sum(a['tore_2hz'] == 0 for a in nn)} · genau ein Tor {sum(a['tore_2hz'] == 1 for a in nn)}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="was", required=True)
    a = sub.add_parser("liste")
    a.add_argument("--cache", required=True); a.add_argument("--tag"); a.add_argument("--liga")
    a.add_argument("--zeilen", type=int, default=15); a.add_argument("--eintragen", action="store_true")
    a = sub.add_parser("gespielt")
    a.add_argument("id"); a.add_argument("markt"); a.add_argument("quote")
    a = sub.add_parser("auswertung")
    a.add_argument("--cache", required=True)
    arg = ap.parse_args()
    {"liste": liste, "gespielt": gespielt, "auswertung": auswertung}[arg.was](arg)


if __name__ == "__main__":
    main()
