// Smoke test of ../present.html in headless Chrome: slides, notes (one sentence per line), build-in, presenter -> audience sync.
//   node test_presenter.mjs   (reuses puppeteer-core from system-one-models/presentation/tools)
import path from "path"; import { createRequire } from "module";
const here = path.dirname(new URL(import.meta.url).pathname);
const require = createRequire(path.resolve(here, "../../../system-one-models/presentation/tools") + "/");
const puppeteer = require("puppeteer-core");
const url = "file://" + path.resolve(here, "../present.html");
const browser = await puppeteer.launch({ executablePath: "/usr/bin/google-chrome", headless: "new", args: ["--no-sandbox", "--disable-gpu", "--allow-file-access-from-files"] });
const ok = (c, m) => { console.log((c ? "ok   " : "FAIL ") + m); if (!c) process.exitCode = 1; };
const pres = await browser.newPage(); await pres.setViewport({ width: 1600, height: 900 });
const errs = []; pres.on("pageerror", (e) => errs.push(e.message));
await pres.goto(url + "#1");
const aud = await browser.newPage(); await aud.setViewport({ width: 1280, height: 720 });
aud.on("pageerror", (e) => errs.push(e.message));
await aud.goto(url + "?view=audience#1");
await new Promise((r) => setTimeout(r, 500));
ok(await pres.evaluate(() => S.length) === 25, "25 slides");
ok(await pres.evaluate(() => S.every((s) => s.svg.includes("<svg") && s.notes.length > 0)), "every slide has an SVG and notes");
ok(await pres.evaluate(() => document.querySelectorAll("#notes ul.ph li").length) >= 8, "notes split one sentence per line");
ok(await aud.evaluate(() => getComputedStyle(document.getElementById("notes")).display === "none" && document.getElementById("notes").innerHTML === ""), "audience view has no notes");
ok(await pres.evaluate(() => document.querySelectorAll("#svg svg .bi").length) > 3, "build-in animation classes applied");
for (let k = 0; k < 5; k++) await pres.keyboard.press("ArrowRight");
await new Promise((r) => setTimeout(r, 600));
ok(await aud.evaluate(() => location.hash) === "#6", "presenter -> audience sync (slide 6)");
await aud.bringToFront(); await aud.keyboard.press("ArrowLeft"); await new Promise((r) => setTimeout(r, 600));
ok(await pres.evaluate(() => location.hash) === "#5", "audience -> presenter sync (slide 5)");
ok(errs.length === 0, "no page errors " + errs.join("; "));
await browser.close();
