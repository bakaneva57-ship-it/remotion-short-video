import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS } from "../tokens/layout";
import { CardShell } from "./CardShell";

const RING = 260;
const STROKE = 22;
const RADIUS = (RING - STROKE) / 2;
const CIRCUMFERENCE = 2 * Math.PI * RADIUS;

// Кольцо-таймер: показывает оставшееся время и "тратится" за время сцены.
export const TimerCard: React.FC<{
  readonly title: string;
  readonly value: string;
  readonly unit: string;
}> = ({ title, value, unit }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const left = interpolate(frame, [0, durationInFrames], [1, 0.55], {
    extrapolateRight: "clamp",
  });

  return (
    <CardShell title={title}>
      <div style={{ display: "flex", alignItems: "center", gap: 56 }}>
        <svg width={RING} height={RING} style={{ flexShrink: 0 }}>
          <circle
            cx={RING / 2}
            cy={RING / 2}
            r={RADIUS}
            fill="none"
            stroke={COLORS.cardBorder}
            strokeWidth={STROKE}
          />
          <circle
            cx={RING / 2}
            cy={RING / 2}
            r={RADIUS}
            fill="none"
            stroke={COLORS.accent}
            strokeWidth={STROKE}
            strokeLinecap="round"
            strokeDasharray={CIRCUMFERENCE}
            strokeDashoffset={CIRCUMFERENCE * (1 - left)}
            transform={`rotate(-90 ${RING / 2} ${RING / 2})`}
          />
        </svg>
        <div>
          <div style={{ fontSize: 150, lineHeight: 1, letterSpacing: "-0.01em" }}>
            {value}
          </div>
          <div style={{ fontSize: 48, color: COLORS.muted, marginTop: 8 }}>
            {unit}
          </div>
        </div>
      </div>
    </CardShell>
  );
};
