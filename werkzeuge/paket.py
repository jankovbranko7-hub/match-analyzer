#!/usr/bin/env python3
"""Sammelaufruf je Paarung (Sparplan 2, seit 29.11.2026 – Wunsch des Nutzers: Limit sparen, ohne den Ablauf zu ändern).

Ruft die Werkzeuge des Entscheidungswegs in ihrer festen Reihenfolge auf und **schreibt ihre Ausgaben selbst in Dateien** –
der Bearbeiter schreibt sie nicht mehr ab. Das Werkzeug bewertet nichts und ersetzt keinen Schritt: Es sind dieselben Werkzeuge
(`sm_spiel.py`, `abgleich.py`, `teamnews2.py`, `datenblatt.py`) mit denselben Ausgaben.

Zwei Stufen – dazwischen liest der Bearbeiter die Sports-Mole-Teamnews und die Listen der Länderquelle:

  Stufe 1 (alles, was keine Spielernamen braucht):
    python3 -I werkzeuge/paket.py holen <saison> "<FS-Heim>" "<FS-Gast>" --sm "<sm-heim>" "<sm-gast>" --liga <SM-Liga-Slug>
        --ordner <Anlagen-Ordner> --arbeit <Arbeitsordner> [--tn-heim "<Name>"] [--tn-gast "<Name>"] [--trotzdem]
    → <Arbeitsordner>/sm.txt            Sports Mole: Vorschau, Spielseite, Tabelle (nur zum Lesen, kommt nicht ins Repo)
    → <Anlagen-Ordner>/abgleich.md      Abgleich Sports Mole ↔ FootyStats (Schritt 2)
    → <Anlagen-Ordner>/teamnews-listen.md   Länderquelle: Listen und Teamseiten ohne Namensabgleich

  Stufe 2 (mit den Spielernamen, die der Bearbeiter aus den Teamnews gelesen hat – volle Namen):
    python3 -I werkzeuge/paket.py daten <saison> "<FS-Heim>" "<FS-Gast>" --sm "<sm-heim>" "<sm-gast>" --liga <SM-Liga-Slug>
        --ordner <Anlagen-Ordner> --spieler-heim "A,B" --spieler-gast "C,D" [--ep <saison>] [--liga-heim <saison>]
        [--liga-gast <saison>] [--tn-heim "<Name>"] [--tn-gast "<Name>"]
    → <Anlagen-Ordner>/datenblatt.md    Datenblatt-Werkzeug (Felder 1–4, 4b, Saisonstärke und Chancen, Regel 7c)
    → <Anlagen-Ordner>/teamnews.md      Zweitquelle mit Namensabgleich (Regel 7e)

**Seit Version 1.7 – Ligen mit Länderquelle (Bundesliga, La Liga, Serie A, Premier League, Champions League, Europa League):**
Der Vorschau-Text von Sports Mole wird nicht gelesen; über Ausfälle entscheidet die Länderquelle allein. Dort genügt **eine**
Stufe: `paket.py holen …` holt die Sports-Mole-Daten ohne Artikel (Spielseite, Tabelle), den Abgleich, Liste und Teamseite der
Länderquelle und übergibt die dort mit Status geführten Spieler **selbst** an `datenblatt.py` (strukturierte Liste, kein Lesen
aus Fließtext; die übergebenen Namen stehen in der Ausgabe und werden vom Bearbeiter gegengelesen). Dateien: `sm.txt`,
`abgleich.md`, `teamnews.md`, `datenblatt.md`. Liefert die Länderquelle ein Team nicht (Seite ausgefallen, Name nicht gefunden),
meldet das Werkzeug „UNVOLLSTÄNDIG“: erst mit --tn-heim/--tn-gast den Namen der Quelle versuchen; ist die Quelle wirklich
ausgefallen, mit --mit-vorschau den Weg in zwei Stufen gehen (wie in Ligen ohne Länderquelle) und das im Abschnitt vermerken.
Zusätzliche Spieler (z. B. für eine Nachfrage) lassen sich mit Stufe 2 („daten“) nachreichen.

Sicherungen gegen falsche Zuordnung:
  - Stufe 1 **bricht ab**, wenn das offene FootyStats-Spiel der Paarung fehlt, die Sports-Mole-Vorschau nicht in der Übersicht
    steht oder der Anstoß von Sports Mole und FootyStats nicht übereinstimmt (mit --trotzdem läuft es weiter und vermerkt das).
  - Jede Warnzeile der Werkzeuge („ABWEICHUNG“, „ZUORDNUNG PRÜFEN“, „Hinweise zur Zuordnung“, „ACHTUNG“, „nicht eindeutig
    gefunden“, „nicht erreichbar“, „nicht erkannt“ …) steht gesammelt am Anfang der Ausgabe – jede wird im Abschnitt geklärt.
  - Stufe 2 läuft nur, wenn Stufe 1 für dieselbe Paarung im selben Ordner gelaufen ist.
--tn-heim/--tn-gast: Teamname für die Zweitquelle, falls sie das Team unter dem FS-Namen nicht eindeutig findet.
Keine Quoten, keine Vorab-Werte, keine Direktvergleiche, kein „We say“; der FootyStats-Schlüssel erscheint in keiner Datei.
"""
import datetime
import os
import re
import subprocess
import sys

S = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(S)
sys.path.insert(0, S)
import datenblatt as db  # noqa: E402
import sm_spiel as sm    # noqa: E402
import teamnews2 as tn   # noqa: E402

WARN = re.compile(r"ABWEICHUNG|ZUORDNUNG PRÜFEN|Hinweise zur Zuordnung|ACHTUNG|nicht eindeutig gefunden|nicht erreichbar|"
                  r"nicht erkannt|Abruf fehlgeschlagen|schon gespielte Spiel|anderes Spiel|schon vorbei|NICHT AUSGETRAGEN|"
                  r"nicht gefunden|Abgleich nicht möglich|kein offenes Spiel|Keine Länderquelle")
OHNE = re.compile(r"Abweichungen SM ↔ FS:\*\* keine")


def optionen(a, erlaubt):
    opt, i = {k: None for k in erlaubt}, 0
    opt["--trotzdem"] = False
    opt["--mit-vorschau"] = False
    while i < len(a):
        if a[i] == "--sm":
            opt["--sm"] = (a[i + 1], a[i + 2]); i += 3
        elif a[i] in ("--trotzdem", "--mit-vorschau"):
            opt[a[i]] = True; i += 1
        elif a[i] in opt:
            opt[a[i]] = a[i + 1]; i += 2
        else:
            sys.exit(f"Unbekannte Option {a[i]}\n{__doc__}")
    return opt


def lauf(name, args, datei, kopf):
    """Werkzeug starten, Ausgabe in die Datei schreiben; gibt (Text, Fehlertext) zurück."""
    p = subprocess.run([sys.executable, "-I", os.path.join(S, name)] + args, capture_output=True, text=True, cwd=WURZEL)
    text = p.stdout
    with open(datei, "w") as f:
        f.write(f"<!-- {kopf} · Werkzeug: {name} {' '.join(repr(x) for x in args)} -->\n" + text)
    fehler = (p.stderr.strip().split("\n")[-1][:300] if p.returncode else "")
    return text, fehler


def warnungen(titel, text):
    zs = [z.strip() for z in text.split("\n") if WARN.search(z) and not OHNE.search(z) and not z.strip().startswith("Ergebnis:")]
    hinweis = (" → Der FS-Wert hier ist ein Sammelwert ohne Spielliste; maßgeblich ist der Abgleich Spiel für Spiel in "
               "datenblatt.md (Stufe 2, Zeile „Abweichungen SM ↔ FS“).")
    return [f"- [{titel}] {z[:600]}" + (hinweis if titel == "abgleich.py" and "Letzte 6 alle Wb." in z else "") for z in zs]


def groesse(datei):
    return f"{datei} ({os.path.getsize(datei):,} Zeichen)".replace(",", ".")


