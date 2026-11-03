// Сцены 3 (конец), 4-10 сценария v2: Гремлин в Комнате решений, Турбо, три шага, новая гонка, финал. 38 реплик, ~100 планов.
// Правила по референсу «Три кота» (docs/projects/kids-max/three-cats-analysis.md): средний план 4-6 с; камера в основном статична,
// наезд только на установочных планах, отъезд при появлении нового героя, панорама на предметах и проезде; предметы и локации
// крупно между репликами; на каждую реплику разные картинки, чтобы на экране не висела одна и та же.
import { LinePlan, Placement, ShotSpec } from "./data";

const SFX = (n: string) => `lyova/sfx/${n}.mp3`;
const SIREN = "lyova/sfx/siren.wav";
const cam = (z0: number, z1: number, cx = 960, extra: { tx0?: number; tx1?: number } = {}) => ({ z0, z1, cx, cy: 1000, ...extra });
const still = (z: number, cx = 960) => cam(z, z, cx);
type Extra = Partial<Pick<ShotSpec, "alarm" | "sfx" | "blurBg">>;
const S = (w: number, bg: string, chars: Placement[], c: ReturnType<typeof cam>, e: Extra = {}): ShotSpec => ({ w, bg, chars, cam: c, ...e });
const L = (bg: string, shots: ShotSpec[]): LinePlan => ({ bg, shots });

const max = (pose: string, x = 700, w = 760, o: Partial<Placement> = {}): Placement => ({ char: "max", pose, x, floor: 930, width: w, flip: true, ...o });
const turbo = (pose: string, x = 1400, w = 980, o: Partial<Placement> = {}): Placement => ({ char: "evakuator", pose, x, floor: 950, width: w, ...o });
const grem = (pose: string, x = 960, floor = 1000, w = 800, o: Partial<Placement> = {}): Placement => ({ char: "gremlin", pose, x, floor, width: w, ...o });
const rex = (pose: string, x = 1400, w = 860, o: Partial<Placement> = {}): Placement => ({ char: "rex", pose, x, floor: 950, width: w, ...o });
const mama = (pose: string, x = 1400, w = 860, o: Partial<Placement> = {}): Placement => ({ char: "mama", pose, x, floor: 950, width: w, ...o });

const siren = (vol = 0.05, dur = 3) => ({ src: SIREN, vol, dur });
const GD = "garage-door";
const GM = "garage-mess";
const RS = "room-side";
const RB = "room-button";
const DR = "decisions-room";
const SUN = "sunset";
const group = (): Placement[] => [max("happy", 620, 640), turbo("proud", 1450, 820), grem("amazed", 1000, 970, 330)];

