// Сцена «Гараж» (сценарий v2, сцены 1-3 до появления Гремлина). Сверка с референсом «Три кота» (docs/projects/kids-max/three-cats-analysis.md):
// средний план 4-6 с; установочный план с медленным наездом (1,0 -> 1,3 за ~5 с, как городок и ночной дом); отъезд-«раскрытие»,
// когда входит новый герой (как родители над спящими котятами); панорама за героем; предметы крупно (башня, трасса, игрушки);
// диалог на статичных двойных и крупных планах; жёсткие склейки; звук на каждое действие.
import { LinePlan, Placement, ShotSpec } from "./data";

const SFX = (name: string) => `lyova/sfx/${name}.mp3`;
// Наезд идёт от линии пола (cy 1000): герои растут вверх и не заезжают под субтитры.
const cam = (z0: number, z1: number, cx = 960, extra: { tx0?: number; tx1?: number } = {}) => ({ z0, z1, cx, cy: 1000, ...extra });

// Макс слева смотрит вправо (flip), мама справа смотрит влево.
const MAX_L: Placement = { char: "max", pose: "neutral", x: 620, floor: 930, width: 700, flip: true };
const MAMA_R: Placement = { char: "mama", pose: "neutral", x: 1400, floor: 950, width: 860 };

const two = (max: string, mama = "neutral"): readonly Placement[] => [{ ...MAX_L, pose: max }, { ...MAMA_R, pose: mama }];

