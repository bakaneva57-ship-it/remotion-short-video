import React from "react";
import {
  interpolate,
  Sequence,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { CaptionGroup } from "./captionGroups";

// Границы безопасной зоны Instagram (px при 1080x1920): сверху и снизу интерфейс закрывает кадр,
// справа колонка кнопок. Субтитры держим внутри: x от 60 до 960, y до нижней границы.
const SAFE_LEFT = 60;
const SAFE_WIDTH = 900;
// Центр строки субтитров: на весь экран (под подбородком) и при разрезе (внизу верхней половины)
const Y_FULLSCREEN = 1390;
const Y_SPLIT = 880;

// Для каждой следующей группы свой вылет, положение и наклон: субтитры "гуляют" по нижней части кадра.
const ENTRANCES = [
  { x: 0, y: 50 },
  { x: -70, y: 0 },
  { x: 70, y: 0 },
] as const;
const SHIFT_X = [0, -50, 40, -30, 55] as const;
const SHIFT_Y = [0, -35, 25, -15, 30] as const;
const TILT = [-1.5, 1.5, -1, 1] as const;

const GroupView: React.FC<{
  readonly group: CaptionGroup;
  readonly index: number;
  readonly split: number;
  readonly fontFamily: string;
  readonly fontWeight: number;
  readonly fontSize: number;
}> = ({ group, index, split, fontFamily, fontWeight, fontSize }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const nowMs = group.startMs + (frame / fps) * 1000;
  const enter = spring({ frame, fps, config: { damping: 15, stiffness: 240 } });
  const exit = interpolate(frame, [durationInFrames - 4, durationInFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const entrance = ENTRANCES[index % ENTRANCES.length];
  // При разрезе строка стоит ровно, на весь экран гуляет по сторонам
  const wander = 1 - split;
  const x = SHIFT_X[index % SHIFT_X.length] * wander + entrance.x * (1 - enter);
  const y =
    interpolate(split, [0, 1], [Y_FULLSCREEN, Y_SPLIT]) +
    SHIFT_Y[index % SHIFT_Y.length] * wander +
    entrance.y * (1 - enter);
  const rotate = TILT[index % TILT.length] * wander;
  // На светлом фоне верхней половины буквы тёмные, поверх видео белые
  const onStage = split > 0.5;

  return (
    <div
      style={{
        position: "absolute",
        left: SAFE_LEFT,
        width: SAFE_WIDTH,
        top: y,
        transform: `translate(${x}px, -50%) rotate(${rotate}deg)`,
        textAlign: "center",
        fontFamily,
        fontWeight,
        fontSize,
        lineHeight: 1.12,
        letterSpacing: "-0.01em",
        color: onStage ? "var(--sub-stage-text)" : "#ffffff",
        textShadow: onStage
          ? "var(--sub-stage-shadow)"
          : "0 3px 16px rgba(0,0,0,0.65), 0 1px 3px rgba(0,0,0,0.85)",
        opacity: Math.min(enter, exit),
      }}
    >
      {group.words.map((word, wordIndex) => {
        const active = nowMs >= word.fromMs && nowMs < word.toMs;
        return (
          <span
            key={wordIndex}
            style={{
              display: "inline-block",
              marginRight: wordIndex < group.words.length - 1 ? "0.28em" : 0,
              color: active
                ? onStage
                  ? "var(--sub-stage-hl)"
                  : "var(--sub-hl)"
                : "inherit",
            }}
          >
            {word.text}
          </span>
        );
      })}
    </div>
  );
};

// Новые субтитры: короткие группы по 3 слова, мельче, ниже лица, с вылетом с разных сторон.
export const CaptionsV2: React.FC<{
  readonly groups: readonly CaptionGroup[];
  readonly split: number;
  readonly fontFamily: string;
  readonly fontWeight: number;
  readonly fontSize: number;
}> = ({ groups, split, fontFamily, fontWeight, fontSize }) => {
  const { fps } = useVideoConfig();

  return (
    <>
      {groups.map((group, index) => (
        <Sequence
          key={index}
          from={Math.round((group.startMs / 1000) * fps)}
          durationInFrames={Math.max(
            1,
            Math.round(((group.endMs - group.startMs) / 1000) * fps),
          )}
          layout="none"
        >
          <GroupView
            group={group}
            index={index}
            split={split}
            fontFamily={fontFamily}
            fontWeight={fontWeight}
            fontSize={fontSize}
          />
        </Sequence>
      ))}
    </>
  );
};
