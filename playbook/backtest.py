#!/usr/bin/env python3
"""Test der Strategien gegen die Vergangenheit (Programm "Playbook").

    FOOTYSTATS_KEY="$APIKEY" python3 playbook/backtest.py

Geht alle beendeten Ligaspiele ab der Saison TEST_AB durch, wendet jede Regel aus strategien.py an und
rechnet je Strategie Trefferquote, mittlere Quote und Gewinn/Verlust (1 Einheit je Wette). Die Saisons
davor sind nur Vorlauf fuer Form, direkten Vergleich und Schiedsrichter.

Zwei Haelften: ERSTE (Saisons mit Startjahr 2023, 2024) und ZWEITE (2025, 2026). Die Einstufung stand
fest, bevor der erste Test lief:

  bestaetigt        in beiden Haelften mind. MIN_N Wetten und Gewinn, und die untere Grenze des
                    95-%-Bereichs des Gewinns je Wette liegt ueber null
  Beobachtung       in beiden Haelften mind. MIN_N Wetten und Gewinn, aber der 95-%-Bereich schliesst null ein
  zu wenige Faelle  in einer Haelfte weniger als MIN_N Wetten
  nicht bestaetigt  alles andere (Verlust in mindestens einer Haelfte)
  ohne Quote        die Daten fuehren keine Quote: nur Trefferquote und die Quote, die man mindestens braeuchte

Kombiwetten: je Kalendertag (UTC) werden die Wetten nach Anstosszeit der Reihe nach zu Scheinen gebuendelt;
kein Spiel kommt in zwei Scheine derselben Kombi. Ein Schein zaehlt zur Haelfte seines ersten Spiels.
Spiele mit Verlaengerung werden nicht gewertet (daten.bereinige).

Ergebnis: playbook/ergebnisse/backtest.json (liest der Scanner) und playbook/ergebnisse/BACKTEST.md.
"""
import json, math, os, sys, time
from collections import defaultdict

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import daten
from merkmale import durchlauf
from strategien import (REGELN, NACH_NR, KATALOG, KOMBIS, PDF_LIGEN, PDF_QUOTE, MARKTNAME, QUOTENFELD, vorab,
                        quote, ergebnis)

TEST_AB = 2023
ERSTE, ZWEITE = (2023, 2024), (2025, 2026)
MIN_N = 100
ZIEL = os.path.join(HIER, 'ergebnisse')
BLIND = ['SIEG:h', 'X', 'SIEG:a', 'DC:h', 'DC:a', 'DC12', 'O05', 'O15', 'O25', 'U25', 'BTTS', 'H1O05', 'H1O15',
         'H1U05', 'WTN:h']
BASIS = ['TOR_NACH_70', 'H2O05', 'H2O15', 'U35', 'U45', 'O35', 'O45', 'KARTEN_O45', 'KARTEN_O55']


def wetten(spiele, ab=TEST_AB):
    """Alle ausgeloesten Wetten als Liste von dicts; dazu Zaehler fuer nicht entscheidbare Wetten."""
    aus, offen = [], defaultdict(int)
    blind, basis = defaultdict(list), defaultdict(lambda: [0, 0])
    n_spiele = 0
    for m, f in durchlauf(spiele):
        if m['jahr'] < ab or m['status'] != 'complete':
            continue
        n_spiele += 1
        v = vorab(m)
        tag = time.strftime('%Y-%m-%d', time.gmtime(m['date_unix']))
        for markt in BLIND:
            q, e = quote(markt, v), ergebnis(markt, m)
            if q and e:
                blind[markt].append((q, e, m['jahr']))
        for markt in BASIS:
            e = ergebnis(markt, m)
            if e:
                basis[markt][0] += 1
                basis[markt][1] += e == 'G'
        for nr, regel in REGELN.items():
            live = NACH_NR[nr]['art'] == 'live'
            for variante, markt in regel(v, f, m if live else None):
                e = ergebnis(markt, m)
                if e is None:
                    offen[(nr, variante, markt.partition(':')[0])] += 1
                    continue
                aus.append({'nr': nr, 'variante': variante, 'markt': markt, 'art': markt.partition(':')[0],
                            'q': None if live else quote(markt, v), 'e': e, 'jahr': m['jahr'], 'liga': m['liga'],
                            'tag': tag, 't': m['date_unix'], 'id': m['id'],
                            'pdf': nr in PDF_LIGEN and m['liga'].startswith(PDF_LIGEN[nr])})
    return aus, offen, blind, basis, n_spiele


