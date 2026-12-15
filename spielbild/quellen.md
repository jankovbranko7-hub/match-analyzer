# Quellen für den News-Topf

Die Tabelle wird von `topf.py` gelesen: Je Spiel stehen die Zeilen „Überall“ und die des Landes im Topf.
Neue Quelle = neue Zeile. Spalte „Abruf“: „direkt“ = am 06.12.2026 von hier aus abrufbar; „Suche“ = Seite
sperrt den direkten Abruf, Inhalt über die Websuche lesen; „ungeprüft“ = noch nicht getestet.

Reihenfolge der Verlässlichkeit: Verein und Liga selbst (Pressekonferenz, amtliche Sperren) → führende
Zeitung des Landes → Datenanbieter (API-Football, Sportmonks) → Vorschauseiten (Sports Mole).

| Land | Quelle | Adresse | Wofür | Abruf |
|---|---|---|---|---|
| Überall | Sports Mole | sportsmole.co.uk/football/preview/ | Vorschau, Team News, mögliche Aufstellungen (liest das Skript) | direkt |
| Überall | API-Football | v3.football.api-sports.io | Ausfälle, Aufstellung, Kader, Spielplan (liest das Skript) | direkt |
| Überall | Sportmonks | api.sportmonks.com | Ausfälle mit Art, Beginn und verpassten Spielen, voraussichtliche Aufstellung (liest das Skript; nur Ligen im Paket) | direkt |
| Überall | Vereinsseite und Pressekonferenz des Trainers | Websuche „<Verein> Pressekonferenz“ in der Landessprache | Wer fehlt, wer kehrt zurück – die Aussage aus erster Hand | Suche |
| Überall | Transfermarkt | transfermarkt.de | Verletzte und Gesperrte je Verein, Sperren nach Karten | Suche |
| Überall | UEFA | uefa.com | Europapokal: Vorschau, Sperren, mögliche Aufstellungen | ungeprüft |
| Germany | kicker | kicker.de | Voraussichtliche Aufstellungen, Verletzte, Sperren (1.–3. Liga) | Suche |
| Germany | LigaInsider | ligainsider.de | Verletzte, Rückkehrer, voraussichtliche Aufstellungen (Bundesliga) | direkt |
| Germany | Fussballtransfers | fussballtransfers.com | Aufstellungen und Ausfälle | direkt |
| England | BBC Sport | bbc.com/sport/football | Team News je Spiel, Sperren | direkt |
| England | Sky Sports | skysports.com/football | Team News, Pressekonferenzen | direkt |
| England | Premier Injuries | premierinjuries.com | Verletztenliste Premier League mit Rückkehrdatum | Suche |
| Scotland | BBC Sport Scotland | bbc.com/sport/football/scottish | Team News | direkt |
| Spain | Marca | marca.com | Aufstellungen, Verletzte, Sperren | direkt |
| Spain | AS | as.com | Aufstellungen, Verletzte, Sperren | direkt |
| Spain | Futbol Fantasy | futbolfantasy.com | Wahrscheinliche Aufstellungen, Verletzte und Gesperrte La Liga | ungeprüft |
| Italy | La Gazzetta dello Sport | gazzetta.it | Probabili formazioni, Verletzte, Sperren | direkt |
| Italy | Sky Sport Italia | sport.sky.it | Probabili formazioni | ungeprüft |
| Italy | Football Italia | football-italia.net | Team News auf Englisch | direkt |
| France | L'Équipe | lequipe.fr | Compositions probables, Verletzte, Sperren | Suche |
| France | RMC Sport | rmcsport.bfmtv.com | Team News | ungeprüft |
| France | Get French Football News | getfootballnewsfrance.com | Team News auf Englisch | direkt |
| Netherlands | Voetbal International | vi.nl | Aufstellungen, Verletzte | direkt |
| Netherlands | Voetbalprimeur | voetbalprimeur.nl | Vermoedelijke opstellingen | ungeprüft |
| Portugal | A Bola | abola.pt | Aufstellungen, Verletzte | direkt |
| Portugal | Record | record.pt | Aufstellungen, Verletzte | ungeprüft |
| Portugal | zerozero | zerozero.pt | Kader, Sperren | ungeprüft |
| Belgium | Het Laatste Nieuws | hln.be | Team News | ungeprüft |
| Belgium | Voetbalkrant | voetbalkrant.com | Aufstellungen, Verletzte | ungeprüft |
| Turkey | Fanatik | fanatik.com.tr | Aufstellungen, Verletzte, Sperren | direkt |
| Turkey | NTV Spor | ntvspor.net | Team News | ungeprüft |
| Austria | LAOLA1 | laola1.at | Team News Bundesliga | ungeprüft |
| Switzerland | Blick | blick.ch/sport | Team News Super League | ungeprüft |
| Poland | Weszło | weszlo.com | Team News Ekstraklasa | ungeprüft |
| Poland | Meczyki | meczyki.pl | Aufstellungen, Verletzte | ungeprüft |
| Greece | Gazzetta | gazzetta.gr | Team News Super League | ungeprüft |
| Greece | Sport24 | sport24.gr | Team News | ungeprüft |
| Denmark | Bold | bold.dk | Team News Superliga | ungeprüft |
| Sweden | Fotbollskanalen | fotbollskanalen.se | Team News Allsvenskan | ungeprüft |
| Norway | VG | vg.no/sport | Team News Eliteserien | ungeprüft |
| Czech Republic | iSport | isport.blesk.cz | Team News | ungeprüft |
| Croatia | Sportske novosti | sportske.jutarnji.hr | Team News HNL | ungeprüft |
| Serbia | Mozzart Sport | mozzartsport.com | Team News Superliga | ungeprüft |
| Bulgaria | Gong | gong.bg | Team News | ungeprüft |
| Romania | Gazeta Sporturilor | gsp.ro | Team News Liga I | ungeprüft |
| Republic of Ireland | The 42 | the42.ie | Team News League of Ireland | ungeprüft |
| Saudi Arabia | Kooora | kooora.com | Team News Saudi Pro League | ungeprüft |
| USA | MLS | mlssoccer.com | Amtlicher Availability Report je Spieltag | ungeprüft |
| Mexico | Mediotiempo | mediotiempo.com | Alineaciones, Verletzte | ungeprüft |
| Brazil | ge.globo | ge.globo.com | Prováveis escalações, Verletzte, Sperren | direkt |
| Brazil | UOL Esporte | uol.com.br/esporte | Team News | ungeprüft |
| Argentina | Olé | ole.com.ar | Formaciones, Verletzte | direkt |
| Argentina | TyC Sports | tycsports.com | Formaciones | ungeprüft |
| Colombia | Futbolred | futbolred.com | Team News | ungeprüft |
| Bolivia | Diez | diez.bo | Team News | ungeprüft |
