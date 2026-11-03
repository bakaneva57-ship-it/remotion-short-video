import React from "react";
import { Composition, registerRoot } from "remotion";
import { Overlay, Props } from "./Overlay";
import { Overlay2 } from "./Overlay2";
import { Overlay3 } from "./Overlay3";

const fallback = { t: {}, end: 0 };
const mk = (keys: string[]) => ({ ev: Object.fromEntries(keys.map((k) => [k, fallback])), total: 1 });
const meta = ({ props }: { props: unknown }) => ({
  durationInFrames: Math.ceil((props as { total: number }).total * 30),
});

const Root: React.FC = () =>
  React.createElement(
    React.Fragment,
    null,
    React.createElement(Composition, {
      id: "YtOverlay",
      component: Overlay as React.FC<Props>,
      width: 1920,
      height: 1080,
      fps: 30,
      durationInFrames: 30,
      defaultProps: mk(["hook", "button", "broken", "name", "before", "now", "thesis"]) as Props & { total: number },
      calculateMetadata: meta,
    }),
    React.createElement(Composition, {
      id: "YtOverlay2",
      component: Overlay2 as React.FC<Props>,
      width: 1920,
      height: 1080,
      fps: 30,
      durationInFrames: 30,
      defaultProps: mk(["nuance", "copy", "flow", "first", "bad", "fix"]) as Props & { total: number },
      calculateMetadata: meta,
    }),
    React.createElement(Composition, {
      id: "YtOverlay3",
      component: Overlay3 as React.FC<Props>,
      width: 1920,
      height: 1080,
      fps: 30,
      durationInFrames: 30,
      defaultProps: mk(["r1", "r2", "r3", "r4", "r5"]) as Props & { total: number },
      calculateMetadata: meta,
    }),
  );

registerRoot(Root);