def wilson(k, n, z=1.96):
    if not n:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def gewinn(q, e):
    return q - 1 if e == 'G' else 0.0 if e == 'P' else -1.0


def mit_quote(paare):
    """paare: [(quote, ergebnis)] -> n, Trefferquote, mittlere Quote, Gewinn je Wette, 95-%-Bereich."""
    n = len(paare)
    if not n:
        return {'n': 0}
    r = [gewinn(q, e) for q, e in paare]
    mw = sum(r) / n
    sd = math.sqrt(sum((x - mw) ** 2 for x in r) / (n - 1)) if n > 1 else 0.0
    return {'n': n, 'treffer': sum(1 for _, e in paare if e == 'G') / n, 'quote': sum(q for q, _ in paare) / n,
            'roi': mw, 'von': mw - 1.96 * sd / math.sqrt(n), 'bis': mw + 1.96 * sd / math.sqrt(n),
            'summe': sum(r)}


def einstufung(ges, a, b):
    if a.get('n', 0) < MIN_N or b.get('n', 0) < MIN_N:
        return 'zu wenige Fälle'
    if a['roi'] > 0 and b['roi'] > 0:
        return 'bestätigt' if ges['von'] > 0 else 'Beobachtung'
    return 'nicht bestätigt'


def zeile_quote(paare3):
    """paare3: [(quote, ergebnis, jahr)]"""
    ges = mit_quote([(q, e) for q, e, _ in paare3])
    a = mit_quote([(q, e) for q, e, j in paare3 if j in ERSTE])
    b = mit_quote([(q, e) for q, e, j in paare3 if j in ZWEITE])
    return {'typ': 'quote', **ges, 'erste': a, 'zweite': b, 'status': einstufung(ges, a, b) if ges['n'] else 'zu wenige Fälle'}


def zeile_ohne(tripel, pdfq):
    """tripel: [(ergebnis, jahr)] -> Trefferquote, Bereich, noetige Quote; Vergleich mit der PDF-Quote."""
    n = len(tripel)
    g = sum(1 for e, _ in tripel if e == 'G')
    p = sum(1 for e, _ in tripel if e == 'P')
    ent = n - p                       # entschiedene Wetten (ohne "Einsatz zurueck")
    lo, hi = wilson(g, ent)
    z = {'typ': 'ohne', 'n': n, 'treffer': g / ent if ent else None, 'zurueck': p / n if n else 0,
         'von': lo, 'bis': hi, 'noetig': ent / g if g else None, 'noetig_vorsichtig': 1 / lo if lo > 0 else None,
         'status': 'ohne Quote'}
    for name, jahre in (('erste', ERSTE), ('zweite', ZWEITE)):
        t = [e for e, j in tripel if j in jahre and e != 'P']
        z[name] = {'n': len(t), 'treffer': sum(1 for e in t if e == 'G') / len(t) if t else None}
    if pdfq and ent:
        z['pdf_quote'] = pdfq
        z['pdf_roi'] = [(g * (q - 1) - (ent - g)) / n for q in pdfq]
    return z


