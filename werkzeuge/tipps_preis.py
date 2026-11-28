#!/usr/bin/env python3
"""Die bisherigen Tipps des Sports-Mole-Checks am Preis nachgerechnet (Wunsch des Nutzers vom 28.11.2026: „1 ja“).

Liest alle ausgewerteten Tipps aus `tipps/sportsmole/` (wie `tippanalyse.py`), holt je Spiel die Quoten aus FootyStats
(`match`, Felder `odds_*`) und rechnet: Was hätte jeder Tipp mit Einsatz 1 gebracht – und hätten die Tipps öfter getroffen,
als der Markt es erwartet hat? Nur Auswertung: Die Quoten fließen in keinen Tipp des Sports-Mole-Checks ein.

Aufruf:  python3 -I werkzeuge/tipps_preis.py --cache <Ordner>
"""
import argparse
import glob
import json
import math
import os
import re
import subprocess
import sys

S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, S)
import tippanalyse as ta  # noqa: E402
import c_modell as cm     # noqa: E402

NAME = dict((k, n) for n, k in ta.MK)


def match_ids():
    """(Datei, Spiel) -> match_id aus den Tabellen der Tageslisten."""
    out = {}
    for f in sorted(glob.glob("tipps/sportsmole/[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]*.md")):
        hdr = None
        for ln in open(f).read().split("\n"):
            if ln.startswith("|") and re.search(r"\|\s*Tipp\s*\|", ln):
                hdr = [c.strip() for c in ln.strip().strip("|").split("|")]
                continue
            if not ln.startswith("|") or hdr is None:
                continue
            d = dict(zip(hdr, [x.strip() for x in ln.strip().strip("|").split("|")]))
            mid = re.search(r"\d{6,}", d.get("match_id", ""))
            if mid:
                out[(f.split("/")[-1][:-3], d.get("Spiel") or d.get("Paarung") or "")] = int(mid.group())
    return out


def quoten(mid, cache):
    f = os.path.join(cache, f"match_{mid}.json")
    if not os.path.exists(f) or os.path.getsize(f) < 500:
        out = subprocess.run([S + "/fs.sh", "match", f"match_id={mid}"], capture_output=True, text=True).stdout
        if "__HTTP 200" in out:
            open(f, "w").write(out)
    t = open(f).read()
    d = json.loads(t[:t.rfind("__HTTP")])["data"]
    return {name: (d.get(feld) or 0) for name, feld in cm.QUOTENFELD.items()}, (d.get("homeGoalCount"), d.get("awayGoalCount"))


