#!/usr/bin/env python3
"""Quellenvergleich der Teamnews-Quellen – nur Spielsuche (Wunsch des Nutzers vom 03.12.2026: „Prüfe die Quellen gegeneinander“).

Maßstab sind die echten Aufstellungen (API-Football, Abfrage „fixtures/lineups“): Stand ein als fehlend gemeldeter Spieler
wirklich nicht im Kader? Und wurde ein Stammspieler, der neu fehlte, vorher gemeldet?

  rueckblick  --cache DIR              API-Football gegen die Aufstellungen des letzten Spieltags (nur dort hängen die
                                       Meldungen am Spiel und bleiben nachlesbar)
  stand       --cache DIR --aus DATEI  heutige Listen aller Quellen nebeneinander; legt sie für die spätere Auswertung ab
  auswertung  --cache DIR --aus DATEI  abgelegte Listen gegen die Aufstellungen der inzwischen gespielten Spiele

Seit 04.12.2026 läuft Sportmonks (teamnews2.py) als weitere Quelle mit; dafür ist die 2. Bundesliga aufgenommen (dort führt
API-Football selbst keine Ausfälle, aber die Aufstellungen als Maßstab).
Der Schlüssel für API-Football liegt nicht im Projekt (Umgebung, für v3.football.api-sports.io). Keine Quoten, keine Tipps.
"""
import argparse
import collections
import datetime
import json
import os
import re
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import teamnews2 as t2  # noqa: E402

B = "https://v3.football.api-sports.io"
# Schlüssel in teamnews2, Liga-Nummer bei API-Football, Name
LIGEN = [("premier-league", 39, "Premier League"), ("championship", 40, "Championship"), ("league-one", 41, "League One"),
         ("bundesliga", 78, "Bundesliga"), ("2-bundesliga", 79, "2. Bundesliga"), ("la-liga", 140, "La Liga"), ("serie-a", 135, "Serie A"),
         ("brazil-serie-a", 71, "Brasilien Serie A"), ("eliteserien", 103, "Eliteserien"), ("allsvenskan", 113, "Allsvenskan"),
         ("champions-league", 2, "Champions League"), ("europa-league", 3, "Europa League"),
         ("ligue-1", 61, "Ligue 1"), ("eredivisie", 88, "Eredivisie"), ("super-lig", 203, "Süper Lig"),
         ("denmark-superliga", 119, "Dänemark Superliga"), ("mls", 253, "MLS")]
FERTIG = ("FT", "AET", "PEN")


def api(pfad, cache, frisch=False):
    f = os.path.join(cache, re.sub(r"[^A-Za-z0-9]+", "_", pfad).strip("_") + ".json")
    if not frisch and os.path.exists(f):
        return json.load(open(f, encoding="utf-8"))
    time.sleep(0.25)
    with urllib.request.urlopen(urllib.request.Request(B + pfad, headers=t2.UA), timeout=60) as r:
        d = json.loads(r.read().decode("utf-8", "ignore"))
    if d.get("errors"):
        raise ValueError(f"API-Football meldet zu {pfad}: {str(d['errors'])[:150]}")
    json.dump(d, open(f, "w", encoding="utf-8"))
    return d


def jahr(lid, cache):
    return api(f"/leagues?id={lid}&current=true", cache)["response"][0]["seasons"][0]["year"]


def aufstellung(fid, cache, frisch=False):
    """{team_id: (Startelf {id: Name}, Bank {id: Name})} – leer, wenn der Anbieter (noch) keine Aufstellung hat."""
    out = {}
    for t in api(f"/fixtures/lineups?fixture={fid}", cache, frisch)["response"]:
        s = {p["player"]["id"]: p["player"]["name"] or "?" for p in t.get("startXI") or []}
        b = {p["player"]["id"]: p["player"]["name"] or "?" for p in t.get("substitutes") or []}
        if len(s) == 11:
            out[t["team"]["id"]] = (s, b)
    return out


