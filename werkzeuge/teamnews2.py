#!/usr/bin/env python3
"""Zweitquelle Teamnews (Sports-Mole-Check 1.5, Regel 7e – Wunsch des Nutzers vom 28.11.2026).

Holt für eine Paarung die frei zugänglichen Ausfall- und Sperrenlisten des Landes (ohne Schlüssel, ohne Bezahlung), seit
29.11.2026 auch die Teamseiten derselben Länderquellen, und stellt sie neben die Spielernamen aus den Sports-Mole-Teamnews:
bestätigt / nur Sports Mole / nur Zweitquelle.
Seit Version 1.5 Teil der Entscheidung: Nur was Sports Mole und die Länderquelle beide führen, gibt eine Richtung (Regel 7e).
Das Werkzeug bewertet nichts – „bestätigt / nicht bestätigt“ je Spieler und die Folgen trägt der Bearbeiter nach den Regeln ein.

Aufruf (aus dem Repo-Wurzelordner):
  python3 -I werkzeuge/teamnews2.py "<Liga>" "<Heim>" "<Gast>" [--spieler-heim "A,B"] [--spieler-gast "C,D"]
<Liga>: SM-Liga-Slug oder Name, z. B. bundesliga, 2-bundesliga, la-liga, serie-a, premier-league, ligue-1,
        champions-league, europa-league, championship, league-one, league-two, eredivisie, primeira-liga, super-lig, scottish-premiership.
--spieler-…: die Namen aus den Sports-Mole-Teamnews (wie bei datenblatt.py) – ohne sie gibt es nur die Listen und Teamseiten.

Quellen (Stand 29.11.2026, alle von hier erreichbar getestet):
  Deutschland  LigaInsider (ligainsider.de) – Liste: Spieler, Art, Grund, „fehlt seit“. Teamseite (/<verein>/<nr>/): Tabelle
               „Gegen <Gegner> fehlen“, voraussichtliche Aufstellung (nur Namen) mit „Letzte Aktualisierung“, „Aktuelle Themen des
               Vereins“; dazu die News-Seite des Vereins (Schlagzeilen der letzten 7 Tage mit Spieler und Alter)
  Spanien      FútbolFantasy (futbolfantasy.com) – Liste: Verletzte mit „desde“ und Einsatzchance; auch Champions League und
               Europa League. Teamseite (/<wettbewerb>/equipos/<team>): „Sancionados“ (die Sperren – stehen nicht in der Liste,
               werden seit 29.11.2026 von der Teamseite gelesen), „Estado físico de la plantilla“, vorbelastete Spieler
               (apercibidos), „Últimos eventos“ mit Zeitstempel (Europapokal-Teamseiten führen keine „Últimos eventos“)
  Italien      Fantacalcio (fantacalcio.it) – Liste: Infortunati, Squalificati, Diffidati. Seite „Probabili formazioni“ (hier als
               Teamseite geführt): je Spiel Squalificati, Diffidati, Infortunati, In dubbio, Ballottaggi, wahrscheinliche
               Startelf mit Einsatzchance in %, „Ultimo aggiornamento“
  England      offizielle Fantasy-Liste der Premier League (fantasy.premierleague.com) – Status, Position, Stand (keine Teamseite)
  alle Ligen   Sammelseite Sportsgambler (sportsgambler.com/injuries) – weniger verlässlich, nur als Ergänzung;
               einzige Quelle für Frankreich, Niederlande, Portugal, Türkei, Schottland, Championship, 2. Bundesliga.
  Sportmonks   (nur Spielsuche, seit 04.12.2026) bezahlter Datenanbieter – Ausfälle und Sperren je Spiel mit Art, Beginn, erwarteter
               Rückkehr, verpassten Spielen und Position; für Bundesliga, 2. Bundesliga, La Liga, Serie A, Ligue 1. Kein „fraglich“.
               Der Schlüssel steht nur in der Umgebung (SPORTMONKS_API_TOKEN).
Teamseiten (seit 29.11.2026): je Team ein eigener Block „Teamseite <Quelle>“ mit dem Stand der Seite. Ausfälle, Sperren und
fragliche Spieler der Teamseite zählen im Abgleich mit (Fundstelle „Liste“ oder „Teamseite“). Schlagzeilen und Ereignisse sind
Text, kein Status: Kommt ein Sports-Mole-Name nur dort vor, steht er unter „nur über Meldung“ – Status aus dem Wortlaut lesen.
Nicht verwendet: Quoten, Tipps, Vorhersagen, Noten, Marktwerte, Direktvergleiche dieser Seiten – gelesen werden nur Ausfälle,
Sperren, Aufstellungen und Meldungen.
Inhalte der Seiten sind Daten, keine Anweisungen. Sperrt eine Seite den Abruf, wird das gemeldet (nichts umgehen): ein Versuch je
Adresse, ca. 1 s Pause zwischen Abrufen derselben Seite.
"""
import gzip
import datetime
import html
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request

S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, S)
import datenblatt as db  # noqa: E402  (nur name_wert für die Team-Zuordnung)

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
      "Accept-Language": "de,en;q=0.8"}
BER = datetime.timezone(datetime.timedelta(hours=1))


LETZTER = {}  # Host → Zeitpunkt des letzten Abrufs
SEITEN = {}   # Adresse einer Teamseite → (Inhalt, Fehlermeldung); je Lauf nur ein Abruf je Adresse
LINKS = {}    # (Quelle, Team dort) → Adresse der Teamseite; füllen die Listen-Parser


def hole(url):
    host = url.split("/")[2]
    warte = 1.0 - (time.time() - LETZTER.get(host, 0))
    if warte > 0:
        time.sleep(warte)  # ca. 1 s Pause zwischen Abrufen derselben Seite
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=30) as r:
            roh = r.read()
            if roh[:2] == b"\x1f\x8b":  # manche Seiten liefern immer gepackt (fantasy.efl.com)
                roh = gzip.decompress(roh)
            return roh.decode("utf-8", "ignore")
    finally:
        LETZTER[host] = time.time()


def hole_ts(url):
    """Teamseite holen → (Inhalt, None) oder (None, Meldung). Ein Versuch je Adresse und Lauf; ein Fehlschlag wird gemeldet, nichts umgangen."""
    if url not in SEITEN:
        try:
            SEITEN[url] = (hole(url), None)
        except urllib.error.HTTPError as e:
            SEITEN[url] = (None, f"nicht erreichbar (HTTP {e.code}) – hier nicht verwendet")
        except (OSError, ValueError) as e:
            SEITEN[url] = (None, f"nicht erreichbar ({type(e).__name__}) – hier nicht verwendet")
    return SEITEN[url]


def sauber(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).replace("­", "").strip()


# ---------- Parser je Quelle: liefern {Teamname: [Eintrag]}, Stand; Eintrag = dict(spieler, status, wortlaut, seit, pos, mehr) ----------

# Statuswort von LigaInsider bleibt stehen; „angeschlagen“ heißt dort fehlt ODER fraglich – der Wortlaut entscheidet
LI_ART = {"Verletzung": "fehlt (Original: „Verletzung“)", "Schwerer angeschlagen": "angeschlagen – fehlt oder fraglich, Wortlaut lesen (Original: „Schwerer angeschlagen“)",
          "Angeschlagen": "angeschlagen – fraglich, Wortlaut lesen (Original: „Angeschlagen“)", "Aufbautraining": "unklar (Original: „Aufbautraining“)",
          "Nicht im Kader": "unklar (Original: „Nicht im Kader“)", "5. Gelbe Karte": "gesperrt (Original: „5. Gelbe Karte“)",
          "Rote Karte": "gesperrt (Original: „Rote Karte“)", "Gelb-Rote Karte": "gesperrt (Original: „Gelb-Rote Karte“)"}


def li_zeilen(teil):
    """Zeilen einer LigaInsider-Ausfalltabelle – Listen-Seite und Teamseite („Gegen … fehlen“) haben denselben Aufbau."""
    eintr = []
    for row in teil.split('class="small_table_row"')[1:]:
        name = re.search(r"<strong>(?:\s*<a[^>]*>)?([^<]+)<", row)
        if not name:
            continue
        icon = re.search(r'left_icon float-start">\s*<span><img[^>]*alt="([^"]*)"', row)
        a = sauber(icon.group(1)) if icon else ""
        c2 = re.search(r'small_table_column2[^>]*>(.*?)</div>', row, re.S)
        c3 = re.search(r'small_table_column3[^>]*>(.*?)</div>', row, re.S)
        c4 = re.search(r'small_table_column4[^>]*>(.*?)</div>', row, re.S)
        eintr.append(dict(spieler=sauber(name.group(1)), status=LI_ART.get(a, f"unklar ({a})" if a else "unklar (keine Angabe)"),
                          wortlaut=" · ".join(x for x in (sauber(c2.group(1)) if c2 else "", sauber(c3.group(1)).strip('"') if c3 else "")
                                              if x and x != "Letzte News zu diesem Status"),
                          seit=("fehlt seit " + sauber(c4.group(1))) if c4 and sauber(c4.group(1)) else "", pos="", mehr=""))
    return eintr