export const GARAGE_PLAN: readonly LinePlan[] = [
  // 0 Рассказчик: «Это Макс! Маленькая, быстрая… сломанная башня из кубиков, может испортить ему целый день!» (26 с)
  {
    bg: "garage-door",
    shots: [
      { w: 0.2, chars: [{ char: "max", pose: "happy", x: 960, floor: 930, width: 760 }], cam: cam(1.0, 1.25) }, // установочный: наезд
      { w: 0.12, chars: [{ char: "max", pose: "neutral", x: 960, floor: 930, width: 760 }], cam: cam(1.6, 1.6) }, // крупно, моргает
      { w: 0.2, bg: "toy-track", chars: [], cam: cam(1.25, 1.25, 960, { tx0: 160, tx1: -160 }), sfx: [{ src: SFX("toycar"), vol: 0.18, dur: 1.6 }] }, // предмет: трасса
      { w: 0.16, chars: [{ char: "max", pose: "thinking", x: 700, floor: 930, width: 760, flip: true }], cam: cam(1.35, 1.35, 700) }, // мечтает
      { w: 0.14, bg: "tower", chars: [], cam: cam(1.05, 1.05) }, // башня стоит
      { w: 0.18, bg: "tower-fallen", chars: [], cam: cam(1.05, 1.05), sfx: [{ src: SFX("crash"), vol: 0.3, dur: 1.6 }] }, // башня рухнула
    ],
  },
  // 1 Макс: «Ура-а-а! Смотрите, какая у меня трасса… Поехали-и-и!» (10 с)
  {
    bg: "garage-mess",
    shots: [
      { w: 0.4, chars: [{ char: "max", pose: "happy", x: 800, floor: 930, width: 780 }], cam: cam(1.25, 1.25, 800) },
      { w: 0.3, bg: "toy-track", chars: [], cam: cam(1.2, 1.2, 960, { tx0: -120, tx1: 140 }), sfx: [{ src: SFX("countdown"), vol: 0.22, dur: 2.2 }] },
      {
        w: 0.3,
        bg: "garage-door",
        chars: [{ char: "max", pose: "side", x: -350, x1: 2350, floor: 930, width: 700, drive: true }],
        cam: cam(1.0, 1.0),
        sfx: [{ src: SFX("engine"), vol: 0.24, dur: 2.4 }],
      },
    ],
  },
  // 2 Рассказчик: «Сегодня Макс снова увлечён… Но тут появляется мама.» (17 с)
  {
    bg: "garage-mess",
    shots: [
      { w: 0.28, chars: [{ ...MAX_L, x: 560 }], cam: cam(1.05, 1.05) }, // игрушки разбросаны
      { w: 0.22, bg: "toy-track", chars: [], cam: cam(1.3, 1.3, 960, { tx0: -200, tx1: 200 }) }, // машинки посреди дороги
      { w: 0.22, chars: [{ char: "max", pose: "thinking", x: 700, floor: 930, width: 760, flip: true }], cam: cam(1.45, 1.45, 700) },
      {
        w: 0.28,
        bg: "garage-door",
        chars: [{ ...MAX_L, x: 560 }, { ...MAMA_R, x: 2500, x1: 1450, drive: true }],
        cam: cam(1.25, 1.0, 960), // отъезд: раскрывает вошедшую маму
        sfx: [{ src: SFX("engine"), vol: 0.22, dur: 2 }],
      },
    ],
  },
  // 3 Мама: «Максик, солнышко… пройти по гаражу.» (10 с)
  {
    bg: "garage-door",
    shots: [
      { w: 0.55, chars: two("neutral"), cam: cam(1.15, 1.15, 1000) },
      { w: 0.45, chars: [{ ...MAMA_R, x: 1300 }], cam: cam(1.65, 1.65, 1300) },
    ],
  },
  // 4 Макс: «Что?! Но я ещё не закончил!..» (6,7 с)
  {
    bg: "garage-door",
    shots: [
      { w: 0.35, chars: [{ char: "max", pose: "surprised", x: 700, floor: 930, width: 760, flip: true }], cam: cam(1.5, 1.5, 700), sfx: [{ src: SFX("boing"), vol: 0.2, dur: 0.8 }] },
      { w: 0.65, chars: two("sulk"), cam: cam(1.12, 1.12, 900) },
    ],
  },
  // 5 Мама: «Я понимаю, малыш… Давай соберём их вместе?» (9,7 с)
  {
    bg: "garage-mess",
    shots: [
      { w: 0.5, chars: [{ ...MAMA_R, x: 1300 }], cam: cam(1.6, 1.6, 1300) },
      { w: 0.5, chars: two("sulk"), cam: cam(1.15, 1.0, 960) },
    ],
  },
  // 6 Рассказчик: «Мама не ругает Макса… ничего хорошего уже не будет.» (15 с)
  {
    bg: "garage-door",
    shots: [
      { w: 0.3, chars: [{ ...MAMA_R, x: 1300 }], cam: cam(1.7, 1.7, 1300) },
      { w: 0.3, bg: "garage-mess", chars: two("sulk"), cam: cam(1.0, 1.0) },
      { w: 0.4, chars: [{ char: "max", pose: "thinking", x: 700, floor: 930, width: 760, flip: true }], cam: cam(1.55, 1.55, 700) },
    ],
  },
  // 7 Макс: «Ну вот! Всё испорчено!..» (6,7 с)
  {
    bg: "garage-door",
    shots: [
      { w: 0.5, chars: [{ char: "max", pose: "sulk", x: 700, floor: 930, width: 760, flip: true }], cam: cam(1.55, 1.55, 700) },
      { w: 0.5, bg: "garage-mess", chars: [{ ...MAX_L, pose: "crying", shake: 4 }, MAMA_R], cam: cam(1.25, 1.0, 800) },
    ],
  },
  // 8 Рассказчик: «Макс опускает фары… В голове у Макса живёт один очень необычный персонаж.» (20 с)
  {
    bg: "garage-door",
    shots: [
      { w: 0.35, chars: [{ char: "max", pose: "crying", x: 700, floor: 930, width: 760, flip: true, shake: 3 }], cam: cam(1.4, 1.78, 700), sfx: [{ src: SFX("cry"), vol: 0.1, dur: 3 }] },
      { w: 0.2, bg: "toy-track", chars: [], cam: cam(1.0, 1.0) }, // брошенные игрушки
      { w: 0.25, chars: [{ char: "max", pose: "crying", x: 700, floor: 930, width: 760, flip: true, shake: 3 }], cam: cam(1.72, 1.72, 700) },
      { w: 0.2, chars: [{ char: "max", pose: "crying", x: 700, floor: 940, width: 600, flip: true, shake: 2 }], cam: cam(1.7, 1.0, 700), sfx: [{ src: SFX("sigh"), vol: 0.2, dur: 1.6 }] },
    ],
  },
];

export const GARAGE_OPENING: { readonly spec: ShotSpec; readonly bg: string; readonly sec: number } = {
  bg: "garage-door",
  sec: 2.2,
  spec: { w: 1, chars: [], cam: cam(1.0, 1.2) },
};

export const GARAGE_TAIL: { readonly spec: ShotSpec; readonly bg: string; readonly sec: number } = {
  bg: "garage-door",
  sec: 2.5,
  spec: { w: 1, chars: [{ char: "max", pose: "crying", x: 700, floor: 940, width: 600, flip: true, shake: 2 }], cam: cam(1.0, 1.0, 700) },
};
