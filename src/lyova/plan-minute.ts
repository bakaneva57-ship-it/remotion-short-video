// План кадров мультика на минуту (сцены A и C сводного сценария): по одной записи на реплику из data/lyova-minute.json.
// Правила: склейка каждые 1,5-2,5 с, одна локация на разговор, звук на каждое действие, субтитры внизу (docs/projects/kids-max/script-v1.md).
import { LinePlan, Placement, ShotSpec } from "./data";

const SIREN = "lyova/sfx/siren.wav";
const S = (name: string) => `lyova/sfx/${name}.mp3`;

// Гараж
const MAX_G: Placement = { char: "max", pose: "neutral", x: 520, floor: 900, width: 620, flip: true };
const MAMA_G: Placement = { char: "mama", pose: "stern", x: 1380, floor: 930, width: 840 };
// Улица
const MAX_S: Placement = { char: "max", pose: "sulk", x: 540, floor: 910, width: 600, flip: true };
const EVAK_S: Placement = { char: "evakuator", pose: "neutral", x: 1380, floor: 930, width: 820 };
// Макс внизу слева под большим пузырём Гремлина
const MAX_LOW: Placement = { char: "max", pose: "crying", x: 430, floor: 900, width: 480, flip: true, shake: 4 };

// Наезд камеры идёт от линии пола (cy около 1000): герои растут вверх и не заезжают на полосу субтитров (y от 930).
const cam = (z0: number, z1: number, cx = 960, _cy = 0) => ({ z0, z1, cx, cy: 1000 });
const BUBBLE_BIG = { x: 1150, y: 470, size: 740, tail: { x: 620, y: 770 } } as const;
const BUBBLE_SMALL = { x: 800, y: 400, size: 340, tail: { x: 640, y: 640 } } as const;

const alarmBubble = (pose: string): ShotSpec => ({
  w: 1,
  blurBg: true,
  alarm: true,
  chars: [MAX_LOW],
  bubble: { pose, ...BUBBLE_BIG, shake: 4 },
  cam: cam(1.0, 1.05, 960, 540),
  sfx: [{ src: SIREN, vol: 0.06, dur: 2.6 }],
});

