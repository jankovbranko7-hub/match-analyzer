#!/usr/bin/env python3
"""System C („Zahlen-Check“) – Tagesliste und Auswertung. Regeln: `SYSTEM-C.md`.

  python3 -I werkzeuge/c_tag.py liste --cache <Ordner> [--tag JJJJ-MM-TT] [--eintragen]
      Alle Spiele des Tages in den zwölf Ligen: Wahrscheinlichkeit laut Markt (Quoten ohne Marge), daneben die eigene
      Rechnung als zweite Meinung, und die Stufe A / B / C. Mit --eintragen kommen die Spiele ins Tippbuch
      (`system-c/tipps.jsonl`), damit später ausgewertet werden kann.
  python3 -I werkzeuge/c_tag.py auswertung --cache <Ordner>
      Trägt Ergebnisse nach und zählt: Treffer gegen erwartete Treffer und Gewinn/Verlust in Einsätzen, je Stufe.

Stufen (aus der Prüfung vom 28.11.2026, `system-c/pruefung-2026-11-28.md`) – nur Sieg-Märkte bekommen A oder B.
„Preis“ = Markt-Wahrscheinlichkeit × Quote − 1 (was ein Einsatz im Schnitt bringt, wenn der Markt recht hat; 0 = fair).
  A – der Markt nennt für Heimsieg oder Auswärtssieg mindestens 75 % und der Preis ist nicht schlechter als −2 %
  B – mindestens 75 %, aber der Preis ist schlechter als −2 %
  C – alles andere, auch alle Tor-Märkte: nicht spielen
"""
import argparse
import datetime
import json
import os
import sys
import zoneinfo

S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, S)
import c_modell as cm  # noqa: E402

BER = zoneinfo.ZoneInfo("Europe/Berlin")
BUCH = os.path.join(os.path.dirname(S), "system-c", "tipps.jsonl")
GRUPPEN = (("Heimsieg", "Remis", "Auswärtssieg"), ("Über 2,5", "Unter 2,5"), ("Beide treffen – Ja", "Beide treffen – Nein"))
AB_WKT, A_PREIS = 0.75, -0.02
SIEG = ("Heimsieg", "Auswärtssieg")


def markt_teil(q):
    """Markt-Wahrscheinlichkeiten je Gruppe, soweit Quoten da sind; dazu Hinweise bei auffälliger Marge."""
    p, hinweis = {}, []
    for g in GRUPPEN:
        if all(q.get(n, 0) > 1 for n in g):
            s = sum(1 / q[n] for n in g)
            if not 1.01 <= s <= 1.15:
                hinweis.append(f"Marge {g[0]}-Gruppe {100 * (s - 1):.0f} % – Quote prüfen")
                continue
            p.update(cm.ohne_marge(q, g))
    return p, hinweis


def preis(pk, q, k):
    return pk[k] * q[k] - 1


def einstufen(pk, q):
    """Stufe und Markt eines Spiels: A/B nur über einen Sieg-Markt; sonst C mit dem wahrscheinlichsten der sechs Märkte."""
    sieg = [k for k in SIEG if k in pk]
    if sieg:
        k = max(sieg, key=lambda k: pk[k])
        if pk[k] >= AB_WKT:
            return ("A" if preis(pk, q, k) >= A_PREIS else "B"), k
    kand = [k for k in cm.MAERKTE if k in pk]
    return "C", (max(kand, key=lambda k: pk[k]) if kand else None)


def stand(cache):
    """Rechnung über alle beendeten Spiele laufen lassen; gibt Modell und alle Spiele zurück."""
    sp = cm.alle_spiele(cache, frisch_laufend=True)
    mod = cm.Modell(**cm.FEST)
    for m in sp:
        if m["fertig"]:
            lh, la = mod.erwartung(m)
            mod.nachfuehren(m, lh, la)
    return mod, sp


def lese_buch():
    if not os.path.exists(BUCH):
        return []
    return [json.loads(z) for z in open(BUCH) if z.strip()]


def schreibe_buch(eintraege):
    os.makedirs(os.path.dirname(BUCH), exist_ok=True)
    with open(BUCH, "w") as f:
        for e in sorted(eintraege, key=lambda e: (e["anstoss"], e["match_id"])):
            f.write(json.dumps(e, ensure_ascii=False, sort_keys=True) + "\n")


