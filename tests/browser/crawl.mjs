// Opens every dashboard page from disk in the installed Chrome, drives every control, and writes what it saw as JSON.
// Usage: node crawl.mjs <output dir>. Judging is done by tests/check_dashboard.py.
import { chromium } from "playwright-core";
import { writeFileSync, mkdirSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const dash = resolve(dirname(fileURLToPath(import.meta.url)), "../../dashboard"), out = resolve(process.argv[2]);
mkdirSync(out, { recursive: true });
const PAGES = ["index", "convergence", "ranges", "cfr", "market", "exploit"];
const seen = { problems: [], numbers: {}, traces: {}, states: {} };

const pick = (p, name, v) => p.evaluate(([n, v]) => { const i = document.querySelector(`input[name="${n}"][value="${v}"]`); if (!i.disabled) i.click(); }, [name, v]);
const slide = (p, id, v) => p.evaluate(([id, v]) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event("input")); }, [id, v]);
const options = (p, name) => p.$$eval(`input[name="${name}"]`, a => a.map(i => i.value));
const max = (p, id) => p.$eval("#" + id, e => Number(e.max));

async function record(p, page) {
  const got = await p.evaluate(() => ({
    nums: [...document.querySelectorAll("[data-n]")].map(e => [e.dataset.n, e.textContent]),
    unbound: document.querySelectorAll("[data-num]").length,
    plots: [...document.querySelectorAll(".plot")].map(g => ({ id: g.id, drawn: g.querySelectorAll(".scatterlayer .trace, .barlayer .trace").length,
      traces: (g.data || []).map(t => ({ meta: t.meta, x: t.x, y: t.y, err: (t.error_y?.array || t.error_x?.array), name: t.name })) })),
    grids: [...document.querySelectorAll(".grid13")].map(g => ({ id: g.id, in: g.querySelectorAll(".hand.in").length, differ: g.querySelectorAll(".differ").length, n: g.children.length })),
    controls: Object.fromEntries([...document.querySelectorAll("input:checked, input[type=range]")].map(i => [i.name || i.id, i.value])),
  }));
  if (got.unbound) seen.problems.push(`${page}: ${got.unbound} numbers never filled in`);
  for (const [k, t] of got.nums) (seen.numbers[page] ??= {})[k + "\u0000" + t] = [k, t];
  for (const pl of got.plots) {
    if (!pl.drawn) seen.problems.push(`${page}: chart #${pl.id} is blank`);
    for (const t of pl.traces) (seen.traces[page] ??= {})[JSON.stringify([pl.id, t])] = { plot: pl.id, ...t };
  }
  (seen.states[page] ??= []).push({ grids: got.grids, controls: got.controls });
}

const drive = {
  async index(p, rec) { for (let s = 1; s <= 20; s++) { await slide(p, "hs", s); await rec(); } },
  async convergence(p, rec) { for (const g of await options(p, "game")) { await pick(p, "game", g); for (const c of await options(p, "cost")) { await pick(p, "cost", c); await rec(); } } },
  async ranges(p, rec) {
    for (const a of await options(p, "act")) { await pick(p, "act", a); for (let s = 1; s <= 20; s++) { await slide(p, "s", s); await rec(); } }
    for (let i = 0; i < 169; i += 12) { await p.evaluate(i => document.querySelector(`#grid [data-i="${i}"]`).click(), i); await rec(); }
    await pick(p, "view", "edge"); await rec();
    for (const v of await options(p, "vs")) { await pick(p, "vs", v); await rec(); }
  },
  async cfr(p, rec) {
    const n = await max(p, "t");
    for (let t = 0; t <= n; t += 3) { await slide(p, "t", t); await rec(); }
    for (const k of await p.$$eval(".spot-row", b => b.map(x => x.dataset.k))) for (const t of [0, 5, n]) {
      await p.evaluate(k => document.querySelector(`.spot-row[data-k="${k}"]`).click(), k); await slide(p, "t", t); await rec();
    }
    await p.click("#reset"); await p.click("#next");
    if (await p.$eval("#t", e => e.value) !== "1") seen.problems.push("cfr: Next did not advance");
    await p.click("#play"); await p.waitForTimeout(1200);
    if (Number(await p.$eval("#t", e => e.value)) < 3) seen.problems.push("cfr: Play did not advance");
    await p.click("#play"); await rec();
  },
  async market(p, rec) {
    const n = await max(p, "rd");
    for (const w of await options(p, "who")) { await pick(p, "who", w); for (let i = 0; i <= n; i += 5) { await slide(p, "rd", i); await rec(); } await slide(p, "rd", n); await rec(); }
    await p.click("#prev"); if (Number(await p.$eval("#rd", e => e.value)) !== n - 1) seen.problems.push("market: Previous did not step back");
  },
  async exploit(p, rec) { for (const o of await options(p, "opp")) { await pick(p, "opp", o); await rec(); } },
};

const browser = await chromium.launch({ channel: "chrome", headless: true });
await Promise.all(PAGES.flatMap(page => [[1360, 900, "desktop"], [390, 844, "phone"]].map(async ([width, height, label]) => {
  const ctx = await browser.newContext({ viewport: { width, height }, offline: true }), p = await ctx.newPage();
  p.on("pageerror", e => seen.problems.push(`${page} (${label}): ${e.message}`));
  p.on("console", m => m.type() === "error" && seen.problems.push(`${page} (${label}): console ${m.text()}`));
  p.on("requestfailed", r => seen.problems.push(`${page} (${label}): failed to load ${r.url()}`));
  p.on("request", r => /^https?:/.test(r.url()) && seen.problems.push(`${page}: needs the network: ${r.url()}`));
  await p.goto(pathToFileURL(resolve(dash, page + ".html")).href);
  await p.waitForTimeout(600);
  const wide = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  if (wide > 0) seen.problems.push(`${page} (${label}): page scrolls sideways by ${wide}px`);
  if (!await p.evaluate(() => document.fonts.check("16px Archivo"))) seen.problems.push(`${page}: font missing`);
  await p.screenshot({ path: resolve(out, `${page}-${label}.png`), fullPage: true });
  if (label === "desktop") { await record(p, page); await drive[page](p, () => record(p, page)); }
  await ctx.close();
})));
await browser.close();
for (const k of ["numbers", "traces"]) for (const p of Object.keys(seen[k])) seen[k][p] = Object.values(seen[k][p]);
writeFileSync(resolve(out, "seen.json"), JSON.stringify(seen));