export const MINUTE_PLAN: readonly LinePlan[] = [
  // 0 Мама: «Макс, пора наводить порядок!»
  { bg: "garage-mess", shots: [{ w: 1, chars: [MAX_G, MAMA_G], cam: cam(1.0, 1.07) }] },
  // 1 Макс: «Нууу, маааам!»
  {
    bg: "garage-mess",
    shots: [
      { w: 0.4, chars: [{ ...MAX_G, pose: "crying", shake: 5 }, MAMA_G], cam: cam(1.0, 1.1), sfx: [{ src: S("cry"), vol: 0.14, dur: 1.4 }] },
      {
        w: 0.6,
        chars: [{ ...MAX_G, pose: "crying", shake: 6 }],
        cam: cam(1.7, 1.95, 520, 700),
        sfx: [{ src: SIREN, vol: 0.05, dur: 2 }],
      },
    ],
  },
  // 2 Гремлин: «Катастрофа! Всё пропало!»
  { bg: "garage-mess", shots: [alarmBubble("panic")] },
  // 3 Гремлин объясняет, кто он
  {
    bg: "garage-mess",
    shots: [
      { w: 1, blurBg: true, chars: [{ ...MAX_LOW, pose: "sulk", shake: 0 }], bubble: { pose: "neutral", ...BUBBLE_BIG }, cam: cam(1.0, 1.06, 960, 540) },
      { w: 1, chars: [{ ...MAX_G, pose: "crying", shake: 3 }], bubble: { pose: "neutral", ...BUBBLE_SMALL }, cam: cam(1.0, 1.08, 700, 600) },
      { w: 1, chars: [{ ...MAX_G, pose: "sulk" }], bubble: { pose: "neutral", x: 1350, y: 340, size: 380, tail: { x: 1000, y: 560 }, screen: true }, cam: cam(1.5, 1.7, 600, 650) },
    ],
  },
  // 4 Рэкс: «Я выиграл гонку! Ура!»
  {
    bg: "street",
    shots: [
      {
        w: 0.5,
        chars: [MAX_S, { char: "rex", pose: "winner", x: 2350, x1: 1380, floor: 930, width: 820, drive: true }],
        cam: cam(1.0, 1.05),
        sfx: [
          { src: S("engine"), vol: 0.26, dur: 1.4 },
          { src: S("horn"), at: 1.1, vol: 0.2, dur: 0.7 },
        ],
      },
      {
        w: 0.5,
        chars: [{ char: "rex", pose: "winner", x: 1380, floor: 930, width: 820 }],
        cam: cam(1.5, 1.7, 1380, 700),
        sfx: [{ src: S("cheer"), vol: 0.2, dur: 1.6 }],
      },
    ],
  },
  // 5 Макс: «Опять я проиграл!»
  {
    bg: "street",
    shots: [{ w: 1, chars: [{ ...MAX_S, pose: "crying", x: 700, width: 700, shake: 6 }], cam: cam(1.5, 1.7, 700, 720), sfx: [{ src: S("fail"), vol: 0.22, dur: 1.6 }] }],
  },
  // 6 Гремлин: «Всё пропало!»
  { bg: "street", shots: [alarmBubble("panic")] },
  // 7 Макс: «И мороженого нет!»
  {
    bg: "street",
    shots: [{ w: 1, chars: [{ ...MAX_S, pose: "crying", x: 700, width: 700, shake: 6 }], cam: cam(1.5, 1.65, 700, 720), sfx: [{ src: S("cry"), vol: 0.14, dur: 1.3 }] }],
  },
  // 8 Гремлин: «Вызывай спасателей!»
  { bg: "street", shots: [alarmBubble("panic")] },
  // 9 Эвакуатор приезжает: «Привет, Макс! Ты знаешь, зачем машине тормоза?»
  {
    bg: "street",
    shots: [
      {
        w: 0.45,
        chars: [MAX_S, { ...EVAK_S, x: 2350, x1: 1380, drive: true }],
        cam: cam(1.0, 1.04),
        sfx: [
          { src: S("engine"), vol: 0.28, dur: 1.3 },
          { src: S("screech"), at: 0.9, vol: 0.22, dur: 0.8 },
        ],
      },
      { w: 0.55, chars: [MAX_S, EVAK_S], cam: cam(1.0, 1.12, 1100, 700) },
    ],
  },
  // 10 Макс: «Чтобы не врезаться!»
  {
    bg: "street",
    shots: [{ w: 1, chars: [{ ...MAX_S, pose: "thinking", x: 700, width: 700 }], cam: cam(1.4, 1.55, 700, 720), sfx: [{ src: S("boing"), vol: 0.2, dur: 1 }] }],
  },
  // 11 Эвакуатор: «Правильно! А когда ты расстроился, тебе тоже нужен маленький тормоз.»
  {
    bg: "street",
    shots: [
      { w: 0.5, chars: [EVAK_S], cam: cam(1.5, 1.7, 1380, 700) },
      { w: 0.5, chars: [{ ...MAX_S, pose: "thinking" }, EVAK_S], cam: cam(1.0, 1.08, 1000, 650) },
    ],
  },
  // 12 «Раз. Стоп! Не торопись кричать.»
  {
    bg: "street",
    shots: [
      {
        w: 0.5,
        chars: [MAX_S, EVAK_S],
        sign: { x: 905, floor: 840, width: 190 },
        cam: cam(1.0, 1.06),
        sfx: [{ src: S("screech"), vol: 0.22, dur: 0.8 }],
      },
      { w: 0.5, chars: [{ ...MAX_S, pose: "neutral", x: 700, width: 700 }], sign: { x: 1500, floor: 860, width: 210 }, cam: cam(1.4, 1.5, 900, 700) },
    ],
  },
  // 13 «Два. Вдохни и выдохни.»
  {
    bg: "street",
    shots: [
      { w: 0.4, chars: [EVAK_S], cam: cam(1.5, 1.65, 1380, 700) },
      {
        w: 0.6,
        chars: [{ ...MAX_S, pose: "neutral", x: 700, width: 700, breathe: true }],
        cam: cam(1.4, 1.5, 700, 720),
        sfx: [{ src: S("inhale"), at: 0.2, vol: 0.35, dur: 1.6 }],
      },
    ],
  },
  // 14 «Три. Подумай, что случилось и что можно сделать.»
  {
    bg: "street",
    shots: [
      { w: 0.5, chars: [{ ...MAX_S, pose: "thinking", x: 700, width: 700 }], cam: cam(1.4, 1.55, 700, 720), sfx: [{ src: S("ding"), at: 0.2, vol: 0.22, dur: 1 }] },
      { w: 0.5, chars: [{ ...MAX_S, pose: "thinking" }, EVAK_S], cam: cam(1.0, 1.08, 1000, 650) },
    ],
  },
  // 15 Макс: «Попробую!»
  {
    bg: "street",
    shots: [
      {
        w: 1,
        chars: [{ ...MAX_S, pose: "neutral", x: 650, width: 680 }],
        bubble: { pose: "cap", x: 1300, y: 320, size: 360, tail: { x: 1020, y: 470 }, screen: true },
        cam: cam(1.2, 1.3, 800, 650),
        sfx: [{ src: S("boing"), at: 0.2, vol: 0.2, dur: 0.9 }],
      },
    ],
  },
  // 16 Гремлин: «Эй! Моя кнопка!»
  {
    bg: "street",
    shots: [
      {
        w: 1,
        blurBg: true,
        chars: [{ ...MAX_LOW, pose: "neutral", shake: 0 }],
        bubble: { pose: "cap", ...BUBBLE_BIG, shake: 3 },
        cam: cam(1.0, 1.06, 960, 540),
        sfx: [{ src: S("boing"), at: 0.1, vol: 0.25, dur: 1 }],
      },
    ],
  },
  // 17 Макс: «Ура! Получилось!»
  {
    bg: "street",
    shots: [
      {
        w: 1,
        chars: [{ ...MAX_S, pose: "happy", x: 700, width: 700 }],
        cam: cam(1.4, 1.55, 700, 720),
        sfx: [
          { src: S("tada"), vol: 0.28, dur: 1.5 },
          { src: S("cheer"), at: 0.2, vol: 0.14, dur: 1.4 },
        ],
      },
    ],
  },
  // 18 Эвакуатор: «Молодец, Макс! Ты настоящий чемпион!»
  {
    bg: "street",
    shots: [{ w: 1, chars: [{ ...MAX_S, pose: "happy" }, EVAK_S], cam: cam(1.0, 1.08, 1000, 650), sfx: [{ src: S("cheer"), vol: 0.18, dur: 1.8 }] }],
  },
  // 19 Макс: «Теперь я умею тормозить!»
  {
    bg: "street",
    shots: [
      {
        w: 1,
        chars: [{ ...MAX_S, pose: "happy", x: 700, width: 700 }],
        bubble: { pose: "fallen", x: 1520, y: 340, size: 360, tail: { x: 1200, y: 440 }, screen: true },
        cam: cam(1.3, 1.45, 800, 700),
      },
    ],
  },
];

export const OPENING: { readonly spec: ShotSpec; readonly bg: string; readonly sec: number } = {
  bg: "garage-mess",
  sec: 1.2,
  spec: { w: 1, chars: [MAX_G, { ...MAMA_G, pose: "neutral" }], cam: cam(1.0, 1.04) },
};

export const TAIL: { readonly spec: ShotSpec; readonly bg: string; readonly sec: number } = {
  bg: "sunset",
  sec: 4,
  spec: {
    w: 1,
    chars: [
      { ...MAX_S, pose: "happy", x: 650, floor: 920, width: 640 },
      { ...EVAK_S, x: 1400, floor: 930 },
    ],
    cam: cam(1.0, 1.1, 1000, 650),
    sfx: [{ src: S("ding"), at: 0.3, vol: 0.2, dur: 1 }],
  },
};