def liste(arg):
    tag = datetime.date.fromisoformat(arg.tag) if arg.tag else datetime.datetime.now(BER).date()
    jetzt = datetime.datetime.now(BER)
    mod, sp = stand(arg.cache)
    zeilen = []
    for m in sp:
        t = datetime.datetime.fromtimestamp(m["zeit"], BER)
        if m["fertig"] or t.date() != tag:
            continue
        pk, hinweis = markt_teil(m["q"])
        lh, la = mod.erwartung(m)
        pr = mod.wkt(lh, la)
        if min(mod.spiele[m["h"]], mod.spiele[m["a"]]) < 10:
            hinweis.append("Rechnung unsicher (Team mit weniger als 10 gewerteten Spielen)")
        st, best = einstufen(pk, m["q"])
        zeilen.append(dict(m=m, t=t, pk=pk, pr=pr, best=best, st=st, hinweis=hinweis))
    zeilen.sort(key=lambda z: (z["t"], z["m"]["liga"]))
    P = print
    P(f"## System C · Tagesliste {tag.strftime('%d.%m.%Y')} (erstellt {jetzt.strftime('%d.%m.%Y %H:%M')} deutscher Zeit)")
    P(f"- {len(zeilen)} Spiele in den zwölf Ligen; Quoten und Ergebnisse aus FootyStats. Markt-Wahrscheinlichkeit = Quote ohne Marge.")

    def zeile(z, lang):
        m, k = z["m"], z["best"]
        kopf = f"{z['t'].strftime('%H:%M')} · {m['liga']} · {m['hn']} – {m['an']}"
        if not k:
            return f"- {kopf} · keine Quoten – nicht bewertet"
        txt = (f"- {kopf} · **{k}** · Markt {100 * z['pk'][k]:.0f} % · Quote {m['q'][k]:.2f} · Preis {100 * preis(z['pk'], m['q'], k):+.1f} %"
               f" · Rechnung {100 * z['pr'][k]:.0f} %")
        if lang and z["hinweis"]:
            txt += " · Hinweis: " + "; ".join(z["hinweis"])
        return txt
    for st, titel in (("A", "Stufe A – Sieg-Markt, Markt nennt mindestens 75 %, Preis nicht schlechter als −2 % (Rückblick: etwa ±0)"),
                      ("B", "Stufe B – Sieg-Markt, mindestens 75 %, Preis schlechter als −2 % (Rückblick: etwa −2 bis −3 % je Einsatz)")):
        sub = [z for z in zeilen if z["st"] == st]
        P(f"\n### {titel}")
        if not sub:
            P("- keines")
        for z in sub:
            P(zeile(z, True))
    P("\n### Stufe C – nicht spielen (wahrscheinlichster der sechs Märkte laut Markt)")
    for z in zeilen:
        if z["st"] == "C":
            P(zeile(z, True))

    if arg.eintragen:
        buch = {e["match_id"]: e for e in lese_buch()}
        neu = 0
        for z in zeilen:
            m, k = z["m"], z["best"]
            if not k or z["t"] <= jetzt:
                continue  # ohne Quote oder schon angepfiffen: nicht eintragen
            alt = buch.get(m["id"])
            if alt and alt.get("ergebnis"):
                continue
            buch[m["id"]] = dict(match_id=m["id"], anstoss=z["t"].strftime("%Y-%m-%d %H:%M"), liga=m["liga"], heim=m["hn"], gast=m["an"],
                                 markt=k, p_markt=round(z["pk"][k], 4), quote=m["q"][k], preis=round(preis(z["pk"], m["q"], k), 4),
                                 p_rechnung=round(z["pr"][k], 4),
                                 stufe=z["st"], eingetragen=jetzt.strftime("%Y-%m-%d %H:%M"), ergebnis=None, treffer=None)
            neu += 1
        schreibe_buch(buch.values())
        P(f"\n_{neu} Spiele ins Tippbuch eingetragen oder aufgefrischt ({os.path.relpath(BUCH, os.path.dirname(S))})._")


def auswertung(arg):
    buch = lese_buch()
    spiele = {m["id"]: m for m in cm.alle_spiele(arg.cache, frisch_laufend=True)}
    for e in buch:
        m = spiele.get(e["match_id"])
        if m and m["fertig"] and not e.get("ergebnis"):
            e["ergebnis"] = f"{m['gh']}:{m['ga']}"
            e["treffer"] = bool(cm.ausgang(m)[e["markt"]])
    schreibe_buch(buch)
    fertig = [e for e in buch if e.get("ergebnis")]
    P = print
    P(f"## System C · Auswertung (Stand {datetime.datetime.now(BER).strftime('%d.%m.%Y %H:%M')})")
    P(f"- im Tippbuch: {len(buch)} Spiele, davon mit Ergebnis {len(fertig)}")
    for st in ("A", "B", "C"):
        sub = [e for e in fertig if e["stufe"] == st]
        if not sub:
            P(f"- Stufe {st}: noch kein Ergebnis")
            continue
        n = len(sub); tr = sum(e["treffer"] for e in sub); erw = sum(e["p_markt"] for e in sub)
        gew = sum((e["quote"] - 1) if e["treffer"] else -1 for e in sub)
        P(f"- Stufe {st}: {tr} Treffer von {n} (erwartet laut Markt {erw:.1f}) · Gewinn/Verlust {gew:+.2f} Einsätze ({100 * gew / n:+.1f} % je Einsatz)")
    for e in sorted(fertig, key=lambda e: e["anstoss"])[-40:]:
        if e["stufe"] in ("A", "B"):
            P(f"  - {e['anstoss'][8:10]}.{e['anstoss'][5:7]}. {e['heim']} – {e['gast']} {e['ergebnis']} · {e['markt']} (Stufe {e['stufe']}, Markt {100 * e['p_markt']:.0f} %, Quote {e['quote']:.2f}) {'✅' if e['treffer'] else '❌'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("was", choices=["liste", "auswertung"])
    ap.add_argument("--cache", required=True)
    ap.add_argument("--tag")
    ap.add_argument("--eintragen", action="store_true")
    arg = ap.parse_args()
    os.makedirs(arg.cache, exist_ok=True)
    (liste if arg.was == "liste" else auswertung)(arg)


if __name__ == "__main__":
    sys.exit(main())
