#!/usr/bin/env python3
"""Regeltests der Bet Builder Matrix - jede Regel der Vorlage an erfundenen, genau bekannten Daten.

    python3 -m unittest discover -s matrix/tests -v

Kein Netz, kein Schluessel. Der Topf wird hier von Hand gebaut, damit jede Erwartung nachrechenbar ist.
"""
import copy, json, os, sys, unittest

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HIER))
import daten, regeln  # noqa: E402

T0 = 1_800_000_000
TAG = 86400
with open(os.path.join(os.path.dirname(HIER), 'einstellungen.json')) as f:
    EINST = json.load(f)
KONF = {'buchmacher': 'Test', 'legs': 3, 'min_sr': 80, 'props_min': 0, 'props_max': 3, 'quote_min': 1.5, 'quote_max': 3.0}


def spieler_reihe(basis):
    return [{'id': basis + n, 'name': f'S{basis + n}', 'min': 90, 'start': True, 'pos': 'M', 'schuesse': 1,
             'aufs_tor': 1 if n <= 5 else 0, 'tackles': 2, 'fouls': 1, 'gefoult': 1, 'gelb': 0, 'rot': 0} for n in range(1, 12)]


def abgleich(m):
    """Teamwerte beider Quellen aus den Spielern ableiten (Schuesse, aufs Tor, Fouls)."""
    for s in ('heim', 'gast'):
        for stat in ('schuesse', 'aufs_tor', 'fouls'):
            summe = sum(p[stat] for p in m['spieler'][s])
            m['af'][s][stat] = summe
            m['fs'][s][stat] = summe


def neues_spiel(mid, ts, team, gegner, team_heim, liga=1):
    h, g = (team, gegner) if team_heim else (gegner, team)
    werte = lambda tore: {'tore': tore, 'ecken': 6, 'gelb': 2, 'rot': 0, 'schuesse': 11, 'aufs_tor': 5, 'fouls': 11, 'geblockt': 0, 'ballbesitz': 50}
    m = {'id': mid, 'ts': ts, 'liga_id': liga, 'wettbewerb': 'Testliga', 'saison': 2026, 'runde': 'R', 'heim': h, 'gast': g,
         'heim_name': f'T{h}', 'gast_name': f'T{g}', 'schiedsrichter': None, 'status': 'FT',
         'tore': {'heim': 2 if team_heim else 1, 'gast': 1 if team_heim else 2},
         'af': {'heim': werte(2 if team_heim else 1), 'gast': werte(1 if team_heim else 2)},
         'spieler': {'heim': spieler_reihe(h * 100), 'gast': spieler_reihe(g * 100)}}
    m['fs'] = copy.deepcopy(m['af'])
    for s in ('heim', 'gast'):
        m['fs'][s].update({'freistoesse': 12, 'einwuerfe': 20})
        del m['fs'][s]['geblockt']
    return m


def topf(n=12):
    t = {'stand': T0 - 3 * TAG, 'umfeld': 'Liga',
         'spiel': {'af_id': 1, 'fs_id': 1, 'fs_saison': 1, 'anstoss': T0, 'liga': 'Testliga', 'liga_id': 1, 'land': 'X', 'saison': 2026,
                   'typ': 'League', 'runde': 'R', 'status': 'NS', 'schiedsrichter': None,
                   'heim': {'id': 1, 'name': 'Heim'}, 'gast': {'id': 2, 'name': 'Gast'}},
         'spiele': {}, 'log': {'heim': [], 'gast': []}, 'h2h': [], 'sr_log': [],
         'liga_schnitt': {'spiele': 100, 'karten_pro_spiel': 4.0, 'fouls_pro_karte': 5.5},
         'quoten': {'buchmacher': 'Test', 'stand': None, 'ziel': {}, 'andere': {}, 'verfuegbar': ['Test']}, 'fs_1x2': [2.5, 3.3, 2.9],
         'kader': {'heim': [{'id': 100 + i, 'name': f'S{100 + i}'} for i in range(1, 12)],
                   'gast': [{'id': 200 + i, 'name': f'S{200 + i}'} for i in range(1, 12)]},
         'ausfaelle': {'heim': [], 'gast': []}, 'aufstellung': None, 'tabelle': [],
         'letztes_spiel': {'heim': T0 - 7 * TAG, 'gast': T0 - 7 * TAG}, 'fehlt': []}
    for seite, team, basis in (('heim', 1, 1000), ('gast', 2, 2000)):
        for i in range(n):
            m = neues_spiel(basis + i, T0 - (i + 1) * 7 * TAG, team, 30 + i, i % 2 == 0)
            t['spiele'][str(m['id'])] = m
            t['log'][seite].append(m['id'])
    return t


def sp(t, seite, i):
    return t['spiele'][str(t['log'][seite][i])]


