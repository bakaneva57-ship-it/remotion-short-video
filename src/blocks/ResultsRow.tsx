import React from "react";
import {
  Easing,
  Img,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { COLORS } from "../tokens/layout";
import { CardShell } from "./CardShell";
import { formatViews } from "./format";
import { useAppear } from "./useAppear";

export type Result = { readonly image: string; readonly views: number };

const FOCUS_AT_FRAME = 24;
const COUNT_FRAMES = 30;

const ResultItem: React.FC<{
  readonly result: Result;
  readonly index: number;
  readonly winner: boolean;
}> = ({ result, index, winner }) => {
  const frame = useCurrentFrame();
  const appear = useAppear(index * 4);
  const focus = interpolate(frame, [FOCUS_AT_FRAME, FOCUS_AT_FRAME + 10], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const scale = winner ? 1 + 0.1 * focus : 1;
  const opacity = winner ? 1 : 1 - 0.55 * focus;

  return (
    <div
      style={{
        width: 199,
        height: 352,
        borderRadius: 26,
        overflow: "hidden",
        flexShrink: 0,
        border: `4px solid ${winner && focus > 0.5 ? COLORS.accent : COLORS.cardBorder}`,
        boxShadow: winner ? `0 0 ${60 * focus}px color-mix(in srgb, var(--accent) ${Math.round(55 * focus)}%, transparent)` : "none",
        opacity: appear * opacity,
        transform: `translateY(${(1 - appear) * 50}px) scale(${scale})`,
      }}
    >
      <Img
        src={staticFile(result.image)}
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
      />
    </div>
  );
};

// Ряд скриншотов с результатами: победитель выделяется, счётчик растёт до его числа.
export const ResultsRow: React.FC<{
  readonly title: string;
  readonly results: readonly Result[];
  readonly winnerIndex: number;
}> = ({ title, results, winnerIndex }) => {
  const frame = useCurrentFrame();
  const winner = results[winnerIndex];
  const startValue = Math.min(...results.map((r) => r.views));
  const value = interpolate(
    frame,
    [FOCUS_AT_FRAME, FOCUS_AT_FRAME + COUNT_FRAMES],
    [startValue, winner.views],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    },
  );

  return (
    <CardShell title={title} width={980}>
      <div style={{ display: "flex", justifyContent: "space-between" }}>
        {results.map((result, index) => (
          <ResultItem
            key={index}
            result={result}
            index={index}
            winner={index === winnerIndex}
          />
        ))}
      </div>
      <div style={{ display: "flex", alignItems: "baseline", gap: 24, marginTop: 40 }}>
        <div style={{ fontSize: 150, lineHeight: 1, letterSpacing: "-0.01em", color: COLORS.accent }}>
          {formatViews(value)}
        </div>
        <div style={{ fontSize: 48, color: COLORS.muted }}>просмотров</div>
      </div>
    </CardShell>
  );
};
