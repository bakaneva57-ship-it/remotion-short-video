import React from "react";
import { CutSegment, zoomedSegments } from "../cuts";
import {
  interpolate,
  OffthreadVideo,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Один непрерывный файл без пауз (public/<имя>-cut.mp4). Приближение меняется на стыках кусков
// (каждый второй кусок приближен, прячет склейку), внутри куска идёт медленный наезд.
export const CutVideo: React.FC<{
  readonly src: string;
  readonly segments: readonly CutSegment[];
  readonly split: number;
}> = ({ src, segments, split }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const seconds = frame / fps;

  let index = 0;
  for (let i = 0; i < segments.length; i++) {
    if (seconds >= segments[i].offset) {
      index = i;
    }
  }
  const segment = segments[index];
  const length = Math.max(0.01, segment.to - segment.from);
  const progress = Math.min(1, Math.max(0, (seconds - segment.offset) / length));
  const punch = zoomedSegments(segments)[index] ? interpolate(split, [0, 1], [0.14, 0.08]) : 0;

  return (
    <OffthreadVideo
      src={src}
      style={{
        width: "100%",
        height: "100%",
        objectFit: "cover",
        objectPosition: "50% 30%",
        transform: `scale(${1 + punch + 0.04 * progress})`,
        transformOrigin: "50% 30%",
      }}
    />
  );
};

// Один кусок видео между вырезанными паузами (запасной вариант, если нет файла -cut).
// Каждый второй кусок приближен (зум на стыке прячет склейку), внутри куска идёт медленный наезд.
export const SegmentVideo: React.FC<{
  readonly src: string;
  readonly startFrom: number;
  readonly index: number;
  // 0 = лицо на весь экран, 1 = видео в нижней половине (разрез)
  readonly split: number;
}> = ({ src, startFrom, index, split }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const punch = index % 2 === 1 ? interpolate(split, [0, 1], [0.14, 0.08]) : 0;
  const drift = 0.04 * (frame / Math.max(1, durationInFrames));

  return (
    <OffthreadVideo
      src={src}
      startFrom={startFrom}
      style={{
        width: "100%",
        height: "100%",
        objectFit: "cover",
        objectPosition: "50% 30%",
        transform: `scale(${1 + punch + drift})`,
        transformOrigin: "50% 30%",
      }}
    />
  );
};
