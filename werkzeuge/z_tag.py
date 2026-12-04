#!/usr/bin/env python3
"""System Z („Zwei-Quellen-Rechner“) – Tagesausgabe: je Spiel der fünf Ligen die sechs Märkte, der Tipp und die Begründung.

  python3 -I werkzeuge/z_tag.py liste --cache DIR [--tag JJJJ-MM-TT] [--tage 1] [--eintragen]
  python3 -I werkzeuge/z_tag.py auswertung --cache DIR

FootyStats liefert die Zahlen (Modell `z_modell.py`), Sportmonks die Ausfälle/Sperren (nur Anzeige – die Prüfung an alten
Spielen zeigte keinen messbaren Beitrag, `z_ausfall.py`). Tippbuch: `system-z/tipps.jsonl`.
"""
import argparse
import collections
import datetime
import json
import os
import sys
import zoneinfo

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h_daten as hd  # noqa: E402
import z_ausfall as za  # noqa: E402
import z_modell as zm  # noqa: E402
import z_sportmonks as zs  # noqa: E402

BERLIN = zoneinfo.ZoneInfo("Europe/Berlin")
BUCH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "system-z", "tipps.jsonl")
PROBELAUF = 50            # erst nach so vielen gespielten Tipps gibt es eine Aussage über das System
STARTELF_GEGNER = 1.02   # je Stammspieler, der nicht im Kader steht: erwartete Tore des GEGNERS ×1,02 …
STARTELF_EIGEN = 0.99    # … und die eigenen ×0,99 (Mittel über fünf Ligen, 3.582 Spiele ab 2024/25: +2,1 % ±1,7 % bzw. −0,9 % ±1,8 %)
NUR_BEOBACHTEN = {"Beide treffen – Ja"}   # in beiden Prüfteilen rund −8 bis −10 % je Einsatz
P = print
WT = ("Mo", "Di", "Mi", "Do", "Fr", "Sa", "So")


def auffrischen(cache):
    """Laufende Saison der fünf Ligen bei FootyStats neu holen; bei Sportmonks die freigeschalteten Ligen."""
    for l in json.load(open(os.path.join(cache, "league-list.json")))["data"]:
        if l["name"] in zm.LIGEN:
            for x in l["season"]:
                if str(x["year"]) in ("2026", "20262027"):
                    if not hd.hole(x["id"], cache, True):
                        P(f"WARNUNG: FootyStats {l['name']} nicht aufgefrischt")
    ligen, _ = zs.frei()
    for name in ligen:
        lid, s = ligen[name]
        ligen[name] = (lid, [x for x in s if x[1] >= "2023/2024"])
        for sid, _, fertig in ligen[name][1]:
            if not zs.hole(sid, cache, not fertig):
                P(f"WARNUNG: Sportmonks {name} nicht aufgefrischt")
    json.dump(ligen, open(os.path.join(cache, "sm_ligen.json"), "w"))
    return ligen


def ausfaelle(cache, spiele_fs):
    """FootyStats-Spiel-ID -> {"h": [...], "a": [...]} aus Sportmonks (nur freigeschaltete Ligen)."""
    out, fehlend = {}, []
    jetzt = datetime.datetime.now(BERLIN).timestamp()
    sm = zs.lade(cache)
    for kurz in zm.LIGEN.values():
        if kurz not in sm:
            fehlend.append(kurz)
    for liga, spiele in sm.items():
        fs = [m for m in spiele_fs if zm.LIGEN[m["liga"]] == liga]
        zu = za.zuordnen(spiele, fs)
        # Stammspieler aus den bisherigen Aufstellungen
        hist = collections.defaultdict(list)
        for m in spiele:
            if m["aufstellung"] and (m["zeit"] or 0) < jetzt:
                for tid in (m["heim_id"], m["gast_id"]):
                    st = {l["player_id"] for l in m["aufstellung"] if l["pid"] == tid and l["typ"] == zs.START}
                    if len(st) == 11 and sum(1 for l in m["aufstellung"] if l["pid"] == tid) > 11:  # ohne Bank = nur Platzhalter
                        hist[tid].append(st)
        for m in spiele:
            if m["id"] not in zu:
                continue
            e = {}
            for seite, tid in (("h", m["heim_id"]), ("a", m["gast_id"])):
                z = collections.Counter(p for s in hist[tid][-8:] for p in s)
                e[seite] = [{"name": a["name"], "art": "Sperre" if a["kat"] == "suspended" else "verletzt/krank", "seit": a["von"],
                             "stamm": z.get(a["player_id"], 0) >= 5, "player_id": a["player_id"]}
                            for a in m["ausfaelle"] if a["pid"] == tid and za.aktiv(a, m["datum"]) and not a["fertig"]]
            out[fs[zu[m["id"]]]["id"]] = e
    return out, fehlend


