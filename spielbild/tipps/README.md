# Tipp-Speicher

Hier legt jeder Chat seinen Tipp ab – **eine Datei je Spiel**, `DATUM_ID_Heim-Gast.md`.

- Gespeichert wird immer genau eine der sechs Wettarten: **Heimsieg, Auswärtssieg, Over 2.5, Under 2.5,
  BTTS Ja, BTTS Nein** – dazu Quote, ⚠️ (oder „–“ = freigegeben), Prüfung, Bild und Meldungen.
- Die Dateien schreibt `spielbild/speicher.py` (Abschnitt „Tipp-Speicher“ in `spielbild/SPIELBILD.md`).
  Die Tabelle oben in jeder Datei liest das Skript – Feldnamen nicht ändern.
- Alle Tipps auf einen Blick: `python3 spielbild/speicher.py liste` · nur die offenen: `liste --offen`.
- Kein Chat überschreibt die Datei eines anderen.
