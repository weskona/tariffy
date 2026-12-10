// Renders the Tariffy panel (Glow) in headless Chromium with mock data and writes the screenshots used by the README and the wiki.
// Usage: node tests/frontend/screenshots-glow.mjs [outDir]    (default docs/panel-preview; for the wiki pass docs/wiki/images)
// Not part of CI: it needs Playwright with a Chromium browser. Big PNGs can be shrunk with `python3 tests/frontend/shrink-png.py <dir>`.
import { createServer } from "node:http";
import { readFile, mkdir } from "node:fs/promises";
import { extname, join, normalize, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const root = resolve(fileURLToPath(new URL("../..", import.meta.url)));
const outDir = resolve(process.argv[2] || join(root, "docs", "panel-preview"));
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json" };
const server = createServer(async (req, res) => {
  const path = normalize(join(root, decodeURIComponent(new URL(req.url, "http://x").pathname)));
  if (!path.startsWith(root)) { res.writeHead(403).end(); return; }
  try { res.writeHead(200, { "content-type": TYPES[extname(path)] || "application/octet-stream" }); res.end(await readFile(path)); } catch { res.writeHead(404).end(); }
});
await new Promise((ok) => server.listen(0, "127.0.0.1", ok));
const base = `http://127.0.0.1:${server.address().port}/tests/frontend/glow-preview.html`;
await mkdir(outDir, { recursive: true });
const browser = await chromium.launch({ args: ["--lang=de-DE"], env: { ...process.env, LANG: "de_DE.UTF-8", LANGUAGE: "de_DE:de" } });  // date fields show dd.mm.yyyy
const errors = [];

const DESKTOP = { width: 1280, height: 900 };
const PHONE = { width: 390, height: 844 };
const ENGLISH = { width: 960, height: 900 };
// file name part -> tab of the panel (the old "backup" page is the settings tab now)
const TABS = [["overview", "overview"], ["costs", "costs"], ["contracts", "contracts"], ["history", "history"], ["backup", "settings"]];
const TALL = { width: 1280, height: 1500 };  // dialogs show without a scroll bar
const SHADOW = `window.__panel.querySelector("tariffy-glow").shadowRoot`;

async function open(query, viewport, scale = 1) {
  const context = await browser.newContext({ viewport, deviceScaleFactor: scale, locale: query.includes("lang=en") ? "en-GB" : "de-DE" });
  const page = await context.newPage();
  page.on("pageerror", (e) => errors.push(`${query}: ${e.message}`));
  await page.clock.setFixedTime("2026-07-12T12:00:00Z");
  await page.goto(`${base}?${query}`);
  await page.waitForFunction(() => window.__panel?.querySelector("tariffy-glow")?.shadowRoot?.querySelector(".brand"));
  return page;
}
const tab = async (page, name) => {
  await page.evaluate((t) => window.__panel.querySelector("tariffy-glow").shadowRoot.querySelector(`[data-tab="${t}"]`).click(), name);
  await page.waitForTimeout(500);
  // the panel scrolls inside the window: make it as tall as its content, so a full-page screenshot shows everything
  await page.evaluate(() => { window.__panel.style.height = `${window.__panel.scrollHeight}px`; });
  await page.waitForTimeout(100);
};
const shot = (page, file, options = {}) => page.screenshot({ path: join(outDir, file), fullPage: true, ...options });
// the part of the settings tab with the backup (from the heading "Sicherung" / "Backup" down to the end)
const backupClip = (page) => page.evaluate(() => {
  const root = window.__panel.querySelector("tariffy-glow").shadowRoot;
  const heading = [...root.querySelectorAll(".lbl")].find((el) => /^(Sicherung|Backup)$/.test(el.textContent.trim()));
  const tiles = [...root.querySelectorAll(".tile")];
  const last = tiles[tiles.length - 1].getBoundingClientRect();
  const top = heading.getBoundingClientRect().top + window.scrollY - 12;
  const wrap = root.querySelector(".tile").getBoundingClientRect();
  return { x: Math.max(0, wrap.left - 18), y: top, width: wrap.width + 36, height: last.bottom + window.scrollY - top + 18 };
});
const grow = (page) => page.evaluate(() => { window.__panel.style.height = `${window.__panel.scrollHeight}px`; });
const locate = (page, selector, text) => page.locator(selector, text ? { hasText: text } : undefined).first();
const dialog = (page) => page.locator(".dialog").first();
const button = (scope, name) => scope.getByRole("button", { name, exact: true });
const row = (page, name) => page.locator("[data-row]", { hasText: name }).first();
const expand = async (page, name) => { await row(page, name).locator(".rh").click(); await page.waitForTimeout(300); };
const element = (locator, file) => locator.screenshot({ path: join(outDir, file) });

const only = process.env.ONLY ? new Set(process.env.ONLY.split(",")) : null;  // ONLY=once,renew renders just these scenes
const wanted = (name) => !only || only.has(name);

// the five main tabs: German desktop and phone, English at 960 px; dark and light
for (const theme of only ? [] : ["dark", "light"]) {
  const suffix = theme === "light" ? "-light" : "";
  for (const [name, viewport, query, scale, prefix] of [
    ["desktop", DESKTOP, "lang=de", 1, "desktop"],
    ["mobile", PHONE, "lang=de&narrow=1", 2, "mobile"],
    ["english", ENGLISH, "lang=en", 1, "english"],
  ]) {
    for (const [file, tabName] of TABS) {
      if (prefix === "mobile" && file === "history-actions") continue;
      const page = await open(`${query}&theme=${theme}`, viewport, scale);
      await tab(page, tabName);
      if (file === "backup") await shot(page, `${prefix}-${file}${suffix}.png`, { clip: await backupClip(page) });
      else if (prefix === "mobile") await shot(page, `${prefix}-${file}${suffix}.png`, { clip: { x: 0, y: 0, width: PHONE.width, height: Math.min(1700, await page.evaluate(() => window.__panel.scrollHeight)) } });  // the first screens are enough
      else await shot(page, `${prefix}-${file}${suffix}.png`);
      await page.context().close();
    }
  }
}


// ---- dialogs and details (German, desktop, dark) ----
const scene = async (name, query, fn, viewport = TALL, scale = 1) => {
  if (!wanted(name)) return;
  const page = await open(query, viewport, scale);
  try { await fn(page); } catch (e) { errors.push(`${name}: ${e.message.split("\n")[0]}`); }
  await page.context().close();
};
const contractsTab = (page) => tab(page, "contracts");
const fill = (page, field, value) => page.locator(`.dialog [data-fname=${field}]`).fill(value);

await scene("next", "lang=de", async (page) => {
  await contractsTab(page);
  await button(row(page, "Internet"), "Folgevertrag planen").click();
  await page.waitForSelector(".dialog [data-fname=next_beginn]");
  await fill(page, "next_beginn", "2027-10-01");
  await fill(page, "next_anbieter", "Neuer Anbieter");
  await fill(page, "next_abschlag", "44,98");
  await element(dialog(page), "next-contract-dialog.png");
});

await scene("edit", "lang=de", async (page) => {
  await contractsTab(page);
  await button(row(page, "Strom Haus"), "Vertrag bearbeiten").click();
  await page.waitForSelector(".dialog [data-fname=anbieter]");
  await fill(page, "anbieter", "Neuer Versorger");
  await button(dialog(page), "Weiter").click();
  await page.waitForSelector(".dialog [data-fname=arbeitspreis]");
  await fill(page, "abschlag", "100,5");
  await element(dialog(page), "edit-contract-dialog.png");
  await button(dialog(page), "Vertrag löschen").click();
  await page.locator(".dialog .confirm-name").fill("Strom");
  await element(page.locator(".dialog .ask").first(), "delete-contract-dialog.png");
});

await scene("new", "lang=de", async (page) => {
  await contractsTab(page);
  await button(page, "+ Neuer Vertrag").click();
  await page.waitForSelector(".dialog [data-fname=name]");
  await fill(page, "name", "Gas Ferienhaus");
  await page.locator(".dialog [data-fname=sparte]").selectOption("gas");
  await fill(page, "anbieter", "Nordgas");
  await button(dialog(page), "Weiter").click();
  await page.waitForSelector(".dialog [data-fname=brennwert]");
  await fill(page, "arbeitspreis", "0,105");
  await fill(page, "abschlag", "80");
  await fill(page, "brennwert", "11,2");
  await element(dialog(page), "new-contract-dialog.png");
});

await scene("renew", "lang=de", async (page) => {
  await contractsTab(page);
  await button(row(page, "Internet"), "Vertrag verlängern").click();
  await page.waitForSelector(".dialog [data-fname=abschlag]");
  await page.locator(".dialog [data-fname=zahlweise]").selectOption("yearly");
  await fill(page, "abschlag", "432");
  await element(dialog(page), "renew-dialog.png");
});

await scene("loan", "lang=de", async (page) => {
  await contractsTab(page);
  await button(row(page, "Baufinanzierung"), "Anschlussfinanzierung").click();
  await page.waitForSelector(".dialog [data-fname=kredit_summe]");
  await fill(page, "kredit_summe", "200000");
  await fill(page, "sollzins", "4,1");
  await fill(page, "laufzeit_monate", "120");
  await element(dialog(page), "loan-renew-dialog.png");
});

await scene("once", "lang=de", async (page) => {
  await contractsTab(page);
  await expand(page, "Strom Haus");
  await button(row(page, "Strom Haus"), "+ Posten hinzufügen").click();
  await page.waitForSelector(".dialog [data-fname=betrag]");
  await fill(page, "betrag", "-12,5");
  await fill(page, "bezeichnung", "Gebühr");
  await element(dialog(page), "once-dialog.png");
});

await scene("aussen", "lang=de", async (page) => {
  await contractsTab(page);
  await expand(page, "Wasser");
  await button(row(page, "Wasser"), "+ Außenzähler hinzufügen").click();
  await page.waitForSelector(".dialog [data-fname=name]");
  await fill(page, "name", "Pool");
  await fill(page, "sensor", "sensor.pool");
  await fill(page, "preis", "1,5");
  await element(dialog(page), "aussen-dialog.png");
  await page.keyboard.press("Escape");
});

await scene("term", "lang=de", async (page) => {
  await tab(page, "history");
  await button(page, "+ Alten Vertrag hinzufügen").click();
  await page.waitForSelector(".dialog [data-fname=beginn]");
  const contract = page.locator(".dialog select").first();
  if (await contract.count()) await contract.selectOption({ label: "Strom Haus" }).catch(() => {});
  await fill(page, "beginn", "2024-01-01");
  await fill(page, "ende", "2024-12-31");
  await fill(page, "arbeitspreis", "0,30");
  await fill(page, "grundpreis", "10");
  await fill(page, "abschlag", "90");
  await fill(page, "verbrauch", "3000");
  await page.waitForTimeout(400);
  await element(dialog(page), "term-dialog.png");
});

// the cost split: by category (so far), by contract (per year), by contract for the year 2025
const costTile = (page) => locate(page, ".tile", /Kostenaufteilung|Cost split/);
await scene("charts", "lang=de", async (page) => {
  await tab(page, "costs");
  const act = async (name, id) => { await page.locator(`[data-act=${name}][data-id="${id}"]`).first().click(); await page.waitForTimeout(300); };
  await act("cper", "all");
  await page.locator("[data-act=group-sparte]").first().click();
  await page.waitForTimeout(300);
  await element(costTile(page), "cost-chart-sparte.png");
  await act("cper", "year");
  await page.locator("[data-act=group-contract]").first().click();
  await page.waitForTimeout(300);
  await element(costTile(page), "cost-chart.png");
  await page.locator('[data-act=cnav][data-id="-1"]').first().click();
  await page.waitForTimeout(300);
  await element(costTile(page), "cost-chart-year.png");
});

// acknowledgements: the question and the error when the action fails
await scene("actions", "lang=de", async (page) => {
  await contractsTab(page);
  await expand(page, "Strom Haus");
  await button(row(page, "Strom Haus"), "Warnung bestätigen").click();
  await page.waitForTimeout(300);
  await element(row(page, "Strom Haus"), "actions-confirm.png");
});
await scene("actions-error", "lang=de&fail=1", async (page) => {
  await contractsTab(page);
  await expand(page, "Strom Haus");
  await button(row(page, "Strom Haus"), "Warnung bestätigen").click();
  await button(row(page, "Strom Haus"), "Ja, bestätigen").click();
  await page.waitForSelector(".err");
  await element(row(page, "Strom Haus"), "actions-error.png");
});

// the lists, empty and error state, the wide window, the details of a water contract
for (const [width, scale] of [[1280, 1], [390, 2]]) {
  await scene(`list-${width}`, width === 390 ? "lang=de&narrow=1" : "lang=de", async (page) => {
    await contractsTab(page);
    await page.screenshot({ path: join(outDir, `list-${width}.png`), fullPage: false });
  }, { width, height: width === 390 ? 844 : 900 }, scale);
}
for (const state of ["empty", "error"]) {
  await scene(`state-${state}`, `lang=de&state=${state}`, async (page) => {
    await page.waitForTimeout(400);
    await page.screenshot({ path: join(outDir, `state-${state}.png`), fullPage: false });
  }, { width: 1280, height: 700 });
}
await scene("wide", "lang=de", async (page) => {
  await page.screenshot({ path: join(outDir, "wide-overview.png"), fullPage: false });
}, { width: 1920, height: 900 });
await scene("outdoor", "lang=de", async (page) => {
  await contractsTab(page);
  await expand(page, "Wasser");
  await element(row(page, "Wasser"), "outdoor-meters-layout.png");
}, DESKTOP);
await scene("overview-open", "lang=de&narrow=1", async (page) => {
  await page.locator("[data-go]", { hasText: "Gas Heizung" }).first().click();
  await page.waitForTimeout(500);
  await page.screenshot({ path: join(outDir, "mobile-overview-open.png"), fullPage: false });
}, PHONE, 2);

// the house costs: the tile on the overview and the details of the contract (dark and light)
for (const theme of ["dark", "light"]) {
  const suffix = theme === "light" ? "-light" : "";
  await scene(`house-${theme}`, `lang=de&theme=${theme}`, async (page) => {
    await element(page.locator("[data-go]", { hasText: "Abfallgebühren" }).first(), `house-costs-card${suffix}.png`);
    await contractsTab(page);
    await expand(page, "Abfallgebühren");
    await element(row(page, "Abfallgebühren"), `house-costs-details${suffix}.png`);
  }, DESKTOP);
}

// the history with its actions and the backup after bringing a contract back
await scene("history-actions", "lang=de", async (page) => {
  await tab(page, "history");
  await shot(page, "desktop-history-actions.png");
}, DESKTOP);
await scene("backup-actions", "lang=de", async (page) => {
  await tab(page, "settings");
  await page.locator("[data-act=bk-ask-one]").first().click();
  await button(page, "Ja, zurückholen").click();
  await page.waitForTimeout(500);
  await grow(page);
  await shot(page, "desktop-backup-actions.png", { clip: await backupClip(page) });
}, DESKTOP);

await browser.close();
server.close();
if (errors.length) { console.error(errors.join("\n")); process.exit(1); }
console.log("screenshots written to", outDir);
