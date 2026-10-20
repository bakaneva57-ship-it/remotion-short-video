import React from "react";
import { COLORS } from "../tokens/layout";
import { CardShell } from "./CardShell";
import { useAppear } from "./useAppear";

// Крупное число с подписью; число можно зачеркнуть красной линией.
export const StatCard: React.FC<{
  readonly title: string;
  readonly value: string;
  readonly label: string;
  readonly strike?: boolean;
}> = ({ title, value, label, strike = false }) => {
  const strikeProgress = useAppear(22);

  return (
    <CardShell title={title}>
      <div style={{ position: "relative", display: "inline-block" }}>
        <div
          style={{
            fontSize: 140,
            lineHeight: 1,
            whiteSpace: "nowrap",
            letterSpacing: "-0.01em",
            color: strike ? COLORS.muted : COLORS.text,
          }}
        >
          {value}
        </div>
        {strike ? (
          <div
            style={{
              position: "absolute",
              left: 0,
              top: "52%",
              height: 14,
              width: `${strikeProgress * 100}%`,
              borderRadius: 7,
              backgroundColor: COLORS.danger,
            }}
          />
        ) : null}
      </div>
      <div style={{ fontSize: 52, color: COLORS.muted, marginTop: 24 }}>
        {label}
      </div>
    </CardShell>
  );
};
