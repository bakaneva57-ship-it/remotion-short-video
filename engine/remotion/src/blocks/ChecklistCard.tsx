import React from "react";
import { useCurrentFrame } from "remotion";
import { COLORS } from "../tokens/layout";
import { CardShell } from "./CardShell";
import { useAppear } from "./useAppear";

const ITEM_EVERY_FRAMES = 22;

const CheckItem: React.FC<{
  readonly label: string;
  readonly index: number;
}> = ({ label, index }) => {
  const frame = useCurrentFrame();
  const appear = useAppear(index * ITEM_EVERY_FRAMES);
  const done = frame >= index * ITEM_EVERY_FRAMES + 12;

  return (
    <div
      style={{
        display: "flex",
        alignItems: "center",
        gap: 32,
        fontSize: 60,
        lineHeight: 1.1,
        opacity: appear,
        transform: `translateX(${(1 - appear) * 50}px)`,
      }}
    >
      <div
        style={{
          width: 64,
          height: 64,
          flexShrink: 0,
          borderRadius: 18,
          border: `5px solid ${done ? COLORS.accent : COLORS.cardBorder}`,
          backgroundColor: done ? COLORS.accent : "transparent",
          color: COLORS.onAccent,
          fontSize: 44,
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
        }}
      >
        {done ? "✓" : ""}
      </div>
      {label}
    </div>
  );
};

// Список пунктов: галочки ставятся по очереди.
export const ChecklistCard: React.FC<{
  readonly title: string;
  readonly items: readonly string[];
}> = ({ title, items }) => {
  return (
    <CardShell title={title}>
      <div style={{ display: "flex", flexDirection: "column", gap: 34 }}>
        {items.map((label, index) => (
          <CheckItem key={label} label={label} index={index} />
        ))}
      </div>
    </CardShell>
  );
};
