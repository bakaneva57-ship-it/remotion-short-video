import { Caption } from "@remotion/captions";
import { useCallback, useEffect, useMemo, useState } from "react";
import {
  AbsoluteFill,
  cancelRender,
  Easing,
  getStaticFiles,
  interpolate,
  OffthreadVideo,
  Sequence,
  spring,
  useCurrentFrame,
  useDelayRender,
  useVideoConfig,
} from "remotion";
import { loadFont as loadUnbounded } from "@remotion/google-fonts/Unbounded";
import { loadFont as loadMontserrat } from "@remotion/google-fonts/Montserrat";
import { CutSegment, getSegments, toCutTime, videoKey } from "../cuts";
import { CRYPTO_MEMES, MemeClip } from "../reel80/memes";
import { MemeCard } from "../reel80/ReelMemes";
import { SceneClockContext } from "../reel80/clock";
import { Music, SFX, Sfx, VOLUME } from "../reel80/sound";
import { CRYPTO_DIMS, CRYPTO_PROPS } from "./cryptoCards";

// Ролик заказчика «Крипто» по правилам февральских роликов пользователя (docs/projects/crypto-test/february-rules.md):
// приглушённый цвет, склейка = смена плана (общий/крупный), заголовок широким жирным шрифтом в первые секунды,
// подписи двумя шрифтами (обычный + акцентное слово заглавными широким шрифтом + хвост курсивом), белые, на одном месте.
const wide = loadUnbounded("normal", { weights: ["800"], subsets: ["cyrillic", "latin"] });
const sans = loadMontserrat("normal", { weights: ["600", "700", "800"], subsets: ["cyrillic", "latin"] });
const sansItalic = loadMontserrat("italic", { weights: ["500"], subsets: ["cyrillic", "latin"] });

// memes = «как Милена» (мемы), korea = «как Корея» (ролик p2all/Reel80: интерфейсные карточки + стоковые клипы снизу, затемнение на ударе)
export type CryptoVariant = "memes" | "korea";

const getFileExists = (file: string) => Boolean(getStaticFiles().find((f) => f.src === file));

// Цвет как в феврале: насыщенность ниже (замер: 11–16 против 25 у исходника), тени глубже.
const GRADE = "saturate(0.62) contrast(1.08) brightness(0.98)";
// Смена плана на склейке: крупный план = приближение к лицу; куски короче 0,8 с план не меняют (иначе дёргается)
const CLOSE_SCALE = 1.3;
const MIN_PLAN_SEC = 0.8;
const SUBS_TOP = 1180;
const TITLE_END = 4.4;
const RAMP_SEC = 0.25;

// Заголовок (первые секунды): слова появляются по одному, ниже курсивная строка.
const TITLE: { readonly words: readonly string[]; readonly sub: string } = {
  words: ["ПЕРВЫЕ", "ДЕНЬГИ"],
  sub: "и что было дальше",
};
// Акцентные слова: в подписи выделяются заглавными широким шрифтом.
const KEYWORDS = new Set([
  "хорошо", "деньги", "покупки", "квадроциклов", "мотоциклов", "путешествий", "мысль", "идеи",
  "доходности", "зарабатываешь", "прибыли", "просто", "продолжилась",
]);

type Word = { readonly text: string; readonly start: number; readonly end: number };
type Chunk = { readonly words: readonly Word[]; readonly start: number; readonly end: number };

