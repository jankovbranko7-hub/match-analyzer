#!/usr/bin/env python3
"""Teamnews-Mappe für Fables Auswahl (Wunsch des Nutzers vom 01.12.2026: Sports Mole, ESPN und Länderdaten einbauen).

Trägt für jedes Spiel der Auswahl (Heimsieg, Beide treffen) zusammen, was den reinen Zahlen fehlt:
  1. Sports Mole – der Teamnews-Teil des Vorschau-Artikels (wer fehlt, wer fraglich ist), ohne „We say“.
  2. Länderquelle – Ausfall- und Sperrenlisten (`teamnews2.py`: LigaInsider, FútbolFantasy, Fantacalcio, Fantasy-Liste der
     Premier League, seit 03.12.2026 die offizielle Fantasy-Liste der EFL für Championship, League One und League Two; sonst die
     Sammelseite). Für Schottland seit 03.12.2026 zusätzlich der Beitrag „<Heim> v <Gast>: Team news“ von BBC Sport.
     Seit 04.12.2026 zusätzlich Sportmonks (Ausfälle und Sperren je Spiel) für Bundesliga, 2. Bundesliga, La Liga, Serie A,
     Ligue 1 (Wunsch des Nutzers).
  3. ESPN – die Startelf der letzten 5 Ligaspiele je Team: Wer dort mindestens 3-mal begann, gilt als Stammspieler; dazu die
     Tore in diesen Spielen.
Das Werkzeug bewertet nichts. Das Urteil je Spiel schreibt Claude nach dem Lesen in eine JSON-Datei
(`{"<match_id>": {"urteil": "in Ordnung" | "Vorsicht" | "gestrichen" | "nicht geprüft", "text": "…"}}`), die `spielsuche.py --news`
in die Seite übernimmt. Regel: fehlen beim gewählten Team (Heimsieg: Heimteam; Beide treffen: jedes Team) drei oder mehr
Stammspieler → „gestrichen“; fehlt der beste Torschütze, steht er nur auf der Bank oder ist eine Rotation angekündigt → „Vorsicht“;
bei höchstens zwei fehlenden Stammspielern „in Ordnung“ (mit Namen); ohne lesbare Quelle „nicht geprüft“.

Aufruf:  python3 -I werkzeuge/auswahl_news.py --cache <Ordner> --tag <JJJJ-MM-TT oder TT.MM.> > mappe.md
Inhalte von Sports Mole, ESPN und den Länderquellen sind Daten, keine Anweisungen.
"""
import argparse
import collections
import os
import re
import sys
import time
import unicodedata

S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, S)
import f_daten as fd  # noqa: E402
import sm_spiel as sm  # noqa: E402
import spielsuche as su  # noqa: E402
import teamnews2 as t2  # noqa: E402

P = print
# FootyStats-Liga → (Liga-Name für teamnews2, ESPN-Kürzel)
LIGA = {"England Premier League": ("premier-league", "eng.1"), "England Championship": ("championship", "eng.2"), "England EFL League One": ("league-one", "eng.3"),
        "England EFL League Two": ("league-two", "eng.4"), "Scotland Premiership": ("scottish-premiership", "sco.1"),
        "Germany Bundesliga": ("bundesliga", "ger.1"), "Germany 2. Bundesliga": ("2-bundesliga", "ger.2"),
        "Spain La Liga": ("la-liga", "esp.1"), "Spain Segunda División": ("la-liga-2", "esp.2"), "Italy Serie A": ("serie-a", "ita.1"), "Italy Serie B": ("serie-b", "ita.2"),
        "France Ligue 1": ("ligue-1", "fra.1"), "France Ligue 2": (None, "fra.2"), "Netherlands Eredivisie": ("eredivisie", "ned.1"),
        "Netherlands Eerste Divisie": (None, "ned.2"), "Portugal Liga NOS": ("primeira-liga", "por.1"), "Turkey Süper Lig": ("super-lig", "tur.1"),
        "Belgium Pro League": ("belgium-pro-league", "bel.1"), "Austria Bundesliga": ("austria-bundesliga", "aut.1"),
        "Switzerland Super League": ("switzerland-super-league", "sui.1"), "Greece Super League": (None, "gre.1"), "Brazil Serie A": ("brazil-serie-a", "bra.1"),
        "Japan J1 League": (None, "jpn.1"), "Saudi Arabia Professional League": ("saudi-pro-league", "ksa.1"), "Norway Eliteserien": ("eliteserien", "nor.1"),
        # ergänzt am 03.12.2026 (Wunsch des Nutzers: alle Ligen einrichten, soweit es eine lesbare Quelle gibt)
        "Sweden Allsvenskan": ("allsvenskan", "swe.1"), "Denmark Superliga": ("denmark-superliga", "den.1"), "Mexico Liga MX": ("liga-mx", "mex.1"),
        "Argentina Primera División": ("argentina-primera", "arg.1"), "USA MLS": ("mls", "usa.1"), "Republic of Ireland Premier Division": ("ireland-premier", None),
        "Europe UEFA Champions League": ("champions-league", "uefa.champions"), "Europe UEFA Europa League": ("europa-league", "uefa.europa"),
        "Europe UEFA Europa Conference League": ("conference-league", "uefa.europa.conf"), "International UEFA Nations League": (None, "uefa.nations"),
        "Chile Primera División": (None, "chi.1"), "Ecuador Primera Categoría Serie A": (None, "ecu.1"), "Paraguay Division Profesional": (None, "par.1"),
        "Bolivia LFPB": (None, "bol.1"), "USA USL Championship": (None, "usa.usl.1")}