def meldungen(lid, j, cache, frisch=False):
    """{(fixture_id, team_id): [(player_id, Name, 'fest'|'unsicher', Grund)]}"""
    out = collections.defaultdict(list)
    for e in api(f"/injuries?league={lid}&season={j}", cache, frisch)["response"]:
        p = e["player"]
        out[(e["fixture"]["id"], e["team"]["id"])].append((p.get("id"), p.get("name") or "?", "unsicher" if p.get("type") == "Questionable" else "fest", p.get("reason") or ""))
    return out


def spiele(lid, j, von, bis, cache, frisch=False):
    return sorted(api(f"/fixtures?league={lid}&season={j}&from={von}&to={bis}", cache, frisch)["response"], key=lambda f: f["fixture"]["date"])


def letzte_zwei(fx):
    """{team_id: (Name, letztes gespieltes Spiel, das davor oder None)}"""
    je = collections.defaultdict(list)
    for f in fx:
        if f["fixture"]["status"]["short"] in FERTIG:
            for seite in ("home", "away"):
                je[f["teams"][seite]["id"]].append((f["teams"][seite]["name"], f["fixture"]["id"]))
    return {t: (l[-1][0], l[-1][1], l[-2][1] if len(l) > 1 else None) for t, l in je.items()}


def anteil(a, b):
    return f"{a} von {b}" + (f" ({100 * a / b:.0f} %)" if b else "")


def rueckblick(arg):
    heute = datetime.date.today()
    summe = collections.Counter()
    print(f"# Rückblick API-Football gegen die Aufstellungen · letzter Spieltag je Team · Stand {heute:%d.%m.%Y}")
    for _, lid, name in LIGEN:
        j = jahr(lid, arg.cache)
        lz = letzte_zwei(spiele(lid, j, heute - datetime.timedelta(days=24), heute, arg.cache))
        mel = meldungen(lid, j, arg.cache)
        z = collections.Counter()
        for tid, (_, n, v) in lz.items():
            a = aufstellung(n, arg.cache).get(tid)
            if not a:
                z["ohne Aufstellung"] += 1
                continue
            start, bank = a
            z["Teams"] += 1
            eintraege = mel.get((n, tid), [])
            z["Teams mit Meldung"] += bool(eintraege)
            for pid, _, art, _ in eintraege:
                wo = "Startelf" if pid in start else "Bank" if pid in bank else "nicht im Kader"
                z[f"{art}: {wo}"] += 1
            vor = aufstellung(v, arg.cache).get(tid) if v else None
            if vor:
                neu = [pid for pid in vor[0] if pid not in start and pid not in bank]
                gemeldet = {pid for pid, _, _, _ in eintraege}
                z["neu fehlend"] += len(neu)
                z["neu fehlend gemeldet"] += sum(pid in gemeldet for pid in neu)
        summe.update(z)
        fest = z["fest: Startelf"] + z["fest: Bank"] + z["fest: nicht im Kader"]
        uns = z["unsicher: Startelf"] + z["unsicher: Bank"] + z["unsicher: nicht im Kader"]
        print(f"- {name}: {z['Teams']} Teams (mit Meldung {z['Teams mit Meldung']}) · „fehlt“ gemeldet und wirklich nicht im Kader {anteil(z['fest: nicht im Kader'], fest)}"
              f" – trotzdem Startelf {z['fest: Startelf']}, Bank {z['fest: Bank']} · „fraglich“ {uns}: Startelf {z['unsicher: Startelf']}, Bank {z['unsicher: Bank']}, fehlte {z['unsicher: nicht im Kader']}"
              f" · neu fehlende Stammspieler vorher gemeldet {anteil(z['neu fehlend gemeldet'], z['neu fehlend'])}"
              + (f" · ohne Aufstellung {z['ohne Aufstellung']}" if z["ohne Aufstellung"] else ""))
    fest = summe["fest: Startelf"] + summe["fest: Bank"] + summe["fest: nicht im Kader"]
    print(f"- **Gesamt:** „fehlt“ richtig {anteil(summe['fest: nicht im Kader'], fest)} · trotzdem Startelf {summe['fest: Startelf']}, Bank {summe['fest: Bank']}"
          f" · neu fehlende Stammspieler vorher gemeldet {anteil(summe['neu fehlend gemeldet'], summe['neu fehlend'])}")
    print("_„Neu fehlend“ = stand im Spiel davor in der Startelf und war jetzt weder in der Startelf noch auf der Bank. Nicht jeder davon ist verletzt"
          " (auch Trainerentscheid) – 100 % sind nicht erreichbar. Ob eine Meldung erst nach dem Anpfiff nachgetragen wurde, zeigt der Anbieter nicht._")


