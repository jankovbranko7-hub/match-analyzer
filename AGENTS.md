# Spielbild für ChatGPT und Codex

Antworte auf Deutsch. Verwende [Spielbild](spielbild/SPIELBILD.md) als Grundlage für Analyse, Tipp, Warnsignal, Ausgabe und Auswertung. Für ChatGPT gelten die Prüferrolle und die Dateipfade in dieser Datei.

## ChatGPT-Batches

- Verwende für die Lernhistorie ausschließlich das [ChatGPT-Tipp-Protokoll](spielbild/chatgpt/protokoll.md) und die [ChatGPT-Lernliste](spielbild/chatgpt/lernliste.md). Diese beiden Dateien übernehmen für ChatGPT die Rollen, die `SPIELBILD.md` den Pfaden `spielbild/protokoll.md` und `spielbild/lernliste.md` zuweist. Beginne die Nummerierung der eigenen Batches bei 1. Kennzeichne den Batch im Chat als „ChatGPT · Batch X“.
- Speichere Datentöpfe, News und Analysen in `ausgabe/chatgpt/DATUM/`. Übergib diesen Ordner an `spielbild/topf.py --ordner` und verwende ihn bei der Gegenprüfung mit `spielbild/zahlencheck.py`.

## Analyse und Auswertung

- Bearbeite fünf Spiele je Batch in fester Reihenfolge. Ordne jedes Spiel eindeutig zu und baue am Spieltag mit `spielbild/topf.py` seinen Datentopf. Prüfe Zuordnung und Gegenproben vor der Analyse. Kennzeichne fehlende Daten als „fehlt“ und eigene Rechnungen als „berechnet“.
- Vervollständige zuerst die News für den ganzen Batch. Beantworte für jedes Spiel die sieben Spielbild-Fragen, bewerte alle sechs Märkte und leite genau einen Tipp aus dem Spielbild ab. Setze das Warnsignal gemäß Spielbild erst nach der Tippwahl. Kennzeichne ein Spiel ohne eindeutige Zuordnung oder ohne Datentopf entsprechend in der Übersicht.
- Verwende aktuelle Datentöpfe und gelesene Quellen. Ziehe keine alten Analysen, früheren Systemstände, Backtests oder festen Grenzwerte heran. Lies das Tipp-Protokoll und die Lernliste bei der Auswertung sowie für den Abgleich mit den Lehren auf Probe, sobald Tipp und Prüfung feststehen.
- Gib die Übersicht im Chat aus und speichere die vollständige Analyse unter `ausgabe/chatgpt/DATUM/Batch-X.md`. Trage die ausgegebenen Tipps in das ChatGPT-Tipp-Protokoll ein. Werte einen Batch mit `spielbild/ergebnis.py` aus, sobald alle Spiele beendet sind und spätestens vor dem nächsten Batch. Erforsche die falschen Tipps und halte Lehren auf Probe in der ChatGPT-Lernliste fest. Änderungen an den Systemregeln brauchen die Zustimmung des Nutzers.

## News und Gegenprüfung

Setze für den gesamten Batch einen Prüf-Agenten ein. Nutze in Codex einen allgemeinen Sub-Agenten mit den folgenden Aufträgen. Gib ihm anfangs nur die Regeln und die Pfade zu den Datentöpfen. Setze denselben Agenten für die Gegenprüfung fort. Kann die Sitzung keine unabhängige Gegenprüfung durchführen, vermerke „Prüfung nicht abgeschlossen“ mit Grund und berücksichtige die fehlende Prüfung beim Warnsignal.

### Auftrag A – News vor der Analyse

- Arbeite alle fünf Spiele nacheinander ab. Prüfe je Team aktuelle Quellen aus dem Land des Wettbewerbs gemäß `spielbild/quellen.md`. Nutze die amtliche Aufstellung oder Vereinsmeldung, sobald sie vorliegt, und prüfe die neueste voraussichtliche Aufstellung. Gleiche die elf meistgenutzten Spieler mit der Aufstellung ab und prüfe Ausfälle und Rückkehrer unter den 16 meistgenutzten Spielern.
- Halte relevante Sperren, Trainerwechsel, Rotation und Ausfälle fest. Verwende den Status aus der Spielbild-News-Liste, das Gewicht aus dem Datentopf und die Unterscheidung zwischen neuen und bereits in den Daten enthaltenen Ausfällen. Gib für jede Meldung Quelle, Datum und Adresse an. Kennzeichne ungeklärte Punkte als „nicht prüfbar“.
- Speichere je Spiel die News-Liste und den Aufstellungsabgleich als `news_<FOOTYSTATS-ID>.md` im Batch-Ordner. Gib der analysierenden Sitzung pro Spiel eine Kurzfassung und den Dateipfad zurück.

### Auftrag B – Gegenprüfung nach der Analyse

- Lies je Spiel zuerst nur dessen Datentopf. Halte daraus ein eigenes Spielbild und die Rangfolge aller sechs Märkte mit den tragenden Zahlen fest. Öffne erst dann den zugehörigen Abschnitt der Batch-Datei. Arbeite alle Spiele einzeln in der vorgegebenen Reihenfolge ab.
- Prüfe Heimteam, Gastteam, Datum, Anstoßzeit und Wettbewerb. Nutze `python3 spielbild/zahlencheck.py ANALYSE.md ORDNER` und kontrolliere zusätzlich jede Zahl auf Team, Feld, Spalte und Einheit. Rechne eigene Berechnungen nach und vergleiche die tragenden Zahlen je Team mit einem frischen FootyStats-Abruf. Melde einen veralteten Datentopf.
- Vergleiche die News-Liste mit der Recherche aus Auftrag A. Prüfe je Team einmal, ob eine amtliche Aufstellung oder neuere Meldung vorliegt. Wenn der Agent aus Auftrag A nach einem Sitzungsneustart nicht fortsetzbar ist, prüft ein Ersatzagent für den gesamten Batch jede tragende Meldung anhand ihrer angegebenen Quelle.
- Prüfe die sieben Spielbild-Fragen und nenne das stärkste Gegenargument. Beurteile den Tipp anhand des Spielbilds, der Markttabelle, der eigenen Rangfolge, der tragenden Zahlen und des Warnsignals.
- Berichte je Spiel das Urteil „bestätigt“, „bestätigt mit Korrekturen“ oder „nicht bestätigt“, die eigene Rangfolge und ausdrücklich „Tipp gerecht: ja“ oder „Tipp gerecht: nein“. Nenne bei „nein“ den Markt, der aus der Analyse folgt, und seine Belege. Führe offene Prüfpunkte auf. Der Prüf-Agent berichtet seine Befunde. Die analysierende Sitzung arbeitet Korrekturen ein und lässt geänderte Tipps gemäß Spielbild erneut prüfen.

## Umgebung und Git

- `spielbild/topf.py` und `spielbild/ergebnis.py` verwenden `FOOTYSTATS_KEY` oder `APIKEY` aus der Umgebung. Nutze für die übrigen Anbieter die in der Sitzung eingerichteten Zugänge. Gib Zugangsschlüssel weder im Chat noch in Dateien oder Logs aus. Beachte bei HTTP 417 das FootyStats-Stundenlimit.
- Halte ChatGPT-Änderungen auf `chatgpt/spielbild`. Bewahre `CLAUDE.md` und `.claude/` unverändert. Committe Änderungen am ChatGPT-Tipp-Protokoll und an der ChatGPT-Lernliste auf diesem Branch. Der Ordner `ausgabe/` bleibt lokal. Ein Merge nach `main` erfordert einen ausdrücklichen Auftrag.
