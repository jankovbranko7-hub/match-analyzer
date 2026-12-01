#!/usr/bin/env python3
"""BTTS-Profil – Spiele finden, die so aufgebaut sind wie im FootyStats-Text „Betting on BTTS“ (Wunsch des Nutzers vom
01.12.2026: „du könntest das so aufbauen und genau die Spiele finden, die so aufgebaut sind, wie es hier steht“).

Der Text nennt eine Prüffolge für „Beide treffen – Ja“. Hier Punkt für Punkt, jeweils mit der Zahl aus dem Text – wo der Text
keine Zahl nennt, mit einer festen, die seinem Beispiel folgt (in Klammern vermerkt):

  Gast kann auswärts bestehen
    1  Gast holt auswärts mindestens so viele Punkte je Spiel wie der Liga-Schnitt der Gäste („average or above average away record“)
    2  Gast trifft auswärts in mindestens 80 % seiner Spiele (Beispiel im Text: in jedem)
    3  Gast schießt auswärts mehr Tore je Spiel als der Liga-Schnitt der Gäste (Beispiel: 2,20)
  Beide kassieren
    4  Heimteam kassiert daheim mindestens 1,50 Tore je Spiel („I personally look for ~1.50 goals conceded“)
    5  Gast kassiert auswärts mindestens 1,50 Tore je Spiel („For both sides …“)
  Heimteam trifft
    6  Heimteam bleibt daheim in höchstens 20 % seiner Spiele ohne Tor (Beispiel: 10 %)
  Form
    7  Heimteam traf in mindestens 4 der letzten 5 Heimspiele (Beispiel: 4 von 5)
    8  Gast traf in mindestens 4 der letzten 5 Auswärtsspiele (Beispiel: in jedem)
  Vorab-Werte und Quote
    9  BTTS-Rang mindestens 65 % (Mittel aus „beide treffen“ in den Heimspielen des Heimteams und den Auswärtsspielen des Gastes)
   10  Über-2,5-Rang mindestens 65 % (ebenso)
   11  Quote „Beide treffen – Ja“ mindestens 1,80

Alle Werte nur aus Ligaspielen der laufenden Saison vor dem Spiel; je Team mindestens 5 Spiele am Spielort.

Aufruf:  python3 -I werkzeuge/btts_profil.py liste --cache <Ordner> [--tage 3] [--ab 9]     (Spiele der nächsten Tage)
         python3 -I werkzeuge/btts_profil.py rueckblick --cache <Ordner>                    (wie solche Spiele bisher ausgingen)
Cache: `h_daten.py holen --cache <Ordner>`. Keine Regel eines Systems; im Sports-Mole-Check bleibt „Beide treffen“ Beobachtung.
"""
import argparse
import collections
import math
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h_schatten as hs  # noqa: E402

P = print
os.environ["TZ"] = "Europe/Berlin"
time.tzset()
PUNKTE = ("Gast punktet auswärts mindestens wie der Schnitt", "Gast trifft auswärts in ≥ 80 %", "Gast schießt auswärts mehr als der Schnitt",
          "Heim kassiert daheim ≥ 1,50", "Gast kassiert auswärts ≥ 1,50", "Heim daheim höchstens 20 % ohne Tor", "Heim traf in ≥ 4 der letzten 5 Heimspiele",
          "Gast traf in ≥ 4 der letzten 5 Auswärtsspiele", "BTTS-Rang ≥ 65 %", "Über-2,5-Rang ≥ 65 %", "Quote ≥ 1,80")


