import { Caption } from "@remotion/captions";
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
import { CutSegment, getSegments, toCutTime, totalSec, zoomedSegments } from "../cuts";
import { SceneClockContext } from "./clock";
import { REEL_FONT, waitReelFont } from "./font";
import { KineticText } from "./KineticText";
import { buildPhrases } from "./phrases";
import { P2_GRAY, P2_PROPS } from "./plan";
import { Music, SFX, Sfx, VOLUME } from "./sound";

export const reel80Schema = z.object({ src: z.string() });

export const calculateReel80Metadata: CalculateMetadataFunction<
  z.infer<typeof reel80Schema>
> = async ({ props }) => {
  const fps = 30;
  const metadata = await getVideoMetadata(props.src);
  const segments = getSegments(props.src, metadata.durationInSeconds);
  return { fps, durationInFrames: Math.floor(totalSec(segments) * fps) };
};

const getFileExists = (file: string) =>
  Boolean(getStaticFiles().find((f) => f.src === file));

// Куда сдвигаем видео вверх, чтобы под лицом осталось место для текста и вставок
const VIDEO_SHIFT_Y = -150;
const PROPS_TOP = 1225;
const RAMP_SEC = 0.25;

// Пара "начало, конец" -> 0..1: плавно включается и выключается
const ramp = (seconds: number, from: number, to: number): number =>
  to - from > 2 * RAMP_SEC
    ? interpolate(seconds, [from, from + RAMP_SEC, to - RAMP_SEC, to], [0, 1, 1, 0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
        easing: Easing.inOut(Easing.cubic),
      })
    : 0;

// Видео без пауз: каждый второй кусок приближен (прячет склейку), внутри куска медленный наезд.
const Reel80Video: React.FC<{
  readonly src: string;
  readonly cutSrc: string | null;
  readonly segments: readonly CutSegment[];
  readonly gray: number;
}> = ({ src, cutSrc, segments, gray }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const seconds = frame / fps;

  let index = 0;
  for (let i = 0; i < segments.length; i++) {
    if (seconds >= segments[i].offset) {
      index = i;
    }
  }
  const segment = segments[index];
  const progress = Math.min(
    1,
    Math.max(0, (seconds - segment.offset) / Math.max(0.01, segment.to - segment.from)),
  );
  const scale = 1 + (zoomedSegments(segments)[index] ? 0.06 : 0) + 0.03 * progress;

  const style = {
    width: "100%",
    height: "100%",
    objectFit: "cover",
    objectPosition: "50% 30%",
    transform: `translateY(${VIDEO_SHIFT_Y}px) scale(${scale})`,
    transformOrigin: "50% 30%",
    filter: `grayscale(${gray}) brightness(${1 - 0.2 * gray})`,
  } as const;

  if (cutSrc) {
    return <OffthreadVideo src={cutSrc} style={style} />;
  }

  return (
    <>
      {segments.map((seg, i) => (
        <Sequence
          key={i}
          from={Math.round(seg.offset * fps)}
          durationInFrames={Math.max(1, Math.round((seg.to - seg.from) * fps))}
          layout="none"
        >
          <OffthreadVideo src={src} startFrom={Math.round(seg.from * fps)} style={style} />
        </Sequence>
      ))}
    </>
  );
};

// Стиль "$80 Edit": текст по словам прямо поверх говорящего, под смысл появляются интерфейсные вставки,
// на смысловых ударах картинка темнеет или становится чёрно-белой.
export const Reel80: React.FC<{ src: string }> = ({ src }) => {
  const [subtitles, setSubtitles] = useState<Caption[]>([]);
  const { delayRender, continueRender } = useDelayRender();
  const [handle] = useState(() => delayRender());
  const { fps, durationInFrames } = useVideoConfig();
  const frame = useCurrentFrame();
  const subtitlesFile = src.replace(/\.mp4$/, ".json");

  const load = useCallback(async () => {
    try {
      await waitReelFont();
      if (getFileExists(subtitlesFile)) {
        const res = await fetch(subtitlesFile);
        setSubtitles((await res.json()) as Caption[]);
      }
      continueRender(handle);
    } catch (e) {
      cancelRender(e);
    }
  }, [continueRender, handle, subtitlesFile]);

  useEffect(() => {
    load();
    const watcher = watchStaticFile(subtitlesFile, () => {
      load();
    });
    return () => watcher.cancel();
  }, [load, subtitlesFile]);

  const segments = useMemo(
    () => getSegments(src, durationInFrames / fps),
    [src, durationInFrames, fps],
  );
  const cutCandidate = src.replace(/\.mp4$/, "-cut.mp4");
  const cutSrc = segments.length > 1 && getFileExists(cutCandidate) ? cutCandidate : null;

  const phrases = useMemo(() => {
    const shifted = subtitles.map((caption) => ({
      ...caption,
      startMs: Math.round(toCutTime(segments, caption.startMs / 1000) * 1000),
      endMs: Math.round(toCutTime(segments, caption.endMs / 1000) * 1000),
    }));
    return buildPhrases(shifted);
  }, [subtitles, segments]);

  const props = useMemo(
    () =>
      P2_PROPS.map((scene) => ({
        scene,
        from: toCutTime(segments, scene.fromSec),
        to: toCutTime(segments, scene.toSec),
      })).filter((item) => item.to - item.from >= 0.8),
    [segments],
  );

  const seconds = frame / fps;
  let dim = 0;
  for (const item of props) {
    dim = Math.max(dim, ramp(seconds, item.from, item.to));
  }
  let gray = 0;
  for (const range of P2_GRAY) {
    gray = Math.max(gray, ramp(seconds, toCutTime(segments, range[0]), toCutTime(segments, range[1])));
  }

  return (
    <AbsoluteFill
      style={{ backgroundColor: "#0c0a0b", ["--r80-font" as string]: REEL_FONT } as React.CSSProperties}
    >
      <AbsoluteFill>
        <Reel80Video src={src} cutSrc={cutSrc} segments={segments} gray={gray} />
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(0,0,0,0) 38%, rgba(8,6,7,0.6) 66%, rgba(12,10,11,1) 91%, rgba(12,10,11,1) 100%)",
        }}
      />
      <AbsoluteFill style={{ backgroundColor: "#000", opacity: 0.4 * dim }} />
      {props.map((item) => (
        <Sequence
          key={item.scene.fromSec}
          from={Math.round(item.from * fps)}
          durationInFrames={Math.round((item.to - item.from) * fps)}
        >
          <SceneClockContext.Provider
            value={(originalSec) => toCutTime(segments, originalSec) - item.from}
          >
            <AbsoluteFill style={{ alignItems: "center", justifyContent: "flex-start", paddingTop: PROPS_TOP }}>
              {item.scene.render()}
            </AbsoluteFill>
          </SceneClockContext.Provider>
        </Sequence>
      ))}
      <KineticText phrases={phrases} />
      <Music
        durationInFrames={durationInFrames}
        dips={P2_GRAY.map(
          (range) =>
            [
              Math.round(toCutTime(segments, range[0]) * fps),
              Math.round(toCutTime(segments, range[1]) * fps),
            ] as const,
        )}
      />
      {P2_GRAY.map((range) => (
        <Sfx
          key={range[0]}
          src={SFX.zoom}
          volume={VOLUME.zoom}
          atFrame={toCutTime(segments, range[0]) * fps}
          maxFrames={40}
        />
      ))}
    </AbsoluteFill>
  );
};
