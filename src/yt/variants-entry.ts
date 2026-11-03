import React from "react";
import { Composition, registerRoot } from "remotion";
import { Variants } from "./Variants";

const Root: React.FC = () =>
  React.createElement(Composition, {
    id: "YtVariants",
    component: Variants,
    width: 1920,
    height: 1080,
    fps: 30,
    durationInFrames: 1,
    defaultProps: { bg: "dots", font: "druk" },
  });

registerRoot(Root);
