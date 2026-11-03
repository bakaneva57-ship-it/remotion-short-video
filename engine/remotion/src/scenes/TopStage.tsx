import React from "react";
import { AbsoluteFill, Sequence, useVideoConfig } from "remotion";
import { CutSegment } from "../cuts";
import { FRAME, TOP_HEIGHT } from "../tokens/layout";
import { PlanId } from "./plans";
import { getTimedScenes } from "./timeline";

// mode "stage": верхняя половина кадра с фоном темы (раскладки split, intro, mix).
// mode "overlay": карточки поверх видео, уменьшенные.
// design "v2": карточки уменьшены и сдвинуты в безопасную зону Instagram; в режиме overlay стоят вверху.
// Наклейки (сцены "pop") сюда не попадают: их рисует PopLayer.
export const TopStage: React.FC<{
  readonly plan: PlanId;
  readonly segments: readonly CutSegment[];
  readonly mode: "stage" | "overlay";
  readonly visible: number;
  readonly minFromSec: number;
  readonly design: "classic" | "v2";
}> = ({ plan, segments, mode, visible, minFromSec, design }) => {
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
    const v2 = design === "v2";
    return (
      <AbsoluteFill
        style={
          v2
            ? {
                // Вверху, под верхней границей интерфейса Instagram
                top: 230,
                height: 700,
                zIndex: 1,
                transform: "scale(0.6)",
                transformOrigin: "50% 0%",
              }
            : {
                top: undefined,
                bottom: 40,
                height: 880,
                // Поверх видео (видео в DOM идёт после, поэтому слой поднимаем явно)
                zIndex: 1,
                transform: "scale(0.64)",
                transformOrigin: "50% 100%",
              }
        }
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
      {design === "v2" ? (
        // Карточки между верхней границей Instagram (269) и полосой субтитров (после 790)
        <AbsoluteFill style={{ top: 269, height: 500 }}>
          <AbsoluteFill style={{ top: -97, height: 695, transform: "scale(0.72)" }}>
            {scenes}
          </AbsoluteFill>
        </AbsoluteFill>
      ) : (
        scenes
      )}
    </AbsoluteFill>
  );
};
