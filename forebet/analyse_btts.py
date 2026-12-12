#!/usr/bin/env python3
"""Gründliche Analyse der Forebet-Seite „Beide treffen“: Was sagen die zwei Zahlen wirklich?

  python3 forebet/analyse_btts.py                 schreibt forebet/berichte/btts.md
  python3 forebet/analyse_btts.py --html DATEI    zusätzlich die Vorlage fürs PDF

Aufbau wie in analyse.py beschrieben; je Abschnitt eine Funktion:

  vorn  Kurzfassung „So liest du eine Zeile“
  1  Was auf der Seite steht            (nur Forebets Angaben)
  2  Wie gut die Ja-Zahl stimmt         (Forebets Zahl gegen das, was kam)
  3  Wo die Zahl ausschlägt             (jede Stufe einzeln)
  4  Das getippte Ergebnis
  5  BTTS Nein
  6  Gegenprobe mit „1X2“ und „Halbzeit/Endstand“
  7  Was tatsächlich kommt
  hinten  Grenzen

Auf dem Bildschirm zeigt Forebet hier keinen Tor-Schnitt – er wird deshalb nicht benutzt.

Nicht Teil des Systems „Spielbild“ – siehe forebet/README.md.
"""
import os, sys
import analyse, regeln, seiten
from analyse import haeufigste, mit_spanne, schnitt, spanne, zahl
from bericht import Q
from zahlen import WETTEN, baender, von100

ZIEL = os.path.join(analyse.BERICHTE, 'btts.md')

ZEHNER = (0, 30, 40, 50, 60, 70, 80, 101)
FUENFER = (0, 45, 50, 55, 60, 65, 70, 75, 80, 101)

beide_getippt = lambda s: s['ta'] > 0 and s['tb'] > 0
ja = lambda D, von, bis: [s for s in D if von <= s['pj'] < bis]


# ------------------------------------------------------------------ Kurzfassung (steht vorn)
def teil_kurz(b, L):
    T = L.T
    q = lambda von, bis: von100(ja(T, von, bis), WETTEN['BTTS Ja'])
    von, bis = regeln.BTTS_VON, regeln.BTTS_BIS
    ohne = [s for s, x in L.paare_x if von <= s['pj'] < bis and not regeln.klarer_favorit(x)]
    mit = [s for s, x in L.paare_x if von <= s['pj'] < bis and regeln.klarer_favorit(x)]
    b.abschnitt('Das Wichtigste zuerst: So liest du eine Zeile',
                'Die Begründung zu jedem Schritt steht in den Abschnitten 1 bis 7.')
    b.tabelle(('Schritt', 'Was du ansiehst', 'Was es bedeutet'), (
        ('1', 'die zwei Zahlen Nein · Ja', 'Zusammen 100. Der Tipp ist immer die größere; das getippte Ergebnis sagt '
         'dasselbe. Es zählt also nur die Ja-Zahl. (Abschnitt 1)'),
        ('2', 'Ja-Zahl unter %d %%' % von, '**Nicht spielen.** Sagt fast nichts: Ob Forebet 35 oder 55 schreibt, beide '
         'treffen in rund der Hälfte der Spiele (%d bis %d von 100). (Abschnitt 2)' % (q(30, 40), q(50, 60))),
        ('3', 'Ja-Zahl %d–%d %%' % (von, bis - 1), '**Spielen (schwächer):** BTTS Ja %d von 100. Der einzige Bereich mit '
         'Ausschlag. (Abschnitt 3)' % q(von, bis)),
        ('4', 'Ja-Zahl ab %d %%' % bis, '**Nicht spielen** – wieder nur %d von 100. Forebet tippt hier hohe Ergebnisse mit '
         'klarem Sieger (3:1, 1:3), und der Unterlegene trifft oft nicht. (Abschnitt 3, 4)' % q(bis, 101)),
        ('5', 'dasselbe Spiel auf der 1X2-Seite', 'Kein klarer Favorit (Heim- und Gast-Zahl weniger als %d auseinander) → '
         'BTTS Ja %d von 100. Klarer Favorit → nur %d, **nicht spielen**. (Abschnitt 6)'
         % (regeln.FAVORIT_AB, von100(ohne, WETTEN['BTTS Ja']), von100(mit, WETTEN['BTTS Ja']))),
        ('6', 'Tipp „Nein“', '**Nicht spielen.** Selbst Ja unter 30 %% oder getippt 0:0 bringen nur %d bzw. %d von 100. '
         '(Abschnitt 5)' % (von100(ja(T, 0, 30), WETTEN['BTTS Nein']),
                             von100([s for s in T if s['ts'] == '0-0'], WETTEN['BTTS Nein']))),
    ))


