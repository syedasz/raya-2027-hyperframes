// Frame-accurate capture of the composition (offline stand-in for `hyperframes render`).
// node tools/render_frames.mjs <url> <outdir> <fps> <firstFrame> <lastFrameExclusive>
import { chromium } from "/opt/npm-tools/node_modules/playwright/index.mjs";
import fs from "node:fs";
const [url, out, fpsS, a, b] = process.argv.slice(2);
const fps = +fpsS; fs.mkdirSync(out, { recursive: true });
const shim = fs.readFileSync(new URL("./gsap-shim.js", import.meta.url), "utf8");
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
await page.route(/gsap/, r => r.fulfill({ contentType: "application/javascript", body: shim }));
await page.goto(url);
await page.evaluate(async () => {
  await document.fonts.ready;
  await Promise.all([...document.querySelectorAll("video.vseg")].map(v => v.readyState >= 2 ? 0 :
    new Promise(r => { v.addEventListener("loadeddata", r, { once: true }); setTimeout(r, 8000); })));
});
for (let f = +a; f < +b; f++) {
  const t = f / fps;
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
      const want = +v.dataset.mediaStart + (t - s);
      if (Math.abs(v.currentTime - want) < 0.001) return null;
      return new Promise(res => { v.addEventListener("seeked", () => requestAnimationFrame(() => res()), { once: true }); v.currentTime = want; setTimeout(res, 4000); });
    }));
  }, t);
  await page.screenshot({ path: `${out}/f${String(f).padStart(5, "0")}.jpg`, type: "jpeg", quality: 92 });
}
await browser.close();
