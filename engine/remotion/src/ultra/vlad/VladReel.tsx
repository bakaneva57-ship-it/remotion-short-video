import React from "react";
import { AbsoluteFill, Audio, interpolate, OffthreadVideo, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/google-fonts/InterTight";
import words from "../../../public/vlad-ultra/vlad.json";
import track from "../../../public/vlad-ultra/vlad-plane.json";
import contrast from "./contrast.json";
import { PlaneText, PlaneTrack } from "../PlaneText";

const { fontFamily } = loadFont("normal", { weights: ["700", "800", "900"], subsets: ["cyrillic", "latin"] });

export const VLAD_FPS = 30;
export const VLAD_FRAMES = 450;
const W = 1080;

type Tone = "fire" | "white" | "crimson" | "cyan" | "lime" | "butter";
const FILL: Record<Tone, string> = {
  fire: "linear-gradient(180deg,#FFB400 0%,#FF7A00 100%)",
  white: "linear-gradient(180deg,#FFFFFF 0%,#E8E8EE 100%)",
  crimson: "linear-gradient(90deg,#D4103A 0%,#FF5C8A 55%,#B565FF 100%)",
  cyan: "linear-gradient(180deg,#9AF5FF 0%,#1E8CFF 100%)",
  lime: "linear-gradient(180deg,#E6FF7A 0%,#9BEA1B 100%)",
  butter: "linear-gradient(180deg,#FFF3A0 0%,#FFC400 100%)",
};

// «Удар» = одна смысловая фраза: диапазон слов из расшифровки, огромное слово, его вид.
type Beat = {
  start: number; // кадр склейки
  first: number; // индекс первого слова
  last: number;
  giant: number; // индекс огромного слова
  giantAt?: number; // вручную: кадр появления огромного слова
  tone: Tone;
  y: number; // верх огромного слова
  maxSize: number;
  plane: boolean; // привязывать к плоскости сцены (там, где трекинг надёжен)
};
const BEATS: Beat[] = [
  { start: 0, first: 0, last: 0, giant: 0, tone: "fire", y: 640, maxSize: 190, plane: false },
  { start: 62, first: 1, last: 6, giant: 4, tone: "white", y: 560, maxSize: 230, plane: true },
  { start: 112, first: 7, last: 10, giant: 9, tone: "fire", y: 600, maxSize: 240, plane: true },
  { start: 183, first: 11, last: 13, giant: 13, tone: "crimson", y: 540, maxSize: 230, plane: false },
  { start: 258, first: 14, last: 16, giant: 16, tone: "cyan", y: 560, maxSize: 260, plane: false },
  { start: 298, first: 17, last: 17, giant: 17, giantAt: 304, tone: "fire", y: 720, maxSize: 300, plane: false },
  { start: 378, first: 18, last: 23, giant: 22, tone: "white", y: 430, maxSize: 200, plane: false },
];
const REFRAME = [
  { s: 1.0, x: 0, y: 0 },
  { s: 1.2, x: -50, y: -60 },
  { s: 1.05, x: 40, y: 0 },
  { s: 1.1, x: -20, y: -50 },
  { s: 1.0, x: 0, y: 0 },
  { s: 1.0, x: 0, y: 0 },
  { s: 1.12, x: 20, y: -40 },
];

const ws = words as { text: string; startMs: number }[];
const frameOf = (i: number) => Math.round((ws[i].startMs / 1000) * VLAD_FPS);
const clean = (t: string) => t.trim();

const Small: React.FC<{ text: string; at: number; x: number; y: number; size: number; right?: boolean }> = ({ text, at, x, y, size, right }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < at) return null;
  const e = spring({ frame: frame - at, fps, config: { damping: 15, stiffness: 240 } });
  return (
    <div
      style={{
        position: "absolute", [right ? "right" : "left"]: x, top: y, fontFamily, fontWeight: 800, fontSize: size,
        letterSpacing: -2.5, lineHeight: 1, color: "#fff", whiteSpace: "nowrap", textShadow: "0 3px 22px rgba(0,0,0,0.45)",
        opacity: e, filter: `blur(${(1 - e) * 12}px)`, transform: `translateY(${(1 - e) * 26}px) scale(${0.85 + 0.15 * e})`,
      }}
    >
      {text}
    </div>
  );
};

