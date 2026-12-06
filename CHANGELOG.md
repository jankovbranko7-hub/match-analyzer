# Änderungsverlauf

## 2026-12-06
- **Spielbild ist das einzige System** (Nutzer 06.12.: „Spielbild soll komplett alles Alte definitiv ersetzen und es soll keine alten Analyse-Berichte oder Daten mehr aufrufen“). Entfernt: `SYSTEM.md`, `system/`, `scripts/`, `references/`, `evals/`, `reports/`, `research_notes/` und der bisherige Änderungsverlauf. `CLAUDE.md` neu: das System ist `spielbild/SPIELBILD.md`; nichts Altes wird aufgerufen, auch nicht aus dem Git-Verlauf.
- `spielbild/SPIELBILD.md`: Ablauf je Spiel (zuordnen, Topf, News, Spielbild, sechs Märkte, Wette, ⚠️, Prüf-Agent, Ausgabe), Regeln der Präzision, News-Liste mit Status, sieben Fragen zum Spielbild, vollständige ⚠️-Regel, Batch-Format, Auswerten, Grenzen. Ohne Schwellen, ohne Backtests.
- `spielbild/topf.py`: baut je Spiel den Daten- und News-Topf (`.md` und `.json`) aus FootyStats, API-Football, Sportmonks und Sports Mole; Zuordnung des Spiels über Anstoßzeit und Namen; Gegenproben (FootyStats zweimal gelesen; FootyStats gegen die Tabelle von API-Football). `--liste`, `--suche`, `--felder`.
- `spielbild/quellen.md` (Länderquellen), `spielbild/api_hinweise.md` (Saison-IDs, Namensvarianten, Besonderheiten der API), `spielbild/zahlencheck.py` (Zahlen der Analyse gegen den Topf), `.claude/agents/spielbild-pruefer.md` (Prüf-Agent).
