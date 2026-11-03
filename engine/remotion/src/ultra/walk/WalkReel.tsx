import React from "react";
import {
  AbsoluteFill,
  Audio,
  interpolate,
  OffthreadVideo,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { loadFont } from "@remotion/google-fonts/InterTight";
import track from "../../../public/walk-plane.json";
import { PlaneText, PlaneTrack } from "../PlaneText";

const { fontFamily } = loadFont("normal", { weights: ["700", "800", "900"], subsets: ["cyrillic", "latin"] });

export const WALK_FPS = 30;
export const WALK_FRAMES = 211;
// Склейки (начала «ударов»); на них протяжка + вспышка + смена кадрировки.
const CUTS = [58, 116, 166];
const REFRAME = [
  { s: 1.0, x: 0, y: 0 },
  { s: 1.22, x: -50, y: -70 },
  { s: 1.06, x: 40, y: 10 },
  { s: 1.3, x: -30, y: -110 },
];
const SRC_W = 884; // слои с текстом рисуем в пикселях исходника и масштабируем под 1080

const ORANGE = "linear-gradient(180deg,#FFB400 0%,#FF7A00 100%)";
const CRIMSON = "linear-gradient(90deg,#D4103A 0%,#FF5C8A 55%,#B565FF 100%)";
const CYAN = "linear-gradient(180deg,#9AF5FF 0%,#1E8CFF 100%)";

const beatOf = (f: number) => CUTS.filter((c) => f >= c).length;
const beatStart = (b: number) => (b === 0 ? 0 : CUTS[b - 1]);

// маленькое слово: вылетает с размытием у груди
const Small: React.FC<{ text: string; at: number; x: number; y: number; size?: number; color?: string; align?: "left" | "right" }> = ({
  text, at, x, y, size = 70, color = "#fff", align = "left",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < at) return null;
  const e = spring({ frame: frame - at, fps, config: { damping: 15, stiffness: 240 } });
  return (
    <div
      style={{
        position: "absolute",
        [align]: x,
        top: y,
        fontFamily, fontWeight: 800, fontSize: size, letterSpacing: -2.5, lineHeight: 1,
        color, whiteSpace: "nowrap",
        textShadow: "0 3px 22px rgba(0,0,0,0.35)",
        opacity: e,
        filter: `blur(${(1 - e) * 12}px)`,
        transform: `translateY(${(1 - e) * 26}px) scale(${0.85 + 0.15 * e})`,
      }}
    >
      {text}
    </div>
  );
};

// огромное слово, «стоящее» в сцене
const Giant: React.FC<{ text: string; at: number; y: number; size: number; fill: string; ls?: number; len: number; alpha?: number }> = ({
  text, at, y, size, fill, ls = -8, len, alpha = 1,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < at) return null;
  const e = spring({ frame: frame - at, fps, config: { damping: 20, stiffness: 110 } });
  const drift = 1 + ((frame - at) / len) * 0.06;
  return (
    <div
      style={{
        position: "absolute", left: 0, width: SRC_W, top: y, textAlign: "center",
        fontFamily, fontWeight: 900, fontSize: size, letterSpacing: ls, lineHeight: 0.9, whiteSpace: "nowrap",
        backgroundImage: fill, backgroundClip: "text", WebkitBackgroundClip: "text", color: "transparent",
        opacity: e * alpha,
        filter: `blur(${(1 - e) * 24}px)`,
        transform: `scale(${(1.35 - 0.35 * e) * drift})`,
      }}
    >
      {text}
    </div>
  );
};

const Scaled: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div style={{ position: "absolute", left: 0, top: 0, width: SRC_W, height: 1566, transformOrigin: "0 0", transform: `scale(${1080 / SRC_W})` }}>
    {children}
  </div>
);

const SFX: { f: number; file: string; vol: number }[] = [
  { f: 8, file: "glass-pop.mp3", vol: 0.6 },
  { f: 14, file: "text-whoosh-1.mp3", vol: 0.7 },
  ...CUTS.reduce<{ f: number; file: string; vol: number }[]>(
    (acc, c, i) =>
      acc.concat([
        { f: c - 4, file: i % 2 ? "text-whoosh-2.mp3" : "text-whoosh-1.mp3", vol: 0.9 },
        { f: c + 4, file: "glass-pop.mp3", vol: 0.6 },
        { f: c + 14, file: i === 0 ? "bass-drop.mp3" : "text-whoosh-2.mp3", vol: i === 0 ? 0.9 : 0.6 },
      ]),
    [],
  ),
  { f: 148, file: "click.wav", vol: 0.6 },
];

