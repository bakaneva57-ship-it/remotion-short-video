import { spring, useCurrentFrame, useVideoConfig } from "remotion";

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