const clean = (t: string) => t.toLowerCase().replace(/[.,?!…:;«»"]/g, "");

// Подписи кусками по 1–3 слова: конец куска на знаке препинания, на 3 словах или ~18 знаках.
const buildChunks = (words: readonly Word[]): Chunk[] => {
  const chunks: Chunk[] = [];
  let cur: Word[] = [];
  for (const w of words) {
    cur.push(w);
    const text = cur.map((x) => x.text).join(" ");
    if (/[.,?!…]$/.test(w.text) || cur.length >= 3 || text.length >= 18) {
      chunks.push({ words: cur, start: cur[0].start, end: w.end });
      cur = [];
    }
  }
  if (cur.length) {
    chunks.push({ words: cur, start: cur[0].start, end: cur[cur.length - 1].end });
  }
  return chunks.map((c, i) => ({ ...c, end: Math.min(chunks[i + 1]?.start ?? c.end + 0.4, c.end + 0.4) }));
};

const ChunkView: React.FC<{ readonly chunk: Chunk; readonly top: number }> = ({ chunk, top }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 16, stiffness: 200 } });
  const exit = interpolate(frame, [durationInFrames - 4, durationInFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const keyIndex = chunk.words.findIndex((w) => KEYWORDS.has(clean(w.text)));
  const shadow = "0 2px 16px rgba(0,0,0,0.55)";
  const text = (ws: readonly Word[]) => ws.map((w) => w.text.replace(/[.,!…:;]$/, "")).join(" ");
  const before = keyIndex >= 0 ? chunk.words.slice(0, keyIndex) : chunk.words;
  const after = keyIndex >= 0 ? chunk.words.slice(keyIndex + 1) : [];

  return (
    <AbsoluteFill style={{ alignItems: "center" }}>
      <div
        style={{
          position: "absolute",
          top,
          width: 940,
          textAlign: "center",
          color: "#fff",
          opacity: Math.min(1, enter * 1.4) * exit,
          transform: `translateY(${(1 - enter) * 18}px)`,
          textShadow: shadow,
        }}
      >
        {before.length > 0 ? (
          <div style={{ fontFamily: sans.fontFamily, fontWeight: 600, fontSize: 60, lineHeight: 1.1 }}>{text(before)}</div>
        ) : null}
        {keyIndex >= 0 ? (
          <div
            style={{
              fontFamily: wide.fontFamily,
              fontWeight: 800,
              fontSize: chunk.words[keyIndex].text.length > 11 ? 74 : 92,
              lineHeight: 1.05,
              letterSpacing: "-0.01em",
              textTransform: "uppercase",
              marginTop: 4,
            }}
          >
            {text([chunk.words[keyIndex]])}
          </div>
        ) : null}
        {after.length > 0 ? (
          <div style={{ fontFamily: sansItalic.fontFamily, fontStyle: "italic", fontWeight: 500, fontSize: 52, lineHeight: 1.15, marginTop: 2 }}>
            {text(after)}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

const Title: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const out = interpolate(frame / fps, [TITLE_END - 0.3, TITLE_END], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill style={{ alignItems: "center", opacity: out }}>
      <div style={{ position: "absolute", top: 230, width: 1000, textAlign: "center", color: "#fff", textShadow: "0 4px 24px rgba(0,0,0,0.45)" }}>
        {TITLE.words.map((w, i) => {
          const p = spring({ frame: frame - i * 9, fps, config: { damping: 14, stiffness: 170 } });
          return (
            <div
              key={w}
              style={{
                fontFamily: wide.fontFamily,
                fontWeight: 800,
                fontSize: 150,
                lineHeight: 1.02,
                letterSpacing: "-0.02em",
                opacity: frame < i * 9 ? 0 : Math.min(1, p * 1.3),
                transform: `translateY(${(1 - p) * 40}px)`,
              }}
            >
              {w}
            </div>
          );
        })}
        <div
          style={{
            fontFamily: sansItalic.fontFamily,
            fontStyle: "italic",
            fontWeight: 500,
            fontSize: 58,
            marginTop: 14,
            opacity: interpolate(frame, [22, 32], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
          }}
        >
          {TITLE.sub}
        </div>
      </div>
    </AbsoluteFill>
  );
};

type FaceBox = { readonly top: number; readonly bottom: number } | null;
type FacesFile = { readonly fps: number; readonly faces: readonly FaceBox[] };

// План каждого куска: общий (1) или крупный (CLOSE_SCALE), чередуются; короткий кусок держит план соседа.
const planScales = (segments: readonly CutSegment[], closeScale: number): number[] => {
  const scales: number[] = [];
  let close = false;
  segments.forEach((s, i) => {
    if (i > 0 && s.to - s.from >= MIN_PLAN_SEC) {
      close = !close;
    }
    scales.push(close ? closeScale : 1);
  });
  return scales;
};

const ramp = (seconds: number, from: number, to: number): number =>
  to - from > 2 * RAMP_SEC
    ? interpolate(seconds, [from, from + RAMP_SEC, to - RAMP_SEC, to], [0, 1, 1, 0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
        easing: Easing.inOut(Easing.cubic),
      })
    : 0;

export const CryptoFeb: React.FC<{ readonly src: string; readonly variant: CryptoVariant }> = ({ src, variant }) => {
  const korea = variant === "korea";
  // «Корея»: лицо выше (видео сдвинуто вверх), подписи под лицом, карточки внизу (как Reel80)
  const shiftY = korea ? -150 : 0;
  const subsTop = korea ? 1075 : SUBS_TOP;
  const cardsTop = 1275;
  const closeScale = korea ? 1.2 : CLOSE_SCALE;
  const [words, setWords] = useState<Word[]>([]);
  const [faces, setFaces] = useState<FacesFile | null>(null);
  const { delayRender, continueRender } = useDelayRender();
  const [handle] = useState(() => delayRender());
  const { fps, durationInFrames } = useVideoConfig();
  const frame = useCurrentFrame();
  const seconds = frame / fps;
  const subtitlesFile = src.replace(/\.mp4$/, ".json");
  const facesFile = src.replace(/\.mp4$/, "-faces.json");

  const segments = useMemo(() => getSegments(src, durationInFrames / fps), [src, durationInFrames, fps]);
  const cutCandidate = src.replace(/\.mp4$/, "-cut.mp4");
  const videoSrc = segments.length > 1 && getFileExists(cutCandidate) ? cutCandidate : src;

  const load = useCallback(async () => {
    try {
      await Promise.all([wide.waitUntilDone(), sans.waitUntilDone(), sansItalic.waitUntilDone()]);
      const caps = (await (await fetch(subtitlesFile)).json()) as Caption[];
      setWords(
        caps.map((c) => ({
          text: c.text.trim(),
          start: toCutTime(segments, c.startMs / 1000),
          end: toCutTime(segments, c.endMs / 1000),
        })),
      );
      if (getFileExists(facesFile)) {
        setFaces((await (await fetch(facesFile)).json()) as FacesFile);
      }
      continueRender(handle);
    } catch (e) {
      cancelRender(e);
    }
  }, [continueRender, handle, subtitlesFile, facesFile, segments]);

  useEffect(() => {
    load();
  }, [load]);

  const chunks = useMemo(() => buildChunks(words), [words]);
  const scales = useMemo(() => planScales(segments, closeScale), [segments, closeScale]);

  // Мемы: во время заголовка не ставим (заголовок занимает верх кадра)
  const memes = useMemo(
    () =>
      (videoKey(src) === "crypto1" && variant === "memes" ? CRYPTO_MEMES : ([] as readonly MemeClip[]))
        .map((clip) => ({ clip, from: toCutTime(segments, clip.fromSec), to: toCutTime(segments, clip.toSec) }))
        .filter((m) => m.from >= TITLE_END && m.to - m.from >= 0.6),
    [src, segments, variant],
  );
  const cards = useMemo(
    () =>
      (korea ? CRYPTO_PROPS : [])
        .map((scene) => ({ scene, from: toCutTime(segments, scene.fromSec), to: toCutTime(segments, scene.toSec) }))
        .filter((c) => c.to - c.from >= 0.8),
    [korea, segments],
  );
  const dims = useMemo(
    () => (korea ? CRYPTO_DIMS : []).map((r) => [toCutTime(segments, r[0]), toCutTime(segments, r[1])] as const),
    [korea, segments],
  );
  let cardDim = 0;
  for (const c of cards) {
    cardDim = Math.max(cardDim, ramp(seconds, c.from, c.to));
  }
  let hitDim = 0;
  for (const d of dims) {
    hitDim = Math.max(hitDim, ramp(seconds, d[0], d[1]));
  }
  let blur = 0;
  for (const m of memes) {
    blur = Math.max(blur, ramp(seconds, m.from, m.to));
  }

  let index = 0;
  for (let i = 0; i < segments.length; i++) {
    if (seconds >= segments[i].offset) {
      index = i;
    }
  }
  const seg = segments[index];
  const progress = Math.min(1, Math.max(0, (seconds - seg.offset) / Math.max(0.01, seg.to - seg.from)));
  // Точка приближения: центр лица в этом куске (по детектору лиц), иначе верхняя треть
  let faceY = 0.33;
  if (faces) {
    const f = faces.faces[Math.min(faces.faces.length - 1, Math.floor((seg.offset + 0.2) * faces.fps))];
    if (f) {
      faceY = (f.top + f.bottom) / 2;
    }
  }
  const scale = scales[index] * (1 + 0.02 * progress);

  return (
    <AbsoluteFill style={{ backgroundColor: "#0c0a0b", ["--r80-font" as string]: sans.fontFamily } as React.CSSProperties}>
      <AbsoluteFill style={{ overflow: "hidden" }}>
        <OffthreadVideo
          src={videoSrc}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            transform: `translateY(${shiftY}px) scale(${scale + 0.04 * blur})`,
            transformOrigin: `50% ${faceY * 100}%`,
            filter: `${GRADE} blur(${16 * blur}px) brightness(${1 - 0.45 * blur})`,
          }}
        />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.25) 0%, rgba(0,0,0,0) 28%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.35) 100%)" }} />
      {korea ? (
        <>
          <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0) 38%, rgba(8,6,7,0.6) 66%, rgba(12,10,11,1) 91%, rgba(12,10,11,1) 100%)" }} />
          <AbsoluteFill style={{ backgroundColor: "#000", opacity: 0.25 * cardDim + 0.35 * hitDim }} />
        </>
      ) : null}
      {cards.map((c) => (
        <Sequence key={c.scene.fromSec} from={Math.round(c.from * fps)} durationInFrames={Math.round((c.to - c.from) * fps)}>
          <SceneClockContext.Provider value={(originalSec) => toCutTime(segments, originalSec) - c.from}>
            <AbsoluteFill style={{ alignItems: "center", justifyContent: "flex-start", paddingTop: cardsTop, fontFamily: sans.fontFamily }}>
              {c.scene.render()}
            </AbsoluteFill>
          </SceneClockContext.Provider>
        </Sequence>
      ))}
      {memes.map((m, i) => (
        <Sequence key={m.clip.file} from={Math.round(m.from * fps)} durationInFrames={Math.max(1, Math.round((m.to - m.from) * fps))}>
          <MemeCard clip={m.clip} tilt={i % 2 === 0 ? -2.5 : 2.5} sfxFrames={Math.round((m.to - m.from) * fps) + 8} />
        </Sequence>
      ))}
      <Sequence durationInFrames={Math.round(TITLE_END * fps)}>
        <Title />
      </Sequence>
      {chunks.map((c, i) => (
        <Sequence key={i} from={Math.round(c.start * fps)} durationInFrames={Math.max(1, Math.round((c.end - c.start) * fps))}>
          <ChunkView chunk={c} top={subsTop} />
        </Sequence>
      ))}
      <Music
        durationInFrames={durationInFrames}
        dips={dims.map((d) => [Math.round(d[0] * fps), Math.round(d[1] * fps)] as const)}
      />
      {dims.map((d) => (
        <Sfx key={d[0]} src={SFX.zoom} volume={VOLUME.zoom} atFrame={d[0] * fps} maxFrames={40} />
      ))}
    </AbsoluteFill>
  );
};

export const CryptoV1Memes: React.FC<{ readonly src: string }> = ({ src }) => <CryptoFeb src={src} variant="memes" />;

export const CryptoV2Korea: React.FC<{ readonly src: string }> = ({ src }) => <CryptoFeb src={src} variant="korea" />;