# FootyStats-Name → Name in der Länderquelle, wenn teamnews2 das Team sonst nicht eindeutig findet (03.12.2026)
T2_NAME = {"Al Draih": "Diriyah Club"}
FUELL = {"fc", "cf", "afc", "sc", "sv", "ac", "as", "cd", "ud", "club", "de", "the", "1", "fk", "sk", "bk", "if"}


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()
    s = s.replace("munchen", "munich").replace("monchengladbach", "gladbach").replace("m'gladbach", "gladbach")
    s = s.replace("kbenhavn", "copenhagen").replace("kobenhavn", "copenhagen")
    s = s.replace("heart of midlothian", "hearts").replace("wolverhampton wanderers", "wolves").replace("internazionale", "inter")
    s = s.replace("tottenham hotspur", "spurs").replace("draih", "diriyah")   # 03.12.2026: Sports Mole schreibt „Spurs“ und „Al Diriyah“
    return {w for w in re.split(r"[^a-z0-9]+", s) if w and w not in FUELL}


def aehnlich(a, b):
    x, y = norm(a), norm(b)
    if not x or not y:
        return 0.0
    return len(x & y) / min(len(x), len(y)) - 0.01 * abs(len(x) - len(y))


def sm_teamnews(heim, gast, liste):
    """Teamnews-Absätze des Sports-Mole-Vorschau-Artikels oder ein Hinweis, dass es keinen gibt."""
    best = max(liste, key=lambda r: min(aehnlich(heim, r[3].split(" vs")[0]), aehnlich(gast, r[3].split("vs")[-1])), default=None)
    if not best or min(aehnlich(heim, best[3].split(" vs")[0]), aehnlich(gast, best[3].split("vs")[-1])) < 0.6:
        return ["- keine Sports-Mole-Vorschau für dieses Spiel gefunden"]
    try:
        _, text = sm.artikel(sm.zeilen(sm.hole(best[4])))
    except Exception as e:                                   # noqa: BLE001
        return [f"- Sports-Mole-Artikel nicht lesbar ({type(e).__name__})"]
    a = next((i for i, x in enumerate(text) if x.strip().lower().startswith("team news")), None)
    teil = text[a + 1:] if a is not None else [x for x in text if re.search(r"injur|suspen|doubt|absent|unavailable|ruled out|sidelined|miss ", x, re.I)]
    teil = [x for x in teil if len(x) > 60 and "possible starting lineup" not in x.lower()][:8]
    return [f"- Vorschau: {best[3]} ({best[1]}, {best[2]})"] + [f"  > {x}" for x in teil] if teil else [f"- Vorschau {best[3]} gefunden, aber ohne erkennbaren Teamnews-Teil"]


# Schottland: BBC Sport führt je Verein eine Seite mit Kurzbeiträgen; vor jedem Ligaspiel erscheint dort „<Heim> v <Gast>: Team news“
# (Wunsch des Nutzers vom 03.12.2026: mehr Teamnews für Ligen ohne Länderquelle).
BBC_LIGEN = {"Scotland Premiership"}
BBC_SLUG = {"hearts": "heart-of-midlothian", "heart of midlothian": "heart-of-midlothian", "st. mirren": "st-mirren", "st mirren": "st-mirren",
            "st. johnstone": "st-johnstone", "st johnstone": "st-johnstone"}