def proz(x):
    return f"{x:.0%}"


def grund(k, f, lh, la):
    r = f["roh"]
    h, a, lm = r["h"], r["a"], r["lm"]
    teile = [f"erwartete Tore {lh:.2f} : {la:.2f}"]
    teile.append(f"Heim zuletzt xG {h[2]:.2f} für / {h[3]:.2f} gegen je Spiel, Tore {h[0]:.2f} / {h[1]:.2f}")
    teile.append(f"Gast xG {a[2]:.2f} / {a[3]:.2f}, Tore {a[0]:.2f} / {a[1]:.2f}")
    teile.append(f"Ligaschnitt {(lm[0] + lm[1]):.2f} Tore je Spiel")
    if f["n_h"] < 4 or f["n_a"] < 4:
        teile.append("wenig Vorgeschichte in dieser Liga – unsicherer")
    return "; ".join(teile)


def liste(arg):
    ligen = auffrischen(arg.cache)
    alle = zm.lade5(arg.cache, mit_offenen=True)
    F = zm.merkmale(alle)
    t0 = min(m["date_unix"] for m in alle) + 70 * 86400
    modell = zm.lerne(alle, F, [m["status"] == "complete" and m["date_unix"] >= t0 for m in alle])
    lh, la, Pm = zm.rechne(modell, F)
    tag = datetime.date.fromisoformat(arg.tag) if arg.tag else datetime.datetime.now(BERLIN).date()
    tage = {tag + datetime.timedelta(days=d) for d in range(arg.tage)}
    jetzt = datetime.datetime.now(BERLIN).timestamp()
    idx = [i for i, m in enumerate(alle) if m["status"] != "complete" and m["date_unix"] > jetzt  # nach Anstoß wird nichts mehr geändert
           and datetime.datetime.fromtimestamp(m["date_unix"], BERLIN).date() in tage]
    aus, ohne_sm = ausfaelle(arg.cache, [alle[i] for i in idx])
    P(f"System Z – {', '.join(sorted(t.strftime('%d.%m.%Y') for t in tage))} – {len(idx)} Spiele")
    P(f"Sportmonks freigeschaltet: {', '.join(ligen) or 'keine'}; ohne Ausfalldaten: {', '.join(ohne_sm) or '–'}")
    zeilen = []
    for i in sorted(idx, key=lambda i: (alle[i]["date_unix"], alle[i]["liga"])):
        m, p = alle[i], Pm[i]
        k, spielen = zm.tipp(p)
        name = zm.MAERKTE[k]
        q = zm.quoten(m)
        zeit = datetime.datetime.fromtimestamp(m["date_unix"], BERLIN)
        if not spielen:
            urteil = f"nein – unter {zm.P_MIN:.0%}"
        elif name in NUR_BEOBACHTEN:
            urteil = f"nein – nur Beobachtung ({name})"
        else:
            urteil = "ja"
        P(f"\n{WT[zeit.weekday()]} {zeit:%d.%m. %H:%M} · {zm.LIGEN[m['liga']]} · {m['home_name']} – {m['away_name']}")
        P("  " + " | ".join(f"{n} {proz(p[j])}" for j, n in enumerate(zm.MAERKTE)))
        qt = f", Quote {q[k, 0]:.2f} (faire Quote laut Modell {1 / p[k]:.2f})" if q[k, 0] == q[k, 0] else ""
        P(f"  Tipp: {name} ({proz(p[k])}){qt} · Spielen: {urteil}")
        P(f"  Grund: {grund(k, F[i], lh[i], la[i])}")
        e = aus.get(m["id"])
        if e is None:
            P("  Ausfälle (Sportmonks): Liga nicht freigeschaltet" if zm.LIGEN[m["liga"]] in ohne_sm else "  Ausfälle (Sportmonks): Spiel nicht zugeordnet")
        else:
            for seite, tn in (("h", m["home_name"]), ("a", m["away_name"])):
                st = [x for x in e[seite] if x["stamm"]]
                P(f"  Ausfälle {tn}: {len(e[seite])} gelistet, davon Stammspieler: "
                  + (", ".join(f"{x['name']} ({x['art']})" for x in st) or "keiner"))
        zeilen.append({"id": m["id"], "anstoss": m["date_unix"], "liga": zm.LIGEN[m["liga"]], "heim": m["home_name"], "gast": m["away_name"],
                       "p": [round(float(x), 4) for x in p], "lh": round(float(lh[i]), 3), "la": round(float(la[i]), 3), "tipp": name,
                       "spielen": urteil == "ja", "urteil": urteil, "quote": None if q[k, 0] != q[k, 0] else float(q[k, 0]),
                       "ausfaelle": None if e is None else {s: [x["player_id"] for x in e[s]] for s in "ha"},
                       "stand": datetime.datetime.now(BERLIN).isoformat(timespec="minutes")})
    P("\nHinweis: Rechenwerte, kein Gewinnversprechen. In der Prüfung an alten Spielen lagen die gespielten Märkte bei etwa −0,5 % je Einsatz (±3,8 %).")
    if arg.eintragen and zeilen:
        os.makedirs(os.path.dirname(BUCH), exist_ok=True)
        alt = [json.loads(z) for z in open(BUCH)] if os.path.exists(BUCH) else []
        neu_ids = {z["id"] for z in zeilen}
        behalten = [z for z in alt if z["id"] not in neu_ids or "ergebnis" in z or z["anstoss"] <= jetzt]
        fest = {z["id"] for z in behalten}
        with open(BUCH, "w") as f:
            vetos = {z["id"]: z["veto"] for z in alt if "veto" in z}
            starts = {z["id"]: z["startelf"] for z in alt if "startelf" in z}
            for z in zeilen:
                if z["id"] in vetos and z["spielen"]:
                    z["veto"] = vetos[z["id"]]
                if z["id"] in starts:
                    z["startelf"] = starts[z["id"]]
            for z in behalten + [z for z in zeilen if z["id"] not in fest]:
                f.write(json.dumps(z, ensure_ascii=False) + "\n")
        P(f"Tippbuch: {len([z for z in zeilen if z['id'] not in fest])} Spiele eingetragen/aktualisiert.")


