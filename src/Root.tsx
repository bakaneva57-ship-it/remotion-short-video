import { Composition, Folder, staticFile } from "remotion";
import {
  CaptionedVideo,
  calculateCaptionedVideoMetadata,
  captionedVideoSchema,
} from "./CaptionedVideo";
import { PlanId } from "./scenes/plans";
import { ThemeName } from "./tokens/theme";
import { LayoutName } from "./tokens/layout";

// Each <Composition> is an entry in the sidebar!

// Основные ролики: тёмная тема и разрез экрана (прежний вид, который понравился).
const VIDEOS: readonly { id: string; file: string; plan: PlanId }[] = [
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
const EXPERIMENT_LAYOUTS: readonly LayoutName[] = ["split", "overlay", "intro"];

const buildExperiments = (): React.ReactNode[] => {
  const items: React.ReactNode[] = [];
  for (const video of EXPERIMENT_VIDEOS) {
    for (const theme of EXPERIMENT_THEMES) {
      for (const layout of EXPERIMENT_LAYOUTS) {
        const id = `${video.key}-${theme}-${layout}`;
        items.push(
          <Composition
            key={id}
            id={id}
            component={CaptionedVideo}
            calculateMetadata={calculateCaptionedVideoMetadata}
            schema={captionedVideoSchema}
            width={1080}
            height={1920}
            defaultProps={{ src: staticFile(video.file), plan: video.plan, theme, layout }}
          />,
        );
      }
    }
  }
  return items;
};

export const RemotionRoot: React.FC = () => {
  const experiments = buildExperiments();

  return (
    <>
      {VIDEOS.map((video) => (
        <Composition
          key={video.id}
          id={video.id}
          component={CaptionedVideo}
          calculateMetadata={calculateCaptionedVideoMetadata}
          schema={captionedVideoSchema}
          width={1080}
          height={1920}
          defaultProps={{
            src: staticFile(video.file),
            plan: video.plan,
            theme: "dark" as const,
            layout: "split" as const,
          }}
        />
      ))}
      <Folder name="Experiments-style">{experiments}</Folder>
    </>
  );
};
