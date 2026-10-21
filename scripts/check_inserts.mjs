// Правило монтажа: не дольше 3 секунд подряд без вставки (карточка, видео-вставка).
// Запуск: node scripts/check_inserts.mjs <имя_видео> [файл_плана=src/reel80/plan.ts] [макс_секунд=3]
import fs from "node:fs";

const name = process.argv[2];
const planFile = process.argv[3] ?? "src/reel80/plan.ts";
const maxGap = Number(process.argv[4] ?? 3);

const cuts = JSON.parse(
  fs.readFileSync("src/data/cuts.ts", "utf8").match(new RegExp(`"${name}": (\\[\\[.*?\\]\\]),`))[1],
);
const map = (sec) => {
  let offset = 0;
  for (const [from, to] of cuts) {
    if (sec < from) return offset;
    if (sec <= to) return offset + (sec - from);
    offset += to - from;
  }
  return offset;
};
const total = cuts.reduce((sum, [from, to]) => sum + to - from, 0);

// Берём блок от первого "export const ...PROPS" до "export const ...GRAY"
const src = fs.readFileSync(planFile, "utf8");
const start = src.search(/export const \w*PROPS/);
const end = src.search(/export const \w*GRAY/);
const block = src.slice(start, end === -1 ? undefined : end);
const scenes = [...block.matchAll(/fromSec:\s*([\d.]+),\s*toSec:\s*([\d.]+)/g)]
  .map((m) => [map(Number(m[1])), map(Number(m[2]))])
  .filter(([a, b]) => b - a >= 0.5)
  .sort((x, y) => x[0] - y[0]);

let cursor = 0;
const gaps = [];
for (const [a, b] of scenes) {
  if (a - cursor > maxGap) gaps.push([cursor, a]);
  cursor = Math.max(cursor, b);
}
if (total - cursor > maxGap) gaps.push([cursor, total]);

console.log(`вставок: ${scenes.length}; длина ролика ${total.toFixed(1)} с`);
if (gaps.length === 0) console.log(`ОК: нигде нет промежутка длиннее ${maxGap} с без вставки`);
for (const [a, b] of gaps) console.log(`НЕТ ВСТАВКИ ${(b - a).toFixed(1)} с: ${a.toFixed(1)} → ${b.toFixed(1)} с`);