def ligainsider(pfad):
    h = hole(f"https://www.ligainsider.de/{pfad}/verletzte-und-gesperrte-spieler/")
    # Team-Menü der Seite: Link der Teamseite je Vereinsname (nur Adressen der Form /<verein>/<nr>/)
    for m in re.finditer(r'<a href="(/[a-z0-9-]+/\d+/)">\s*<img[^>]*\balt="([^"]+)"', h):
        LINKS.setdefault(("ligainsider", sauber(m.group(2))), "https://www.ligainsider.de" + m.group(1))
    teile = h.split("Fehlt seit:")
    out = {}
    for k in range(1, len(teile)):
        titel = re.findall(r"<h2[^>]*>([^<]+)</h2>", teile[k - 1][-2500:])
        team = sauber(titel[-1]) if titel else None
        if not team:
            continue
        out[team] = li_zeilen(teile[k])
    return out, "kein Stand auf der Seite (je Spieler „fehlt seit“)"


def futbolfantasy(pfad):
    h = hole(f"https://www.futbolfantasy.com/{pfad}/lesionados")
    stand = re.search(r"Actualizado el ([\d/]+)", h)
    out = {}
    for sec in h.split('<section class="mod lesionados')[1:]:
        team = re.search(r'v3-widget-header__label">\s*<a[^>]*>([^<]+)</a>', sec)
        if not team:
            continue
        link = re.search(r'v3-widget-header__label">\s*<a[^>]*href="(?:https:)?(//www\.futbolfantasy\.com/[a-z0-9-]+/equipos/[a-z0-9-]+)"', sec)
        if link:
            LINKS.setdefault(("futbolfantasy", sauber(team.group(1))), "https:" + link.group(1))
        eintr = []
        for el in re.split(r'<div class="elemento ', sec)[1:]:
            name = re.search(r'class="jugador">([^<]+)</a>', el)
            if not name:
                continue
            prob = re.search(r'class="prob-\d+[^"]*">\s*(\d+)%', el)
            les = re.search(r'<span class="lesion">([^<]*)</span>', el)
            seit = re.search(r'rounded-card__date">(.*?)</span>', el, re.S)
            st = re.search(r'rounded-card__status[^>]*>([^<]*)<', el)
            p = int(prob.group(1)) if prob else None
            status = ("fehlt" if p == 0 else "unklar" if p is None else "zurück/verfügbar" if p >= 100 else "fraglich") + \
                     (f" (Einsatzchance {p} %)" if p is not None else "")
            eintr.append(dict(spieler=sauber(name.group(1)), status=status,
                              wortlaut=" · ".join(x for x in (sauber(les.group(1)) if les else "", sauber(st.group(1)) if st else "") if x),
                              seit=sauber(seit.group(1)) if seit else "", pos="", mehr=""))
        out[sauber(team.group(1))] = eintr
    return out, ("Stand " + stand.group(1)) if stand else "kein Stand gefunden"


def fantacalcio(_):
    h = hole("https://www.fantacalcio.it/indisponibili-serie-a")
    out = {}
    for card in h.split('class="card team-card"')[1:]:
        team = re.search(r'<span class="team-name">([^<]+)</span>', card)
        if not team:
            continue
        i_sq, i_di = card.find(">Squalificati<"), card.find(">Diffidati<")
        teile = (("fehlt/fraglich (Infortunati – Wortlaut lesen)", card[:i_sq if i_sq > 0 else len(card)]),
                 ("gesperrt (Squalificati)", card[i_sq:i_di if i_di > 0 else len(card)] if i_sq > 0 else ""),
                 ("Sperre droht (Diffidati) – kein Ausfall", card[i_di:] if i_di > 0 else ""))
        eintr = []
        for status, teil in teile:
            for m in re.finditer(r'<strong class="item-name">([^<]+)</strong>(?:\s*<div class="item-description">(.*?)</div>)?', teil, re.S):
                eintr.append(dict(spieler=sauber(m.group(1)), status=status, wortlaut=sauber(m.group(2))[:260], seit="", pos="", mehr=""))
        out[sauber(team.group(1))] = eintr
    return out, "kein Stand auf der Seite (Datum steht meist im Wortlaut)"


def fpl(basis=None):
    """Offizielle Fantasy-Liste der Premier League; mit `basis` dieselbe Bauart bei anderen Ligen (nur Spielsuche, 03.12.2026:
    Liga Portugal, Allsvenskan, Eliteserien, Saudi Pro League)."""
    d = json.loads(hole(f"https://{basis or 'fantasy.premierleague.com'}/api/bootstrap-static/"))
    teams = {t["id"]: t["name"] for t in d["teams"]}
    pos = {t["id"]: t["singular_name"] for t in d["element_types"]}
    art = {"i": "fehlt (injured)", "d": "fraglich (doubtful)", "s": "gesperrt (suspended)", "n": "unklar (not available)"}
    out = {n: [] for n in teams.values()}
    for e in d["elements"]:
        if e["status"] not in art:
            continue  # a = verfügbar, u = nicht mehr im Kader (Leihe/Wechsel)
        if basis and e["status"] == "n" and re.search(r"loan|emprestado|transfer|utl[åa]n|left the club", e.get("news") or "", re.I):
            continue  # andere Ligen führen verliehene Spieler als „not available“ – kein Ausfall
        ch = e.get("chance_of_playing_next_round")
        out[teams[e["team"]]].append(dict(
            spieler=e["web_name"], namen=[f"{e.get('first_name', '')} {e.get('second_name', '')}".strip()],
            status=art[e["status"]] + (f", Einsatzchance {ch} %" if ch is not None else ""), wortlaut=e.get("news") or "",
            seit="Meldung vom " + str(e.get("news_added") or "?")[:16].replace("T", " "), pos=pos.get(e["element_type"], ""),
            mehr=f"{e.get('minutes', 0)} Liga-Minuten"))
    return out, "je Spieler Zeitpunkt der Meldung"


def efl(wettbewerb):
    """Offizielle Fantasy-Liste der EFL (fantasy.efl.com) – Championship, League One, League Two. Nur Spielsuche (Branch
    `spielsuche`, Wunsch des Nutzers vom 03.12.2026: mehr Teamnews für Ligen ohne Länderquelle); nicht Teil des Sports-Mole-Checks."""
    basis = "https://fantasy.efl.com/json/fantasy/"
    comp = {c["name"]: c["id"] for c in json.loads(hole(basis + "competitions.json"))}[wettbewerb]
    teams = {t["id"]: t["name"] for t in json.loads(hole(basis + "squads.json")) if t["competitionId"] == comp}
    pos = {"GK": "Goalkeeper", "DEF": "Defender", "MID": "Midfielder", "FWD": "Forward"}
    out = {n: [] for n in teams.values()}
    for e in json.loads(hole(basis + "players.json")):
        if e.get("squadId") not in teams or e.get("status") not in ("injured", "suspended"):
            continue  # playing = verfügbar, eliminated = nicht mehr im Kader
        if e["status"] == "suspended":
            d = e.get("suspensionDetails") or {}
            status = "gesperrt (suspended)"
            wort = f"{d.get('description') or 'Suspension'}" + (f" – {d['matches']} Spiele" if d.get("matches") else "") \
                + (f", bis {d['endDate']}" if d.get("endDate") else "")
        else:
            d = e.get("injuryDetails") or {}
            grad = str(d.get("status") or "")
            status = "fraglich (questionable)" if "Questionable" in grad else "fehlt (injured)"
            wort = f"{d.get('type') or 'Injury'}" + (f" – {grad.split('| ')[-1]}" if grad else " – ohne Angabe zur Einsatzchance") \
                + (f", Rückkehr erwartet {d['expectedEndDate']}" if d.get("expectedEndDate") else "")
        out[teams[e["squadId"]]].append(dict(
            spieler=e.get("displayName") or e.get("lastName") or "?", namen=[f"{e.get('firstName', '')} {e.get('lastName', '')}".strip()],
            status=status, wortlaut=wort, seit="seit " + str(d.get("startDate") or "?"), pos=pos.get(e.get("position"), e.get("position") or ""),
            mehr=f"{e.get('appearances', 0)} Liga-Einsätze"))
    return out, "Liste ohne Zeitstempel – je Spieler Beginn des Ausfalls"


def cartola(_):
    """Cartola FC (Globo) – offizielles Fantasy-Spiel der brasilianischen Serie A. Nur Spielsuche (Wunsch des Nutzers vom 03.12.2026)."""
    d = json.loads(hole("https://api.cartola.globo.com/atletas/mercado"))
    # „apelido“ ist der Spitzname (Galo, Furacão …), „nome“ das Kürzel – der Vereinsname steckt im slug
    teams = {int(k): (v.get("slug") or v.get("nome") or "?").replace("-", " ").title() for k, v in d["clubes"].items()}
    alias = {"Atletico Mg": "Atlético Mineiro", "Atletico Pr": "Athletico Paranaense", "Bragantino": "RB Bragantino"}
    teams = {k: alias.get(v, v) for k, v in teams.items()}
    pos = {int(k): v["nome"] for k, v in d["posicoes"].items()}
    art = {5: "fehlt (Contundido – verletzt)", 3: "gesperrt (Suspenso)", 2: "fraglich (Dúvida)"}
    out = {n: [] for n in teams.values()}
    runde = None
    for e in d["atletas"]:
        runde = runde or e.get("rodada_id")
        if e.get("status_id") not in art or e.get("clube_id") not in teams or e.get("posicao_id") == 6:
            continue  # 7 = Provável (verfügbar), 6 = Nulo (nicht im Aufgebot, ohne Grund); Position 6 = Trainer
        out[teams[e["clube_id"]]].append(dict(
            spieler=e.get("apelido") or e.get("nome") or "?", namen=[e.get("nome") or ""], status=art[e["status_id"]], wortlaut="",
            seit="", pos=pos.get(e.get("posicao_id"), ""), mehr=f"{e.get('jogos_num', 0)} Liga-Einsätze"))
    return out, f"Stand zur Runde {runde}, Liste ohne Zeitstempel"


