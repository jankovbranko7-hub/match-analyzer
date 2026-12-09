#!/usr/bin/env python3
"""Unabhaengige Gegenrechnung des letzten Zettels eines Spiels (matrix/MATRIX.md, Abschnitt Pruefungen).

    python3 matrix/pruefung.py 1557507

Rechnet jedes Leg noch einmal - auf einem anderen Weg als matrix.py:
  * frische Abrufe, nichts aus dem Zwischenspeicher;
  * andere Endpunkte von API-Football (Spielplan je Team, Statistik und Spieler je Spiel einzeln);
  * FootyStats-Teams ueber den Namen zugeordnet statt ueber die Anstosszeiten;
  * eigene Zaehlung der Treffer, ohne eine Zeile aus regeln.py oder daten.py.
Dann prueft es die Vorgaben (Leg-Zahl, Prop-Grenzen, Mindest-Trefferquote, 90 % bei Over 1.5, keine doppelte
Statistik, Quoten-Untergrenze) und die Ausfall-Liste. Jede Abweichung steht als ABWEICHUNG da; Rueckgabewert 1.
"""
import difflib, json, os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import quellen  # noqa: E402  (nur der Abruf)
from quellen import af, fs, norm, zahl  # noqa: E402

quellen.FRISCH = True
AF_NAME = {'ecken': 'Corner Kicks', 'schuesse': 'Total Shots', 'aufs_tor': 'Shots on Goal', 'fouls': 'Fouls'}
FS_FELD = {'ecken': 'team_{}_corners', 'schuesse': 'team_{}_shots', 'aufs_tor': 'team_{}_shotsOnTarget', 'fouls': 'team_{}_fouls'}
SPIELER_FELD = {'schuesse': ('shots', 'total'), 'aufs_tor': ('shots', 'on'), 'tackles': ('tackles', 'total'),
                'fouls': ('fouls', 'committed'), 'gefoult': ('fouls', 'drawn')}
ZWEI_SEITEN = ('tore', 'ecken', 'schuesse', 'aufs_tor')
_statistik, _spieler = {}, {}


def statistik(fid):
    if fid not in _statistik:
        _statistik[fid] = {x['team']['id']: {s['type']: s['value'] for s in x['statistics']} for x in af('fixtures/statistics', fixture=fid)}
    return _statistik[fid]


def spieler(fid):
    if fid not in _spieler:
        _spieler[fid] = {x['team']['id']: x['players'] for x in af('fixtures/players', fixture=fid)}
    return _spieler[fid]


def af_wert(f, team, stat):
    """Wert eines Teams in einem Spiel laut API-Football."""
    if stat == 'tore':
        voll = f['score']['fulltime']
        return voll['home'] if f['teams']['home']['id'] == team else voll['away']
    st = statistik(f['fixture']['id']).get(team)
    if st is None:
        return None
    if stat == 'karten':
        return int(zahl(st.get('Yellow Cards')) or 0) + int(zahl(st.get('Red Cards')) or 0)
    if stat == 'tackles':
        return sum(int(zahl(p['statistics'][0]['tackles']['total']) or 0) for p in spieler(f['fixture']['id']).get(team, []))
    return int(zahl(st.get(AF_NAME[stat])) or 0)


def fs_wert(m, ist_heim, stat):
    if m is None:
        return None
    ab = 'a' if ist_heim else 'b'
    if stat == 'tore':
        return zahl(m['homeGoalCount' if ist_heim else 'awayGoalCount'])
    if stat == 'karten':
        g, r = zahl(m.get(f'team_{ab}_yellow_cards')), zahl(m.get(f'team_{ab}_red_cards'))
        return None if g is None or r is None else g + r
    if stat == 'tackles':
        return None
    return zahl(m.get(FS_FELD[stat].format(ab)))


def gegner(f, team):
    return f['teams']['away']['id'] if f['teams']['home']['id'] == team else f['teams']['home']['id']


