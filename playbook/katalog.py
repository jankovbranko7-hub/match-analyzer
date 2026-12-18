#!/usr/bin/env python3
"""Schreibt playbook/STRATEGIEN.md aus dem Katalog in strategien.py (damit Text und Regeln nie auseinanderlaufen).

    python3 playbook/katalog.py
"""
import json, os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import strategien as S

ART = {'vor': 'vor dem Anpfiff prüfbar – getestet, vom Scanner gemeldet',
       'live': 'Live-Strategie – nur der nachbaubare Teil getestet (Trefferquote ohne Live-Quote)',
       'kombi': 'Kombiwette – aus den Wetten anderer Strategien nachgebaut',
       'nicht': 'mit diesen Daten nicht prüfbar'}


def pz(x):
    return f"{100 * x:.1f} %".replace('.', ',')


def vz(x):
    return f"{100 * x:+.1f} %".replace('.', ',')


def de(x):
    return '–' if x is None else f"{x:.2f}".replace('.', ',')


def testzeilen(nr, Z):
    aus = []
    for z in Z:
        if z['nr'] != nr:
            continue
        kopf = " · ".join(x for x in (z['variante'], 'Kombiwette' if z['markt'] == 'KOMBI' else S.MARKTNAME[z['markt']], z['ligen']) if x)
        if z['typ'] == 'quote':
            if not z['n']:
                aus.append(f"  - {kopf}: keine Fälle")
                continue
            aus.append(f"  - {kopf}: {z['n']} Wetten, {pz(z['treffer'])} Treffer, mittlere Quote {de(z['quote'])}, "
                       f"Gewinn je Wette {vz(z['roi'])} (Bereich {vz(z['von'])} bis {vz(z['bis'])}) – **{z['status']}**")
        else:
            t = (f"  - {kopf}: {z['n']} Fälle, {pz(z['treffer'])} Treffer"
                 + (f" (alle Spiele: {pz(z['basis'])})" if z.get('basis') is not None else '')
                 + f", nötige Quote {de(z['noetig'])} (vorsichtig {de(z['noetig_vorsichtig'])})")
            if z.get('pdf_quote'):
                a, b = z['pdf_quote']
                t += (f"; bei der PDF-Quote {de(a)}: {vz(z['pdf_roi'][0])} je Wette" if a == b else
                      f"; bei der PDF-Quote {de(a)}–{de(b)}: {vz(z['pdf_roi'][0])} bis {vz(z['pdf_roi'][1])} je Wette")
            aus.append(t)
    return aus


