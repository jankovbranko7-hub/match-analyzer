#!/usr/bin/env python3
"""System D – Daten: lädt alle Ligen des FootyStats-Abos (Spielzeiten ab 2020/21) schlank in einen Cache-Ordner.

Aufruf:  python3 -I werkzeuge/d_daten.py holen --cache <Ordner> [--frisch-laufend]
         python3 -I werkzeuge/d_daten.py stand --cache <Ordner>

Je Saison ein Abruf `league-matches` (bei mehr als einer Seite mehrere). Gespeichert werden nur die Felder, die die Prüfung
braucht (Ergebnis, Halbzeitstand, Torminuten, xG, Quoten der geprüften Märkte). Der Schlüssel bleibt in der Umgebung (`fs.sh`).
"""
import argparse
import concurrent.futures
import json
import os
import subprocess
import sys

S = os.path.dirname(os.path.abspath(__file__))
JAHRE = {"20202021": 0, "2020": 0, "20212022": 1, "2021": 1, "20222023": 2, "2022": 2, "20232024": 3, "2023": 3,
         "20242025": 4, "2024": 4, "20252026": 5, "2025": 5, "20262027": 6, "2026": 6}
JAHRNAME = ["2020/21", "2021/22", "2022/23", "2023/24", "2024/25", "2025/26", "2026/27"]
POKALE = {"Europe UEFA Champions League": "CL", "Europe UEFA Europa League": "EL", "Europe UEFA Europa Conference League": "ECL"}
AUSSEN = {"International UEFA Nations League"}       # keine Vereinsliga

FELDER = ("id", "homeID", "awayID", "home_name", "away_name", "status", "roundID", "game_week", "date_unix",
          "homeGoalCount", "awayGoalCount", "ht_goals_team_a", "ht_goals_team_b", "homeGoals", "awayGoals",
          "goal_timings_recorded", "team_a_xg", "team_b_xg", "no_home_away",
          "odds_ft_1", "odds_ft_x", "odds_ft_2", "odds_ft_over15", "odds_ft_under15", "odds_ft_over25", "odds_ft_under25",
          "odds_ft_over35", "odds_ft_under35", "odds_btts_yes", "odds_btts_no",
          "odds_doublechance_1x", "odds_doublechance_12", "odds_doublechance_x2",
          "odds_1st_half_over05", "odds_1st_half_under05", "odds_1st_half_over15", "odds_1st_half_under15",
          "odds_2nd_half_over05", "odds_2nd_half_under05", "odds_2nd_half_over15", "odds_2nd_half_under15",
          "avg_potential", "o25_potential", "o05HT_potential", "o15_2H_potential")


def fs(*a):
    out = subprocess.run([S + "/fs.sh", *a], capture_output=True, text=True).stdout
    if "__HTTP 200" not in out:
        return None
    return json.loads(out[:out.rfind("__HTTP")])


def ligaliste(cache):
    f = os.path.join(cache, "league-list.json")
    if not os.path.exists(f):
        out = subprocess.run([S + "/fs.sh", "league-list", "chosen_leagues_only=true"], capture_output=True, text=True).stdout
        open(f, "w").write(out)
    t = open(f).read()
    out = {}
    for l in json.loads(t[:t.rfind("__HTTP")])["data"]:
        if l["name"] in AUSSEN:
            continue
        out[l["name"]] = {JAHRE[str(s["year"])]: s["id"] for s in l["season"] if str(s["year"]) in JAHRE}
    return out


def hole(sid, cache, frisch=False):
    f = os.path.join(cache, f"d_{sid}.json")
    if os.path.exists(f) and not frisch:
        return True
    daten, seite = [], 1
    while True:
        j = fs("league-matches", f"season_id={sid}", "max_per_page=1000", f"page={seite}")
        if j is None:
            return False
        daten += [{k: m.get(k) for k in FELDER} for m in j["data"]]
        if seite >= (j.get("pager") or {}).get("max_page", 1):
            break
        seite += 1
    json.dump(daten, open(f, "w"))
    return True


def alle(cache, nur_saison=None):
    """Alle Spiele aller Ligen: Liste von dicts mit `liga`, `saison` (0 = 2020/21 … 6 = 2026/27), `art` (Liga / CL / EL / ECL)."""
    out = []
    for liga, saisons in sorted(ligaliste(cache).items()):
        for s, sid in sorted(saisons.items()):
            if nur_saison is not None and s != nur_saison:
                continue
            f = os.path.join(cache, f"d_{sid}.json")
            if not os.path.exists(f):
                continue
            for m in json.load(open(f)):
                if m["status"] in ("canceled", "cancelled", "suspended"):
                    continue
                m["liga"], m["saison"], m["art"] = liga, s, POKALE.get(liga, "Liga")
                out.append(m)
    out.sort(key=lambda m: (m["date_unix"], m["id"]))
    return out


def laufend(cache, frisch=True, ligen=None):
    """Alle Ligaspiele der laufenden Spielzeit (2026 bzw. 2026/27) – auch die noch nicht gespielten. `ligen`: Liste von
    Namensteilen (klein geschrieben); dann werden nur diese Ligen geholt und geliefert (spart Abrufe – das Stundenlimit von
    FootyStats teilen sich alle Systeme). Rückgabe (Spiele, Liste der nicht abrufbaren Ligen; dort gilt der letzte Stand im Cache)."""
    def passt(liga):
        return liga not in POKALE and (not ligen or any(x in liga.lower() for x in ligen))
    ids = [(liga, s[6]) for liga, s in sorted(ligaliste(cache).items()) if 6 in s and passt(liga)]
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        ok = list(ex.map(lambda a: hole(a[1], cache, frisch), ids))
    return [m for m in alle(cache, nur_saison=6) if passt(m["liga"])], [liga for (liga, _), o in zip(ids, ok) if not o]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("was", choices=("holen", "stand"))
    ap.add_argument("--cache", required=True)
    ap.add_argument("--frisch-laufend", action="store_true", help="Spielzeiten 2026 und 2026/27 neu holen")
    arg = ap.parse_args()
    os.makedirs(arg.cache, exist_ok=True)
    ll = ligaliste(arg.cache)
    if arg.was == "holen":
        auftraege = [(sid, arg.frisch_laufend and s == 6) for saisons in ll.values() for s, sid in saisons.items()]
        with concurrent.futures.ThreadPoolExecutor(4) as ex:
            erg = list(ex.map(lambda a: hole(a[0], arg.cache, a[1]), auftraege))
        print(f"{sum(erg)} von {len(erg)} Spielzeiten im Cache; fehlgeschlagen: {[a[0] for a, e in zip(auftraege, erg) if not e]}")
    sp = alle(arg.cache)
    fertig = [m for m in sp if m["status"] == "complete"]
    print(f"Ligen {len(ll)} · Spiele {len(sp)} · abgeschlossen {len(fertig)}")
    for liga in sorted(ll):
        z = []
        for s in range(7):
            t = [m for m in fertig if m["liga"] == liga and m["saison"] == s]
            if not t:
                z.append(f"{JAHRNAME[s]}: –")
                continue
            q = sum(1 for m in t if (m.get("odds_ft_1") or 0) > 1) / len(t)
            x = sum(1 for m in t if (m.get("team_a_xg") or 0) > 0) / len(t)
            z.append(f"{JAHRNAME[s]}: {len(t)} (Q {100 * q:.0f} %, xG {100 * x:.0f} %)")
        print(f"- {liga}: " + " · ".join(z))


if __name__ == "__main__":
    sys.exit(main())