def urteil_fuer(p):
    k, spielen = zm.tipp(p)
    name = zm.MAERKTE[k]
    if not spielen:
        return k, f"nein – unter {zm.P_MIN:.0%}"
    if name in NUR_BEOBACHTEN:
        return k, f"nein – nur Beobachtung ({name})"
    return k, "ja"


def startelf(arg):
    """Rund eine Stunde vor dem Anstoß: echte Aufstellung von Sportmonks holen und neu rechnen (nur freigeschaltete Ligen)."""
    if not os.path.exists(BUCH):
        sys.exit("Tippbuch ist leer – erst `liste --eintragen`.")
    buch = [json.loads(z) for z in open(BUCH)]
    jetzt = datetime.datetime.now(BERLIN).timestamp()
    offen = [z for z in buch if "ergebnis" not in z and 0 < z["anstoss"] - jetzt <= arg.fenster * 60]  # nach Anstoß wird nichts mehr geändert
    P(f"System Z – Startelf-Lauf {datetime.datetime.now(BERLIN):%d.%m.%Y %H:%M}: {len(offen)} Spiele im Fenster ({arg.fenster} Minuten)")
    if not offen:
        return
    ligen = json.load(open(os.path.join(arg.cache, "sm_ligen.json")))
    alle = zm.lade5(arg.cache, mit_offenen=True)
    F = zm.merkmale(alle)
    t0 = min(m["date_unix"] for m in alle) + 70 * 86400
    modell = zm.lerne(alle, F, [m["status"] == "complete" and m["date_unix"] >= t0 for m in alle])
    sm_alt = zs.lade(arg.cache)
    for z in offen:
        kopf = f"\n{datetime.datetime.fromtimestamp(z['anstoss'], BERLIN):%H:%M} · {z['liga']} · {z['heim']} – {z['gast']}"
        if z["liga"] not in ligen:
            P(kopf + "\n  Startelf: Liga bei Sportmonks nicht freigeschaltet – Tipp bleibt: " + z["tipp"] + f" · Spielen: {z['urteil']}")
            continue
        tag = datetime.datetime.fromtimestamp(z["anstoss"], datetime.timezone.utc).date().isoformat()
        j = zs.api(f"fixtures/between/{tag}/{tag}", filters=f"fixtureLeagues:{ligen[z['liga']][0]}", include="participants;lineups;sidelined.sideline;sidelined.player", per_page=50)
        heute = [zs.kurz(x) for x in j.get("data", [])]
        fs = {"date_unix": z["anstoss"], "home_name": z["heim"], "away_name": z["gast"]}
        zu = za.zuordnen(heute, [fs])
        m = next((x for x in heute if x["id"] in zu), None)
        start = {t: {l["player_id"] for l in m["aufstellung"] if l["pid"] == t and l["typ"] == zs.START} for t in (m["heim_id"], m["gast_id"])} if m else {}
        bank = all(sum(1 for l in m["aufstellung"] if l["pid"] == t) > 11 for t in start) if m else False
        if not m or not bank or any(len(s) != 11 for s in start.values()):  # ohne Bank: nur Platzhalter von Sportmonks
            P(kopf + "\n  Startelf: bei Sportmonks noch nicht bestätigt (kommt meist rund eine Stunde vor Anstoß) – Tipp bleibt: " + z["tipp"] + f" · Spielen: {z['urteil']}")
            continue
        fehlt, namen = {}, {}
        for seite, tid in (("h", m["heim_id"]), ("a", m["gast_id"])):
            hist, nm = [], {}
            for x in sm_alt.get(z["liga"], []):
                if x["aufstellung"] and (x["zeit"] or 0) < z["anstoss"] - 3600 and tid in (x["heim_id"], x["gast_id"]):
                    st = {l["player_id"] for l in x["aufstellung"] if l["pid"] == tid and l["typ"] == zs.START}
                    nm.update({l["player_id"]: l["name"] for l in x["aufstellung"] if l["pid"] == tid})
                    if len(st) == 11 and sum(1 for l in x["aufstellung"] if l["pid"] == tid) > 11:
                        hist.append(st)
            c = collections.Counter(p for s in hist[-8:] for p in s)
            stamm = {p for p, n in c.items() if n >= 5}
            kader = {l["player_id"] for l in m["aufstellung"] if l["pid"] == tid}
            bank_da = True
            fehlt[seite] = sorted(stamm - kader)
            namen[seite] = ([nm.get(p, str(p)) for p in fehlt[seite]], [nm.get(p, str(p)) for p in sorted((stamm & kader) - start[tid])], bank_da)
        lh = z["lh"] * STARTELF_GEGNER ** len(fehlt["a"]) * STARTELF_EIGEN ** len(fehlt["h"])
        la = z["la"] * STARTELF_GEGNER ** len(fehlt["h"]) * STARTELF_EIGEN ** len(fehlt["a"])
        p = zm.aus_toren(modell, np.array([lh]), np.array([la]))[0]
        k, urteil = urteil_fuer(p)
        z["ausfaelle_spieltag"] = {s: [a["player_id"] for a in m["ausfaelle"] if a["pid"] == t and za.aktiv(a, m["datum"]) and not a["fertig"]]
                                   for s, t in (("h", m["heim_id"]), ("a", m["gast_id"]))}
        z["startelf"] = {"stand": datetime.datetime.now(BERLIN).isoformat(timespec="minutes"), "fehlt": fehlt, "lh": round(lh, 3), "la": round(la, 3),
                         "p": [round(float(x), 4) for x in p], "tipp": zm.MAERKTE[k], "spielen": urteil == "ja", "urteil": urteil}
        P(kopf)
        for seite, tn in (("h", z["heim"]), ("a", z["gast"])):
            raus, bank, da = namen[seite]
            P(f"  {tn}: Stammspieler nicht im Kader: {', '.join(raus) or 'keiner'}{'' if da else ' (Bank noch nicht gemeldet)'}; auf der Bank: {', '.join(bank) or 'keiner'}")
        P(f"  Erwartete Tore vorher {z['lh']:.2f} : {z['la']:.2f} -> jetzt {lh:.2f} : {la:.2f}")
        P("  " + " | ".join(f"{n} {proz(p[i])}" for i, n in enumerate(zm.MAERKTE)))
        wechsel = "" if (zm.MAERKTE[k], urteil) == (z["tipp"], z["urteil"]) else f"  <-- GEÄNDERT (vorher: {z['tipp']} · Spielen: {z['urteil']})"
        P(f"  Tipp mit Startelf: {zm.MAERKTE[k]} ({proz(p[k])}) · Spielen: {urteil}{wechsel}")
    with open(BUCH, "w") as f:
        for z in buch:
            f.write(json.dumps(z, ensure_ascii=False) + "\n")
    P("\nHinweis: Rechenwerte, kein Gewinnversprechen.")