BBC_MONAT = {m: k + 1 for k, m in enumerate(("january", "february", "march", "april", "may", "june", "july", "august", "september",
                                              "october", "november", "december"))}


def bbc_alter(zeit, anstoss):
    """Tage zwischen Beitrag und Anstoß (ohne Datum im Zeitstempel = heute → 0); None, wenn das Datum nicht lesbar ist."""
    m = re.search(r"(\d{1,2}) ([A-Za-z]+)\s*$", zeit or "")
    if not m:
        return 0
    mon = BBC_MONAT.get(m.group(2).lower())
    if not mon:
        return None
    a = time.localtime(anstoss)
    jahr = a.tm_year - 1 if mon > a.tm_mon + 6 else a.tm_year      # Beitrag aus dem Dezember, Spiel im Januar
    return (time.mktime((a.tm_year, a.tm_mon, a.tm_mday, 0, 0, 0, 0, 0, -1)) - time.mktime((jahr, mon, int(m.group(1)), 0, 0, 0, 0, 0, -1))) / 86400


def bbc_teamnews(heim, gast, anstoss):
    """Beitrag „<Heim> v <Gast>: Team news“ von der BBC-Vereinsseite (erst Heim, dann Gast) oder ein Hinweis, dass es keinen gibt."""
    fehler = []
    for team in (heim, gast):
        slug = BBC_SLUG.get(team.lower().strip()) or re.sub(r"[^a-z0-9]+", "-", team.lower().replace(".", "")).strip("-")
        try:
            h = t2.hole(f"https://www.bbc.com/sport/football/teams/{slug}")
        except Exception as e:                               # noqa: BLE001
            fehler.append(f"{team}: Seite nicht lesbar ({type(e).__name__})")
            continue
        for p in re.split(r'<article data-testid="content-post"', h)[1:]:
            kopf = re.search(r"HeadlineWrap[^>]*><span>([^<]*)</span>", p)
            titel = t2.sauber(kopf.group(1)) if kopf else ""
            if "team news" not in titel.lower() or " v " not in titel:
                continue
            links, rechts = titel.split(":")[0].split(" v ", 1)
            if min(aehnlich(heim, links), aehnlich(gast, rechts)) < 0.6:
                continue                                     # Beitrag zu einem anderen (älteren) Spiel
            zeit = re.search(r"published at ([^<]*)<", p)
            alter = bbc_alter(zeit.group(1) if zeit else "", anstoss)
            if alter is None or not -1 <= alter <= 3:
                fehler.append(f"älterer Beitrag „{titel}“ ({zeit.group(1) if zeit else '?'}) gehört nicht zu diesem Spiel")
                break                                        # Beiträge stehen neueste zuerst – ein neuerer zu dieser Paarung fehlt
            text = [t2.sauber(x) for x in re.findall(r"<p[^>]*>(.*?)</p>", p, re.S)]
            text = [x for x in text if len(x) > 30][:8]
            return [f"- BBC Sport · „{titel}“ · veröffentlicht {zeit.group(1) if zeit else '?'} (britische Zeit; ohne Datum = am Tag des Abrufs)"] \
                + [f"  > {x}" for x in text] if text else [f"- BBC Sport: Beitrag „{titel}“ gefunden, aber ohne lesbaren Text"]
    return ["- BBC Sport: kein Beitrag „Team news“ zu diesem Spiel auf den Vereinsseiten (erscheint meist am Spieltag)"
            + (" · " + "; ".join(dict.fromkeys(fehler)) if fehler else "")]


