#!/usr/bin/env python3
"""System H („Schattenmarkt“) – Tagesliste und Tippbuch für den Probelauf nach vorn.

  liste       holt die laufenden Spielzeiten frisch, rechnet für alle Spiele der nächsten Tage die Ecken-Märkte durch und nennt
              die **Kandidaten**: Wetten, bei denen das Modell zur Quote im FootyStats-Feld mindestens 2 % Vorteil sieht. Für
              jeden Kandidaten: Wahrscheinlichkeit des Modells, **Mindestquote** (unter ihr nicht spielen) und – aus dem
              Quotenvergleich des Spiels – die Preise echter Anbieter in diesem Moment. Mit --eintragen wandert alles ins
              Tippbuch `system-h/tipps.jsonl` und in `system-h/JJJJ-MM-TT.md`.
  auswertung  trägt die Ergebnisse nach und rechnet den Ertrag: zur Quote im FootyStats-Feld, zum besten echten Preis (nur wo
              er die Mindestquote erreichte) und je Anbieter.

Aufruf:  python3 -I werkzeuge/h_tag.py liste --cache <Ordner> [--tage 3] [--ligen bundesliga,premier] [--eintragen]
         python3 -I werkzeuge/h_tag.py auswertung --cache <Ordner>
Braucht das Endmodell in `system-h/modell/` (`h_schatten.py --cache <Ordner> --speichern system-h/modell`).
Probelauf – **kein Gewinnversprechen**; das bei jeder Liste dazusagen.
"""
import argparse
import collections
import json
import math
import os
import subprocess
import sys
import time

import lightgbm as lgb
import numpy as np

S = os.path.dirname(os.path.abspath(__file__))
W = os.path.dirname(S)
sys.path.insert(0, S)
import c_quer as cq  # noqa: E402
import h_schatten as hs  # noqa: E402

P = print
VORTEIL = 0.02
MODELL = os.path.join(W, "system-h", "modell")
BUCH = os.path.join(W, "system-h", "tipps.jsonl")
os.environ["TZ"] = "Europe/Berlin"
time.tzset()
# Markt → (Name der Gegenseite, Schlüssel im Quotenvergleich Ja, Nein)
SEITEN = {"Ecken über 8,5": ("Ecken unter 8,5", "Over 8.5", "Under 8.5"), "Ecken über 9,5": ("Ecken unter 9,5", "Over 9.5", "Under 9.5"),
          "Ecken über 10,5": ("Ecken unter 10,5", "Over 10.5", "Under 10.5"), "Ecken: Heim mehr": (None, ("Home", "1"), None),
          "Ecken: Gast mehr": (None, ("Away", "2"), None)}