VETO_GRUENDE = {1: "Datenfehler", 2: "Spiel direkt nach einem Europapokal-Abend", 3: "Trainerwechsel in dieser Woche",
                4: "kaum Daten in dieser Liga", 5: "echte Startelf weicht deutlich von der Ausfallliste ab"}


def veto(arg):
    """Veto des Prüfers ins Tippbuch schreiben (Tipp und Wahrscheinlichkeiten bleiben unverändert)."""
    if arg.grund not in VETO_GRUENDE:
        sys.exit(f"Grund muss eine Nummer aus der festen Liste sein: {VETO_GRUENDE}")
    buch = [json.loads(z) for z in open(BUCH)]
    z = next((z for z in buch if z["id"] == arg.id), None)
    if z is None or not z["spielen"] or "ergebnis" in z:
        sys.exit("Kein offenes Spiel mit „Spielen: ja“ unter dieser id.")
    z["veto"] = {"grund": arg.grund, "name": VETO_GRUENDE[arg.grund], "text": arg.text or "",
                 "stand": datetime.datetime.now(BERLIN).isoformat(timespec="minutes")}
    with open(BUCH, "w") as f:
        for x in buch:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    P(f"Veto eingetragen: {z['heim']} – {z['gast']} · Grund {arg.grund} ({VETO_GRUENDE[arg.grund]})")


