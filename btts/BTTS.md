# BTTS-Check

Ein Filter für die Wette **„Beide Teams treffen – Ja“**, gebaut aus dem Buch *The Ultimate Guide to BTTS
Betting – How to Consistently Pick Winners* (38 Seiten, vom Nutzer am 09.12.2026 übergeben). Seitenangaben
(„S. 21“) meinen die Seite im PDF.

Der BTTS-Check steht **neben** Spielbild und ändert daran nichts. Er ist anders gebaut: Er arbeitet mit
festen Schwellen (das Buch besteht aus Schwellen), tippt nur BTTS Ja und sagt bei den meisten Spielen
**„kein Tipp“** – das Buch nennt das Erzwingen von Wetten einen Fehler (S. 30).

## 1. Ablauf

1. **Spiele prüfen.** `btts.py tag DATUM` holt alle Ligaspiele des Tages (oder Zeitraums) aus den Ligen des
   FootyStats-Abos und bewertet jedes. Ergebnis: `ausgabe/btts/DATUM.md`.
2. **Stufe je Spiel** – rein aus Zahlen:
   | Stufe | Bedeutung |
   |---|---|
   | ✅ Tipp BTTS Ja | alle vier Pflichtkriterien erfüllt, kein Warnzeichen |
   | ⚠️ Tipp BTTS Ja mit Warnzeichen | Pflicht erfüllt, mindestens ein Warnzeichen – steht getrennt in der Bilanz |
   | 👀 Nur live beobachten | Statistik passt, Quote unter 1.60 – vor dem Spiel kein Tipp (Abschnitt 5) |
   | ❔ Statistik passt – Quote fehlt | Quote beim eigenen Buchmacher nachsehen und mit `--quote ID=…` neu prüfen |
   | ❌ Kein Tipp | ein Pflichtkriterium fällt durch, mit Grund |
3. **Handprüfung der Tipps.** `ausfaelle.py BERICHT` zeigt je Tipp die besten Torschützen und Vorbereiter beider
   Teams und ob sie als Ausfall gemeldet sind (API-Football). Fehlt der beste Torschütze oder der beste
   Vorbereiter eines Teams: **kein Tipp** (rote Flagge, S. 21). Die übrigen Punkte der Handprüfung stehen in
   jedem Tipp als Liste (Abschnitt 3). Nichts davon kommt aus dem Gedächtnis – nur aus heute gelesenen Quellen;
   lässt sich ein Punkt nicht klären, steht „nicht geklärt“ in der Notiz.
4. **Ausgabe im Chat:** Tabelle Spiel | Liga | Anpfiff | Stufe | Quote (nötige Trefferquote) | Warnzeichen |
   Handprüfung – und die Liste der Tipps. Maßgeblich ist die Quote, zu der wirklich gewettet wird: weicht sie
   von FootyStats ab, mit `--quote ID=…` neu prüfen.
5. **Eintragen.** `btts.py eintragen BERICHT ID …` schreibt die Tipps nach `btts/protokoll.csv`
   (Datum, Spiel, Quote, Einsatz, Ergebnis, Gewinn/Verlust, Notiz – die Tabelle von S. 32).
6. **Auswerten.** `btts.py auswerten` trägt Ergebnisse nach und nennt Trefferquote, nötige Trefferquote,
   Gewinn/Verlust in Einheiten und ROI – getrennt nach Tipps mit und ohne Warnzeichen und je Liga (S. 32).

## 2. Regeln, die das Programm rechnet

Gezählt wird aus beendeten **Ligaspielen desselben Wettbewerbs vor dem Anpfiff** (`regeln.py`, `daten.py`).
Playoff- und K.-o.-Runden einer Liga (Runden, in denen kein Team mehr als drei Spiele hat) zählen nicht mit
und werden nie getippt; Meisterrunden und geteilte Ligen bleiben Ligaspiele.

**Pflicht** – die „Pre-Match Checklist“ des Kapitels „The High-Probability BTTS System“ (S. 21, ebenso S. 19/20):