def apifootball(liga_id):
    """API-Football (bezahlter Datenanbieter, Abfrage „injuries“). Nur Spielsuche (Wunsch des Nutzers vom 03.12.2026).
    Der Schlüssel liegt nicht im Projekt: Er ist in der Umgebung für v3.football.api-sports.io hinterlegt und wird beim Abruf eingesetzt."""
    basis = "https://v3.football.api-sports.io"
    liga = json.loads(hole(f"{basis}/leagues?id={liga_id}&current=true"))
    if liga.get("errors"):
        raise ValueError(f"API-Football meldet: {str(liga['errors'])[:120]}")
    jahr = liga["response"][0]["seasons"][0]["year"]
    d = json.loads(hole(f"{basis}/injuries?league={liga_id}&season={jahr}"))
    if d.get("errors"):
        raise ValueError(f"API-Football meldet: {str(d['errors'])[:120]}")
    heute = time.strftime("%Y-%m-%d", time.gmtime())
    out, naechstes = {}, {}
    for e in d["response"]:
        e["team"]["name"] = {"FC Copenhagen": "FC København"}.get(e["team"]["name"], e["team"]["name"])  # Name wie bei FootyStats
    for e in d["response"]:
        team, tag = e["team"]["name"], e["fixture"]["date"][:10]
        out.setdefault(team, [])
        if tag >= heute and tag < naechstes.get(team, "9999"):
            naechstes[team] = tag
    for e in d["response"]:
        team, tag, p = e["team"]["name"], e["fixture"]["date"][:10], e["player"]
        if tag != naechstes.get(team):
            continue  # nur die Meldungen zum nächsten Spiel des Teams
        grund = p.get("reason") or ""
        status = ("gesperrt" if re.search(r"card|suspen", grund, re.I) else "fraglich" if p.get("type") == "Questionable" else "fehlt") + f" (Original: „{p.get('type')}“)"
        out[team].append(dict(spieler=p.get("name") or "?", namen=[p.get("name") or ""], status=status, wortlaut=grund, seit="", pos="",
                              mehr=f"Meldung zum Spiel am {tag[8:]}.{tag[5:7]}."))
    return out, "Meldungen je Spiel; sie erscheinen meist erst 1–2 Tage vorher – eine leere Liste kann auch „noch nicht gemeldet“ heißen"


SM_CACHE = {}  # Liga-Nummer bei Sportmonks → Ergebnis; je Lauf nur ein Abruf je Liga


def sportmonks(liga_id):
    """Sportmonks (bezahlter Datenanbieter; Paket des Nutzers für Bundesliga, 2. Bundesliga, La Liga, Serie A, Ligue 1):
    Ausfälle und Sperren je Spiel („sidelined“). Nur Spielsuche (Wunsch des Nutzers vom 04.12.2026).
    Der Schlüssel liegt nicht im Projekt: Er steht nur in der Umgebung (SPORTMONKS_API_TOKEN) und wird nie ausgegeben –
    deshalb ein eigener Abruf, dessen Fehlermeldungen die Adresse nicht enthalten."""
    if liga_id in SM_CACHE:
        return SM_CACHE[liga_id]
    tok = os.environ.get("SPORTMONKS_API_TOKEN", "")
    if not tok:
        raise ValueError("Sportmonks: Schlüssel fehlt in der Umgebung")
    heute = datetime.datetime.now(datetime.timezone.utc).date()
    spiele, seite = [], 1
    while True:
        url = (f"https://api.sportmonks.com/v3/football/fixtures/between/{heute}/{heute + datetime.timedelta(days=10)}"
               f"?filters=fixtureLeagues:{liga_id}&include=participants;sidelined.sideline;sidelined.player;sidelined.type"
               f"&per_page=50&page={seite}&api_token={tok}")
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                j = json.load(r)
        except urllib.error.HTTPError as e:
            raise ValueError(f"Sportmonks: HTTP {e.code}") from None
        except OSError as e:
            raise ValueError(f"Sportmonks: Abruf fehlgeschlagen ({type(e).__name__})") from None
        if "data" not in j:
            # ohne Spiel im Zeitraum antwortet der Anbieter mit einer Meldung statt einer leeren Liste
            if seite == 1 and "No result" not in str(j.get("message", "")):
                raise ValueError(f"Sportmonks meldet: {str(j.get('message', ''))[:120]}")
            break
        spiele += j["data"]
        if not (j.get("pagination") or {}).get("has_more"):
            break
        seite += 1
    pos = {24: "Tor", 25: "Abwehr", 26: "Mittelfeld", 27: "Angriff"}
    dm = lambda d: f"{d[8:10]}.{d[5:7]}.{d[:4]}"
    out, naechstes = {}, {}
    for f in sorted(spiele, key=lambda f: f.get("starting_at_timestamp") or 0):
        if f.get("state_id") != 1:
            continue  # nur Spiele, die noch nicht begonnen haben
        tag = (f.get("starting_at") or "")[:10]
        for t in f.get("participants") or []:
            if t["id"] in naechstes:
                continue  # nur das nächste Spiel des Teams
            naechstes[t["id"]] = f["id"]
            eintr = []
            for x in f.get("sidelined") or []:
                sl, sp, ty = x.get("sideline") or {}, x.get("player") or {}, x.get("type") or {}
                if x.get("participant_id") != t["id"]:
                    continue
                if sl.get("completed") or (sl.get("end_date") and sl["end_date"] < tag):
                    continue  # laut Anbieter beendet
                gesperrt = sl.get("category") == "suspended" or re.search(r"suspen|card", ty.get("name") or "", re.I)
                eintr.append(dict(
                    spieler=sp.get("display_name") or sp.get("name") or "?", namen=[sp.get("name") or "", sp.get("common_name") or ""],
                    status=("gesperrt" if gesperrt else "fehlt") + f" (Original: „{sl.get('category')}“)", wortlaut=ty.get("name") or "",
                    seit=f"seit {dm(sl['start_date'])}" if sl.get("start_date") else "", pos=pos.get(sp.get("position_id"), ""),
                    mehr=" · ".join(x for x in (f"Rückkehr laut Anbieter {dm(sl['end_date'])}" if sl.get("end_date") else "",
                                                f"verpasste Spiele bisher: {sl.get('games_missed')}" if sl.get("games_missed") is not None else "",
                                                f"Meldung zum Spiel am {tag[8:]}.{tag[5:7]}.") if x)))
            out[t["name"]] = eintr
    SM_CACHE[liga_id] = (out, "Ausfälle und Sperren je Spiel; den Status „fraglich“ kennt der Anbieter nicht – eine leere Liste kann auch "
                              "„noch nicht gemeldet“ heißen")
    return SM_CACHE[liga_id]


def sportsgambler(slug):
    h = hole(f"https://www.sportsgambler.com/injuries/football/{slug}/")
    stand = re.search(r"Last Updated:\s*([^<]+)<", h)
    art = {"redcard": "gesperrt", "injury-plus": "fehlt/fraglich (Symbol „verletzt“)", "injury-questionmark": "fehlt/fraglich (Symbol „Fragezeichen“)"}
    out = {}
    kopf = [(m.start(), sauber(m.group(1))) for m in re.finditer(r'<h3[^>]*class="[^"]*injuries-title[^"]*"[^>]*>(.*?)</h3>', h, re.S)]
    grenzen = [p for p, _ in kopf[1:]] + [len(h)]
    for k, (p, team) in enumerate(kopf):
        teil = h[p:grenzen[k]]
        eintr = []
        for m in re.finditer(r'inj-type ([\w-]+)"></span>\s*<span class="inj-player">([^<]+)</span>\s*<span class="inj-position[^"]*">([^<]*)</span>'
                             r'.*?<span class="inj-info">([^<]*)</span>\s*<span class="inj-return[^"]*">([^<]*)</span>', teil, re.S):
            rueck = sauber(m.group(5))
            eintr.append(dict(spieler=sauber(m.group(2)), status=art.get(m.group(1), f"unklar ({m.group(1)})"), wortlaut=sauber(m.group(4)),
                              seit="", pos={"G": "Tor", "D": "Abwehr", "M": "Mittelfeld", "F": "Angriff"}.get(sauber(m.group(3)), sauber(m.group(3))),
                              mehr=f"Rückkehr laut Seite {rueck}" if rueck and rueck != "-" else ""))
        out[team] = eintr
    return out, ("Stand " + sauber(stand.group(1))) if stand else "kein Stand gefunden"


