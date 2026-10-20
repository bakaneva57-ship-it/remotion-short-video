import { Composition, Folder, staticFile } from "remotion";
import {
  CaptionedVideo,
  calculateCaptionedVideoMetadata,
  captionedVideoSchema,
} from "./CaptionedVideo";
import { PlanId } from "./scenes/plans";
import { LayoutName } from "./tokens/layout";
import { ThemeName } from "./tokens/theme";

// Each <Composition> is an entry in the sidebar!

type VideoEntry = { id: string; file: string; plan: PlanId };

// Основные ролики: тёмная тема, раскладка "mix" (лицо на весь экран, на время вставок разрез).
const VIDEOS: readonly VideoEntry[] = [
  { id: "CaptionedVideo", file: "video.mp4", plan: "video1" },
  { id: "CaptionedVideo2", file: "video2.mp4", plan: "video2" },
  { id: "Slezy-8343", file: "s8343.mp4", plan: "s8343" },
  { id: "Slezy-8344", file: "s8344.mp4", plan: "s8344" },
  { id: "Slezy-8345", file: "s8345.mp4", plan: "s8345" },
  { id: "Slezy-8347", file: "s8347.mp4", plan: "s8347" },
  { id: "Slezy-8348", file: "s8348.mp4", plan: "s8348" },
  { id: "Slezy-8349", file: "s8349.mp4", plan: "s8349" },
];

// Эксперименты со стилем: новые темы и раскладки на двух роликах для сравнения.
const EXPERIMENT_VIDEOS: readonly { key: string; file: string; plan: PlanId }[] = [
  { key: "8343", file: "s8343.mp4", plan: "s8343" },
  { key: "8348", file: "s8348.mp4", plan: "s8348" },
];
const EXPERIMENT_THEMES: readonly ThemeName[] = ["sticker", "glass"];
const EXPERIMENT_LAYOUTS: readonly LayoutName[] = ["mix", "split", "overlay", "intro"];

const makeComposition = (
  id: string,
  file: string,
  plan: PlanId,
  theme: ThemeName,
  layout: LayoutName,
): React.ReactNode => (
  <Composition
    key={id}
    id={id}
    component={CaptionedVideo}
    calculateMetadata={calculateCaptionedVideoMetadata}
    schema={captionedVideoSchema}
    width={1080}
    height={1920}
    defaultProps={{ src: staticFile(file), plan, theme, layout }}
  />
);

const buildMain = (): React.ReactNode[] =>
  VIDEOS.map((video) => makeComposition(video.id, video.file, video.plan, "dark", "mix"));

const buildClassic = (): React.ReactNode[] =>
  VIDEOS.map((video) =>
    makeComposition(`Classic-${video.id}`, video.file, video.plan, "dark", "split"),
  );

const buildExperiments = (): React.ReactNode[] => {
  const items: React.ReactNode[] = [];
  for (const video of EXPERIMENT_VIDEOS) {
    for (const theme of EXPERIMENT_THEMES) {
      for (const layout of EXPERIMENT_LAYOUTS) {
        items.push(
          makeComposition(
            `${video.key}-${theme}-${layout}`,
            video.file,
            video.plan,
            theme,
            layout,
          ),
        );
      }
    }
  }
  return items;
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {buildMain()}
      <Folder name="Classic-split">{buildClassic()}</Folder>
      <Folder name="Experiments-style">{buildExperiments()}</Folder>
    </>
  );
};
