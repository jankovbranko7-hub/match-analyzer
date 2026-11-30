#!/usr/bin/env python3
"""System E – Daten: lädt alle Vereinsligen des FootyStats-Abos (Spielzeiten ab 2020/21) schlank in einen Cache-Ordner.

Aufruf:  python3 -I werkzeuge/e_daten.py holen --cache <Ordner> [--frisch-laufend]
         python3 -I werkzeuge/e_daten.py stand --cache <Ordner>

Je Saison ein Abruf `league-matches` (bei mehr als einer Seite mehrere). Gespeichert werden nur die Felder, die System E
braucht (Ergebnis, Quoten der drei Märkte Sieg / Über 2,5 / Beide treffen, dazu die FootyStats-Werte PPG, „BTTS“, „Over 2.5“,
„AVG Goals“ zum Abgleich). Der Schlüssel bleibt in der Umgebung (`fs.sh`) und wird nie gespeichert.
Der Cache-Ordner liegt außerhalb des Repos.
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
# keine Vereinsliga mit Heim-/Auswärtstabelle – System E bewertet sie nicht
AUSSEN = {"International UEFA Nations League", "Europe UEFA Champions League", "Europe UEFA Europa League",
          "Europe UEFA Europa Conference League"}

FELDER = ("id", "homeID", "awayID", "home_name", "away_name", "status", "roundID", "game_week", "date_unix",
          "homeGoalCount", "awayGoalCount", "no_home_away",
          "odds_ft_1", "odds_ft_x", "odds_ft_2", "odds_ft_over25", "odds_ft_under25", "odds_btts_yes", "odds_btts_no",
          "btts_potential", "o25_potential", "avg_potential", "pre_match_home_ppg", "pre_match_away_ppg",
          # ab hier nur für die Verbesserungssuche (`e_suche.py`) – die Regeln von Version 1.0 brauchen sie nicht
          "ht_goals_team_a", "ht_goals_team_b", "team_a_xg", "team_b_xg", "team_a_shotsOnTarget", "team_b_shotsOnTarget",
          "team_a_shots", "team_b_shots", "team_a_possession", "team_b_possession", "team_a_dangerous_attacks",
          "team_b_dangerous_attacks", "team_a_corners", "team_b_corners", "team_a_red_cards", "team_b_red_cards",
          "odds_ft_over15", "odds_ft_under15", "odds_ft_over35", "odds_ft_under35", "odds_doublechance_1x",
          "odds_doublechance_12", "odds_doublechance_x2", "odds_dnb_1", "odds_dnb_2", "odds_team_a_cs_yes", "odds_team_a_cs_no",
          "odds_team_b_cs_yes", "odds_team_b_cs_no", "odds_win_to_nil_1", "odds_win_to_nil_2", "odds_1st_half_over05",
          "odds_1st_half_under05", "pre_match_teamA_overall_ppg", "pre_match_teamB_overall_ppg", "team_a_xg_prematch",
          "team_b_xg_prematch")


def fs(*a):
    out = subprocess.run([S + "/fs.sh", *a], capture_output=True, text=True).stdout
    if "__HTTP 200" not in out:
        return None
    try:
        return json.loads(out[:out.rfind("__HTTP")])
    except ValueError:
        return None


def ligaliste(cache):
    f = os.path.join(cache, "league-list.json")
    if not os.path.exists(f):
        j = fs("league-list", "chosen_leagues_only=true")
        if j is None:
            sys.exit("FootyStats: Ligaliste nicht abrufbar.")
        json.dump(j, open(f, "w"))
    out = {}
    for l in json.load(open(f))["data"]:
        if l["name"] in AUSSEN:
            continue
        s = {JAHRE[str(x["year"])]: x["id"] for x in l["season"] if str(x["year"]) in JAHRE}
        if s:
            out[l["name"]] = s
    return out


def hole(sid, cache, frisch=False):
    f = os.path.join(cache, f"e_{sid}.json")
    if os.path.exists(f) and not frisch:
        return True
    daten, seite = [], 1
    while True:
        j = fs("league-matches", f"season_id={sid}", "max_per_page=1000", f"page={seite}")
        if j is None or not isinstance(j.get("data"), list):
            return False
        daten += [{k: m.get(k) for k in FELDER} for m in j["data"]]
        if seite >= (j.get("pager") or {}).get("max_page", 1):
            break
        seite += 1
    json.dump(daten, open(f + ".neu", "w"))
    os.replace(f + ".neu", f)
    return True


def alle(cache, nur_saison=None):
    """Alle Spiele aller Ligen: Liste von dicts mit `liga`, `saison` (0 = 2020/21 … 6 = 2026/27), nach Anstoß sortiert."""
    out = []
    for liga, saisons in sorted(ligaliste(cache).items()):
        for s, sid in sorted(saisons.items()):
            if nur_saison is not None and s != nur_saison:
                continue
            f = os.path.join(cache, f"e_{sid}.json")
            if not os.path.exists(f):
                continue
            for m in json.load(open(f)):
                if m["status"] in ("canceled", "cancelled", "suspended"):
                    continue
                m["liga"], m["saison"] = liga, s
                out.append(m)
    out.sort(key=lambda m: (m["date_unix"], m["id"]))
    return out


def laufend(cache, frisch=True, ligen=None):
    """Alle Ligaspiele der laufenden Spielzeit (2026 bzw. 2026/27) – auch die noch nicht gespielten. `ligen`: Liste von
    Namensteilen (klein geschrieben); dann werden nur diese Ligen geholt und geliefert (spart Abrufe – das Stundenlimit von
    FootyStats teilen sich alle Systeme). Rückgabe (Spiele, Liste der nicht abrufbaren Ligen; dort gilt der letzte Stand im Cache)."""
    def passt(liga):
        return not ligen or any(x in liga.lower() for x in ligen)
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
            b = sum(1 for m in t if (m.get("odds_btts_yes") or 0) > 1) / len(t)
            z.append(f"{JAHRNAME[s]}: {len(t)} (Sieg-Q {100 * q:.0f} %, BTTS-Q {100 * b:.0f} %)")
        print(f"- {liga}: " + " · ".join(z))


if __name__ == "__main__":
    sys.exit(main())
