# System G („Verbund“) · Version 0.1 – Forschungsstand, noch kein Tipp-System

Eigenes Verbund-Modell von Claude, gebaut am 01.12.2026 auf Wunsch des Nutzers („Forsche nach der stärksten
Rechenmodell-Kombination, die es so noch nicht gibt, setz das Puzzle zusammen und recherchiere eigenständig“). Steht neben allen
anderen Systemen und ändert dort nichts. Probe: `system-g/probe-2026-12-01.md`.

## Was die Recherche ergab

- Das stärkste offen veröffentlichte Verfahren sind **Stärke-Ranglisten (Pi-Ratings) als Merkmale für Gradient Boosting** –
  Sieger der Soccer Prediction Challenge 2017 (Hubáček u. a.) und bestes Ergebnis in späteren Vergleichen (Berrar u. a.,
  Yeung u. a. 2023).
- **Die Form der Tor-Verteilung** (Poisson, Dixon-Coles) zählt weit weniger als die Tor-Erwartung selbst.
- **Der Markt bleibt die Messlatte**; Arbeiten, die ihn schlagen wollen, nutzen meist seine eigenen Zahlen.
- Nicht gefunden habe ich ein Modell, das **beim Markt startet und nur dessen Fehler lernt** und dafür die Märkte
  **gegeneinander** liest. Das heißt nicht, dass es das nirgends gibt – professionelle Wettgruppen veröffentlichen nicht.

## Das Puzzle

1. **Ranglisten:** Pi-Ratings aus Toren, Pi-Ratings aus xG (je Team ein Heim- und ein Auswärtswert), dazu Elo.
2. **Tor-Rechnung:** erwartete Tore beider Teams aus Saisonwerten (Tore und xG, zum Liga-Schnitt geschrumpft) → Poisson →
   Wahrscheinlichkeit jedes Marktes.
3. **Quermarkt:** das Torbild aus den Hauptmärkten (Sieg/Remis/Sieg, Über/Unter 2,5) und sein Abstand zu jedem Nebenmarkt
   (eigener Befund vom 30.11.: Die Hauptmärkte wissen mehr als die Nebenmärkte).
4. **Verbund:** Gradient Boosting, das bei der Markt-Wahrscheinlichkeit **startet** und aus den Teilen 1–3 nur die
   **Korrektur** lernt. Findet es nichts, bleibt genau der Markt stehen – das Modell kann also nicht schlechter werden, weil es
   die Stärke falsch einschätzt.

Daten: FootyStats `league-matches`, 46 Ligen, 2020/21 bis 30.11.2026, 94.101 Spiele, 54 Merkmale je Spiel – alle nur aus dem,
was vor dem Anstoß bekannt war. Der Spielverlauf von ESPN (System F) ist noch **nicht** eingebaut: Er liegt erst für sieben
Ligen und anderthalb Spielzeiten vor.

## Stand der Probe (01.12.2026) – ehrlich

Gelernt an 2020/21–2024/25, geprüft an 18.340 Spielen der Jahre 2025/26 und 2026/27, die das Modell nie gesehen hat.

- **Sieg/Remis/Sieg und Über/Unter 2,5:** keine Verbesserung gegenüber dem Markt. Dort ist nichts zu holen.
- **Nebenmärkte:** eine sehr kleine, aber über der Zufallsgrenze liegende Verbesserung bei Über/Unter 1,5 und „Beide treffen“
  (Log-Verlust um 0,0003 bis 0,0005 besser), schwächer bei Über/Unter 3,5.
- **Als Wette:** Alle Wetten, bei denen Modell × Quote den Einsatz übersteigt, brachten zusammen **+2,5 % je Einsatz
  (±6,4; 2.591 Wetten)** – 2025/26 +4,2 %, 2026/27 −2,4 %. Das ist „um null“, nicht gesichert im Plus. Blind kosten dieselben
  Märkte 4 bis 13 %.
- **Mit dem besten Preis mehrerer Anbieter** (Probe: 614 Spiele): −0,1 % (±5,8; 1.396 Wetten); nur hiesige Anbieter +3,2 %
  (±9,1; 729). Ebenfalls um null.
- **Was das Modell gelernt hat:** vor allem Liga-Eigenheiten und die Quermarkt-Abstände; Ranglisten und Tor-Rechnung tragen
  neben dem Markt wenig bei.

**Folge:** Das Verbund-Modell ist das erste Modell in diesem Projekt, dessen Wetten an ungesehenen Spielen nicht im Minus
lagen. Ein Gewinn ist damit nicht belegt. Es liefert in dieser Fassung **keine Tipps**.

## Offen (nichts davon ist zugesagt)

- Spielverlauf von ESPN als fünftes Teil, sobald mehr Spielzeiten geladen sind.
- Tagesausgabe: je Spiel und Markt die Wahrscheinlichkeit des Modells und die Mindestquote.
- Probelauf nach vorn mit notierten Quoten – nur der zeigt, ob das „um null“ am Schalter hält.

## Werkzeug

`werkzeuge/g_verbund.py --cache <e-Cache> [--preise <Ordner aus c_quer_preis.py sammeln>]` – baut die Merkmale, lernt, prüft.
Braucht `lightgbm` (`pip install lightgbm`).

## Quellen der Recherche

- Hubáček, Šourek, Železný: Learning to predict soccer results from relational data with gradient boosted trees –
  https://ida.fel.cvut.cz/papers/hubacek2019learning.html
- Yeung u. a.: Evaluating Soccer Match Prediction Models (CatBoost mit Pi-Ratings) – https://arxiv.org/abs/2309.14807v1
- Constantinou: Dolores (Pi-Ratings, Bayes-Netz) –
  https://qmro.qmul.ac.uk/xmlui/bitstream/123456789/38063/1/Constantinou%20Dolores%20A%20model%202018%20Accepted.pdf
- Kaunitz, Zhong, Kreiner: Beating the bookies with their own numbers – https://pdf.arxiv.org/pdf/1710.02824
- Qualifikations-Prognose für die neue UEFA-Ligaphase (Dixon-Coles gegen Poisson) – https://arxiv.org/pdf/2508.20075
