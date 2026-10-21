import { CUTS } from "./data/cuts";

// Один оставленный кусок исходного видео.
// from/to: секунды в исходном файле; offset: где этот кусок начинается в готовом ролике.
export type CutSegment = {
  readonly from: number;
  readonly to: number;
  readonly offset: number;
};

// "/public/s8343.mp4" -> "s8343"
export const videoKey = (src: string): string => {
  const match = src.match(/([^/]+)\.mp4$/);
  return match ? match[1] : src;
};

export const getSegments = (
  src: string,
  fullDurationSec: number,
): readonly CutSegment[] => {
  const cuts = CUTS[videoKey(src)];
  if (!cuts || cuts.length === 0) {
    return [{ from: 0, to: fullDurationSec, offset: 0 }];
  }

  const segments: CutSegment[] = [];
  let offset = 0;
  for (const cut of cuts) {
    segments.push({ from: cut[0], to: cut[1], offset });
    offset += cut[1] - cut[0];
  }
  return segments;
};

export const totalSec = (segments: readonly CutSegment[]): number => {
  const last = segments[segments.length - 1];
  return last.offset + (last.to - last.from);
};

// Время в исходном видео -> время в ролике после вырезания пауз.
// Если момент попал в вырезанную паузу, берём начало следующего куска.
export const toCutTime = (
  segments: readonly CutSegment[],
  originalSec: number,
): number => {
  for (const segment of segments) {
    if (originalSec < segment.from) {
      return segment.offset;
    }
    if (originalSec <= segment.to) {
      return segment.offset + (originalSec - segment.from);
    }
  }
  return totalSec(segments);
};

// Какие куски приближены (прячет склейку). Меняем приближение только на кусках не короче 0,8 с:
// на коротких оно "дёргалось" бы. Короткий кусок остаётся в том же состоянии, что и предыдущий.
export const zoomedSegments = (segments: readonly CutSegment[]): readonly boolean[] => {
  const flags: boolean[] = [];
  let zoomed = false;
  segments.forEach((segment, index) => {
    if (index > 0 && segment.to - segment.from >= 0.8) {
      zoomed = !zoomed;
    }
    flags.push(zoomed);
  });
  return flags;
};
