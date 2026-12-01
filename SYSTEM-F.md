# System F („Spielfilm“) · Version 0.1 – Rohbau, noch kein Tipp-System

Eigenes System von Claude, begonnen am 30.11./01.12.2026 auf Wunsch des Nutzers („FootyStats komplett rauslassen … komplett etwas
Eigenes auf die Beine stellen“). **Ohne FootyStats, ohne fremde Kennzahlen, ohne Regeln aus anderen Systemen.** Steht neben dem
Sports-Mole-Check und ändert dort nichts. Stand der Probe: `system-f/probe-2026-12-01.md`.

## Gedanke

Alle bisherigen Systeme vergleichen Stärken (Tabelle, Form, Tore, xG) und lesen Nachrichten. Der Spielfilm rechnet ein Spiel als
**Ablauf**:

1. **Chancen statt Tore, selbst gemessen.** Jeder Schuss bekommt einen eigenen Chancenwert – aus Ort auf dem Feld, Torwinkel,
   Kopfball, Entstehung (Spiel, Ecke, Standard, Freistoß, Konter) und Art der Vorlage (Flanke, Steckpass).
2. **Spielstand.** Je Team wird getrennt geführt, wie viel es bei Rückstand, Gleichstand und Führung erspielt und zulässt.
3. **Entstehung.** Chancen aus dem Spiel, nach ruhendem Ball und aus Kontern laufen als getrennte Kanäle; in der Paarung trifft
   die Stärke des einen auf die Schwäche des anderen im selben Kanal.
4. **Ablaufrechnung.** Minute für Minute über alle Spielstände, exakt gerechnet: Erst ein Tor ändert den Spielstand, der
   Spielstand ändert das Verhalten beider Teams. Heraus kommt die Verteilung aller Endstände und daraus jede Wette.

## Daten

Offene Spieldaten-Schnittstelle von ESPN (kein Schlüssel): je Spiel der ganze Spielverlauf – jeder Schuss mit Sekunde, Ort,
Entstehung und Ausgang –, Tore, Platzverweise, Wechsel, Startelf mit Positionen. Derzeit sieben Ligen mit vollem Spielverlauf
(Bundesliga, Premier League, La Liga, Serie A, Ligue 1, Eredivisie, Primeira Liga) seit August 2025: 3.194 Spiele, rund 80.000
Schüsse. Die Süper Lig führt ESPN ohne Schüsse im Spielverlauf – dort rechnet der Spielfilm nicht. Die bei ESPN geführte Quote
(ein Anbieter) dient **nur als Messlatte** in der Probe.

## Stand der Probe (01.12.2026) – ehrlich

- **Der eigene Chancenwert stimmt.** Gelernt an 2025/26, geprüft an 23.002 ungesehenen Schüssen 2026/27: 2.348 Tore erwartet,
  2.311 gefallen; in jeder Klasse passen Erwartung und Wirklichkeit.
- **Als Vorhersage ist der Spielfilm so gut wie ein gewöhnlicher Stärkevergleich – nicht besser.** 720 geprüfte Spiele; alle
  Unterschiede liegen innerhalb der Schwankung.
- **Der Markt ist beim Sieger klar besser** (Log-Verlust 0,954 gegen 0,976). Wo der Spielfilm anders urteilt als der Markt,
  hatte der Markt recht. Bei Über/Unter liegt der Spielfilm näher am Markt (0,694 gegen 0,683), aber nicht vorn.
- **Die Kernidee „Stärke vom Markt, Form vom Spielfilm“ trägt bisher nicht:** Mit derselben Markt-Vorgabe sagt die Rechnung mit
  Spielstand Remis, Beide treffen, Über 1,5/3,5 und zu null nicht besser voraus als die Rechnung ohne (693 Spiele).
- **„Elf statt Team“ trägt nicht:** Fehlen drei oder mehr Stammspieler neu in der Startelf, gewinnt das Team so oft, wie der
  Markt sagt (39,1 % gegen 39,6 %; 1.462 Team-Spiele). Der frühere Hinweis aus anderen Daten bestätigt sich hier nicht.

**Folge:** System F liefert in dieser Fassung **keine Tipps**. Es gibt keinen Beleg, dass es mehr weiß als der Preis.

## Was der Rohbau trotzdem ist

- Eine eigene, von FootyStats unabhängige Datengrundlage mit Schuss-Daten für sieben Ligen.
- Ein geeichter eigener Chancenwert und Team-Profile, die es so in keinem der anderen Systeme gibt (Verhalten je Spielstand,
  Chancen je Kanal).
- Eine Ablaufrechnung, die für jedes Spiel alle Märkte samt Mindestquote ausgeben kann.

## Offen (nichts davon ist zugesagt)

- Mehr Spielzeiten laden – die Profile je Spielstand ruhen bisher auf höchstens anderthalb Saisons je Team.
- Spieler statt Team: Chancenwert je Spieler und Minute, damit eine geänderte Elf die Raten ändert.
- Platzverweise und Wechsel in die Ablaufrechnung nehmen.
- Jede Erweiterung wird wie hier geprüft: nur an Spielen, die das Modell nicht kannte, und gegen den Markt als Messlatte.

## Werkzeuge

- `werkzeuge/f_daten.py holen|stand --cache <Ordner> [--ligen …] [--ab JJJJMM]` – Spielverläufe laden und schlank ablegen.
- `werkzeuge/f_modell.py` – Chancenwert, Team-Profile, Ablaufrechnung, Ankern an einer Vorgabe.
- `werkzeuge/f_probe.py --cache <Ordner>` – die Probe (fünf Abschnitte).
