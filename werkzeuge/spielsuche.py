#!/usr/bin/env python3
"""Spielsuche – eigene Seite nach dem Vorbild von „Match Search“ und „Match Feed“ bei FootyStats (Wunsch des Nutzers vom
01.12.2026): alle Spiele **eines Tages** mit Punkteschnitt, Quoten und Kennzahlen, Filter zum Ein- und Ausschalten,
Sortierung, Formart (Heim/Auswärts oder gesamt) und Teams zum Anheften.

Rechnet je Spiel aus den Ligaspielen der laufenden Saison (FootyStats `league-matches`):
  Punkte je Spiel beider Teams · Anteil der Spiele über 1,5 / 2,5 / 3,5 / 4,5 Tore · Tor in der 1. Halbzeit über 0,5 / 1,5 ·
  Beide treffen · Tore, Karten und Ecken je Spiel · Ecken über 8,5 / 9,5 / 10,5 · Quoten · BTTS-Profil (`btts_profil.py`).
Paar-Werte sind wie bei FootyStats das Mittel beider Teams; „Heim/Auswärts“ nimmt die Heimspiele des Heimteams und die
Auswärtsspiele des Gastes, „gesamt“ alle Saisonspiele beider.

Aufruf:  python3 -I werkzeuge/spielsuche.py --cache <Ordner> --tag <JJJJ-MM-TT oder TT.MM.> --aus <Datei.html> [--news <json>]
Seit 01.12.2026 (Wunsch des Nutzers): keine Mehrtages-Vorschau mehr – der Nutzer schreibt „Spielsuche <Datum>“, die Seite zeigt
genau diesen Tag (deutsche Zeit). Fables Auswahl betrifft nur die sechs Märkte, keine Ecken-Wetten.
Die Seite entsteht aus `werkzeuge/spielsuche_vorlage.html`; veröffentlicht wird sie als Artifact (Adresse in SPIELSUCHE.md).
Keine Tipps, kein Gewinnversprechen – eine Suchhilfe.
"""
import argparse
import collections
import json
import os
import re
import subprocess
import sys
import time

S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, S)
import btts_profil as bp  # noqa: E402
import h_schatten as hs  # noqa: E402

os.environ["TZ"] = "Europe/Berlin"
time.tzset()


