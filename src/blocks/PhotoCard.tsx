import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS } from "../tokens/layout";
import { useTheme } from "../tokens/theme";
import { useAppear, useExit } from "./useAppear";

const WIDTH = 1000;
const HEIGHT = 640;

// Фото (сток или своё) в рамке темы с медленным наездом и короткой подписью (1-2 слова).
export const PhotoCard: React.FC<{
  readonly image: string;
  readonly chip: string;
}> = ({ image, chip }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const theme = useTheme();
  const appear = useAppear(0);
  const chipAppear = useAppear(10);
  const exit = useExit();
  const zoom = interpolate(frame, [0, durationInFrames], [1.02, 1.14], {
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        opacity: Math.min(appear, exit),
        fontFamily: "var(--font-body)",
        fontWeight: "var(--weight)" as React.CSSProperties["fontWeight"],
      }}
    >
      <div
        style={{
          position: "relative",
          width: WIDTH,
          height: HEIGHT,
          transform: `translateY(${(1 - appear) * 70}px) scale(${0.94 + 0.06 * appear}) rotate(${theme.tilt / 2}deg)`,
        }}
      >
        <div
          style={{
            width: "100%",
            height: "100%",
            borderRadius: 44,
            overflow: "hidden",
            border: "var(--img-border)",
            boxShadow: "var(--shadow)",
          }}
        >
          <Img
            src={staticFile(image)}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
              transform: `scale(${zoom})`,
            }}
          />
        </div>
        <div
          style={{
            position: "absolute",
            left: 36,
            bottom: -30,
            padding: "14px 40px",
            borderRadius: 999,
            fontSize: 54,
            color: COLORS.onAccent,
            backgroundColor: COLORS.accent,
            boxShadow: "var(--shadow)",
            opacity: chipAppear,
            transform: `translateY(${(1 - chipAppear) * 30}px)`,
          }}
        >
          {chip}
        </div>
      </div>
    </AbsoluteFill>
  );
};
