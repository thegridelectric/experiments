// Captures a house's visualizer price panel from a running web app, headless:
// logs in as beech, fills the window, clicks Plot, and writes the Plotly
// state (xtitle, xrange, band shapes, traces) that read_plot.py reads, plus
// a full-page screenshot. Needs playwright-core beside it and the installed
// Chrome:
//   npm install playwright-core
//   node capture_plot.mjs <base> <house alias> <start date> <start time> <end date> <end time> <out stem>
//   node capture_plot.mjs http://localhost:5173/gridworks-web-frontend d1.isone.me.versant.keene.elm1 2026-12-07 23:00 2026-12-08 23:00 evidence/check4-pod-2026-12-07T2300
import { chromium } from "playwright-core";
import fs from "node:fs";
const [,, base, house, startDate, startTime, endDate, endTime, outStem] = process.argv;
const browser = await chromium.launch({ executablePath: "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1500, height: 2200 } });
page.on("console", m => { if (m.type() === "error") console.error("console:", m.text().slice(0, 160)); });
const resp = await fetch(`${base}/api/v2/sessions`, { method: "POST", headers: { "content-type": "application/x-www-form-urlencoded" }, body: "username=beech&password=beech" });
const token = (await resp.json()).access_token;
await page.goto(`${base}/`);
await page.evaluate(t => localStorage.setItem("token", t), token);
await page.goto(`${base}/visualizer/${house}/`);
await page.waitForSelector('input[type="date"]', { timeout: 60000 });
const dates = page.locator('input[type="date"]'); const times = page.locator('input[type="time"]');
await dates.nth(0).fill(startDate); await times.nth(0).fill(startTime);
await dates.nth(1).fill(endDate); await times.nth(1).fill(endTime);
await page.getByRole("button", { name: "Plot", exact: true }).click();
await page.waitForFunction(() => document.querySelectorAll(".js-plotly-plot").length > 0, null, { timeout: 90000 });
await page.waitForTimeout(8000);
const state = await page.evaluate(() => {
  const gds = [...document.querySelectorAll(".js-plotly-plot")];
  const out = gds.map(gd => ({
    names: (gd.data || []).map(t => t.name),
    xtitle: gd.layout?.xaxis?.title?.text ?? null,
    xrange: gd.layout?.xaxis?.range ?? null,
    shapes: (gd.layout?.shapes || []).map(s => [s.x0, s.x1]),
    traces: (gd.data || []).map(t => ({ name: t.name, x: t.x, y: t.y })),
  }));
  return out;
});
const price = state.find(s => s.names.some(n => /price|forecast|real/i.test(String(n))) && s.shapes.length >= 0 && s.traces.some(t => /forecast|real/i.test(String(t.name))));
fs.writeFileSync(`${outStem}.json`, JSON.stringify(price ? { xtitle: price.xtitle, xrange: price.xrange, shapes: price.shapes, traces: price.traces } : { all: state.map(s => s.names) }, null, 1));
await page.screenshot({ path: `${outStem}-full.png`, fullPage: true });
console.log("plots:", state.map(s => s.names.join("|")).join(" ;; "));
await browser.close();
