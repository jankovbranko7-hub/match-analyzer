// Macht aus einer HTML-Vorlage (htft.py --html DATEI) ein PDF. htft.py ruft das selbst auf.
//   node forebet/html_zu_pdf.js VORLAGE.html ZIEL.pdf
// Braucht Playwright mit Chromium. Nicht Teil des Systems „Spielbild“.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [vorlage, ziel] = process.argv.slice(2);
  if (!vorlage || !ziel) { console.error('Aufruf: node html_zu_pdf.js VORLAGE.html ZIEL.pdf'); process.exit(1); }
  const browser = await chromium.launch();
  const seite = await browser.newPage();
  await seite.goto('file://' + path.resolve(vorlage));
  await seite.pdf({ path: ziel, format: 'A4', printBackground: true, preferCSSPageSize: true });
  await browser.close();
})();
