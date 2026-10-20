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
  Sequence,
  useCurrentFrame,
  useDelayRender,
  useVideoConfig,
  watchStaticFile,
} from "remotion";
import { z } from "zod";
import { getSegments, toCutTime, totalSec } from "../cuts";
import { FONT_KEYS, FONT_WEIGHT, FontKey, loadSubtitleFont } from "../fonts";
import { loadFont } from "../load-font";
import { PLAN_IDS } from "../scenes/plans";
import { PopLayer } from "../scenes/PopLayer";
import { getSplitIntervals, getTimedScenes } from "../scenes/timeline";
import { TopStage } from "../scenes/TopStage";
import {
  FRAME,
  SUBTITLE_CENTER_OVERLAY,
  SUBTITLE_CENTER_SPLIT,
  SUBTITLE_HEIGHT,
  TOP_HEIGHT,
} from "../tokens/layout";
import { ThemeProvider } from "../tokens/theme";
import { buildGroups } from "./captionGroups";
import { CaptionsV2 } from "./CaptionsV2";
import { NoCaptionFile } from "./NoCaptionFile";
import { SafeGuides } from "./SafeGuides";
import { CutVideo, SegmentVideo } from "./SegmentVideo";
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
  // intro (сначала лицо на весь экран, потом разрез),
  // mix (лицо на весь экран, а на время вставок экран разрезается пополам)
  layout: z.enum(["split", "overlay", "intro", "mix"]),
  // Оформление: classic (прежние субтитры и карточки) или v2 (новые субтитры по 3 слова,
  // карточки в безопасной зоне Instagram)
  design: z.enum(["classic", "v2"]),
  // Шрифт субтитров в режиме v2
  subtitleFont: z.enum(FONT_KEYS),
  // Показать красные зоны интерфейса Instagram (только для просмотра в Studio)
  safeGuides: z.boolean(),
});

export const calculateCaptionedVideoMetadata: CalculateMetadataFunction<
  z.infer<typeof captionedVideoSchema>
