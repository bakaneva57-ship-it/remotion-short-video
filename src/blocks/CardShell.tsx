import React from "react";
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { CaptionFont } from "../load-font";
import { COLORS } from "../tokens/layout";

const EXIT_FRAMES = 8;

// Угловые рамки в стиле HUD
const BRACKETS: readonly { name: string; style: React.CSSProperties }[] = [
  { name: "tl", style: { top: -14, left: -14, borderTopWidth: 6, borderLeftWidth: 6 } },
  { name: "tr", style: { top: -14, right: -14, borderTopWidth: 6, borderRightWidth: 6 } },
  { name: "bl", style: { bottom: -14, left: -14, borderBottomWidth: 6, borderLeftWidth: 6 } },
  { name: "br", style: { bottom: -14, right: -14, borderBottomWidth: 6, borderRightWidth: 6 } },
];

// Оболочка карточки: плавное появление, затухание в конце сцены, стеклянный фон.
// Использовать внутри <Sequence>: durationInFrames там равен длине сцены.
export const CardShell: React.FC<{
  readonly title?: string;
  readonly width?: number;
  readonly children: React.ReactNode;
}> = ({ title, width = 820, children }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const enter = spring({ frame, fps, config: { damping: 18, stiffness: 140 } });
  const exit = interpolate(
    frame,
    [durationInFrames - EXIT_FRAMES, durationInFrames],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );

  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
      <div
        style={{
          position: "relative",
          width,
          padding: "56px 64px",
          borderRadius: 48,
          backgroundColor: COLORS.card,
          border: `2px solid ${COLORS.cardBorder}`,
          boxShadow: "0 40px 120px rgba(0, 0, 0, 0.5)",
          fontFamily: CaptionFont,
          color: COLORS.text,
          opacity: Math.min(enter, exit),
          transform: `translateY(${interpolate(enter, [0, 1], [60, 0])}px) scale(${interpolate(enter, [0, 1], [0.92, 1])})`,
        }}
      >
        {BRACKETS.map((b) => (
          <div
            key={b.name}
            style={{
              position: "absolute",
              width: 44,
              height: 44,
              borderColor: COLORS.accent,
              borderStyle: "solid",
              borderWidth: 0,
              ...b.style,
            }}
          />
        ))}
        {title ? (
          <div
            style={{
              fontSize: 38,
              letterSpacing: "0.02em",
              color: COLORS.muted,
              marginBottom: 36,
            }}
          >
            {title}
          </div>
        ) : null}
        {children}
      </div>
    </AbsoluteFill>
  );
};
