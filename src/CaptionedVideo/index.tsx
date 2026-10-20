import { Caption, createTikTokStyleCaptions } from "@remotion/captions";
import { getVideoMetadata } from "@remotion/media-utils";
import { useCallback, useEffect, useMemo, useState } from "react";
import {
  AbsoluteFill,
  CalculateMetadataFunction,
  cancelRender,
  Easing,
  getStaticFiles,
  interpolate,
  OffthreadVideo,
  Sequence,
  useCurrentFrame,
  useDelayRender,
  useVideoConfig,
  watchStaticFile,
} from "remotion";
import { z } from "zod";
import { loadFont } from "../load-font";
import { PLAN_IDS, PLANS } from "../scenes/plans";
import { TopStage } from "../scenes/TopStage";
import {
  FRAME,
  SUBTITLE_CENTER_OVERLAY,
  SUBTITLE_CENTER_SPLIT,
  SUBTITLE_HEIGHT,
  TOP_HEIGHT,
} from "../tokens/layout";
import { ThemeProvider } from "../tokens/theme";
import { NoCaptionFile } from "./NoCaptionFile";
import SubtitlePage from "./SubtitlePage";

export type SubtitleProp = {
  startInSeconds: number;
  text: string;
};

export const captionedVideoSchema = z.object({
  src: z.string(),
  plan: z.enum(PLAN_IDS),
  // Оформление: dark (тёмная, HUD), sticker (по референсу "стиль"), glass (по "стиль 2")
  theme: z.enum(["dark", "sticker", "glass"]),
  // Раскладка: split (графика сверху, видео снизу), overlay (вставки поверх видео),
  // intro (сначала лицо на весь экран, потом разрез)
  layout: z.enum(["split", "overlay", "intro"]),
});

export const calculateCaptionedVideoMetadata: CalculateMetadataFunction<
  z.infer<typeof captionedVideoSchema>
> = async ({ props }) => {
  const fps = 30;
  const metadata = await getVideoMetadata(props.src);

  return {
    fps,
    durationInFrames: Math.floor(metadata.durationInSeconds * fps),
  };
};

const getFileExists = (file: string) => {
  const files = getStaticFiles();
  const fileExists = files.find((f) => {
    return f.src === file;
  });
  return Boolean(fileExists);
};

// How many captions should be displayed at a time?
// Try out:
// - 1500 to display a lot of words at a time
// - 200 to only display 1 word at a time
const SWITCH_CAPTIONS_EVERY_MS = 1200;

// Режим intro: сколько секунд лицо на весь экран, и сколько кадров идёт переход к разрезу
const MIN_INTRO_SEC = 1.5;
const MAX_INTRO_SEC = 3;
const TRANSITION_FRAMES = 14;

export const CaptionedVideo: React.FC<{
  src: string;
  plan: z.infer<typeof captionedVideoSchema>["plan"];
  theme: z.infer<typeof captionedVideoSchema>["theme"];
  layout: z.infer<typeof captionedVideoSchema>["layout"];
}> = ({ src, plan, theme, layout }) => {
  const [subtitles, setSubtitles] = useState<Caption[]>([]);
  const { delayRender, continueRender } = useDelayRender();
  const [handle] = useState(() => delayRender());
  const { fps } = useVideoConfig();
  const frame = useCurrentFrame();

  const subtitlesFile = src
    .replace(/.mp4$/, ".json")
    .replace(/.mkv$/, ".json")
    .replace(/.mov$/, ".json")
    .replace(/.webm$/, ".json");

  const fetchSubtitles = useCallback(async () => {
    try {
      await loadFont();
      if (!getFileExists(subtitlesFile)) {
        setSubtitles([]);
        continueRender(handle);
        return;
      }

      const res = await fetch(subtitlesFile);
      const data = (await res.json()) as Caption[];
      setSubtitles(data);
      continueRender(handle);
    } catch (e) {
      cancelRender(e);
    }
  }, [continueRender, handle, subtitlesFile]);

  useEffect(() => {
    fetchSubtitles();

    const c = watchStaticFile(subtitlesFile, () => {
      fetchSubtitles();
    });

    return () => {
      c.cancel();
    };
  }, [fetchSubtitles, src, subtitlesFile]);

  const { pages } = useMemo(() => {
    return createTikTokStyleCaptions({
      combineTokensWithinMilliseconds: SWITCH_CAPTIONS_EVERY_MS,
      captions: subtitles ?? [],
    });
  }, [subtitles]);

  // split: доля "разреза" 0..1 (0 = видео на весь экран, 1 = видео в нижней половине)
  const firstSceneSec = PLANS[plan][0]?.fromSec ?? MAX_INTRO_SEC;
  const introSec = Math.min(
    MAX_INTRO_SEC,
    Math.max(MIN_INTRO_SEC, firstSceneSec - 0.2),
  );
  const introFrames = Math.round(introSec * fps);
  const split =
    layout === "split"
      ? 1
      : layout === "overlay"
        ? 0
        : interpolate(frame, [introFrames, introFrames + TRANSITION_FRAMES], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: Easing.inOut(Easing.cubic),
          });

  const videoTop = split * TOP_HEIGHT;
  const subtitleCenter = interpolate(
    split,
    [0, 1],
    [SUBTITLE_CENTER_OVERLAY, SUBTITLE_CENTER_SPLIT],
  );
  const subtitleBottom = FRAME.height - subtitleCenter - SUBTITLE_HEIGHT / 2;

  return (
    <ThemeProvider name={theme}>
      <TopStage
        plan={plan}
        mode={layout === "overlay" ? "overlay" : "stage"}
        visible={split}
        minFromSec={layout === "intro" ? introSec : 0}
      />
      <AbsoluteFill
        style={{
          top: videoTop,
          height: FRAME.height - videoTop,
          overflow: "hidden",
        }}
      >
        <OffthreadVideo
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            objectPosition: "50% 30%",
          }}
          src={src}
        />
      </AbsoluteFill>
      {pages.map((page, index) => {
        const nextPage = pages[index + 1] ?? null;
        const subtitleStartFrame = (page.startMs / 1000) * fps;
        const subtitleEndFrame = Math.min(
          nextPage ? (nextPage.startMs / 1000) * fps : Infinity,
          subtitleStartFrame + SWITCH_CAPTIONS_EVERY_MS,
        );
        const durationInFramesOfPage = subtitleEndFrame - subtitleStartFrame;
        if (durationInFramesOfPage <= 0) {
          return null;
        }

        return (
          <Sequence
            key={index}
            from={subtitleStartFrame}
            durationInFrames={durationInFramesOfPage}
          >
            <SubtitlePage key={index} page={page} bottom={subtitleBottom} />
          </Sequence>
        );
      })}
      {getFileExists(subtitlesFile) ? null : <NoCaptionFile />}
    </ThemeProvider>
  );
};
