import React from "react";
import { AbsoluteFill, Sequence, useVideoConfig } from "remotion";
import { ChargeCard } from "../blocks/ChargeCard";
import { ChoiceCard } from "../blocks/ChoiceCard";
import { TimerCard } from "../blocks/TimerCard";
import { COLORS, FRAME, TOP_HEIGHT } from "../tokens/layout";

type Scene = {
  readonly fromSec: number;
  readonly toSec: number;
  readonly render: () => React.ReactNode;
};

// План сцен для ролика: что показываем сверху и когда (по расшифровке речи).
const SCENES: readonly Scene[] = [
  {
    fromSec: 0.2,
    toSec: 4.7,
    render: () => (
      <TimerCard title="Выступление на английском" value="20" unit="минут до выхода" />
    ),
  },
  {
    fromSec: 5.6,
    toSec: 15.8,
    render: () => (
      <ChoiceCard
        title="Какой образ выбрать?"
        options={["Образ 1", "Образ 2", "Образ 3"]}
      />
    ),
  },
  {
    fromSec: 16.4,
    toSec: 20.2,
    render: () => <ChargeCard title="Телефон" label="Ставлю на зарядку" />,
  },
];

export const TopStage: React.FC = () => {
  const { fps } = useVideoConfig();

  return (
    <AbsoluteFill
      style={{
        height: TOP_HEIGHT,
        width: FRAME.width,
        background: `radial-gradient(120% 90% at 50% 0%, #1a2030 0%, ${COLORS.background} 70%)`,
      }}
    >
      {SCENES.map((scene) => (
        <Sequence
          key={scene.fromSec}
          from={Math.round(scene.fromSec * fps)}
          durationInFrames={Math.round((scene.toSec - scene.fromSec) * fps)}
        >
          {scene.render()}
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
