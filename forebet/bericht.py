#!/usr/bin/env python3
"""Bausteine für einen Bericht: Abschnitt, Text, Merksatz, Tabelle – als Markdown oder HTML.

Eine Analyse (z. B. analyse_1x2.py) füllt einen Bericht mit Inhalt; wie er aussieht, steht
nur hier. Markdown ist die Fassung fürs Repo, HTML die Vorlage fürs PDF
(html_zu_pdf.js macht daraus das PDF).

Nicht Teil des Systems „Spielbild“ – siehe forebet/README.md.
"""
import html, re

KLEIN = 30   # Gruppen mit weniger Spielen werden mit * markiert
LANG = 12    # Tabellen ab so vielen Zeilen dürfen im PDF über die Seite laufen


class Q:
    """Zelle „Treffer von 100“ einer Gruppe mit n Spielen. Im PDF farbig, kleine Gruppen mit *."""

    def __init__(self, q, n=None, farbe=True):
        self.q, self.n, self.farbe = q, n, farbe

    def text(self):
        if self.q is None:
            return '–'
        return '%d%s' % (self.q, '*' if self.n is not None and self.n < KLEIN else '')

    def klasse(self):
        if self.q is None or not self.farbe:
            return ''
        return 'a' if self.q >= 85 else 'b' if self.q >= 70 else 'c' if self.q >= 60 else 'd'


def _zelle(z):
    return z.text() if isinstance(z, Q) else str(z)


def _fett(t, auf, zu):
    return re.sub(r'\*\*(.+?)\*\*', lambda m: auf + m.group(1) + zu, t)


class Bericht:
    def __init__(self, titel, unter):
        self.titel, self.unter, self.teile = titel, unter, []

    # ---- Inhalt
    def abschnitt(self, titel, frage=None):
        self.teile.append(('abschnitt', titel, frage))

    def text(self, t):
        self.teile.append(('text', t))

    def merke(self, t):
        self.teile.append(('merke', t))

    def tabelle(self, kopf, zeilen, fuss=None):
        self.teile.append(('tabelle', kopf, zeilen, fuss))

    def _hat_kleine(self):
        return any(isinstance(z, Q) and z.text().endswith('*')
                   for t in self.teile if t[0] == 'tabelle' for zeile in t[2] for z in zeile)

    FUSSNOTE = '* weniger als %d Spiele – nur ein Hinweis, keine Regel.' % KLEIN

    # ---- Markdown
    def markdown(self):
        out = ['# ' + self.titel, '', self.unter, '']
        for t in self.teile:
            if t[0] == 'abschnitt':
                out += ['## ' + t[1], '']
                if t[2]:
                    out += ['*' + t[2] + '*', '']
            elif t[0] == 'text':
                out += [t[1], '']
            elif t[0] == 'merke':
                out += ['> ' + t[1], '']
            else:
                _, kopf, zeilen, fuss = t
                out.append('| ' + ' | '.join(kopf) + ' |')
                out.append('|' + '---|' * len(kopf))
                out += ['| ' + ' | '.join(_zelle(z).replace('*', '\\*') for z in zeile) + ' |' for zeile in zeilen]
                out.append('')
                if fuss:
                    out += [fuss, '']
        if self._hat_kleine():
            out += [self.FUSSNOTE.replace('*', '\\*'), '']
        return '\n'.join(out)

    # ---- HTML (Vorlage fürs PDF)
    def html(self):
        e = lambda t: _fett(html.escape(t), '<b>', '</b>').replace(' %', '\u00a0%')
        out = ['<!doctype html><html lang="de"><head><meta charset="utf-8"><title>%s</title><style>%s</style></head><body>'
               % (html.escape(self.titel), CSS),
               '<h1>%s</h1><p class="unter">%s</p>' % (e(self.titel), e(self.unter))]
        offen = False
        for t in self.teile:
            if t[0] == 'abschnitt':
                if offen:
                    out.append('</section>')
                out.append('<section><h2>%s</h2>' % e(t[1]))
                if t[2]:
                    out.append('<p class="frage">%s</p>' % e(t[2]))
                offen = True
            elif t[0] == 'text':
                out.append('<p>%s</p>' % e(t[1]))
            elif t[0] == 'merke':
                out.append('<p class="merke">%s</p>' % e(t[1]))
            else:
                _, kopf, zeilen, fuss = t
                # lange Tabellen dürfen über die Seite laufen (der Kopf wiederholt sich), kurze bleiben zusammen
                out.append('<table%s><thead><tr>' % (' class="lang"' if len(zeilen) >= LANG else '')
                           + ''.join('<th>%s</th>' % e(k) for k in kopf) + '</tr></thead><tbody>')
                for zeile in zeilen:
                    out.append('<tr>' + ''.join(
                        '<td class="q %s">%s</td>' % (z.klasse(), z.text()) if isinstance(z, Q) else '<td>%s</td>' % e(str(z))
                        for z in zeile) + '</tr>')
                out.append('</tbody></table>')
                if fuss:
                    out.append('<p class="fuss">%s</p>' % e(fuss))
        if offen:
            out.append('</section>')
        out.append('<p class="legende"><span class="q a">ab 85</span> <span class="q b">70–84</span> '
                   '<span class="q c">60–69</span> <span class="q d">unter 60</span> von 100'
                   + (' &nbsp;·&nbsp; ' + html.escape(self.FUSSNOTE) if self._hat_kleine() else '') + '</p>')
        out.append('</body></html>')
        return '\n'.join(out)


CSS = '''
@page { size: A4; margin: 11mm 12mm 11mm 12mm; }
* { box-sizing: border-box; }
body { font: 9.6pt/1.38 -apple-system, "Helvetica Neue", Arial, sans-serif; color: #1c2430; margin: 0; }
h1 { font-size: 19pt; margin: 0 0 2pt; letter-spacing: -.2pt; }
.unter { color: #5a6676; margin: 0 0 10pt; font-size: 9.6pt; }
section { margin: 0 0 8pt; padding-top: 5pt; border-top: 1.6pt solid #1c2430; }
h2, .frage { break-after: avoid; }
table, .merke { break-inside: avoid; }
table.lang { break-inside: auto; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
h2 { font-size: 12.6pt; margin: 0 0 2pt; }
.frage { color: #5a6676; font-style: italic; margin: 0 0 5pt; }
p { margin: 0 0 4pt; }
.merke { background: #eef3fb; border-left: 3.2pt solid #2f6fd0; padding: 5pt 8pt; margin: 6pt 0; font-weight: 600; }
table { border-collapse: collapse; width: 100%; margin: 4pt 0 4pt; font-size: 8.9pt; }
th { text-align: left; font-weight: 600; background: #1c2430; color: #fff; padding: 2.6pt 6pt; vertical-align: bottom; }
td { padding: 2.1pt 6pt; border-bottom: .6pt solid #d9dee6; vertical-align: top; }
tbody tr:nth-child(even) td { background: #f7f8fa; }
td:first-child { white-space: nowrap; }
td.q { font-weight: 700; text-align: center; white-space: nowrap; }
.q.a { background: #1e8e4e !important; color: #fff; }
.q.b { background: #bfe6c9 !important; }
.q.c { background: #fbe9a6 !important; }
.q.d { background: #f7cfb4 !important; }
.fuss { color: #5a6676; font-size: 9pt; margin-top: 0; }
.legende { color: #5a6676; font-size: 8.6pt; border-top: .6pt solid #d9dee6; padding-top: 5pt; }
.legende .q { padding: 1pt 5pt; border-radius: 2pt; font-weight: 700; color: #1c2430; }
.legende .q.a { color: #fff; }
'''
