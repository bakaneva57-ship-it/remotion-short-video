import { CutSegment, toCutTime } from "../cuts";
import { PLANS, PlanId, Scene } from "./plans";

// Сцена со временем уже после вырезания пауз (секунды в готовом ролике).
export type TimedScene = Scene & {
  readonly from: number;
  readonly to: number;
};

const MIN_SCENE_SEC = 0.7;

export const getTimedScenes = (
  plan: PlanId,
  segments: readonly CutSegment[],
): readonly TimedScene[] => {
  const timed: TimedScene[] = [];
  for (const scene of PLANS[plan]) {
    const from = toCutTime(segments, scene.fromSec);
    const to = toCutTime(segments, scene.toSec);
    if (to - from >= MIN_SCENE_SEC) {
      timed.push({ ...scene, from, to });
    }
  }
  return timed;
};

// Промежутки, когда экран разрезан (идут сцены "split"); близкие склеиваются,
// чтобы между соседними вставками картинка не дёргалась туда-сюда.
export const getSplitIntervals = (
  scenes: readonly TimedScene[],
  mergeGapSec = 0.6,
): readonly (readonly [number, number])[] => {
  const intervals: [number, number][] = [];
  for (const scene of scenes) {
    if (scene.mode === "pop") {
      continue;
    }
    const last = intervals[intervals.length - 1];
    if (last && scene.from - last[1] <= mergeGapSec) {
      last[1] = Math.max(last[1], scene.to);
    } else {
      intervals.push([scene.from, scene.to]);
    }
  }
  return intervals;
};
