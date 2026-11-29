#!/usr/bin/env python3
"""System C, Forschung (29.11.2026, Wunsch des Nutzers): sammelt je Spiel Eröffnungs- und Schlussquoten aller Anbieter
(OddAlerts `odds/history`) für den Bester-Preis-Test. Wiederaufnehmbar; schreibt nur in den Cache-Ordner (nicht ins Repo).
Der Schlüssel bleibt in der Umgebung (`ODDALERTS_KEY`) und erscheint in keiner Datei. Nicht Teil des Sports-Mole-Checks.
Aufruf: python3 -I werkzeuge/c_preis_sammeln.py --cache <Ordner>   (rund 70 Minuten für 14.600 Spiele)"""
import sys, json, time, datetime, os, concurrent.futures as cf
import subprocess
def _cache():
    if "--cache" not in sys.argv: sys.exit("Aufruf: python3 -I werkzeuge/c_preis_sammeln.py --cache <Ordner>")
    p = sys.argv[sys.argv.index("--cache") + 1]; os.makedirs(p, exist_ok=True); return p.rstrip("/") + "/"
P = _cache()
B = "https://data.oddalerts.com/api/"
def get(path, **q):
    args = ["curl", "-sS", "-G", B + path, "--data-urlencode", "api_token=" + os.environ["ODDALERTS_KEY"], "-m", "40", "-w", "\n__HTTP %{http_code}"]
    for k, v in q.items(): args += ["--data-urlencode", f"{k}={v}"]
    for versuch in range(4):
        out = subprocess.run(args, capture_output=True, text=True).stdout
        body, _, code = out.rpartition("\n__HTTP ")
        if code.strip() == "200":
            try: return json.loads(body)
            except Exception: return None
        if code.strip() in ("429", "503"): time.sleep(20 * (versuch + 1)); continue
        return {"_fehler": code.strip()}
    return {"_fehler": "429"}

LIGEN = {("England", "Premier League"), ("England", "Championship"), ("England", "League One"), ("Germany", "Bundesliga"),
         ("Germany", "2. Bundesliga"), ("Spain", "La Liga"), ("Italy", "Serie A"), ("France", "Ligue 1"), ("Netherlands", "Eredivisie"),
         ("Portugal", "Liga Portugal"), ("Turkey", "Super Lig"), ("Scotland", "Premiership")}
if os.path.exists(P + "ligen.json"):
    ligen = json.load(open(P + "ligen.json"))
else:
    ligen = []
    for seite in range(1, 11):
        d = get("competitions", page=seite)
        if not d or "data" not in d: break
        ligen += [c for c in d["data"] if (c.get("country"), c.get("name")) in LIGEN]
    json.dump(ligen, open(P + "ligen.json", "w"))
start = int(datetime.datetime(2023, 7, 1, tzinfo=datetime.timezone.utc).timestamp()); ende = int(time.time()) - 6 * 3600
fx_datei = P + "fixtures.json"
if os.path.exists(fx_datei):
    fixtures = json.load(open(fx_datei))
else:
    fixtures = []
    for c in ligen:
        a = start
        while a < ende:                       # in Halbjahres-Fenstern, je Fenster alle Seiten
            b = min(a + 183 * 86400, ende); page = 1
            while True:
                d = get("fixtures/between", **{"from": a, "to": b, "competitions": c["id"], "page": page})
                if not d or "data" not in d: print("Fehler", c["name"], a, page, d, flush=True); break
                for x in d["data"]:
                    if x.get("status") == "FT" and x.get("home_goals") is not None:
                        fixtures.append(dict(id=x["id"], liga=f"{c['country']} {c['name']}", unix=x.get("unix"), datum=x.get("date"),
                                             h=x.get("home_name"), a=x.get("away_name"), hg=x["home_goals"], ag=x["away_goals"], odds=x.get("has_odds")))
                if page >= d["info"].get("total_pages", 1): break
                page += 1
            a = b
        print(c["country"], c["name"], "→", sum(1 for f in fixtures if f["liga"] == f"{c['country']} {c['name']}"), flush=True)
    seen = set(); fixtures = [f for f in fixtures if not (f["id"] in seen or seen.add(f["id"]))]
    json.dump(fixtures, open(fx_datei, "w"))
print("Spiele:", len(fixtures), flush=True)
aus = P + "quoten.jsonl"
fertig = set()
if os.path.exists(aus):
    for z in open(aus):
        try: fertig.add(json.loads(z)["id"])
        except Exception: pass
offen = [f for f in fixtures if f["id"] not in fertig]
print("offen:", len(offen), flush=True)
MK = {"ft_result", "btts", "total_goals"}
def hole(f):
    d = get(f"odds/history/{f['id']}")
    if not d or "data" not in d: return f["id"], None
    q = [(r["market_key"], r["outcome"], r["bookmaker_name"], r.get("opening"), r.get("closing")) for r in d["data"]
         if r.get("market_key") in MK and (r["market_key"] != "total_goals" or r.get("outcome") in ("over_25", "under_25"))]
    return f["id"], q
n = 0; t0 = time.time()
with open(aus, "a") as out, cf.ThreadPoolExecutor(max_workers=3) as ex:
    for fid, q in ex.map(hole, offen):
        n += 1
        if q is not None:
            out.write(json.dumps({"id": fid, "q": q}) + "\n")
        if n % 500 == 0:
            out.flush(); print(f"{n}/{len(offen)} · {time.time()-t0:.0f}s", flush=True)
print("FERTIG", n, f"{time.time()-t0:.0f}s", flush=True)