export const PART2_PLAN: readonly LinePlan[] = [
  // 0 Рассказчик: «Его зовут Гремлин!..» (19,5 с)
  L(DR, [
    S(0.2, DR, [grem("reach", 1300, 900, 360)], cam(1.0, 1.25)),
    S(0.2, RS, [grem("reach", 960, 1000, 820)], still(1.1)),
    S(0.15, RB, [], cam(1.15, 1.15, 960, { tx0: -80, tx1: 80 }), { sfx: [{ src: SFX("ding"), vol: 0.2, dur: 1 }] }),
    S(0.2, GD, [max("crying", 700, 760, { shake: 3 })], still(1.5, 700)),
    S(0.25, RS, [grem("panic2", 960, 1000, 800, { shake: 4 })], still(1.15), { alarm: true, sfx: [siren(0.05, 4)] }),
  ]),
  // 1 Гремлин: «Ой-ой-ой! Что я слышу?!..» (8,9 с)
  L(RS, [
    S(0.5, RS, [grem("panic2", 1000, 1000, 820, { shake: 4 })], still(1.1), { alarm: true, sfx: [siren(0.05, 4)] }),
    S(0.5, DR, [grem("panic2", 1250, 900, 420, { shake: 3 })], still(1.15, 1250), { alarm: true }),
  ]),
  // 2 Рассказчик: Комната решений (19,9 с)
  L(DR, [
    S(0.25, RS, [], cam(1.1, 1.1, 960, { tx0: 240, tx1: -240 })),
    S(0.2, RB, [], still(1.05)),
    S(0.25, DR, [], cam(1.0, 1.2)),
    S(0.3, DR, [grem("reach", 1250, 900, 420)], still(1.12, 1250)),
  ]),
  // 3 Гремлин: «Мама попросила убрать игрушки?! Ужас!..» (11 с)
  L(RS, [
    S(0.35, RS, [grem("panic2", 960, 1000, 800, { shake: 3 })], still(1.15), { alarm: true }),
    S(0.3, GM, [max("crying", 700, 760, { shake: 3 })], still(1.45, 700)),
    S(0.35, RB, [grem("panic2", 1350, 1010, 900, { shake: 4 })], still(1.0), { alarm: true, sfx: [siren(0.05, 3)] }),
  ]),
  // 4 Рассказчик: «Гремлин изо всех сил наваливается на кнопку…» (17,2 с)
  L(RB, [
    S(0.3, RB, [grem("reach", 1380, 1010, 950)], still(1.0)),
    S(0.2, RB, [], still(1.2), { alarm: true, sfx: [siren(0.06, 3)] }),
    S(0.25, DR, [grem("panic2", 1250, 900, 420, { shake: 3 })], still(1.1, 1250), { alarm: true }),
    S(0.25, GM, [max("crying", 700, 760, { shake: 3 })], cam(1.4, 1.55, 700), { sfx: [{ src: SFX("cry"), vol: 0.12, dur: 3 }] }),
  ]),
  // 5 Гремлин: «Тревога-а-а! Всё пропало!..» (6 с)
  L(RB, [S(1, RB, [grem("panic2", 1000, 1020, 950, { shake: 5 })], still(1.05), { alarm: true, sfx: [siren(0.06, 5)] })]),
  // 6 Макс: «Бу-у-у! Я не буду ничего убирать!..» (5,4 с)
  L(GM, [S(1, GM, [max("crying", 700, 780, { shake: 4 })], still(1.5, 700), { sfx: [{ src: SFX("cry"), vol: 0.12, dur: 3 }] })]),
  // 7 Рассказчик: «Макс уже не думает… Но у Макса есть друг» (18,5 с)
  L(GM, [
    S(0.25, GM, [max("crying", 620, 700, { shake: 2 })], still(1.05)),
    S(0.2, "toy-track", [], cam(1.25, 1.25, 960, { tx0: 150, tx1: -150 }), { sfx: [{ src: SFX("toycar"), vol: 0.16, dur: 1.5 }] }),
    S(0.25, GD, [max("sulk", 700, 760)], still(1.5, 700)),
    S(0.3, GD, [max("sulk", 620, 700), turbo("neutral", 2500, 980, { x1: 1450, drive: true })], cam(1.25, 1.0), {
      sfx: [{ src: SFX("engine"), vol: 0.24, dur: 2.2 }, { src: SFX("horn"), at: 1.6, vol: 0.2, dur: 0.7 }],
    }),
  ]),
  // 8 Турбо: «Привет, Макс!..» (9,3 с)
  L(GD, [
    S(0.5, GD, [max("sulk", 620, 700), turbo("kind", 1400)], still(1.12, 1000)),
    S(0.5, GD, [turbo("kind", 1300)], still(1.5, 1300)),
  ]),
  // 9 Макс: «Мама попросила меня убрать игрушки!..» (8,1 с)
  L(GD, [
    S(0.5, GD, [max("crying", 700, 760, { shake: 2 })], still(1.5, 700)),
    S(0.5, GD, [max("crying", 620, 700, { shake: 2 }), turbo("kind", 1400)], still(1.12, 1000)),
  ]),
  // 10 Турбо: «А-а-а, вот в чём дело…» (17 с)
  L(GD, [
    S(0.25, GD, [turbo("kind", 1300)], still(1.5, 1300)),
    S(0.25, GD, [max("sulk", 620, 700), turbo("neutral", 1450)], still(1.1, 1000)),
    S(0.25, GM, [max("sulk", 600, 700), turbo("neutral", 1450)], still(1.0)),
    S(0.25, GD, [max("sulk", 700, 760)], still(1.5, 700)),
  ]),
  // 11 Рассказчик: «Турбо — большая, сильная и добрая…» (20,4 с)
  L(GD, [
    S(0.2, GD, [turbo("front", 1000, 1000)], still(1.1, 1000)),
    S(0.2, "flat-tire", [], cam(1.1, 1.1, 960, { tx0: 120, tx1: -120 }), { sfx: [{ src: SFX("sigh"), vol: 0.18, dur: 1.5 }] }),
    S(0.25, "track-wide", [turbo("side", -450, 1000, { x1: 2450, floor: 960, drive: true })], still(1.0), { sfx: [{ src: SFX("engine"), vol: 0.22, dur: 4 }] }),
    S(0.15, "bump", [], still(1.1)),
    S(0.2, GD, [turbo("proud", 1300, 980)], still(1.45, 1300)),
  ]),
  // 12 Турбо: «Макс, запомни три простых шага…» (16,8 с)
  L(GD, [
    S(0.25, GD, [turbo("kind", 1300)], still(1.5, 1300)),
    S(0.25, GD, [max("neutral", 620, 700), turbo("neutral", 1450)], still(1.1, 1000)),
    S(0.25, GD, [max("neutral", 700, 760)], still(1.5, 700)),
    S(0.25, GD, [max("thinking", 620, 700), turbo("neutral", 1450)], still(1.1, 1000), { sfx: [{ src: SFX("ding"), vol: 0.2, dur: 1 }] }),
  ]),
  // 13 Макс: «Остановиться… Подышать… А потом подумать?» (6,6 с)
  L(GD, [S(1, GD, [max("thinking", 700, 780)], still(1.5, 700))]),
  // 14 Турбо: «Конечно, ты можешь расстраиваться…» (15,4 с)
  L(GD, [
    S(0.35, GD, [turbo("kind", 1300)], still(1.5, 1300)),
    S(0.35, GD, [max("neutral", 620, 700), turbo("kind", 1450)], still(1.1, 1000)),
    S(0.3, GD, [max("inhale", 700, 760, { breathe: true })], still(1.4, 700), { sfx: [{ src: SFX("inhale"), at: 0.3, vol: 0.32, dur: 1.8 }] }),
  ]),
  // 15 Рассказчик: «Макс делает вдох…» (17,2 с)
  L(GD, [
    S(0.3, GD, [max("inhale", 700, 760, { breathe: true })], still(1.45, 700), { sfx: [{ src: SFX("inhale"), vol: 0.32, dur: 2 }] }),
    S(0.2, GD, [max("neutral", 700, 760)], still(1.5, 700)),
    S(0.25, GM, [max("neutral", 620, 680)], still(1.0)),
    S(0.25, GD, [max("thinking", 700, 760)], still(1.5, 700)),
  ]),
  // 16 Макс: «Кажется, мне уже немного лучше…» (9 с)
  L(GD, [
    S(0.5, GD, [max("neutral", 700, 760)], still(1.5, 700)),
    S(0.5, GD, [max("happy", 620, 700), turbo("proud", 1450)], still(1.1, 1000)),
  ]),
  // 17 Турбо: «Вот именно, Макс!..» (10,9 с)
  L(GD, [
    S(0.5, GD, [turbo("proud", 1300)], still(1.5, 1300)),
    S(0.5, GD, [max("happy", 620, 700), turbo("proud", 1450)], still(1.1, 1000)),
  ]),
  // 18 Рассказчик: «А что же Гремлин?..» (15,8 с)
  L(RS, [
    S(0.25, RS, [grem("amazed", 1000, 1000, 700)], still(1.1)),
    S(0.2, RB, [], still(1.1)),
    S(0.3, DR, [grem("amazed", 1250, 900, 420)], still(1.12, 1250)),
    S(0.25, RB, [grem("amazed", 1350, 1010, 900)], still(1.0)),
  ]),
  // 19 Гремлин: «Погодите-ка! А где слёзы?!..» (9,8 с)
  L(RS, [
    S(0.5, RS, [grem("amazed", 1000, 1010, 800)], still(1.15)),
    S(0.5, RB, [grem("reach", 1380, 1010, 950)], still(1.0)),
  ]),
  // 20 Рассказчик: «Гремлин тянет лапку к кнопке…» (13,2 с)
  L(RB, [
    S(0.35, RB, [grem("reach", 1380, 1010, 950)], still(1.0)),
    S(0.35, GD, [max("inhale", 700, 760, { breathe: true })], still(1.45, 700), { sfx: [{ src: SFX("inhale"), vol: 0.3, dur: 2 }] }),
    S(0.3, RB, [], still(1.1)),
  ]),
  // 21 Макс: «Нет, Гремлин!..» (8,1 с)
  L(GD, [
    S(0.5, GD, [max("proud", 700, 780)], still(1.5, 700)),
    S(0.5, GD, [max("proud", 620, 700), turbo("neutral", 1450)], still(1.1, 1000)),
  ]),
  // 22 Гремлин: «Э-э-э… Так неинтересно!..» (4,1 с)
  L(RS, [S(1, RS, [grem("sulk", 1000, 1010, 800)], still(1.15))]),
  // 23 Турбо: «Паниковать совсем не обязательно…» (5,5 с)
  L(GD, [S(1, GD, [turbo("kind", 1300)], still(1.5, 1300))]),
  // 24 Рассказчик: «Макс собрал игрушки вместе с мамой…» (20,8 с)
  L("garage-clean", [
    S(0.2, "garage-clean", [max("happy", 620, 700), mama("happy", 1400)], still(1.0)),
    S(0.15, "tower", [], still(1.05)),
    S(0.2, "garage-clean", [mama("happy", 1300, 900)], still(1.5, 1300)),
    S(0.2, "garage-clean", [max("happy", 700, 780)], still(1.5, 700)),
    S(0.25, "start", [], cam(1.0, 1.2)),
  ]),
  // 25 Макс: «Я готов!..» (4,8 с)
  L("start", [S(1, "start", [max("proud", 620, 700), rex("neutral", 1400, 860)], still(1.1, 1000), { sfx: [{ src: SFX("countdown"), vol: 0.2, dur: 2.2 }] })]),
  // 26 Рассказчик: «Гонка начинается…» (14 с)
  L("track-wide", [
    S(0.35, "track-wide", [max("side", -350, 760, { x1: 2350, floor: 950, drive: true })], still(1.0), { sfx: [{ src: SFX("engine"), vol: 0.24, dur: 3 }] }),
    S(0.35, "track-wide", [rex("side", -500, 820, { x1: 2500, floor: 960, drive: true })], still(1.0), { sfx: [{ src: SFX("engine"), vol: 0.24, dur: 3 }] }),
    S(0.3, "finish", [], cam(1.0, 1.15), { sfx: [{ src: SFX("cheer"), vol: 0.14, dur: 3 }] }),
  ]),
  // 27 Макс: «Что?! Я проиграл?!..» (5,3 с)
  L("finish", [S(1, "finish", [max("crying", 600, 780, { shake: 3 }), rex("winner", 1500, 760)], still(1.3, 900), { sfx: [{ src: SFX("fail"), vol: 0.2, dur: 1.6 }] })]),
  // 28 Рассказчик: «Максу снова становится обидно…» (15,6 с)
  L("finish", [
    S(0.35, "finish", [max("sulk", 700, 780)], still(1.5, 700)),
    S(0.35, RB, [grem("panic2", 1300, 1010, 900, { shake: 4 })], still(1.0), { alarm: true, sfx: [siren(0.05, 4)] }),
    S(0.3, "finish", [max("inhale", 700, 760, { breathe: true })], still(1.45, 700), { sfx: [{ src: SFX("inhale"), vol: 0.3, dur: 2 }] }),
  ]),
  // 29 Макс: «Так… Стоп. Я расстроился…» (10,2 с)
  L("finish", [
    S(0.5, "finish", [max("inhale", 700, 760, { breathe: true })], still(1.5, 700)),
    S(0.5, "finish", [max("thinking", 700, 760)], still(1.5, 700), { sfx: [{ src: SFX("ding"), vol: 0.2, dur: 1 }] }),
  ]),
  // 30 Гремлин: «Но ты же проиграл!..» (3,7 с)
  L(RB, [S(1, RB, [grem("amazed", 1350, 1010, 900)], still(1.0))]),
  // 31 Макс: «Нет, Гремлин. Проиграть обидно…» (7,1 с)
  L("finish", [
    S(0.5, "finish", [max("neutral", 700, 780)], still(1.5, 700)),
    S(0.5, "finish", [max("neutral", 600, 700), rex("winner", 1500, 780)], still(1.15, 1000)),
  ]),
  // 32 Рассказчик: «И вот Макс понял очень важную вещь…» (22,3 с)
  L("podium", [
    S(0.2, "podium", [], cam(1.0, 1.2)),
    S(0.2, GD, [max("thinking", 700, 760)], still(1.5, 700)),
    S(0.2, SUN, [max("happy", 700, 760)], still(1.5, 700)),
    S(0.2, GD, [turbo("kind", 1300)], still(1.5, 1300)),
    S(0.2, "podium", [max("happy", 620, 640), rex("winner", 1400, 700)], still(1.1, 1000)),
  ]),
  // 33 Турбо: «Запомни, Макс: одна неудача…» (8,9 с)
  L(SUN, [
    S(0.5, SUN, [turbo("proud", 1300)], still(1.5, 1300)),
    S(0.5, SUN, [max("happy", 620, 700), turbo("proud", 1450)], still(1.1, 1000)),
  ]),
  // 34 Макс: «Теперь я знаю!..» (8,5 с)
  L(SUN, [
    S(0.5, SUN, [max("neutral", 700, 780)], still(1.5, 700)),
    S(0.5, SUN, [max("happy", 700, 780)], still(1.5, 700)),
  ]),
  // 35 Гремлин: «Ну ла-а-адно…» (6,6 с)
  L(RB, [S(1, RB, [grem("sulk", 1300, 1010, 900)], still(1.0))]),
  // 36 Рассказчик: «Макс засмеялся, Турбо улыбнулся…» (20,2 с)
  L(SUN, [
    S(0.25, SUN, [max("happy", 700, 780)], still(1.5, 700), { sfx: [{ src: SFX("laugh"), vol: 0.2, dur: 2.5 }] }),
    S(0.2, SUN, [turbo("proud", 1300)], still(1.5, 1300)),
    S(0.2, RB, [grem("sulk", 1250, 1010, 700)], still(1.05)),
    S(0.35, SUN, group(), cam(1.25, 1.0, 1000)),
  ]),
  // 37 Все вместе: «Остановись, вдохни, подумай — и попробуй ещё раз!» (3,4 с)
  L(SUN, [S(1, SUN, group(), still(1.0), { sfx: [{ src: SFX("tada"), vol: 0.28, dur: 1.6 }, { src: SFX("cheer"), vol: 0.16, dur: 2.5 }] })]),
];

export const FULL_TAIL: { readonly spec: ShotSpec; readonly bg: string; readonly sec: number } = {
  bg: SUN,
  sec: 5,
  spec: S(1, SUN, group(), cam(1.0, 1.06, 1000), { sfx: [{ src: SFX("cheer"), vol: 0.12, dur: 3 }] }),
};
