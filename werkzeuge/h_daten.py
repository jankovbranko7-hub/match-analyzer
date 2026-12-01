#!/usr/bin/env python3
"""System H („Schattenmarkt“) – Daten: alle Vereinsligen des FootyStats-Abos ab 2020/21 mit den Feldern, die bisher kein System
nutzt (Ecken samt Halbzeit-Aufteilung und Quoten, Halbzeit-Märkte, Angriffe, Einwürfe, Abstöße, Freistöße, Torminuten).

Aufruf:  python3 -I werkzeuge/h_daten.py holen --cache <Ordner> [--frisch-laufend]
Ablage je Saison `e_<season_id>.json` und `league-list.json` – dasselbe Format, das `b_torsaetze.alle()` liest.
Der Schlüssel bleibt in der Umgebung (`fs.sh`) und wird nie gespeichert. Der Cache-Ordner liegt außerhalb des Repos.
"""
import argparse
import concurrent.futures
import json
import os
import subprocess
import sys

S = os.path.dirname(os.path.abspath(__file__))
JAHRE = {"20202021", "2020", "20212022", "2021", "20222023", "2022", "20232024", "2023", "20242025", "2024", "20252026", "2025", "20262027", "2026"}
AUSSEN = {"International UEFA Nations League", "Europe UEFA Champions League", "Europe UEFA Europa League", "Europe UEFA Europa Conference League"}
ZAEHLER = ("corners", "shots", "shotsOnTarget", "shotsOffTarget", "fouls", "offsides", "yellow_cards", "red_cards", "possession", "attacks",
           "dangerous_attacks", "throwins", "freekicks", "goalkicks", "xg", "fh_corners", "2h_corners", "penalties_won", "cards_num")
FELDER = (["id", "homeID", "awayID", "home_name", "away_name", "status", "roundID", "game_week", "date_unix", "homeGoalCount", "awayGoalCount",
           "ht_goals_team_a", "ht_goals_team_b", "goals_2hg_team_a", "goals_2hg_team_b", "homeGoals", "awayGoals", "attendance", "coach_a_ID",
           "coach_b_ID", "no_home_away", "team_a_xg_prematch", "team_b_xg_prematch"]
          + [f"team_{s}_{z}" for z in ZAEHLER for s in "ab"])


def fs(*a):
    out = subprocess.run([S + "/fs.sh", *a], capture_output=True, text=True).stdout
    if "__HTTP 200" not in out:
        return None
    try:
        return json.loads(out[:out.rfind("__HTTP")])
    except ValueError:
        return None


def hole(sid, cache, frisch=False):
    f = os.path.join(cache, f"e_{sid}.json")
    if os.path.exists(f) and not frisch:
        return True
    daten, seite = [], 1
    while True:
        j = fs("league-matches", f"season_id={sid}", "max_per_page=1000", f"page={seite}")
        if j is None or not isinstance(j.get("data"), list):
            return False
        for m in j["data"]:
            z = {k: m.get(k) for k in FELDER}
            z.update({k: v for k, v in m.items() if k.startswith("odds_")})
            daten.append(z)
        if seite >= (j.get("pager") or {}).get("max_page", 1):
            break
        seite += 1
    json.dump(daten, open(f + ".neu", "w"))
    os.replace(f + ".neu", f)
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("was", choices=("holen",))
    ap.add_argument("--cache", required=True)
    ap.add_argument("--frisch-laufend", action="store_true")
    arg = ap.parse_args()
    os.makedirs(arg.cache, exist_ok=True)
    f = os.path.join(arg.cache, "league-list.json")
    if not os.path.exists(f):
        j = fs("league-list", "chosen_leagues_only=true")
        if j is None:
            sys.exit("FootyStats: Ligaliste nicht abrufbar.")
        json.dump(j, open(f, "w"))
    auftraege = [(x["id"], arg.frisch_laufend and str(x["year"]) in ("2026", "20262027")) for l in json.load(open(f))["data"]
                 if l["name"] not in AUSSEN for x in l["season"] if str(x["year"]) in JAHRE]
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        erg = list(ex.map(lambda a: hole(a[0], arg.cache, a[1]), auftraege))
    print(f"{sum(erg)} von {len(erg)} Spielzeiten im Cache; fehlgeschlagen: {[a[0] for a, e in zip(auftraege, erg) if not e]}")


if __name__ == "__main__":
    main()
