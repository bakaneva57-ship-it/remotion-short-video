import { makeTransform, scale, translateY } from "@remotion/animation-utils";
import { TikTokPage } from "@remotion/captions";
import { fitText } from "@remotion/layout-utils";
import React from "react";
import {
  AbsoluteFill,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { CaptionFont } from "../load-font";
import { SUBTITLE_HEIGHT } from "../tokens/layout";

const fontFamily = CaptionFont;

const container: React.CSSProperties = {
  justifyContent: "center",
  alignItems: "center",
  top: undefined,
  height: SUBTITLE_HEIGHT,
};

const DESIRED_FONT_SIZE = 120;
// Подсветка слова берёт цвет акцента выбранной темы
const HIGHLIGHT_COLOR = "var(--accent)";
// -1% от размера шрифта, как "-1" в трекинге Figma
const LETTER_SPACING = "-0.01em";

export const Page: React.FC<{
  readonly enterProgress: number;
  readonly page: TikTokPage;
  // Расстояние от нижнего края кадра до нижней границы плашки субтитров
  readonly bottom: number;
}> = ({ enterProgress, page, bottom }) => {
  const frame = useCurrentFrame();
  const { width, fps } = useVideoConfig();
  const timeInMs = (frame / fps) * 1000;

  const fittedText = fitText({
    fontFamily,
    fontWeight: 700,
    letterSpacing: LETTER_SPACING,
    text: page.text,
    withinWidth: width * 0.9,
    textTransform: "uppercase",
  });

  const fontSize = Math.min(DESIRED_FONT_SIZE, fittedText.fontSize);

  return (
    <AbsoluteFill style={{ ...container, bottom }}>
      <div
        style={{
          fontSize,
          color: "white",
          WebkitTextStroke: "16px black",
          paintOrder: "stroke",
          transform: makeTransform([
            scale(interpolate(enterProgress, [0, 1], [0.8, 1])),
            translateY(interpolate(enterProgress, [0, 1], [50, 0])),
          ]),
          fontFamily,
          fontWeight: 700,
          letterSpacing: LETTER_SPACING,
          textTransform: "uppercase",
        }}
      >
        <span
          style={{
            transform: makeTransform([
              scale(interpolate(enterProgress, [0, 1], [0.8, 1])),
              translateY(interpolate(enterProgress, [0, 1], [50, 0])),
            ]),
          }}
        >
          {page.tokens.map((t, index) => {
            const startRelativeToSequence = t.fromMs - page.startMs;
            const endRelativeToSequence = t.toMs - page.startMs;

            const active =
              startRelativeToSequence <= timeInMs &&
              endRelativeToSequence > timeInMs;

            return (
              <span
                key={`${t.fromMs}-${index}`}
                style={{
                  display: "inline",
                  whiteSpace: "pre",
                  color: active ? HIGHLIGHT_COLOR : "white",
                }}
              >
                {t.text}
              </span>
            );
          })}
        </span>
      </div>
    </AbsoluteFill>
  );
};
