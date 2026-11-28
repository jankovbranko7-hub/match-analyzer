#!/usr/bin/env python3
"""Merkmal 16 „Ballbesitz-Duell“ (Sports-Mole-Check 1.6, seit 29.11.2026) – reines Beobachtungsmerkmal.

Zählt den mittleren Ballbesitz beider Teams in der laufenden Liga-Saison (alle ausgetragenen Ligaspiele laut FootyStats) und
die Summe. „Ballbesitz-Duell: ja“ ab einer Summe von 112 % (oberste 10 % der Paarungen 2022/23–2024/25, siehe
`tipps/sportsmole/verbesserungssuche-2026-11-28.md`, Kurzfassung 8). **Ohne Einfluss auf den Tipp:** Claude ruft das Werkzeug
erst NACH der Kontrolle auf und trägt die Zeile in die Merkmale ein; Bearbeiter und Prüfer bekommen sie nicht (kein Anker).
Im Europapokal: mit der Heimliga-Saison je Team aufrufen ist nicht vorgesehen – dort „nicht erhoben“.

Aufruf (aus dem Repo-Wurzelordner):
  python3 -I werkzeuge/ballbesitz.py <FS-Saison> "<FS-Heim>" "<FS-Gast>"
"""
import os
import sys

S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, S)
import datenblatt as db  # noqa: E402

SCHWELLE = 112.0


def main():
    a = sys.argv[1:]
    if len(a) != 3:
        sys.exit(__doc__)
    sid = int(a[0])
    if sid in db.EUROPAPOKAL:
        sys.exit("Europapokal: Merkmal 16 „nicht erhoben“ (Saisonwerte verschiedener Ligen sind nicht vergleichbar).")
    ms = db.get("league-matches", season_id=sid, max_per_page=1000)["data"]
    th, nh = db.finde_team(ms, a[1])
    tg, ng = db.finde_team(ms, a[2])
    w = db.chancen_werte(ms)
    ph, pg = w.get(th, {}).get("poss"), w.get(tg, {}).get("poss")
    if ph is None or pg is None:
        print(f"Ballbesitz-Duell: nicht erhoben (Ballbesitz für {nh if ph is None else ng} nicht in der Quelle)")
        return
    su = ph + pg
    print(f"Ballbesitz-Duell: {'ja' if su >= SCHWELLE else 'nein'} (Summe {su:.1f} %; {nh} {ph:.1f} % aus {w[th]['n']} Sp, "
          f"{ng} {pg:.1f} % aus {w[tg]['n']} Sp; Schwelle {SCHWELLE:.0f} %)")


if __name__ == "__main__":
    main()