class Pruefung:
    def __init__(self, fid):
        pfad = os.path.join(quellen.WURZEL, 'ausgabe', 'matrix', str(fid), 'zustand.json')
        if not os.path.exists(pfad):
            sys.exit("Für dieses Spiel gibt es keinen Zettel (ausgabe/matrix/<Nummer>/zustand.json fehlt).")
        with open(pfad) as fh:
            z = json.load(fh)
        self.konf, self.runde = z['konf'], z['runden'][-1]
        with open(os.path.join(os.path.dirname(pfad), 'topf.json')) as fh:
            self.fs_saison = json.load(fh)['spiel'].get('fs_saison')
        self.ziel = af('fixtures', id=fid)[0]
        self.liga, self.saison = self.ziel['league']['id'], self.ziel['league']['season']
        self.anstoss = self.ziel['fixture']['timestamp']
        self.team = {'heim': self.ziel['teams']['home'], 'gast': self.ziel['teams']['away']}
        self.fs_spiele = fs('league-matches', season_id=self.fs_saison, max_per_page=1000) if self.fs_saison else []
        self.fs_namen = {}
        for m in self.fs_spiele:
            self.fs_namen[m['homeID']] = m['home_name']
            self.fs_namen[m['awayID']] = m['away_name']
        self._plan, self.fehler, self.zeilen = {}, [], []

    def plan(self, team):
        """Die beendeten Spiele des Teams in diesem Wettbewerb vor dem Anpfiff, neueste zuerst."""
        if team not in self._plan:
            alle = []
            for s in (self.saison, self.saison - 1, self.saison - 2):
                alle += [f for f in af('fixtures', team=team, league=self.liga, season=s)
                         if f['fixture']['status']['short'] in ('FT', 'AET', 'PEN') and f['fixture']['timestamp'] < self.anstoss]
                if len(alle) >= 20:
                    break
            self._plan[team] = sorted(alle, key=lambda f: -f['fixture']['timestamp'])
        return self._plan[team]

    def fs_spiel(self, f):
        """Dasselbe Spiel bei FootyStats: gleiche Anstosszeit, Namen beider Teams aehnlich."""
        def gleich(a, b):
            a, b = norm(a), norm(b)
            return a in b or b in a or difflib.SequenceMatcher(None, a, b).ratio() > 0.55
        treffer = [m for m in self.fs_spiele if m.get('status') == 'complete' and m['date_unix'] == f['fixture']['timestamp']
                   and gleich(m['home_name'], f['teams']['home']['name']) and gleich(m['away_name'], f['teams']['away']['name'])]
        return treffer[0] if len(treffer) == 1 else None

    def trifft(self, l, wert):
        return wert > l['linie'] if l['richtung'] == 'over' else wert < l['linie']

    def zaehle(self, l, team, modus):
        """Treffer in den letzten 10 Spielen eines Teams - je Quelle. modus: summe, eigen, zugelassen, diff."""
        stat = 'tore' if l['art'] == 'ergebnis' else l['stat']
        t_af, t_fs, n = 0, 0, 0
        for f in self.plan(team)[:10]:
            n += 1
            ist_heim = f['teams']['home']['id'] == team
            m = self.fs_spiel(f)
            paare = []
            for quelle in ('af', 'fs'):
                if quelle == 'af':
                    a, b = af_wert(f, team, stat), af_wert(f, gegner(f, team), stat)
                else:
                    a, b = fs_wert(m, ist_heim, stat), fs_wert(m, not ist_heim, stat)
                if a is None or b is None:
                    paare.append(None)
                    continue
                if modus == 'summe':
                    paare.append(self.trifft(l, a + b))
                elif modus == 'eigen':
                    paare.append(self.trifft(l, a))
                elif modus == 'zugelassen':
                    paare.append(self.trifft(l, b))
                else:
                    paare.append(a - b)
            if modus == 'diff':
                paare = [None if p is None else self.diff_treffer(l, p, team) for p in paare]
            t_af += bool(paare[0])
            t_fs += bool(paare[1])
            if paare[0] is None:
                self.fehler.append(f"{l['text']}: Wert von API-Football fehlt in einem Spiel")
            if stat != 'tackles' and paare[1] is not None and paare[0] != paare[1]:
                self.fehler.append(f"{l['text']}: Quellen widersprechen sich am {f['fixture']['date'][:10]}")
            if stat != 'tackles' and paare[1] is None:
                self.fehler.append(f"{l['text']}: FootyStats-Wert fehlt am {f['fixture']['date'][:10]} – nicht doppelt belegt")
        return t_af, n

    def diff_treffer(self, l, d, team):
        ist_heimteam = team == self.team['heim']['id']
        if l['art'] == 'rennen':
            eigenes = team == self.team[l['seite']]['id']
            return d > 0 if eigenes else d < 0
        aus = 'S' if d > 0 else 'U' if d == 0 else 'N'
        erlaubt = {'sieg_heim': ('S', 'N'), 'remis': ('U', 'U'), 'sieg_gast': ('N', 'S'), 'dc_1x': ('SU', 'NU'),
                   'dc_12': ('SN', 'SN'), 'dc_x2': ('UN', 'SU')}[l['typ']]
        return aus in erlaubt[0 if ist_heimteam else 1]

    def schiri_teil(self, l):
        name = norm((self.ziel['fixture'].get('referee') or '').split(',')[0])
        if not name:
            return None
        alle = [f for f in af('fixtures', league=self.liga, season=self.saison)
                if f['fixture']['status']['short'] in ('FT', 'AET', 'PEN') and f['fixture']['timestamp'] < self.anstoss
                and norm((f['fixture'].get('referee') or '').split(',')[0]) == name]
        alle = sorted(alle, key=lambda f: -f['fixture']['timestamp'])[:10]
        if len(alle) < 5:
            return None
        t = sum(1 for f in alle if self.trifft(l, af_wert(f, f['teams']['home']['id'], 'karten') + af_wert(f, f['teams']['away']['id'], 'karten')))
        return t, len(alle)

    def spieler_leg(self, l):
        team = self.team[l['seite']]['id']
        a, b = SPIELER_FELD[l['stat']]
        treffer, n = 0, 0
        for f in self.plan(team):
            reihe = spieler(f['fixture']['id']).get(team) or []
            p = next((x for x in reihe if x['player']['id'] == l['pid']), None)
            if not p or not (zahl(p['statistics'][0]['games']['minutes']) or 0) > 0:
                continue
            n += 1
            wert = int(zahl(p['statistics'][0][a][b]) or 0)
            abzug = 0
            if l['stat'] in ('schuesse', 'aufs_tor', 'fouls'):
                summe = sum(int(zahl(x['statistics'][0][a][b]) or 0) for x in reihe)
                m = self.fs_spiel(f)
                zweite = fs_wert(m, f['teams']['home']['id'] == team, l['stat'])
                if zweite is None:
                    self.fehler.append(f"{l['text']}: Summenprobe am {f['fixture']['date'][:10]} nicht möglich (FootyStats-Wert fehlt)")
                elif l['stat'] == 'schuesse':
                    geblockt = int(zahl(statistik(f['fixture']['id'])[team].get('Blocked Shots')) or 0)
                    abzug = min(abs(summe - zweite), abs(summe - (zweite - geblockt)))
                else:
                    abzug = abs(summe - zweite)
            treffer += wert - abzug > l['linie']
            if n == 10:
                break
        return [(treffer, n)]

    def teile(self, l):
        h, g = self.team['heim']['id'], self.team['gast']['id']
        if l['art'] == 'spieler':
            return self.spieler_leg(l)
        if l['art'] == 'spiel':
            aus = [self.zaehle(l, h, 'summe'), self.zaehle(l, g, 'summe')]
            if l['stat'] == 'karten':
                s = self.schiri_teil(l)
                if s:
                    aus.append(s)
            return aus
        if l['art'] in ('ergebnis', 'rennen'):
            return [self.zaehle(l, h, 'diff'), self.zaehle(l, g, 'diff')]
        eigen = self.team[l['seite']]['id']
        anderes = g if eigen == h else h
        aus = [self.zaehle(l, eigen, 'eigen')]
        if l['stat'] in ZWEI_SEITEN:
            aus.append(self.zaehle(l, anderes, 'zugelassen'))
        return aus

    def lauf(self):
        k, legs = self.konf, self.runde['legs']
        print(f"Gegenrechnung: {self.team['heim']['name']} – {self.team['gast']['name']} · Zettel mit {len(legs)} Legs\n")
        for l in legs:
            teile = self.teile(l)
            sr = min((t * 100 // n) if n else 0 for t, n in teile)
            text = ', '.join(f"{t}/{n}" for t, n in teile)
            ok = sr == l['sr'] and all(n == 10 for t, n in teile[:2 if l['art'] != 'spieler' else 1])
            self.zeilen.append((ok, f"{l['text']}: Zettel {l['sr']} %, Gegenrechnung {sr} % ({text})"))
            if not ok:
                self.fehler.append(f"{l['text']}: Trefferquote weicht ab (Zettel {l['sr']} %, Gegenrechnung {sr} %, {text})")
            if sr < k['min_sr']:
                self.fehler.append(f"{l['text']}: {sr} % liegt unter der Mindest-Trefferquote {k['min_sr']} %")
            if l.get('richtung') == 'over' and l.get('linie') == 1.5 and sr < 90:
                self.fehler.append(f"{l['text']}: Over-1.5-Linie mit {sr} % unter 90 %")
        for ok, z in self.zeilen:
            print(('  OK          ' if ok else '  ABWEICHUNG  ') + z)
        # Vorgaben
        props = sum(1 for l in legs if l['art'] == 'spieler')
        pruefe = [
            (len(legs) == k['legs'] and 2 <= len(legs) <= 6, f"Leg-Zahl {len(legs)} (verlangt {k['legs']}, erlaubt 2–6)"),
            (k['props_min'] <= props <= k['props_max'], f"Spieler-Props {props} (verlangt {k['props_min']}–{k['props_max']})"),
            (len({l['gruppe'] for l in legs}) == len(legs), "jede Statistik je Team/Spieler nur einmal"),
        ]
        produkt = 1.0
        for l in legs:
            produkt *= l.get('quote') or 1.0
        pruefe.append((abs(round(produkt, 2) - self.runde['quote']) < 0.011, f"Richtwert der Gesamtquote {self.runde['quote']} = Produkt der Einzelquoten {produkt:.2f}"))
        maß = self.runde.get('quote_app') or self.runde['quote']
        pruefe.append((maß >= k['quote_min'], f"Quoten-Untergrenze {k['quote_min']} ({'echte Quote' if self.runde.get('quote_app') else 'Richtwert'} {maß})"))
        # Ausfaelle und Aufstellung, frisch
        verletzt = {x['player']['id']: x['player'] for x in af('injuries', fixture=self.ziel['fixture']['id'])}
        start = {x['player']['id'] for l in (self.ziel.get('lineups') or []) for x in (l.get('startXI') or [])}
        for l in legs:
            if l['art'] == 'spieler':
                pruefe.append((l['pid'] not in verletzt, f"{l['name']} steht nicht auf der Ausfall-Liste"))
                if start:
                    pruefe.append((l['pid'] in start, f"{l['name']} steht in der bestätigten Startelf"))
        print()
        for ok, text in pruefe:
            print(('  OK          ' if ok else '  ABWEICHUNG  ') + text)
            if not ok:
                self.fehler.append(text)
        print(f"\n[Abrufe: API-Football {quellen.ZAEHLER['af']}, FootyStats {quellen.ZAEHLER['fs']}]")
        if self.fehler:
            print(f"\nERGEBNIS: {len(self.fehler)} ABWEICHUNG(EN)")
            for f in dict.fromkeys(self.fehler):
                print('  - ' + f)
            return 1
        print("\nERGEBNIS: Gegenrechnung stimmt mit dem Zettel überein – alle Vorgaben erfüllt.")
        return 0


if __name__ == '__main__':
    if len(sys.argv) != 2 or not sys.argv[1].isdigit():
        sys.exit(__doc__)
    try:
        sys.exit(Pruefung(int(sys.argv[1])).lauf())
    except quellen.Quelle as e:
        sys.exit(f"Abbruch: {e}")
