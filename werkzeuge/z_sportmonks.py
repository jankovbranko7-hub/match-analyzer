#!/usr/bin/env python3
"""System Z („Zwei-Quellen-Rechner“) – Sportmonks-Lader: Spiele einer Liga mit Ausfällen/Sperren und Aufstellungen.

Aufruf:  python3 -I werkzeuge/z_sportmonks.py ligen                       freigeschaltete Ligen und Paket
         python3 -I werkzeuge/z_sportmonks.py holen --cache DIR [--frisch-laufend]
Ablage je Saison `sm_<season_id>.json` (gekürzt auf die Felder, die System Z braucht). Der Token bleibt in der Umgebung
(`SPORTMONKS_API_TOKEN`), wird nie ausgegeben oder gespeichert. Cache außerhalb des Repos.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

B = "https://api.sportmonks.com/v3/football/"
# Name in System Z -> Liga-Nummer bei Sportmonks
LIGEN = {"Bundesliga": 82, "2. Bundesliga": 85, "La Liga": 564, "Serie A": 384, "Ligue 1": 301}
START, BANK = 11, 12  # lineups.type_id


def api(pfad, **q):
    tok = os.environ.get("SPORTMONKS_API_TOKEN", "")
    if not tok or tok == "PLATZHALTER":
        sys.exit("Sportmonks: SPORTMONKS_API_TOKEN fehlt in der Umgebung.")
    q["api_token"] = tok
    url = B + pfad + "?" + urllib.parse.urlencode(q, safe=";:,")
    for versuch in range(4):
        try:
            with urllib.request.urlopen(url, timeout=90) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(120)
                continue
            if e.code in (401, 403, 404):
                return {"fehler": e.code}
            time.sleep(5 * (versuch + 1))
        except Exception:  # noqa: BLE001 – Netzfehler: erneut versuchen, Adresse (mit Token) nie ausgeben
            time.sleep(5 * (versuch + 1))
    return {"fehler": "netz"}


def frei():
    """{Liganame: (Liga-Nummer, [(season_id, name, finished), …])} für die freigeschalteten der fünf Ligen."""
    j = api("leagues", per_page=50)
    da = {l["id"] for l in j.get("data", [])}
    out = {}
    for name, lid in LIGEN.items():
        if lid not in da:
            continue
        s = api("seasons", filters=f"seasonLeagues:{lid}", per_page=50).get("data", [])
        out[name] = (lid, sorted((x["id"], x["name"], bool(x.get("finished"))) for x in s))
    return out, j.get("subscription", [])


def kurz(f):
    heim = next((p for p in f.get("participants", []) if (p.get("meta") or {}).get("location") == "home"), {})
    gast = next((p for p in f.get("participants", []) if (p.get("meta") or {}).get("location") == "away"), {})
    aus = []
    for s in f.get("sidelined", []):
        sl = s.get("sideline") or {}
        aus.append({"pid": s.get("participant_id") or sl.get("team_id"), "player_id": sl.get("player_id"),
                    "name": (s.get("player") or {}).get("display_name"), "pos": (s.get("player") or {}).get("position_id"),
                    "kat": sl.get("category"), "von": sl.get("start_date"), "bis": sl.get("end_date"),
                    "fertig": sl.get("completed"), "art": sl.get("type_id")})
    auf = [{"pid": l.get("team_id"), "player_id": l.get("player_id"), "name": l.get("player_name"), "typ": l.get("type_id"),
            "pos": l.get("position_id")} for l in f.get("lineups", [])]
    return {"id": f["id"], "zeit": f.get("starting_at_timestamp"), "datum": (f.get("starting_at") or "")[:10], "status": f.get("state_id"),
            "heim": heim.get("name"), "heim_id": heim.get("id"), "gast": gast.get("name"), "gast_id": gast.get("id"),
            "ausfaelle": aus, "aufstellung": auf}


def hole(sid, cache, frisch=False):
    f = os.path.join(cache, f"sm_{sid}.json")
    if os.path.exists(f) and not frisch:
        return True
    daten, seite = [], 1
    while True:
        j = api("fixtures", filters=f"fixtureSeasons:{sid}", include="participants;sidelined.sideline;sidelined.player;lineups",
                per_page=50, page=seite)
        if "data" not in j:
            if j.get("fehler") or seite == 1:
                return False
            break
        daten += [kurz(x) for x in j["data"]]
        if not (j.get("pagination") or {}).get("has_more"):
            break
        seite += 1
    json.dump(daten, open(f + ".neu", "w"))
    os.replace(f + ".neu", f)
    return True


def lade(cache):
    """{Liganame: [Spiele …]} aus dem Cache, nach Zeit sortiert."""
    idx = os.path.join(cache, "sm_ligen.json")
    if not os.path.exists(idx):
        return {}
    out = {}
    for name, (lid, saisons) in json.load(open(idx)).items():
        sp = []
        for sid, sname, _ in saisons:
            f = os.path.join(cache, f"sm_{sid}.json")
            if os.path.exists(f):
                for m in json.load(open(f)):
                    m["saison"] = sname
                    sp.append(m)
        out[name] = sorted(sp, key=lambda m: m["zeit"] or 0)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("was", choices=("ligen", "holen"))
    ap.add_argument("--cache")
    ap.add_argument("--frisch-laufend", action="store_true")
    ap.add_argument("--ab", default="2023/2024", help="älteste Saison (Sportmonks zeigt Ausfälle nur für die letzten Spielzeiten)")
    arg = ap.parse_args()
    ligen, abo = frei()
    if arg.was == "ligen":
        for s in abo:
            print("Paket:", ", ".join(str(p.get("plan")) for p in s.get("plans", [])),
                  "| Zusätze:", ", ".join(str(a.get("add_on")) for a in s.get("add_ons", [])) or "keine")
        for name, lid in LIGEN.items():
            print(f"{name} ({lid}):", "freigeschaltet" if name in ligen else "NICHT freigeschaltet")
        return
    if not arg.cache:
        sys.exit("--cache fehlt")
    os.makedirs(arg.cache, exist_ok=True)
    for name in ligen:
        lid, s = ligen[name]
        ligen[name] = (lid, [x for x in s if x[1] >= arg.ab])
    json.dump(ligen, open(os.path.join(arg.cache, "sm_ligen.json"), "w"))
    for name, (lid, saisons) in ligen.items():
        for sid, sname, fertig in saisons:
            ok = hole(sid, arg.cache, arg.frisch_laufend and not fertig)
            print(name, sname, "ok" if ok else "FEHLER")


if __name__ == "__main__":
    main()
