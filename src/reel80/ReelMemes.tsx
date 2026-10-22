import { Caption } from "@remotion/captions";
import { useCallback, useEffect, useMemo, useState } from "react";
import {
  AbsoluteFill,
  cancelRender,
  Easing,
  getStaticFiles,
  interpolate,
  Loop,
  OffthreadVideo,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useDelayRender,
  useVideoConfig,
  watchStaticFile,
} from "remotion";
import { CutSegment, getSegments, toCutTime, zoomedSegments } from "../cuts";
import { REEL_FONT, waitReelFont } from "./font";
import { KineticText, TextTop } from "./KineticText";
import { buildPhrases } from "./phrases";
import { MemeClip, CHURCH_MEMES } from "./memes";

type FaceBox = { readonly top: number; readonly bottom: number } | null;
type FacesFile = { readonly fps: number; readonly faces: readonly FaceBox[] };
import { Music, Sfx } from "./sound";

const getFileExists = (file: string) =>
  Boolean(getStaticFiles().find((f) => f.src === file));

// Субтитры: нижняя часть безопасной зоны Instagram (до y 1248), под лицом. Блок из двух строк ~170 px.
const SUBTITLES_TOP = 1105;
const SUBTITLES_SCALE = 0.84;
// Если лицо доходит до субтитров, текст на этом отрезке уходит над головой (правило пользователя, 22.10.2026)
const FACE_MARGIN_BELOW = 40;
const FACE_MARGIN_ABOVE = 170; // запас на причёску над рамкой лица
const SUBTITLES_UP_MIN = 290; // верх безопасной зоны Instagram
const FACE_ORIGIN_Y = 1920 * 0.3; // transformOrigin видео
// Карточка мема: над субтитрами, по центру верхней половины
const MEME_CENTER_Y = 560;
const MEME_MAX_W = 760;
const MEME_MAX_H = 820;
// Клипы мелкие (в основном 320 px): растягиваем не больше, чем в 2,6 раза, иначе мыло
const MEME_MAX_UPSCALE = 2.6;
const RAMP_SEC = 0.25;
// Звуки мемов нормализованы до -18 LUFS; голос в ролике около -14
const MEME_SFX_VOLUME = 0.45;

const ramp = (seconds: number, from: number, to: number): number =>
  to - from > 2 * RAMP_SEC
    ? interpolate(seconds, [from, from + RAMP_SEC, to - RAMP_SEC, to], [0, 1, 1, 0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
        easing: Easing.inOut(Easing.cubic),
      })
    : 0;

// Масштаб кадра в момент seconds: каждый второй кусок приближен, внутри куска медленный наезд.
const videoScaleAt = (segments: readonly CutSegment[], seconds: number): number => {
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
  return 1 + (zoomedSegments(segments)[index] ? 0.06 : 0) + 0.03 * progress;
};

// Видео одним файлом без пауз: каждый второй кусок приближен (прячет склейку), внутри куска медленный наезд.
const ChurchVideo: React.FC<{
  readonly src: string;
  readonly segments: readonly CutSegment[];
  readonly blur: number;
}> = ({ src, segments, blur }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const scale = videoScaleAt(segments, frame / fps);

  return (
    <OffthreadVideo
      src={src}
      style={{
        width: "100%",
        height: "100%",
        objectFit: "cover",
        objectPosition: "50% 30%",
        transform: `scale(${scale + 0.04 * blur})`,
        transformOrigin: "50% 30%",
        filter: `blur(${18 * blur}px) brightness(${1 - 0.5 * blur})`,
      }}
    />
  );
};

// Карточка мема: выпрыгивает с лёгким наклоном, уходит мягко.
const MemeCard: React.FC<{ readonly clip: MemeClip; readonly tilt: number; readonly sfxFrames: number }> = ({
  clip,
  tilt,
  sfxFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 13, stiffness: 190 } });
  const exit = interpolate(frame, [durationInFrames - 6, durationInFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const k = Math.min(MEME_MAX_W / clip.w, MEME_MAX_H / clip.h, MEME_MAX_UPSCALE);
  const width = Math.round(clip.w * k);
  const height = Math.round(clip.h * k);
  const loopFrames = Math.max(1, Math.round(clip.dur * fps));

  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "flex-start" }}>
      <div
        style={{
          marginTop: MEME_CENTER_Y - height / 2,
          width,
          height,
          borderRadius: 38,
          overflow: "hidden",
          border: "2px solid rgba(255, 255, 255, 0.22)",
          boxShadow: "0 40px 90px rgba(0, 0, 0, 0.6)",
          opacity: Math.min(1, enter * 1.3) * exit,
          transform: `scale(${0.7 + 0.3 * enter}) rotate(${tilt * enter}deg)`,
          backgroundColor: "#000",
        }}
      >
        <Loop durationInFrames={loopFrames}>
          <OffthreadVideo
            src={staticFile(`memes/${clip.file}`)}
            muted
            style={{ width: "100%", height: "100%", objectFit: "cover" }}
          />
        </Loop>
      </div>
      <Sfx src={`memes/${clip.sfx}`} volume={MEME_SFX_VOLUME} maxFrames={sfxFrames} />
    </AbsoluteFill>
  );
};

