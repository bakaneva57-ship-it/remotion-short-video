// Проверка пауз в готовом (вырезанном) ролике по словам расшифровки.
// Запуск: node scripts/check_pauses.mjs <имя>   (например p2all; нужны public/<имя>.json и запись в src/data/cuts.ts)
import fs from "node:fs";

const name = process.argv[2];
const captions = JSON.parse(fs.readFileSync(`public/${name}.json`, "utf8"));
const cutsFile = fs.readFileSync("src/data/cuts.ts", "utf8");
const match = cutsFile.match(new RegExp(`"${name}": (\\[\\[.*?\\]\\]),`));
if (!match) throw new Error(`Нет записи "${name}" в src/data/cuts.ts`);
const cuts = JSON.parse(match[1]);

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
const words = captions.map((w) => ({ t: w.text.trim(), s: map(w.startMs / 1000), e: map((w.speechEndMs ?? w.endMs) / 1000) }));

let longest = 0;
for (let i = 1; i < words.length; i++) {
  const gap = words[i].s - words[i - 1].e;
  longest = Math.max(longest, gap);
  if (gap > 0.45) console.log(`пауза ${gap.toFixed(2)} с после «${words[i - 1].t}» (${words[i - 1].e.toFixed(1)} с)`);
}
console.log(
  `кусков ${cuts.length}; длина ${total.toFixed(1)} с; самая длинная пауза ${longest.toFixed(2)} с; ` +
    `тишина в начале ${words[0].s.toFixed(2)} с, в конце ${(total - words[words.length - 1].e).toFixed(2)} с`,
);
