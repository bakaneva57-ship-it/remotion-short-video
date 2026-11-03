import React from "react";
import { Composition } from "remotion";
import { TalkCard, TalkCardProps } from "./TalkCard";

// Карточки для длинного видео: 1920×1080, фон прозрачный (рендерим ProRes 4444).
export const TalkRoot: React.FC = () => (
  <Composition
    id="TalkCard"
    component={TalkCard}
    width={1920}
    height={1080}
    fps={30}
    durationInFrames={150}
    defaultProps={{ kind: "stat", title: "Тест", value: "1", dur: 5 } satisfies TalkCardProps}
    calculateMetadata={({ props }) => ({ durationInFrames: Math.round(props.dur * 30) })}
  />
);