export const WalkReel: React.FC = () => {
  const frame = useCurrentFrame();
  const b = beatOf(frame);
  const start = beatStart(b);
  const rf = REFRAME[b];
  const beatLen = (b < CUTS.length ? CUTS[b] : WALK_FRAMES) - start;
  const push = 1 + ((frame - start) / beatLen) * 0.05;

  // протяжка и вспышка вокруг склейки
  const W = 5;
  const near = CUTS.map((c) => Math.max(0, 1 - Math.abs(frame - c) / W));
  const p = Math.max(...near);
  const blurX = p * 70;
  const endFade = interpolate(frame, [WALK_FRAMES - 14, WALK_FRAMES - 1], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <svg width="0" height="0" style={{ position: "absolute" }}>
        <filter id="whip" x="-20%" y="0" width="140%" height="100%">
          <feGaussianBlur stdDeviation={`${blurX} 0`} />
        </filter>
      </svg>
      <AbsoluteFill
        style={{
          transform: `translate(${rf.x}px,${rf.y}px) scale(${rf.s * push})`,
          filter: blurX > 0.5 ? "url(#whip)" : undefined,
        }}
      >
        <OffthreadVideo src={staticFile("walk.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        {/* слова в сцене: привязаны к плоскости, уходят за человека */}
        <Scaled>
          <PlaneText track={track as PlaneTrack}>
            <Sequence from={0} durationInFrames={CUTS[0]} layout="none">
              <Giant text="SHOW YOU" at={14} y={440} size={138} fill={ORANGE} len={CUTS[0]} />
            </Sequence>
            <Sequence from={CUTS[0]} durationInFrames={CUTS[1] - CUTS[0]} layout="none">
              <Giant text="10" at={16} y={230} size={600} fill={ORANGE} ls={-20} len={CUTS[1] - CUTS[0]} />
            </Sequence>
            <Sequence from={CUTS[1]} durationInFrames={CUTS[2] - CUTS[1]} layout="none">
              <Giant text="DIDN'T" at={10} y={400} size={200} fill={CRIMSON} len={CUTS[2] - CUTS[1]} alpha={0.9} />
            </Sequence>
            <Sequence from={CUTS[2]} durationInFrames={WALK_FRAMES - CUTS[2]} layout="none">
              <Giant text="ATTENTION" at={10} y={470} size={118} fill={CYAN} len={WALK_FRAMES - CUTS[2]} />
            </Sequence>
          </PlaneText>
        </Scaled>
        <OffthreadVideo
          src={staticFile("walk-person.webm")}
          transparent
          muted
          style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }}
        />
        {/* мелкие слова у груди: поверх человека */}
        <Scaled>
          <Sequence from={0} durationInFrames={CUTS[0]} layout="none">
            <Small text="I" at={6} x={250} y={330} />
            <Small text="CAN" at={10} x={300} y={330} />
          </Sequence>
          <Sequence from={CUTS[0]} durationInFrames={CUTS[1] - CUTS[0]} layout="none">
            <Small text="IN" at={4} x={90} y={250} />
            <Small text="LESS" at={8} x={190} y={250} />
            <Small text="THAN" at={12} x={390} y={250} />
            <Small text="SECONDS" at={26} x={170} y={650} size={104} color="#fff" align="left" />
          </Sequence>
          <Sequence from={CUTS[1]} durationInFrames={CUTS[2] - CUTS[1]} layout="none">
            <Small text="BUT" at={3} x={120} y={320} />
            <Small text="THAT" at={6} x={300} y={320} />
            <Small text="HAPPEN" at={22} x={70} y={600} align="right" />
            <Small text="BY ACCIDENT" at={30} x={110} y={690} size={100} />
          </Sequence>
          <Sequence from={CUTS[2]} durationInFrames={WALK_FRAMES - CUTS[2]} layout="none">
            <Small text="and that" at={4} x={150} y={380} size={78} color="#FF8A00" />
          </Sequence>
        </Scaled>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "#fff", opacity: p * p * 0.85, mixBlendMode: "screen" }} />
      <AbsoluteFill style={{ background: "#000", opacity: endFade }} />
      {SFX.map((c, i) => (
        <Sequence key={i} from={c.f} layout="none" durationInFrames={90}>
          <Audio src={staticFile(`assets/sfx/${c.file}`)} volume={c.vol} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