def setze(t, seite, i, stat, wert, wer='eigen', quellen=('af', 'fs')):
    """Wert des Teams (wer='eigen') oder seines Gegners in seinem i-ten letzten Spiel setzen."""
    m = sp(t, seite, i)
    s = regeln.sicht(m, t['spiel'][seite]['id'])
    s = s if wer == 'eigen' else regeln.ANDERE[s]
    for q in quellen:
        m[q][s][stat] = wert
    if stat == 'tore':
        m['tore'][s] = wert


def mann(t, seite, i, pid):
    m = sp(t, seite, i)
    return next(p for p in m['spieler'][regeln.sicht(m, t['spiel'][seite]['id'])] if p['id'] == pid)


def bewerte(t, spec, konf=KONF, einst=EINST, start=None):
    L = regeln.lage(t, einst)
    return regeln.bewerte(t, konf, einst, L, spec, start)


def prop(pid=101, stat='schuesse', linie=0.5, seite='heim'):
    return {'art': 'spieler', 'seite': seite, 'pid': pid, 'name': f'S{pid}', 'stat': stat, 'richtung': 'over', 'linie': linie}


def hat(k, kuerzel):
    return any(g.startswith(kuerzel) for g in k['gruende'])


class Trefferquote(unittest.TestCase):
    def test_r3_mindest_trefferquote(self):
        t = topf()
        spec = {'art': 'spiel', 'stat': 'ecken', 'richtung': 'over', 'linie': 9.5}   # 6+6 = 12 in jedem Spiel
        self.assertEqual(bewerte(t, spec)['sr'], 100)
        for i in range(3):
            setze(t, 'heim', i, 'ecken', 1)                                           # 3 Spiele mit 7 Ecken
        k = bewerte(t, spec)
        self.assertEqual(k['sr'], 70)
        self.assertTrue(hat(k, 'R3'))
        self.assertFalse(k['ok'])

    def test_nur_die_letzten_10_spiele_zaehlen(self):
        t = topf()
        setze(t, 'heim', 10, 'ecken', 0)
        setze(t, 'heim', 11, 'ecken', 0)                                              # Spiel 11 und 12 zaehlen nicht
        self.assertEqual(bewerte(t, {'art': 'spiel', 'stat': 'ecken', 'richtung': 'over', 'linie': 9.5})['sr'], 100)

    def test_weniger_als_10_spiele_sperrt(self):
        t = topf(n=8)
        k = bewerte(t, {'art': 'spiel', 'stat': 'ecken', 'richtung': 'over', 'linie': 9.5})
        self.assertTrue(hat(k, 'R9'))
        self.assertIn('nur 8 Spiele', ' '.join(k['gruende']))

    def test_r10_over_15_braucht_90_prozent(self):
        t = topf()
        spec = {'art': 'team', 'seite': 'heim', 'stat': 'tore', 'richtung': 'over', 'linie': 1.5}
        for i in range(12):
            setze(t, 'heim', i, 'tore', 2)
            setze(t, 'gast', i, 'tore', 2, wer='gegner')
        self.assertTrue(bewerte(t, spec)['ok'])
        setze(t, 'heim', 0, 'tore', 1)
        setze(t, 'heim', 1, 'tore', 1)                                                # 80 %: ueber dem Mindestwert, unter 90
        k = bewerte(t, spec)
        self.assertEqual(k['sr'], 80)
        self.assertTrue(hat(k, 'R10'))
        self.assertTrue(bewerte(t, dict(spec, linie=0.5))['ok'])                      # Rueckstufung auf Over 0.5 ist frei
        self.assertFalse(hat(bewerte(t, dict(spec, linie=2.5)), 'R10'))               # die Regel gilt nur fuer 1.5

    def test_gegenseite_zaehlt_mit(self):
        t = topf()
        spec = {'art': 'team', 'seite': 'heim', 'stat': 'ecken', 'richtung': 'over', 'linie': 4.5}
        for i in range(5):
            setze(t, 'gast', i, 'ecken', 3, wer='gegner')                             # der Gast laesst 5x nur 3 Ecken zu
        k = bewerte(t, spec, einst=dict(EINST, team_ecken_ohne_flankendaten=True))
        self.assertEqual([x['treffer'] for x in k['teile']], [10, 5])
        self.assertEqual(k['sr'], 50)

    def test_ergebnis_und_rennen(self):
        t = topf()
        for i in range(12):                                                           # Heim gewinnt immer, Gast verliert immer
            setze(t, 'heim', i, 'tore', 3)
            setze(t, 'heim', i, 'tore', 0, wer='gegner')
            setze(t, 'gast', i, 'tore', 0)
            setze(t, 'gast', i, 'tore', 2, wer='gegner')
        self.assertEqual(bewerte(t, {'art': 'ergebnis', 'typ': 'sieg_heim'})['sr'], 100)
        self.assertEqual(bewerte(t, {'art': 'ergebnis', 'typ': 'dc_x2'})['sr'], 0)
        self.assertEqual(bewerte(t, {'art': 'ergebnis', 'typ': 'dc_1x'})['sr'], 100)
        setze(t, 'gast', 0, 'tore', 2)                                                # ein Remis des Gastes
        self.assertEqual(bewerte(t, {'art': 'ergebnis', 'typ': 'sieg_heim'})['sr'], 90)
        for i in range(12):
            setze(t, 'heim', i, 'ecken', 8)
            setze(t, 'gast', i, 'ecken', 3)
        self.assertEqual(bewerte(t, {'art': 'rennen', 'seite': 'heim', 'stat': 'ecken'})['sr'], 100)
        self.assertEqual(bewerte(t, {'art': 'rennen', 'seite': 'gast', 'stat': 'ecken'})['sr'], 0)