# ------------------------------------------------------------------ 1 · Was auf der Seite steht
def teil_seite(b, L):
    T, A = L.T, L.alle
    groesser = sum(1 for s in A if (s['tipp'] == 'Ja') == (s['pj'] > s['pn']) or s['pj'] == s['pn'])
    passt = sum(1 for s in A if (s['tipp'] == 'Ja') == beide_getippt(s))
    b.abschnitt('1 · Was auf der Seite steht', 'Nur Forebets eigene Angaben – noch nichts gezählt, was herauskam.')
    b.text('In jeder Zeile stehen **zwei Prozentzahlen**: Forebets Chance für „Nein“ (nicht beide treffen) und für '
           '„Ja“ (beide treffen). Zusammen ergeben sie 100. Daneben stehen der **Tipp** (Ja oder Nein) und ein '
           '**getipptes Ergebnis** – dasselbe wie auf der 1X2-Seite.')
    b.text('Der Tipp ist keine eigene Auskunft: Er ist immer die größere der zwei Zahlen (%s von %s Zeilen). Und das '
           'getippte Ergebnis sagt dasselbe wie der Tipp – bei „Ja“ haben beide ein Tor, bei „Nein“ nicht (%s von %s). '
           'Je höher die Ja-Zahl, desto mehr Tore tippt Forebet:' % (zahl(groesser), zahl(len(A)), zahl(passt), zahl(len(A))))
    zeilen = []
    for von, bis, g in baender(T, lambda s: s['pj'], ZEHNER):
        zeilen.append((mit_spanne('Ja', von, bis), zahl(len(g)), haeufigste(g, 'tipp', 1).split(' ')[0], haeufigste(g, 'ts', 4)))
    b.tabelle(('Forebet schreibt', 'Spiele', 'Tipp', 'häufigste getippte Ergebnisse (Anteil in %)'), zeilen)
    b.merke('Die Zeile enthält nur eine Auskunft: die Ja-Zahl. Sie ist im Kern Forebets Tor-Erwartung – wenig getippte '
            'Tore heißt kleine Ja-Zahl, viele getippte Tore heißt große Ja-Zahl.')


# ------------------------------------------------------------------ 2 · Wie gut die Ja-Zahl stimmt
def teil_stimmen(b, L):
    T, A = L.T, L.alle
    b.abschnitt('2 · Wie gut stimmt die Ja-Zahl?',
                'Wenn Forebet „Ja 70“ schreibt – treffen dann in 70 von 100 Spielen beide?')
    zeilen = []
    for von, bis, g in baender(T, lambda s: s['pj'], ZEHNER):
        zeilen.append(('Forebet schreibt %s' % mit_spanne('Ja', von, bis), zahl(len(g)), schnitt(g, 'pj'),
                       L.q(g, 'BTTS Ja', farbe=False), L.halb(g, 'BTTS Ja')))
    b.tabelle(('', 'Spiele', 'Forebets Ja-Zahl im Schnitt', 'beide trafen in … von 100', 'früher / später'), zeilen)
    tief, hoch = ja(T, 0, 30), ja(T, 80, 101)
    b.text('Über alle %s Spiele schreibt Forebet im Schnitt Ja %d, tatsächlich trafen beide in %d von 100 – im Ganzen '
           'stimmt das. In allen Ligen zusammen (%s Spiele): Ja %d gegen %d.'
           % (zahl(len(T)), schnitt(T, 'pj'), von100(T, WETTEN['BTTS Ja']), zahl(len(A)), schnitt(A, 'pj'),
              von100(A, WETTEN['BTTS Ja'])))
    b.merke('Im Einzelnen stimmt die Zahl aber kaum: Schreibt Forebet im Schnitt Ja %d, treffen beide trotzdem in %d von '
            '100; schreibt Forebet Ja %d, sind es nur %d. Die Ja-Zahl reicht von unter 20 bis über 90 – die Wirklichkeit '
            'bewegt sich nur zwischen gut 40 und gut 60.'
            % (schnitt(tief, 'pj'), von100(tief, WETTEN['BTTS Ja']), schnitt(hoch, 'pj'), von100(hoch, WETTEN['BTTS Ja'])))


