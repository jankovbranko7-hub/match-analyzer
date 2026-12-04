#!/usr/bin/env python3
"""System Z – Faktenblatt für den Prüfer: je Spiel mit „Spielen: ja“ die Dinge, die das Rechenprogramm nicht sieht.

  python3 -I werkzeuge/z_pruefung.py --cache DIR [--tag JJJJ-MM-TT] [--tage N]

Nur Sportmonks und FootyStats. Gibt Fakten aus, kein Urteil – das Veto gibt der Prüfer (`.claude/agents/z-pruefer.md`) nach der
festen Liste in `SYSTEM-Z.md`. Nationale Pokalspiele liefert keine der beiden Quellen; ein Trainerwechsel ist erst nach dem ersten
Spiel des neuen Trainers sichtbar.
"""
import argparse
import datetime
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h_daten as hd  # noqa: E402
import z_ausfall as za  # noqa: E402
import z_modell as zm  # noqa: E402
import z_sportmonks as zs  # noqa: E402
import z_tag as zt  # noqa: E402

UEFA = ("Europe UEFA Champions League", "Europe UEFA Europa League", "Europe UEFA Europa Conference League")
P = print


def europa(cache):
    out = []
    for l in json.load(open(os.path.join(cache, "league-list.json")))["data"]:
        if l["name"] in UEFA:
            for x in l["season"]:
                if str(x["year"]) in ("2026", "20262027"):
                    if not hd.hole(x["id"], cache, True):
                        P(f"WARNUNG: {l['name']} nicht abrufbar – Europapokal-Prüfung unvollständig")
                        continue
                    for m in json.load(open(os.path.join(cache, f"e_{x['id']}.json"))):
                        m["wb"] = l["name"].replace("Europe UEFA ", "")
                        out.append(m)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--tag")
    ap.add_argument("--tage", type=int, default=1)
    arg = ap.parse_args()
    zt.auffrischen(arg.cache)
    buch = [json.loads(z) for z in open(zt.BUCH)]
    tag = datetime.date.fromisoformat(arg.tag) if arg.tag else datetime.datetime.now(zt.BERLIN).date()
    tage = {tag + datetime.timedelta(days=d) for d in range(arg.tage)}
    wahl = [z for z in buch if z["spielen"] and "ergebnis" not in z
            and datetime.datetime.fromtimestamp(z["anstoss"], zt.BERLIN).date() in tage]
    alle = zm.lade5(arg.cache, mit_offenen=True)
    nach_id = {m["id"]: m for m in alle}
    eu = europa(arg.cache)
    sm = zs.lade(arg.cache)
    P(f"System Z – Faktenblatt für den Prüfer, Stand {datetime.datetime.now(zt.BERLIN):%d.%m.%Y %H:%M} – {len(wahl)} Spiele mit „Spielen: ja“")
    for z in sorted(wahl, key=lambda z: z["anstoss"]):
        an = datetime.datetime.fromtimestamp(z["anstoss"], zt.BERLIN)
        P(f"\n### id {z['id']} · {zt.WT[an.weekday()]} {an:%d.%m. %H:%M} · {z['liga']} · {z['heim']} – {z['gast']} · Tipp: {z['tipp']}")
        m = nach_id.get(z["id"])
        # 1) Daten
        if m is None:
            P("  1 Daten: Spiel bei FootyStats NICHT MEHR als offenes Spiel der fünf Ligen vorhanden (verlegt/abgesagt/schon gespielt?)")
            continue
        versch = (m["date_unix"] - z["anstoss"]) / 60
        P(f"  1 Daten: FootyStats-Status {m['status']}; Anstoß laut FootyStats {'unverändert' if versch == 0 else f'UM {versch:+.0f} MINUTEN VERSCHOBEN'}")
        q = zm.quoten(m)[zm.MAERKTE.index(z["tipp"])][0]
        P(f"    Quote für den Tipp: {'FEHLT' if q != q else f'{q:.2f}'} (im Tippbuch: {z['quote']})")
        kand = [x for x in sm.get(z["liga"], []) if x["zeit"] and abs(x["zeit"] - m["date_unix"]) <= 36 * 3600]
        zu = za.zuordnen(kand, [m])
        x = next((k for k in kand if k["id"] in zu), None)
        if x is None:
            P("    Sportmonks: KEIN passendes Spiel gefunden (±3 Stunden) – Zuordnung prüfen")
        else:
            P(f"    Sportmonks: „{x['heim']} – {x['gast']}“, Anstoß-Abweichung {(x['zeit'] - m['date_unix']) / 60:+.0f} Minuten")
        for seite, tid, name in (("Heim", m["homeID"], m["home_name"]), ("Gast", m["awayID"], m["away_name"])):
            liga = [s for s in alle if s["liga"] == m["liga"] and s["status"] == "complete" and tid in (s["homeID"], s["awayID"])]
            sais = [s for s in liga if s["saison"] == m["saison"]]
            # 2) Europapokal
            davor = [e for e in eu if tid in (e["homeID"], e["awayID"]) and e["date_unix"] < m["date_unix"]]
            danach = [e for e in eu if tid in (e["homeID"], e["awayID"]) and e["date_unix"] > m["date_unix"]]
            txt = "kein Europapokal-Spiel in dieser Saison"
            if davor:
                e = max(davor, key=lambda e: e["date_unix"])
                txt = (f"letztes Europapokal-Spiel {(m['date_unix'] - e['date_unix']) / 86400:.1f} Tage vor dem Anstoß "
                       f"({e['wb']}, {e['home_name']} – {e['away_name']}, {datetime.datetime.fromtimestamp(e['date_unix'], zt.BERLIN):%d.%m.})")
            if danach:
                e = min(danach, key=lambda e: e["date_unix"])
                txt += f"; nächstes {(e['date_unix'] - m['date_unix']) / 86400:.1f} Tage danach"
            letzt = max((s["date_unix"] for s in liga), default=None)
            P(f"  {seite} {name}:")
            P(f"    2 Europapokal: {txt}; letztes Ligaspiel vor {'–' if letzt is None else f'{(m["date_unix"] - letzt) / 86400:.1f}'} Tagen")
            # 3) Trainer
            tr = [(s["date_unix"], s["coach_a_ID"] if s["homeID"] == tid else s["coach_b_ID"]) for s in liga[-6:]]
            tr = [(d, c) for d, c in tr if c and c > 0]
            if len(tr) < 2:
                P("    3 Trainer: keine Trainerdaten")
            else:
                wechsel = next((d for (d0, c0), (d, c) in zip(tr, tr[1:]) if c != c0 and c == tr[-1][1]), None)
                if tr[-1][1] == tr[0][1] or wechsel is None:
                    P(f"    3 Trainer: in den letzten {len(tr)} Ligaspielen derselbe (ein Wechsel NACH dem letzten Spiel ist in den Daten nicht sichtbar)")
                else:
                    P(f"    3 Trainer: WECHSEL – erstes Ligaspiel des neuen Trainers vor {(m['date_unix'] - wechsel) / 86400:.1f} Tagen")
            # 4) Datenmenge
            P(f"    4 Daten in dieser Liga: {len(liga)} Ligaspiele im Bestand, davon {len(sais)} in dieser Saison")
            # 5) Startelf
            se = z.get("startelf")
            if not se:
                P("    5 Startelf: noch nicht bestätigt (erst rund eine Stunde vor Anstoß prüfbar)")
            else:
                s = "h" if seite == "Heim" else "a"
                gel = set((z.get("ausfaelle") or {}).get(s, []))
                ung = [p for p in se["fehlt"][s] if p not in gel]
                P(f"    5 Startelf (Stand {se['stand']}): {len(se['fehlt'][s])} Stammspieler nicht im Kader, davon {len(ung)} NICHT in der Ausfallliste")


if __name__ == "__main__":
    main()