def zahl(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def frisch(cache):
    subprocess.run([sys.executable, "-I", os.path.join(S, "h_daten.py"), "holen", "--cache", cache, "--frisch-laufend"], capture_output=True)


def echte_preise(mid):
    """Quotenvergleich eines Spiels: {(Gruppe, Schlüssel): {Anbieter: Quote}} für die Ecken-Märkte; None, wenn nicht abrufbar."""
    out = subprocess.run([os.path.join(S, "fs.sh"), "match", f"match_id={mid}"], capture_output=True, text=True).stdout
    if "__HTTP 200" not in out:
        return None
    oc = (json.loads(out[:out.rfind("__HTTP")]).get("data") or {}).get("odds_comparison") or {}
    erg = collections.defaultdict(dict)
    for g, art in (("Corners", "ou"), ("Corners Over Under", "ou"), ("Corners 1X2", "3"), ("Corners 1x2", "3")):
        for k, v in (oc.get(g) or {}).items():
            if isinstance(v, dict):
                for a, x in v.items():
                    if zahl(x) > 1:
                        erg[(art, k)]["Pinnacle" if a == "Pncl" else a] = zahl(x)
    return erg


def preise_fuer(ep, key):
    if ep is None or key is None:
        return {}
    art = "ou" if isinstance(key, str) else "3"
    w = {}
    for k in ((key,) if isinstance(key, str) else key):
        w.update(ep.get((art, k), {}))
    return w


def kandidaten(cache, tage, ligen):
    meta = json.load(open(os.path.join(MODELL, "meta.json")))
    X, namen, ziele, per, genug, saison, sp = hs.merkmale(cache, mit_offenen=True)
    if namen != meta["namen"] or sorted({m["liga"] for m in sp}) != meta["ligen"]:
        sys.exit("Merkmale oder Ligen passen nicht zum abgelegten Endmodell – Endmodell neu ablegen (h_schatten.py --speichern).")
    jetzt = time.time()
    offen = np.array([m["status"] != "complete" and jetzt < m["date_unix"] <= jetzt + tage * 86400
                      and (not ligen or any(x in m["liga"].lower() for x in ligen)) for m in sp]) & genug
    out, ohne_quote = [], 0
    idx = np.where(offen)[0]
    for i, name in enumerate(hs.ECKEN):
        _, pm, q_ja, q_nein, _ = ziele[name]
        mod = lgb.Booster(model_file=os.path.join(MODELL, f"ecken_{i}.txt"))
        for j in idx:
            if not (np.isfinite(pm[j]) and q_ja[j] > 1):
                ohne_quote += name == "Ecken über 9,5"
                continue
            p = float(1 / (1 + math.exp(-(cq.logit(np.array([pm[j]]))[0] + mod.predict(X[j:j + 1], raw_score=True)[0]))))
            gegen, kj, kn = SEITEN[name]
            for markt, pp, q, key in ((name, p, q_ja[j], kj),) + (((gegen, 1 - p, q_nein[j], kn),) if q_nein is not None else ()):
                if q > 1 and pp * q >= 1 + VORTEIL:
                    m = sp[j]
                    out.append(dict(id=m["id"], liga=m["liga"], heim=m["home_name"], gast=m["away_name"], anstoss=int(m["date_unix"]), markt=markt,
                                    p=round(pp, 4), mindest=math.ceil((1 + VORTEIL) / pp * 100) / 100, fs=float(q), vorteil=round(pp * q - 1, 4), key=key))
    return out, int(offen.sum()), ohne_quote, meta


def liste(arg):
    frisch(arg.cache)
    ligen = [x.strip().lower() for x in arg.ligen.split(",") if x.strip()]
    K, n_offen, ohne, meta = kandidaten(arg.cache, arg.tage, ligen)
    spiele = collections.OrderedDict()
    for k in sorted(K, key=lambda k: (k["anstoss"], k["liga"], k["id"], -k["vorteil"])):
        spiele.setdefault(k["id"], []).append(k)
    jetzt = time.strftime("%d.%m.%Y %H:%M")
    Z = [f"# System H („Schattenmarkt“) · Tagesliste · erstellt {jetzt} (deutsche Zeit)", "",
         f"Probelauf, **kein Gewinnversprechen**. Modell-Fassung {meta['version']} (Spiele bis {meta['bis']}). Spiele der nächsten {arg.tage} Tage mit genug "
         f"Saisonspielen: {n_offen} · ohne Ecken-Quote im Datensatz: {ohne} · Spiele mit Kandidaten: {len(spiele)} · Kandidaten: {len(K)}.", "",
         "Je Kandidat: Markt · Wahrscheinlichkeit laut Modell · **Mindestquote** · Quote im FootyStats-Feld · bester echter Preis im "
         "Quotenvergleich (Anbieter). „spielbar“ heißt: Ein genannter Anbieter zahlt mindestens die Mindestquote.", ""]
    neu = []
    for mid, ks in spiele.items():
        ep = echte_preise(mid)
        k0 = ks[0]
        Z.append(f"## {time.strftime('%d.%m. %H:%M', time.localtime(k0['anstoss']))} · {k0['heim']} – {k0['gast']} · {k0['liga']}")
        for k in ks:
            w = preise_fuer(ep, k.pop("key"))
            best = max(w.items(), key=lambda kv: kv[1]) if w else None
            k.update(preise=w, best=best[1] if best else None, best_bei=best[0] if best else None, notiert=int(time.time()),
                     spielbar=bool(best and best[1] >= k["mindest"]))
            echt = f"bester echter Preis {best[1]:.2f} bei {best[0]} → {'**spielbar**' if k['spielbar'] else 'nicht spielbar'}" if best else "kein echter Preis im Quotenvergleich"
            if best and best[1] > 1.25 * k["fs"]:
                k["auffaellig"] = True
                echt += " (Preis auffällig hoch – vor dem Spielen beim Anbieter prüfen)"
            Z.append(f"- {k['markt']} · Modell {100 * k['p']:.0f} % · **Mindestquote {k['mindest']:.2f}** · Feld {k['fs']:.2f} · {echt}")
            neu.append(k)
        Z.append("")
    text = "\n".join(Z)
    P(text)
    if arg.eintragen:
        alt = set()
        if os.path.exists(BUCH):
            alt = {(e["id"], e["markt"]) for e in map(json.loads, open(BUCH))}
        dazu = [k for k in neu if (k["id"], k["markt"]) not in alt]
        with open(BUCH, "a") as f:
            for k in dazu:
                f.write(json.dumps(k, ensure_ascii=False) + "\n")
        open(os.path.join(W, "system-h", time.strftime("%Y-%m-%d") + ".md"), "w").write(text + "\n")
        P(f"\n_Eingetragen: {len(dazu)} neue Kandidaten (schon im Tippbuch: {len(neu) - len(dazu)})._")


def auswertung(arg):
    frisch(arg.cache)
    if not os.path.exists(BUCH):
        sys.exit("Noch kein Tippbuch.")
    sp = {m["id"]: m for m in hs.lade(arg.cache)}
    E, offen = [], 0
    for e in map(json.loads, open(BUCH)):
        m = sp.get(e["id"])
        ch, ca = (hs.zahl(m.get("team_a_corners")), hs.zahl(m.get("team_b_corners"))) if m else (np.nan, np.nan)
        if m is None or np.isnan(ch + ca) or ch + ca == 0:
            offen += 1
            continue
        t, mk = ch + ca, e["markt"]
        y = (ch > ca) if mk == "Ecken: Heim mehr" else (ca > ch) if mk == "Ecken: Gast mehr" else \
            (t > float(mk.split()[-1].replace(",", "."))) if "über" in mk else (t < float(mk.split()[-1].replace(",", ".")))
        E.append(dict(e, y=float(y), ecken=f"{int(ch)}:{int(ca)}"))

    def kurz(L):
        if not L:
            return "–"
        r = np.array([q * y - 1 for y, q in L])
        return f"{100 * r.mean():+.1f} % je Einsatz · {int(sum(y for y, _ in L))} von {len(L)} richtig" + (f" (±{200 * r.std() / math.sqrt(len(L)):.1f})" if len(L) >= 30 else " (zu wenige für eine Aussage)")
    P(f"# System H · Auswertung des Probelaufs · {time.strftime('%d.%m.%Y %H:%M')}")
    P(f"- Kandidaten im Tippbuch: {len(E) + offen} · ausgewertet: {len(E)} · noch offen: {offen}")
    P(f"- zur Quote im FootyStats-Feld (alle Kandidaten): {kurz([(e['y'], e['fs']) for e in E])}")
    P(f"- zum besten echten Preis, nur „spielbar“ (Preis ≥ Mindestquote): {kurz([(e['y'], e['best']) for e in E if e.get('spielbar')])}")
    P(f"- zum besten echten Preis, alle mit echtem Preis: {kurz([(e['y'], e['best']) for e in E if e.get('best')])}")
    anb = collections.Counter(a for e in E for a in e.get("preise", {}))
    for a, _ in anb.most_common(8):
        P(f"  - {a}, wo Preis ≥ Mindestquote: {kurz([(e['y'], e['preise'][a]) for e in E if e.get('preise', {}).get(a, 0) >= e['mindest']])}")
    for mk in sorted({e["markt"] for e in E}):
        P(f"- {mk}: Feld {kurz([(e['y'], e['fs']) for e in E if e['markt'] == mk])}")
    P("- Maßstab aus der Probe an alten Spielen: +6,2 % zur Quote im Feld (mindestens 2 % Vorteil). Belastbar wird der Probelauf ab einigen hundert Wetten.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("was", choices=("liste", "auswertung"))
    ap.add_argument("--cache", required=True)
    ap.add_argument("--tage", type=float, default=3)
    ap.add_argument("--ligen", default="")
    ap.add_argument("--eintragen", action="store_true")
    arg = ap.parse_args()
    (liste if arg.was == "liste" else auswertung)(arg)


if __name__ == "__main__":
    main()
