#!/usr/bin/env python3
"""Merkmal 20 „Quote“ (Sports-Mole-Check 1.7.1, seit 30.11.2026, Wunsch des Nutzers) – nur zum Messen.

Holt für ein Spiel die Quote des fertigen Tipps aus FootyStats (`match`): die FootyStats-Quote (Felder `odds_*`), aus dem
Quotenvergleich (`odds_comparison`) den besten Preis mit Anbieter und das Mittel aller Anbieter, dazu die Wahrscheinlichkeit, die
der Markt dem Tipp gibt (FS-Quoten ohne Marge, Potenz-Umrechnung wie in System C).

**Ohne Einfluss auf den Tipp:** Claude ruft das Werkzeug erst NACH Stufe 1 und Stufe 3 auf, wenn Tipp, Kennzeichnung und
„Spielen“ feststehen, und trägt die Zeile ans Ende der Merkmale-Zeile ein. Bearbeiter und Prüfer rufen es nicht auf und bekommen
die Zeile nicht (kein Anker). Vor dem Anstoß aufrufen: Nach dem Anstoß führt FootyStats den Schlusskurs, nicht mehr den Preis zum
Zeitpunkt des Tipps – das Werkzeug gibt dann „nicht erhoben (nach Anstoß)“ aus (mit `--auch-nach-anstoss` trotzdem die Zahlen,
gekennzeichnet als Schlusskurs).

Aufruf (aus dem Repo-Wurzelordner):
  python3 -I werkzeuge/quote.py <match_id> "<Markt>" [--auch-nach-anstoss]
Markt: Heimsieg | Auswärtssieg | Beide treffen – Ja | Beide treffen – Nein | Über 2,5 | Unter 2,5
"""
import json
import os
import subprocess
import sys
import time

S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, S)
import c_modell as cm  # noqa: E402

# Markt -> (Gruppe im Quotenvergleich, Auswahl, Marktgruppe für „ohne Marge“)
VERGLEICH = {
    "Heimsieg": ("FT Result", "Home", ("Heimsieg", "Remis", "Auswärtssieg")),
    "Auswärtssieg": ("FT Result", "Away", ("Heimsieg", "Remis", "Auswärtssieg")),
    "Über 2,5": ("Goals Over/Under", "Over 2.5", ("Über 2,5", "Unter 2,5")),
    "Unter 2,5": ("Goals Over/Under", "Under 2.5", ("Über 2,5", "Unter 2,5")),
    "Beide treffen – Ja": ("Both Teams To Score", "Yes", ("Beide treffen – Ja", "Beide treffen – Nein")),
    "Beide treffen – Nein": ("Both Teams To Score", "No", ("Beide treffen – Ja", "Beide treffen – Nein")),
}


def zahl(x):
    try:
        v = float(x)
        return v if v > 1 else None
    except (TypeError, ValueError):
        return None


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    spaet = "--auch-nach-anstoss" in sys.argv
    if len(a) != 2 or a[1] not in VERGLEICH:
        sys.exit(__doc__)
    mid, markt = a
    out = subprocess.run([S + "/fs.sh", "match", f"match_id={mid}"], capture_output=True, text=True).stdout
    if "__HTTP 200" not in out:
        print(f"(20) Quote: nicht erhoben (FootyStats antwortet nicht: {out[out.rfind('__HTTP'):].strip() or 'keine Antwort'})")
        return
    d = json.loads(out[:out.rfind("__HTTP")]).get("data") or {}
    paarung = f"{d.get('home_name')} – {d.get('away_name')}"
    anstoss = d.get("date_unix") or 0
    os.environ["TZ"] = "Europe/Berlin"
    time.tzset()
    jetzt = time.time()
    nach = d.get("status") == "complete" or (anstoss and jetzt >= anstoss)
    print(f"Spiel {mid}: {paarung} · Anstoß {time.strftime('%d.%m. %H:%M', time.localtime(anstoss))} · Tipp: {markt}", file=sys.stderr)
    if nach and not spaet:
        print("(20) Quote: nicht erhoben (nach Anstoß)")
        return
    gruppe, wahl, namen = VERGLEICH[markt]
    q = {name: (d.get(feld) or 0) for name, feld in cm.QUOTENFELD.items()}
    fs = zahl(q.get(markt))
    p = cm.ohne_marge(q, namen)
    vergleich = ((d.get("odds_comparison") or {}).get(gruppe) or {}).get(wahl) or {}
    preise = sorted(((zahl(v), k) for k, v in vergleich.items() if zahl(v)), reverse=True)
    if not fs and not preise:
        print("(20) Quote: nicht erhoben (keine Quote in der Quelle)")
        return
    teile = [f"FS {fs:.2f}" if fs else "FS –"]
    if preise:
        teile.append(f"bester Preis {preise[0][0]:.2f} bei {preise[0][1]}")
        teile.append(f"Mittel {sum(x for x, _ in preise) / len(preise):.2f} aus {len(preise)} Anbietern")
    else:
        teile.append("kein Quotenvergleich in der Quelle")
    teile.append(f"Markt {100 * p[markt]:.0f} %" if p else "Markt –")
    teile.append(("Schlusskurs, abgerufen " if nach else "Stand ") + time.strftime("%d.%m. %H:%M", time.localtime(jetzt)))
    print("(20) Quote: " + " · ".join(teile))


if __name__ == "__main__":
    main()
