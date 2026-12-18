// Browser smoke test for the web export.
//   node tests/browser_test.js build/web [screenshot.png]
// Serves the folder, loads the game in headless Chromium, waits for the
// engine to start and the title screen to render, then checks for script
// errors and that the canvas is not blank. Clicks through to a level.
const http = require("http");
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const root = path.resolve(process.argv[2] || "build/web");
const shot = process.argv[3] || "";
const types = { ".html": "text/html", ".js": "application/javascript", ".wasm": "application/wasm",
  ".pck": "application/octet-stream", ".png": "image/png", ".svg": "image/svg+xml" };

const server = http.createServer((req, res) => {
  const p = path.join(root, decodeURIComponent(req.url.split("?")[0]).replace(/\/$/, "/index.html"));
  if (!p.startsWith(root) || !fs.existsSync(p)) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { "Content-Type": types[path.extname(p)] || "application/octet-stream" });
  fs.createReadStream(p).pipe(res);
});

(async () => {
  await new Promise((r) => server.listen(0, r));
  const url = `http://127.0.0.1:${server.address().port}/index.html`;
  const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  const errors = [];
  const logs = [];
  page.on("console", (m) => {
    logs.push(m.text());
    if (/SCRIPT ERROR|Parse Error|Failed to load|USER ERROR/.test(m.text())) errors.push(m.text());
  });
  page.on("pageerror", (e) => errors.push(String(e)));
  await page.goto(url);
  // The engine prints its banner when it starts; the title screen follows.
  await page.waitForFunction(() => document.querySelector("#status") === null ||
    getComputedStyle(document.querySelector("#status")).visibility === "hidden" ||
    getComputedStyle(document.querySelector("#status")).display === "none", null, { timeout: 120000 });
  await page.waitForTimeout(6000);
  const canvas = await page.$("canvas");
  if (!canvas) errors.push("no canvas");
  const png = await page.screenshot();
  // crude non-blank check: the PNG of a blank canvas compresses to almost nothing
  if (png.length < 20000) errors.push(`screenshot looks blank (${png.length} bytes)`);
  if (shot) fs.writeFileSync(shot, png);
  // Start the game from the title screen (Enter = primary button).
  await page.mouse.click(640, 360);
  await page.keyboard.press("Enter");
  await page.waitForTimeout(3000);
  if (shot) await page.screenshot({ path: shot.replace(/\.png$/, "_2.png") });
  const started = logs.some((l) => /Godot Engine v4/.test(l));
  if (!started) errors.push("engine banner never printed");
  await browser.close();
  server.close();
  if (errors.length) {
    console.error("BROWSER TEST FAILED:\n" + errors.join("\n"));
    console.error("--- console ---\n" + logs.slice(-40).join("\n"));
    process.exit(1);
  }
  console.log("browser test passed (" + logs.length + " console lines)");
})().catch((e) => { console.error(e); server.close(); process.exit(1); });
