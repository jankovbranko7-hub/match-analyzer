#!/usr/bin/env python3
"""Prüft, dass die Kurzregeln der Bearbeiter zur Regeldatei passen (Sparplan 2, seit 29.11.2026).

`REGELN-KURZ.md` ist eine zweite Fassung der Regeln – sie darf nie hinter `SPORTSMOLE-CHECK.md` zurückbleiben. Das Werkzeug prüft:
  1. dieselbe Versionsnummer in Regeldatei, Kurzregeln, Vorlage, Musterfällen, Kurz-Fehlerprotokoll und beiden Agenten-Aufträgen;
  2. jeder feste Begriff der Regeldatei (feste Sätze, Regelnummern, Ausschlüsse) steht auch in den Kurzregeln;
  3. die Kurzregeln sind nicht älter als die letzte Änderung der Regeldatei (laut Git).
Es ersetzt kein Gegenlesen: Nach jeder Regeländerung liest Claude den geänderten Schritt in beiden Dateien nebeneinander.

Aufruf (aus dem Repo-Wurzelordner):  python3 -I werkzeuge/regelcheck.py      Rückgabewert 1 bei einer Abweichung.
"""
import os
import re
import subprocess
import sys

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BEGRIFFE = ["keine Richtung (1.6)", "klarer Favorit", "ausgeglichen", "nicht eindeutig", "zeigt zu: Heim / Gast / keinem",
            "xG-Differenz", "Tordifferenz", "Gegnerstärke", "Spielort", "Beide treffen – Ja ist nicht erlaubt",
            "unterklassige", "T1", "T2", "T3", "vielen Chancen", "wenigen Chancen", "trifft nicht", "Liga-Schnitt",
            "weniger als 5 Spiele", "Position nicht in der Quelle", "nicht neu – keine Richtung", "nicht bestätigt – keine Richtung",
            "Rang 3 – kein Grund (1.6)", "feste", "3 oder mehr Tore", "dreht den Tipp: ja/nein", "Vorrang Sieg-Markt",
            "Teamnews-Seite", "Zahlen-Seite", "woandershin", "den Tipp nicht dreht", "Spielen: ja", "Spielen: nein – nur Beobachtung",
            "Teamnews nicht bestätigt", "Liste und Teamseite derselben Länderquelle zählen gleich", "Meldungen sind Text",
            "Sammelseite", "Europapokal", "Schattentipp", "Kennzeichnung nach 1.5", "Alte Gründe", "Ballbesitz", "We say",
            "Direktvergleich", "Mittelfeld", "Originalwort", "Länderquelle allein", "nicht erhoben", "UNVOLLSTÄNDIG", "--mit-vorschau",
            "Rückkehrer", "Teamnews unklar", "on the injury list", "has not played since", "Vorschau-Text gelesen", "fitness test", "serving a ban", "Aufbautraining", "Apercibidos",
            # seit 1.7.1 (30.11.2026)
            "confirmed absentees", "is unavailable", "questionable", "auf der Bank", "letzten 6 aller Wettbewerbe", "am Schnitt genügt",
            # seit 1.7.2 (30.11.2026)
            "Spielen: nein – nur Beobachtung (Beide treffen – Ja)",
            # seit 1.7.3 (30.11.2026)
            "Spielen: nein – nur Beobachtung (Beide treffen – Nein)"]


def lies(name):
    return open(os.path.join(W, name)).read()


def version(text):
    m = re.search(r"Version (\d+\.\d+(?:\.\d+)?)", text[:600])
    return m.group(1) if m else None


def letzte_aenderung(name):
    p = subprocess.run(["git", "log", "-1", "--format=%ct", "--", name], capture_output=True, text=True, cwd=W)
    return int(p.stdout.strip() or 0)


def main():
    fehler = []
    regel, kurz = lies("SPORTSMOLE-CHECK.md"), lies("REGELN-KURZ.md")
    v = version(regel)
    print(f"Regeldatei: Version {v}")
    for name in ("REGELN-KURZ.md", "VORLAGE-ABSCHNITT.md", "MUSTERFAELLE.md", "FEHLERPROTOKOLL-KURZ.md",
                 ".claude/agents/bearbeiter.md", ".claude/agents/pruefer.md"):
        t = lies(name)
        vv = version(t) or (v if f"Version {v}" in t else None)
        print(f"  {name}: Version {vv}")
        if vv != v:
            fehler.append(f"{name} nennt Version {vv}, die Regeldatei {v}")
    norm = lambda s: re.sub(r"\s+", " ", s)
    rn, kn = norm(regel), norm(kurz)
    for b in BEGRIFFE:
        if b in rn and b not in kn:
            fehler.append(f"Begriff „{b}“ steht in der Regeldatei, fehlt aber in den Kurzregeln")
        if b not in rn:
            print(f"  Hinweis: Begriff „{b}“ steht nicht (mehr) in der Regeldatei – Begriffsliste im Werkzeug anpassen")
    a_regel, a_kurz = letzte_aenderung("SPORTSMOLE-CHECK.md"), letzte_aenderung("REGELN-KURZ.md")
    geaendert = subprocess.run(["git", "status", "--short", "--", "SPORTSMOLE-CHECK.md", "REGELN-KURZ.md"], capture_output=True,
                               text=True, cwd=W).stdout
    if a_kurz and a_regel > a_kurz and "REGELN-KURZ.md" not in geaendert:
        fehler.append("Die Regeldatei wurde nach den Kurzregeln geändert – Kurzregeln nachziehen (oder bestätigen, dass die "
                      "Änderung den Bearbeiter nicht betrifft, und die Kurzregeln im selben Zug mit Datum versehen)")
    if fehler:
        print("\nABWEICHUNGEN:\n" + "\n".join(f"- {f}" for f in fehler))
        sys.exit(1)
    print(f"\nOK – Kurzregeln und Begleitdateien passen zur Regeldatei (Version {v}; {len(BEGRIFFE)} Begriffe geprüft).")


if __name__ == "__main__":
    main()