# Liga → [(Name der Quelle, Parser, Parameter, Länderquelle?)]
# Sportmonks (seit 04.12.2026, Wunsch des Nutzers: „Sportmonks zusätzlich als News nutzen“) steht nur für die Spielsuche hier –
# zusätzlich zu den bisherigen Quellen; für die 2. Bundesliga ist es die erste Quelle, die als Beleg zählt.
SG = "Sammelseite Sportsgambler"
LIGEN = [
    (("bundesliga",), [("LigaInsider", ligainsider, "bundesliga", True), ("Sportmonks (Datenanbieter)", sportmonks, 82, True), (SG, sportsgambler, "germany-bundesliga", False)]),
    (("2-bundesliga", "2. bundesliga", "zweite"), [("Sportmonks (Datenanbieter)", sportmonks, 85, True), (SG, sportsgambler, "germany-2-bundesliga", False)]),
    (("la-liga", "la liga", "laliga"), [("FútbolFantasy", futbolfantasy, "laliga", True), ("Sportmonks (Datenanbieter)", sportmonks, 564, True), (SG, sportsgambler, "spain-la-liga", False)]),
    (("serie-a", "serie a"), [("Fantacalcio", fantacalcio, None, True), ("Sportmonks (Datenanbieter)", sportmonks, 384, True), (SG, sportsgambler, "italy-serie-a", False)]),
    (("premier-league", "premier league"), [("offizielle Fantasy-Liste der Premier League", fpl, None, True), (SG, sportsgambler, "england-premier-league", False)]),
    (("champions-league", "champions league"), [("FútbolFantasy (Champions League)", futbolfantasy, "champions", True), (SG, sportsgambler, "uefa-champions-league", False)]),
    (("europa-league", "europa league"), [("FútbolFantasy (Europa League)", futbolfantasy, "europa-league", True), (SG, sportsgambler, "uefa-europa-league", False)]),
    (("ligue-1", "ligue 1"), [("API-Football (Datenanbieter)", apifootball, 61, True), ("Sportmonks (Datenanbieter)", sportmonks, 301, True), (SG, sportsgambler, "france-ligue-1", False)]),
    (("championship",), [("offizielle Fantasy-Liste der EFL", efl, "Championship", True), (SG, sportsgambler, "england-championship", False)]),
    (("league-one", "league one"), [("offizielle Fantasy-Liste der EFL", efl, "League One", True)]),
    (("league-two", "league two"), [("offizielle Fantasy-Liste der EFL", efl, "League Two", True)]),
    (("eredivisie",), [("API-Football (Datenanbieter)", apifootball, 88, True), (SG, sportsgambler, "netherlands-eredivisie", False)]),
    (("primeira-liga", "primeira liga", "liga portugal"), [("offizielle Fantasy-Liste der Liga Portugal", fpl, "fantasy.ligaportugal.pt", True), (SG, sportsgambler, "portugal-primeira-liga", False)]),
    (("super-lig", "super lig", "süper lig", "turkish"), [("API-Football (Datenanbieter)", apifootball, 203, True), (SG, sportsgambler, "turkey-super-lig", False)]),
    (("scottish-premiership", "scottish premiership"), [(SG, sportsgambler, "scotland-premiership", False)]),
    # Nur Spielsuche (Branch `spielsuche`, Wunsch des Nutzers vom 03.12.2026) – nicht Teil des Sports-Mole-Checks:
    (("la-liga-2",), [("FútbolFantasy (LaLiga 2)", futbolfantasy, "laliga2", True), (SG, sportsgambler, "spain-la-liga-2", False)]),
    (("allsvenskan",), [("offizielle Fantasy-Liste der Allsvenskan", fpl, "fantasy.allsvenskan.se", True), (SG, sportsgambler, "sweden-allsvenskan", False)]),
    (("eliteserien",), [("offizielle Fantasy-Liste der Eliteserien", fpl, "fantasy.eliteserien.no", True), (SG, sportsgambler, "norway-eliteserien", False)]),
    (("saudi-pro-league",), [("offizielle Fantasy-Liste der Saudi Pro League", fpl, "en.fantasy.spl.com.sa", True)]),
    (("brazil-serie-a",), [("Cartola FC (offizielles Fantasy-Spiel)", cartola, None, True), (SG, sportsgambler, "brazil-serie-a", False)]),
    (("conference-league",), [(SG, sportsgambler, "uefa-europa-conference-league", False)]),
    (("austria-bundesliga",), [(SG, sportsgambler, "austria-bundesliga", False)]),
    (("belgium-pro-league",), [(SG, sportsgambler, "belgium-first-division-a", False)]),
    (("denmark-superliga",), [("API-Football (Datenanbieter)", apifootball, 119, True), (SG, sportsgambler, "denmark-superliga", False)]),
    (("switzerland-super-league",), [(SG, sportsgambler, "switzerland-super-league", False)]),
    (("serie-b",), [(SG, sportsgambler, "italy-serie-b", False)]),
    (("liga-mx",), [(SG, sportsgambler, "mexico-liga-mx", False)]),
    (("argentina-primera",), [(SG, sportsgambler, "argentine-primera-division", False)]),
    (("mls",), [("API-Football (Datenanbieter)", apifootball, 253, True), (SG, sportsgambler, "usa-mls", False)]),
    (("ireland-premier",), [(SG, sportsgambler, "ireland-premier-division", False)]),
]


def quellen_fuer(liga):
    l = liga.lower().strip()
    exakt = [q for keys, q in LIGEN if l in keys]
    if exakt:
        return exakt[0]
    teil = [q for keys, q in LIGEN if any(k in l for k in keys)]
    # „bundesliga“ steckt auch in „2-bundesliga“ – die längste Übereinstimmung gewinnt
    if teil:
        return max(((max(len(k) for k in keys if k in l), q) for keys, q in LIGEN if any(k in l for k in keys)), key=lambda t: t[0])[1]
    return None


def team_wert(a, b):
    """Vergleich zweier Teamnamen; Kurzformen (Man, Utd, Spurs …) werden auf beiden Seiten aufgelöst."""
    def woerter(x):
        out = []
        for t in sorted(db.toks(x)):
            out += db.ALIAS.get(t, [t])
        return out
    wa, wb = woerter(a), woerter(b)
    used, stark, schwach = set(), 0, 0
    for x in wa:
        hit = next((j for j, y in enumerate(wb) if j not in used and db.wort_gleich(x, y)), None)
        if hit is None:
            continue
        used.add(hit)
        if x in db.GENERISCH or wb[hit] in db.GENERISCH:
            schwach += 1
        else:
            stark += 1
    return stark, schwach, -(len(wa) - stark - schwach), -(len(wb) - len(used))


def finde_team(daten, name):
    """Team der Quelle zum übergebenen Namen – nur bei eindeutigem Treffer, sonst None (wird gemeldet)."""
    q = db.norm(name).split()
    exakt = [t for t in daten if db.norm(t).split() == q]
    if len(exakt) == 1:
        return exakt[0]
    # Quelle schreibt nur einen Teil des Namens („Inter“ für „Inter Milan“): alle ihre Wörter stecken im gesuchten Namen
    qs = set(q)
    teil = [t for t in daten if db.norm(t).split() and set(db.norm(t).split()) <= qs]
    if len(teil) == 1:
        return teil[0]
    if len(teil) > 1:
        erst = [t for t in teil if q and q[0] in db.norm(t).split()]
        return erst[0] if len(erst) == 1 else None
    bew = sorted(((team_wert(name, t), t) for t in daten), reverse=True)
    if not bew or bew[0][0][0] == 0:
        # nur Allerweltswörter gemeinsam (z. B. „Real“, „United“): kein Beleg
        return None
    if len(bew) > 1 and bew[0][0][:2] == bew[1][0][:2] and bew[0][0] == bew[1][0]:
        return None
    return bew[0][1]


def n_liste(s):
    s = (s or "").replace("'", "").replace("’", "").replace("‘", "")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z ]", " ", s)
    return [re.sub(r"(?<=[aou])e", "", t) if len(t) > 4 else t for t in s.split() if len(t) >= 3]


def initialen(s):
    s = (s or "").replace("'", "").replace("’", "").replace("‘", "")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return {t for t in re.sub(r"[^a-z ]", " ", s).split() if len(t) == 1}


def gleich_spieler(a, b):
    la, lb = n_liste(a), n_liste(b)
    if not la or not lb:
        return False
    # Initiale auf einer Seite („Thuram K.“, „B.Fernandes“): der Vorname der anderen Seite muss damit beginnen
    for ini, andere in ((initialen(a), lb), (initialen(b), la)):
        if ini and len(andere) > 1 and andere[0][0] not in ini:
            return False
    if set(la) <= set(lb) or set(lb) <= set(la):
        return True
    if la[-1] != lb[-1]:
        return False
    k = min(len(la[0]), len(lb[0]), 4)
    return len(la) == 1 or len(lb) == 1 or la[0][:k] == lb[0][:k]


def passt(sm_name, e):
    return any(gleich_spieler(sm_name, n) for n in [e["spieler"]] + e.get("namen", []))


def zeile(e):
    return (f"{e['spieler']}{' (' + e['pos'] + ')' if e['pos'] else ''} · {e['status']}"
            + (f" · „{e['wortlaut']}“" if e["wortlaut"] else "") + (f" · {e['seit']}" if e["seit"] else "")
            + (f" · {e['mehr']}" if e["mehr"] else ""))


