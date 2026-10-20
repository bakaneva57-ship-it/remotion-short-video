import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { COLORS } from "../tokens/layout";
import { CardShell } from "./CardShell";
import { useAppear } from "./useAppear";

const COLUMNS = 3;
const FRAME_COUNT = 6;
const SCAN_EVERY_FRAMES = 10;

const MiniFrame: React.FC<{ readonly index: number }> = ({ index }) => {
  const frame = useCurrentFrame();
  const appear = useAppear(index * 4);
  const active = Math.floor(frame / SCAN_EVERY_FRAMES) % FRAME_COUNT === index;
  const pulse = active
    ? interpolate(frame % SCAN_EVERY_FRAMES, [0, 3], [0.94, 1], {
        extrapolateRight: "clamp",
      })
    : 1;

  return (
    <div
      style={{
        aspectRatio: "4 / 5",
        borderRadius: 24,
        padding: 14,
        backgroundColor: "rgba(255, 255, 255, 0.05)",
        border: `4px solid ${active ? COLORS.accent : COLORS.cardBorder}`,
        opacity: appear,
        transform: `scale(${appear * pulse})`,
        display: "flex",
        alignItems: "flex-end",
        fontSize: 40,
        color: active ? COLORS.accent : COLORS.muted,
      }}
    >
      {index + 1}
    </div>
  );
};

// Раскадровка: сетка кадров, подсветка бежит по кадрам по очереди.
export const FramesCard: React.FC<{ readonly title: string }> = ({ title }) => {
  return (
    <CardShell title={title}>
      <div
        style={{
          display: "grid",
          gridTemplateColumns: `repeat(${COLUMNS}, 1fr)`,
          gap: 22,
        }}
      >
        {Array.from({ length: FRAME_COUNT }, (_, index) => (
          <MiniFrame key={index} index={index} />
        ))}
      </div>
    </CardShell>
  );
};
