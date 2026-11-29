import { createRequire } from "module";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(__dirname, "..");
const require = createRequire(path.join(repoRoot, "tests", "team", "e2e", "package.json"));
const { chromium } = require("playwright");

const htmlPath = process.argv[2];
const outPdf = process.argv[3];

const browser = await chromium.launch();
const page = await browser.newPage();
await page.goto("file:///" + htmlPath.replace(/\\/g, "/"), { waitUntil: "networkidle" });
await page.pdf({
  path: outPdf,
  format: "A4",
  margin: { top: "22mm", right: "20mm", bottom: "22mm", left: "20mm" },
  printBackground: true,
  displayHeaderFooter: true,
  headerTemplate:
    '<div style="font-family: \'Times New Roman\', Times, serif; font-size: 8.5pt; color: #555555; width: 100%; text-align: center; padding-top: 4px;">FAST-NUCES Islamabad — SE3002 Software Quality Engineering | Section SE-C</div>',
  footerTemplate:
    '<div style="font-family: \'Times New Roman\', Times, serif; font-size: 8.5pt; color: #555555; width: 100%; text-align: center; padding-bottom: 4px;">Final Quality Engineering Report | Page <span class="pageNumber"></span> of <span class="totalPages"></span></div>',
});
await browser.close();