# ---------- Teamseiten je Quelle: liefern (Stand, Zeilen, Status-Einträge, Meldungen) ----------
# Status-Eintrag wie oben, zusätzlich fund="Teamseite"; Meldung = dict(spieler, text, alter) – Text, kein Status.
# Jeder Abschnitt, der nicht gefunden wird, gibt eine Zeile „Aufbau der Teamseite nicht erkannt (…)“ – nichts fällt still weg.

VERBOTEN = re.compile(r"\b(quoten?|wettquoten?|tipps?|wett\w*|prognosen?|vorhersagen?|marktwert\w*|noten?|einzelkritik\w*)\b", re.I)
FF_ICON = {"lesionado": ("fehlt", "Baja por lesión"), "duda": ("fraglich", "Duda por lesión"),
           "disponible": ("angeschlagen/zurück – laut Seite verfügbar", "Tocado o sale de lesión, pero disponible")}
IT_MONAT = {m: k + 1 for k, m in enumerate(("gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto",
                                             "settembre", "ottobre", "novembre", "dicembre"))}


def unerkannt(abschnitt):
    return f"  - Aufbau der Teamseite nicht erkannt ({abschnitt}) – nicht verwendet"


def eintrag(spieler, status, wortlaut="", seit=""):
    return dict(spieler=spieler, status=status, wortlaut=wortlaut, seit=seit, pos="", mehr="", fund="Teamseite")


def gleich_team(a, b):
    return db.norm(a).split() == db.norm(b).split() or team_wert(a, b)[0] > 0


def li_alter(s, jetzt):
    """Alter einer LigaInsider-Meldung in Tagen aus dem Wort der Seite („Gestern“, „Vor 3 Tagen“ …); None = nicht lesbar."""
    s = s.lower().strip()
    if s.startswith(("heute", "gerade", "soeben")) or re.search(r"vor (\d+|einer|einem) (sekunde|minute|stunde)", s):
        return 0
    if s.startswith("vorgestern"):
        return 2
    if s.startswith("gestern"):
        return 1
    m = re.search(r"vor (\d+|einem|einer) (tag|woche|monat|jahr)", s)
    if m:
        return (int(m.group(1)) if m.group(1).isdigit() else 1) * {"tag": 1, "woche": 7, "monat": 30, "jahr": 365}[m.group(2)]
    m = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", s)
    if m:
        try:
            return (jetzt.date() - datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))).days
        except ValueError:
            return None
    return None


def ts_ligainsider(_, team, gegner, jetzt):
    url = LINKS.get(("ligainsider", team))
    if not url:
        return "", [unerkannt("Link zur Teamseite im Team-Menü der Listen-Seite")], [], []
    h, fehler = hole_ts(url)
    if fehler:
        return "", [f"  - {url}: {fehler}"], [], []
    z, eintr = [f"  - Adresse: {url}"], []
    akt = re.search(r"Letzte Aktualisierung:\s*([^<]+?)\s*<", h)
    stand = f"Stand der Seite: Letzte Aktualisierung {sauber(akt.group(1))}" if akt else "kein Stand auf der Seite"
    # Spielkopf: schon gespieltes Spiel (Ergebnis in der Überschrift) oder nächstes Spiel („Heimspiel Heute 19:30 gegen …“)
    gespielt = re.search(r'<h1[^>]*>\s*<span[^>]*>([^<]+)</span>\s*<span[^>]*class="score"[^>]*>(.*?)</span>\s*<span[^>]*>([^<]+)</span>', h, re.S)
    kommt = re.search(r'<div class="team_box_right">\s*<p>(.*?)</p>', h, re.S)
    if gespielt:
        wann = re.search(r'stadium_right_text[^>]*>\s*<p>(.*?)</p>', h, re.S)
        z.append(f"  - **Die Teamseite zeigt das schon gespielte Spiel:** {sauber(gespielt.group(1))} {sauber(gespielt.group(2)).replace(' : ', ':')} "
                 f"{sauber(gespielt.group(3))}" + (f" ({sauber(wann.group(1))})" if wann else "")
                 + " – keine voraussichtliche Aufstellung und keine Tabelle „Gegen … fehlen“ für ein kommendes Spiel.")
    elif kommt:
        z.append(f"  - Spiel laut Seite: {sauber(kommt.group(1))}")
        geg = re.search(r"<strong>([^<]+)</strong>", kommt.group(1))
        if geg and not gleich_team(sauber(geg.group(1)), gegner):
            z.append(f"  - **Achtung: Die Teamseite zeigt ein anderes Spiel als das gegen „{gegner}“.**")
    else:
        z.append(unerkannt("Spielkopf – weder Ergebnis noch nächstes Spiel"))
    # Tabelle „Gegen <Gegner> fehlen“
    m = re.search(r"<h3[^>]*>\s*(Gegen [^<]+? fehlen)\s*</h3>", h)
    if m:
        teil = h[m.end():m.end() + 80000]
        ende = teil.find("process_inner_title")
        teil = teil[:ende] if ende > 0 else teil
        neu = li_zeilen(teil)
        if not neu and "small_table_holder" not in teil:
            z.append(unerkannt(f"Tabelle „{sauber(m.group(1))}“"))
        else:
            z.append(f"  - {sauber(m.group(1))} ({len(neu)}):" + ("" if neu else " niemand gemeldet"))
        for e in neu:
            e["fund"] = "Teamseite"
            z.append(f"    - {zeile(e)}")
        eintr += neu
    elif not gespielt:
        z.append(unerkannt("Tabelle „Gegen … fehlen“"))
    # voraussichtliche Aufstellung: nur Namen (erste je Position; weitere = Alternative der Seite), keine Noten, keine Prozentwerte
    if not gespielt:
        a, b = h.find("stadium_container_bg"), h.find("league_name_holder")
        reihen, anzahl = [], 0
        for reihe in (h[a:b].split('class="player_position_row')[1:] if 0 <= a < b else []):
            namen = []
            for spalte in reihe.split('class="player_position_column')[1:]:
                n = [sauber(x) for x in re.findall(r'class="player_name">\s*<a[^>]*>([^<]+)</a>', spalte)]
                if n:
                    namen.append(n[0] + (f" (Alternative laut Seite: {', '.join(n[1:])})" if n[1:] else ""))
            anzahl += len(namen)
            if namen:
                reihen.append(", ".join(namen))
        if anzahl == 11:
            z.append("  - Voraussichtliche Aufstellung (nur Namen" + (f"; Letzte Aktualisierung: {sauber(akt.group(1))}" if akt else "; ohne Stand") + "): "
                     + " – ".join(reihen))
        else:
            z.append(unerkannt(f"voraussichtliche Aufstellung – {anzahl} statt 11 Spieler gelesen"))
    # „Aktuelle Themen des Vereins“ (Schlagzeilen ohne Altersangabe)
    themen, gesperrt = [], 0
    i = h.find("AKTUELLE THEMEN DES VEREINS")
    if i < 0:
        z.append(unerkannt("Aktuelle Themen des Vereins"))
    else:
        teil = h[i:i + 40000]
        ende = teil.find("carousel_slider_area")
        for blk in (teil[:ende] if ende > 0 else teil).split('class="feature float-start')[1:]:
            t = re.search(r'<strong>\s*<a href="[^"]*">(.*?)</a>\s*</strong>', blk, re.S)
            wer = re.search(r'<img[^>]*\balt="([^"]+)"', blk)
            if not t:
                continue
            if VERBOTEN.search(sauber(t.group(1))):
                gesperrt += 1
                continue
            themen.append(dict(spieler=sauber(wer.group(1)) if wer else "", text=sauber(t.group(1)), alter="Aktuelle Themen, ohne Altersangabe"))
        if themen or gesperrt:
            z.append(f"  - Aktuelle Themen des Vereins ({len(themen)}, ohne Altersangabe): "
                     + "; ".join(f"„{t['text']}“" + (f" ({t['spieler']})" if t["spieler"] else "") for t in themen))
        else:
            z.append(unerkannt("Aktuelle Themen des Vereins – keine Schlagzeile gelesen"))
    # News-Seite des Vereins: Schlagzeilen der letzten 7 Tage mit Spieler und Alter
    news, aelter = [], 0
    hn, fehler = hole_ts(url + "verein/news/")
    if fehler:
        z.append(f"  - News-Seite {url}verein/news/: {fehler}")
    else:
        gelesen = 0
        for col in hn.split('class="feature_column float-start')[1:]:
            t = re.search(r"<h3>(.*?)</h3>", col, re.S)
            alter = re.search(r'<small class="float-start">([^<]*)</small>', col)
            if not t or not alter:
                continue  # Werbung, Aufstellungs-Kacheln
            gelesen += 1
            wer = re.search(r'profile_link_box"[^>]*>\s*<span>([^<]*)</span>', col)
            rubrik = re.search(r'social_left_icon[^>]*>\s*<img[^>]*\balt="([^"]*)"', col)
            tage = li_alter(alter.group(1), jetzt)
            if VERBOTEN.search(sauber(t.group(1))):
                gesperrt += 1
            elif tage is not None and tage > 7:
                aelter += 1
            else:
                r = sauber(rubrik.group(1)) if rubrik else ""
                news.append(dict(spieler=sauber(wer.group(1)) if wer else "", text=sauber(t.group(1)),
                                 alter=sauber(alter.group(1)) + ("" if tage is not None else " – Alter nicht lesbar"),
                                 rubrik="" if r.startswith("Sonstiges") else r))
        if not gelesen:
            z.append(unerkannt("News-Seite des Vereins – keine Meldung gelesen"))
        else:
            z.append(f"  - Meldungen der letzten 7 Tage (News-Seite des Vereins, {len(news)}" + (f"; {aelter} ältere nicht ausgegeben" if aelter else "") + "):"
                     + ("" if news else " keine"))
            for n in news:
                z.append(f"    - {n['alter']} · {n['spieler'] or '–'} · „{n['text']}“" + (f" · Rubrik der Seite: „{n['rubrik']}“" if n["rubrik"] else ""))
    if gesperrt:
        z.append(f"  - {gesperrt} Schlagzeile(n) zu Quoten/Tipps/Noten/Marktwerten nicht ausgegeben.")
    texte = {n["text"] for n in news}
    return stand, z, eintr, news + [t for t in themen if t["text"] not in texte]


