// Корни отдельных точек входа ролика «Выступление» (src/yt): обложки, карточки, мудборды, оверлеи.
// Файлы *-entry.ts и index.ts остаются тонкими обёртками: на их имена ссылаются команды рендера.
import React from "react";
import { Composition } from "remotion";
import { Card, CardProps } from "./Cards";
import { Moodboard } from "./Moodboard";
import { Overlay, Props } from "./Overlay";
import { Overlay2 } from "./Overlay2";
import { Overlay3 } from "./Overlay3";
import { Variants } from "./Variants";

const FHD = { width: 1920, height: 1080, fps: 30 } as const;

export const VariantsRoot: React.FC = () => (
  <Composition id="YtVariants" component={Variants} {...FHD} durationInFrames={1} defaultProps={{ bg: "dots", font: "druk" }} />
);

export const CardsRoot: React.FC = () => (
  <Composition id="Card" component={Card} {...FHD} durationInFrames={1} defaultProps={{ bg: "cream", big: "" } as CardProps} />
);

export const MoodboardRoot: React.FC = () => (
  <Composition id="Moodboard" component={Moodboard} {...FHD} durationInFrames={1} defaultProps={{ kind: "1" }} />
);

type OverlayRootProps = Props & { total: number };
const fallback = { t: {}, end: 0 };
const mk = (keys: string[]): OverlayRootProps => ({
  ev: Object.fromEntries(keys.map((k) => [k, fallback])),
  total: 1,
});
const meta = ({ props }: { props: OverlayRootProps }) => ({ durationInFrames: Math.ceil(props.total * 30) });
const overlays: [string, React.FC<Props>, string[]][] = [
  ["YtOverlay", Overlay, ["hook", "button", "broken", "name", "before", "now", "thesis"]],
  ["YtOverlay2", Overlay2, ["nuance", "copy", "flow", "first", "bad", "fix"]],
  ["YtOverlay3", Overlay3, ["r1", "r2", "r3", "r4", "r5"]],
];

export const OverlaysRoot: React.FC = () => (
  <>
    {overlays.map(([id, component, keys]) => (
      <Composition
        key={id}
        id={id}
        component={component as React.FC<OverlayRootProps>}
        {...FHD}
        durationInFrames={30}
        defaultProps={mk(keys)}
        calculateMetadata={meta}
      />
    ))}
  </>
);
