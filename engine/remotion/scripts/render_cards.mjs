// Рендер карточек ролика про автомонтаж (композиция TalkCard, ProRes 4444 с альфой) по списку cards.json.
// Запуск из engine/remotion: node scripts/render_cards.mjs [фильтр_id]; данные и результат: projects/avtomontazh-reel/cards/.
import { bundle } from "@remotion/bundler";
import { renderMedia, selectComposition } from "@remotion/renderer";
import fs from "node:fs";
// Карточки ролика про автомонтаж: данные в projects/avtomontazh-reel/cards/ (раньше Desktop/Сайты/.build/mont).
const root = new URL("..", import.meta.url).pathname;
const cardsDir = new URL("../../../projects/avtomontazh-reel/cards/", import.meta.url).pathname;
const cards = JSON.parse(fs.readFileSync(cardsDir + "cards.json", "utf8"));
const outDir = cardsDir + "out/";
fs.mkdirSync(outDir, { recursive: true });
const only = process.argv[2];
const bundled = await bundle({ entryPoint: root + "/src/talk/index.ts", rootDir: root, publicDir: root + "/public" });
for (const [i, c] of cards.entries()) {
  const out = `${outDir}card${String(i).padStart(2, "0")}.mov`;
  if (only && !String(c.id).includes(only)) continue;
  if (fs.existsSync(out)) continue;
  const props = { ...c.props };
  const comp = await selectComposition({ serveUrl: bundled, id: "TalkCard", inputProps: props });
  await renderMedia({ composition: comp, serveUrl: bundled, codec: "prores", proResProfile: "4444", pixelFormat: "yuva444p10le", imageFormat: "png", outputLocation: out, inputProps: props, concurrency: 2 });
  console.log("card", i, c.id, flush());
}
function flush() { return "ok"; }
console.log("CARDS DONE");
