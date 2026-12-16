#!/usr/bin/env python3
"""Die Datensätze: laden, ergänzen, verknüpfen, speichern.

Je Forebet-Seite ein Datensatz in forebet/daten/ (eine Zeile je beendetem Spiel, so wie
Forebet es zeigte). Beim Laden bekommt jedes Spiel die abgeleiteten Angaben dazu:

  ta, tb        getippte Tore Heim, Gast          hg, ag     tatsächliche Tore
  rft           Ausgang: '1', 'X' oder '2'        btts       beide haben getroffen
  tore          Tore zusammen                     rht        Stand zur Pause: '1', 'X', '2'
  rkl           tatsächlicher Halbzeit/Endstand, z. B. 'X/1'
  nur „Halbzeit/Endstand“:  kl   getippte Klasse, z. B. '1/1'
  nur „1X2“:                d    Abstand = Heim-Zahl minus Gast-Zahl
                            pt   Zahl des Tipps (die größte der drei)

Nicht Teil des Systems „Spielbild“ – siehe forebet/README.md.
"""
import json, os, re, unicodedata
import seiten
from ligen import top_liga

ORDNER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'daten')


def pfad(seite):
    return os.path.join(ORDNER, seite.datei)


def norm(t):
    """Teamname ohne Akzente, Leerzeichen, Groß/Klein – zum Wiederfinden desselben Spiels."""
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', t or '').lower())


def schluessel(s):
    return (s['tag'], norm(s['h']), norm(s['g']))


def tag_key(tag):
    return (tag[6:], tag[3:5], tag[:2])


def zeit_key(s):
    return tag_key(s['tag']) + ((s['zeit'] or '').zfill(5),)


def ausgang(a, b):
    return '1' if a > b else '2' if b > a else 'X'


def ergaenze(s, seite):
    """Abgeleitete Angaben (siehe oben). Geht auch für noch nicht beendete Spiele."""
    s['ta'], s['tb'] = (int(v) for v in s['ts'].split('-'))
    if seite is seiten.HTFT:
        s['kl'] = '%s/%s' % (s['tht'], s['tft'])
    elif seite is seiten.X12:
        s['d'] = s['p1'] - s['p2']
        s['pt'] = max(s['p1'], s['px'], s['p2'])
    if s.get('ft'):
        s['hg'], s['ag'] = (int(v) for v in s['ft'].split('-'))
        s['rft'] = ausgang(s['hg'], s['ag'])
        s['btts'] = s['hg'] > 0 and s['ag'] > 0
        s['tore'] = s['hg'] + s['ag']
        if s.get('ht'):
            s['rht'] = ausgang(*(int(v) for v in s['ht'].split('-')))
            s['rkl'] = '%s/%s' % (s['rht'], s['rft'])
    return s


def roh(seite):
    """Datensatz, wie er gespeichert ist."""
    p = pfad(seite)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []


def lade(seite, nur_top=True):
    """Beendete Spiele einer Seite, ergänzt. nur_top: nur 1./2. Ligen ohne Jugend und Frauen."""
    D = [ergaenze(s, seite) for s in roh(seite)]
    return [s for s in D if top_liga(s)] if nur_top else D


def verknuepfe(a, b):
    """Spiele, die in beiden Listen stehen -> Liste von Paaren (Spiel aus a, Spiel aus b)."""
    B = {schluessel(s): s for s in b}
    return [(s, B[schluessel(s)]) for s in a if schluessel(s) in B]


def speichere(seite, D):
    D.sort(key=lambda s: zeit_key(s) + (s['h'],))
    os.makedirs(ORDNER, exist_ok=True)
    with open(pfad(seite), 'w', encoding='utf-8') as f:
        f.write('[\n' + ',\n'.join(json.dumps(s, ensure_ascii=False) for s in D) + '\n]\n')


def nimm_auf(seite, spiele, D, da):
    """Hängt die beendeten, vollständig gelesenen Spiele an D an (da = Schlüssel, die schon
    drin sind). -> (neu, schon vorhanden, nicht beendet oder unvollständig)"""
    neu = schon = offen = 0
    for s in spiele:
        if not seite.vollstaendig(s):
            offen += 1
        elif schluessel(s) in da:
            schon += 1
        else:
            da.add(schluessel(s))
            D.append({f: s[f] for f in seite.felder})
            neu += 1
    return neu, schon, offen