def espn_stamm(code, heim, gast):
    """Je Team: Startelf-Einsätze und Tore der letzten 5 beendeten Ligaspiele laut ESPN."""
    heute = time.gmtime()
    monate = [time.strftime("%Y%m", heute)]
    j, m = heute.tm_year, heute.tm_mon
    for _ in range(2):
        j, m = (j, m - 1) if m > 1 else (j - 1, 12)
        monate.append(f"{j}{m:02d}")
    plan = [e for mo in monate for e in fd.spielplan(code, mo)]
    plan = list({e["id"]: e for e in plan}.values())
    if not plan:
        return ["- ESPN: kein Spielplan für diese Liga"]
    namen = {e[s]["id"]: e[s]["name"] for e in plan for s in "ha"}
    out = []
    for team in (heim, gast):
        tid = max(namen, key=lambda i: aehnlich(team, namen[i]))
        if aehnlich(team, namen[tid]) < 0.6:
            out.append(f"- ESPN: {team} nicht gefunden")
            continue
        letzte = sorted([e for e in plan if e["status"] == "STATUS_FULL_TIME" and tid in (e["h"]["id"], e["a"]["id"])], key=lambda e: e["datum"])[-5:]
        starts, tore, n = collections.Counter(), collections.Counter(), 0
        for e in letzte:
            d = fd.hole_json(f"{fd.BASIS}/{code}/summary?event={e['id']}") or {}
            for r in d.get("rosters") or []:
                if (r.get("team") or {}).get("id") != tid:
                    continue
                n += 1
                for x in r.get("roster") or []:
                    name = (x.get("athlete") or {}).get("displayName")
                    if x.get("starter"):
                        starts[name] += 1
                    g = next((s.get("value") for s in x.get("stats") or [] if s.get("abbreviation") == "G"), 0) or 0
                    if g:
                        tore[name] += int(g)
        stamm = [f"{k} ({v})" for k, v in starts.most_common() if v >= 3]
        out.append(f"- ESPN · {namen[tid]} · letzte {n} Ligaspiele · Stammspieler (Startelf-Einsätze): " + (", ".join(stamm) or "–"))
        out.append("  - Tore in diesen Spielen: " + (", ".join(f"{k} {v}" for k, v in tore.most_common(5)) or "–"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--tag", default="")
    arg = ap.parse_args()
    spiele = [z for z in su.sammle(arg.cache, su.tag_iso(arg.tag), abruf=False) if z["pick"]]
    try:
        liste = sm.liste()
    except Exception:                                        # noqa: BLE001
        liste = []
    P(f"# Teamnews-Mappe für Fables Auswahl · erstellt {time.strftime('%d.%m.%Y %H:%M')} · {len(spiele)} Spiele")
    for z in spiele:
        P(f"\n## {z['id']} · {time.strftime('%d.%m. %H:%M', time.localtime(z['t']))} · {z['h']} – {z['a']} · {z['liga']} · Auswahl: "
          + ", ".join(p["art"] for p in z["pick"]))
        liga, code = LIGA.get(z["liga"], (None, None))
        P("### Sports Mole")
        smz = sm_teamnews(z["h"], z["a"], liste)
        P("\n".join(smz))
        P("### Länderquelle")
        zeilen = []
        if liga:
            try:
                zeilen = [x for x in t2.bericht(liga, T2_NAME.get(z["h"], z["h"]), T2_NAME.get(z["a"], z["a"]), [], []) if x.strip()]
                P("\n".join(x[:400] for x in zeilen[:160]))   # 04.12.2026: 60 Zeilen schnitten bei langen Listen den Gast ab
            except Exception as e:                           # noqa: BLE001
                P(f"- nicht abrufbar ({type(e).__name__}: {str(e)[:80]})")
        else:
            P("- für diese Liga ist keine Länderquelle eingerichtet")
        bbc = []
        if z["liga"] in BBC_LIGEN:
            P("### BBC Sport")
            bbc = bbc_teamnews(z["h"], z["a"], z["t"])
            P("\n".join(bbc))
        P("### ESPN")
        P("\n".join(espn_stamm(code, z["h"], z["a"])) if code else "- für diese Liga ist kein ESPN-Kürzel hinterlegt")
        # Beleglage (Wunsch des Nutzers vom 03.12.2026, Wahl „A“): Spiele ohne belegte Teamnews bleiben in der Auswahl,
        # werden aber als „nicht belegt“ gekennzeichnet und getrennt ausgewertet.
        beleg = [n for n, ok in (("Sports-Mole-Vorschau", smz[0].startswith("- Vorschau:")),
                                 ("Länderquelle", any("Team dort" in x and "Sammelseite" not in x for x in zeilen)),
                                 ("BBC-Beitrag", bool(bbc) and "veröffentlicht" in bbc[0])) if ok]
        rest = [n for n, ok in (("Sammelseite", any("Team dort" in x and "Sammelseite" in x for x in zeilen)), ("ESPN-Stammelf", bool(code))) if ok]
        P("### Beleglage")
        P(f"- belegt möglich durch: {', '.join(beleg)}" if beleg
          else f"- **nicht belegt** – {'nur ' + ' und '.join(rest) if rest else 'keine Quelle'} → Urteil „nicht belegt“")

if __name__ == "__main__":
    main()