def zahl(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def pruefe(cache, mit_offenen):
    sp = hs.lade(cache, mit_offenen)
    runden = collections.Counter((m["liga"], m["saison"], m["roundID"]) for m in sp)
    heim, ausw = collections.defaultdict(list), collections.defaultdict(list)       # (liga, saison, team) → [(gf, ga)]
    liga = collections.defaultdict(lambda: [0, 0.0, 0.0])                            # (liga, saison) → [n, Punkte Gäste, Tore Gäste]
    out = []
    for m in sp:
        if runden[(m["liga"], m["saison"], m["roundID"])] < 10:
            continue
        k = (m["liga"], m["saison"])
        hh, aa, L = heim[k + (m["homeID"],)], ausw[k + (m["awayID"],)], liga[k]
        if len(hh) >= 5 and len(aa) >= 5 and L[0] >= 20:
            n_h, n_a = len(hh), len(aa)
            w = dict(ppg_a=sum(3 if f > g else 1 if f == g else 0 for f, g in aa) / n_a, liga_ppg=L[1] / L[0], trifft_a=sum(f > 0 for f, _ in aa) / n_a,
                     tore_a=sum(f for f, _ in aa) / n_a, liga_tore=L[2] / L[0], geg_h=sum(g for _, g in hh) / n_h, geg_a=sum(g for _, g in aa) / n_a,
                     ohne_h=sum(f == 0 for f, _ in hh) / n_h, l5_h=sum(f > 0 for f, _ in hh[-5:]), l5_a=sum(f > 0 for f, _ in aa[-5:]),
                     btts=(sum(f > 0 and g > 0 for f, g in hh) / n_h + sum(f > 0 and g > 0 for f, g in aa) / n_a) / 2,
                     o25=(sum(f + g > 2 for f, g in hh) / n_h + sum(f + g > 2 for f, g in aa) / n_a) / 2,
                     quote=zahl(m.get("odds_btts_yes")), quote_nein=zahl(m.get("odds_btts_no")), n_h=n_h, n_a=n_a)
            ok = (w["ppg_a"] >= w["liga_ppg"], w["trifft_a"] >= 0.80, w["tore_a"] > w["liga_tore"], w["geg_h"] >= 1.50, w["geg_a"] >= 1.50,
                  w["ohne_h"] <= 0.20, w["l5_h"] >= 4, w["l5_a"] >= 4, w["btts"] >= 0.65, w["o25"] >= 0.65, w["quote"] >= 1.80)
            out.append(dict(m=m, w=w, ok=ok, zahl=sum(ok), zahl10=sum(ok[:10])))
        if m["status"] == "complete":
            gh, ga = m["homeGoalCount"], m["awayGoalCount"]
            hh.append((gh, ga))
            aa.append((ga, gh))
            L[0] += 1
            L[1] += 3 if ga > gh else 1 if ga == gh else 0
            L[2] += ga
    return out


def rueckblick(arg):
    Z = [z for z in pruefe(arg.cache, False) if z["w"]["quote"] > 1]

    def kurz(T, mind=30):
        if len(T) < mind:
            return f"zu wenige ({len(T)})"
        y = [float(z["m"]["homeGoalCount"] > 0 and z["m"]["awayGoalCount"] > 0) for z in T]
        r = [z["w"]["quote"] * a - 1 for z, a in zip(T, y)]
        mr = sum(r) / len(r)
        sd = math.sqrt(sum((x - mr) ** 2 for x in r) / len(r)) / math.sqrt(len(r))
        return f"{len(T)} Spiele · beide trafen in {100 * sum(y) / len(y):.1f} % · mittlere Quote {sum(z['w']['quote'] for z in T) / len(T):.2f} · Ertrag je Einsatz {100 * mr:+.1f} % (±{200 * sd:.1f})"
    P("## BTTS-Profil · Rückblick (46 Ligen, 2020/21 bis heute; Spiele mit mindestens 5 Spielen je Team am Spielort)")
    P(f"- alle Spiele: {kurz(Z)}")
    P("\n### Nach Zahl der erfüllten Punkte 1–10 (ohne die Quoten-Bedingung)")
    for n in range(10, 3, -1):
        P(f"- {n} von 10: {kurz([z for z in Z if z['zahl10'] == n])}")
    P("\n### Mit Quoten-Bedingung (Punkt 11: Quote ≥ 1,80)")
    for lab, f in (("alle 11 Punkte", lambda z: z["zahl"] == 11), ("mindestens 10 von 11", lambda z: z["zahl"] >= 10), ("mindestens 9 von 11", lambda z: z["zahl"] >= 9),
                   ("mindestens 8 von 11", lambda z: z["zahl"] >= 8)):
        T = [z for z in Z if f(z)]
        P(f"- {lab}: {kurz(T)} · bis 2024/25: {kurz([z for z in T if z['m']['saison'] <= 4])} · seit 2025/26: {kurz([z for z in T if z['m']['saison'] >= 5])}")
    P("\n### Jeder Punkt für sich (alle Spiele, in denen er erfüllt ist)")
    for i, name in enumerate(PUNKTE):
        P(f"- {i + 1} {name}: {kurz([z for z in Z if z['ok'][i]])}")


def liste(arg):
    subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "h_daten.py"), "holen", "--cache", arg.cache, "--frisch-laufend"],
                   capture_output=True)
    jetzt = time.time()
    Z = [z for z in pruefe(arg.cache, True) if z["m"]["status"] != "complete" and jetzt < z["m"]["date_unix"] <= jetzt + arg.tage * 86400]
    T = sorted([z for z in Z if z["zahl"] >= arg.ab], key=lambda z: (-z["zahl"], z["m"]["date_unix"]))
    P(f"# BTTS-Profil · Spiele der nächsten {arg.tage:g} Tage · erstellt {time.strftime('%d.%m.%Y %H:%M')} (deutsche Zeit)")
    P(f"\nGeprüfte Spiele: {len(Z)} · mit mindestens {arg.ab} von 11 Punkten: {len(T)} · je Zahl: "
      + " · ".join(f"{n}: {sum(z['zahl'] == n for z in Z)}" for n in range(11, 6, -1)))
    for z in T:
        m, w = z["m"], z["w"]
        P(f"\n## {time.strftime('%d.%m. %H:%M', time.localtime(m['date_unix']))} · {m['home_name']} – {m['away_name']} · {m['liga']} · {z['zahl']} von 11")
        P(f"- Gast auswärts ({w['n_a']} Spiele): {w['ppg_a']:.2f} Punkte je Spiel (Schnitt {w['liga_ppg']:.2f}) · trifft in {100 * w['trifft_a']:.0f} % · "
          f"{w['tore_a']:.2f} Tore je Spiel (Schnitt {w['liga_tore']:.2f}) · kassiert {w['geg_a']:.2f}")
        P(f"- Heim daheim ({w['n_h']} Spiele): kassiert {w['geg_h']:.2f} je Spiel · ohne Tor in {100 * w['ohne_h']:.0f} %")
        P(f"- Form: Heim traf in {w['l5_h']} der letzten 5 Heimspiele · Gast in {w['l5_a']} der letzten 5 Auswärtsspiele")
        P(f"- BTTS-Rang {100 * w['btts']:.0f} % · Über-2,5-Rang {100 * w['o25']:.0f} % · Quote Beide treffen – Ja {w['quote']:.2f}" if w["quote"] > 1
          else f"- BTTS-Rang {100 * w['btts']:.0f} % · Über-2,5-Rang {100 * w['o25']:.0f} % · Quote noch nicht im Datensatz")
        fehlt = [f"{i + 1} {PUNKTE[i]}" for i in range(11) if not z["ok"][i]]
        P("- nicht erfüllt: " + ("; ".join(fehlt) if fehlt else "nichts – alle Punkte erfüllt"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("was", choices=("liste", "rueckblick"))
    ap.add_argument("--cache", required=True)
    ap.add_argument("--tage", type=float, default=3)
    ap.add_argument("--ab", type=int, default=9)
    arg = ap.parse_args()
    (liste if arg.was == "liste" else rueckblick)(arg)


if __name__ == "__main__":
    main()