def kombis(alle):
    """Baut die Kombiwetten je Tag nach. Rueckgabe: [(nr, name, [(quote, ergebnis, jahr)])]"""
    je = defaultdict(lambda: defaultdict(list))            # (nr, markt) -> Tag -> Wetten
    for w in alle:
        if w['q'] and not w['variante']:
            je[(w['nr'], w['markt'])][w['tag']].append(w)
    aus = []
    for nr, name, bausteine in KOMBIS:
        scheine = []
        tage = set.intersection(*[set(je[(b[0], b[1])]) for b in bausteine]) if all((b[0], b[1]) in je for b in bausteine) else set()
        for tag in sorted(tage):
            vorrat = []
            for bnr, markt, k, von, bis in bausteine:
                ws = [w for w in je[(bnr, markt)][tag] if (von is None or von <= w['q'] <= bis)]
                vorrat.append(sorted(ws, key=lambda w: (w['t'], w['id'])))
            benutzt = set()
            while True:
                schein = []
                for (bnr, markt, k, von, bis), ws in zip(bausteine, vorrat):
                    frei = [w for w in ws if w['id'] not in benutzt and w['id'] not in {x['id'] for x in schein}]
                    if len(frei) < k:
                        schein = None
                        break
                    schein += frei[:k]
                if not schein:
                    break
                benutzt |= {w['id'] for w in schein}
                q = math.prod(w['q'] for w in schein)
                scheine.append((q, 'G' if all(w['e'] == 'G' for w in schein) else 'V', schein[0]['jahr']))
        aus.append((nr, name, scheine))
    return aus


def abzug(spiele, ab=TEST_AB):
    """Mittlerer Abzug des Buchmachers in den gespeicherten Quoten: Summe der Kehrwerte aller Ausgaenge minus 1."""
    maerkte = {'Sieg / Remis / Sieg': ('odds_ft_1', 'odds_ft_x', 'odds_ft_2'),
               'Over / Under 2.5': ('odds_ft_over25', 'odds_ft_under25'), 'BTTS Ja / Nein': ('odds_btts_yes', 'odds_btts_no')}
    aus = {}
    for name, felder in maerkte.items():
        w = [sum(1 / m[k] for k in felder) - 1 for m in spiele
             if m['wetten'] and m['status'] == 'complete' and m['jahr'] >= ab and all((m.get(k) or 0) > 1 for k in felder)]
        aus[name] = sum(w) / len(w) if w else None
    return aus


def auswertung(spiele):
    alle, offen, blind, basis, n_spiele = wetten(spiele)
    gruppen = defaultdict(list)
    for w in alle:
        gruppen[(w['nr'], w['variante'], w['art'], 'alle Ligen')].append(w)
        if w['pdf']:
            gruppen[(w['nr'], w['variante'], w['art'], 'PDF-Ligen')].append(w)
    zeilen = []
    for (nr, variante, art, ligen), ws in sorted(gruppen.items()):
        hat_quote = [w for w in ws if w['q']]
        live = NACH_NR[nr]['art'] == 'live'
        if art in {k.partition(':')[0] for k in QUOTENFELD} and not live:
            z = zeile_quote([(w['q'], w['e'], w['jahr']) for w in hat_quote])
            z['ohne_quote'] = len(ws) - len(hat_quote)
        else:
            z = zeile_ohne([(w['e'], w['jahr']) for w in ws], PDF_QUOTE.get((nr, art)))
            if art in BASIS and basis[art][0]:
                z['basis'] = basis[art][1] / basis[art][0]
        z.update(nr=nr, variante=variante, markt=art, ligen=ligen, name=NACH_NR[nr]['name'],
                 unentscheidbar=offen.get((nr, variante, art), 0) if ligen == 'alle Ligen' else 0)
        zeilen.append(z)
    for nr, name, scheine in kombis(alle):
        z = zeile_quote(scheine)
        z.update(nr=nr, variante='Kombi: ' + name, markt='KOMBI', ligen='alle Ligen', name=NACH_NR[nr]['name'],
                 unentscheidbar=0, ohne_quote=0)
        zeilen.append(z)
    zeilen.sort(key=lambda z: (z['nr'], z['ligen'] != 'alle Ligen', z['variante'], z['markt']))
    blindz = {k: zeile_quote(v) for k, v in blind.items()}
    return {'stand': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), 'spiele': n_spiele,
            'ligen': len({m['liga'] for m in spiele if m['wetten']}), 'test_ab': TEST_AB, 'min_n': MIN_N,
            'zeilen': zeilen, 'blind': blindz, 'abzug': abzug(spiele)}