class Handshake(unittest.TestCase):
    SPEC = {'art': 'spiel', 'stat': 'schuesse', 'richtung': 'over', 'linie': 20.5}    # 11+11 = 22

    def test_r9_gleiche_quellen_sind_stufe_a(self):
        k = bewerte(topf(), self.SPEC)
        self.assertEqual((k['beleg'], k['ok']), ('A', True))

    def test_r9_widerspruch_der_die_linie_kippt_sperrt(self):
        t = topf()
        setze(t, 'heim', 4, 'schuesse', 9, quellen=('fs',))                           # FootyStats: 20, API-Football: 22
        k = bewerte(t, self.SPEC)
        self.assertTrue(hat(k, 'R9'))
        self.assertIn('widersprechen', ' '.join(k['gruende']))

    def test_r9_abweichung_ohne_folge_fuer_die_linie_bleibt(self):
        t = topf()
        setze(t, 'heim', 4, 'schuesse', 12, quellen=('fs',))                          # 23 statt 22: Linie in beiden getroffen
        self.assertTrue(bewerte(t, self.SPEC)['ok'])

    def test_r9_fehlt_die_zweite_quelle_ist_es_stufe_c(self):
        t = topf()
        sp(t, 'gast', 2)['fs'] = None
        k = bewerte(t, self.SPEC)
        self.assertEqual(k['beleg'], 'C')
        self.assertFalse(k['ok'])
        self.assertTrue(bewerte(t, self.SPEC, einst=dict(EINST, beleg_erlaubt=['A', 'B', 'C']))['ok'])

    def test_r9_nur_eine_quelle_im_markt(self):
        k = bewerte(topf(), {'art': 'spiel', 'stat': 'einwuerfe', 'richtung': 'over', 'linie': 30.5})
        self.assertEqual((k['sr'], k['beleg'], k['ok']), (100, 'C', False))
        k = bewerte(topf(), prop(stat='tackles', linie=0.5))
        self.assertEqual((k['sr'], k['beleg'], k['ok']), (100, 'C', False))

    def test_r9_summenprobe_zieht_die_abweichung_ab(self):
        t = topf()
        k = bewerte(t, prop(stat='schuesse', linie=0.5))
        self.assertEqual((k['sr'], k['beleg'], k['ok']), (100, 'B', True))
        m = sp(t, 'heim', 3)
        m['fs'][regeln.sicht(m, 1)]['schuesse'] = 9                                   # Summe der Spieler 11, zweite Quelle 9
        k = bewerte(t, prop(stat='schuesse', linie=0.5))
        self.assertEqual(k['teile'][0]['eintraege'][3]['abzug'], 2)
        self.assertEqual(k['sr'], 90)                                                 # 1 Schuss - 2 Abzug trifft 0.5 nicht

    def test_r9_geblockte_schuesse_sind_keine_abweichung(self):
        t = topf()
        m = sp(t, 'heim', 3)
        s = regeln.sicht(m, 1)
        m['fs'][s]['schuesse'] = 14
        m['af'][s]['schuesse'] = 14
        m['af'][s]['geblockt'] = 3                                                    # 14 - 3 geblockt = 11 = Summe der Spieler
        self.assertEqual(bewerte(t, prop(stat='schuesse', linie=0.5))['sr'], 100)


