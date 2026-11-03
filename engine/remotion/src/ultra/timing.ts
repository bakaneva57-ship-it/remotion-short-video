// Раскадровка «Ультра-монтажа»: всё в кадрах при 30 fps (см. knowledge/research/2026-10-24-ultra-montage.md).
export const ULTRA_FPS = 30;
export const ULTRA_FRAMES = 613;
export const DROP = 342; // дроп на 11.4 с

// Склейки исходника: на них вспышка и толчок камеры.
export const CUTS = [93, 228, DROP, 462, 540] as const;

// Бит 128 BPM (как в бейдже), сетка выровнена по дропу.
const BEAT = (60 / 128) * ULTRA_FPS;

export type Punch = { f: number; amp: number };

// Толчки punch-in: дроп 1.12x, остальное мягче.
export const PUNCHES: Punch[] = (() => {
  const list: Punch[] = [{ f: DROP, amp: 0.12 }];
  for (let k = 0; DROP + k * BEAT < 540; k++) {
    if (k === 0) continue;
    list.push({ f: Math.round(DROP + k * BEAT), amp: k % 4 === 0 ? 0.06 : 0.03 });
  }
  for (let k = 1; DROP - k * BEAT > 228; k++) {
    list.push({ f: Math.round(DROP - k * BEAT), amp: 0.025 + 0.01 * Math.max(0, 6 - k) });
  }
  for (const f of CUTS) if (f !== DROP) list.push({ f, amp: 0.05 });
  list.push({ f: 540, amp: 0.08 }); // финальный толчок
  return list;
})();

export type Cue = { f: number; file: string; vol?: number };

// Звук под каждый вылет слова / карточки.
export const SFX: Cue[] = [
  { f: 0, file: "text-whoosh-1.mp3", vol: 0.7 },
  { f: 12, file: "glass-pop.mp3", vol: 0.7 },
  { f: 93, file: "text-whoosh-2.mp3", vol: 0.7 },
  { f: 103, file: "glass-pop.mp3", vol: 0.7 },
  { f: 125, file: "click.wav" },
  { f: 222, file: "riser.mp3", vol: 0.8 }, // 4 с нарастания, кончается ровно на дропе
  { f: 285, file: "text-whoosh-2.mp3", vol: 0.6 },
  { f: DROP, file: "bass-drop.mp3", vol: 1 },
  { f: DROP, file: "pop-whoosh.mp3", vol: 0.8 },
  { f: DROP + 2, file: "click.wav", vol: 0.9 },
  { f: 372, file: "text-whoosh-1.mp3", vol: 0.7 },
  { f: 374, file: "counter-ticks.mp3", vol: 0.6 },
  { f: 462, file: "text-whoosh-2.mp3", vol: 0.5 },
  { f: 472, file: "glass-pop.mp3", vol: 0.7 },
  { f: 540, file: "switch.wav", vol: 0.8 },
];