const Giant: React.FC<{ text: string; at: number; y: number; size: number; tone: Tone; len: number }> = ({ text, at, y, size, tone, len }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < at) return null;
  const e = spring({ frame: frame - at, fps, config: { damping: 20, stiffness: 110 } });
  const drift = 1 + ((frame - at) / len) * 0.06;
  return (
    <div
      style={{
        position: "absolute", left: 0, width: W, top: y, textAlign: "center", fontFamily, fontWeight: 900, fontSize: size,
        letterSpacing: -size * 0.04, lineHeight: 0.9, whiteSpace: "nowrap", backgroundImage: FILL[tone],
        backgroundClip: "text", WebkitBackgroundClip: "text", color: "transparent", opacity: e * 0.95, filter: `blur(${(1 - e) * 24}px) drop-shadow(0 8px 26px rgba(0,0,0,0.55))`,
        transform: `scale(${(1.35 - 0.35 * e) * drift})`,
      }}
    >
      {text}
    </div>
  );
};

// безопасная ширина с учётом увеличения кадра на склейке и сдвига привязки
const giantSize = (text: string, max: number, bi: number) =>
  Math.min(max, ((W * 0.86) / REFRAME[bi].s - (BEATS[bi].plane ? 80 : 0)) / (text.length * 0.8));
const beatEnd = (i: number) => (i < BEATS.length - 1 ? BEATS[i + 1].start : VLAD_FRAMES);

// маленькие слова: до огромного — строкой над ним, после — под ним
const smallLayout = (b: Beat, gSize: number) => {
  const out: { idx: number; x: number; y: number; size: number }[] = [];
  const size = 76;
  const wChar = size * 0.58;
  // слова до огромного: строками сверху вниз, последняя строка прямо над ним
  let x = 150;
  let line = 0;
  const before: { idx: number; x: number; line: number }[] = [];
  for (let i = b.first; i < b.giant; i++) {
    before.push({ idx: i, x, line });
    x += clean(ws[i].text).length * wChar + 38;
    if (x > W - 380) { x = 150; line++; }
  }
  const lines = before.length ? before[before.length - 1].line : 0;
  for (const w of before) out.push({ idx: w.idx, x: w.x, y: b.y - 120 - (lines - w.line) * 96, size });
  x = 120;
  let y = b.y + gSize * 0.98;
  for (let i = b.giant + 1; i <= b.last; i++) {
    out.push({ idx: i, x, y, size });
    x += clean(ws[i].text).length * wChar + 38;
    if (x > W - 300) { x = 120; y += 96; }
  }
  return out;
};

// Звуки тихие и редкие: голос главный. Свиш только на склейках с протяжкой, поп на огромных словах.
const WHIP_CUTS = [183, 298, 378];
// Толчок камеры (микро-punch-in) в момент, когда появляется огромное слово.
const GIANT_FRAMES = BEATS.map((b) => b.giantAt ?? frameOf(b.giant));
const punchAt = (frame: number) =>
  GIANT_FRAMES.reduce((acc, f) => {
    const d = frame - f;
    return d >= 0 && d < 24 ? acc + 0.04 * Math.exp(-d / 5) : acc;
  }, 0);

// Музыка из своей библиотеки (Mixkit, knowledge/credits.md): динамичная, тихая под голос, с плавным входом/выходом.
const MUSIC = "assets/music/trap-electro-vibes.mp3";
const MUSIC_VOL = 0.09;

const SFX: { f: number; file: string; vol: number }[] = [
  ...BEATS.map((b) => ({ f: b.giantAt ?? frameOf(b.giant), file: "glass-pop.mp3", vol: 0.16 })),
  ...WHIP_CUTS.map((c, i) => ({ f: c - 6, file: i % 2 ? "text-whoosh-2.mp3" : "text-whoosh-1.mp3", vol: 0.2 })),
  { f: BEATS[5].start + 4, file: "bass-drop.mp3", vol: 0.07 },
];