def zeile(g):
    """g = Liste (Treffer, Quote, Markt-Wahrscheinlichkeit)."""
    if not g:
        return "–"
    n = len(g)
    gew = [(q - 1) if t else -1.0 for t, q, p in g]
    m = sum(gew) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in gew) / n)
    tr = sum(t for t, q, p in g); erw = sum(p for t, q, p in g)
    preis = sum(p * q - 1 for t, q, p in g) / n
    return (f"{n} Tipps · Treffer {tr} (Markt erwartete {erw:.1f}) · Gewinn/Verlust {sum(gew):+.2f} Einsätze = {100 * m:+.1f} % je Einsatz "
            f"(±{200 * sd / math.sqrt(n):.0f}) · mittlere Quote {sum(q for t, q, p in g) / n:.2f} · Preis im Mittel {100 * preis:+.1f} %")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    arg = ap.parse_args()
    ids = match_ids()
    rows = ta.lies()
    P = print
    ok, fehlt = [], []
    for r in rows:
        mid = ids.get((r["f"], r["spiel"]))
        if not mid:
            fehlt.append((r, "keine match_id")); continue
        q, erg = quoten(mid, arg.cache)
        pk = {}
        for g in cm.GRUPPEN:
            p = cm.ohne_marge(q, g)
            if p:
                pk.update(p)
        k = NAME[r["tip"]]
        if k not in pk:
            fehlt.append((r, "keine Quote")); continue
        if erg != (r["h"], r["a"]):
            fehlt.append((r, f"Ergebnis FS {erg} ≠ Liste {r['h']}:{r['a']}")); continue
        r["q"], r["p"] = q[k], pk[k]
        zk = NAME.get(r["zweit"])
        r["zq_"] = (q[zk], pk[zk], ta.out(r["h"], r["a"])[r["zweit"]]) if zk in pk else None
        # der Markt, den der Markt selbst am wahrscheinlichsten nannte (unter den sechs)
        bm = max((m for m in cm.MAERKTE if m in pk), key=lambda m: pk[m])
        r["markt_best"] = (cm.ausgang(dict(gh=r["h"], ga=r["a"]))[bm], q[bm], pk[bm])
        ok.append(r)

    def g(sub):
        return [(r["hit"], r["q"], r["p"]) for r in sub]
    P("## Die bisherigen Tipps des Sports-Mole-Checks am Preis")
    P(f"- ausgewertete Tipps in den Tageslisten: {len(rows)}; mit Quote nachgerechnet: {len(ok)}")
    for r, grund in fehlt:
        P(f"  - nicht nachgerechnet: {r['f']} {r['spiel']} – {grund}")
    P("- „Markt erwartete“ = so viele Treffer hätte man bei diesen Märkten erwartet, wenn die Quote recht hat. „Preis“ = was ein Einsatz"
      " im Schnitt bringt, wenn der Markt recht hat. ± = grobe Schwankungsbreite in Prozentpunkten.")
    P(f"\n### Alle Tipps\n- {zeile(g(ok))}")
    P("\n### Nach Version")
    P(f"- vor 1.4 (20.–27.11.): {zeile(g([r for r in ok if not r['v14']]))}")
    P(f"- seit 1.4 (28.11.): {zeile(g([r for r in ok if r['v14']]))}")
    P("\n### Nach Kennzeichnung")
    for kz in ("einig", "geteilt"):
        P(f"- {'beide einig' if kz == 'einig' else kz}: {zeile(g([r for r in ok if r['kz'] == kz]))}")
    P("\n### Nach Wettart")
    for n, k in ta.MK:
        P(f"- {n}: {zeile(g([r for r in ok if r['tip'] == k]))}")
    P("\n### Grenzfall")
    P(f"- mit: {zeile(g([r for r in ok if r['gf']]))}")
    P(f"- ohne: {zeile(g([r for r in ok if not r['gf']]))}")
    P("\n### Nach Quote des Tipps")
    for lo, hi in ((1.0, 1.5), (1.5, 1.8), (1.8, 2.2), (2.2, 99)):
        P(f"- Quote {lo:.2f}–{hi:.2f}: {zeile(g([r for r in ok if lo <= r['q'] < hi]))}")
    P("\n### Vergleich an denselben Spielen")
    zw = [r for r in ok if r["zq_"]]
    P(f"- zweitbester Markt des Systems: {zeile([(r['zq_'][2], r['zq_'][0], r['zq_'][1]) for r in zw])}")
    P(f"- der Markt, den die Quote selbst am wahrscheinlichsten nannte: {zeile([r['markt_best'] for r in ok])}")
    P("\n### Nach den Merkmalen der Tageslisten")
    def merk(titel, bed):
        P(f"- {titel}: {zeile(g([r for r in ok if bed(r)]))}")
    merk("Rang-2-Blöcke einig: ja", lambda r: r["r2"] == "ja")
    merk("Rang-2-Blöcke einig: nein", lambda r: r["r2"] == "nein")
    merk("neue Rang-1-Gegenangabe: ja", lambda r: r["neu1"] == "ja")
    merk("neue Rang-1-Gegenangabe: nein", lambda r: r["neu1"] == "nein")
    merk("gegensätzliche Profile: ja", lambda r: r["prof"] == "ja")
    merk("gegensätzliche Profile: nein", lambda r: r["prof"] == "nein")
    merk("Tipp vor Anpfiff geändert", lambda r: r["geaendert"])
    merk("Europapokal (Champions/Europa/Conference League)", lambda r: any(w in (r["liga"] + r["f"]) for w in ("Champions", "Europa", "Conference")) or r["f"] in ("2026-11-24", "2026-11-25b", "2026-11-26"))
    P("\n### Mit oder gegen den Markt getippt")
    merk("der Markt sah den getippten Ausgang bei mindestens 60 %", lambda r: r["p"] >= 0.60)
    merk("zwischen 50 und 60 %", lambda r: 0.50 <= r["p"] < 0.60)
    merk("unter 50 % (Tipp gegen die Markt-Meinung)", lambda r: r["p"] < 0.50)
    merk("Tipp = der Markt, den die Quote selbst am wahrscheinlichsten nannte", lambda r: abs(r["markt_best"][2] - r["p"]) < 1e-9)
    merk("Tipp ≠ wahrscheinlichster Markt laut Quote", lambda r: abs(r["markt_best"][2] - r["p"]) >= 1e-9)
    P("\n### Tor-Märkte und Sieg-Märkte")
    merk("Sieg-Märkte", lambda r: r["tip"] in ("H", "A"))
    merk("Tor-Märkte", lambda r: r["tip"] not in ("H", "A"))
    merk("Tor-Märkte, beide einig", lambda r: r["tip"] not in ("H", "A") and r["kz"] == "einig")
    merk("Sieg-Märkte, beide einig", lambda r: r["tip"] in ("H", "A") and r["kz"] == "einig")
    merk("beide einig und kein Grenzfall", lambda r: r["kz"] == "einig" and not r["gf"])
    merk("geteilt und kein Grenzfall", lambda r: r["kz"] == "geteilt" and not r["gf"])
    merk("beide einig und Grenzfall", lambda r: r["kz"] == "einig" and r["gf"])
    merk("geteilt und Grenzfall", lambda r: r["kz"] == "geteilt" and r["gf"])

    P("\n### Einzelne Tipps (Datei · Spiel · Tipp · Quote · Markt-Wahrscheinlichkeit · Ergebnis)")
    for r in ok:
        P(f"- {r['f']} · {r['spiel']} · {NAME[r['tip']]} · {r['q']:.2f} · {100 * r['p']:.0f} % · {r['h']}:{r['a']} {'✅' if r['hit'] else '❌'}")


if __name__ == "__main__":
    sys.exit(main())