# ------------------------------------------------------------------ 3 · Wo die Zahl ausschlägt
def teil_stufen(b, L):
    T = L.T
    b.abschnitt('3 · Wo schlägt die Zahl aus?', 'Jede Stufe einzeln (nicht „ab“), damit man sieht, wo etwas liegt.')
    zeilen = []
    for von, bis, g in baender(T, lambda s: s['pj'], FUENFER):
        zeilen.append((mit_spanne('Ja', von, bis), len(g), L.q(g, 'BTTS Ja'), L.halb(g, 'BTTS Ja'), haeufigste(g, 'ts', 3)))
    b.tabelle(('Forebet schreibt', 'Spiele', 'BTTS Ja von 100', 'früher / später', 'häufigste getippte Ergebnisse (Anteil in %)'), zeilen)
    mitte, oben = ja(T, 60, 70), ja(T, 70, 101)
    b.merke('Nur zwischen 60 und 69 %% schlägt die Zahl aus: BTTS Ja %d von 100 (%s Spiele). Ab 70 %% fällt es wieder '
            'auf %d von 100 – obwohl Forebet dort am sichersten ist.'
            % (von100(mitte, WETTEN['BTTS Ja']), zahl(len(mitte)), von100(oben, WETTEN['BTTS Ja'])))
    b.text('Eine Erklärung, die zu den Zahlen passt: Bei 60–69 %% tippt Forebet knappe Ergebnisse (2:1, 1:2, 1:1). '
           'Ab 70 %% tippt Forebet viele Tore mit klarem Sieger (3:1, 1:3) – und in solchen Spielen bleibt der '
           'Unterlegene öfter ohne Tor: Ab 70 %% blieb der Gast in %d von 100 Spielen torlos, bei 60–69 %% nur in %d. '
           'Abschnitt 4 und 6 zeigen dasselbe von zwei anderen Seiten.'
           % (von100(oben, lambda s: s['ag'] == 0), von100(mitte, lambda s: s['ag'] == 0)))


