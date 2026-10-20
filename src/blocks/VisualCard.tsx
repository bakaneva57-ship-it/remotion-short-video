import React from "react";
import { AbsoluteFill } from "remotion";
import { COLORS } from "../tokens/layout";
import { LottieEmoji } from "./LottieEmoji";
import { useAppear, useExit } from "./useAppear";

// Картинка вместо текста: крупный анимированный эмодзи на цветном круге и короткая подпись.
export const VisualCard: React.FC<{
  readonly emoji: string;
  readonly label?: string;
}> = ({ emoji, label }) => {
  const blob = useAppear(0);
  const icon = useAppear(4);
  const text = useAppear(12);
  const exit = useExit();

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        flexDirection: "column",
        opacity: exit,
        fontFamily: "var(--font-body)",
        fontWeight: "var(--weight)" as React.CSSProperties["fontWeight"],
      }}
    >
      <div
        style={{
          position: "relative",
          width: 600,
          height: 600,
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
        }}
      >
        <div
          style={{
            position: "absolute",
            inset: 0,
            borderRadius: "50%",
            backgroundColor: COLORS.accentSoft,
            border: `4px solid ${COLORS.cardBorder}`,
            transform: `scale(${blob})`,
          }}
        />
        <div
          style={{
            transform: `scale(${0.4 + 0.6 * icon}) rotate(${(1 - icon) * -25}deg)`,
            opacity: icon,
          }}
        >
          <LottieEmoji name={emoji} size={470} />
        </div>
      </div>
      {label ? (
        <div
          style={{
            marginTop: 36,
            padding: "14px 44px",
            borderRadius: 999,
            fontSize: 64,
            color: COLORS.onAccent,
            backgroundColor: COLORS.accent,
            boxShadow: "var(--shadow)",
            opacity: text,
            transform: `translateY(${(1 - text) * 40}px)`,
          }}
        >
          {label}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