def zahl(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return x if x >= 0 else None


def eintrag(m, heim):
    a, b = ("a", "b") if heim else ("b", "a")
    gf, ga = (m["homeGoalCount"], m["awayGoalCount"]) if heim else (m["awayGoalCount"], m["homeGoalCount"])
    hta, htb = zahl(m.get("ht_goals_team_a")), zahl(m.get("ht_goals_team_b"))
    g2a, g2b = zahl(m.get("goals_2hg_team_a")), zahl(m.get("goals_2hg_team_b"))
    ht = hta + htb if None not in (hta, htb, g2a, g2b) and hta + htb + g2a + g2b == gf + ga else None
    ca, cb = zahl(m.get("team_a_corners")), zahl(m.get("team_b_corners"))
    ecken = ca + cb if None not in (ca, cb) and ca + cb > 0 else None
    ka, kb = zahl(m.get("team_a_cards_num")), zahl(m.get("team_b_cards_num"))
    if None in (ka, kb):
        ya, yb, ra, rb = (zahl(m.get(f"team_{s}_{k}")) for k in ("yellow_cards", "red_cards") for s in "ab")
        ka, kb = (ya + ra, yb + rb) if None not in (ya, yb, ra, rb) else (None, None)
    xf, xa = zahl(m.get(f"team_{a}_xg")) or 0, zahl(m.get(f"team_{b}_xg")) or 0
    return dict(heim=heim, gf=gf, ga=ga, ht=ht, ecken=ecken, karten=(ka + kb) if None not in (ka, kb) else None, xf=xf, xa=xa)


def auswahl(m, H, A, profil):
    """Fables Auswahl – nur aus den sechs Märkten (Heimsieg, Auswärtssieg, Beide treffen Ja/Nein, Über/Unter 2,5; Wunsch des
    Nutzers vom 01.12.2026: keine Ecken-Wetten). Ausgewählt wird, was in den Prüfungen an alten Spielen etwa bei null lag statt
    4 bis 11 % im Minus: Heimsieg des klaren Favoriten und „Beide treffen – Ja“ bei vollem BTTS-Profil. Für die anderen vier
    Märkte gibt es bisher kein Merkmal, das hielt – sie erscheinen deshalb nicht. Beim Heimsieg muss auch der Markt das Heimteam
    vorn sehen – wo Zahlen und Quote auseinanderliegen, hatte bisher die Quote recht."""
    out = []
    de = lambda x, f="{:.2f}": f.format(x).replace(".", ",")  # noqa: E731
    mit = lambda l, f: sum(f(x) for x in l) / len(l)  # noqa: E731
    pk = lambda l: mit(l, lambda x: 3 if x["gf"] > x["ga"] else 1 if x["gf"] == x["ga"] else 0)  # noqa: E731
    hh, aa = [x for x in H if x["heim"]], [x for x in A if not x["heim"]]
    Hx, Ax = [x for x in H if x["xf"] > 0 and x["xa"] > 0], [x for x in A if x["xf"] > 0 and x["xa"] > 0]
    q1, q2 = zahl(m.get("odds_ft_1")) or 0, zahl(m.get("odds_ft_2")) or 0
    if len(hh) >= 5 and len(aa) >= 5 and len(Hx) >= 5 and len(Ax) >= 5 and 1 < q1 < q2:
        d = (pk(H) - pk(A), mit(Hx, lambda x: x["xf"] - x["xa"]) - mit(Ax, lambda x: x["xf"] - x["xa"]),
             mit(H, lambda x: x["gf"] - x["ga"]) - mit(A, lambda x: x["gf"] - x["ga"]))
        if all(x >= 0.5 for x in d) and pk(hh) - pk(aa) > -0.5:
            out.append(dict(art="Heimsieg", text=f"Klarer Favorit daheim: je Spiel {de(d[0], '{:+.2f}')} Punkte, {de(d[1], '{:+.2f}')} xG-Differenz und "
                            f"{de(d[2], '{:+.2f}')} Tordifferenz mehr als der Gast. Solche Heimteams gewannen bisher in rund 73 % der Spiele."))
    if profil is not None and profil >= 9:
        out.append(dict(art="Beide treffen – Ja", text=f"BTTS-Profil {profil} von 11. Bei 9 oder mehr Punkten trafen bisher in rund 61 bis 66 % der Spiele beide."))
    return out


def team(l):
    """Kennzahlen eines Teams aus einer Liste seiner Spiele; None, wenn weniger als 3."""
    if len(l) < 3:
        return None
    n = len(l)
    ant = lambda f, basis=None: 100 * sum(1 for x in (basis or l) if f(x)) / len(basis or l)  # noqa: E731
    hz, ec, ka = [x for x in l if x["ht"] is not None], [x for x in l if x["ecken"] is not None], [x for x in l if x["karten"] is not None]
    t = dict(n=n, ppg=sum(3 if x["gf"] > x["ga"] else 1 if x["gf"] == x["ga"] else 0 for x in l) / n, avg=sum(x["gf"] + x["ga"] for x in l) / n,
             btts=ant(lambda x: x["gf"] > 0 and x["ga"] > 0))
    for k, s in (("o15", 1.5), ("o25", 2.5), ("o35", 3.5), ("o45", 4.5)):
        t[k] = ant(lambda x, s=s: x["gf"] + x["ga"] > s)
    t["fh05"] = ant(lambda x: x["ht"] > 0.5, hz) if len(hz) >= 3 else None
    t["fh15"] = ant(lambda x: x["ht"] > 1.5, hz) if len(hz) >= 3 else None
    t["corners"] = sum(x["ecken"] for x in ec) / len(ec) if len(ec) >= 3 else None
    for k, s in (("c85", 8.5), ("c95", 9.5), ("c105", 10.5)):
        t[k] = ant(lambda x, s=s: x["ecken"] > s, ec) if len(ec) >= 3 else None
    t["cards"] = sum(x["karten"] for x in ka) / len(ka) if len(ka) >= 3 else None
    return t


def paar(th, ta):
    if th is None or ta is None:
        return None
    out = dict(ppgH=round(th["ppg"], 2), ppgA=round(ta["ppg"], 2), nH=th["n"], nA=ta["n"])
    for k in ("avg", "btts", "o15", "o25", "o35", "o45", "fh05", "fh15", "corners", "c85", "c95", "c105", "cards"):
        out[k] = round((th[k] + ta[k]) / 2, 2 if k in ("avg", "corners", "cards") else 0) if th[k] is not None and ta[k] is not None else None
    return out


def tag_iso(text):
    """„02.12.“, „2.12.2026“ oder „2026-12-02“ → „2026-12-02“; ohne Angabe heute (deutsche Zeit)."""
    text = (text or "").strip()
    if not text or text.lower() == "heute":
        return time.strftime("%Y-%m-%d")
    if text.lower() == "morgen":
        return time.strftime("%Y-%m-%d", time.localtime(time.time() + 86400))
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", text)
    if m:
        return f"{int(m[1]):04d}-{int(m[2]):02d}-{int(m[3]):02d}"
    m = re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.?(\d{2,4})?", text)
    if not m:
        raise SystemExit(f"Datum nicht lesbar: {text!r} – erwartet TT.MM. oder JJJJ-MM-TT")
    jahr = int(m[3]) if m[3] else time.localtime().tm_year
    jahr += 2000 if jahr < 100 else 0
    if not m[3] and (int(m[2]), int(m[1])) < (time.localtime().tm_mon - 6, 0):          # Januar-Datum im Dezember geschrieben → nächstes Jahr
        jahr += 1
    return f"{jahr:04d}-{int(m[2]):02d}-{int(m[1]):02d}"


def sammle(cache, tag, abruf=True):
    """Alle noch nicht beendeten Spiele eines Tages (JJJJ-MM-TT, deutsche Zeit) mit Kennzahlen und Fables Auswahl."""
    if abruf:
        subprocess.run([sys.executable, "-I", os.path.join(S, "h_daten.py"), "holen", "--cache", cache, "--frisch-laufend"], capture_output=True)
    sp = hs.lade(cache, mit_offenen=True)
    profil = {z["m"]["id"]: z["zahl"] for z in bp.pruefe(cache, True)}
    hist = collections.defaultdict(list)
    out = []
    for m in sp:
        k = (m["liga"], m["saison"])
        H, A = hist[k + (m["homeID"],)], hist[k + (m["awayID"],)]
        if m["status"] != "complete":
            if time.strftime("%Y-%m-%d", time.localtime(m["date_unix"])) == tag:
                q = lambda f: (lambda v: round(v, 2) if v and v > 1 else None)(zahl(m.get(f)))  # noqa: E731
                out.append(dict(id=m["id"], t=int(m["date_unix"]), liga=m["liga"], h=m["home_name"], a=m["away_name"],
                                q=dict(q1=q("odds_ft_1"), qx=q("odds_ft_x"), q2=q("odds_ft_2"), qo25=q("odds_ft_over25"), qu25=q("odds_ft_under25"),
                                       qbtts=q("odds_btts_yes"), qc95=q("odds_corners_over_95")),
                                ort=paar(team([x for x in H if x["heim"]]), team([x for x in A if not x["heim"]])), ges=paar(team(H), team(A)),
                                prof=profil.get(m["id"]), pick=auswahl(m, H, A, profil.get(m["id"]))))
            continue
        H.append(eintrag(m, True))
        A.append(eintrag(m, False))
    out.sort(key=lambda z: (z["t"], z["liga"], z["h"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--tag", default="", help="Tag der Spiele: TT.MM., JJJJ-MM-TT, heute, morgen (Vorgabe: heute)")
    ap.add_argument("--aus", required=True)
    ap.add_argument("--ohne-abruf", action="store_true")
    ap.add_argument("--news", default="", help="JSON mit dem Teamnews-Urteil je Spiel (auswahl_news.py; Urteil schreibt Claude)")
    arg = ap.parse_args()
    tag = tag_iso(arg.tag)
    out = sammle(arg.cache, tag, not arg.ohne_abruf)
    if arg.news and os.path.exists(arg.news):
        news = json.load(open(arg.news))
        for z in out:
            n = news.get(str(z["id"]))
            if n and z["pick"]:
                z["news"] = n
                if n.get("urteil") == "gestrichen":       # der Tipp fällt aus der Auswahl; der Vermerk bleibt am Spiel stehen
                    z["pick"] = []
    wt = ("Mo.", "Di.", "Mi.", "Do.", "Fr.", "Sa.", "So.")[time.strptime(tag, "%Y-%m-%d").tm_wday]
    meta = dict(stand=time.strftime("%d.%m.%Y %H:%M"), tag=f"{wt}, {tag[8:]}.{tag[5:7]}.{tag[:4]}", spiele=len(out), ligen=len({z["liga"] for z in out}),
                auswahl=sum(1 for z in out if z["pick"]))
    seite = open(os.path.join(S, "spielsuche_vorlage.html"), encoding="utf-8").read()
    seite = seite.replace("/*DATEN*/[]", json.dumps(out, ensure_ascii=False, separators=(",", ":"))).replace("/*META*/{}", json.dumps(meta, ensure_ascii=False))
    open(arg.aus, "w", encoding="utf-8").write(seite)
    for z in out:
        for pck in z["pick"]:
            print(f"AUSWAHL {time.strftime('%d.%m. %H:%M', time.localtime(z['t']))} · {z['h']} – {z['a']} · {z['liga']} · {pck['art']} · {pck['text']} · Quoten {z['q']}"
                  + (f" · Teamnews: {z['news']['urteil']}" if z.get("news") else ""))
    print(f"{meta['tag']} · {len(out)} Spiele aus {meta['ligen']} Ligen · Stand {meta['stand']} · {len(seite) // 1024} KB → {arg.aus}")


if __name__ == "__main__":
    main()