# ---------- Bericht ----------

def pz(x, n=1):
    return '–' if x is None else f"{100 * x:.{n}f} %".replace('.', ',')


def de(x, n=2):
    return '–' if x is None else f"{x:.{n}f}".replace('.', ',')


def vz(x):
    return '–' if x is None else f"{100 * x:+.1f} %".replace('.', ',')


def markt_text(z):
    return 'Kombiwette' if z['markt'] == 'KOMBI' else MARKTNAME[z['markt']]


def bericht(A):
    Z = A['zeilen']
    L = ["# Playbook – Test gegen die Vergangenheit", "",
         f"Stand: {A['stand']}. Quelle: FootyStats. {A['spiele']} beendete Ligaspiele aus {A['ligen']} Ligen, "
         f"Saisons ab {A['test_ab']} (die Saisons 2021 und 2022 dienen nur als Vorlauf für Form, direkten "
         "Vergleich und Schiedsrichter). 1 Einheit je Wette. Erzeugt von `playbook/backtest.py` – nicht von Hand ändern.", "",
         "**Lesen:** „Gewinn je Wette“ ist der Gewinn oder Verlust in Prozent des Einsatzes, über alle Wetten "
         "gemittelt; +2 % heißt: aus 100 Einheiten Einsatz wurden 102. „95-%-Bereich“ ist die Spanne, in der "
         "der wahre Wert mit hoher Sicherheit liegt – schließt sie null ein, kann der Gewinn Zufall sein. "
         "„1. Hälfte“ = Saisons 2023 und 2024, „2. Hälfte“ = Saisons 2025 und 2026.", "",
         "**Einstufung** (vor dem ersten Test festgelegt): *bestätigt* = in beiden Hälften mindestens "
         f"{A['min_n']} Wetten und Gewinn, und der 95-%-Bereich liegt ganz über null · *Beobachtung* = in beiden "
         "Hälften Gewinn, aber der Bereich schließt null ein · *nicht bestätigt* = Verlust in mindestens einer "
         f"Hälfte · *zu wenige Fälle* = in einer Hälfte unter {A['min_n']} Wetten · *ohne Quote* = die Daten "
         "führen für diese Wettart keine Quote.", ""]

    q = [z for z in Z if z['typ'] == 'quote']
    zahl = lambda s: sum(1 for z in q if z['status'] == s)
    L += ["## Ergebnis in Kürze", "",
          f"- Zeilen mit Quote: {len(q)} – bestätigt: {zahl('bestätigt')}, Beobachtung: {zahl('Beobachtung')}, "
          f"nicht bestätigt: {zahl('nicht bestätigt')}, zu wenige Fälle: {zahl('zu wenige Fälle')}.",
          f"- Zeilen ohne Quote (nur Trefferquote): {sum(1 for z in Z if z['typ'] == 'ohne')}.",
          f"- Von den 60 Strategien sind {sum(1 for k in KATALOG if k['art'] == 'nicht')} mit diesen Daten nicht prüfbar "
          "(Live-Statistik, Live-Quoten, Derbys, Rote Karten nach Minuten) – sie stehen in `STRATEGIEN.md`.", ""]
    for s in ('bestätigt', 'Beobachtung'):
        t = [z for z in q if z['status'] == s]
        if t:
            L.append(f"**{s[0].upper() + s[1:]}:**")
            L += [f"- Nr. {z['nr']} {z['name']}{' · ' + z['variante'] if z['variante'] else ''} · {markt_text(z)} · "
                  f"{z['ligen']}: {z['n']} Wetten, Gewinn je Wette {vz(z['roi'])} (Bereich {vz(z['von'])} bis {vz(z['bis'])})"
                  for z in t]
            L.append("")
    L += ["Bei so vielen geprüften Zeilen landet schon durch Zufall etwa eine von vierzig unter „bestätigt“. "
          "Deshalb zählt erst, was sich auch im Vorwärtstest hält (`playbook/protokoll.csv`).", ""]

    L += ["## Maßstab: blind auf jedes Spiel", "",
          "So schneidet ab, wer ohne jede Auswahl auf jedes Spiel dieselbe Wettart setzt. Das ist der Abzug des "
          "Buchmachers – eine Strategie muss besser sein als diese Zeile, um überhaupt etwas zu leisten, und über "
          "null, um Geld zu bringen.", "",
          "| Wettart | Wetten | Trefferquote | mittlere Quote | Gewinn je Wette |", "|---|---|---|---|---|"]
    for k in BLIND:
        b = A['blind'].get(k)
        if b and b['n']:
            name = MARKTNAME[k.partition(':')[0]] + {'h': ' – Heim', 'a': ' – Gast'}.get(k.partition(':')[2], '')
            L.append(f"| {name} | {b['n']} | {pz(b['treffer'])} | {de(b['quote'])} | {vz(b['roi'])} |")
    L.append("")

    L += ["In den gespeicherten Quoten steckt im Mittel dieser Abzug (Summe der Kehrwerte aller Ausgänge minus 1): "
          + ", ".join(f"{k} {pz(v)}" for k, v in A['abzug'].items() if v is not None)
          + ". Bei einem Anbieter mit kleinerem Abzug fiele jede Zeile entsprechend besser aus – mehr nicht.", ""]

    L += ["## Strategien mit Quote", "",
          "| Nr. | Strategie | Wette | Ligen | Wetten | Trefferquote | mittlere Quote | Gewinn je Wette | 95-%-Bereich | 1. Hälfte | 2. Hälfte | Einstufung |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for z in q:
        if not z['n']:
            L.append(f"| {z['nr']} | {z['name']}{' · ' + z['variante'] if z['variante'] else ''} | {markt_text(z)} | {z['ligen']} | 0 | – | – | – | – | – | – | zu wenige Fälle |")
            continue
        h = lambda x: f"{vz(x['roi'])} ({x['n']})" if x.get('n') else '– (0)'
        L.append(f"| {z['nr']} | {z['name']}{' · ' + z['variante'] if z['variante'] else ''} | {markt_text(z)} | {z['ligen']} | "
                 f"{z['n']} | {pz(z['treffer'])} | {de(z['quote'])} | {vz(z['roi'])} | {vz(z['von'])} bis {vz(z['bis'])} | "
                 f"{h(z['erste'])} | {h(z['zweite'])} | {'**' + z['status'] + '**' if z['status'] in ('bestätigt', 'Beobachtung') else z['status']} |")
    L.append("")

    L += ["## Strategien ohne Quote in den Daten", "",
          "Hier lässt sich nur sagen, wie oft die Wette aufging. „Nötige Quote“ ist die Quote, ab der sich die Wette "
          "bei dieser Trefferquote gerade trägt (1 / Trefferquote); „vorsichtig“ rechnet mit dem unteren Rand des "
          "95-%-Bereichs. Liegt die Quote beim Buchmacher darunter, verliert die Wette auf Dauer. „Alle Spiele“ ist "
          "die Trefferquote derselben Wette ohne den Auslöser. „Bei PDF-Quote“ zeigt den Gewinn je Wette, wenn man "
          "die Quote bekäme, die das PDF als üblich nennt (unterer und oberer Rand).", "",
          "| Nr. | Strategie | Wette | Ligen | Fälle | Trefferquote | 95-%-Bereich | 1. / 2. Hälfte | alle Spiele | nötige Quote (vorsichtig) | bei PDF-Quote |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for z in Z:
        if z['typ'] != 'ohne':
            continue
        pdf = '–'
        if z.get('pdf_quote'):
            a, b = z['pdf_quote']
            pdf = (f"{de(a)}: {vz(z['pdf_roi'][0])}" if a == b else
                   f"{de(a)}: {vz(z['pdf_roi'][0])} · {de(b)}: {vz(z['pdf_roi'][1])}")
        zur = f" (Einsatz zurück: {pz(z['zurueck'])})" if z['zurueck'] else ''
        L.append(f"| {z['nr']} | {z['name']}{' · ' + z['variante'] if z['variante'] else ''} | {MARKTNAME[z['markt']]} | {z['ligen']} | "
                 f"{z['n']} | {pz(z['treffer'])}{zur} | {pz(z['von'])} bis {pz(z['bis'])} | {pz(z['erste']['treffer'])} / {pz(z['zweite']['treffer'])} | "
                 f"{pz(z.get('basis'))} | {de(z['noetig'])} ({de(z['noetig_vorsichtig'])}) | {pdf} |")
    L.append("")
    un = [z for z in Z if z.get('unentscheidbar') or z.get('ohne_quote')]
    if un:
        L += ["## Nicht gewertete Fälle", "",
              "Ausgelöste Wetten, die fehlten, weil die Quelle das Ergebnis der Wettart (z. B. Karten, Ecken, Elfmeter) "
              "oder die Quote nicht erfasst hat.", "", "| Nr. | Wette | ohne Ergebnis | ohne Quote |", "|---|---|---|---|"]
        L += [f"| {z['nr']}{' · ' + z['variante'] if z['variante'] else ''} | {markt_text(z)} | {z.get('unentscheidbar', 0)} | {z.get('ohne_quote', 0)} |"
              for z in un if z['ligen'] == 'alle Ligen']
        L.append("")
    L += ["## Grenzen dieses Tests", "",
          "- Die Quoten sind die, die FootyStats zum Spiel speichert. Welcher Buchmacher und welcher Zeitpunkt vor dem "
          "Anpfiff dahintersteht, sagt die Quelle nicht; die Quote, die man selbst bekommt, kann abweichen.",
          "- Getestet ist, was in `STRATEGIEN.md` unter „Umsetzung“ steht. Wo das PDF nur Worte benutzt („stark“, "
          "„oft“), steht dort eine festgelegte Zahl – eine andere Zahl kann ein anderes Ergebnis geben.",
          "- Bei Live-Strategien fehlen Live-Statistik und Live-Quote; geprüft ist nur, wie oft das Ereignis eintrat.",
          "- Die Vergangenheit ist keine Zusage. Ein Gewinn, der sich nur in einer Hälfte zeigt, gilt hier nicht.", ""]
    return "\n".join(L)


if __name__ == '__main__':
    spiele = daten.lade(still=True)
    A = auswertung(spiele)
    os.makedirs(ZIEL, exist_ok=True)
    with open(os.path.join(ZIEL, 'backtest.json'), 'w') as f:
        json.dump(A, f, ensure_ascii=False, indent=1)
    with open(os.path.join(ZIEL, 'BACKTEST.md'), 'w') as f:
        f.write(bericht(A))
    q = [z for z in A['zeilen'] if z['typ'] == 'quote']
    print(f"{A['spiele']} Spiele, {len(A['zeilen'])} Zeilen. " +
          ", ".join(f"{s}: {sum(1 for z in q if z['status'] == s)}" for s in ('bestätigt', 'Beobachtung', 'nicht bestätigt', 'zu wenige Fälle')))