def vorwaerts(cache, fertig):
    """Vorwärts-Maß der Ausfalllisten: neu fehlende Stammspieler (echte Aufstellung), davon VOR dem Anstoß gelistet (Tippbuch)."""
    sm = zs.lade(cache)
    P("Verlässlichkeit der Sportmonks-Liste, vorwärts gemessen (Liste aus dem Tippbuch, vor dem Anstoß festgehalten):")
    for liga, spiele in sm.items():
        spiele = [m for m in spiele if m["aufstellung"]]
        info = za.stamm_und_fehlende(spiele)
        buch = [z for z in fertig if z["liga"] == liga and z.get("ausfaelle") is not None]
        fs = [{"date_unix": z["anstoss"], "home_name": z["heim"], "away_name": z["gast"]} for z in buch]
        zu = za.zuordnen([m for m in spiele if any(abs((m["zeit"] or 0) - f["date_unix"]) < 3 * 3600 for f in fs)], fs)
        neu = gel = n = 0
        for mid, i in zu.items():
            for s in "ha":
                v = info.get((mid, s))
                if v:
                    liste_vorher = set((buch[i].get("ausfaelle_spieltag") or buch[i]["ausfaelle"])[s])
                    n += 1
                    neu += len(v["neu"])
                    gel += len(v["neu"] & liste_vorher)
        P(f"  {liga}: {n // 2} Spiele, neu fehlende Stammspieler {neu}, davon vorher gelistet {gel}" + (f" = {gel / neu:.0%}" if neu else ""))


