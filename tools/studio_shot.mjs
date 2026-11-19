// Снимки страниц Студии для самопроверки: node tools/studio_shot.mjs <папка> <страница[:кнопка]>…  (пример: /media /media:Шрифты /inbox)
// Chrome без окна + протокол отладки: «--screenshot» висит на страницах с видео (pitfalls 4.11). Студия должна быть запущена.
// Размер окна: SIZE=1440x900 (экран ноутбука — проверка правила «в один экран»); по умолчанию 1360x1500.
// Ожидание загрузки страницы: WAIT=мс (по умолчанию 5000; медленные страницы — больше).
import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const [, , outDir, ...pages] = process.argv;
if (!outDir || pages.length === 0) {
  console.error("node tools/studio_shot.mjs <папка> /страница[:текст кнопки] …");
  process.exit(2);
}
const CHROME = new URL("../engine/remotion/node_modules/.remotion/chrome-headless-shell/mac-arm64/chrome-headless-shell-mac-arm64/chrome-headless-shell", import.meta.url).pathname; // без иконки в Доке (19.11)
const BASE = process.env.STUDIO ?? "http://127.0.0.1:8765";
const PORT = 9333;
const [W, H] = (process.env.SIZE ?? "1360x1500").split("x").map(Number);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
mkdirSync(outDir, { recursive: true });

const chrome = spawn(CHROME, ["--headless=new", "--disable-gpu", "--hide-scrollbars", `--remote-debugging-port=${PORT}`,
  `--user-data-dir=${join(tmpdir(), "studio-shot-chrome")}`, "about:blank"], { stdio: "ignore" });
try {
  let page = null;  // ждём, пока Chrome поднимет вкладку (до 15 с): иначе обращение к пустому списку падает
  for (let i = 0; i < 30 && !page; i++) {
    await sleep(500);
    const list = await fetch(`http://127.0.0.1:${PORT}/json/list`).then((r) => r.json(), () => []);
    page = list.find((t) => t.type === "page");
  }
  if (!page) throw new Error("Chrome не открыл вкладку за 15 с");
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((ok) => (ws.onopen = ok));
  let id = 0;
  const wait = {};
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (wait[d.id]) wait[d.id](d.result); };
  const call = (method, params = {}) => new Promise((ok) => { wait[++id] = ok; ws.send(JSON.stringify({ id, method, params })); });
  await call("Emulation.setDeviceMetricsOverride", { width: W, height: H, deviceScaleFactor: 1, mobile: false });
  for (const spec of pages) {
    const [path, button] = spec.split(":");
    await call("Page.navigate", { url: BASE + path });
    await sleep(Number(process.env.WAIT ?? 5000));
    for (const b of button ? button.split(">") : []) {  // цепочка кликов: «Мои ролики>Выбрать шрифт»
      const js = `[...document.querySelectorAll('button')].find(x => x.textContent.trim().startsWith(${JSON.stringify(b)}))?.click()`;
      await call("Runtime.evaluate", { expression: js });
      await sleep(4000);
    }
    const shot = await call("Page.captureScreenshot", { format: "png" });
    const file = join(outDir, `${(path.replaceAll("/", "-").replace(/^-/, "") || "home") + (button ? `-${button}` : "")}.png`);
    writeFileSync(file, Buffer.from(shot.data, "base64"));
    // правило 15 (rules/studio-ui.md): страница не шире окна — длинное прокручивается в своей плашке
    const w = await call("Runtime.evaluate", { expression: "[document.documentElement.scrollWidth, innerWidth]", returnByValue: true });
    const [sw, iw] = w.result.value;
    console.log(file, sw > iw ? `ШИРЕ ОКНА: ${sw} > ${iw}` : "ширина в норме");
  }
} finally {
  chrome.kill();
}
