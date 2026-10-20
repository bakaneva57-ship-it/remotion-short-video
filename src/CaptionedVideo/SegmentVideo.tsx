import React from "react";
import {
  interpolate,
  OffthreadVideo,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Один кусок видео между вырезанными паузами.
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
