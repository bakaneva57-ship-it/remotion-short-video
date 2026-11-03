// Мультик про Макса (Лёва, 5 лет): герои, позы и типы кадров. Картинки: public/lyova/chars/<герой>/<поза>.png, фоны: public/lyova/bg/<имя>.jpg.
// Все герои на картинках смотрят влево; flip отражает вправо. Фон-плоскость сцены 1920x1080.
export type CharId = "max" | "mama" | "gremlin" | "evakuator" | "oldracer" | "rex";

// Поза = картинка с закрытым ртом и (если есть) с открытым: рот переключается по огибающей речи из Fish.
export type Pose = { readonly closed: string; readonly open?: string; readonly blink?: string };

export const POSES: Record<CharId, Record<string, Pose>> = {
  max: {
    neutral: { closed: "neutral", open: "talking", blink: "blink" },
    sulk: { closed: "sulk", open: "talking" },
    crying: { closed: "crying", open: "crying-open" },
    happy: { closed: "happy", open: "talking" },
    inhale: { closed: "inhale" },
    proud: { closed: "proud", open: "talking" },
    surprised: { closed: "surprised" },
    thinking: { closed: "thinking", open: "talking" },
    scared: { closed: "scared" },
    front: { closed: "front" },
    side: { closed: "side" },
  },
  mama: {
    neutral: { closed: "neutral", open: "talking", blink: "blink" },
    stern: { closed: "stern", open: "talking" },
    happy: { closed: "happy", open: "talking" },
  },
  // Гремлин: panic = рот открыт, кричит; cap = кнопка накрыта шапочкой
  gremlin: {
    neutral: { closed: "neutral", open: "panic" },
    panic: { closed: "panic" },
    panic2: { closed: "panic2" },
    reach: { closed: "reach" },
    amazed: { closed: "amazed" },
    sulk: { closed: "sulk" },
    cap: { closed: "cap" },
    fallen: { closed: "fallen" },
  },
  evakuator: {
    neutral: { closed: "neutral", open: "talking" },
    kind: { closed: "kind", open: "talking" },
    proud: { closed: "proud", open: "talking" },
    front: { closed: "front" },
    side: { closed: "side" },
  },
  oldracer: {
    neutral: { closed: "neutral", open: "talking" },
    front: { closed: "front" },
    side: { closed: "side" },
  },
  rex: {
    neutral: { closed: "neutral", open: "talking" },
    winner: { closed: "winner" },
    side: { closed: "side" },
  },
};

export type Placement = {
  readonly char: CharId;
  readonly pose: string;
  readonly x: number; // центр по горизонтали, px
  readonly floor: number; // линия пола под героем, px
  readonly width: number; // ширина героя, px
  readonly flip?: boolean;
  readonly shake?: number; // амплитуда дрожи (плач, испуг), px
  readonly x1?: number; // куда герой едет за время кадра (въезд, проезд)
  readonly drive?: boolean; // езда: пружинит и покачивается
  readonly breathe?: boolean; // вдох-выдох (надувается и сдувается раз в 2 секунды)
};

// Гремлин живёт у Макса внутри: показываем его в пузыре-«мыслях» рядом с Максом, хвостик пузыря ведёт к Максу.
export type Bubble = {
  readonly pose: string;
  readonly x: number;
  readonly y: number;
  readonly size: number;
  readonly tail?: { readonly x: number; readonly y: number };
  readonly shake?: number;
  readonly screen?: boolean; // координаты в экране, а не в сцене: пузырь не уезжает за край при наезде камеры
};

// Звук под действие: src относительно public/, at: секунды от начала кадра.
export type SfxCue = { readonly src: string; readonly at?: number; readonly vol?: number; readonly dur?: number };

// Знак «СТОП» стоит у дороги (часть мира, не плашка поверх сцены).
export type Sign = { readonly x: number; readonly floor: number; readonly width: number };

export type Shot = {
  readonly from: number; // секунды на общей дорожке
  readonly to: number;
  readonly bg: string;
  readonly blurBg?: boolean;
  readonly chars: readonly Placement[];
  // Камера как в «Трёх котах»: медленный наезд/отъезд (z0 -> z1) и панорама (сдвиг tx0 -> tx1, ty0 -> ty1 в px экрана)
  readonly cam: {
    readonly z0: number;
    readonly z1: number;
    readonly cx: number;
    readonly cy: number;
    readonly tx0?: number;
    readonly tx1?: number;
    readonly ty0?: number;
    readonly ty1?: number;
  };
  readonly alarm?: boolean; // красные вспышки сирены
  readonly bubble?: Bubble;
  readonly sign?: Sign;
  readonly sfx?: readonly SfxCue[];
};

// Описание кадра внутри реплики: w = доля времени реплики.
export type ShotSpec = Omit<Shot, "from" | "to" | "bg"> & { readonly w: number; readonly bg?: string };
export type LinePlan = { readonly bg: string; readonly shots: readonly ShotSpec[] };

type DialogTimes = { readonly lines: readonly { readonly start: number; readonly end: number }[] };

// Раскладывает кадры по времени реплик. Реплика занимает отрезок от своего начала до начала следующей
// (последняя до своего конца + 0,35 с); вступление и хвост добавляются отдельными кадрами, дорожка голоса сдвинута на длину вступления.
export const buildShots = (
  plan: readonly LinePlan[],
  dialog: DialogTimes,
  opening: { readonly spec: ShotSpec; readonly bg: string; readonly sec: number },
  tail: { readonly spec: ShotSpec; readonly bg: string; readonly sec: number },
): readonly Shot[] => {
  const lead = opening.sec;
  const shots: Shot[] = [];
  const n = dialog.lines.length;
  dialog.lines.forEach((line, i) => {
    const from = i === 0 ? 0 : line.start;
    const to = i < n - 1 ? dialog.lines[i + 1].start : line.end + 0.35;
    const total = plan[i].shots.reduce((sum, s) => sum + s.w, 0);
    let cursor = from;
    plan[i].shots.forEach((spec) => {
      const len = ((to - from) * spec.w) / total;
      shots.push({ ...spec, bg: spec.bg ?? plan[i].bg, from: cursor + lead, to: cursor + len + lead });
      cursor += len;
    });
  });
  const end = shots[shots.length - 1].to;
  shots.unshift({ ...opening.spec, bg: opening.bg, from: 0, to: lead });
  shots.push({ ...tail.spec, bg: tail.bg, from: end, to: end + tail.sec });
  return shots;
};
