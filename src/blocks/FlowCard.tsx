import React from "react";
import { COLORS } from "../tokens/layout";
import { CardShell } from "./CardShell";
import { useAppear } from "./useAppear";

const STEP_DELAY_FRAMES = 9;

const FlowItem: React.FC<{
  readonly label: string;
  readonly index: number;
  readonly last: boolean;
}> = ({ label, index, last }) => {
  const appear = useAppear(index * STEP_DELAY_FRAMES);

  return (
    <>
      <div
        style={{
          padding: "28px 40px",
          borderRadius: 32,
          fontSize: 66,
          backgroundColor: last ? "rgba(57, 229, 8, 0.16)" : "rgba(255, 255, 255, 0.06)",
          border: `3px solid ${last ? COLORS.accent : COLORS.cardBorder}`,
          opacity: appear,
          transform: `translateY(${(1 - appear) * 30}px)`,
        }}
      >
        {label}
      </div>
      {last ? null : (
        <div
          style={{
            fontSize: 56,
            lineHeight: 1,
            color: COLORS.accent,
            alignSelf: "center",
            opacity: appear,
          }}
        >
          ↓
        </div>
      )}
    </>
  );
};

// Цепочка действий: элементы появляются по очереди, стрелки показывают направление.
export const FlowCard: React.FC<{
  readonly title: string;
  readonly items: readonly string[];
}> = ({ title, items }) => {
  return (
    <CardShell title={title}>
      <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
        {items.map((label, index) => (
          <FlowItem
            key={label}
            label={label}
            index={index}
            last={index === items.length - 1}
          />
        ))}
      </div>
    </CardShell>
  );
};