class Sicherheitsnetze(unittest.TestCase):
    def test_r20_h2h_deckel(self):
        t = topf()
        spec = {'art': 'spiel', 'stat': 'ecken', 'richtung': 'over', 'linie': 9.5}
        for n, ecken in enumerate((6, 2, 2)):                                         # 12, 8, 8 Ecken: 2 von 3 verfehlt
            m = neues_spiel(5000 + n, T0 - (300 + n) * TAG, 1, 2, n % 2 == 0)
            m['af']['heim']['ecken'] = m['fs']['heim']['ecken'] = ecken
            t['spiele'][str(m['id'])] = m
            t['h2h'].append(m['id'])
        k = bewerte(t, spec)
        self.assertEqual((k['h2h']['treffer'], k['h2h']['n']), (1, 3))
        self.assertTrue(hat(k, 'R20'))
        t['spiele']['5001']['af']['heim']['ecken'] = 6                                # nur noch 1 von 3 verfehlt
        self.assertFalse(hat(bewerte(t, spec), 'R20'))

    def test_r13_team_ecken_ohne_flankendaten_gesperrt(self):
        spec = {'art': 'team', 'seite': 'heim', 'stat': 'ecken', 'richtung': 'over', 'linie': 4.5}
        self.assertTrue(hat(bewerte(topf(), spec), 'R13'))
        self.assertTrue(bewerte(topf(), spec, einst=dict(EINST, team_ecken_ohne_flankendaten=True))['ok'])
        self.assertTrue(bewerte(topf(), {'art': 'spiel', 'stat': 'ecken', 'richtung': 'over', 'linie': 9.5})['ok'])

    def test_r22_karten_nur_mit_schiedsrichter(self):
        t = topf()
        spec = {'art': 'spiel', 'stat': 'karten', 'richtung': 'over', 'linie': 3.5}  # 2+2 Karten je Spiel
        self.assertTrue(hat(bewerte(t, spec), 'R22'))
        t['spiel']['schiedsrichter'] = 'Ref'
        for n in range(10):
            m = neues_spiel(7000 + n, T0 - (20 + n) * TAG, 50, 51, True)
            if n < 4:
                m['af']['heim']['gelb'] = m['fs']['heim']['gelb'] = 0                 # 4 seiner 10 Spiele mit nur 2 Karten
            t['spiele'][str(m['id'])] = m
            t['sr_log'].append(m['id'])
        k = bewerte(t, spec)
        self.assertEqual([x['treffer'] for x in k['teile']], [10, 10, 6])
        self.assertEqual(k['sr'], 60)                                                 # der Schiedsrichter ist das schwaechste Protokoll
        self.assertEqual(regeln.lage(t, EINST)['schiri']['karten_pro_spiel'], 3.2)

    def test_r22_team_karten_gegen_milden_schiedsrichter(self):
        t = topf()
        t['spiel']['schiedsrichter'] = 'Ref'
        for n in range(10):
            m = neues_spiel(7000 + n, T0 - (20 + n) * TAG, 50, 51, True)
            for s in ('heim', 'gast'):
                m['af'][s]['gelb'] = m['fs'][s]['gelb'] = 1                           # 2 Karten je Spiel bei Ligaschnitt 4.0
            t['spiele'][str(m['id'])] = m
            t['sr_log'].append(m['id'])
        k = bewerte(t, {'art': 'team', 'seite': 'heim', 'stat': 'karten', 'richtung': 'over', 'linie': 1.5})
        self.assertTrue(hat(k, 'R22'))

    def test_r11_spielverlauf_falle(self):
        t = topf()
        t['fs_1x2'] = [1.25, 6.5, 12.0]                                               # Heim klarer Favorit
        self.assertEqual(regeln.lage(t, EINST)['favorit'], 'heim')
        e = dict(EINST, beleg_erlaubt=['A', 'B', 'C'])
        self.assertTrue(hat(bewerte(t, prop(101, 'tackles'), einst=e), 'R11'))
        self.assertTrue(hat(bewerte(t, prop(101, 'fouls'), einst=e), 'R11'))
        self.assertFalse(hat(bewerte(t, prop(101, 'schuesse'), einst=e), 'R11'))
        self.assertTrue(hat(bewerte(t, prop(201, 'schuesse', seite='gast'), einst=e), 'R11'))
        self.assertTrue(hat(bewerte(t, prop(201, 'aufs_tor', seite='gast'), einst=e), 'R11'))
        self.assertFalse(hat(bewerte(t, prop(201, 'tackles', seite='gast'), einst=e), 'R11'))

    def test_r11_favorit_ueber_ballbesitz(self):
        t = topf()
        t['fs_1x2'] = None
        for i in range(12):
            setze(t, 'heim', i, 'ballbesitz', 72)
            setze(t, 'gast', i, 'ballbesitz', 30)
        self.assertEqual(regeln.lage(t, EINST)['favorit'], 'heim')

    def test_r14_wechsel_deckel_verlangt_eine_stufe_abstand(self):
        t = topf()
        mann(t, 'heim', 3, 101)['min'] = 70
        mann(t, 'heim', 4, 101)['min'] = 68                                           # 2 der letzten 5 Starts vor der 75. Minute raus
        k = bewerte(t, prop(101, 'schuesse', 0.5))                                    # immer 1 Schuss: 1.5 haelt 0 %
        self.assertTrue(hat(k, 'R14'))
        for i in range(12):
            mann(t, 'heim', i, 101)['schuesse'] = 3
            abgleich(sp(t, 'heim', i))
        self.assertTrue(bewerte(t, prop(101, 'schuesse', 0.5))['ok'])                 # naechste Stufe haelt: erlaubt
        mann(t, 'heim', 4, 101)['min'] = 90                                           # nur noch 1 frueher Wechsel
        self.assertEqual(bewerte(t, prop(101, 'schuesse', 0.5))['hinweise'], [])

    def test_r16_minuten_untergrenze_und_stammplatz(self):
        t = topf()
        mann(t, 'heim', 1, 101)['min'] = 60
        self.assertTrue(hat(bewerte(t, prop(101)), 'R16'))
        t = topf()
        for i in (0, 1, 2):
            mann(t, 'heim', i, 101).update(start=False, min=20)                       # nur 2 der letzten 5 in der Startelf
        k = bewerte(t, prop(101))
        self.assertIn('nur 2 von den letzten 5', ' '.join(k['gruende']))

    def test_r17_rueckkehr_nach_ausfall(self):
        t = topf()
        for i in (1, 2, 3):                                                           # 3 Spiele am Stueck nicht im Kader
            m = sp(t, 'heim', i)
            s = regeln.sicht(m, 1)
            m['spieler'][s] = [p for p in m['spieler'][s] if p['id'] != 101]
            abgleich(m)
        k = bewerte(t, prop(101))                                                     # seither 1 volles Spiel
        self.assertTrue(hat(k, 'R17'))
        t2 = topf()
        for i in (2, 3, 4):
            m = sp(t2, 'heim', i)
            s = regeln.sicht(m, 1)
            m['spieler'][s] = [p for p in m['spieler'][s] if p['id'] != 101]
            abgleich(m)
        self.assertFalse(hat(bewerte(t2, prop(101)), 'R17'))                          # 2 volle Spiele zurueck
        mann(t2, 'heim', 0, 101)['min'] = 70
        self.assertTrue(hat(bewerte(t2, prop(101)), 'R17'))                           # eines davon nicht voll

    def test_r17_alte_fehlserie_zaehlt_nicht(self):
        t = topf()
        for i in (6, 7, 8):                                                           # Ende der Serie vor 49 Tagen
            m = sp(t, 'heim', i)
            s = regeln.sicht(m, 1)
            m['spieler'][s] = [p for p in m['spieler'][s] if p['id'] != 101]
        mann(t, 'heim', 0, 101)['min'] = 80
        self.assertFalse(hat(bewerte(t, prop(101)), 'R17'))

    def test_r18_dead_rubber(self):
        tab = [{'team': 1, 'rang': 1, 'punkte': 80, 'offen': 2, 'gruppe': 'L'}, {'team': 2, 'rang': 2, 'punkte': 70, 'offen': 2, 'gruppe': 'L'},
               {'team': 3, 'rang': 3, 'punkte': 60, 'offen': 2, 'gruppe': 'L'}]
        self.assertTrue(regeln.platz_fest(tab, 1))                                    # 70 + 6 < 80
        self.assertTrue(regeln.platz_fest(tab, 2))                                    # kann 1 nicht holen, 3 kann ihn nicht holen
        tab[2]['punkte'] = 65
        self.assertFalse(regeln.platz_fest(tab, 2))                                   # 65 + 6 >= 70
        t = topf()
        t['tabelle'] = [{'team': 1, 'rang': 1, 'punkte': 80, 'offen': 2, 'gruppe': 'L'}, {'team': 2, 'rang': 2, 'punkte': 70, 'offen': 2, 'gruppe': 'L'}]
        for i in range(12):
            mann(t, 'heim', i, 101)['schuesse'] = 3
            abgleich(sp(t, 'heim', i))
        self.assertTrue(hat(bewerte(t, prop(101, 'schuesse', 1.5)), 'R18'))
        self.assertFalse(hat(bewerte(t, prop(101, 'schuesse', 0.5)), 'R18'))

    def test_r19_kantersiege_blaehen_die_quote_auf(self):
        t = topf()
        for i in range(12):
            mann(t, 'heim', i, 101)['schuesse'] = 0
        for i in range(8):                                                            # 8 Treffer in 10, davon 2 in Kantersiegen
            mann(t, 'heim', i, 101)['schuesse'] = 1
        for i in (0, 1):
            setze(t, 'heim', i, 'tore', 5)
        for i in range(12):
            abgleich(sp(t, 'heim', i))
        k = bewerte(t, prop(101, 'schuesse', 0.5))
        self.assertEqual(k['sr'], 80)
        self.assertTrue(hat(k, 'R19'))                                                # ohne die 2 Kantersiege: 6 von 8 = 75 %

    def test_r19_kantersieg_gefahr_heute(self):
        t = topf()
        t['fs_1x2'] = [1.10, 9.0, 21.0]
        self.assertEqual(regeln.lage(t, EINST)['blowout'], 'heim')
        k = bewerte(t, prop(101, 'schuesse', 0.5))
        self.assertIn('R19 Kantersieg-Gefahr', ' '.join(k['gruende']))

    def test_r6_kader_ausfall_aufstellung(self):
        t = topf()
        t['ausfaelle']['heim'].append({'id': 101, 'name': 'S101', 'typ': 'Missing Fixture', 'grund': 'Knee'})
        self.assertTrue(hat(bewerte(t, prop(101)), 'R6'))
        t = topf()
        t['kader']['heim'] = [p for p in t['kader']['heim'] if p['id'] != 101]
        self.assertTrue(hat(bewerte(t, prop(101)), 'R6'))
        t = topf()
        t['aufstellung'] = {'heim': {'start': [102, 103], 'bank': [101]}, 'gast': {'start': [], 'bank': []}}
        self.assertTrue(hat(bewerte(t, prop(101)), 'R6'))
        self.assertFalse(hat(bewerte(t, prop(102)), 'R6'))
        t = topf()
        t['stand'] = T0 - 30 * 60                                                     # 30 Minuten vor Anpfiff, keine Aufstellung
        self.assertTrue(hat(bewerte(t, prop(101)), 'R6'))

    def test_r21_linienbewegung(self):
        t = topf()
        spec = {'art': 'spiel', 'stat': 'ecken', 'richtung': 'over', 'linie': 9.5}
        t['quoten']['ziel']['spiel:ecken:over:9.5'] = 1.50
        self.assertTrue(bewerte(t, spec, start={'spiel:ecken:over:9.5': 1.60})['ok'])
        self.assertTrue(hat(bewerte(t, spec, start={'spiel:ecken:over:9.5': 1.80}), 'R21'))
        t['quoten']['andere']['spiel:ecken:over:9.5'] = [1.70, 1.72, 1.75]
        self.assertTrue(hat(bewerte(t, spec), 'R21'))                                 # klar unter dem Markt
        t['quoten']['andere']['spiel:ecken:over:9.5'] = [1.50, 1.52, 1.55]
        self.assertTrue(bewerte(t, spec)['ok'])