| | Kriterium | Schwelle |
|---|---|---|
| P1 | BTTS in den letzten 10 Ligaspielen, beide Teams | ≥ 60 % (6 von 10) |
| P2 | eigene Tore pro Spiel, beide Teams | ≥ 1.3 |
| P3 | Gegentore pro Spiel, beide Teams | ≥ 1.0 (darunter: rote Flagge) |
| P4 | Quote BTTS Ja | 1.60 bis 2.20 (unter 1.50 und über 2.50: rote Flagge) |

**Warnzeichen** – machen aus dem Tipp einen „Tipp mit Warnzeichen“:

| | Warnzeichen | Buch |
|---|---|---|
| W1 | Heimteam: BTTS in den letzten 10 Heimspielen unter 70 % | S. 10 |
| W2 | Gastteam: BTTS in den letzten 10 Auswärtsspielen unter 60 % | S. 10 |
| W3 | Gastteam trifft in weniger als 70 % seiner Auswärtsspiele | S. 7 |
| W4 | Gastteam seit 3 oder mehr Auswärtsspielen ohne Tor | S. 7 |
| W5 | Heimteam kassiert zu Hause weniger als 1.0 Tore pro Spiel | „rarely concedes at home“ (S. 11, 21) steht ohne Zahl im Buch; die 1.0 gilt dort für Gegentore insgesamt (S. 21, 29) – auf Heimspiele übertragen: Festlegung |
| W6 | ein Team mit xG unter 1.0 oder zugelassenen xG unter 1.0 pro Spiel | S. 6 |
| W7 | weniger als 5 Heim- bzw. Auswärtsspiele in der Liga: Ortswerte nicht prüfbar | Festlegung |
| W8 | xG-Werte eines Teams fehlen: W6 nicht prüfbar | Festlegung |

Fehlende Daten gelten nie als erfüllt: Sie machen aus einem Tipp höchstens einen Tipp mit Warnzeichen.

**Pluspunkte und Einordnung** – nur Anzeige, ändern die Stufe nicht: beide Teams xG ≥ 1.5 und zugelassene xG
≥ 1.3 (S. 11); BTTS in mindestens 4 der letzten 5 direkten Duelle (S. 10); BTTS-Anteil der Liga in dieser
Saison (S. 8, 19, 21 – gemessen, nicht nach Liganamen); Merkmal „Kombi BTTS & Over 2.5“, wenn beide Teams BTTS
≥ 60 %, Over 2.5 ≥ 60 %, ≥ 1.5 Tore und ≥ 1.5 Gegentore pro Spiel haben (S. 24).

## 3. Handprüfung (nicht aus Zahlen)

- Wichtigste Angreifer dabei? Fehlen sie: kein Tipp (S. 21) – `ausfaelle.py`.
- Stellt sich ein Team absehbar nur hinten rein? Dann kein Tipp (S. 21).
- Entscheidungsspiel, in dem beide vorsichtig spielen? Dann vorsichtig (S. 5).
- Fehlende Stammverteidiger oder Stammtorwart sprechen für BTTS (S. 12) – nur notieren.

## 4. Einsatz

**Immer derselbe Einsatz: 1 Einheit = 1 % des Wettgelds**, unabhängig vom Gefühl (S. 31: „Flat Staking …
regardless of confidence“). Nie erhöhen, um Verluste aufzuholen (S. 23, 30). Das Buch empfiehlt, eine
Höchstzahl von Wetten je Tag oder Woche festzulegen (S. 30) – die Zahl legt der Nutzer fest. Kombiwetten
(S. 24–25) rechnet das Programm nicht: Das Protokoll führt nur Einzelwetten.

## 5. Live-Karte (von Hand – das Programm sieht keine Live-Daten)

Für Spiele der Stufe „Nur live beobachten“ und als Bestätigung eines Tipps (S. 14–17, 22). Einstieg nur, wenn
**beide** Teams angreifen und die Quote BTTS Ja auf **2.00 oder höher** gestiegen ist:

| Zeitpunkt | Zeichen | Buch |
|---|---|---|
| bis Minute 20 | 0:0, je Team 5+ Schüsse | S. 15 |
| bis Minute 30 | je Team 5+ Schüsse, davon 2+ aufs Tor (S. 15, 19) – an anderer Stelle 4+ aufs Tor (S. 22) | |
| bis zur Pause | je Team xG ab 0.5 (S. 22) bzw. 0.8 (S. 15); gefährliche Angriffe je Team 20+ vor der Pause (S. 22) bzw. 30+ bis Minute 30–40 (S. 15, ohne „je Team“) | |
| 2. Halbzeit | 0:0 zur Pause bei xG 1.5+ (das Buch sagt nicht, ob je Team oder zusammen); ein Team muss aufholen; offensive Wechsel | S. 16 |
| ab Minute 75 | 1:0/2:0, der Zurückliegende drückt; beide 10+ Schüsse, 5+ aufs Tor | S. 16/17 |

Finger weg: ein Team steht nur hinten, kaum Schüsse, Platzverweis (S. 14).

## 6. Wo das Buch sich widerspricht oder nichts festlegt – und was gilt

| Thema | Buch | Hier gilt |
|---|---|---|
| Tore pro Spiel | „GPG 2.5+“ (S. 6, 9) · „1.5+“ je Team (S. 10, 13) · „1.3+“ (S. 19, 21) | 1.3 – die Checkliste des Systemkapitels (S. 21) |
| Zugelassene xG | 1.2+ (S. 6, 9) · 1.3+ (S. 11, 13) | 1.3, nur als Pluspunkt |
| Quote | 1.60–2.10 (S. 19) · 1.60–2.20 (S. 20, 21) · 1.60–1.90 für Kombis (S. 24) · 1.65 gilt auf S. 22 als „not enough value“ | 1.60–2.20 |
| Ligen | Serie A ist „Low BTTS“ (S. 8) und „Best BTTS League“ (S. 19); S. 28 warnt davor, nach Liga zu wetten | Liga-Anteil wird gemessen und gezeigt, ist kein Kriterium |
| Einsatz | 1/2/3 % nach Sicherheit (S. 22) · immer gleich (S. 31) | immer 1 Einheit |
| Rechenbeispiele S. 23 | „Winning Run“ setzt den ganzen Gewinn neu ein (10 → 104.98) – das Gegenteil der 1-%-Regel; „5 Bets“ zeigen 4 Schritte | nicht übernommen |
| Live-Schwellen | 2+ oder 4+ Schüsse aufs Tor, xG 0.5 / 0.8 / 1.0, gefährliche Angriffe 20+ / 30+; das Beispiel PSV–AZ (S. 22) hat je 2 Schüsse aufs Tor direkt unter der Liste, die 4+ verlangt | beide Angaben stehen in der Live-Karte |
| Live-Einstiegsquote | „Good time to bet“ bei 1.85 (S. 16) · erst ab 2.00 (S. 19, 22) | ab 2.00 |
| Quoten zwischen Fenster und roter Flagge | für 1.50–1.59 und 2.21–2.50 legt das Buch nichts fest; unter 1.50 sagt es „no value“ | unter 1.60: „nur live beobachten“ (auch unter 1.50, dann mit Hinweis auf die rote Flagge); über 2.20: kein Tipp – Festlegung |
| La Liga | „meiden“ (S. 19) – das Musterbeispiel für einen unterschätzten Tipp (S. 26, Celta–Osasuna) ist La Liga | ohne Wirkung, Ligen sind kein Kriterium |
| Beispiel S. 24 | Leverkusen kassiert 1.4 – der Filter daneben verlangt 1.5+ | Filter gilt |
| Zeitraum der Torschnitte | nicht genannt | dieselben letzten 10 Ligaspiele wie bei P1 |
| „Letzte 10 Spiele“ | nicht genannt, welche | Ligaspiele desselben Wettbewerbs; reicht die laufende Saison nicht, zählt die Vorsaison derselben Liga mit. Weniger als 10 (Aufsteiger): nicht prüfbar, kein Tipp |
| Heim/Auswärts | „last 10 home/away games“ (S. 8, 18, 28) | letzte 10 Heim- bzw. Auswärtsspiele, mindestens 5 |
| Alter der Spiele | nicht genannt | keine Altersgrenze: Die letzten 10 Heim- oder Auswärtsspiele können bis in die Vorsaison zurückreichen |
| Playoffs | nicht genannt; S. 5 warnt vor Entscheidungsspielen | Playoff- und K.-o.-Runden zählen nicht und werden nicht getippt |
| Trainer und Formationen (S. 12/13) | Namen und Klubs vom Stand des Buchs (Tabelle S. 32: März 2025) | nicht verwendet; Spielweise nur in der Handprüfung aus heutigen Quellen |

