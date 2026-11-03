import { bundle } from "@remotion/bundler";
import { renderMedia, selectComposition } from "@remotion/renderer";
import fs from "node:fs";
const root = "/Users/darabakaneva/remotion-short-video";
const cards = JSON.parse(fs.readFileSync("/Users/darabakaneva/Desktop/Сайты/.build/mont/cards.json", "utf8"));
const outDir = "/Users/darabakaneva/Desktop/Сайты/.build/mont/cards/";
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
