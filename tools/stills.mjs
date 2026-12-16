// Render check stills of the composition at given times (offline, GSAP shim injected).
// node tools/stills.mjs project/index.html out_dir 1.2 2.6 ...
import { chromium } from "/opt/npm-tools/node_modules/playwright/index.mjs";
import path from "node:path"; import fs from "node:fs";
const [file, out, ...times] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const shim = fs.readFileSync(new URL("./gsap-shim.js", import.meta.url), "utf8");
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 0.4 });
await page.route(/gsap/, r => r.fulfill({ contentType: "application/javascript", body: shim }));
await page.goto(process.env.URL || "file://" + path.resolve(file));
await page.evaluate(() => document.fonts.ready);
for (const t of times.map(Number)) {
  await page.evaluate(t => {
    document.querySelectorAll("[data-start]").forEach(el => {
      if (el.id === "root" || el.tagName === "AUDIO") return;
      const s = +el.dataset.start, d = +el.dataset.duration;
      el.style.visibility = t >= s && t < s + d ? "visible" : "hidden";
    });
    window.__timelines.main.seek(t);
    return Promise.all([...document.querySelectorAll("video.vseg")].map(v => {
      const s = +v.dataset.start, d = +v.dataset.duration;
      if (!(t >= s && t < s + d)) return null;
      return new Promise(res => { v.addEventListener("seeked", res, { once: true }); v.currentTime = +v.dataset.mediaStart + (t - s); setTimeout(res, 3000); });
    }));
  }, t);
  await page.screenshot({ path: `${out}/t${t.toFixed(2).padStart(5, "0")}.png` });
}
await browser.close();
