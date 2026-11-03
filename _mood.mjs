import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";

const OUT = process.argv[2];
const loc = await bundle({ entryPoint: "src/yt/moodboard-entry.ts" });
for (const kind of ["1", "2", "3", "4", "5", "6", "7", "8"]) {
  const props = { kind };
  const comp = await selectComposition({ serveUrl: loc, id: "Moodboard", inputProps: props });
  await renderStill({ composition: comp, serveUrl: loc, output: `${OUT}/mb_${kind}.png`, inputProps: props, timeoutInMilliseconds: 240000 });
  console.log("готово", kind);
}
console.log("DONE");
