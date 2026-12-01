# Spielsuche – eigene Seite nach dem Vorbild von „Match Search“ und „Match Feed“ (seit 01.12.2026)

Wunsch des Nutzers vom 01.12.2026 (zwei FootyStats-Texte zur Spielsuche und zur Spielübersicht): eine eigene Seite, die das
kann. Sie ist eine **Suchhilfe**, kein System und gibt keine Tipps; der Sports-Mole-Check bleibt unberührt.

- **Seite:** https://claude.ai/artifact/4Fif9hAzX83CiWmHK349ar (privat – nur der Nutzer kann sie öffnen)
- **Inhalt:** alle Ligaspiele der nächsten 5 Tage aus dem FootyStats-Abo; je Spiel Punkte je Spiel beider Teams, Quoten
  (1, X, 2, Über 2,5, Beide treffen) und die Kennzahlen aus dem Text: Über/Unter 1,5 bis 4,5, Tor in der 1. Halbzeit über
  0,5 und 1,5, Beide treffen, Tore, Karten und Ecken je Spiel, Ecken über 8,5 / 9,5 / 10,5, dazu das BTTS-Profil (Punkte von 11).
- **Fables Auswahl** (Wunsch des Nutzers vom 01.12.2026: „es fehlt, dass du Spiele aussuchst, die gespielt werden sollen“):
  Die Seite öffnet mit den Spielen, die Claude aussucht – drei Wettarten, die in den Prüfungen an alten Spielen etwa bei null
  lagen (alle anderen im Minus): (1) **Heimsieg** des klaren Favoriten – Punkte, xG-Differenz und Tordifferenz je Spiel jeweils
  mindestens 0,5 besser als der Gast, Spielort nicht dagegen, und die Quote sieht das Heimteam ebenfalls vorn; (2) **Beide
  treffen – Ja** ab 9 von 11 Punkten im BTTS-Profil; (3) die **spielbaren Ecken-Kandidaten** aus dem Tippbuch von System H mit
  Mindestquote. Je Spiel steht die Wettart mit einem Satz Begründung. **Kein Gewinnversprechen** – das im Chat dazusagen.
- **Teamnews zur Auswahl** (Wunsch des Nutzers vom 01.12.2026: „Was denen fehlt, kannst du einbauen – Sports Mole, ESPN und
  Länderdaten?“): Für jedes Spiel mit Heimsieg oder Beide treffen trägt `werkzeuge/auswahl_news.py` drei Quellen zusammen –
  den Teamnews-Teil der Sports-Mole-Vorschau (ohne „We say“), die Ausfall- und Sperrenlisten der Länderquellen (`teamnews2.py`;
  die Sammelseite zählt nicht als Beleg) und die Stammelf laut ESPN (mindestens 3 Startelf-Einsätze in den letzten 5
  Ligaspielen) samt Torschützen. Claude liest die Mappe und schreibt je Spiel ein Urteil nach fester Regel in
  `spielsuche/news-JJJJ-MM-TT.json`: **gestrichen** ab drei fehlenden Stammspielern des gewählten Teams (Heimsieg: Heimteam;
  Beide treffen: jedes Team) – der Tipp fällt dann aus der Auswahl, Ecken-Wetten bleiben; **Vorsicht**, wenn der beste
  Torschütze fehlt oder nur auf der Bank sitzt oder eine Rotation angekündigt ist; **in Ordnung** bei höchstens zwei fehlenden
  Stammspielern (mit Namen); **nicht geprüft**, wenn es keine lesbare Quelle gibt. Die Regel ist eine Setzung von Claude, nicht
  an alten Spielen geprüft. Mappe: `spielsuche/mappe-JJJJ-MM-TT.md`. Geprüft werden nur die Spiele der nächsten rund 30 Stunden –
  frühere Teamnews gibt es nicht; spätere Spiele stehen ohne Vermerk in der Auswahl.
- **Bedienung:** Tag wählen · Formart „Heim / Auswärts“ oder „Gesamt“ · Schnellfilter · jeder Filter einzeln ein- und
  ausschaltbar mit „von“ und „bis“ · sortieren nach jeder Kennzahl · Team oder Liga suchen · Stern heftet ein Team oben an
  (merkt sich nur das Gerät).
- **Auffrischen** (Auslöser: der Nutzer schreibt „Spielsuche“): `python3 -I werkzeuge/h_daten.py holen --cache <Ordner>` (einmal
  je Sitzung), dann `python3 -I werkzeuge/auswahl_news.py --cache <Ordner> --tage 1.3 > spielsuche/mappe-<Tag>.md`, Mappe lesen,
  Urteile schreiben, dann `python3 -I werkzeuge/spielsuche.py --cache <Ordner> --tage 5 --aus <Datei.html> --news
  spielsuche/news-<Tag>.json` und die Datei mit derselben Adresse (`url`) neu veröffentlichen. Die Seite zeigt immer den Stand des letzten Laufs.
- **Dateien:** `werkzeuge/spielsuche.py` (Zahlen), `werkzeuge/spielsuche_vorlage.html` (Seite), `werkzeuge/auswahl_news.py`
  (Teamnews-Mappe), `spielsuche/` (Mappen und Urteile).
