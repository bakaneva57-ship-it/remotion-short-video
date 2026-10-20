import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS } from "../tokens/layout";
import { ShellKind, useTheme } from "../tokens/theme";
import { useExit } from "./useAppear";

// Угловые рамки в стиле HUD (тема "dark")
const BRACKETS: readonly { name: string; style: React.CSSProperties }[] = [
  { name: "tl", style: { top: -14, left: -14, borderTopWidth: 6, borderLeftWidth: 6 } },
  { name: "tr", style: { top: -14, right: -14, borderTopWidth: 6, borderRightWidth: 6 } },
  { name: "bl", style: { bottom: -14, left: -14, borderBottomWidth: 6, borderLeftWidth: 6 } },
  { name: "br", style: { bottom: -14, right: -14, borderBottomWidth: 6, borderRightWidth: 6 } },
];

const HANDLES: readonly React.CSSProperties[] = [
  { top: -13, left: -13 },
  { top: -13, right: -13 },
  { bottom: -13, left: -13 },
  { bottom: -13, right: -13 },
];

const Frame: React.FC<{ readonly kind: ShellKind }> = ({ kind }) => {
  if (kind === "hud") {
    return (
      <>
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
      </>
    );
  }

  if (kind === "selection") {
    // Рамка выделения как в Figma: тонкая линия и квадратики по углам
    return (
      <div
        style={{
          position: "absolute",
          inset: -18,
          border: `3px solid ${COLORS.accent}`,
          transform: "rotate(-1deg)",
          pointerEvents: "none",
        }}
      >
        {HANDLES.map((style, index) => (
          <div
            key={index}
            style={{
              position: "absolute",
              width: 22,
              height: 22,
              backgroundColor: "#ffffff",
              border: `3px solid ${COLORS.accent}`,
              ...style,
            }}
          />
        ))}
      </div>
    );
  }

  return null;
};

// Оболочка карточки: плавное появление, затухание в конце сцены, оформление по теме.
// Использовать внутри <Sequence>: durationInFrames там равен длине сцены.
export const CardShell: React.FC<{
  readonly title?: string;
  readonly width?: number;
  readonly children: React.ReactNode;
}> = ({ title, width = 820, children }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const theme = useTheme();

  const enter = spring({ frame, fps, config: { damping: 18, stiffness: 140 } });
  const exit = useExit();
  const rotate = interpolate(enter, [0, 1], [theme.tilt * 3, theme.tilt]);

  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
      <div
        style={{
          position: "relative",
          width,
          padding: "56px 64px",
          borderRadius: "var(--radius)",
          backgroundColor: COLORS.card,
          border: `2px solid ${COLORS.cardBorder}`,
          boxShadow: "var(--shadow)",
          backdropFilter: "blur(24px)",
          fontFamily: "var(--font-body)",
          fontWeight: "var(--weight)" as React.CSSProperties["fontWeight"],
          color: COLORS.text,
          opacity: Math.min(enter, exit),
          transform: `translateY(${interpolate(enter, [0, 1], [60, 0])}px) scale(${interpolate(enter, [0, 1], [0.92, 1])}) rotate(${rotate}deg)`,
        }}
      >
        <Frame kind={theme.shell} />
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