def auswertung(arg):
    if not os.path.exists(BUCH):
        sys.exit("Tippbuch ist leer.")
    auffrischen(arg.cache)
    erg = {m["id"]: m for m in zm.lade5(arg.cache)}
    buch = [json.loads(z) for z in open(BUCH)]
    for z in buch:
        m = erg.get(z["id"])
        if m and m["status"] == "complete" and "ergebnis" not in z:
            z["ergebnis"] = [m["homeGoalCount"], m["awayGoalCount"]]
            z["treffer"] = bool(zm.ausgang(m)[zm.MAERKTE.index(z["tipp"])])
    with open(BUCH, "w") as f:
        for z in buch:
            f.write(json.dumps(z, ensure_ascii=False) + "\n")
    fertig = [z for z in buch if "ergebnis" in z]
    P(f"Tippbuch: {len(buch)} Spiele, davon ausgewertet {len(fertig)}, offen {len(buch) - len(fertig)}")
    for titel, teil in (("Gespielt (Spielen: ja, kein Veto)", [z for z in fertig if z["spielen"] and "veto" not in z]),
                        ("Vom Prüfer gestrichen (Veto)", [z for z in fertig if z["spielen"] and "veto" in z]),
                        ("Nur beobachtet", [z for z in fertig if not z["spielen"]])):
        if not teil:
            P(f"{titel}: noch nichts")
            continue
        mq = [z for z in teil if z["quote"]]
        gv = np.mean([z["treffer"] * z["quote"] - 1 for z in mq]) if mq else float("nan")
        P(f"{titel}: {len(teil)} Tipps, {sum(z['treffer'] for z in teil)} Treffer = {np.mean([z['treffer'] for z in teil]):.0%}, "
          f"Gewinn/Verlust je Einsatz {gv:+.1%} (bei {len(mq)} Tipps mit Quote)")
        for name in zm.MAERKTE:
            t = [z for z in teil if z["tipp"] == name]
            if t:
                P(f"  {name}: {sum(z['treffer'] for z in t)} von {len(t)}")
    gespielt = sum(1 for z in fertig if z["spielen"] and "veto" not in z)
    for nr, name in VETO_GRUENDE.items():
        t = [z for z in fertig if z.get("veto", {}).get("grund") == nr]
        if t:
            P(f"  Veto-Grund {nr} ({name}): {sum(z['treffer'] for z in t)} Treffer von {len(t)} gestrichenen Tipps")
    P(f"Probelauf: {gespielt} von {PROBELAUF} gespielten Tipps ausgewertet"
      + (" – erst danach gibt es eine Aussage über das System." if gespielt < PROBELAUF else " – Probelauf erreicht."))
    vorwaerts(arg.cache, fertig)
    se = [z for z in fertig if "startelf" in z]
    if se:
        for z in se:
            z["startelf"]["treffer"] = bool(zm.ausgang({"homeGoalCount": z["ergebnis"][0], "awayGoalCount": z["ergebnis"][1]})[zm.MAERKTE.index(z["startelf"]["tipp"])])
        g = [z for z in se if z["startelf"]["spielen"]]
        P(f"Mit Startelf neu gerechnet: {len(se)} Spiele; Tipp oder „Spielen“ geändert bei {sum(1 for z in se if (z['startelf']['tipp'], z['startelf']['spielen']) != (z['tipp'], z['spielen']))};"
          f" gespielt {len(g)}, Treffer {sum(z['startelf']['treffer'] for z in g)}")
    for z in fertig[-30:]:
        zeit = datetime.datetime.fromtimestamp(z["anstoss"], BERLIN)
        P(f"  {zeit:%d.%m.} {z['heim']} – {z['gast']} {z['ergebnis'][0]}:{z['ergebnis'][1]} · {z['tipp']} · "
          f"{'Treffer' if z['treffer'] else 'daneben'}{'' if z['spielen'] else ' (nur beobachtet)'}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("was", choices=("liste", "startelf", "veto", "auswertung"))
    ap.add_argument("--cache", required=True)
    ap.add_argument("--tag")
    ap.add_argument("--tage", type=int, default=1)
    ap.add_argument("--eintragen", action="store_true")
    ap.add_argument("--fenster", type=int, default=90, help="startelf: Spiele, die in so vielen Minuten beginnen")
    ap.add_argument("--id", type=int, help="veto: Spiel-id aus dem Tippbuch")
    ap.add_argument("--grund", type=int, help="veto: Nummer aus der festen Liste (1–5)")
    ap.add_argument("--text", help="veto: ein Satz mit dem Beleg")
    a = ap.parse_args()
    {"liste": liste, "startelf": startelf, "veto": veto, "auswertung": auswertung}[a.was](a)
