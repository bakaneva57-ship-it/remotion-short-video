import React from "react";
import { COLORS } from "../tokens/layout";
import { CardShell } from "./CardShell";
import { useAppear } from "./useAppear";

// Шаг инструкции: номер, название, подсказка и полоска прогресса по шагам.
export const StepCard: React.FC<{
  readonly step: number;
  readonly total: number;
  readonly title: string;
  readonly hint?: string;
}> = ({ step, total, title, hint }) => {
  const badge = useAppear(2);
  const text = useAppear(8);

  return (
    <CardShell>
      <div style={{ display: "flex", alignItems: "center", gap: 36 }}>
        <div
          style={{
            width: 130,
            height: 130,
            flexShrink: 0,
            borderRadius: 65,
            backgroundColor: COLORS.accent,
            color: COLORS.onAccent,
            fontSize: 84,
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
            transform: `scale(${badge})`,
          }}
        >
          {step}
        </div>
        <div
          style={{
            fontSize: 72,
            lineHeight: 1.08,
            opacity: text,
            transform: `translateX(${(1 - text) * 40}px)`,
          }}
        >
          {title}
        </div>
      </div>
      {hint ? (
        <div style={{ fontSize: 46, color: COLORS.muted, marginTop: 36, opacity: text }}>
          {hint}
        </div>
      ) : null}
      <div style={{ display: "flex", gap: 14, marginTop: 44 }}>
        {Array.from({ length: total }, (_, i) => (
          <div
            key={i}
            style={{
              flex: 1,
              height: 12,
              borderRadius: 6,
              backgroundColor: i < step ? COLORS.accent : COLORS.cardBorder,
            }}
          />
        ))}
      </div>
    </CardShell>
  );
};