**Nicht übernommen:** Kombi- und Bet-Builder-Wetten (S. 24–25), „wahre Quote“ aus KI-Werkzeugen (S. 18),
Werkzeug-Empfehlungen, Tippgeber und Telegram-Gruppe (S. 32–38), Pokal- und Europapokalspiele (das Programm prüft nur Ligen).

## 7. Prüfungen des Programms

- `python3 btts/selbsttest.py` – die Schwellen an ihren Grenzen, die Beispiele des Buchs (Dortmund–Union,
  Atlético–Getafe, Bayern–Augsburg, Man City–Burnley, Fulham–Brentford), Zählen, Fenster („nur Spiele vor dem
  Anpfiff“, Heim und Auswärts nicht vertauscht, Playoffs ausgeschlossen), Rechnen der Bilanz. Nach jeder
  Änderung am Programm laufen lassen.
- `selbsttest.py --api` – eigene Zählung gegen die Teamwerte, die FootyStats selbst ausweist (dort mit Playoffs,
  weil FootyStats sie mitzählt).
- `rueckpruefung.py` – bewertet alle beendeten Ligaspiele seit 2023 mit denselben Regeln und misst Trefferquote
  und ROI. Hier wird gemessen, nicht angepasst: Die Schwellen bleiben die des Buchs.
- Stand und Ergebnisse: `btts/pruefbericht.md`.

## 8. Was das System kann – und was nicht

Die Rückprüfung (`pruefbericht.md`) zeigt: Die Buchregeln finden Spiele, in denen häufiger beide treffen. Der
Buchmacher preist das aber weitgehend ein. Ein gesicherter Gewinn ist damit nicht belegt – das Versprechen
des Buchs („consistently making profits“) wird von den Daten nicht gedeckt. Ob die Regeln mit den Quoten des
eigenen Buchmachers und der Handprüfung tragen, zeigt nur das Protokoll. Am System geändert wird nur auf das
Ja des Nutzers.

## Technik

```
FOOTYSTATS_KEY="$APIKEY" python3 btts/btts.py tag 2026-12-12 [--bis 2026-12-14] [Filter Liga/Team] [--quote ID=1.80]
python3 btts/ausfaelle.py 2026-12-12 [ID …]
FOOTYSTATS_KEY="$APIKEY" python3 btts/btts.py eintragen 2026-12-12 ID "ID:Notiz"
FOOTYSTATS_KEY="$APIKEY" python3 btts/btts.py auswerten [--von JJJJ-MM-TT] [--bis JJJJ-MM-TT]
FOOTYSTATS_KEY="$APIKEY" python3 btts/rueckpruefung.py [--ab 2023] [Liga …]
python3 btts/selbsttest.py [--api]
```

Der Tag gilt nach deutscher Zeit. Abrufe werden in `ausgabe/btts/speicher/` zwischengespeichert (laufende
Saison 3 Stunden). `ausgabe/` wird nicht committet, `btts/protokoll.csv` schon. Der Schlüssel wird nie
ausgegeben oder gespeichert; `HTTP 417` ist das Stundenlimit von FootyStats – dann warten.
