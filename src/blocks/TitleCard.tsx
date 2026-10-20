import React from "react";
import { COLORS } from "../tokens/layout";
import { CardShell } from "./CardShell";
import { useAppear } from "./useAppear";

// Крупный заголовок с короткой строкой пояснения.
export const TitleCard: React.FC<{
  readonly title: string;
  readonly subtitle?: string;
}> = ({ title, subtitle }) => {
  const bar = useAppear(4);
  const sub = useAppear(10);

  return (
    <CardShell>
      <div
        style={{
          width: 120 * bar,
          height: 10,
          borderRadius: 5,
          backgroundColor: COLORS.accent,
          marginBottom: 36,
        }}
      />
      <div style={{ fontSize: 96, lineHeight: 1.05, letterSpacing: "-0.01em" }}>
        {title}
      </div>
      {subtitle ? (
        <div
          style={{
            fontSize: 50,
            color: COLORS.muted,
            marginTop: 28,
            opacity: sub,
            transform: `translateY(${(1 - sub) * 24}px)`,
          }}
        >
          {subtitle}
        </div>
      ) : null}
    </CardShell>
  );
};