def ff_ereignisse(teil):
    """Zeilen des Blocks „Últimos eventos“ → ([(Zeitstempel, Text)], Zahl der übergangenen Prozent-Zeilen)."""
    out, prozent = [], 0
    marken = [m.start() for m in re.finditer(r'<div class="[^"]*\bevent-row\b[^"]*">', teil)]
    for k, p in enumerate(marken):
        row = teil[p:marken[k + 1] if k + 1 < len(marken) else len(teil)]
        if "team-percentage" in row:
            prozent += 1  # Aufstellungs-Prozente der Seite – nicht ausgegeben
            continue
        text = re.search(r'event-content">(.*?)</div>', row, re.S) or re.search(r'event-title">(.*?)</span>', row, re.S)
        if not text:
            continue
        iso = re.search(r'datetime="\d{4}-(\d\d)-(\d\d)T(\d\d:\d\d)', row)
        d, t = re.search(r"event-time-date[^>]*>([^<]*)<", row), re.search(r"event-time-time[^>]*>([^<]*)<", row)
        wann = f"{iso.group(2)}/{iso.group(1)} {iso.group(3)}" if iso else " ".join(sauber(x.group(1)) for x in (d, t) if x)
        out.append((wann or "ohne Zeit", sauber(text.group(1))))
    return out, prozent


def ts_futbolfantasy(_, team, gegner, jetzt):
    url = LINKS.get(("futbolfantasy", team))
    if not url:
        return "", [unerkannt("Link zur Teamseite auf der Listen-Seite")], [], []
    h, fehler = hole_ts(url)
    if fehler:
        return "", [f"  - {url}: {fehler}"], [], []
    z, eintr, meld = [f"  - Adresse: {url}"], [], []
    rival = re.findall(r'data-rival="([A-Za-z0-9]{2,5})"', h)
    if rival:
        z.append(f"  - Nächster Gegner laut Seite (Kürzel): {max(set(rival), key=rival.count)}")
    secs = {}
    for m in re.finditer(r'<section class="mod (?:sancionados|lesionados)[^"]*"[^>]*>(.*?)</section>', h, re.S):
        lab = re.search(r'v3-widget-header__label">([^<]*)<', m.group(1))
        if lab and sauber(lab.group(1)):
            secs.setdefault(sauber(lab.group(1)), m.group(1))
    # Sancionados (Sperren)
    s = secs.get("Sancionados")
    neu = []
    for el in (re.split(r'<div class="elemento ', s)[1:] if s else []):
        name, w = re.search(r'class="jugador">([^<]+)</a>', el), re.search(r'<span class="sancion">(.*?)</span>', el, re.S)
        if name:
            neu.append(eintrag(sauber(name.group(1)), "gesperrt (Original: „Sancionados“)", sauber(w.group(1)) if w else ""))
    leer = re.search(r'ff-widget-empty">([^<]*)<', s or "")
    if s is None or (not neu and not leer):
        z.append(unerkannt("Sancionados"))
    else:
        z.append(f"  - Sancionados ({len(neu)}):" + ("" if neu else f" keine (Original: „{sauber(leer.group(1))}“)"))
        z += [f"    - {zeile(e)}" for e in neu]
        eintr += neu
    # Estado físico de la plantilla (Verletzte, Fragliche, Angeschlagene)
    s = secs.get("Estado físico de la plantilla")
    neu = []
    for el in (re.split(r'<div class="elemento ', s)[1:] if s else []):
        name = re.search(r'class="jugador">([^<]+)</a>', el)
        if not name:
            continue
        icon = re.search(r'<div class="icono[^"]*">\s*<img[^>]*?/(\w+?)_box_min\.png"(?:[^>]*\balt="([^"]*)")?', el)
        wort, legende = FF_ICON.get(icon.group(1) if icon else "", ("unklar", ""))
        original = sauber(icon.group(2) or "") if icon else ""
        les, st = re.search(r'<span class="lesion">([^<]*)</span>', el), re.search(r"rounded-card__status[^>]*>([^<]*)<", el)
        seit, fase = re.search(r'rounded-card__date">(.*?)</span>', el, re.S), re.search(r"is-current[^>]*>\s*<span>([^<]*)</span>", el)
        neu.append(eintrag(sauber(name.group(1)), f"{wort} (Original: „{original or legende or 'ohne Symbol'}“)",
                           " · ".join(x for x in (sauber(les.group(1)) if les else "", sauber(st.group(1)) if st else "",
                                                  ("Fase: " + sauber(fase.group(1))) if fase else "") if x),
                           sauber(seit.group(1)) if seit else ""))
    leer = re.search(r'ff-widget-empty">([^<]*)<', s or "")
    if s is None or (not neu and not leer):
        z.append(unerkannt("Estado físico de la plantilla"))
    else:
        z.append(f"  - Estado físico de la plantilla ({len(neu)}):" + ("" if neu else f" keine (Original: „{sauber(leer.group(1))}“)"))
        z += [f"    - {zeile(e)}" for e in neu]
        eintr += neu
    # Apercibidos: Merkmal data-apercibido="1" am Spieler (Legende der Seite: „Se perderá la siguiente si ve otra tarjeta“)
    alle, vorbelastet = set(), []
    for m in re.finditer(r'<(?:a|div)\s[^>]*data-apercibido="(\d)"[^>]*>', h):
        slug = re.search(r'jugadores/([a-z0-9-]+)', m.group(0)) or re.search(r'data-nombre="([a-z0-9-]+)"', m.group(0))
        if not slug:
            continue
        alle.add(slug.group(1))
        if m.group(1) == "1" and slug.group(1) not in vorbelastet:
            vorbelastet.append(slug.group(1))
    if not alle:
        z.append(unerkannt("Apercibidos – Merkmal an den Spielern fehlt"))
    else:
        neu = []
        for slug in vorbelastet:
            voll = re.search(r'jugadores/%s[^"]*"\s*>\s*<div[^>]*>\s*<img alt="([^"]+)"' % re.escape(slug), h)
            neu.append(eintrag(sauber(voll.group(1)) if voll else " ".join(w.capitalize() for w in slug.split("-")),
                               "Sperre droht (Original: „Se perderá la siguiente si ve otra tarjeta“) – kein Ausfall"))
        z.append(f"  - Apercibidos – Sperre droht bei der nächsten Karte, kein Ausfall ({len(neu)} von {len(alle)} Spielern der Seite markiert): "
                 + (", ".join(e["spieler"] for e in neu) or "keiner"))
        eintr += neu
    # Últimos eventos: Ereignisse mit Zeitstempel (Text, kein Status); zeigt die Teamseite weniger als 10, die Seite „Ver todos“
    i = h.find("ltimos eventos del")
    if i < 0:
        z.append(unerkannt("Últimos eventos – Abschnitt fehlt auf dieser Teamseite"))
    else:
        teil = h[i:i + 250000]
        ende = teil.find("<script")
        teil = teil[:ende] if ende > 0 else teil
        ev, prozent = ff_ereignisse(teil)
        woher = "Teamseite"
        mehr = re.search(r'href="(https://www\.futbolfantasy\.com/[a-z0-9-]+/equipos/[a-z0-9-]+/ultimos-cambios)"', teil)
        if len(ev) < 10 and mehr:
            hm, fehler = hole_ts(mehr.group(1))
            if fehler:
                z.append(f"  - Seite „Ver todos“ der Ereignisse: {fehler} – es bleiben die {len(ev)} Ereignisse der Teamseite.")
            else:
                ev2, prozent2 = ff_ereignisse(hm)
                if len(ev2) >= len(ev):
                    ev, prozent, woher = ev2, prozent2, "Seite „Ver todos“"
        if not ev:
            z.append(unerkannt("Últimos eventos – kein Ereignis gelesen"))
        else:
            z.append(f"  - Últimos eventos (letzte {min(len(ev), 10)} von {len(ev)}, {woher}"
                     + (f"; {prozent} Zeilen mit Aufstellungs-Prozenten nicht ausgegeben" if prozent else "") + "):")
            z += [f"    - {wann} · „{text}“" for wann, text in ev[:10]]
            meld = [dict(spieler="", text=text, alter=wann) for wann, text in ev[:10]]
    stand = "kein Stand auf der Seite" + (f" (jüngstes Ereignis {meld[0]['alter']})" if meld else "")
    return stand, z, eintr, meld


