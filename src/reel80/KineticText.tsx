import React from "react";
import {
  interpolate,
  Sequence,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Phrase, PhraseWord } from "./phrases";

// Цвет можно переопределить CSS-переменными родителя (--r80-text, --r80-text-active, --r80-glow)
const CREAM = "var(--r80-text, #f6ead7)";
const CREAM_BRIGHT = "var(--r80-text-active, #fffaf0)";
// Положение блока текста: над зоной вставок, под лицом, внутри безопасной зоны Instagram (до y 1248)
const TEXT_TOP = 940;
const JITTER = [0, -9, 6, -4] as const;

const Word: React.FC<{
  readonly word: PhraseWord;
  readonly delayFrames: number;
  readonly nowMs: number;
  readonly big: boolean;
  readonly index: number;
  readonly last: boolean;
}> = ({ word, delayFrames, nowMs, big, index, last }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = frame - delayFrames;
  const appear = spring({ frame: local, fps, config: { damping: 15, stiffness: 190 } });
  const active = nowMs >= word.fromMs && nowMs < word.toMs;
  const glow = active ? 0.55 : big ? 0.3 : 0.18;

  return (
    <span
      style={{
        display: "inline-block",
        marginRight: last ? 0 : "0.26em",
        opacity: local < 0 ? 0 : Math.min(1, appear * 1.25),
        transform: `translateY(${(1 - appear) * 34 + (big ? JITTER[index % JITTER.length] : 0)}px) scale(${0.94 + 0.06 * appear})`,
        filter: `blur(${(1 - appear) * 10}px)`,
        color: active ? CREAM_BRIGHT : CREAM,
        textShadow: `0 0 ${active ? 26 : 18}px rgba(var(--r80-glow, 255, 214, 160), ${glow}), 0 2px 14px rgba(0, 0, 0, 0.55)`,
      }}
    >
      {word.text}
    </span>
  );
};

export type TextTop = number | ((seconds: number, blockHeight: number) => number);

const PhraseView: React.FC<{ readonly phrase: Phrase; readonly top: TextTop; readonly scale: number }> = ({
  phrase,
  top,
  scale,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const nowMs = phrase.startMs + (frame / fps) * 1000;
  const exit = interpolate(frame, [durationInFrames - 7, durationInFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const delay = (word: PhraseWord) => ((word.fromMs - phrase.startMs) / 1000) * fps;
  // Высота блока текста (две строки или одна крупная); по ней положение подбирается относительно лица
  const blockHeight = (phrase.small.length > 0 ? 54 * 1.08 + 4 + 100 * 1.08 : 112 * 1.08) * scale;
  const topPx = typeof top === "function" ? top(nowMs / 1000, blockHeight) : top;

  return (
    <div
      style={{
        position: "absolute",
        left: 65,
        width: 950,
        top: topPx,
        textAlign: "center",
        fontFamily: "var(--r80-font)",
        lineHeight: 1.08,
        opacity: exit,
        transform: `translateY(${(1 - exit) * -14}px)`,
      }}
    >
      {phrase.small.length > 0 ? (
        <div style={{ fontSize: 54 * scale, fontWeight: 500, letterSpacing: "-0.01em" }}>
          {phrase.small.map((word, i) => (
            <Word
              key={i}
              word={word}
              delayFrames={delay(word)}
              nowMs={nowMs}
              big={false}
              index={i}
              last={i === phrase.small.length - 1}
            />
          ))}
        </div>
      ) : null}
      <div
        style={{
          fontSize: (phrase.small.length > 0 ? 100 : 112) * scale,
          fontWeight: 700,
          letterSpacing: "-0.025em",
          marginTop: 4,
        }}
      >
        {phrase.big.map((word, i) => (
          <Word
            key={i}
            word={word}
            delayFrames={delay(word)}
            nowMs={nowMs}
            big
            index={i}
            last={i === phrase.big.length - 1}
          />
        ))}
      </div>
    </div>
  );
};

// Текст по словам прямо поверх говорящего (вместо обычных субтитров): два уровня размера, мягкое свечение,
// слово, которое говорят сейчас, светится сильнее.
export const KineticText: React.FC<{
  readonly phrases: readonly Phrase[];
  readonly top?: TextTop;
  readonly scale?: number;
}> = ({ phrases, top = TEXT_TOP, scale = 1 }) => {
  const { fps } = useVideoConfig();

  return (
    <>
      {phrases.map((phrase, index) => (
        <Sequence
          key={index}
          from={Math.round((phrase.startMs / 1000) * fps)}
          durationInFrames={Math.max(
            1,
            Math.round(((phrase.endMs - phrase.startMs) / 1000) * fps),
          )}
          layout="none"
        >
          <PhraseView phrase={phrase} top={top} scale={scale} />
        </Sequence>
      ))}
    </>
  );
};