# ------------------------------------------------------------------ 4 · Das getippte Ergebnis
def teil_ergebnis(b, L):
    T = L.T
    b.abschnitt('4 · Das getippte Ergebnis', 'Bei welchem getippten Ergebnis treffen wirklich beide?')
    gruppen = {}
    for s in T:
        gruppen.setdefault(s['ts'], []).append(s)
    zeilen = []
    for ts, g in sorted(gruppen.items(), key=lambda kv: -len(kv[1])):
        if len(g) >= 50:
            ps = sorted(s['pj'] for s in g)
            zeilen.append(('getippt %s' % ts.replace('-', ':'), len(g), '%d–%d %%' % (ps[len(ps) // 10], ps[-len(ps) // 10 - 1]),
                           L.q(g, 'BTTS Ja'), L.halb(g, 'BTTS Ja')))
    b.tabelle(('Forebet tippt', 'Spiele', 'Ja-Zahl liegt meist bei', 'BTTS Ja von 100', 'früher / später'), zeilen,
              'Nur getippte Ergebnisse mit mindestens 50 Spielen. „meist“: die mittleren 80 von 100 Spielen der Gruppe.')
    knapp = [s for s in T if s['ts'] in ('1-1', '2-1', '1-2', '2-2')]
    hoch = [s for s in T if s['ts'] in ('3-1', '1-3', '3-2')]
    null = [s for s in T if (s['ta'] == 0) != (s['tb'] == 0)]
    b.merke('Getippt 1:1, 2:1, 1:2 oder 2:2 → beide treffen in %d von 100. Getippt 3:1, 1:3 oder 3:2 → nur %d, obwohl '
            'Forebet dort die höchsten Ja-Zahlen schreibt. Getippt „zu null“ (1:0, 2:0, 0:1 …) → trotzdem %d. '
            'Das getippte Ergebnis verschiebt die Chance nur um wenige Punkte.'
            % (von100(knapp, WETTEN['BTTS Ja']), von100(hoch, WETTEN['BTTS Ja']), von100(null, WETTEN['BTTS Ja'])))


# ------------------------------------------------------------------ 5 · BTTS Nein
def teil_nein(b, L):
    T = L.T
    b.abschnitt('5 · BTTS Nein', 'Ab welcher Zahl trägt der Tipp „Nein“?')
    zeilen = []
    for von, bis, g in baender([s for s in T if s['tipp'] == 'Nein'], lambda s: s['pn'], (0, 55, 60, 65, 70, 80, 101)):
        zeilen.append((mit_spanne('Nein', von, bis), len(g), L.q(g, 'BTTS Nein'), L.halb(g, 'BTTS Nein'), haeufigste(g, 'ts', 3)))
    for name, f in (('getippt 0:0', lambda s: s['ts'] == '0-0'), ('getippt 1:0 oder 0:1', lambda s: s['ts'] in ('1-0', '0-1')),
                    ('getippt 2:0 oder 0:2', lambda s: s['ts'] in ('2-0', '0-2'))):
        g = [s for s in T if f(s)]
        zeilen.append((name, len(g), L.q(g, 'BTTS Nein'), L.halb(g, 'BTTS Nein'), ''))
    b.tabelle(('Forebet schreibt', 'Spiele', 'BTTS Nein von 100', 'früher / später', 'häufigste getippte Ergebnisse (Anteil in %)'), zeilen)
    nein = [s for s in T if s['tipp'] == 'Nein']
    b.merke('Tippt Forebet „Nein“, bleibt in %d von 100 Spielen ein Team ohne Tor – kaum mehr als in jedem beliebigen '
            'Spiel (%d). Erst bei sehr hoher Nein-Zahl und getipptem 0:0 werden es rund 60. Eine starke Wette ist das nicht.'
            % (von100(nein, WETTEN['BTTS Nein']), von100(T, WETTEN['BTTS Nein'])))


# ------------------------------------------------------------------ 6 · Gegenprobe
def teil_gegenprobe(b, L):
    b.abschnitt('6 · Gegenprobe mit den Seiten „1X2“ und „Halbzeit/Endstand“',
                'Dasselbe Spiel auf Forebets anderen Seiten: Wird die Ja-Zahl dadurch besser?')
    b.text('%s Spiele stehen auch auf der 1X2-Seite. Dort zeigt der Abstand zwischen Heim-Zahl und Gast-Zahl, ob es '
           'einen klaren Favoriten gibt:' % zahl(len(L.paare_x)))
    zeilen = []
    for von, bis in ((0, 40), (40, 60), (60, 70), (70, 101)):
        g = [(s, x) for s, x in L.paare_x if von <= s['pj'] < bis]
        zeile = [mit_spanne('Ja', von, bis)]
        for dv, db in ((0, 10), (10, 25), (25, 101)):
            gg = [s for s, x in g if dv <= abs(x['d']) < db]
            zeile += [L.q(gg, 'BTTS Ja'), len(gg) or '–']
        zeilen.append(zeile)
    b.tabelle(('Forebet schreibt', 'fast gleichauf (Abstand unter 10): BTTS Ja', 'Spiele', 'leichter Favorit (10–24): BTTS Ja',
               'Spiele', 'klarer Favorit (ab 25): BTTS Ja', 'Spiele'), zeilen)
    b.text('%s Spiele stehen auch auf der Seite „Halbzeit/Endstand“:' % zahl(len(L.paare_h)))
    zeilen = []
    for name, f, wette in (
            ('Ja ab 60 % und 2/X', lambda s, h: s['pj'] >= 60 and h['kl'] == '2/X', 'BTTS Ja'),
            ('Ja ab 60 % und X/X', lambda s, h: s['pj'] >= 60 and h['kl'] == 'X/X', 'BTTS Ja'),
            ('Ja ab 60 % und 1/1', lambda s, h: s['pj'] >= 60 and h['kl'] == '1/1', 'BTTS Ja'),
            ('Ja ab 60 % und 2/2', lambda s, h: s['pj'] >= 60 and h['kl'] == '2/2', 'BTTS Ja'),
            ('Nein (Ja unter 45 %) und X/X', lambda s, h: s['pj'] < 45 and h['kl'] == 'X/X', 'BTTS Nein'),
            ('Nein (Ja unter 45 %) und X/1', lambda s, h: s['pj'] < 45 and h['kl'] == 'X/1', 'BTTS Nein'),
            ('Nein (Ja unter 45 %) und 1/1', lambda s, h: s['pj'] < 45 and h['kl'] == '1/1', 'BTTS Nein')):
        g = [s for s, h in L.paare_h if f(s, h)]
        zeilen.append((name, wette, len(g), L.q(g, wette), L.halb(g, wette)))
    b.tabelle(('Beide Seiten zeigen', 'Wette', 'Spiele', 'trifft von 100', 'früher / später'), zeilen)
    nah = [s for s, x in L.paare_x if 60 <= s['pj'] < 70 and abs(x['d']) < 25]
    b.merke('Am ehesten trägt: Ja 60–69 %% und auf der 1X2-Seite kein klarer Favorit (Abstand unter 25) → BTTS Ja %d von '
            '100 (%d Spiele; früher / später %s). Mit klarem Favoriten fällt jede Ja-Zahl auf rund die Hälfte. Die Seite '
            '„Halbzeit/Endstand“ hilft nur in kleinen Gruppen, die zwischen den Spieltagen schwanken.'
            % (von100(nah, WETTEN['BTTS Ja']), len(nah), L.halb(nah, 'BTTS Ja')))


# ------------------------------------------------------------------ 7 · Was tatsächlich kommt
def teil_endstaende(b, L):
    T = L.T
    b.abschnitt('7 · Was tatsächlich kommt', 'Welche Endstände kommen – und wer bleibt ohne Tor?')
    gruppen = (('Ja ab 70 %', ja(T, 70, 101)), ('Ja 60–69 %', ja(T, 60, 70)), ('Ja 50–59 %', ja(T, 50, 60)),
               ('Ja 40–49 %', ja(T, 40, 50)), ('Ja unter 40 %', ja(T, 0, 40)), ('getippt 0:0', [s for s in T if s['ts'] == '0-0']))
    kein = lambda g, f: Q(von100(g, f), len(g), farbe=False)
    b.tabelle(('Forebet schreibt', 'Spiele', 'häufigste Endstände (Anteil in %)', 'Endstand 0:0', 'Gast ohne Tor', 'Heim ohne Tor'),
              [(name, len(g), haeufigste(g, 'ft', 5), kein(g, lambda s: s['tore'] == 0), kein(g, lambda s: s['ag'] == 0),
                kein(g, lambda s: s['hg'] == 0)) for name, g in gruppen])
    b.merke('Bei jeder Ja-Zahl bleibt der Gast öfter ohne Tor als das Heimteam. Und selbst wenn Forebet 0:0 tippt, '
            'endet das Spiel nur in %d von 100 Fällen 0:0.'
            % von100([s for s in T if s['ts'] == '0-0'], lambda s: s['tore'] == 0))


TEILE = (teil_kurz, teil_seite, teil_stimmen, teil_stufen, teil_ergebnis, teil_nein, teil_gegenprobe, teil_endstaende,
         analyse.teil_grenzen)


def baue():
    L = analyse.Lage(seiten.BTTS)
    L.paare_x = L.paare_mit(seiten.X12)
    L.paare_h = L.paare_mit(seiten.HTFT)
    return analyse.baue('Forebet-Seite „Beide treffen“: Was die zwei Zahlen wirklich sagen', L, TEILE)


if __name__ == '__main__':
    analyse.schreibe(baue(), ZIEL, sys.argv[1:])
