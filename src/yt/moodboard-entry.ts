import React from "react";
import { Composition, registerRoot } from "remotion";
import { Moodboard } from "./Moodboard";

const Root: React.FC = () =>
  React.createElement(Composition, {
    id: "Moodboard",
    component: Moodboard,
    width: 1920,
    height: 1080,
    fps: 30,
    durationInFrames: 1,
    defaultProps: { kind: "1" },
  });

registerRoot(Root);
