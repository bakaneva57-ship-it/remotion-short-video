import React from "react";
import { AbsoluteFill, Sequence, useVideoConfig } from "remotion";
import { CutSegment } from "../cuts";
import { FRAME, TOP_HEIGHT } from "../tokens/layout";
import { PlanId } from "./plans";
import { getTimedScenes } from "./timeline";

// mode "stage": верхняя половина кадра с фоном темы (раскладки split, intro, mix).
// mode "overlay": карточки поверх видео, уменьшенные и прижатые к низу.
// Наклейки (сцены "pop") сюда не попадают: их рисует PopLayer.
export const TopStage: React.FC<{
  readonly plan: PlanId;
  readonly segments: readonly CutSegment[];
  readonly mode: "stage" | "overlay";
  readonly visible: number;
  readonly minFromSec: number;
}> = ({ plan, segments, mode, visible, minFromSec }) => {
  const { fps } = useVideoConfig();

  const scenes = getTimedScenes(plan, segments)
    .filter((scene) => scene.mode !== "pop" && scene.from >= minFromSec)
    .map((scene) => (
      <Sequence
        key={scene.fromSec}
        from={Math.round(scene.from * fps)}
        durationInFrames={Math.round((scene.to - scene.from) * fps)}
      >
        {scene.render()}
      </Sequence>
    ));

  if (mode === "overlay") {
    return (
      <AbsoluteFill
        style={{
          top: undefined,
          bottom: 40,
          height: 880,
          // Поверх видео (видео в DOM идёт после, поэтому слой поднимаем явно)
          zIndex: 1,
          transform: "scale(0.64)",
          transformOrigin: "50% 100%",
        }}
      >
        {scenes}
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill
      style={{
        height: TOP_HEIGHT,
        width: FRAME.width,
        background: "var(--stage)",
        opacity: visible,
      }}
    >
      {scenes}
    </AbsoluteFill>
  );
};