def text():
    pfad = os.path.join(HIER, 'ergebnisse', 'backtest.json')
    A = json.load(open(pfad)) if os.path.exists(pfad) else None
    zahl = lambda a: sum(1 for k in S.KATALOG if k['art'] == a)
    L = ["# Playbook – die 60 Strategien", "",
         "Quelle: „The Ultimate Football Betting Playbook – 60 Proven Strategies to Beat the Bookies“ (PDF, 28 Seiten). "
         "Das PDF verweist eingangs auf den Dienst Inplayguru für viele der Strategien (Live-Statistik mit Alarm). "
         "Erzeugt von `playbook/katalog.py` aus `playbook/strategien.py` – nicht von Hand ändern.", "",
         "Je Strategie steht zuerst, **was das PDF sagt** (sinngemäß auf Deutsch, Zahlen wie im PDF), dann **wie das "
         "Programm sie umsetzt**, **was offen bleibt** und **was der Test gegen die Vergangenheit ergab**"
         + (f" (Stand {A['stand']}, {A['spiele']} Ligaspiele)" if A else '') + ". Das PDF belegt keine seiner Aussagen mit Zahlen.", "",
         f"Von den 60 Strategien sind {zahl('vor')} vor dem Anpfiff prüfbar, {zahl('live')} Live-Strategien mit "
         f"nachbaubarem Teil, {zahl('kombi')} eine reine Kombiwette und {zahl('nicht')} mit diesen Daten nicht prüfbar.", "",
         "## Festlegungen", "",
         "Wo das PDF nur Worte benutzt, gilt im Programm eine Zahl. Sie wurde vor dem ersten Test gesetzt:", "",
         f"- „Starker / großer / dominanter Favorit“: Siegquote höchstens {de(S.FAV)}",
         f"- „Gute Form“: mindestens {de(S.FORM)} Punkte pro Spiel in den letzten 5 Ligaspielen",
         f"- „Starker Angriff“ / „gute Torbilanz“: mindestens {de(S.STARK)} Tore pro Spiel in den letzten 10 Ligaspielen (die Zahl nennt das PDF in Nr. 59)",
         f"- „Anfällige Abwehr“: mindestens {de(S.OFFEN)} Gegentore pro Spiel in den letzten 10 Ligaspielen",
         f"- „Hohe Niederlage“: mit {S.HOCH} oder mehr Toren Unterschied",
         f"- „Außenseiter“ ohne Zahl (Nr. 56): Siegquote mindestens {de(S.AUSSEN)}",
         f"- „Oft“: Sieg mit Gegentor in mind. {S.OFT_SIEG_GT} von 10 · 2. Halbzeit verloren in mind. {S.OFT_H2} von 10 · "
         f"Muster der 1. Halbzeit in mind. {S.OFT_H1} von 10 · Remis zur Pause und Sieg in mind. {S.OFT_X1} von 10",
         f"- Schiedsrichter: mindestens {S.SCHIRI_MIN} erfasste Spiele · Frühphase: Spieltag 1 bis {S.FRUEH} · "
         f"Saisonende: höchstens {S.ENDE} Restspiele · Europapokal „unter der Woche“: in den letzten {S.EUROPA_H} Stunden · "
         f"„schnelles 2:0“: bis zur {S.SCHNELL_20}. Minute",
         "- „Letzte 10 Spiele“: die letzten 10 Ligaspiele des Teams, heim und auswärts zusammen, über die Saisongrenze hinweg; "
         "wo das PDF nicht sagt, wessen Spiele gemeint sind, müssen beide Teams die Bedingung erfüllen", "",
         "## Widersprüche im PDF", "",
         "- **Nr. 25 gegen Nr. 55:** Nach einem Tor in den ersten 10 Minuten empfiehlt Nr. 25 Under 3.5/4.5, Nr. 55 Over 3.5/4.5.",
         "- **Nr. 6 gegen Nr. 38:** Bekommt der Außenseiter Rot, empfiehlt Nr. 6 Over 1.5/2.5, Nr. 38 Under. "
         "Bekommt der Favorit Rot, nennt Nr. 6 BTTS, Nr. 38 Over.",
         "- **Nr. 11 und Nr. 43** sind dieselbe Idee (Remis nach Quotenspanne) mit verschiedenen Spannen; "
         "**Nr. 3 und Nr. 41** dieselbe (Over 1.5 bei 9 von 10) mit verschiedenen Quotengrenzen; "
         "**Nr. 7 und Nr. 30** derselbe Auslöser (0:0 zur Pause, Heimfavorit) mit verschiedenen Linien.", ""]
    gruppe = None
    for k in S.KATALOG:
        if k['gruppe'] != gruppe:
            gruppe = k['gruppe']
            L += [f"## {gruppe}", ""]
        L += [f"### {k['nr']}. {k['name']}", "", f"*{ART[k['art']]}*", "",
              f"**PDF – Idee:** {k['konzept']}", "", "**PDF – so soll es gehen:**"]
        L += [f"- {b}" for b in k['bedingungen']]
        L += ["", f"**PDF – Beispiel:** {k['beispiel']}  ", f"**PDF – Tipp:** {k['tipp']}", "",
              f"**Umsetzung im Programm:** {k['umsetzung']}"]
        if k['nr'] in S.PDF_LIGEN:
            L[-1] += " PDF-Ligen im Abo: " + ", ".join(x.strip() for x in S.PDF_LIGEN[k['nr']]) + "."
        if k['offen']:
            L += ["", f"**Offen / Einschränkung:** {k['offen']}"]
        if A:
            t = testzeilen(k['nr'], A['zeilen'])
            if t:
                L += ["", "**Test:**"] + t
        L.append("")
    return "\n".join(L)


if __name__ == '__main__':
    with open(os.path.join(HIER, 'STRATEGIEN.md'), 'w') as f:
        f.write(text())
    print("playbook/STRATEGIEN.md geschrieben")
