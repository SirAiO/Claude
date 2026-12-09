// Erzeugt ausgabe/Konzeption_Kaffeego.pdf:
//   Deckblatt (ohne Seitenzahl) + Inhalt/Quellen (Zählung ab 1, Kopfzeile als Overlay auf jeder Inhaltsseite).
// Voraussetzung: `npm install` (pdf-lib, playwright) und ein Chromium (Playwright).
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const { PDFDocument } = require('pdf-lib');

const root = path.dirname(fileURLToPath(import.meta.url));
const outDir = path.join(root, 'ausgabe');
const out = path.join(outDir, 'Konzeption_Kaffeego.pdf');
fs.mkdirSync(outDir, { recursive: true });

const browser = await chromium.launch();
async function render(name, opts = {}, query = '') {
  const page = await browser.newPage();
  await page.goto(pathToFileURL(path.join(root, 'konzept', `${name}.html`)).href + query, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  const buf = await page.pdf({ preferCSSPageSize: true, printBackground: true, ...opts });
  await page.close();
  return buf;
}
const [coverBytes, bodyBytes, headBytes, textOnlyBytes] = [await render('deckblatt'), await render('inhalt'), await render('kopfzeile'), await render('inhalt', {}, '?ohne-quellen')];
await browser.close();

const doc = await PDFDocument.create();
const cover = await PDFDocument.load(coverBytes);
const body = await PDFDocument.load(bodyBytes);
const [head] = await doc.embedPdf(headBytes);

for (const p of await doc.copyPages(cover, cover.getPageIndices())) doc.addPage(p);
const nBody = body.getPageCount();
for (const p of await doc.copyPages(body, body.getPageIndices())) {
  doc.addPage(p);
  p.drawPage(head); // Kopfzeile über die Inhaltsseite legen
}
doc.setTitle('Kaffeego – Konzeption Werbekampagne');
fs.writeFileSync(out, await doc.save());

// Die Quellenseite(n) ("A4 - x") stehen am Ende; ihre Anzahl ist offen und zählt nicht zu den 4 Inhaltsseiten.
const nText = (await PDFDocument.load(textOnlyBytes)).getPageCount();
const nSources = nBody - nText;
console.log(`PDF: ${path.relative(root, out)}`);
console.log(`Seiten gesamt: ${doc.getPageCount()} = Deckblatt + ${nText} Inhaltsseite(n) + ${nSources} Quellenseite(n)`);
if (nText > 4) console.warn(`WARNUNG: ${nText} Inhaltsseiten, erlaubt sind maximal 4 (ohne Bilder und Deckblatt).`);