export const VladReel: React.FC = () => {
  const frame = useCurrentFrame();
  const bi = BEATS.reduce((acc, b, i) => (frame >= b.start ? i : acc), 0);
  const rf = REFRAME[bi];
  const len = beatEnd(bi) - BEATS[bi].start;
  const push = 1 + ((frame - BEATS[bi].start) / len) * 0.05;
  const near = WHIP_CUTS.map((c) => Math.max(0, 1 - Math.abs(frame - c) / 9));
  const p = Math.max(0, ...near);
  const blurX = p * 45;
  const endFade = interpolate(frame, [VLAD_FRAMES - 12, VLAD_FRAMES - 1], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <svg width="0" height="0" style={{ position: "absolute" }}>
        <filter id="whipv" x="-20%" y="0" width="140%" height="100%">
          <feGaussianBlur stdDeviation={`${blurX} 0`} />
        </filter>
      </svg>
      <AbsoluteFill style={{ transform: `translate(${rf.x}px,${rf.y}px) scale(${rf.s * push + punchAt(frame)})`, filter: blurX > 0.5 ? "url(#whipv)" : undefined }}>
        <OffthreadVideo src={staticFile("vlad-ultra/vlad.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        <div style={{ position: "absolute", left: 0, top: 0, width: W, height: 1920 }}>
          {BEATS.map((b, i) => {
            const giant = (
              <Sequence from={b.start} durationInFrames={beatEnd(i) - b.start} layout="none">
                <Giant
                  text={clean(ws[b.giant].text).replace(/[.,!]/g, "").toUpperCase()}
                  at={(b.giantAt ?? frameOf(b.giant)) - b.start}
                  y={b.y}
                  size={giantSize(clean(ws[b.giant].text).replace(/[.,!]/g, ""), b.maxSize, i)}
                  tone={(contrast[i]?.tone as Tone) ?? b.tone}
                  len={beatEnd(i) - b.start}
                />
              </Sequence>
            );
            return b.plane ? (
              <PlaneText key={i} track={track as PlaneTrack} refFrame={b.start}>
                {giant}
              </PlaneText>
            ) : (
              <React.Fragment key={i}>{giant}</React.Fragment>
            );
          })}
        </div>
        <OffthreadVideo
          src={staticFile("vlad-ultra/vlad-person.webm")}
          transparent
          muted
          style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }}
        />
        <div style={{ position: "absolute", left: 0, top: 0, width: W, height: 1920 }}>
          {BEATS.map((b, i) => {
            const gs = giantSize(clean(ws[b.giant].text).replace(/[.,!]/g, ""), b.maxSize, i);
            return (
              <Sequence key={i} from={b.start} durationInFrames={beatEnd(i) - b.start} layout="none">
                {smallLayout(b, gs).map((s) => (
                  <Small key={s.idx} text={clean(ws[s.idx].text).toLowerCase()} at={frameOf(s.idx) - b.start} x={s.x} y={s.y} size={s.size} />
                ))}
              </Sequence>
            );
          })}
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "#fff", opacity: p * p * 0.4, mixBlendMode: "screen" }} />
      <AbsoluteFill style={{ background: "#000", opacity: endFade }} />
      <Audio src={staticFile("vlad-ultra/vlad-voice.wav")} />
      <Audio
        src={staticFile(MUSIC)}
        volume={(f) =>
          MUSIC_VOL *
          interpolate(f, [0, 20, VLAD_FRAMES - 45, VLAD_FRAMES - 1], [0, 1, 1, 0], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          })
        }
      />
      {SFX.map((c, i) => (
        <Sequence key={i} from={Math.max(0, c.f)} layout="none" durationInFrames={90}>
          <Audio src={staticFile(`assets/sfx/${c.file}`)} volume={c.vol} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