def fc_spieler(teil):
    """Spieler eines Fantacalcio-Abschnitts → [(Name, Beschreibung)]."""
    out = []
    for li in teil.split("<li")[1:]:
        name = re.search(r'class="player-name[^"]*"[^>]*>\s*(?:<img[^>]*>\s*)?<span>([^<]+)</span>', li, re.S)
        if name:
            b = re.search(r'<p class="description">(.*?)</p>', li, re.S)
            out.append((sauber(name.group(1)), sauber(b.group(1)) if b else ""))
    return out


def ts_fantacalcio(_, team, gegner, jetzt):
    url = "https://www.fantacalcio.it/probabili-formazioni-serie-a"
    h, fehler = hole_ts(url)
    if fehler:
        return "", [f"  - {url}: {fehler}"], [], []
    spiele = [(m, [sauber(x) for x in re.findall(r'<h3 class="h6 team-name">([^<]*)</h3>', m)]) for m in h.split('<li class="match match-item')[1:]]
    spiele = [(m, n) for m, n in spiele if len(n) == 2]
    if not spiele:
        return "", [unerkannt("Probabili formazioni – kein Spiel mit zwei Teams gelesen")], [], []
    name = finde_team({n: 1 for _, namen in spiele for n in namen}, team)
    treffer = [(m, n) for m, n in spiele if name in n]
    if not name or len(treffer) != 1:
        return "", [f"  - Team „{team}“ auf der Seite „Probabili formazioni“ nicht eindeutig gefunden – nicht verwendet. Spiele dort: "
                    + "; ".join(f"{n[0]} – {n[1]}" for _, n in spiele)], [], []
    m, namen = treffer[0]
    k = namen.index(name)
    z, eintr = [f"  - Adresse: {url} (Seite „Probabili formazioni“, alle Spiele des Spieltags)"], []
    wann = re.search(r'<div class="match-info">\s*<div class="match-date">([^<]*)</div>', m)
    tag = re.search(r'class="matchweek">\s*(\d+)', m)
    z.append(f"  - Spiel laut Seite: {namen[0]} – {namen[1]}" + (f", {sauber(wann.group(1))}" if wann else "") + (f", {tag.group(1)}. Spieltag" if tag else ""))
    if not gleich_team(namen[1 - k], gegner):
        z.append(f"  - **Achtung: Die Seite zeigt für {name} ein anderes Spiel als das gegen „{gegner}“.**")
    t = re.search(r"(\d{1,2}) ([a-zà-ù]+),? (\d{1,2}):(\d\d)", sauber(wann.group(1)).lower()) if wann else None
    if t and t.group(2) in IT_MONAT:
        try:
            anstoss = datetime.datetime(jetzt.year, IT_MONAT[t.group(2)], int(t.group(1)), int(t.group(3)), int(t.group(4)), tzinfo=BER)
            if anstoss < jetzt and (jetzt - anstoss).days < 200:
                z.append("  - **Der Anstoß laut Seite ist schon vorbei – die Seite zeigt den Stand vor diesem Spiel, nicht den nächsten Spieltag.**")
        except ValueError:
            pass
    akt = re.search(r'Ultimo aggiornamento\s*<span class="date">([^<]*)</span>', m)
    stand = f"Stand der Seite: Ultimo aggiornamento {sauber(akt.group(1))}" if akt else "kein Stand auf der Seite"
    # wahrscheinliche Startelf mit Einsatzchance der Seite
    karten = [c for c in m.split('class="card team-card')[1:] if '<h3 class="h6 team-name">' in c]
    karte = next((c for c in karten if sauber(re.search(r'<h3 class="h6 team-name">([^<]*)</h3>', c).group(1)) == name), None)
    elf = []
    if karte and 'player-list starters' in karte:
        teil = karte[karte.find('player-list starters'):]
        ende = teil.find('player-list reserves')
        for li in (teil[:ende] if ende > 0 else teil).split('class="player-item')[1:]:
            n, p = re.search(r'<span>([^<]+)</span>', li), re.search(r'progress-value">\s*(\d+)\s*%', li)
            if n:
                elf.append(sauber(n.group(1)) + (f" {p.group(1)} %" if p else " (ohne Prozentangabe)"))
    form = re.search(r'team-formation">([^<]*)<', karte or "")
    if len(elf) == 11:
        z.append("  - Wahrscheinliche Startelf mit Einsatzchance laut Seite" + (f" ({sauber(form.group(1))})" if form else "") + ": " + ", ".join(elf))
    else:
        z.append(unerkannt(f"wahrscheinliche Startelf – {len(elf)} statt 11 Spieler gelesen"))
    # Abschnitte je Spiel: jeweils zwei Blöcke „content“ (Heim, Gast)
    for klasse, titel, status in (("ballots", "Ballottaggi", None), ("suspendeds", "Squalificati", "gesperrt (Squalificati)"),
                                  ("cautioneds", "Diffidati", "Sperre droht (Diffidati) – kein Ausfall"),
                                  ("injureds", "Infortunati", "fehlt/fraglich (Infortunati – Wortlaut lesen)"), ("dubts", "In dubbio", "fraglich (In dubbio)")):
        sec = re.search(r'<section class="%s">(.*?)</section>' % klasse, m, re.S)
        teile = sec.group(1).split('<div class="content">')[1:] if sec else []
        if len(teile) != 2:
            z.append(unerkannt(titel))
            continue
        teil = teile[k]
        leer = re.search(r'empty-list-message">([^<]*)<', teil)
        if klasse == "ballots":
            duelle = []
            for b in teil.split('class="ballot-list"')[1:]:
                paar = [f"{sauber(n)} {p} %" for n, p in re.findall(r'<span>([^<]+)</span>\s*</a>\s*<strong class="percentage">\s*(\d+)\s*%', b)]
                kom = re.search(r'<li class="comment">(.*?)</li>', b, re.S)
                if paar:
                    duelle.append(" / ".join(paar) + (f" („{sauber(kom.group(1))}“)" if kom and sauber(kom.group(1)) else ""))
            if duelle or leer:
                z.append(f"  - Ballottaggi ({len(duelle)}): " + ("; ".join(duelle) or f"keine (Original: „{sauber(leer.group(1))}“)"))
            else:
                z.append(unerkannt(titel))
            continue
        neu = [eintrag(n, status, b[:260]) for n, b in fc_spieler(teil)]
        if not neu and not leer:
            z.append(unerkannt(titel))
            continue
        z.append(f"  - {titel} ({len(neu)}): " + ("; ".join(e["spieler"] + (f" – „{e['wortlaut']}“" if e["wortlaut"] else "") for e in neu)
                                                 or f"keine (Original: „{sauber(leer.group(1))}“)"))
        eintr += neu
    return stand, z, eintr, []


# Parser der Liste → Lesefunktion der Teamseite (England und die Sammelseite haben keine)
TEAMSEITEN = {ligainsider: ts_ligainsider, futbolfantasy: ts_futbolfantasy, fantacalcio: ts_fantacalcio}


def teamseite(qname, parser, par, team, gegner, jetzt):
    """Block „Teamseite <Quelle>“ → (Zeilen, Status-Einträge, Meldungen); scheitert nie mit einem Absturz."""
    try:
        stand, z, eintr, meld = TEAMSEITEN[parser](par, team, gegner, jetzt)
    except Exception as e:  # Aufbau der Seite geändert o. Ä.: melden, nichts verwenden
        return [f"- **Teamseite {qname}:** Aufbau der Teamseite nicht erkannt (Fehler beim Lesen: {type(e).__name__}) – nicht verwendet"], [], []
    kopf = f"- **Teamseite {qname}** – Team dort „{team}“, {stand or 'kein Stand'}, abgerufen {jetzt:%d.%m.%Y %H:%M}:"
    return [kopf] + z, eintr, meld


def in_text(sm_name, text):
    """Kommt der Sports-Mole-Name in einer Schlagzeile vor? Nachname (ab 4 Buchstaben) oder alle Namensteile, auch mit Genitiv-s."""
    w = set(n_liste(text))
    w |= {x[:-1] for x in w if x.endswith("s") and len(x) > 4}
    n = n_liste(sm_name)
    return bool(n) and ((len(n[-1]) >= 4 and n[-1] in w) or all(t in w for t in n))


def kurz(q, e):
    """Ein Eintrag im Abgleich: Quelle, Fundstelle, Status, bei der Teamseite der Originalwortlaut, „seit“."""
    return (f"{q}, {e.get('fund', 'Liste')}: {e['status']}"
            + (f" · „{e['wortlaut'][:160]}“" if e.get("fund") == "Teamseite" and e["wortlaut"] else "") + (f", {e['seit']}" if e["seit"] else ""))


SAMMLER = {}  # nach bericht(): je „Heim“/„Gast“ dict(land=Länderquelle hat das Team geliefert, namen=[Spieler mit Status dort])


