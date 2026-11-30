# Test „Gewicht der Ausfälle“ (29./30.11.2026)

Auftrag des Nutzers vom 29.11.2026 („Ja“ auf den Vorschlag, das Gewicht der Ausfälle zu prüfen). Forschung zu System C –
**keine Regel, kein System geändert**; der Sports-Mole-Check bleibt unberührt.

**Frage:** Sind Teams, deren heutiger Startelf viel von der bisherigen Stamm-Spielzeit (oder den bisherigen Toren) fehlt, vom
Markt falsch bepreist?
**Daten:** Bundesliga, Premier League, La Liga, Serie A, 2023/24 bis 29.11.2026: 4.809 Aufstellungen (FootyStats `match`, geladen
mit `b_aufstellung.py laden`), davon 3.867 Spiele ab dem 7. Saisonspiel beider Teams; Preise: FootyStats-Quote, dazu
Pinnacle-Eröffnung und -Schluss aus dem Bester-Preis-Test (3.863 Spiele zugeordnet). Zeitraum A = 2023/24–2024/25 (2.420 Spiele),
B = 2025/26–2026/27 (1.447 Spiele, zum Nachprüfen).
**Festgelegt vor dem Blick auf die Ergebnisse:** „fehlendes Gewicht“ = 1 − (bisherige Saison-Minuten der heutigen Startelf /
bisherige Minuten der elf meistgespielten Spieler); „fehlende Tore“ = Anteil der bisherigen Team-Tore von Spielern, die heute
nicht in der Startelf stehen; fünf Klassen mit Grenzen nur aus Zeitraum A. Beobachtbar ist nur die Startelf – Verletzung, Sperre
und Schonung sind nicht trennbar, und die Startelf ist erst etwa eine Stunde vor Anpfiff bekannt.
Aufruf: `python3 -I werkzeuge/c_ausfall_test.py --cache <Ordner> [--oa <Ordner des Bester-Preis-Tests>]`.

## Lesart (Claude)

1. **Der Markt preist die Aufstellung ein.** Bei den Teams, denen am meisten fehlt (oberstes Fünftel), sinkt die
   Pinnacle-Wahrscheinlichkeit von der Eröffnung zum Schluss von 36,8 % auf 34,9 % (A) bzw. von 39,5 % auf 36,9 % (B). Zur
   Schlussquote ist in keiner Klasse eine Lücke über der Schwankungsbreite übrig, die sich in B wiederholt.
2. **Zur Eröffnungsquote ist das geschwächte Team leicht überschätzt – aber zu wenig für einen Gewinn.** Oberstes Fünftel, Wette
   auf das geschwächte Team: Lücke −3,1* (A) und −1,1 (B). Auf den Gegner zu wetten bleibt trotzdem im Minus: −6,4 % / −7,8 % zur
   Eröffnung, −8,2 % / −8,6 % zum Schluss. Bei „fehlende Tore“ liegt der Gegner zur Eröffnung bei −4,5 % / −0,3 % – besser als
   blind, nicht im Plus.
3. **Vollständige Startelf:** Gegner von Teams, bei denen fast alles da ist, gewinnen seltener, als der Markt sagt (Lücke −4,3*
   in A, −3,3 in B zur Eröffnung) – auf solche Gegner zu wetten ist besonders schlecht (−19 % / −16 %). Das vollständige Team
   selbst: −7,8 % in A, +5,4 % (±12,4) in B – **nicht gleich in beiden Zeiträumen, kein Befund**.
4. **Der direkte Vergleich** (beim einen fehlt viel, beim anderen wenig → auf das vollständigere Team): −11,2 % / −11,2 % zur
   FootyStats-Quote, −12,8 % / −5,3 % zur Eröffnung – nichts.
5. **Fazit:** Das Gewicht der Ausfälle wirkt in die erwartete Richtung, aber der Markt hat es spätestens zum Schluss im Preis, und
   auch zur Eröffnung reicht der Rest nicht über die Marge. Dazu kommt: Die Startelf kennt man erst kurz vor Anpfiff. Kein
   nachgewiesener Vorteil. Bestätigt die kleinere Prüfung vom 28.11. (1.346 Spiele).