def art(status):
    s = status.lower()
    if s.startswith("gesperrt"):
        return "fest"
    if "fragezeichen" in s or s.startswith(("fraglich", "angeschlagen", "unklar")):
        return "unsicher"
    return "fest" if s.startswith("fehlt") else "unsicher"


def drin(name, namen, liste):
    """Steht der Spieler (Name und weitere Schreibweisen) in der Liste von Namen?"""
    return any(t2.gleich_spieler(a, b) for a in [name] + list(namen) for b in liste)


def stand(arg):
    heute = datetime.date.today()
    ablage = dict(erstellt=time.strftime("%Y-%m-%d %H:%M"), teams=[])
    print(f"# Quellen nebeneinander · Spiele der nächsten 4 Tage · Stand {time.strftime('%d.%m.%Y %H:%M')}")
    for key, lid, name in LIGEN:
        j = jahr(lid, arg.cache)
        kommend = [f for f in spiele(lid, j, heute, heute + datetime.timedelta(days=4), arg.cache, True) if f["fixture"]["status"]["short"] in ("NS", "TBD")]
        if not kommend:
            print(f"- {name}: kein Spiel in den nächsten 4 Tagen")
            continue
        mel = meldungen(lid, j, arg.cache, True)
        lz = letzte_zwei(spiele(lid, j, heute - datetime.timedelta(days=24), heute, arg.cache))
        andere = []
        for qname, func, par, _ in t2.quellen_fuer(key) or []:
            if func is t2.apifootball:
                continue
            try:
                andere.append((qname, func(par)[0]))
            except Exception as e:  # noqa: BLE001
                print(f"  - {name}: Quelle „{qname}“ nicht abrufbar ({type(e).__name__})")
        z = collections.defaultdict(collections.Counter)
        gesehen = set()
        for f in kommend:
            fid = f["fixture"]["id"]
            gemeldet = any(mel.get((fid, f["teams"][s]["id"])) for s in ("home", "away"))
            for seite in ("home", "away"):
                tid, tname = f["teams"][seite]["id"], f["teams"][seite]["name"]
                if tid in gesehen:
                    continue
                gesehen.add(tid)
                vor = aufstellung(lz[tid][1], arg.cache).get(tid) if tid in lz else None
                e = dict(liga=name, team=tname, team_id=tid, spiel=fid, datum=f["fixture"]["date"][:10], gemeldet=gemeldet,
                         vorher=sorted(vor[0].values()) if vor else [], quellen={"API-Football": [[n, a, []] for _, n, a, _ in mel.get((fid, tid), [])]})
                for qname, daten in andere:
                    t = t2.finde_team(daten, tname)
                    if t is None:
                        z[qname]["Team nicht gefunden"] += 1
                        continue
                    e["quellen"][qname] = [[x["spieler"], art(x["status"]), [n for n in x.get("namen", []) if n]] for x in daten[t]]
                    if gemeldet:
                        a_fest = [n for n, a, _ in e["quellen"]["API-Football"] if a == "fest"]
                        a_alle = [n for n, _, _ in e["quellen"]["API-Football"]]
                        o_fest = [(n, nn) for n, a, nn in e["quellen"][qname] if a == "fest"]
                        o_alle = [(n, nn) for n, _, nn in e["quellen"][qname]]
                        z[qname]["Teams"] += 1
                        z[qname]["beide fest"] += sum(drin(n, nn, a_fest) for n, nn in o_fest)
                        z[qname]["nur andere fest"] += sum(not drin(n, nn, a_alle) for n, nn in o_fest)
                        z[qname]["nur API fest"] += sum(not any(drin(n, nn, [a]) for n, nn in o_alle) for a in a_fest)
                ablage["teams"].append(e)
        offen = sum(1 for f in kommend if not any(mel.get((f["fixture"]["id"], f["teams"][s]["id"])) for s in ("home", "away")))
        print(f"- {name}: {len(kommend)} Spiele, davon bei API-Football noch ohne Meldung {offen}")
        for qname, c in z.items():
            print(f"  - gegen „{qname}“ ({c['Teams']} Teams): als fehlend in beiden {c['beide fest']} · nur dort {c['nur andere fest']} · nur bei API-Football {c['nur API fest']}"
                  + (f" · Team dort nicht gefunden {c['Team nicht gefunden']}" if c["Team nicht gefunden"] else ""))
    json.dump(ablage, open(arg.aus, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"_Abgelegt: {len(ablage['teams'])} Teams in {arg.aus} – nach den Spielen mit „auswertung“ gegen die Aufstellungen prüfen._")


def auswertung(arg):
    ablage = json.load(open(arg.aus, encoding="utf-8"))
    z = collections.defaultdict(collections.Counter)
    offen = 0
    for e in ablage["teams"]:
        a = aufstellung(e["spiel"], arg.cache, True).get(e["team_id"])
        if not a:
            offen += 1
            continue
        start, kader = list(a[0].values()), list(a[0].values()) + list(a[1].values())
        neu = [n for n in e["vorher"] if not drin(n, [], kader)]
        for q, liste in e["quellen"].items():
            for gruppe in (q, f"{q} · {e['liga']}"):
                c = z[gruppe]
                c["Teams"] += 1
                for n, a_, nn in liste:
                    wo = "Startelf" if drin(n, nn, start) else "Bank" if drin(n, nn, kader) else "nicht im Kader"
                    c[f"{a_}: {wo}"] += 1
                c["neu fehlend"] += len(neu)
                c["neu fehlend gemeldet"] += sum(any(drin(n, nn, [x]) for n, _, nn in liste) for x in neu)
    print(f"# Auswertung des Quellenvergleichs vom {ablage['erstellt']} · {offen} Teams noch ohne Aufstellung")
    for gruppe in sorted(z, key=lambda g: (" · " in g, g)):
        c = z[gruppe]
        fest = c["fest: Startelf"] + c["fest: Bank"] + c["fest: nicht im Kader"]
        print(f"- {gruppe} ({c['Teams']} Teams): „fehlt“ gemeldet und wirklich nicht im Kader {anteil(c['fest: nicht im Kader'], fest)} – trotzdem Startelf {c['fest: Startelf']}, Bank {c['fest: Bank']}"
              f" · neu fehlende Stammspieler vorher gemeldet {anteil(c['neu fehlend gemeldet'], c['neu fehlend'])}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("was", choices=["rueckblick", "stand", "auswertung"])
    ap.add_argument("--cache", required=True)
    ap.add_argument("--aus", default="")
    arg = ap.parse_args()
    os.makedirs(arg.cache, exist_ok=True)
    if arg.was != "rueckblick" and not arg.aus:
        ap.error("--aus fehlt")
    {"rueckblick": rueckblick, "stand": stand, "auswertung": auswertung}[arg.was](arg)


if __name__ == "__main__":
    main()
