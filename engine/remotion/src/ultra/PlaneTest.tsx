import React from "react";
import { AbsoluteFill, interpolate, OffthreadVideo, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/google-fonts/InterTight";
import track from "../../public/ultra-plane.json";
import { PlaneText, PlaneTrack } from "./PlaneText";
import { UltraOccluder } from "./UltraOccluder";

const { fontFamily } = loadFont("normal", { weights: ["600", "800", "900"], subsets: ["cyrillic", "latin"] });

const START = 100;
export const PLANE_TEST_FRAMES = 120;

// Пробный кусок: огромное слово стоит на стене с окнами (трекинг плоскости) и уходит за людей,
// мелкие слова вылетают по одному у груди. Шрифт: плотный нео-гротеск.
const SmallWord: React.FC<{ text: string; at: number; y: number; x: number }> = ({ text, at, y, x }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame: frame - at, fps, config: { damping: 16, stiffness: 220 } });
  if (frame < at) return null;
  const blur = (1 - e) * 14;
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        fontFamily,
        fontWeight: 800,
        fontSize: 74,
        letterSpacing: -2,
        color: "#fff",
        textShadow: "0 4px 24px rgba(0,0,0,0.35)",
        opacity: e,
        filter: `blur(${blur}px)`,
        transform: `translateY(${(1 - e) * 30}px) scale(${0.85 + 0.15 * e})`,
      }}
    >
      {text}
    </div>
  );
};

export const PlaneTest: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame: frame - 6, fps, config: { damping: 18, stiffness: 90 } });
  const out = interpolate(frame, [PLANE_TEST_FRAMES - 10, PLANE_TEST_FRAMES], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <OffthreadVideo
        src={staticFile("ultra-source.mp4")}
        startFrom={START}
        muted
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
      />
      <AbsoluteFill style={{ opacity: out }}>
        <PlaneText track={track as PlaneTrack}>
          <div
            style={{
              position: "absolute",
              left: 300,
              top: 330,
              fontFamily,
              fontWeight: 900,
              fontSize: 190,
              letterSpacing: -9,
              lineHeight: 0.9,
              color: "rgba(255,255,255,0.88)",
              mixBlendMode: "soft-light",
              opacity: e,
              filter: `blur(${(1 - e) * 20}px)`,
              transform: `scale(${1.25 - 0.25 * e})`,
              transformOrigin: "50% 50%",
              whiteSpace: "nowrap",
            }}
          >
            МОМЕНТ
          </div>
        </PlaneText>
        <UltraOccluder offset={START} />
        <SmallWord text="простой" at={10} x={380} y={1080} />
        <SmallWord text="этот" at={22} x={420} y={1160} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