class Zettel(unittest.TestCase):
    def kandidaten(self, t=None, konf=KONF, einst=EINST):
        t = t or topf()
        kand, L = regeln.kandidaten(t, konf, einst)
        return t, kand, L

    def test_r1_r2_legzahl_und_prop_grenzen(self):
        for legs, pmin, pmax in ((2, 0, 0), (4, 2, 3), (6, 1, 1), (3, 3, 3)):
            konf = dict(KONF, legs=legs, props_min=pmin, props_max=pmax, quote_min=1.01)
            t, kand, L = self.kandidaten(konf=konf)
            z = regeln.baue_zettel(t, kand, konf, EINST)
            props = sum(1 for l in z['legs'] if l['ist_prop'])
            self.assertEqual(len(z['legs']), legs)
            self.assertTrue(pmin <= props <= pmax, (legs, pmin, pmax, props))
            self.assertEqual(len({l['gruppe'] for l in z['legs']}), legs)

    def test_r5_nie_mit_ungeprueftem_auffuellen(self):
        t = topf()
        for i in range(12):                                                           # alle Spieler unter der Minuten-Untergrenze
            for s in ('heim', 'gast'):
                for p in sp(t, s, i)['spieler'][regeln.sicht(sp(t, s, i), t['spiel'][s]['id'])]:
                    p['min'] = 50
        konf = dict(KONF, legs=3, props_min=2, props_max=3, quote_min=1.01)
        _, kand, L = self.kandidaten(t, konf)
        z = regeln.baue_zettel(t, kand, konf, EINST)
        self.assertTrue(all(l['ok'] for l in z['legs']))
        self.assertEqual(sum(1 for l in z['legs'] if l['ist_prop']), 0)
        self.assertTrue(any('Spieler-Props' in p for p in z['probleme']))
        self.assertLess(len(z['legs']), 3)

    def test_r4_gleichgewichtung(self):
        a = {'sr': 90, 'marge': 50, 'beleg': 'A', 'quote_art': 'api', 'quote': 1.2, 'id': 'x', 'art': 'spieler'}
        b = dict(a, art='team', id='y')
        self.assertEqual(regeln.guete(a)[:4], regeln.guete(b)[:4])                    # die Art des Marktes zaehlt nicht
        self.assertLess(regeln.guete(dict(a, sr=100)), regeln.guete(b))

    def test_r5_eskalation_bis_zur_untergrenze_nur_mit_geprueften_linien(self):
        t = topf()
        q = t['quoten']['ziel']
        for l, o, u in ((0.5, 1.03, 12.0), (1.5, 1.2, 4.5), (2.5, 1.7, 2.1), (3.5, 2.9, 1.4)):
            q[f'spiel:tore:over:{l}'], q[f'spiel:tore:under:{l}'] = o, u
        q['spiel:ecken:over:9.5'], q['spiel:ecken:under:9.5'] = 1.6, 2.3
        konf = dict(KONF, legs=2, props_min=0, props_max=0, quote_min=2.0, quote_max=3.0)
        _, kand, L = self.kandidaten(t, konf)
        z = regeln.baue_zettel(t, kand, konf, EINST)
        self.assertGreaterEqual(z['quote'], 2.0)
        self.assertTrue(all(l['ok'] and l['sr'] >= 80 for l in z['legs']))
        self.assertTrue(z['schritte'])
        self.assertFalse(z['probleme'])
        konf = dict(konf, quote_min=500.0, quote_max=600.0)
        z = regeln.baue_zettel(t, kand, konf, EINST)
        self.assertTrue(any('Untergrenze' in p for p in z['probleme']))
        self.assertTrue(all(l['ok'] for l in z['legs']))

    def test_r7_redo_nimmt_andere_maerkte(self):
        konf = dict(KONF, quote_min=1.01)
        t, kand, L = self.kandidaten(konf=konf)
        z1 = regeln.baue_zettel(t, kand, konf, EINST)
        z2 = regeln.baue_zettel(t, kand, konf, EINST, ausgeschlossen={l['gruppe'] for l in z1['legs']})
        self.assertEqual(len(z2['legs']), 3)
        self.assertFalse({l['gruppe'] for l in z1['legs']} & {l['gruppe'] for l in z2['legs']})

    def test_r12_tor_kopplung(self):
        t = topf()
        for i in range(12):                                                           # Spieler schiesst nur in torreichen Spielen
            viel = i in (0, 1, 2)
            setze(t, 'heim', i, 'tore', 4 if viel else 1)
            setze(t, 'heim', i, 'tore', 0, wer='gegner')
            mann(t, 'heim', i, 101)['schuesse'] = 1 if not viel else 0
            abgleich(sp(t, 'heim', i))
        L = regeln.lage(t, EINST)
        p = regeln.bewerte(t, KONF, EINST, L, prop(101, 'schuesse', 0.5))
        self.assertEqual(p['sr'], 70)
        over = regeln.bewerte(t, KONF, EINST, L, {'art': 'team', 'seite': 'heim', 'stat': 'tore', 'richtung': 'over', 'linie': 2.5})
        under = regeln.bewerte(t, KONF, EINST, L, {'art': 'team', 'seite': 'heim', 'stat': 'tore', 'richtung': 'under', 'linie': 2.5})
        konf = dict(KONF, min_sr=70)
        self.assertTrue(regeln.tor_kopplung(t, [p, over], konf))                      # in den 3 Spielen mit 3+ Toren: 0 %
        self.assertFalse(regeln.tor_kopplung(t, [p, under], konf))                    # in den 7 Spielen darunter: 100 %

    def test_vertraeglichkeit(self):
        v = regeln.vertraeglich
        mk = lambda art, stat, r, l, seite=None, pid=None: {'art': art, 'stat': stat, 'richtung': r, 'linie': l, 'seite': seite, 'pid': pid,
                                                            'gruppe': f'{art}:{seite}:{stat}:{pid}'}
        self.assertFalse(v(mk('spiel', 'tore', 'over', 0.5), mk('team', 'tore', 'over', 0.5, 'heim')))      # Team-Tor erfuellt Spiel-Tor
        self.assertTrue(v(mk('spiel', 'tore', 'over', 2.5), mk('team', 'tore', 'over', 0.5, 'heim')))
        self.assertFalse(v(mk('spiel', 'ecken', 'over', 8.5), mk('spiel', 'ecken', 'under', 12.5)))         # selbe Gruppe
        self.assertFalse(v(mk('spiel', 'tore', 'over', 1.5), mk('team', 'tore', 'under', 2.5, 'gast')))     # Over und Under gemischt
        self.assertFalse(v(mk('team', 'schuesse', 'over', 1.5, 'heim'), mk('spieler', 'schuesse', 'over', 1.5, 'heim', 7)))
        self.assertTrue(v(mk('team', 'schuesse', 'over', 9.5, 'heim'), mk('spieler', 'schuesse', 'over', 1.5, 'heim', 7)))
        self.assertTrue(v(mk('team', 'schuesse', 'over', 1.5, 'gast'), mk('spieler', 'schuesse', 'over', 1.5, 'heim', 7)))
        erg = {'art': 'ergebnis', 'typ': 'sieg_heim', 'gruppe': 'ergebnis'}
        self.assertFalse(v(erg, mk('team', 'tore', 'under', 0.5, 'heim')))
        self.assertFalse(v(erg, {'art': 'ergebnis', 'typ': 'dc_1x', 'gruppe': 'ergebnis'}))

    def test_r8_confidence(self):
        konf = dict(KONF, quote_min=1.01)
        t, kand, L = self.kandidaten(konf=konf)
        z = regeln.baue_zettel(t, kand, konf, EINST)
        wert, zeilen = regeln.confidence(z, L, t, EINST)
        self.assertTrue(0 <= wert <= 100)
        # alle Legs 100 %: 60 + 10 (kein Karten-Leg) + 6 (Ruhetage 7/7) + 5 (kein H2H) + Sicherheitsabstand - Abzuege
        erwartet = 60 + 10 + 6 + 5 + 10 * sum(l['marge'] for l in z['legs']) / len(z['legs']) / 100 - 2 * sum(1 for l in z['legs'] if l['beleg'] == 'B')
        self.assertEqual(wert, round(erwartet))
        self.assertEqual(regeln.confidence({'legs': []}, L, t, EINST)[0], 0)

    def test_quotenschaetzung(self):
        q = {'spiel:ecken:over:9.5': 1.9, 'spiel:ecken:under:9.5': 1.9}
        spec = lambda r, l: {'art': 'spiel', 'stat': 'ecken', 'richtung': r, 'linie': l}
        a, b, c = (regeln.quote_schaetzen(q, spec('over', l)) for l in (7.5, 9.5, 11.5))
        self.assertTrue(a < b < c)
        self.assertAlmostEqual(b, 1.9, delta=0.02)
        self.assertGreater(regeln.quote_schaetzen(q, spec('under', 7.5)), regeln.quote_schaetzen(q, spec('under', 11.5)))
        self.assertIsNone(regeln.quote_schaetzen(q, {'art': 'spiel', 'stat': 'karten', 'richtung': 'over', 'linie': 3.5}))
        self.assertIsNone(regeln.quote_schaetzen(q, prop()))


