import React from "react";
import { Composition, registerRoot } from "remotion";
import { Card } from "./Cards";

const Root: React.FC = () =>
  React.createElement(Composition, {
    id: "Card",
    component: Card,
    width: 1920,
    height: 1080,
    fps: 30,
    durationInFrames: 1,
    defaultProps: { bg: "cream", big: "" },
  });
registerRoot(Root);
