import React from "react";
import { AbsoluteFill, OffthreadVideo, staticFile } from "remotion";

// Силуэт людей (видео с прозрачным фоном, собрано из public/ultra-matte.mp4)
// поверх текста: буквы оказываются позади людей. Ставить в дереве сразу после
// текста, который должен уйти за человека; offset = кадр, с которого начинается Sequence.
export const UltraOccluder: React.FC<{ offset: number }> = ({ offset }) => (
  <AbsoluteFill>
    <OffthreadVideo
      src={staticFile("ultra-person.webm")}
      startFrom={offset}
      transparent
      muted
      style={{ width: "100%", height: "100%", objectFit: "cover" }}
    />
  </AbsoluteFill>
);
