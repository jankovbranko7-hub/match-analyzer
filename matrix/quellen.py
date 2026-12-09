#!/usr/bin/env python3
"""Abruf der beiden Datenquellen fuer die Bet Builder Matrix (matrix/MATRIX.md).

  API-Football  v3.football.api-sports.io   - der Proxy der Umgebung setzt den Schluessel.
  FootyStats    api.football-data-api.com   - Schluessel aus der Umgebung (FOOTYSTATS_KEY oder APIKEY).

Schluessel werden nie ausgegeben, geloggt oder gespeichert. Fehlertexte nennen nie die Adresse.
Antworten liegen kurz im Zwischenspeicher (ausgabe/matrix/cache), damit REDO und Pruefung das
Tageslimit nicht doppelt belasten; `frisch=True` umgeht ihn.
"""
import hashlib, json, os, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request

AF = "https://v3.football.api-sports.io/"
FS = "https://api.football-data-api.com/"
WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(WURZEL, 'ausgabe', 'matrix', 'cache')
ZAEHLER = {'af': 0, 'fs': 0}
FRISCH = False  # von pruefung.py gesetzt: nichts aus dem Zwischenspeicher
# Buchstaben, die die Unicode-Zerlegung nicht aufloest
SONDER = str.maketrans({'ø': 'o', 'đ': 'd', 'ł': 'l', 'ß': 'ss', 'æ': 'ae', 'œ': 'oe', 'ı': 'i', 'þ': 'th', 'ð': 'd'})


class Quelle(Exception):
    pass


def http(url, kopf=None):
    for versuch in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0', **(kopf or {})})
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and versuch < 2:
                time.sleep(3 * (versuch + 1))
                continue
            raise Quelle(f"HTTP {e.code}")
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ConnectionError) as e:
            if versuch < 2:
                time.sleep(3 * (versuch + 1))
                continue
            raise Quelle(type(e).__name__)


def _cache(name, params, ttl, hole):
    """ttl in Sekunden; 0 = nie zwischenspeichern."""
    if FRISCH or not ttl:
        return hole()
    os.makedirs(CACHE, exist_ok=True)
    h = hashlib.sha256(json.dumps([name, sorted(params.items())]).encode()).hexdigest()[:24]
    pfad = os.path.join(CACHE, h + '.json')
    if os.path.exists(pfad) and time.time() - os.path.getmtime(pfad) < ttl:
        with open(pfad) as f:
            return json.load(f)
    d = hole()
    with open(pfad, 'w') as f:
        json.dump(d, f)
    return d


def af(pfad, ttl=900, **params):
    """API-Football: gibt die Liste `response` zurueck (alle Seiten)."""
    def hole():
        aus, seite = [], 1
        while True:
            p = dict(params)
            if seite > 1:
                p['page'] = seite
            ZAEHLER['af'] += 1
            d = http(AF + pfad + ('?' + urllib.parse.urlencode(p) if p else ''), {'x-apisports-key': 'proxy'})
            fehler = d.get('errors')
            if fehler:
                raise Quelle(f"API-Football meldet bei {pfad}: {json.dumps(fehler)[:200]}")
            r = d.get('response')
            if isinstance(r, list):
                aus.extend(r)
            else:
                return r
            gesamt = (d.get('paging') or {}).get('total') or 1
            if seite >= gesamt or seite >= 8:
                return aus
            seite += 1
    return _cache('af:' + pfad, params, ttl, hole)


def fs(endpoint, ttl=900, **params):
    """FootyStats: gibt `data` zurueck (alle Seiten)."""
    key = os.environ.get('FOOTYSTATS_KEY') or os.environ.get('APIKEY')
    if not key:
        raise Quelle("FootyStats-Schluessel fehlt: in den Umgebungseinstellungen als APIKEY hinterlegen.")

    def hole():
        aus, seite = [], 1
        while True:
            p = {**params, 'key': key}
            if seite > 1:
                p['page'] = seite
            ZAEHLER['fs'] += 1
            try:
                d = http(FS + endpoint + '?' + urllib.parse.urlencode(p))
            except Quelle as e:
                if '417' in str(e):
                    raise Quelle("HTTP 417: Stundenlimit von FootyStats erreicht - warten, nicht sofort erneut abfragen.")
                raise Quelle(f"FootyStats-Fehler bei {endpoint}: {e}")
            if not d.get('success', True):
                raise Quelle(f"FootyStats-Fehler bei {endpoint}: {str(d.get('message'))[:120]}")
            daten = d.get('data')
            if not isinstance(daten, list):
                return daten
            aus.extend(daten)
            pager = d.get('pager') or {}
            if seite >= (pager.get('max_page') or 1) or seite >= 8:
                return aus
            seite += 1
    return _cache('fs:' + endpoint, params, ttl, hole)


def norm(s):
    """Name ohne Akzente, klein, nur Buchstaben und Ziffern mit Leerzeichen."""
    s = str(s or '').lower().translate(SONDER)
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', ' ', s)).strip()


def zahl(v):
    """Zahl aus einem API-Wert; None bleibt None, '40%' wird 40, negative FootyStats-Werte (= unbekannt) werden None."""
    if v is None or v == '':
        return None
    try:
        x = float(str(v).rstrip('%'))
    except ValueError:
        return None
    if x < 0:
        return None
    return int(x) if x == int(x) else x


if __name__ == '__main__':
    sys.exit("Dieses Modul wird von matrix.py benutzt.")