> = async ({ props }) => {
  const fps = 30;
  const metadata = await getVideoMetadata(props.src);
  const segments = getSegments(props.src, metadata.durationInSeconds);

  return {
    fps,
    durationInFrames: Math.floor(totalSec(segments) * fps),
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

// Режим mix: за сколько секунд экран разрезается и склеивается обратно
const MIX_RAMP_SEC = 0.25;

export const CaptionedVideo: React.FC<{
  src: string;
  plan: z.infer<typeof captionedVideoSchema>["plan"];
  theme: z.infer<typeof captionedVideoSchema>["theme"];
  layout: z.infer<typeof captionedVideoSchema>["layout"];
  design: z.infer<typeof captionedVideoSchema>["design"];
  subtitleFont: FontKey;
  safeGuides: boolean;
}> = ({ src, plan, theme, layout, design, subtitleFont, safeGuides }) => {
  const [subtitles, setSubtitles] = useState<Caption[]>([]);
  const [subtitleFamily, setSubtitleFamily] = useState<string>("sans-serif");
  const { delayRender, continueRender } = useDelayRender();
  const [handle] = useState(() => delayRender());
  const { fps, durationInFrames } = useVideoConfig();
  const frame = useCurrentFrame();

  const subtitlesFile = src
    .replace(/.mp4$/, ".json")
    .replace(/.mkv$/, ".json")
    .replace(/.mov$/, ".json")
    .replace(/.webm$/, ".json");

  const fetchSubtitles = useCallback(async () => {
    try {
      await loadFont();
      setSubtitleFamily(await loadSubtitleFont(subtitleFont));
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
  }, [continueRender, handle, subtitlesFile, subtitleFont]);

  useEffect(() => {
    fetchSubtitles();

    const c = watchStaticFile(subtitlesFile, () => {
      fetchSubtitles();
    });

    return () => {
      c.cancel();
    };
  }, [fetchSubtitles, src, subtitlesFile]);

  // Куски видео без пауз; субтитры и сцены сдвигаются на вырезанное время.
  const segments = useMemo(
    () => getSegments(src, durationInFrames / fps),
    [src, durationInFrames, fps],
  );

  const shifted = useMemo(
    () =>
      (subtitles ?? []).map((caption) => ({
        ...caption,
        startMs: Math.round(toCutTime(segments, caption.startMs / 1000) * 1000),
        endMs: Math.round(toCutTime(segments, caption.endMs / 1000) * 1000),
        timestampMs:
          caption.timestampMs === null
            ? null
            : Math.round(toCutTime(segments, caption.timestampMs / 1000) * 1000),
      })),
    [subtitles, segments],
  );

  const { pages } = useMemo(
    () =>
      createTikTokStyleCaptions({
        combineTokensWithinMilliseconds: SWITCH_CAPTIONS_EVERY_MS,
        captions: shifted,
      }),
    [shifted],
  );

  const groups = useMemo(() => buildGroups(shifted, 3), [shifted]);

  // Если есть файл без пауз (-cut), играем его целиком: нет стыков и подгрузки на каждом куске
  const cutCandidate = src.replace(/\.mp4$/, "-cut.mp4");
  const cutSrc = segments.length > 1 && getFileExists(cutCandidate) ? cutCandidate : null;

  const timedScenes = useMemo(() => getTimedScenes(plan, segments), [plan, segments]);
  const splitIntervals = useMemo(() => getSplitIntervals(timedScenes), [timedScenes]);

  // split: доля "разреза" 0..1 (0 = видео на весь экран, 1 = видео в нижней половине)
  const firstSplitSec = splitIntervals.length > 0 ? splitIntervals[0][0] : MAX_INTRO_SEC;
  const introSec = Math.min(MAX_INTRO_SEC, Math.max(MIN_INTRO_SEC, firstSplitSec - 0.2));
  const introFrames = Math.round(introSec * fps);
  const seconds = frame / fps;

  let split = 0;
  if (layout === "split") {
    split = 1;
  } else if (layout === "intro") {
    split = interpolate(frame, [introFrames, introFrames + TRANSITION_FRAMES], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.inOut(Easing.cubic),
    });
  } else if (layout === "mix") {
    for (const interval of splitIntervals) {
      const from = interval[0];
      const to = interval[1];
      if (to - from > 2 * MIX_RAMP_SEC + 0.1) {
        const value = interpolate(
          seconds,
          [from, from + MIX_RAMP_SEC, to - MIX_RAMP_SEC, to],
          [0, 1, 1, 0],
          {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: Easing.inOut(Easing.cubic),
          },
        );
        split = Math.max(split, value);
      }
    }
  }

  const videoTop = split * TOP_HEIGHT;
  const subtitleCenter = interpolate(
    split,
    [0, 1],
    [SUBTITLE_CENTER_OVERLAY, SUBTITLE_CENTER_SPLIT],
  );
  const subtitleBottom = FRAME.height - subtitleCenter - SUBTITLE_HEIGHT / 2;
  const stickerY = interpolate(split, [0, 1], [230, 1100]);

  return (
    <ThemeProvider name={theme}>
      <TopStage
        plan={plan}
        segments={segments}
        mode={layout === "overlay" ? "overlay" : "stage"}
        visible={split}
        minFromSec={layout === "intro" ? introSec : 0}
        design={design}
      />
      <AbsoluteFill
        style={{
          top: videoTop,
          height: FRAME.height - videoTop,
          overflow: "hidden",
        }}
      >
        {cutSrc ? (
          <CutVideo src={cutSrc} segments={segments} split={split} />
        ) : (
          segments.map((segment, index) => (
            <Sequence
              key={index}
              from={Math.round(segment.offset * fps)}
              durationInFrames={Math.max(1, Math.round((segment.to - segment.from) * fps))}
              layout="none"
            >
              <SegmentVideo
                src={src}
                startFrom={Math.round(segment.from * fps)}
                index={index}
                split={split}
              />
            </Sequence>
          ))
        )}
      </AbsoluteFill>
      <PopLayer plan={plan} segments={segments} anchorY={stickerY} />
      {design === "v2" ? (
        <CaptionsV2
          groups={groups}
          split={split}
          fontFamily={subtitleFamily}
          fontWeight={FONT_WEIGHT[subtitleFont]}
          fontSize={60}
        />
      ) : null}
      {design === "classic" ? pages.map((page, index) => {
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
      }) : null}
      {safeGuides ? <SafeGuides /> : null}
      {getFileExists(subtitlesFile) ? null : <NoCaptionFile />}
    </ThemeProvider>
  );
};
