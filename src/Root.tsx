import { Composition, Folder, staticFile } from "remotion";
import {
  CaptionedVideo,
  calculateCaptionedVideoMetadata,
  captionedVideoSchema,
} from "./CaptionedVideo";
import { FontKey } from "./fonts";
import { FontLab } from "./FontLab";
import { FontLab80 } from "./FontLab80";
import { calculateReel80Metadata, Reel80, reel80Schema } from "./reel80/Reel80";
import { ReelMemes } from "./reel80/ReelMemes";
import { PuppetDialog } from "./mult/PuppetDialog";
import { GUIDE3_FRAMES, PaperGuide3 } from "./mult/PaperGuide3";
import { GUIDE_FRAMES, PaperGuide } from "./mult/PaperGuide";
import { PaperDialog } from "./mult/PaperDialog";
import { PuppetDialog2 } from "./mult/PuppetDialog2";
import { VoxelDialog } from "./mult/VoxelDialog";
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

type Extras = { design?: "classic" | "v2"; subtitleFont?: FontKey };

const makeComposition = (
  id: string,
  file: string,
  plan: PlanId,
  theme: ThemeName,
  layout: LayoutName,
  extras: Extras = {},
): React.ReactNode => (
  <Composition
    key={id}
    id={id}
    component={CaptionedVideo}
    calculateMetadata={calculateCaptionedVideoMetadata}
    schema={captionedVideoSchema}
    width={1080}
    height={1920}
    defaultProps={{
      src: staticFile(file),
      plan,
      theme,
      layout,
      design: extras.design ?? "classic",
      subtitleFont: extras.subtitleFont ?? "Evolventa",
      safeGuides: false,
    }}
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

// Песочница: один ролик (8348) в новом оформлении; здесь обкатываем субтитры, шрифт и рамки Instagram.
const buildSandbox = (): React.ReactNode[] => [
  makeComposition("Sandbox-sticker-mix", "s8348.mp4", "sb8348", "sticker", "mix", {
    design: "v2",
    subtitleFont: "Onest",
  }),
  makeComposition("Sandbox-glass-mix", "s8348.mp4", "sb8348", "glass", "mix", {
    design: "v2",
    subtitleFont: "Onest",
  }),
];

// Остальные ролики в новом формате: тема "Стикер", раскладка mix, оформление v2.
const NEW_FORMAT: readonly { id: string; file: string; plan: PlanId }[] = [
  { id: "New-8343", file: "s8343.mp4", plan: "sb8343" },
  { id: "New-8344", file: "s8344.mp4", plan: "sb8344" },
  { id: "New-8345", file: "s8345.mp4", plan: "sb8345" },
  { id: "New-8347", file: "s8347.mp4", plan: "sb8347" },
  { id: "New-8349", file: "s8349.mp4", plan: "sb8349" },
];

const buildNewFormat = (): React.ReactNode[] =>
  NEW_FORMAT.map((video) =>
    makeComposition(video.id, video.file, video.plan, "sticker", "mix", {
      design: "v2",
      subtitleFont: "Onest",
    }),
  );

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="Proba2-80"
        component={Reel80}
        calculateMetadata={calculateReel80Metadata}
        schema={reel80Schema}
        width={1080}
        height={1920}
        defaultProps={{ src: staticFile("p2all.mp4") }}
      />
      <Composition
        id="Church-Memes"
        component={ReelMemes}
        calculateMetadata={calculateReel80Metadata}
        schema={reel80Schema}
        width={1080}
        height={1920}
        defaultProps={{ src: staticFile("church.mp4") }}
      />
      <Composition id="Mult-voxel-test" component={VoxelDialog} width={1080} height={1920} fps={30} durationInFrames={240} />
      <Composition id="Mult-puppet-test" component={PuppetDialog} width={1080} height={1920} fps={30} durationInFrames={330} />
      <Composition id="Mult-puppet-v2" component={PuppetDialog2} width={1080} height={1920} fps={30} durationInFrames={330} />
      <Composition id="Mult-paper-test" component={PaperDialog} width={1080} height={1920} fps={30} durationInFrames={400} />
      <Composition id="Mult-guide" component={PaperGuide} width={1080} height={1920} fps={30} durationInFrames={GUIDE_FRAMES} />
      <Composition id="Mult-guide3" component={PaperGuide3} width={1080} height={1920} fps={30} durationInFrames={GUIDE3_FRAMES} />
      {buildSandbox()}
      <Folder name="New-format">{buildNewFormat()}</Folder>
      <Composition
        id="FontLab80"
        component={FontLab80}
        durationInFrames={1}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="FontLab"
        component={FontLab}
        durationInFrames={1}
        fps={30}
        width={1080}
        height={1920}
      />
      <Folder name="Archive">
        <Folder name="Old-videos">{buildMain()}</Folder>
        <Folder name="Classic-split">{buildClassic()}</Folder>
        <Folder name="Experiments-style">{buildExperiments()}</Folder>
      </Folder>
    </>
  );
};
