import React from "react";
import { AbsoluteFill, Sequence, useVideoConfig } from "remotion";
import { PopContext } from "../blocks/StickerPop";
import { CutSegment } from "../cuts";
import { PlanId } from "./plans";
import { getTimedScenes } from "./timeline";

// Наклейки поверх видео. anchorY: на какой высоте стоят (выше при полноэкранном лице, ниже при разрезе).
export const PopLayer: React.FC<{
  readonly plan: PlanId;
  readonly segments: readonly CutSegment[];
  readonly anchorY: number;
}> = ({ plan, segments, anchorY }) => {
  const { fps } = useVideoConfig();

  const pops = getTimedScenes(plan, segments).filter((scene) => scene.mode === "pop");

  return (
    <PopContext.Provider value={{ anchorY }}>
      <AbsoluteFill style={{ zIndex: 2, pointerEvents: "none" }}>
        {pops.map((scene) => (
          <Sequence
            key={scene.fromSec}
            from={Math.round(scene.from * fps)}
            durationInFrames={Math.round((scene.to - scene.from) * fps)}
          >
            {scene.render()}
          </Sequence>
        ))}
      </AbsoluteFill>
    </PopContext.Provider>
  );
};
