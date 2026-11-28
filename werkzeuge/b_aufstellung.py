#!/usr/bin/env python3
"""Verbesserungssuche 1.5, Teil Teamnews: Aufstellungen alter Spiele laden und Regel 7c („neue Ausfälle“) nachprüfen.

  python3 -I werkzeuge/b_aufstellung.py laden --cache <Ordner> --saisons 14968,15050 [--reserve 60]
      holt je Spiel der genannten FS-Saisons einmal `match` und legt nur das Nötige ab (Startelf, Wechsel, Torschützen,
      Karten) – eine Datei je Saison. Bricht ab, wenn vom Stundenkontingent nur noch --reserve Abrufe übrig sind;
      ein neuer Aufruf macht dort weiter.
  python3 -I werkzeuge/b_aufstellung.py auswerten --cache <Ordner>
      (siehe Funktion `auswerten`)

Der Schlüssel bleibt in der Umgebung (`fs.sh`); gespeichert werden nur Spieler-IDs, Minuten und Ergebnisse.
"""
import argparse
import collections
import json
import math
import os
import subprocess
import sys
import time

S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, S)
import c_modell as cm  # noqa: E402


def datei(cache, sid):
    return os.path.join(cache, f"aufst_{sid}.json")


def laden(arg):
    for sid in [int(x) for x in arg.saisons.split(",")]:
        f = datei(arg.cache, sid)
        gesp = json.load(open(f)) if os.path.exists(f) else {}
        spiele = [m for m in cm.lade(sid, arg.cache) if m["fertig"]]
        offen = [m for m in spiele if str(m["id"]) not in gesp]
        print(f"Saison {sid}: {len(spiele)} Spiele, schon geladen {len(spiele) - len(offen)}", flush=True)
        for i, m in enumerate(offen):
            out = subprocess.run([S + "/fs.sh", "match", f"match_id={m['id']}"], capture_output=True, text=True).stdout
            if "__HTTP 200" not in out:
                print("Abbruch: Antwort", out[-12:].strip(), flush=True)
                if "429" in out[-12:]:
                    time.sleep(60)
                    continue
                break
            j = json.loads(out[:out.rfind("__HTTP")])
            d = j["data"]
            lu, be = d.get("lineups") or {}, d.get("bench") or {}
            gesp[str(m["id"])] = dict(
                start={s: [p.get("player_id") for p in (lu.get(s) or [])] for s in ("team_a", "team_b")},
                ein={s: [(p.get("player_in_id"), p.get("player_out_id"), str(p.get("player_out_time") or "").strip())
                         for p in (be.get(s) or [])] for s in ("team_a", "team_b")},
                tore={s: [(g.get("player_id"), g.get("time"), g.get("extra")) for g in (d.get(f"{s}_goal_details") or [])]
                      for s in ("team_a", "team_b")},
                karten={s: [(c.get("player_id"), c.get("card_type"), c.get("time")) for c in (d.get(f"{s}_card_details") or [])]
                        for s in ("team_a", "team_b")})
            rest = (j.get("metadata") or {}).get("request_remaining")
            if (i + 1) % 50 == 0 or i == len(offen) - 1:
                json.dump(gesp, open(f, "w"))
                print(f"  {sid}: {i + 1}/{len(offen)} · Kontingent übrig {rest}", flush=True)
            if rest is not None and int(rest) <= arg.reserve:
                json.dump(gesp, open(f, "w"))
                print(f"Kontingent fast aufgebraucht ({rest}) – Stopp; später erneut aufrufen.", flush=True)
                return
        json.dump(gesp, open(f, "w"))
    print("fertig", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("was", choices=["laden", "auswerten"])
    ap.add_argument("--cache", required=True)
    ap.add_argument("--saisons", default="")
    ap.add_argument("--reserve", type=int, default=60)
    arg = ap.parse_args()
    if arg.was == "laden":
        laden(arg)
    else:
        auswerten(arg)


def auswerten(arg):
    """Regel 7c an alten Spielen: Was bedeutet es, wenn Stammspieler, die zuletzt starteten, heute nicht in der Startelf stehen?

    Beobachtbar ist nur die Startelf (nicht der Grund): „fehlt neu“ heißt hier „Stammspieler, startete im letzten Ligaspiel,
    steht heute nicht in der Startelf“ – das schließt Verletzung, Sperre und Schonung ein.
    """
    import numpy as np
    from b_suche import zeilen_bauen, logit_fit, logit_p
    P = print
    sp = cm.alle_spiele(arg.cache)
    Z = zeilen_bauen(sp)
    X = lambda teil: np.array([[z["H"]["xd"] - z["A"]["xd"], z["H"]["td"] - z["A"]["td"], z["H"]["ppg"] - z["A"]["ppg"]] for z in teil])
    wh = logit_fit(X(Z), np.array([float(z["y"]["Heimsieg"]) for z in Z]))
    wa = logit_fit(X(Z), np.array([float(z["y"]["Auswärtssieg"]) for z in Z]))
    for z, a, b in zip(Z, logit_p(wh, X(Z)), logit_p(wa, X(Z))):
        z["basis"] = {"H": float(a), "A": float(b)}
    zeile = {z["m"]["id"]: z for z in Z}

    pos = {}
    pf = os.path.join(arg.cache, "positionen.json")
    if os.path.exists(pf):
        pos = {int(k): v for k, v in json.load(open(pf)).items()}

    F = []   # je Spiel und Seite: Merkmale aus den Aufstellungen
    geladen = 0
    for liga, ids in cm.LIGEN.items():
        for si, sid in enumerate(ids):
            if not os.path.exists(datei(arg.cache, sid)):
                continue
            auf = json.load(open(datei(arg.cache, sid)))
            hist = collections.defaultdict(list)   # team -> [dict(start=set, gespielt=set, tore=Counter)]
            for m in cm.lade(sid, arg.cache):
                a = auf.get(str(m["id"]))
                if not m["fertig"] or not a or len(a["start"]["team_a"]) != 11 or len(a["start"]["team_b"]) != 11:
                    continue
                geladen += 1
                for seite, s, t in (("H", "team_a", m["h"]), ("A", "team_b", m["a"])):
                    start = set(a["start"][s]); kam = {e[0] for e in a["ein"][s]}
                    h = hist[t]
                    z = zeile.get(m["id"])
                    if len(h) >= 6 and z:
                        n = len(h)
                        starts = collections.Counter(p for x in h for p in x["start"])
                        stamm = {p for p, c in starts.items() if c >= 0.6 * n}
                        tore = collections.Counter(); 
                        for x in h:
                            tore.update(x["tore"])
                        teamtore = sum(tore.values())
                        letzte = h[-1]["start"]
                        neu_fehlt = {p for p in stamm if p in letzte and p not in start}
                        zurueck = {p for p in stamm if p not in letzte and p not in h[-1]["kam"] and p in start}
                        top = max(tore, key=tore.get) if tore else None
                        top_wichtig = top is not None and tore[top] >= 3 and tore[top] >= 0.25 * teamtore
                        def rolle(menge, r):
                            return sum(1 for p in menge if pos.get(p) == r)
                        F.append(dict(z=z, s=seite, liga=liga, neu=len(neu_fehlt), zurueck=len(zurueck),
                                      wechsel=len(start - letzte), stamm_da=len(stamm & start), stamm=len(stamm),
                                      top_fehlt=bool(top_wichtig and top not in start), top_da=bool(top_wichtig and top in start),
                                      top_neu_fehlt=bool(top_wichtig and top in neu_fehlt),
                                      tw_neu=rolle(neu_fehlt, "Goalkeeper"), abw_neu=rolle(neu_fehlt, "Defender"),
                                      mf_neu=rolle(neu_fehlt, "Midfielder"), ang_neu=rolle(neu_fehlt, "Forward"),
                                      gf=m["gh"] if seite == "H" else m["ga"], ga=m["ga"] if seite == "H" else m["gh"]))
                    hist[t].append(dict(start=start, kam=kam, tore=collections.Counter(g[0] for g in a["tore"][s] if g[0] and g[0] > 0)))
    P("## Verbesserungssuche 1.5 · Teamnews an alten Spielen (Aufstellungen)")
    P(f"- Spiele mit vollständigen Aufstellungen: {geladen}; ausgewertete Team-Einsätze (ab dem 7. Saisonspiel): {len(F)}")
    P("- „Stammspieler“ = stand in mindestens 60 % der bisherigen Saisonspiele in der Startelf. „fehlt neu“ = Stammspieler, startete im")
    P("  letzten Ligaspiel, steht heute nicht in der Startelf (Verletzung, Sperre oder Schonung – der Grund ist nicht zu sehen).")
    if not pos:
        P("- Positionen der Spieler sind noch nicht geladen – die Aufteilung nach Tor/Abwehr/Mittelfeld/Angriff fehlt.")
    sieg = {"H": "Heimsieg", "A": "Auswärtssieg"}; geg = {"H": "A", "A": "H"}

    def faktor(name, bed):
        sub = [f for f in F if bed(f)]
        n = len(sub)
        if n < 60:
            P(f"- {name}: nur {n} Fälle – zu wenige"); return
        tr = sum(f["z"]["y"][sieg[f["s"]]] for f in sub); eb = sum(f["z"]["basis"][f["s"]] for f in sub)
        em = sum(f["z"]["pk"][sieg[f["s"]]] for f in sub); var = sum(f["z"]["pk"][sieg[f["s"]]] * (1 - f["z"]["pk"][sieg[f["s"]]]) for f in sub)
        auf_ = sum((f["z"]["m"]["q"][sieg[f["s"]]] - 1) if f["z"]["y"][sieg[f["s"]]] else -1.0 for f in sub) / n
        geg_ = sum((f["z"]["m"]["q"][sieg[geg[f["s"]]]] - 1) if f["z"]["y"][sieg[geg[f["s"]]]] else -1.0 for f in sub) / n
        merk = " ⚠ weicht vom Markt ab" if abs(tr - em) / math.sqrt(var) >= 2 else ""
        merk2 = " ◆ weicht von der Saisonstärke ab" if abs(tr - eb) / math.sqrt(var) >= 2 else ""
        P(f"- {name}: {n} Fälle · Team gewinnt {100 * tr / n:.1f} % · nach Saisonstärke erwartet {100 * eb / n:.1f} % · Markt erwartete {100 * em / n:.1f} %"
          f" · Tore {sum(f['gf'] for f in sub) / n:.2f} : {sum(f['ga'] for f in sub) / n:.2f} · Einsatz auf das Team {100 * auf_:+.1f} % · auf den Gegner {100 * geg_:+.1f} %{merk}{merk2}")

    P("\n### 1 · Neue Ausfälle von Stammspielern (Regel 7c)")
    faktor("kein Stammspieler fehlt neu", lambda f: f["neu"] == 0)
    faktor("genau 1 Stammspieler fehlt neu", lambda f: f["neu"] == 1)
    faktor("2 Stammspieler fehlen neu", lambda f: f["neu"] == 2)
    faktor("3 oder mehr fehlen neu", lambda f: f["neu"] >= 3)
    faktor("2+ fehlen neu, beim Gegner keiner", lambda f: f["neu"] >= 2 and any(g["neu"] == 0 for g in F if g["z"] is f["z"] and g["s"] != f["s"]))
    P("\n### 2 · Wie vollständig ist die Stammelf?")
    faktor("alle Stammspieler in der Startelf", lambda f: f["stamm"] >= 6 and f["stamm_da"] == f["stamm"])
    faktor("höchstens 70 % der Stammspieler in der Startelf", lambda f: f["stamm"] >= 6 and f["stamm_da"] <= 0.7 * f["stamm"])
    faktor("5 oder mehr Wechsel in der Startelf gegenüber dem letzten Spiel", lambda f: f["wechsel"] >= 5)
    faktor("keine Änderung der Startelf", lambda f: f["wechsel"] == 0)
    P("\n### 3 · Der wichtigste Torschütze (mindestens 3 Tore und ein Viertel der Teamtore)")
    faktor("Torjäger steht in der Startelf", lambda f: f["top_da"])
    faktor("Torjäger steht nicht in der Startelf", lambda f: f["top_fehlt"])
    faktor("Torjäger fehlt neu (startete zuletzt)", lambda f: f["top_neu_fehlt"])
    P("\n### 4 · Rückkehrer (Stammspieler, im letzten Spiel nicht dabei, heute in der Startelf)")
    faktor("1 Rückkehrer", lambda f: f["zurueck"] == 1)
    faktor("2 oder mehr Rückkehrer", lambda f: f["zurueck"] >= 2)
    if pos:
        P("\n### 5 · Neue Ausfälle nach Position (Regel 7b)")
        faktor("Stammtorwart fehlt neu", lambda f: f["tw_neu"] >= 1)
        faktor("1 Abwehr-Stammspieler fehlt neu", lambda f: f["abw_neu"] == 1)
        faktor("2+ Abwehr-Stammspieler fehlen neu", lambda f: f["abw_neu"] >= 2)
        faktor("1+ Mittelfeld-Stammspieler fehlt neu", lambda f: f["mf_neu"] >= 1)
        faktor("1+ Angriffs-Stammspieler fehlt neu", lambda f: f["ang_neu"] >= 1)

    P("\n### 6 · Tor-Märkte und Aufstellung (eingetroffen · vom Markt erwartet · Ertrag)")
    spiele = collections.defaultdict(dict)
    for f in F:
        spiele[f["z"]["m"]["id"]][f["s"]] = f
    paare = [v for v in spiele.values() if len(v) == 2]
    def tor(name, bed, k):
        sub = [p for p in paare if bed(p["H"], p["A"])]
        n = len(sub)
        if n < 60:
            P(f"- {name} → {k}: nur {n} Fälle – zu wenige"); return
        z = [p["H"]["z"] for p in sub]
        tr = sum(x["y"][k] for x in z); em = sum(x["pk"][k] for x in z); var = sum(x["pk"][k] * (1 - x["pk"][k]) for x in z)
        g = sum((x["m"]["q"][k] - 1) if x["y"][k] else -1.0 for x in z) / n
        merk = " ⚠ weicht vom Markt ab" if abs(tr - em) / math.sqrt(var) >= 2 else ""
        P(f"- {name} → {k}: {n} Spiele · eingetroffen {100 * tr / n:.1f} % · Markt erwartete {100 * em / n:.1f} % · Ertrag {100 * g:+.1f} %{merk}")
    tor("bei einem Team fehlt der Torjäger", lambda h, a: h["top_fehlt"] or a["top_fehlt"], "Beide treffen – Nein")
    tor("bei einem Team fehlt der Torjäger", lambda h, a: h["top_fehlt"] or a["top_fehlt"], "Unter 2,5")
    tor("bei einem Team fehlen 2+ Stammspieler neu", lambda h, a: max(h["neu"], a["neu"]) >= 2, "Über 2,5")
    tor("bei einem Team fehlen 2+ Stammspieler neu", lambda h, a: max(h["neu"], a["neu"]) >= 2, "Beide treffen – Ja")
    tor("beide Teams mit voller Stammelf", lambda h, a: all(x["stamm"] >= 6 and x["stamm_da"] == x["stamm"] for x in (h, a)), "Über 2,5")
    if pos:
        tor("bei einem Team fehlen 1+ Abwehr-Stammspieler oder der Stammtorwart neu", lambda h, a: max(h["abw_neu"] + h["tw_neu"], a["abw_neu"] + a["tw_neu"]) >= 1, "Über 2,5")
        tor("bei einem Team fehlen 1+ Abwehr-Stammspieler oder der Stammtorwart neu", lambda h, a: max(h["abw_neu"] + h["tw_neu"], a["abw_neu"] + a["tw_neu"]) >= 1, "Beide treffen – Ja")
        tor("bei einem Team fehlt 1+ Angriffs-Stammspieler neu", lambda h, a: max(h["ang_neu"], a["ang_neu"]) >= 1, "Unter 2,5")


if __name__ == "__main__":
    sys.exit(main())
