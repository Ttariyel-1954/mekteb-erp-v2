import assert from "node:assert/strict";
import { chromium } from "playwright-core";

const base = process.argv[2] ?? "http://127.0.0.1:5099/static/demo-app/index.html";
const browser = await chromium.launch({
  headless: true,
  executablePath: process.env.CHROME_PATH ?? "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  args: ["--no-sandbox", "--disable-gpu"],
});
const page = await browser.newPage({ viewport: { width: 1440, height: 1100 } });
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
await page.goto(base, { waitUntil: "networkidle" });

assert.equal(await page.title(), "Panel — Məktəb ERP Demo");
assert.match((await page.locator("h1").first().innerText()).replaceAll("\n", " "), /Xoş gəlmisiniz/);
assert.equal(await page.locator(".nav-item").count(), 8);
assert.equal(await page.locator(".kpi-card").count(), 4);
await page.screenshot({ path: "/tmp/demo_dashboard.png" });
console.log("✓ Panel yükləndi: 8 nav, 4 KPI, JS xətası yoxdur");
console.log("tarix:", (await page.locator(".dashboard-greeting .eyebrow").innerText()).trim());

await page.getByRole("button", { name: "Şagirdlər", exact: true }).click();
await page.locator("h1", { hasText: "Şagirdlər" }).waitFor();
assert.equal(await page.locator(".data-table tbody tr").count(), 8);
console.log("✓ Şagirdlər səhifəsi, 8 sətirlik birinci səhifə");

const search = page.locator(".toolbar-search input");
await search.fill("Ayan");
await page.waitForTimeout(150);
assert.equal(await page.locator(".data-table tbody tr").count(), 1);
assert.match(await page.locator(".data-table tbody").innerText(), /Ayan Məmmədova/);
await search.fill("");
console.log("✓ Axtarış işləyir (Ayan → 1 nəticə)");
await page.screenshot({ path: "/tmp/demo_students.png" });

await page.getByRole("button", { name: "Yeni şagird", exact: true }).click();
await page.locator("#student-form").waitFor();
await page.locator("#student-form input").nth(0).fill("Test");
await page.locator("#student-form input").nth(1).fill("Şagird");
await page.locator("#student-form input").nth(3).fill("+994 50 000 00 00");
await page.getByRole("button", { name: "Yadda saxla", exact: true }).click();
await page.waitForTimeout(200);
assert.match(await page.locator("body").innerText(), /Şagird əlavə edildi/);
assert.match(await page.locator(".data-table tbody").innerText(), /Test Şagird/);
console.log("✓ Yeni şagird modalı işlədi və siyahıda göründü");

await page.getByRole("button", { name: "Test sil", exact: true }).click();
await page.locator(".modal-card h2", { hasText: "Şagird silinsin?" }).waitFor();
await page.locator(".modal-foot .btn.danger").click();
await page.waitForTimeout(200);
assert.equal(await page.locator(".data-table tbody tr").filter({ hasText: "Test Şagird" }).count(), 0);
console.log("✓ Silmə təsdiqi işlədi, test şagirdi qalmadı");

await page.getByRole("button", { name: "Dərs cədvəli", exact: true }).click();
await page.locator("h1", { hasText: "Dərs cədvəli" }).waitFor();
assert.ok((await page.locator(".tt-lesson").count()) >= 10);
await page.locator(".tt-empty").first().click();
await page.locator(".modal-card h2", { hasText: "Yeni dərs" }).waitFor();
await page.getByRole("button", { name: "Yadda saxla", exact: true }).click();
await page.waitForTimeout(250);
assert.match(await page.locator("body").innerText(), /Dərs əlavə edildi/);
console.log("✓ Dərs cədvəlində boş xana → Yeni dərs modalı → yadda saxlama");
await page.screenshot({ path: "/tmp/demo_timetable.png" });
await page.getByRole("button", { name: "Müəllimlər", exact: true }).click();
await page.locator("h1", { hasText: "Müəllimlər" }).waitFor();
const teacherCount = await page.locator(".entity-card").count();
assert.ok(teacherCount >= 8);
await page.getByRole("button", { name: "Yeni müəllim", exact: true }).click();
await page.locator("#teacher-form").waitFor();
await page.locator("#teacher-form input").nth(0).fill("Test Müəllim");
await page.getByRole("button", { name: "Yadda saxla", exact: true }).click();
await page.waitForTimeout(180);
assert.match(await page.locator("body").innerText(), /Müəllim əlavə edildi/);
console.log("✓ Yeni müəllim modalı işlədi");
await page.getByRole("button", { name: "Siniflər", exact: true }).click();
assert.ok((await page.locator(".class-card").count()) >= 6);
await page.getByRole("button", { name: "Yeni sinif", exact: true }).click();
await page.locator("#class-form").waitFor();
await page.locator("#class-form input").nth(0).fill("9Z");
await page.getByRole("button", { name: "Yadda saxla", exact: true }).click();
await page.waitForTimeout(180);
assert.match(await page.locator("body").innerText(), /Sinif əlavə edildi/);
console.log("✓ Yeni sinif modalı işlədi");
await page.getByRole("button", { name: "Hesabatlar", exact: true }).click();
const downloadPromise = page.waitForEvent("download");
await page.getByRole("button", { name: "Şagirdləri CSV ixrac et", exact: true }).click();
const download = await downloadPromise;
assert.equal(download.suggestedFilename(), "mekteb-erp-sagirdler.csv");
console.log("✓ CSV ixracı işlədi:", download.suggestedFilename());

await page.getByRole("button", { name: "Parametrlər", exact: true }).click();
await page.locator("h1", { hasText: "Parametrlər" }).waitFor();
await page.locator(".theme-option", { hasText: "Qaranlıq" }).click();
assert.equal(await page.evaluate(() => document.documentElement.dataset.theme), "dark");
await page.waitForTimeout(150);
await page.screenshot({ path: "/tmp/demo_dark.png" });
console.log("✓ Qaranlıq tema işlədi, ekran görüntüsü alındı");
await browser.close();
if (errors.length) { console.error("PAGE ERRORS:", errors); process.exit(1); }
console.log("BÜTÜN PLAYWRIGHT YOXLAMALARI KEÇDİ");
