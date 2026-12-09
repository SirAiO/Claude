// Erzeugt ausgabe/Konzeption_Kaffeego.pdf aus konzept/index.html (A4) und prüft die Seitenzahl.
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const root = path.dirname(fileURLToPath(import.meta.url));
const src = path.join(root, 'konzept', 'index.html');
const outDir = path.join(root, 'ausgabe');
const out = path.join(outDir, 'Konzeption_Kaffeego.pdf');
fs.mkdirSync(outDir, { recursive: true });

const browser = await chromium.launch();
const page = await browser.newPage();
await page.goto(pathToFileURL(src).href, { waitUntil: 'load' });
await page.pdf({ path: out, preferCSSPageSize: true, printBackground: true });
await browser.close();

let pages = NaN;
try {
  const info = execFileSync('pdfinfo', [out]).toString();
  pages = Number(/Pages:\s+(\d+)/.exec(info)?.[1]);
} catch { /* poppler fehlt: Seitenzahl nicht prüfbar */ }

console.log(`PDF: ${path.relative(root, out)}`);
if (Number.isNaN(pages)) {
  console.log('Seitenzahl nicht prüfbar (pdfinfo fehlt).');
} else {
  const text = pages - 1;
  console.log(`Seiten gesamt: ${pages} (Deckblatt + ${text} Inhaltsseite(n))`);
  if (text > 4) console.warn(`WARNUNG: ${text} Inhaltsseiten, erlaubt sind maximal 4 (ohne Bilder und Deckblatt).`);
}