class Daten(unittest.TestCase):
    def test_zuordnung_ueber_anstosszeiten(self):
        af = [{'teams': {'home': {'id': h}, 'away': {'id': g}}, 'fixture': {'timestamp': 1000 + r * 10}}
              for r, paare in enumerate([[(1, 2), (3, 4)], [(2, 3), (4, 1)], [(1, 3), (2, 4)], [(3, 1), (4, 2)], [(2, 1), (4, 3)], [(3, 2), (1, 4)]])
              for h, g in paare]
        um = {1: 91, 2: 92, 3: 93, 4: 94}
        fs = [{'homeID': um[f['teams']['home']['id']], 'awayID': um[f['teams']['away']['id']], 'date_unix': f['fixture']['timestamp']} for f in af]
        self.assertEqual(daten.team_zuordnung(af, fs), um)

    def test_spielerzuordnung_nur_eindeutig(self):
        kader = [{'id': 1, 'name': 'B. Saka'}, {'id': 2, 'name': 'M. Odegaard'}, {'id': 3, 'name': 'J. Timber'}, {'id': 4, 'name': 'Q. Timber'}]
        self.assertEqual(daten.spieler_zuordnen('Bukayo Saka', kader), 1)
        self.assertEqual(daten.spieler_zuordnen('Martin Ødegaard', kader), 2)
        self.assertEqual(daten.spieler_zuordnen('Jurrien Timber', kader), 3)
        self.assertIsNone(daten.spieler_zuordnen('Timber', kader))
        self.assertIsNone(daten.spieler_zuordnen('Erling Haaland', kader))

    def test_fs_werte_unbekannt_ist_nicht_null(self):
        m = {'id': 1, 'homeGoalCount': 2, 'awayGoalCount': 0, 'team_a_corners': -1, 'team_b_corners': 4, 'team_a_yellow_cards': 1,
             'team_a_red_cards': 0, 'freekicks_recorded': 0, 'team_a_freekicks': 0}
        w = daten.werte_aus_fs(m)
        self.assertIsNone(w['heim']['ecken'])
        self.assertEqual(w['gast']['ecken'], 4)
        self.assertIsNone(w['heim']['freistoesse'])
        self.assertEqual(daten.werte_aus_fs(m, gedreht=True)['gast']['tore'], 2)


if __name__ == '__main__':
    unittest.main()
