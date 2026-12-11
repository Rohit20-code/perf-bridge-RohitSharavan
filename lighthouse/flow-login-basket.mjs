import fs from 'node:fs';
import puppeteer from 'puppeteer';
import { startFlow } from 'lighthouse';

const baseUrl = process.env.ESHOP_URL || 'https://localhost:5001';
const email = process.env.ESHOP_EMAIL || 'demouser@microsoft.com';
const password = process.env.ESHOP_PASSWORD;

if (!password) {
  console.error('Missing ESHOP_PASSWORD environment variable.');
  process.exit(1);
}

const browser = await puppeteer.launch({
  headless: 'new',
  args: ['--ignore-certificate-errors', '--no-sandbox']
});

const page = await browser.newPage();
await page.setViewport({ width: 1366, height: 768 });

const flow = await startFlow(page, { name: 'eShopOnWeb Login and Basket Flow' });

// 1. Cold navigation to Home
await flow.navigate(baseUrl, { stepName: 'Home (Navigation)' });

// 2. Timespan covering login + adding an item to basket
await flow.startTimespan({ stepName: 'Login and Add to Basket (Timespan)' });
await page.goto(`${baseUrl}/Identity/Account/Login`, { waitUntil: 'domcontentloaded', timeout: 60000 });
await page.waitForSelector('#Input_Email');
await page.type('#Input_Email', email);
await page.type('#Input_Password', password);
await Promise.all([
  page.waitForNavigation({ waitUntil: 'domcontentloaded', timeout: 60000 }),
  page.click('button[type="submit"]')
]);
await page.waitForSelector('input.esh-catalog-button', { timeout: 60000 });
await Promise.all([
  page.waitForNavigation({ waitUntil: 'domcontentloaded', timeout: 60000 }),
  page.click('input.esh-catalog-button')
]);
await flow.endTimespan();

// 3. Snapshot of the Basket page
await flow.snapshot({ stepName: 'Basket (Snapshot)' });

const reportHtml = await flow.generateReport();
fs.mkdirSync('runs', { recursive: true });
fs.writeFileSync('runs/flow-login-basket.report.html', reportHtml, 'utf8');

const flowResult = await flow.createFlowResult();
fs.writeFileSync('runs/flow-login-basket.report.json', JSON.stringify(flowResult, null, 2), 'utf8');

for (const step of flowResult.steps) {
  const perf = step.lhr?.categories?.performance?.score;
  const tbt = step.lhr?.audits?.['total-blocking-time']?.numericValue;
  const inp = step.lhr?.audits?.['interaction-to-next-paint']?.numericValue;
  console.log(`${step.name} [${step.lhr?.gatherMode}]: score=${perf ?? 'n/a'}, TBT=${tbt ?? 'n/a'}ms, INP=${inp ?? 'n/a'}ms`);
}

await browser.close();
