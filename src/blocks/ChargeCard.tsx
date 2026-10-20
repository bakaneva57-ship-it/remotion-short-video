import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS } from "../tokens/layout";
import { CardShell } from "./CardShell";

const WIDTH = 420;
const HEIGHT = 200;
const PAD = 14;

// Батарейка, которая заряжается за время сцены.
export const ChargeCard: React.FC<{
  readonly title: string;
  readonly label: string;
}> = ({ title, label }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const level = interpolate(frame, [0, durationInFrames - 10], [0.12, 0.86], {
    extrapolateRight: "clamp",
  });

  return (
    <CardShell title={title}>
      <div style={{ display: "flex", alignItems: "center", gap: 48 }}>
        <div style={{ position: "relative", width: WIDTH + 24, height: HEIGHT }}>
          <div
            style={{
              position: "absolute",
              inset: 0,
              width: WIDTH,
              borderRadius: 44,
              border: `8px solid ${COLORS.text}`,
            }}
          />
          <div
            style={{
              position: "absolute",
              right: 0,
              top: HEIGHT / 2 - 32,
              width: 16,
              height: 64,
              borderRadius: 8,
              backgroundColor: COLORS.text,
            }}
          />
          <div
            style={{
              position: "absolute",
              left: PAD + 8,
              top: PAD + 8,
              height: HEIGHT - 2 * (PAD + 8),
              width: (WIDTH - 2 * (PAD + 8)) * level,
              borderRadius: 24,
              backgroundColor: COLORS.accent,
            }}
          />
        </div>
        <div style={{ fontSize: 96, lineHeight: 1 }}>
          {Math.round(level * 100)}%
        </div>
      </div>
      <div style={{ fontSize: 48, color: COLORS.muted, marginTop: 36 }}>
        {label}
      </div>
    </CardShell>
  );
};
