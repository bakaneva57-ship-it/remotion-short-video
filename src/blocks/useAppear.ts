import {
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Плавное появление элемента с задержкой: 0 до старта, затем 0 → 1.
export const useAppear = (delayFrames = 0): number => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return spring({
    frame: frame - delayFrames,
    fps,
    config: { damping: 16, stiffness: 150 },
  });
};

// Затухание в конце сцены: 1 почти всю сцену, затем 1 → 0 за последние кадры.
export const useExit = (frames = 8): number => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  return interpolate(frame, [durationInFrames - frames, durationInFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
};
