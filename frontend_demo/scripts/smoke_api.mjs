import assert from "node:assert/strict";
import { chromium } from "playwright-core";

const base = process.argv[2] ?? "http://127.0.0.1:5099";
const browser = await chromium.launch({
  headless: true,
  executablePath: process.env.CHROME_PATH ?? "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  args: ["--no-sandbox", "--disable-gpu"],
});
const page = await browser.newPage({ viewport: { width: 1440, height: 1100 } });
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));

await page.goto(`${base}/static/demo-app/index.html#api`, { waitUntil: "networkidle" });
await page.locator(".live-locked h2", { hasText: "Canlı API giriş tələb edir" }).waitFor();
console.log("✓ Sessiyasız #api: 401 giriş qapısı göstərildi");

await page.getByRole("link", { name: /Giriş səhifəsinə keç/ }).click();
await page.waitForURL(/\/login\?next=/);
await page.locator("#username").fill("admin");
await page.locator("#password").fill("DemoPass123!");
await page.getByRole("button", { name: "Daxil ol", exact: true }).click();
await page.waitForURL(/\/static\/demo-app\/index\.html#api/);
await page.locator(".live-stat-card").first().waitFor();
assert.equal(await page.locator(".live-stat-card").count(), 5);
const statText = (await page.locator(".live-stat-grid").innerText()).replaceAll(/\s/g, " ");
assert.match(statText, /1[.,]000/);
assert.match(statText, /64/);
assert.match(statText, /40/);
assert.match(statText, /1[.,]131/);
console.log("✓ Login → next parametri ilə #api-yə qayıtdı; 5 canlı stat göstərildi");

await page.locator(".live-search-form input").fill("Məmməd");
const respPromise = page.waitForResponse((r) => r.url().includes("/api/v1/students?") && r.status() === 200);
await page.getByRole("button", { name: "Axtar", exact: true }).click();
await respPromise;
await page.locator(".live-result-count", { hasText: "50" }).waitFor();
assert.equal(await page.locator(".live-result-count").innerText(), "50 nəticə");
assert.ok((await page.locator(".live-table tbody tr").count()) >= 1);
await page.screenshot({ path: "/tmp/demo_api.png" });
console.log("✓ Canlı axtarış: q=Məmməd → 50 nəticə (PostgreSQL)");

const nextDisabled = await page.getByRole("button", { name: "Sonrakı", exact: true }).isEnabled();
assert.equal(nextDisabled, true);
console.log("✓ Səhifələmə düyməsi aktivdir");

await browser.close();
if (errors.length) { console.error("PAGE ERRORS:", errors); process.exit(1); }
console.log("CANLI API SMOKE TESTİ KEÇDİ");