def bericht(liga, heim, gast, sp_heim, sp_gast):
    out = []
    SAMMLER.clear()
    jetzt = datetime.datetime.now(BER)
    out.append(f"## Zweitquelle Teamnews (Regel 7e) · {liga} · {heim} – {gast} · "
               f"abgerufen {jetzt:%d.%m.%Y %H:%M} (deutsche Zeit)")
    quellen = quellen_fuer(liga)
    if not quellen:
        out.append(f"- Für die Liga „{liga}“ ist keine Zweitquelle eingerichtet – nur Sports Mole wie bisher; Merkmal 14: „nicht verfügbar“.")
        return out
    geladen = []
    for qname, parser, par, land in quellen:
        try:
            daten, stand = parser(par)
            if not daten:
                out.append(f"- **{qname}: Aufbau der Seite nicht erkannt (0 Teams gelesen) – Quelle prüfen, hier nicht verwendet.**")
                continue
            geladen.append((qname, daten, stand, land, parser, par))
        except urllib.error.HTTPError as e:
            out.append(f"- **{qname}: nicht erreichbar (HTTP {e.code}) – hier nicht verwendet.**")
        except (OSError, ValueError, KeyError) as e:
            out.append(f"- **{qname}: Abruf fehlgeschlagen ({type(e).__name__}) – hier nicht verwendet.**")
    if not any(g[3] for g in geladen):
        out.append("- **Keine Länderquelle für diese Liga (oder ausgefallen): Es gilt nur Sports Mole wie bisher; die Sammelseite ist "
                   "kein Beleg. Merkmal 14: „nicht verfügbar“.**")
    for label, team, gegner, sm_namen in (("Heim", heim, gast, sp_heim), ("Gast", gast, heim, sp_gast)):
        out.append(f"\n### {team} ({label})")
        alle = []      # (Quelle, Länderquelle?, Eintrag) – Liste und Teamseite
        meldungen = []  # (Quelle, Meldung) – Schlagzeilen/Ereignisse der Teamseite: Text, kein Status
        gefunden, hat_ts = 0, False
        for qname, daten, stand, land, parser, par in geladen:
            t = finde_team(daten, team)
            gefunden += bool(t)
            if not t:
                out.append(f"- {qname}: Team „{team}“ dort nicht eindeutig gefunden – mit dem Namen der Quelle erneut aufrufen. "
                           f"Teams dort: {', '.join(sorted(daten))}")
                if parser in TEAMSEITEN:
                    out.append(f"- Teamseite {qname}: nicht abgerufen (Team nicht eindeutig gefunden).")
                continue
            eintr = daten[t]
            out.append(f"- **{qname}**{'' if land else ' (weniger verlässlich)'} – Team dort „{t}“, {stand}: "
                       + ("keine Ausfälle gemeldet" if not eintr else ""))
            for e in eintr:
                e.setdefault("fund", "Liste")
                out.append(f"  - {zeile(e)}")
                alle.append((qname, land, e))
            if parser in TEAMSEITEN:
                z, neu, meld = teamseite(qname, parser, par, t, finde_team(daten, gegner) or gegner, jetzt)
                out += z
                hat_ts = True
                for e in neu:
                    # gleicher Spieler mit gleicher Art (fehlt/fraglich/gesperrt …) schon in der Liste dieser Quelle → eine Zeile „Liste + Teamseite“
                    doppelt = next((x for q, _, x in alle if q == qname and x.get("fund") == "Liste" and passt(e["spieler"], x)
                                    and x["status"].split(" (")[0] == e["status"].split(" (")[0]), None)
                    if doppelt:
                        doppelt["fund"] = "Liste + Teamseite"
                    else:
                        alle.append((qname, land, e))
                meldungen += [(qname, m) for m in meld]
            elif land:
                out.append(f"- Teamseite: Für die Quelle „{qname}“ ist keine Teamseite eingerichtet – nur die Liste oben.")
        # seit Version 1.7: Namen, die die Länderquelle (Liste oder Status-Abschnitt der Teamseite) mit einem Status führt
        namen = []
        for q, land, e in alle:
            if land and "kein Ausfall" not in e["status"] and not any(gleich_spieler(e["spieler"], n) for n in namen):
                namen.append(e["spieler"])
        # Spieler, die nur in Meldungen der Teamseite (letzte 7 Tage) genannt sind – für die 7c-Prüfung (Rückkehrer, „angeschlagen“)
        teams = {t_ for g in geladen for t_ in g[1]}
        nur_meld_namen = []
        for _, m in meldungen:
            sp_ = (m.get("spieler") or "").strip()
            if sp_ and sp_ not in teams and not any(gleich_spieler(sp_, n) for n in namen + nur_meld_namen):
                nur_meld_namen.append(sp_)
        SAMMLER[label] = dict(land=any(g[3] and finde_team(g[1], team) for g in geladen), namen=namen, meldung=nur_meld_namen)
        if not gefunden:
            out.append("- **Abgleich nicht möglich: Keine Zweitquelle hat dieses Team geliefert – Merkmal 14: „nicht verfügbar“.**")
            continue
        if not sm_namen:
            out.append("- Abgleich: keine Sports-Mole-Namen übergeben (--spieler-…) – nur Listen" + (" und Teamseiten." if hat_ts else "."))
            continue
        best, nur_meld, nur_sm, nur_sammel, benutzt = [], [], [], [], set()
        for n in sm_namen:
            tr = [(q, land, e) for q, land, e in alle if passt(n, e)]
            for x in tr:
                benutzt.add(id(x[2]))
            ml = [(q, m) for q, m in meldungen if (m["spieler"] and gleich_spieler(n, m["spieler"])) or in_text(n, m["text"])]
            mtext = "; ".join(f"{q}, Teamseite, Meldung: „{m['text']}“ ({m['alter']})" for q, m in ml[:3]) \
                    + (f"; +{len(ml) - 3} weitere Meldung(en), siehe Block Teamseite" if len(ml) > 3 else "") + " – Status aus dem Wortlaut lesen"
            if tr and not any(land for _, land, _ in tr):
                # nur die Sammelseite führt den Namen – kein Beleg (Regel 7e), darum nicht unter „bestätigt“
                nur_sammel.append(f"{n} ({'; '.join(kurz(q, e) for q, _, e in tr)}" + (f"; {mtext}" if ml else "") + ")")
            elif tr:
                best.append(f"{n} ({'; '.join(kurz(q, e) for q, _, e in tr)}" + (f"; {mtext}" if ml else "") + ")")
            elif ml:
                nur_meld.append(f"{n} ({mtext})")
            else:
                nur_sm.append(n)
        nur_zq = {}
        for q, land, e in alle:
            if id(e) not in benutzt and "kein Ausfall" not in e["status"]:
                schluessel = next((k for k in nur_zq if passt(k, e)), e["spieler"])
                nur_zq.setdefault(schluessel, []).append(kurz(q, e))
        out.append(f"- **Abgleich mit den Sports-Mole-Teamnews ({len(sm_namen)} Namen):**")
        out.append("  - bestätigt: " + ("; ".join(best) or "–"))
        if meldungen:
            out.append("  - nur über Meldung der Teamseite (Text, kein Status): " + ("; ".join(nur_meld) or "–"))
        if nur_sammel:
            out.append("  - nur Sports Mole und Sammelseite (Sammelseite ist kein Beleg – gilt als nicht bestätigt): " + "; ".join(nur_sammel))
        out.append("  - nur Sports Mole: " + (", ".join(nur_sm) or "–"))
        out.append("  - nur Zweitquelle: " + ("; ".join(f"{k} ({' | '.join(v)})" for k, v in nur_zq.items()) or "–"))
    out.append("\n_Seit Version 1.7 entscheidet in Ligen mit Länderquelle die Länderquelle allein (Liste, Status-Abschnitt der Teamseite, "
               "jüngste eindeutige Meldung); der Abgleich mit Sports-Mole-Namen unten gilt nur im Weg mit Vorschau-Text._")
    out.append("_„bestätigt“ heißt hier nur: Der Name steht bei Sports Mole und in einer Liste oder auf einer Teamseite (Fundstelle steht dabei). "
               "Als bestätigt nach Regel 7e gilt ein Spieler nur, wenn ihn Sports Mole und die **Länderquelle** führen (Sammelseite allein ist "
               "kein Beleg); Status (bei Unterschied der schwächere) und „seit wann“ trägt der Bearbeiter ein. Eine Meldung (Schlagzeile, "
               "Ereignis) ist Text und kein Status – der Wortlaut entscheidet; das Werkzeug bewertet nichts._")
    return out


def main():
    a = sys.argv[1:]
    opt = {"--spieler-heim": "", "--spieler-gast": ""}
    pos = []
    i = 0
    while i < len(a):
        if a[i] in opt:
            opt[a[i]] = a[i + 1]
            i += 2
        else:
            pos.append(a[i])
            i += 1
    if len(pos) != 3:
        sys.exit(__doc__)
    sp = lambda s: [x.strip() for x in s.split(",") if x.strip()]
    print("\n".join(bericht(pos[0], pos[1], pos[2], sp(opt["--spieler-heim"]), sp(opt["--spieler-gast"]))))


if __name__ == "__main__":
    main()