def spiel_fs(sid, fh, fg):
    ms = db.get("league-matches", season_id=sid, max_per_page=1000)["data"]
    th, nh = db.finde_team(ms, fh)
    tg, ng = db.finde_team(ms, fg)
    offen = [m for m in ms if m["homeID"] == th and m["awayID"] == tg and m["status"] == "incomplete"]
    return nh, ng, (sorted(offen, key=lambda m: m["date_unix"])[0] if offen else None)


def spiel_sm(sh, sg):
    """Eintrag der SM-Übersicht zur Paarung: (Tag, Liga, Anstoß deutsche Zeit, Titel, Pfad) – beide Teilnamen müssen passen."""
    def n(s):
        return db.norm(s).replace("-", " ")
    tr = []
    for t in sm.liste():
        teile = re.split(r"\s+vs\.?\s+", t[3], maxsplit=1)
        if len(teile) == 2 and n(sh) in n(teile[0]) and n(sg) in n(teile[1]):
            tr.append(t)
    return tr


def main():
    a = sys.argv[1:]
    if len(a) < 4 or a[0] not in ("holen", "daten"):
        sys.exit(__doc__)
    stufe, sid, fh, fg = a[0], int(a[1]), a[2], a[3]
    opt = optionen(a[4:], ["--sm", "--liga", "--ordner", "--arbeit", "--spieler-heim", "--spieler-gast", "--ep", "--liga-heim",
                           "--liga-gast", "--tn-heim", "--tn-gast"])
    if not opt["--sm"] or not opt["--liga"] or not opt["--ordner"]:
        sys.exit("Pflicht: --sm \"<sm-heim>\" \"<sm-gast>\" --liga <SM-Liga-Slug> --ordner <Anlagen-Ordner>")
    ordner = os.path.abspath(opt["--ordner"])
    os.makedirs(ordner, exist_ok=True)
    jetzt = datetime.datetime.now(db.BER)
    kopf = f"erzeugt von paket.py {stufe} am {jetzt:%d.%m.%Y %H:%M} (deutsche Zeit)"
    sh, sg = opt["--sm"]
    nh, ng, m = spiel_fs(sid, fh, fg)
    tn_h, tn_g = opt["--tn-heim"] or nh, opt["--tn-gast"] or ng
    marke = os.path.join(ordner, ".paket-stufe1")
    kennung = f"{sid}|{nh}|{ng}"
    out, warn = [f"## Sammelaufruf Stufe {'1 (holen)' if stufe == 'holen' else '2 (daten)'} · {nh} – {ng} · FS-Saison {sid} · "
                 f"{jetzt:%d.%m.%Y %H:%M} (deutsche Zeit)"], []

    if stufe == "holen":
        if not opt["--arbeit"]:
            sys.exit("Pflicht in Stufe 1: --arbeit <Arbeitsordner> (dorthin kommt der Sports-Mole-Text; nicht ins Repo)")
        arbeit = os.path.abspath(opt["--arbeit"])
        os.makedirs(arbeit, exist_ok=True)
        stopp = []
        if not m:
            stopp.append(f"FootyStats: kein offenes Spiel {nh} – {ng} in Saison {sid} (Termin, Saison oder Heimrecht prüfen)")
        tr = spiel_sm(sh, sg)
        if not tr:
            stopp.append(f"Sports Mole: keine Vorschau „{sh}“ – „{sg}“ in der Übersicht (Teilnamen prüfen: sm_spiel.py liste)")
        elif len(tr) > 1:
            stopp.append("Sports Mole: Teilnamen nicht eindeutig – " + "; ".join(f"{t[3]} ({t[0]}, {t[2]})" for t in tr))
        if m and len(tr) == 1:
            fs_zeit, sm_zeit = f"{db.dt(m):%H:%M}", tr[0][2].strip()
            out.append(f"- FootyStats: match_id {m['id']}, Anstoß {db.dt(m):%a %d.%m.%Y %H:%M} (deutsche Zeit), Spieltag {m.get('game_week')}")
            out.append(f"- Sports Mole: „{tr[0][3]}“ · {tr[0][1]} · {tr[0][0]} · Anstoß {sm_zeit} (deutsche Zeit) · {sm.BASIS + tr[0][4]}")
            gleich = re.sub(r"\D", "", sm_zeit)[-4:].zfill(4) == fs_zeit.replace(":", "")
            d = db.dt(m)
            tag_ok = d.strftime("%B") in tr[0][0] and re.search(rf"\b{d.day}\b", tr[0][0]) is not None
            if not tag_ok:
                stopp.append(f"Tag verschieden: Sports Mole „{tr[0][0]}“, FootyStats {d:%d.%m.%Y} – gehört die Vorschau zu diesem Termin?")
            if not gleich:
                stopp.append(f"Anstoß verschieden: Sports Mole {sm_zeit}, FootyStats {fs_zeit} – gehört die Vorschau zu diesem Termin?")
            else:
                out.append(f"- Tag und Anstoß Sports Mole = FootyStats: {'ja' if tag_ok else 'Anstoß ja, Tag nein'}")
        if stopp and not opt["--trotzdem"]:
            print("\n".join(out))
            print("\n**ABBRUCH – nichts abgerufen, nichts geschrieben:**\n" + "\n".join(f"- {s}" for s in stopp)
                  + "\n\nErst klären (Werkzeuge einzeln aufrufen); wenn die Paarung stimmt, mit --trotzdem erneut starten und den "
                    "Grund im Abschnitt vermerken.")
            sys.exit(2)
        warn += [f"- [Sammelaufruf] trotz Unstimmigkeit fortgesetzt (--trotzdem): {s}" for s in stopp]
        quellen = tn.quellen_fuer(opt["--liga"]) or []
        ohne_text = any(q[3] for q in quellen) and not opt["--mit-vorschau"]
        out.append("- **Weg: " + ("ohne Vorschau-Text (Version 1.7 – Liga mit Länderquelle; über Ausfälle entscheidet die Länderquelle "
                                  "allein), eine Stufe**" if ohne_text else
                                  "mit Vorschau-Text, zwei Stufen (keine Länderquelle für diese Liga oder --mit-vorschau)**"))
        t_sm, f1 = lauf("sm_spiel.py", [sh, sg] + (["--ohne-artikel"] if ohne_text else []), os.path.join(arbeit, "sm.txt"), kopf)
        if not t_sm.startswith("## Vorschau:"):
            warn.append(f"- [Sports Mole] Spielseite/Vorschau nicht gelesen ({f1 or 'unerwartete Ausgabe'}) – sm_spiel.py von Hand aufrufen")
        staende = [z[6:].strip() for z in t_sm.split("\n")[:4] if z.startswith("Stand:")]
        if staende:
            out.append("- Sports Mole, Stand der Vorschau-Seite (erstellt / zuletzt geändert): " + " / ".join(dict.fromkeys(staende)))
        t_ab, f2 = lauf("abgleich.py", [str(sid), sh, sg, fh, fg], os.path.join(ordner, "abgleich.md"), kopf)
        if f2:
            warn.append(f"- [abgleich.py] Werkzeug mit Fehler beendet: {f2}")
        warn += warnungen("abgleich.py", t_ab)
        with open(marke, "w") as f:
            f.write(kennung + ("|ohne" if ohne_text else ""))
        dateien = [f"  - Sports Mole (nur lesen, nicht ins Repo): {groesse(os.path.join(arbeit, 'sm.txt'))}",
                   f"  - Abgleich: {groesse(os.path.join(ordner, 'abgleich.md'))}"]
        if ohne_text:
            try:
                t_tn = "\n".join(tn.bericht(opt["--liga"], tn_h, tn_g, [], []))
            except Exception as e:  # noqa: BLE001 – das Werkzeug meldet, es bricht nicht ab
                t_tn = f"- **Zweitquelle: Abruf fehlgeschlagen ({type(e).__name__}) – hier nicht verwendet.**"
            with open(os.path.join(ordner, "teamnews.md"), "w") as f:
                f.write(f"<!-- {kopf} · Werkzeug: teamnews2.py {opt['--liga']!r} {tn_h!r} {tn_g!r} (ohne Sports-Mole-Namen) -->\n" + t_tn)
            warn += warnungen("teamnews2.py", t_tn)
            dateien.append(f"  - Länderquelle, Liste und Teamseite: {groesse(os.path.join(ordner, 'teamnews.md'))}")
            fehlt = [lab for lab in ("Heim", "Gast") if not tn.SAMMLER.get(lab, {}).get("land")]
            if fehlt:
                out.append("- Dateien:")
                out += dateien
                out.append(f"- **UNVOLLSTÄNDIG – die Länderquelle hat kein Team geliefert für: {', '.join(fehlt)}.** Kein Datenblatt "
                           f"erzeugt. (1) Steht in teamnews.md „nicht eindeutig gefunden“: mit --tn-heim/--tn-gast und dem Teamnamen der "
                           f"Quelle erneut starten. (2) Ist die Quelle ausgefallen: mit --mit-vorschau erneut starten (Weg in zwei Stufen "
                           f"wie in Ligen ohne Länderquelle) und das im Abschnitt vermerken.")
                out.append(f"- **Warnzeilen der Werkzeuge ({len(warn)}):**" + ("" if warn else " keine"))
                print("\n".join(out + warn))
                sys.exit(3)
            nh_, ng_ = tn.SAMMLER["Heim"]["namen"], tn.SAMMLER["Gast"]["namen"]
            mh_, mg_ = tn.SAMMLER["Heim"].get("meldung", []), tn.SAMMLER["Gast"].get("meldung", [])
            out.append(f"- **Spieler mit Status laut Länderquelle – vom Werkzeug an datenblatt.py übergeben (bitte gegen teamnews.md "
                       f"gegenlesen):** {nh}: {', '.join(nh_) or 'keiner'} · {ng}: {', '.join(ng_) or 'keiner'}")
            out.append(f"- **Zusätzlich übergeben – Spieler, die nur in Meldungen der letzten 7 Tage vorkommen (Text, kein Status; für "
                       f"den Einsatz im letzten Pflichtspiel):** {nh}: {', '.join(mh_) or 'keiner'} · {ng}: {', '.join(mg_) or 'keiner'}")
            nh_, ng_ = nh_ + mh_, ng_ + mg_
            extra = []
            for o in ("--ep", "--liga-heim", "--liga-gast"):
                if opt[o]:
                    extra += [o, opt[o]]
            t_db, f4 = lauf("datenblatt.py", [str(sid), fh, fg, "--sm", sh, sg, "--spieler-heim", ",".join(nh_), "--spieler-gast",
                                              ",".join(ng_)] + extra, os.path.join(ordner, "datenblatt.md"), kopf)
            if f4:
                warn.append(f"- [datenblatt.py] Werkzeug mit Fehler beendet: {f4}")
            if "### Saisonstärke und Chancen" not in t_db:
                warn.append("- [datenblatt.py] Block „Saisonstärke und Chancen“ fehlt in der Ausgabe – Werkzeug von Hand aufrufen")
            warn += warnungen("datenblatt.py", t_db)
            dateien.append(f"  - Datenblatt: {groesse(os.path.join(ordner, 'datenblatt.md'))}")
            nach = ("Als Nächstes: abgleich.md, teamnews.md und datenblatt.md lesen (sm.txt nur bei Bedarf – es enthält keinen "
                    "Vorschau-Text). Die Dateien sind die Anlage und werden NICHT abgeschrieben. Eine zweite Stufe ist nicht nötig.")
        else:
            t_tn, f3 = lauf("teamnews2.py", [opt["--liga"], tn_h, tn_g], os.path.join(ordner, "teamnews-listen.md"), kopf)
            if f3:
                warn.append(f"- [teamnews2.py] Werkzeug mit Fehler beendet: {f3}")
            warn += warnungen("teamnews2.py", t_tn)
            dateien.append(f"  - Zweitquelle, Listen und Teamseiten: {groesse(os.path.join(ordner, 'teamnews-listen.md'))}")
            nach = ("Als Nächstes: Teamnews in sm.txt nach dem Originalwort lesen, Listen der Zweitquelle lesen, dann Stufe 2 mit den "
                    "vollen Spielernamen beider Quellen (--spieler-heim/--spieler-gast).")
        out.append("- Dateien:")
        out += dateien
    else:
        stand1 = open(marke).read().strip() if os.path.exists(marke) else ""
        if stand1 not in (kennung, kennung + "|ohne"):
            sys.exit(f"ABBRUCH: Stufe 1 (holen) ist für {nh} – {ng} in {ordner} noch nicht gelaufen – erst Stufe 1.")
        ohne_text = stand1.endswith("|ohne")
        spieler = []
        for o in ("--spieler-heim", "--spieler-gast"):
            if opt[o] is None:
                sys.exit(f"Pflicht in Stufe 2: {o} \"A,B\" (leere Liste als \"\" – dann ausdrücklich so vermerken)")
            spieler += [o, opt[o]]
            einzel = [n_ for n_ in opt[o].split(",") if n_.strip() and len(n_.split()) < 2]
            if einzel:
                warn.append(f"- [Sammelaufruf] {o}: nur ein Namensteil bei {', '.join(x.strip() for x in einzel)} – volle Namen "
                            f"übergeben, wenn die Quelle sie nennt (Fehlerprotokoll, Lehre 17a)")
        extra = []
        for o in ("--ep", "--liga-heim", "--liga-gast"):
            if opt[o]:
                extra += [o, opt[o]]
        t_db, f1 = lauf("datenblatt.py", [str(sid), fh, fg, "--sm", sh, sg] + spieler + extra, os.path.join(ordner, "datenblatt.md"), kopf)
        if ohne_text:
            # Weg ohne Vorschau-Text (1.7): Stufe 2 reicht nur Spieler ans Datenblatt nach – teamnews.md bleibt, wie Stufe 1 sie
            # geschrieben hat (kein Abgleich mit Sports-Mole-Namen)
            t_tn, f2 = "", ""
            out.append("- Weg ohne Vorschau-Text: nur datenblatt.md neu geschrieben (mit den hier übergebenen Namen – alle nennen, die "
                       "das Datenblatt führen soll); teamnews.md unverändert aus Stufe 1.")
        else:
            t_tn, f2 = lauf("teamnews2.py", [opt["--liga"], tn_h, tn_g] + spieler, os.path.join(ordner, "teamnews.md"), kopf)
        for titel, f_ in (("datenblatt.py", f1), ("teamnews2.py", f2)):
            if f_:
                warn.append(f"- [{titel}] Werkzeug mit Fehler beendet: {f_}")
        if "### Saisonstärke und Chancen" not in t_db:
            warn.append("- [datenblatt.py] Block „Saisonstärke und Chancen“ fehlt in der Ausgabe – Werkzeug von Hand aufrufen")
        warn += warnungen("datenblatt.py", t_db) + warnungen("teamnews2.py", t_tn)
        out.append("- Dateien:")
        out.append(f"  - Datenblatt: {groesse(os.path.join(ordner, 'datenblatt.md'))}")
        if not ohne_text:
            out.append(f"  - Zweitquelle mit Namensabgleich: {groesse(os.path.join(ordner, 'teamnews.md'))}")
        nach = ("Als Nächstes: beide Dateien lesen. Sie sind die Anlage zum Abschnitt – ihre Blöcke werden NICHT abgeschrieben; im "
                "Abschnitt stehen nur die Zahlen, auf die sich ein Satz stützt, wörtlich aus der Anlage.")
    out.append(f"- **Warnzeilen der Werkzeuge ({len(warn)}) – jede im Abschnitt klären und vermerken:**" + ("" if warn else " keine"))
    out += warn
    out.append(f"\n_{nach}_")
    print("\n".join(out))


if __name__ == "__main__":
    main()
