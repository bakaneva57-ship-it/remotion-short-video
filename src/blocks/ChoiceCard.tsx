import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { COLORS } from "../tokens/layout";
import { CardShell } from "./CardShell";

const SWITCH_EVERY_FRAMES = 36;

// Список вариантов: подсветка переходит от одного к другому, как выбор.
export const ChoiceCard: React.FC<{
  readonly title: string;
  readonly options: readonly string[];
}> = ({ title, options }) => {
  const frame = useCurrentFrame();
  const active = Math.floor(frame / SWITCH_EVERY_FRAMES) % options.length;

  return (
    <CardShell title={title}>
      <div style={{ display: "flex", flexDirection: "column", gap: 24 }}>
        {options.map((option, index) => {
          const isActive = index === active;
          const since = frame - active * SWITCH_EVERY_FRAMES;
          const pop = isActive
            ? interpolate(since % SWITCH_EVERY_FRAMES, [0, 6], [0.97, 1], {
                extrapolateRight: "clamp",
              })
            : 1;

          return (
            <div
              key={option}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 28,
                padding: "28px 36px",
                borderRadius: 32,
                fontSize: 62,
                backgroundColor: isActive
                  ? "rgba(57, 229, 8, 0.16)"
                  : "rgba(255, 255, 255, 0.04)",
                border: `3px solid ${isActive ? COLORS.accent : "transparent"}`,
                color: isActive ? COLORS.text : COLORS.muted,
                transform: `scale(${pop})`,
              }}
            >
              <div
                style={{
                  width: 40,
                  height: 40,
                  borderRadius: 20,
                  border: `4px solid ${isActive ? COLORS.accent : COLORS.cardBorder}`,
                  backgroundColor: isActive ? COLORS.accent : "transparent",
                }}
              />
              {option}
            </div>
          );
        })}
      </div>
    </CardShell>
  );
};