// Ролик Милены (церковь): субтитры «$80 Edit» и мемы под смысл фраз.
export const ReelMemes: React.FC<{ src: string }> = ({ src }) => {
  const [subtitles, setSubtitles] = useState<Caption[]>([]);
  const [faces, setFaces] = useState<FacesFile | null>(null);
  const { delayRender, continueRender } = useDelayRender();
  const [handle] = useState(() => delayRender());
  const { fps, durationInFrames } = useVideoConfig();
  const frame = useCurrentFrame();
  const subtitlesFile = src.replace(/\.mp4$/, ".json");
  const facesFile = src.replace(/\.mp4$/, "-faces.json");

  const load = useCallback(async () => {
    try {
      await waitReelFont();
      if (getFileExists(subtitlesFile)) {
        const res = await fetch(subtitlesFile);
        setSubtitles((await res.json()) as Caption[]);
      }
      if (getFileExists(facesFile)) {
        const res = await fetch(facesFile);
        setFaces((await res.json()) as FacesFile);
      }
      continueRender(handle);
    } catch (e) {
      cancelRender(e);
    }
  }, [continueRender, handle, subtitlesFile, facesFile]);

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
  const videoSrc = segments.length > 1 && getFileExists(cutCandidate) ? cutCandidate : src;

  const phrases = useMemo(() => {
    const shifted = subtitles.map((caption) => ({
      ...caption,
      startMs: Math.round(toCutTime(segments, caption.startMs / 1000) * 1000),
      endMs: Math.round(toCutTime(segments, caption.endMs / 1000) * 1000),
    }));
    return buildPhrases(shifted);
  }, [subtitles, segments]);

  const memes = useMemo(
    () =>
      CHURCH_MEMES.map((clip) => ({
        clip,
        from: toCutTime(segments, clip.fromSec),
        to: Math.min(toCutTime(segments, clip.toSec), durationInFrames / fps),
      })).filter((item) => item.to - item.from >= 0.6),
    [segments, durationInFrames, fps],
  );

  // Подряд идущие мемы (перечисления) делят одно размытие фона, чтобы фон не мигал между пунктами
  const blurRanges = useMemo(() => {
    const merged: [number, number][] = [];
    for (const item of memes) {
      const last = merged[merged.length - 1];
      if (last && item.from - last[1] < 0.35) {
        last[1] = Math.max(last[1], item.to);
      } else {
        merged.push([item.from, item.to]);
      }
    }
    return merged;
  }, [memes]);
  const blurAt = useCallback(
    (sec: number) => blurRanges.reduce((acc, r) => Math.max(acc, ramp(sec, r[0], r[1])), 0),
    [blurRanges],
  );
  const blur = blurAt(frame / fps);

  // Куда ставить субтитры: по умолчанию низ, а над головой, если лицо (с учётом приближения) доходит до текста.
  // На мемах лицо скрыто, там текст остаётся внизу. Положение сглажено по соседним отсчётам.
  const subtitlesTop: TextTop = useMemo(() => {
    const targetAt = (sec: number, height: number): number => {
      if (!faces || blurAt(sec) > 0.4) {
        return SUBTITLES_TOP;
      }
      const index = Math.min(faces.faces.length - 1, Math.max(0, Math.floor(sec * faces.fps)));
      const face = faces.faces[index];
      if (!face) {
        return SUBTITLES_TOP;
      }
      const k = videoScaleAt(segments, sec);
      const faceTop = FACE_ORIGIN_Y + (face.top * 1920 - FACE_ORIGIN_Y) * k;
      const faceBottom = FACE_ORIGIN_Y + (face.bottom * 1920 - FACE_ORIGIN_Y) * k;
      if (faceBottom + FACE_MARGIN_BELOW <= SUBTITLES_TOP) {
        return SUBTITLES_TOP;
      }
      return Math.max(SUBTITLES_UP_MIN, faceTop - height - FACE_MARGIN_ABOVE);
    };
    return (sec: number, height: number) =>
      (targetAt(sec - 0.15, height) + targetAt(sec, height) + targetAt(sec + 0.15, height)) / 3;
  }, [faces, segments, blurAt]);

  return (
    <AbsoluteFill
      style={{ backgroundColor: "#0c0a0b", ["--r80-font" as string]: REEL_FONT } as React.CSSProperties}
    >
      <AbsoluteFill>
        <ChurchVideo src={videoSrc} segments={segments} blur={blur} />
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(0,0,0,0) 46%, rgba(8,6,7,0.62) 66%, rgba(8,6,7,0.88) 100%)",
        }}
      />
      {memes.map((item, i) => (
        <Sequence
          key={item.clip.file}
          from={Math.round(item.from * fps)}
          durationInFrames={Math.max(1, Math.round((item.to - item.from) * fps))}
        >
          <MemeCard
            clip={item.clip}
            tilt={i % 2 === 0 ? -2.5 : 2.5}
            sfxFrames={Math.round((item.to - item.from) * fps) + 8}
          />
        </Sequence>
      ))}
      <KineticText phrases={phrases} top={subtitlesTop} scale={SUBTITLES_SCALE} />
      <Music durationInFrames={durationInFrames} />
    </AbsoluteFill>
  );
};
