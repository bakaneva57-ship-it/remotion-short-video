import React from "react";
import { AbsoluteFill, Sequence, useVideoConfig } from "remotion";
import { COLORS, FRAME, TOP_HEIGHT } from "../tokens/layout";
import { PLANS, PlanId } from "./plans";

export const TopStage: React.FC<{ readonly plan: PlanId }> = ({ plan }) => {
  const { fps } = useVideoConfig();

  return (
    <AbsoluteFill
      style={{
        height: TOP_HEIGHT,
        width: FRAME.width,
        background: `radial-gradient(120% 90% at 50% 0%, #1a2030 0%, ${COLORS.background} 70%)`,
      }}
    >
      {PLANS[plan].map((scene) => (
        <Sequence
          key={scene.fromSec}
          from={Math.round(scene.fromSec * fps)}
          durationInFrames={Math.round((scene.toSec - scene.fromSec) * fps)}
        >
          {scene.render()}
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