**Grenzen:** rund 120 Zellen – einzelne Sterne entstehen durch Zufall; ein Befund zählt nur bei gleicher Richtung in A und B.
Nur vier Ligen. „Fehlt“ ist aus der Startelf gelesen, nicht aus Verletzungslisten.

## Vollständige Ausgabe

```
Spiele mit Aufstellung und Quote (ab 7. Saisonspiel beider Teams): 3867 · A 2420 · B 1447 · ohne vollständige Aufstellung übersprungen: 0 · mit Pinnacle-Quoten: 3863

===== Fehlendes Gewicht (Spielminuten) der heutigen Startelf · Fünftel-Grenzen aus A: 0.08, 0.12, 0.17, 0.24 =====
-- Preis: FootyStats-Quote
   Klasse 1 (fast alles da) · A: auf das Team 969 · Treffer 39.1 % · Markt 38.8 % · Lücke +0.3 (±2.9) · Ertrag -8.0 % (±8.6) || auf den Gegner 969 · Treffer 32.9 % · Markt 37.1 % · Lücke -4.2 (±2.9) * · Ertrag -18.2 % (±9.3)
   Klasse 1 (fast alles da) · B: auf das Team 609 · Treffer 42.0 % · Markt 39.3 % · Lücke +2.8 (±3.7) · Ertrag +2.2 % (±12.0) || auf den Gegner 609 · Treffer 34.3 % · Markt 36.2 % · Lücke -1.9 (±3.6) · Ertrag -13.9 % (±11.7)
   Klasse 2 · A: auf das Team 968 · Treffer 38.1 % · Markt 39.0 % · Lücke -0.9 (±2.9) · Ertrag -9.0 % (±9.2) || auf den Gegner 968 · Treffer 34.2 % · Markt 37.4 % · Lücke -3.2 (±2.8) * · Ertrag -19.1 % (±8.7)
   Klasse 2 · B: auf das Team 567 · Treffer 35.4 % · Markt 37.7 % · Lücke -2.3 (±3.8) · Ertrag -18.3 % (±10.9) || auf den Gegner 567 · Treffer 37.7 % · Markt 37.9 % · Lücke -0.1 (±3.7) · Ertrag -11.3 % (±11.5)
   Klasse 3 · A: auf das Team 968 · Treffer 36.9 % · Markt 38.8 % · Lücke -1.9 (±2.9) · Ertrag -12.5 % (±9.2) || auf den Gegner 968 · Treffer 37.8 % · Markt 37.5 % · Lücke +0.3 (±2.8) · Ertrag -5.2 % (±10.4)
   Klasse 3 · B: auf das Team 621 · Treffer 35.7 % · Markt 37.8 % · Lücke -2.1 (±3.6) · Ertrag -12.9 % (±12.1) || auf den Gegner 621 · Treffer 39.0 % · Markt 37.7 % · Lücke +1.2 (±3.6) · Ertrag -5.1 % (±11.6)
   Klasse 4 · A: auf das Team 968 · Treffer 36.2 % · Markt 37.4 % · Lücke -1.3 (±2.8) · Ertrag -13.3 % (±9.4) || auf den Gegner 968 · Treffer 38.0 % · Markt 38.9 % · Lücke -0.9 (±2.9) · Ertrag -14.5 % (±8.2)
   Klasse 4 · B: auf das Team 575 · Treffer 36.0 % · Markt 36.2 % · Lücke -0.2 (±3.7) · Ertrag -8.4 % (±12.1) || auf den Gegner 575 · Treffer 40.3 % · Markt 39.0 % · Lücke +1.4 (±3.8) · Ertrag -3.6 % (±11.3)
   Klasse 5 (am meisten fehlt) · A: auf das Team 967 · Treffer 33.7 % · Markt 36.8 % · Lücke -3.1 (±2.8) * · Ertrag -19.8 % (±9.7) || auf den Gegner 967 · Treffer 41.1 % · Markt 40.0 % · Lücke +1.1 (±2.9) · Ertrag -5.7 % (±9.4)
   Klasse 5 (am meisten fehlt) · B: auf das Team 522 · Treffer 38.3 % · Markt 37.7 % · Lücke +0.6 (±3.9) · Ertrag -8.5 % (±12.0) || auf den Gegner 522 · Treffer 36.2 % · Markt 38.1 % · Lücke -1.9 (±3.9) · Ertrag -11.7 % (±13.4)
-- Preis: Pinnacle Eröffnung
   Klasse 1 (fast alles da) · A: auf das Team 968 · Treffer 39.2 % · Markt 38.6 % · Lücke +0.6 (±2.9) · Ertrag -7.8 % (±8.6) || auf den Gegner 968 · Treffer 33.0 % · Markt 37.3 % · Lücke -4.3 (±2.9) * · Ertrag -19.3 % (±9.0)
   Klasse 1 (fast alles da) · B: auf das Team 608 · Treffer 42.1 % · Markt 38.4 % · Lücke +3.7 (±3.7) * · Ertrag +5.4 % (±12.4) || auf den Gegner 608 · Treffer 34.2 % · Markt 37.5 % · Lücke -3.3 (±3.7) · Ertrag -15.6 % (±11.7)
   Klasse 2 · A: auf das Team 968 · Treffer 38.1 % · Markt 39.0 % · Lücke -0.9 (±2.9) · Ertrag -9.2 % (±9.1) || auf den Gegner 968 · Treffer 34.2 % · Markt 37.3 % · Lücke -3.1 (±2.9) * · Ertrag -18.8 % (±8.6)
   Klasse 2 · B: auf das Team 565 · Treffer 35.4 % · Markt 37.6 % · Lücke -2.2 (±3.8) · Ertrag -17.4 % (±11.0) || auf den Gegner 565 · Treffer 37.9 % · Markt 38.4 % · Lücke -0.5 (±3.8) · Ertrag -12.1 % (±11.3)
   Klasse 3 · A: auf das Team 968 · Treffer 36.9 % · Markt 39.0 % · Lücke -2.1 (±2.9) · Ertrag -12.8 % (±9.1) || auf den Gegner 968 · Treffer 37.8 % · Markt 37.4 % · Lücke +0.4 (±2.8) · Ertrag -5.5 % (±10.1)
   Klasse 3 · B: auf das Team 621 · Treffer 35.7 % · Markt 37.8 % · Lücke -2.1 (±3.6) · Ertrag -12.4 % (±12.0) || auf den Gegner 621 · Treffer 39.0 % · Markt 38.1 % · Lücke +0.9 (±3.6) · Ertrag -5.2 % (±11.4)
   Klasse 4 · A: auf das Team 967 · Treffer 36.2 % · Markt 37.5 % · Lücke -1.3 (±2.8) · Ertrag -13.1 % (±9.3) || auf den Gegner 967 · Treffer 38.1 % · Markt 38.9 % · Lücke -0.9 (±2.9) · Ertrag -13.5 % (±8.3)
   Klasse 4 · B: auf das Team 574 · Treffer 36.1 % · Markt 36.6 % · Lücke -0.6 (±3.7) · Ertrag -8.8 % (±12.0) || auf den Gegner 574 · Treffer 40.4 % · Markt 38.9 % · Lücke +1.5 (±3.8) · Ertrag -2.5 % (±11.3)
   Klasse 5 (am meisten fehlt) · A: auf das Team 967 · Treffer 33.7 % · Markt 36.8 % · Lücke -3.1 (±2.8) * · Ertrag -20.6 % (±9.2) || auf den Gegner 967 · Treffer 41.1 % · Markt 40.0 % · Lücke +1.0 (±2.9) · Ertrag -6.4 % (±9.1)
   Klasse 5 (am meisten fehlt) · B: auf das Team 520 · Treffer 38.5 % · Markt 39.5 % · Lücke -1.1 (±3.9) · Ertrag -11.1 % (±11.7) || auf den Gegner 520 · Treffer 36.3 % · Markt 36.9 % · Lücke -0.5 (±3.9) · Ertrag -7.8 % (±14.0)
-- Preis: Pinnacle Schluss
   Klasse 1 (fast alles da) · A: auf das Team 968 · Treffer 39.2 % · Markt 39.6 % · Lücke -0.5 (±2.9) · Ertrag -8.1 % (±8.8) || auf den Gegner 968 · Treffer 33.0 % · Markt 35.6 % · Lücke -2.6 (±2.8) · Ertrag -12.4 % (±10.5)
   Klasse 1 (fast alles da) · B: auf das Team 608 · Treffer 42.1 % · Markt 39.4 % · Lücke +2.7 (±3.7) · Ertrag +7.1 % (±13.5) || auf den Gegner 608 · Treffer 34.2 % · Markt 35.5 % · Lücke -1.3 (±3.6) · Ertrag -7.6 % (±13.5)
   Klasse 2 · A: auf das Team 968 · Treffer 38.1 % · Markt 39.2 % · Lücke -1.0 (±2.9) · Ertrag -6.4 % (±10.0) || auf den Gegner 968 · Treffer 34.2 % · Markt 36.3 % · Lücke -2.1 (±2.8) · Ertrag -13.4 % (±9.8)
   Klasse 2 · B: auf das Team 565 · Treffer 35.4 % · Markt 37.6 % · Lücke -2.2 (±3.8) · Ertrag -15.8 % (±11.3) || auf den Gegner 565 · Treffer 37.9 % · Markt 37.4 % · Lücke +0.4 (±3.7) · Ertrag -6.8 % (±12.3)
   Klasse 3 · A: auf das Team 968 · Treffer 36.9 % · Markt 38.8 % · Lücke -2.0 (±2.9) · Ertrag -9.6 % (±10.2) || auf den Gegner 968 · Treffer 37.8 % · Markt 36.8 % · Lücke +1.0 (±2.8) · Ertrag -0.4 % (±11.7)
   Klasse 3 · B: auf das Team 621 · Treffer 35.7 % · Markt 37.5 % · Lücke -1.7 (±3.6) · Ertrag -8.5 % (±13.5) || auf den Gegner 621 · Treffer 39.0 % · Markt 37.5 % · Lücke +1.5 (±3.6) · Ertrag -0.9 % (±12.3)
   Klasse 4 · A: auf das Team 967 · Treffer 36.2 % · Markt 36.6 % · Lücke -0.4 (±2.8) · Ertrag -9.0 % (±10.2) || auf den Gegner 967 · Treffer 38.1 % · Markt 39.1 % · Lücke -1.1 (±2.9) · Ertrag -12.8 % (±8.5)
   Klasse 4 · B: auf das Team 574 · Treffer 36.1 % · Markt 35.8 % · Lücke +0.3 (±3.7) · Ertrag -4.0 % (±12.8) || auf den Gegner 574 · Treffer 40.4 % · Markt 38.8 % · Lücke +1.6 (±3.8) · Ertrag +0.6 % (±12.0)
   Klasse 5 (am meisten fehlt) · A: auf das Team 967 · Treffer 33.7 % · Markt 34.9 % · Lücke -1.2 (±2.8) · Ertrag -14.2 % (±10.8) || auf den Gegner 967 · Treffer 41.1 % · Markt 41.2 % · Lücke -0.2 (±2.9) · Ertrag -8.2 % (±9.3)
   Klasse 5 (am meisten fehlt) · B: auf das Team 520 · Treffer 38.5 % · Markt 36.9 % · Lücke +1.6 (±3.9) · Ertrag -1.7 % (±13.3) || auf den Gegner 520 · Treffer 36.3 % · Markt 38.3 % · Lücke -2.0 (±3.9) · Ertrag -8.6 % (±14.8)

===== Anteil der bisherigen Team-Tore, der heute nicht in der Startelf steht · Fünftel-Grenzen aus A: 0.25, 0.35, 0.44, 0.54 =====
-- Preis: FootyStats-Quote
   Klasse 1 (fast alles da) · A: auf das Team 952 · Treffer 40.8 % · Markt 40.9 % · Lücke -0.1 (±2.9) · Ertrag -9.0 % (±8.6) || auf den Gegner 952 · Treffer 31.4 % · Markt 36.0 % · Lücke -4.6 (±2.9) * · Ertrag -19.7 % (±10.3)
   Klasse 1 (fast alles da) · B: auf das Team 530 · Treffer 40.6 % · Markt 38.8 % · Lücke +1.7 (±3.9) · Ertrag -2.2 % (±12.1) || auf den Gegner 530 · Treffer 36.8 % · Markt 36.7 % · Lücke +0.0 (±3.9) · Ertrag -10.8 % (±12.1)
   Klasse 2 · A: auf das Team 962 · Treffer 39.9 % · Markt 41.4 % · Lücke -1.5 (±2.9) · Ertrag -13.5 % (±8.1) || auf den Gegner 962 · Treffer 32.8 % · Markt 35.2 % · Lücke -2.4 (±2.8) · Ertrag -17.4 % (±9.2)
   Klasse 2 · B: auf das Team 592 · Treffer 40.4 % · Markt 39.7 % · Lücke +0.6 (±3.7) · Ertrag -3.6 % (±11.5) || auf den Gegner 592 · Treffer 33.4 % · Markt 35.8 % · Lücke -2.3 (±3.7) · Ertrag -12.3 % (±13.3)
   Klasse 3 · A: auf das Team 952 · Treffer 37.9 % · Markt 39.1 % · Lücke -1.2 (±2.9) · Ertrag -7.9 % (±9.7) || auf den Gegner 952 · Treffer 37.3 % · Markt 37.1 % · Lücke +0.2 (±2.9) · Ertrag -10.1 % (±9.1)
   Klasse 3 · B: auf das Team 540 · Treffer 38.3 % · Markt 39.8 % · Lücke -1.5 (±3.9) · Ertrag -9.8 % (±12.9) || auf den Gegner 540 · Treffer 35.0 % · Markt 36.1 % · Lücke -1.1 (±3.8) · Ertrag -13.9 % (±11.7)
   Klasse 4 · A: auf das Team 936 · Treffer 32.9 % · Markt 35.9 % · Lücke -3.0 (±2.9) * · Ertrag -18.8 % (±9.4) || auf den Gegner 936 · Treffer 39.0 % · Markt 40.0 % · Lücke -1.0 (±2.9) · Ertrag -11.0 % (±9.1)
   Klasse 4 · B: auf das Team 562 · Treffer 37.0 % · Markt 36.2 % · Lücke +0.8 (±3.8) · Ertrag -7.7 % (±12.2) || auf den Gegner 562 · Treffer 39.7 % · Markt 39.2 % · Lücke +0.5 (±3.8) · Ertrag -6.5 % (±11.7)
   Klasse 5 (am meisten fehlt) · A: auf das Team 950 · Treffer 33.3 % · Markt 34.3 % · Lücke -1.1 (±2.8) · Ertrag -13.5 % (±10.5) || auf den Gegner 950 · Treffer 42.6 % · Markt 41.8 % · Lücke +0.8 (±2.9) · Ertrag -4.4 % (±9.0)
   Klasse 5 (am meisten fehlt) · B: auf das Team 594 · Treffer 33.8 % · Markt 35.6 % · Lücke -1.7 (±3.6) · Ertrag -17.6 % (±11.6) || auf den Gegner 594 · Treffer 41.6 % · Markt 39.9 % · Lücke +1.6 (±3.7) · Ertrag -2.6 % (±11.5)
-- Preis: Pinnacle Eröffnung
   Klasse 1 (fast alles da) · A: auf das Team 951 · Treffer 40.8 % · Markt 40.9 % · Lücke -0.1 (±2.9) · Ertrag -8.2 % (±8.6) || auf den Gegner 951 · Treffer 31.4 % · Markt 35.9 % · Lücke -4.4 (±2.9) * · Ertrag -20.4 % (±9.7)
   Klasse 1 (fast alles da) · B: auf das Team 528 · Treffer 40.7 % · Markt 38.4 % · Lücke +2.3 (±3.9) · Ertrag -0.5 % (±12.3) || auf den Gegner 528 · Treffer 36.7 % · Markt 37.5 % · Lücke -0.8 (±3.9) · Ertrag -12.6 % (±11.8)
   Klasse 2 · A: auf das Team 962 · Treffer 39.9 % · Markt 41.3 % · Lücke -1.4 (±2.9) · Ertrag -13.6 % (±8.1) || auf den Gegner 962 · Treffer 32.8 % · Markt 35.3 % · Lücke -2.4 (±2.8) · Ertrag -17.3 % (±9.2)
   Klasse 2 · B: auf das Team 588 · Treffer 40.5 % · Markt 39.4 % · Lücke +1.0 (±3.7) · Ertrag -2.8 % (±11.5) || auf den Gegner 588 · Treffer 33.7 % · Markt 36.4 % · Lücke -2.7 (±3.7) · Ertrag -13.1 % (±13.1)
   Klasse 3 · A: auf das Team 952 · Treffer 37.9 % · Markt 39.1 % · Lücke -1.2 (±2.9) · Ertrag -8.4 % (±9.4) || auf den Gegner 952 · Treffer 37.3 % · Markt 37.2 % · Lücke +0.0 (±2.9) · Ertrag -9.5 % (±9.1)
   Klasse 3 · B: auf das Team 540 · Treffer 38.3 % · Markt 39.7 % · Lücke -1.3 (±3.9) · Ertrag -8.8 % (±13.0) || auf den Gegner 540 · Treffer 35.0 % · Markt 36.6 % · Lücke -1.6 (±3.8) · Ertrag -13.5 % (±11.9)
   Klasse 4 · A: auf das Team 936 · Treffer 32.9 % · Markt 36.0 % · Lücke -3.1 (±2.9) * · Ertrag -19.3 % (±9.1) || auf den Gegner 936 · Treffer 39.0 % · Markt 40.1 % · Lücke -1.1 (±2.9) · Ertrag -11.8 % (±8.9)
   Klasse 4 · B: auf das Team 562 · Treffer 37.0 % · Markt 36.8 % · Lücke +0.2 (±3.8) · Ertrag -7.2 % (±12.3) || auf den Gegner 562 · Treffer 39.7 % · Markt 39.0 % · Lücke +0.7 (±3.8) · Ertrag -4.7 % (±11.7)
   Klasse 5 (am meisten fehlt) · A: auf das Team 949 · Treffer 33.3 % · Markt 34.4 % · Lücke -1.1 (±2.8) · Ertrag -13.9 % (±10.1) || auf den Gegner 949 · Treffer 42.7 % · Markt 41.8 % · Lücke +0.9 (±2.9) · Ertrag -4.5 % (±8.9)
   Klasse 5 (am meisten fehlt) · B: auf das Team 594 · Treffer 33.8 % · Markt 36.8 % · Lücke -2.9 (±3.6) · Ertrag -19.6 % (±11.2) || auf den Gegner 594 · Treffer 41.6 % · Markt 39.3 % · Lücke +2.3 (±3.7) · Ertrag -0.3 % (±11.8)
-- Preis: Pinnacle Schluss
   Klasse 1 (fast alles da) · A: auf das Team 951 · Treffer 40.8 % · Markt 41.2 % · Lücke -0.4 (±2.9) · Ertrag -7.5 % (±9.0) || auf den Gegner 951 · Treffer 31.4 % · Markt 34.9 % · Lücke -3.5 (±2.8) * · Ertrag -14.5 % (±11.7)
   Klasse 1 (fast alles da) · B: auf das Team 528 · Treffer 40.7 % · Markt 38.8 % · Lücke +1.9 (±3.9) · Ertrag +2.3 % (±12.9) || auf den Gegner 528 · Treffer 36.7 % · Markt 36.2 % · Lücke +0.5 (±3.9) · Ertrag -6.2 % (±12.9)
   Klasse 2 · A: auf das Team 962 · Treffer 39.9 % · Markt 41.7 % · Lücke -1.8 (±2.9) · Ertrag -12.6 % (±8.4) || auf den Gegner 962 · Treffer 32.8 % · Markt 34.3 % · Lücke -1.5 (±2.8) · Ertrag -12.3 % (±10.5)
   Klasse 2 · B: auf das Team 588 · Treffer 40.5 % · Markt 39.6 % · Lücke +0.8 (±3.7) · Ertrag +0.0 % (±12.2) || auf den Gegner 588 · Treffer 33.7 % · Markt 35.4 % · Lücke -1.7 (±3.7) · Ertrag -5.2 % (±15.7)
   Klasse 3 · A: auf das Team 952 · Treffer 37.9 % · Markt 38.9 % · Lücke -1.0 (±2.9) · Ertrag -4.4 % (±10.7) || auf den Gegner 952 · Treffer 37.3 % · Markt 36.7 % · Lücke +0.6 (±2.9) · Ertrag -6.0 % (±9.7)
   Klasse 3 · B: auf das Team 540 · Treffer 38.3 % · Markt 39.5 % · Lücke -1.2 (±3.9) · Ertrag -5.8 % (±14.4) || auf den Gegner 540 · Treffer 35.0 % · Markt 35.8 % · Lücke -0.8 (±3.8) · Ertrag -9.9 % (±12.5)
   Klasse 4 · A: auf das Team 936 · Treffer 32.9 % · Markt 35.2 % · Lücke -2.3 (±2.9) · Ertrag -15.4 % (±10.2) || auf den Gegner 936 · Treffer 39.0 % · Markt 40.0 % · Lücke -1.0 (±2.9) · Ertrag -10.1 % (±9.2)
   Klasse 4 · B: auf das Team 562 · Treffer 37.0 % · Markt 35.8 % · Lücke +1.2 (±3.7) · Ertrag -2.1 % (±13.8) || auf den Gegner 562 · Treffer 39.7 % · Markt 38.9 % · Lücke +0.8 (±3.8) · Ertrag -2.4 % (±12.4)
   Klasse 5 (am meisten fehlt) · A: auf das Team 949 · Treffer 33.3 % · Markt 32.8 % · Lücke +0.5 (±2.8) · Ertrag -7.4 % (±11.7) || auf den Gegner 949 · Treffer 42.7 % · Markt 42.4 % · Lücke +0.2 (±2.9) · Ertrag -4.3 % (±9.4)
   Klasse 5 (am meisten fehlt) · B: auf das Team 594 · Treffer 33.8 % · Markt 35.0 % · Lücke -1.1 (±3.6) · Ertrag -12.6 % (±12.5) || auf den Gegner 594 · Treffer 41.6 % · Markt 39.9 % · Lücke +1.7 (±3.7) · Ertrag +0.2 % (±12.0)

===== Unterschied: beim einen Team fehlt viel (oberstes Fünftel), beim anderen wenig (unterste zwei Fünftel) → auf das vollständigere Team =====
   FootyStats-Quote · A: 359 · Treffer 40.4 % · Markt 41.1 % · Lücke -0.7 (±4.7) · Ertrag -11.2 % (±13.7)
   FootyStats-Quote · B: 191 · Treffer 38.2 % · Markt 39.0 % · Lücke -0.8 (±6.5) · Ertrag -11.2 % (±19.2)
   Pinnacle Eröffnung · A: 359 · Treffer 40.4 % · Markt 41.2 % · Lücke -0.9 (±4.7) · Ertrag -12.8 % (±13.0)
   Pinnacle Eröffnung · B: 190 · Treffer 38.4 % · Markt 36.9 % · Lücke +1.5 (±6.5) · Ertrag -5.3 % (±20.8)
   Pinnacle Schluss · A: 359 · Treffer 40.4 % · Markt 43.7 % · Lücke -3.3 (±4.7) · Ertrag -17.6 % (±12.1)
   Pinnacle Schluss · B: 190 · Treffer 38.4 % · Markt 39.4 % · Lücke -1.0 (±6.5) · Ertrag -9.0 % (±19.7)

(* = Lücke größer als 2 Standardfehler; ein Befund zählt nur, wenn er in A und B in dieselbe Richtung zeigt)
```
